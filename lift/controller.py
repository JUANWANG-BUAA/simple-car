"""
极简升降控制 - 功能完整版
基于 upDown.py 重构
"""

import struct
import time
import threading
import platform
from typing import Optional, Any, Dict, List
from base import BaseDummyLog, RepeatedLogLimiter
from can_utils import init_can_with_fallback, send_can_frame, throttle_error_log

from .enums import ControlMode
from .config import (
    CanId,
    SDOCommands,
    ControlParams,
    CAN_CHANNEL,
    BITRATE,
    PositionLimits,
)


class _DummyLog(BaseDummyLog):
    """Lift-specific fallback logger."""

    def __init__(self):
        super().__init__("[Lift]")

    def state(self, **kwargs):
        if "target_pos" in kwargs:
            print(
                f"{self.GREEN}{self._prefix} Position reached: "
                f"{kwargs['target_pos'] / 1000000:.3f}m "
                f"({kwargs['target_pos']} pulses){self.RESET}"
            )
        elif "position" in kwargs:
            print(
                f"{self.BLUE}{self._prefix} Pos: {kwargs['position'] / 1000000:.3f}m "
                f"Speed: {kwargs.get('speed', 0)} pps{self.RESET}"
            )


class LiftController:
    """
    升降控制器 - 功能完整

    功能:
    - 相对/绝对位置模式初始化
    - 上升/下降到位检测(闭环验证)
    - 位置查询
    - 停止控制
    - SDO帧构建
    - 仿真模式支持
    """

    def __init__(
        self,
        channel=CAN_CHANNEL,
        bitrate=BITRATE,
        mode=ControlMode.ABSOLUTE,
        default_speed=ControlParams.SPEED_DEFAULT,
        simulation: Optional[bool] = None,
        auto_sim_fallback: bool = True,
        logger: Optional[Any] = None,
    ):
        self.channel = channel
        self.bitrate = bitrate
        self.mode = mode
        self.default_speed = max(
            ControlParams.SPEED_MIN, min(ControlParams.SPEED_MAX, default_speed)
        )
        self.auto_sim_fallback = auto_sim_fallback

        self._running = threading.Event()
        self._lock = threading.RLock()  # 可重入锁，防止同线程死锁
        self._query_response_event = threading.Event()
        self._last_recv_error_log = 0.0

        # 位置状态
        self._position = 0
        self._target_position = 0
        self._speed = 0  # 实际速度(脉冲/秒)，仿真模式用

        # 驱动器状态
        self._enabled = False  # True: 使能, False: 失能

        # 日志接口
        self.log = logger if logger else _DummyLog()
        self._command_log_limiter = RepeatedLogLimiter(interval=1.5)

        # 模拟模式开关：未指定时，桌面开发机自动启用仿真
        self.simulation = (
            platform.system() in {"Windows", "Darwin"}
            if simulation is None
            else bool(simulation)
        )

        if self.simulation:
            self.bus = None
            self._running.set()
            self._sim_thread = threading.Thread(target=self._sim_loop, daemon=True)
            self._sim_thread.start()
        else:
            self.bus, fallback = init_can_with_fallback(
                channel, bitrate, self.auto_sim_fallback, self.log,
            )
            if fallback:
                self.simulation = True
            self._running.set()
            if self.simulation:
                self._sim_thread = threading.Thread(target=self._sim_loop, daemon=True)
                self._sim_thread.start()
            else:
                self._recv_thread = threading.Thread(
                    target=self._recv_loop, daemon=True
                )
                self._recv_thread.start()

        self._init_driver()

    def _init_driver(self):
        """初始化驱动器"""
        init_frames = (
            SDOCommands.INIT_ABSOLUTE
            if self.mode == ControlMode.ABSOLUTE
            else SDOCommands.INIT_RELATIVE
        )

        for frame in init_frames:
            self._send_frame(CanId.TX_SDO_ID, frame)
            time.sleep(ControlParams.INIT_FRAME_DELAY)

        self._send_speed_frame(self.default_speed)
        time.sleep(ControlParams.INIT_FRAME_DELAY)

        with self._lock:
            self._enabled = True

        self.log.info(f"Initialized (mode={'ABS' if self.mode else 'REL'})")

    def _build_speed_frame(self, speed):
        """构建速度设置帧"""
        speed = max(ControlParams.SPEED_MIN, min(ControlParams.SPEED_MAX, speed))
        speed_bytes = struct.pack("<H", speed)
        return [0x23, 0x80, 0x60, 0x00, speed_bytes[0], speed_bytes[1], 0x00, 0x00]

    def _build_move_frame(self, distance):
        """构建移动距离帧"""
        data = [0x23, 0x7A, 0x60, 0x00]
        dist_bytes = struct.pack("<i", distance)
        data.extend(dist_bytes)
        return data

    def _send_speed_frame(self, speed):
        """发送速度设置帧"""
        frame = self._build_speed_frame(speed)
        return self._send_frame(CanId.TX_SDO_ID, frame)

    def _send_move_frame(self, distance):
        """发送移动帧"""
        frame = self._build_move_frame(distance)
        return self._send_frame(CanId.TX_SDO_ID, frame)

    def _send_frame(self, can_id, data):
        return send_can_frame(self.bus, self.log, can_id, data, extended=False)

    def _start_runtime_thread(self):
        self._running.set()
        if self.simulation:
            self._sim_thread = threading.Thread(target=self._sim_loop, daemon=True)
            self._sim_thread.start()
            return

        self._recv_thread = threading.Thread(target=self._recv_loop, daemon=True)
        self._recv_thread.start()

    def _join_runtime_thread(self):
        self._running.clear()
        thread = getattr(self, "_sim_thread" if self.simulation else "_recv_thread", None)
        if thread:
            thread.join(timeout=1.0)

    def _build_recover_result(
        self,
        level: str,
        success: bool,
        steps: List[Dict[str, Any]],
        position: Optional[int] = None,
    ):
        if position is None:
            position = self.get_position()
        return {
            "success": bool(success),
            "level": level,
            "simulation": bool(self.simulation),
            "enabled": self.is_enabled(),
            "position": position,
            "position_mm": position / 10000 if position is not None else None,
            "steps": steps,
        }

    def recover_driver(self):
        """Recover the lift driver protocol without cutting holding current."""
        self.log.warning("Lift driver recovery requested")
        steps: List[Dict[str, Any]] = []

        stop_ok = bool(self.stop())
        steps.append({"name": "stop", "success": stop_ok})

        self._init_driver()
        steps.append({"name": "init_driver", "success": True})

        position = self.query()
        query_ok = position is not None
        steps.append({"name": "query", "success": query_ok})

        success = query_ok and self.is_enabled()
        if success:
            self.log.info("Lift driver recovery completed")
        else:
            self.log.error("Lift driver recovery failed")
        return self._build_recover_result("driver", success, steps, position)

    def recover_bus(self):
        """Recover by rebuilding the CAN bus and restarting the feedback thread."""
        self.log.warning("Lift CAN bus recovery requested")
        steps: List[Dict[str, Any]] = []

        stop_ok = bool(self.stop())
        steps.append({"name": "stop", "success": stop_ok})

        self._join_runtime_thread()
        steps.append({"name": "stop_feedback_thread", "success": True})

        if self.bus:
            self.bus.shutdown()
        self.bus = None
        steps.append({"name": "shutdown_bus", "success": True})

        if not self.simulation:
            self.bus, fallback = init_can_with_fallback(
                self.channel, self.bitrate, self.auto_sim_fallback, self.log
            )
            if fallback:
                self.simulation = True
            steps.append({"name": "init_bus", "success": self.bus is not None or self.simulation})
        else:
            steps.append({"name": "init_bus", "success": True})

        self._start_runtime_thread()
        steps.append({"name": "start_feedback_thread", "success": True})

        self._init_driver()
        steps.append({"name": "init_driver", "success": True})

        position = self.query()
        query_ok = position is not None
        steps.append({"name": "query", "success": query_ok})

        success = query_ok and self.is_enabled()
        if success:
            self.log.info("Lift CAN bus recovery completed")
        else:
            self.log.error("Lift CAN bus recovery failed")
        return self._build_recover_result("bus", success, steps, position)

    def _recv_loop(self):
        """CAN接收线程 - 同时处理定时查询"""
        last_query_time = 0
        query_interval = 0.5  # 每500ms查询一次

        while self._running.is_set():
            try:
                # 定时发送查询命令
                current_time = time.time()
                if current_time - last_query_time >= query_interval:
                    if self.bus:
                        self._send_frame(CanId.TX_SDO_ID, SDOCommands.QUERY)
                    last_query_time = current_time

                # 接收反馈（非阻塞，超时100ms）
                msg = self.bus.recv(0.1) if self.bus else None
                if msg and msg.arbitration_id == CanId.RX_SDO_ID:
                    self.log.can_rx(msg.arbitration_id, bytes(msg.data))
                    self._process_frame(msg)
            except Exception as e:
                self._last_recv_error_log = throttle_error_log(
                    self.log, self._last_recv_error_log,
                    f"CAN receive loop error: {e}",
                )
                time.sleep(0.05)

    def _sim_loop(self):
        """仿真模式：后台线程更新位置"""
        dt = 0.01
        self.log.info("Simulation mode active")

        last_status_time = time.time()

        while self._running.is_set():
            with self._lock:
                if self._speed != 0:
                    self._position += int(self._speed * dt)
                    self._position = max(
                        PositionLimits.MIN_POSITION_PULSE,
                        min(PositionLimits.MAX_POSITION_PULSE, self._position),
                    )

                    # 检查是否到达目标
                    if self._speed > 0 and self._position >= self._target_position:
                        self._position = self._target_position
                        self._speed = 0
                        self.log.state(
                            position_mm=self._position / 10000,
                            position_m=self._position / 10000000,
                            status="ARRIVED_UP",
                        )
                        self.log.info(
                            f"Arrived at target: {self._position / 10000000:.3f}m (UP)"
                        )
                    elif self._speed < 0 and self._position <= self._target_position:
                        self._position = self._target_position
                        self._speed = 0
                        self.log.state(
                            position_mm=self._position / 10000,
                            position_m=self._position / 10000000,
                            status="ARRIVED_DOWN",
                        )
                        self.log.info(
                            f"Arrived at target: {self._position / 10000000:.3f}m (DOWN)"
                        )

            # 每2秒记录一次状态（降低频率）
            current_time = time.time()
            if current_time - last_status_time >= 2.0:
                with self._lock:
                    status = "MOVING" if self._speed != 0 else "IDLE"
                    direction = (
                        "UP"
                        if self._speed > 0
                        else ("DOWN" if self._speed < 0 else "STOP")
                    )
                    self.log.state(
                        position_mm=self._position / 10000,
                        position_m=self._position / 10000000,
                        speed_pps=int(self._speed),
                        direction=direction,
                        status=status,
                    )
                    if self._speed != 0:
                        self.log.info(
                            f"Moving {direction}: {self._position / 10000000:.3f}m"
                        )
                last_status_time = current_time

            time.sleep(dt)

    def _start_sim_motion(self, target, speed_param):
        """启动仿真运动

        Args:
            target: 目标位置(脉冲)
            speed_param: 速度参数(1-1200)
        """
        with self._lock:
            if not self._enabled:
                self.log.warning("Ignored simulated motion command while driver is disabled")
                self._speed = 0
                self._target_position = self._position
                return False
            prev_speed = self._speed
            self._target_position = target
            # 速度参数转实际速度：speed_param * 100 pps
            actual_speed = speed_param * 100
            # 根据方向设置速度符号
            if target > self._position:
                self._speed = actual_speed  # 上升
            elif target < self._position:
                self._speed = -actual_speed  # 下降
            else:
                self._speed = 0

            if prev_speed == 0 and self._speed != 0:
                self.log.info(
                    f"Starting motion to {target / 10000:.1f}mm "
                    f"from {self._position / 10000:.1f}mm"
                )
        return True

    def _ensure_motion_enabled(self, action: str) -> bool:
        """运动前检查驱动器是否处于使能状态。"""
        with self._lock:
            enabled = self._enabled
        if enabled:
            return True
        self.log.error(f"Cannot {action}: lift driver is disabled")
        return False

    def _process_frame(self, msg):
        """处理反馈帧"""
        d = msg.data
        if len(d) >= 8 and d[0] == 0x43 and d[1] == 0x64 and d[2] == 0x60:
            with self._lock:
                self._position = int.from_bytes(d[4:8], byteorder="little", signed=True)
            self._query_response_event.set()

    def query(self, timeout=ControlParams.QUERY_TIMEOUT):
        """查询当前位置

        Returns:
            当前位置(脉冲)，失败返回None
        """
        if self.simulation:
            with self._lock:
                return self._position

        self._query_response_event.clear()
        self._send_frame(CanId.TX_SDO_ID, SDOCommands.QUERY)

        if not self._running.is_set():
            return None

        if not self._query_response_event.wait(timeout):
            return None

        with self._lock:
            return self._position

    def up(self, distance=100000, speed=None):
        """上升

        Args:
            distance: 上升距离(脉冲)，默认100000
            speed: 速度参数(1-1200)，None使用默认值
        """
        if not self._ensure_motion_enabled("move up"):
            return False

        distance = max(ControlParams.DISTANCE_MIN, distance)
        speed = speed if speed else self.default_speed

        # 先查询当前位置
        start_pos = self.query()
        if start_pos is None:
            self.log.error("Query failed before up")
            return

        target = start_pos + distance
        # 限制最大位置
        target = min(target, PositionLimits.MAX_POSITION_PULSE)

        with self._lock:
            self._target_position = target

        if speed != self.default_speed:
            self._send_speed_frame(speed)
            time.sleep(0.1)

        if self.mode == ControlMode.RELATIVE:
            self._send_move_frame(distance)
        else:  # ABSOLUTE
            self._send_move_frame(target)

        # 仿真模式：启动运动
        if self.simulation:
            if not self._start_sim_motion(target, speed):
                return False

        self.log.info(f"Up: {start_pos} -> {target} (dist: {distance})")
        return True

    def down(self, distance=100000, speed=None):
        """下降

        支持下降到负位置（零位以下），最低可到 -500mm

        Args:
            distance: 下降距离(脉冲)，默认100000
            speed: 速度参数(1-1200)，None使用默认值
        """
        if not self._ensure_motion_enabled("move down"):
            return False

        distance = max(ControlParams.DISTANCE_MIN, distance)
        speed = speed if speed else self.default_speed

        # 先查询当前位置
        start_pos = self.query()
        if start_pos is None:
            self.log.error("Query failed before down")
            return

        target = start_pos - distance
        # 限制最小位置（支持负位置）
        target = max(target, PositionLimits.MIN_POSITION_PULSE)

        with self._lock:
            self._target_position = target

        if speed != self.default_speed:
            self._send_speed_frame(speed)
            time.sleep(0.1)

        if self.mode == ControlMode.RELATIVE:
            self._send_move_frame(-distance)
        else:  # ABSOLUTE
            self._send_move_frame(target)

        # 仿真模式：启动运动
        if self.simulation:
            if not self._start_sim_motion(target, speed):
                return False

        self.log.info(f"Down: {start_pos} -> {target} (dist: {distance})")
        return True

    def move_to(self, position, speed=None):
        """移动到绝对位置

        支持负位置，范围: -500mm 到 1000mm

        Args:
            position: 目标位置(脉冲)，范围: -5,000,000 到 10,000,000
            speed: 速度参数(1-1200)，None使用默认值
        """
        if self.mode != ControlMode.ABSOLUTE:
            self.log.error("move_to requires absolute mode")
            return False

        if not self._ensure_motion_enabled("move to target"):
            return False

        # 限制位置范围（支持负位置）
        position = max(
            PositionLimits.MIN_POSITION_PULSE,
            min(PositionLimits.MAX_POSITION_PULSE, position),
        )

        speed = speed if speed else self.default_speed

        with self._lock:
            self._target_position = position

        if speed != self.default_speed:
            self._send_speed_frame(speed)
            time.sleep(0.1)

        self._send_move_frame(position)

        # 仿真模式：启动运动
        if self.simulation:
            if not self._start_sim_motion(position, speed):
                return False

        limiter = getattr(self, "_command_log_limiter", None)
        if limiter is None:
            limiter = RepeatedLogLimiter(interval=1.5)
            self._command_log_limiter = limiter
        log_key = (int(position), int(speed))
        should_log, suppressed = limiter.check("move_to", log_key)
        if should_log:
            suffix = f" (suppressed {suppressed} repeats)" if suppressed else ""
            self.log.info(
                f"Move to: {position / 10000:.1f}mm (speed: {speed}){suffix}"
            )
        return True

    def stop(self):
        """停止运动"""
        with self._lock:
            enabled = self._enabled
            current_pos = self._position
            was_moving = self._speed != 0
            self._speed = 0
            self._target_position = current_pos

        if not enabled:
            self.log.warning("Lift stop requested while driver is disabled; no hold-stop command sent")
            return False

        # 显式下发"保持当前位置"指令以终止当前运动
        if self.mode == ControlMode.ABSOLUTE:
            self._send_move_frame(current_pos)
        else:
            self._send_move_frame(0)
        self._send_frame(CanId.TX_SDO_ID, SDOCommands.QUERY)
        self.log.info("Stopped")
        return True

    def enable(self):
        """使能驱动器（重新初始化，不关闭CAN连接）

        用于CAN失效后手动重启驱动器。
        """
        self._init_driver()
        with self._lock:
            self._enabled = True
        self.log.info("Driver enabled (reinitialized)")
        return True

    def disable(self):
        """禁用驱动器（切断电机电流，消除嗡嗡声）

        警告：禁用后电机失去保持力，升降平台可能因重力下滑！
        仅在确定安全或关闭系统前使用。
        """
        # 发送控制字 0x6040 = 0x0000 禁用驱动器
        disable_frame = [0x2B, 0x40, 0x60, 0x00, 0x00, 0x00, 0x00, 0x00]
        self._send_frame(CanId.TX_SDO_ID, disable_frame)
        with self._lock:
            self._enabled = False
            self._speed = 0
            self._target_position = self._position
        self.log.info("Driver disabled (current off)")
        return True

    def home(self):
        """回零位（移动到位置0）

        绝对模式：直接移动到位置0
        相对模式：查询当前位置，然后向下移动相同距离
        """
        self.log.info("Homing to position 0...")
        if self.mode == ControlMode.ABSOLUTE:
            self.move_to(0, self.default_speed)
        else:
            # 相对模式下，先查询当前位置，然后向下移动相同距离
            current = self.query()
            if current is not None and current > 0:
                # 修复：相对模式下调用 down() 而不是 move_to()
                self.down(current, self.default_speed)
            elif current is None:
                self.log.error("Cannot home: query failed")
            else:
                self.log.info("Already at home position")

    def get_position(self):
        """获取缓存的当前位置(脉冲)"""
        with self._lock:
            return self._position

    def get_target(self):
        """获取目标位置(脉冲)"""
        with self._lock:
            return self._target_position

    def is_enabled(self):
        """获取驱动器使能状态

        Returns:
            True: 驱动器已使能
            False: 驱动器已失能
        """
        with self._lock:
            return self._enabled

    def close(self, disable_on_close=False):
        """关闭控制器

        Args:
            disable_on_close: 关闭前是否禁用驱动器（切断电流，消除嗡嗡声）

        关闭顺序：
        1. 先发送 stop，使平台进入“保持当前位置”的安全停止态。
        2. 如有需要，再执行 disable 切断电流。
        3. 最后结束线程并关闭总线。
        """
        self.stop()

        # stop 后再 disable，避免运动中直接失能导致平台失去保持力
        if disable_on_close and not self.simulation:
            self.disable()
            time.sleep(0.1)

        self._running.clear()
        if self.simulation:
            if hasattr(self, "_sim_thread"):
                self._sim_thread.join(timeout=1.0)
        else:
            self._recv_thread.join(timeout=1.0)
            if self.bus:
                self.bus.shutdown()
        self.log.info("Closed")
