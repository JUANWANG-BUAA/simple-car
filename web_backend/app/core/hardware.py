"""
硬件管理器 - 统一管理三个电机系统和一个传感器管理系统的单例

关键设计原则:
1. 单例只在这里被访问，通过_hardware_manager全局实例
2. 所有同步操作通过run_in_executor包装为异步
3. 单位统一: 云台-degree, 升降-mm(0-1000), 速度-0-1200
4. 生命周期由FastAPI lifespan管理
5. 传感器管理器支持模拟模式，在Windows/macOS/无ROS环境下正常运行
"""
from __future__ import annotations

import asyncio
import threading
from typing import Any, Callable
import sys
from pathlib import Path

# 添加项目根目录
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

# 导入项目模块 - 使用单例模式 (noqa block for intentional sys.path)
from damiao import (  # noqa: E402
    motors,
    set_damiao_logger,
    configure_damiao_runtime,
)
from lift import (  # noqa: E402
    lift,
    ControlMode,
    set_lift_logger,
    configure_lift_runtime,
)
from chassis import (  # noqa: E402
    chassis,
    set_chassis_logger,
    configure_chassis_runtime,
)
from orchestrator import set_orchestrator_logger  # noqa: E402
from log import Logger  # noqa: E402
from .execution import AsyncExecutor, get_loop_bound_lock  # noqa: E402
from .hardware_mode import resolve_hardware_mode_policy  # noqa: E402
from .motion import MotionFacadeMixin  # noqa: E402
from ..services.broadcast import StateBroadcastService  # noqa: E402
from ..services.logs import LogService  # noqa: E402
from ..services.sensor_broadcast import SensorBroadcastService  # noqa: E402
from ..services.sensor_control import SensorControlService  # noqa: E402
from ..services.sequence import SequenceService  # noqa: E402
from ..services.state import SystemState, SystemStateService  # noqa: E402

# 导入传感器管理器
from sensor import get_sensor_service, set_sensor_logger  # noqa: E402
from sensor.interfaces import SensorService  # noqa: E402


