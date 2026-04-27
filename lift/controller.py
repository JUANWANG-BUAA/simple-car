"""
极简升降控制 - 功能完整版
基于 upDown.py 重构
"""

import struct
import time
import threading
import platform
from typing import Optional, Any
from can import Bus, Message

from .enums import ControlMode
from .config import (
    CanId,
    SDOCommands,
    ControlParams,
    CAN_CHANNEL,
    BITRATE,
    PositionLimits,
)


class _DummyLog:
    """虚拟日志 - 无日志时使用彩色print"""

    # ANSI 颜色代码
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BLUE = "\033[94m"
    DIM = "\033[2m"
    RESET = "\033[0m"

    def info(self, msg):
        print(f"{self.CYAN}[Lift] {self.RESET}{msg}")

    def debug(self, msg):
        print(f"{self.DIM}[Lift] {msg}{self.RESET}")

    def warning(self, msg):
        print(f"{self.YELLOW}[Lift WARN] {self.RESET}{msg}")

    def error(self, msg):
        print(f"{self.RED}[Lift ERR] {self.RESET}{msg}")

    def state(self, **kwargs):
        if "target_pos" in kwargs:
            print(
                f"{self.GREEN}[Lift] Position reached: "  # noqa: E501
                f"{kwargs['target_pos'] / 1000000:.3f}m "
                f"({kwargs['target_pos']} pulses){self.RESET}"
            )
        elif "position" in kwargs:
            print(
                f"{self.BLUE}[Lift] Pos: {kwargs['position'] / 1000000:.3f}m "  # noqa: E501
                f"Speed: {kwargs.get('speed', 0)} pps{self.RESET}"
            )

    def sensor(self, **kwargs):
        pass

    def can_tx(self, can_id, data):
        print(f"{self.DIM}[Lift] TX 0x{can_id:03X} {data.hex().upper()}{self.RESET}")

    def can_rx(self, can_id, data):
        print(f"{self.DIM}[Lift] RX 0x{can_id:03X} {data.hex().upper()}{self.RESET}")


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

        # 模拟模式开关：未指定时，Windows下自动启用仿真
        self.simulation = (
            platform.system() == "Windows" if simulation is None else bool(simulation)
        )

        if self.simulation:
            self._running.set()
            self._sim_thread = threading.Thread(target=self._sim_loop, daemon=True)
            self._sim_thread.start()
        else:
            try:
                # 初始化CAN
                import subprocess

                # 检查CAN接口是否存在
                result = subprocess.run(
                    ["ip", "link", "show", channel], capture_output=True, text=True
                )
                if result.returncode != 0:
                    raise RuntimeError(f"CAN interface {channel} not found")

                # 配置CAN接口
                subprocess.run(
                    ["sudo", "ip", "link", "set", channel, "down"],
                    capture_output=True,
                    timeout=5,
                )
                time.sleep(0.1)
                subprocess.run(
                    ["sudo", "ip", "link", "set", channel, "type", "can", "bitrate", str(bitrate)],
                    capture_output=True,
                    timeout=5,
                )
                time.sleep(0.1)
                subprocess.run(
                    ["sudo", "ip", "link", "set", channel, "up"],
                    capture_output=True,
                    timeout=5,
                )
                time.sleep(0.3)

                # 尝试创建CAN总线连接
                self.bus = Bus(channel=channel, bitrate=bitrate, bustype="socketcan")
                self.log.info(f"CAN {channel} @ {bitrate}bps")

                self._running.set()
                self._recv_thread = threading.Thread(
                    target=self._recv_loop, daemon=True
                )
                self._recv_thread.start()

            except Exception as e:
                if not self.auto_sim_fallback:
                    raise RuntimeError(f"CAN initialization failed: {e}") from e
                # CAN初始化失败，自动切换到仿真模式
                self.log.warning(f"CAN initialization failed: {e}")
                self.log.info("Auto-switching to simulation mode")
                self.simulation = True
                self.bus = None
                self._running.set()
                self._sim_thread = threading.Thread(target=self._sim_loop, daemon=True)
                self._sim_thread.start()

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
        """发送CAN帧"""
        self.log.can_tx(can_id, bytes(data))
        if self.simulation:
            return True
        try:
            msg = Message(arbitration_id=can_id, data=data, is_extended_id=False)
            self.bus.send(msg)
            return True
        except Exception as e:
            self.log.error(f"Send failed: {e}")
            return False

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
                now = time.time()
                if now - self._last_recv_error_log >= 1.0:
                    self.log.warning(f"CAN receive loop error: {e}")
                    self._last_recv_error_log = now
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

        self.log.debug(f"Move to: {position} (speed: {speed})")
        return True

    def stop(self):
        """停止运动"""
        with self._lock:
            enabled = self._enabled
            current_pos = self._position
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