class HardwareManager(MotionFacadeMixin):
    """
    硬件管理器 - 唯一管理单例的入口

    解决"离开界面后运动停止"问题的关键:
    - 单例在initialize()中一次性创建
    - 所有操作通过classmethod访问，不重新实例化
    - 生命周期与FastAPI应用绑定

    新增传感器管理:
    - 集成传感器服务，支持模拟模式
    - 传感器状态广播
    """

    _instance: HardwareManager | None = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls) -> HardwareManager:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return

        self._operation_lock: asyncio.Lock | None = None
        self._operation_lock_loop: asyncio.AbstractEventLoop | None = None
        self._sensor_operation_lock: asyncio.Lock | None = None
        self._sensor_operation_lock_loop: asyncio.AbstractEventLoop | None = None
        self._blocking_serial_lock: threading.Lock = threading.Lock()
        self._exec_timeout: float = 5.0
        self._emergency_timeout: float = 2.0
        self._lock_acquire_timeout: float = 5.0
        self._running: bool = False
        self._shutdown_started: bool = False
        self._shutdown_completed: bool = False
        self._shutdown_state_lock: threading.Lock = threading.Lock()
        self._logger: Logger | None = None
        self._hardware_mode: str = "unknown"
        self._hardware_degraded: bool = False
        self._hardware_degraded_subsystems: list[str] = []
        self._project_root: Path = Path(__file__).parent.parent.parent.parent
        self._broadcast_service: StateBroadcastService = StateBroadcastService()
        self._log_service: LogService = LogService(self._project_root)
        self._sensor_broadcast_service: SensorBroadcastService = SensorBroadcastService()
        self._sequence_service: SequenceService = SequenceService()
        self._state_service: SystemStateService = SystemStateService()

        # 传感器服务（走独立锁路径，避免长操作阻塞运动命令）
        self._sensor_service: SensorService | None = None
        self._sensor_control_service: SensorControlService = SensorControlService(
            self._exec_sensor_async,
            lambda: self._sensor_service,
        )

        self._initialized = True

    def _get_motion_executor(self) -> AsyncExecutor:
        """Lazily build the motion-path executor (tests may bypass __init__)."""
        executor = getattr(self, "_motion_executor", None)
        if executor is None:
            executor = AsyncExecutor(
                lock_getter=self._get_operation_lock,
                logger_getter=lambda: self._logger,
                timeout_getter=lambda: self._exec_timeout,
                lock_acquire_timeout_getter=lambda: getattr(self, "_lock_acquire_timeout", 5.0),
                serialize=True,
                serial_lock_getter=self._get_blocking_serial_lock,
            )
            self._motion_executor = executor
        return executor

    def _get_sensor_executor(self) -> AsyncExecutor:
        """Lazily build the sensor-path executor (tests may bypass __init__)."""
        executor = getattr(self, "_sensor_executor", None)
        if executor is None:
            executor = AsyncExecutor(
                lock_getter=self._get_sensor_operation_lock,
                logger_getter=lambda: self._logger,
                timeout_getter=lambda: self._exec_timeout,
                lock_acquire_timeout_getter=lambda: getattr(self, "_lock_acquire_timeout", 5.0),
                serialize=False,
            )
            self._sensor_executor = executor
        return executor

    def _get_operation_lock(self) -> asyncio.Lock:
        """按当前运行中的事件循环懒加载异步锁。"""
        return get_loop_bound_lock(self, "_operation_lock")

    def _get_sensor_operation_lock(self) -> asyncio.Lock:
        """按当前运行中的事件循环懒加载传感器专用异步锁。"""
        return get_loop_bound_lock(self, "_sensor_operation_lock")

    def _get_blocking_serial_lock(self) -> threading.Lock:
        lock = getattr(self, "_blocking_serial_lock", None)
        if lock is None:
            lock = threading.Lock()
            self._blocking_serial_lock = lock
        return lock

    # ==================== 通用异步包装器 ====================
    async def _run_blocking(
        self,
        func: Callable[..., Any],
        *args: Any,
        timeout: float | None = None,
        op_name: str | None = None,
        serialize: bool = True,
        **kwargs: Any,
    ) -> Any:
        """在线程池中执行阻塞操作，并施加统一超时保护。"""
        return await self._get_motion_executor().run_blocking(
            func,
            *args,
            timeout=timeout,
            op_name=op_name,
            serialize=serialize,
            **kwargs,
        )

    async def _exec_async(
        self,
        func: Callable[..., Any],
        *args: Any,
        timeout: float | None = None,
        use_lock: bool = True,
        op_name: str | None = None,
        serialize: bool = True,
        **kwargs: Any,
    ) -> Any:
        """通用异步执行器 - 默认串行化，必要时可绕过全局锁。"""
        return await self._get_motion_executor().run(
            func,
            *args,
            timeout=timeout,
            use_lock=use_lock,
            op_name=op_name,
            serialize=serialize,
            **kwargs,
        )

    async def _exec_sensor_async(
        self,
        func: Callable[..., Any],
        *args: Any,
        timeout: float | None = None,
        use_lock: bool = True,
        op_name: str | None = None,
        **kwargs: Any,
    ) -> Any:
        """Execute sensor operations under a dedicated sensor lock.

        Sensor commands manage ROS subprocesses and share no resources with the
        CAN hardware path, so they must not hold the motion operation lock.
        Status snapshots may pass use_lock=False for a lock-free read.
        """
        if use_lock:
            op_name = op_name or getattr(func, "__name__", "sensor_operation")
        return await self._get_sensor_executor().run(
            func,
            *args,
            timeout=timeout,
            use_lock=use_lock,
            op_name=op_name,
            **kwargs,
        )

    def request_shutdown(self) -> bool:
        """请求关闭硬件，返回当前调用是否获得了关闭执行权。"""
        with self._shutdown_state_lock:
            self._running = False
            if self._shutdown_started:
                return False
            self._shutdown_started = True
            return True

    def _mark_shutdown_completed(self) -> None:
        with self._shutdown_state_lock:
            self._shutdown_completed = True

    def get_logger(self) -> Logger | None:
        """Return the shared Logger, or None before setup_logging()."""
        return self._logger

    def setup_logging(self, log_dir: str | None = None) -> None:
        """设置日志系统"""
        if log_dir is None:
            # 使用项目根目录作为日志根目录
            log_dir = str(self._project_root / "log_file" / "web")
        self._logger = Logger(log_dir=log_dir, enable_can=True)
        set_damiao_logger(self._logger.module('damiao'))
        set_lift_logger(self._logger.module('lift'))
        set_chassis_logger(self._logger.module('chassis'))
        # 设置编排器日志（与其他模块一致）
        set_orchestrator_logger(self._logger.module('orchestrator'))
        self._sequence_service.set_logger(self._logger.module('hardware'))
        # 设置传感器服务日志
        set_sensor_logger(self._logger.module('sensor'))
        self._logger.module('hardware').info("HardwareManager logging initialized")

    async def initialize(self) -> None:
        """异步初始化 - 关键：这里触发单例创建"""
        async with self._get_operation_lock():
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(None, self._do_initialize)

        self._running = True
        self._broadcast_service.start(self.get_state, self._logger.module('hardware') if self._logger else None)

        # 启动传感器状态广播
        self._sensor_broadcast_service.start(
            self.sensor_status,
            self._logger.module('hardware') if self._logger else None,
        )

    def _do_initialize(self) -> None:
        """同步初始化 - 在线程池中执行，创建单例"""
        policy = resolve_hardware_mode_policy()
        self._hardware_mode = policy.mode
        self._hardware_degraded = False
        self._hardware_degraded_subsystems = []

        configure_chassis_runtime(
            force_simulation=policy.force_simulation,
            auto_sim_fallback=policy.auto_sim_fallback,
        )
        configure_damiao_runtime(
            force_simulation=policy.force_simulation,
            auto_sim_fallback=policy.auto_sim_fallback,
        )
        configure_lift_runtime(
            force_simulation=policy.force_simulation,
            auto_sim_fallback=policy.auto_sim_fallback,
        )

        # 关键：触发单例创建，确保只创建一次
        # 升降单例 - 先设置模式再创建实例（仅在未初始化时）
        self._lift = lift
        try:
            self._lift.set_mode(ControlMode.ABSOLUTE)  # 在创建前设置
        except RuntimeError:
            # 实例已创建，模式已设置，忽略错误
            pass
        self._lift._get_instance()

        self._motors = motors
        self._motors._get_instance()

        self._chassis = chassis
        self._chassis._get_instance()

        if policy.mode == "auto":
            if self._chassis._get_instance().simulation:
                self._hardware_degraded_subsystems.append("chassis")
            if self._motors._get_instance().simulation:
                self._hardware_degraded_subsystems.append("gimbal")
            if self._lift._get_instance().simulation:
                self._hardware_degraded_subsystems.append("lift")
            self._hardware_degraded = bool(self._hardware_degraded_subsystems)

        # 初始化传感器服务
        self._sensor_service = get_sensor_service()

        if self._logger:
            mode = self._sensor_service.mode if self._sensor_service else 'unknown'
            profile = getattr(self._sensor_service, "profile", "unknown") if self._sensor_service else "unknown"
            workspace = getattr(self._sensor_service, "workspace", "unknown") if self._sensor_service else "unknown"
            ros_path = getattr(self._sensor_service, "ros_path", "unknown") if self._sensor_service else "unknown"
            if self._hardware_degraded:
                degraded_text = ", ".join(self._hardware_degraded_subsystems)
                self._logger.module('hardware').warning(
                    f"Hardware mode={self._hardware_mode} degraded=True ({degraded_text})"
                )
            else:
                self._logger.module('hardware').info(
                    f"Hardware mode={self._hardware_mode} degraded=False"
                )
            self._logger.module('hardware').info(
                "HardwareManager: All singletons initialized "
                f"(sensor mode={mode} profile={profile} workspace={workspace} ros_path={ros_path})"
            )

    async def shutdown(self) -> None:
        """关闭硬件"""
        if not self.request_shutdown():
            return

        # 先停止序列：编排器线程可能仍在通过运动控制器下发指令，
        # 必须在关闭硬件前收住，否则会出现对已关闭控制器继续操作
        try:
            await self._sequence_service.stop()
        except Exception as exc:
            # 序列 stop 自带 5s 超时，超时不应阻断硬件关闭流程
            if self._logger:
                self._logger.module('hardware').error(
                    f"Failed to stop sequence during shutdown: {exc}"
                )

        await self._broadcast_service.stop()

        await self._sensor_broadcast_service.stop()

        # 给操作锁加超时，防止被中断的协程持有锁导致死锁
        lock = self._get_operation_lock()
        lock_acquired = False
        try:
            lock_acquired = await asyncio.wait_for(
                lock.acquire(), timeout=self._emergency_timeout
            )
        except asyncio.TimeoutError:
            if self._logger:
                self._logger.module('hardware').warning(
                    "Shutdown: failed to acquire operation lock within timeout, proceeding without it"
                )

        try:
            await self._run_blocking(
                self._do_shutdown,
                timeout=self._exec_timeout,
                op_name="hardware_shutdown",
            )
        finally:
            if lock_acquired:
                lock.release()
            if self._logger:
                self._logger.close()
            self._mark_shutdown_completed()

    def _do_shutdown(self) -> None:
        """同步关闭：逐项隔离异常，任一子系统关闭失败不阻断其余清理。"""

        def _safe_close(name: str, action: Callable[[], Any]) -> None:
            try:
                action()
            except Exception as exc:
                if self._logger:
                    self._logger.module('hardware').error(
                        f"Failed to close {name} during shutdown: {exc}"
                    )

        if getattr(self, "_chassis", None):
            _safe_close("chassis", self._chassis.stop)
        if getattr(self, "_motors", None):
            _safe_close("gimbal", self._motors.close)
        if getattr(self, "_lift", None):
            _safe_close("lift", self._lift.close)
        if getattr(self, "_chassis", None):
            _safe_close("chassis", self._chassis.close)

        # 关闭传感器管理器
        if self._sensor_service:
            _safe_close("sensor service", self._sensor_service.close)

        if self._logger:
            self._logger.module('hardware').info("HardwareManager: All hardware closed")

    # ==================== 序列执行 ====================
    async def start_sequence(
        self,
        sequence_file: str,
        auto_enable: bool = True,
        status_callback: Callable[[dict[str, Any]], Any] | None = None,
    ) -> bool:
        """以原子方式启动后台序列任务。"""
        return await self._sequence_service.start_background(
            sequence_file,
            auto_enable,
            status_callback,
        )

    async def stop_sequence(self) -> None:
        """停止正在运行的序列"""
        await self._sequence_service.stop()

    def is_sequence_running(self) -> bool:
        return self._sequence_service.is_running()

    def get_current_sequence_file(self) -> str | None:
        return self._sequence_service.current_file()

    # ==================== 状态查询 ====================
    async def get_state(self) -> SystemState:
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, self._do_get_state)

    def _do_get_state(self) -> SystemState:
        return self._state_service.build_state(
            self._motors,
            self._lift,
            self._chassis,
            sequence_running=self._sequence_service.is_running(),
            selected_sequence_file=self._sequence_service.current_file(),
        )

    def get_hardware_runtime(self) -> dict[str, Any]:
        return {
            "mode": self._hardware_mode,
            "degraded": self._hardware_degraded,
            "degraded_subsystems": list(self._hardware_degraded_subsystems),
        }

    # ==================== 状态广播 ====================
    def register_callback(self, callback: Callable[[dict[str, Any]], Any]) -> None:
        self._broadcast_service.register_callback(callback)

    def unregister_callback(self, callback: Callable[[dict[str, Any]], Any]) -> None:
        self._broadcast_service.unregister_callback(callback)

    # ==================== 日志访问 ====================
    def get_log_files(self) -> list[dict[str, Any]]:
        return self._log_service.get_log_files()

    def read_log_file(
        self,
        path: str,
        lines: int = 100,
        offset_from_tail: int = 0,
    ) -> list[str]:
        """读取日志文件（安全版本）"""
        return self._log_service.read_log_file(path, lines, offset_from_tail)

    # ==================== 传感器管理 ====================

    async def sensor_start(self) -> bool:
        """启动传感器"""
        return await self._sensor_control_service.start()

    async def sensor_stop(self) -> bool:
        """停止传感器"""
        return await self._sensor_control_service.stop()

    async def sensor_record(self) -> bool:
        """开始录制"""
        return await self._sensor_control_service.record()

    async def sensor_stop_record(self) -> bool:
        """停止录制"""
        return await self._sensor_control_service.stop_record()

    async def sensor_replay(self, bag_file: str | None = None, loop: bool = False) -> bool:
        """开始回放"""
        return await self._sensor_control_service.replay(bag_file, loop)

    async def sensor_stop_replay(self) -> bool:
        """停止回放"""
        return await self._sensor_control_service.stop_replay()

    async def sensor_kill_all(self) -> bool:
        """强制停止所有传感器"""
        return await self._sensor_control_service.kill_all()

    async def sensor_status(self) -> dict[str, Any]:
        """获取传感器状态"""
        return await self._sensor_control_service.status()

    async def get_recording_folders(self) -> list[dict[str, Any]]:
        """获取录制文件夹列表"""
        return await self._sensor_control_service.get_recording_folders()

    async def get_folder_contents(self, folder_name: str) -> dict[str, Any] | None:
        """获取文件夹内容"""
        return await self._sensor_control_service.get_folder_contents(folder_name)

    def register_sensor_callback(self, callback: Callable[[dict[str, Any]], Any]) -> None:
        """注册传感器状态回调"""
        self._sensor_broadcast_service.register_callback(callback)

    def unregister_sensor_callback(self, callback: Callable[[dict[str, Any]], Any]) -> None:
        """注销传感器状态回调"""
        self._sensor_broadcast_service.unregister_callback(callback)


# 全局硬件管理器实例
_hardware_manager: HardwareManager | None = None


def get_hardware_manager() -> HardwareManager:
    """获取硬件管理器单例"""
    global _hardware_manager
    if _hardware_manager is None:
        _hardware_manager = HardwareManager()
    return _hardware_manager
