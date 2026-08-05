"""Lift controller with relative/absolute position control and simulation support."""
from __future__ import annotations
import struct
import time
import threading
import platform
from typing import Any
from can import BusABC, Message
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

    def __init__(self) -> None:
        super().__init__("[Lift]")


class LiftController:
    """Lift controller with relative/absolute position modes and simulation support."""

    def __init__(
        self,
        channel: str = CAN_CHANNEL,
        bitrate: int = BITRATE,
        mode: ControlMode = ControlMode.ABSOLUTE,
        default_speed: int = ControlParams.SPEED_DEFAULT,
        simulation: bool | None = None,
        auto_sim_fallback: bool = True,
        logger: Any | None = None,
    ) -> None:
        self.channel: str = channel
        self.bitrate: int = bitrate
        self.mode: ControlMode = mode
        self.default_speed: int = max(
            ControlParams.SPEED_MIN, min(ControlParams.SPEED_MAX, default_speed)
        )
        self.auto_sim_fallback: bool = auto_sim_fallback

        self._running: threading.Event = threading.Event()
        self._lock: threading.RLock = threading.RLock()
        self._query_response_event: threading.Event = threading.Event()
        self._last_recv_error_log: float = 0.0

        self._position: int = 0
        self._target_position: int = 0
        self._speed: int = 0
        # 驱动器会驻留上次下发的速度；记录上次实际发送成功的速度值，避免漏发/重发
        self._last_sent_speed: int | None = None

        self._enabled: bool = False

        self.log: Any = logger if logger else _DummyLog()
        self._command_log_limiter: RepeatedLogLimiter = RepeatedLogLimiter(interval=1.5)

        self.simulation: bool = (
            platform.system() in {"Windows", "Darwin"}
            if simulation is None
            else bool(simulation)
        )

        self.bus: BusABC | None
        if self.simulation:
            self.bus = None
            self._running.set()
            self._sim_thread: threading.Thread = threading.Thread(target=self._sim_loop, daemon=True)
            self._sim_thread.start()
        else:
            self.bus, fallback = init_can_with_fallback(
                channel, bitrate, self.auto_sim_fallback, self.log,
            )
            if fallback:
                self.simulation = True
            self._running.set()
            if self.simulation:
                self._sim_thread: threading.Thread = threading.Thread(target=self._sim_loop, daemon=True)
                self._sim_thread.start()
            else:
                self._recv_thread: threading.Thread = threading.Thread(
                    target=self._recv_loop, daemon=True
                )
                self._recv_thread.start()

        self._init_driver()

    def _init_driver(self) -> bool:
        """Send mode init frames and the default speed frame.

        Returns:
            ``True`` only if every init/speed frame was sent successfully.
        """
        init_frames = (
            SDOCommands.INIT_ABSOLUTE
            if self.mode == ControlMode.ABSOLUTE
            else SDOCommands.INIT_RELATIVE
        )

        ok = True
        for frame in init_frames:
            ok = self._send_frame(CanId.TX_SDO_ID, frame) and ok
            time.sleep(ControlParams.INIT_FRAME_DELAY)

        if self._send_speed_frame(self.default_speed):
            self._last_sent_speed = self.default_speed
        else:
            ok = False
        time.sleep(ControlParams.INIT_FRAME_DELAY)

        # 使能状态必须反映初始化帧的实际发送结果：发送失败时不能谎称已使能
        with self._lock:
            self._enabled = ok

        self.log.info(f"Initialized (mode={'ABS' if self.mode else 'REL'})")
        return ok

    def _build_speed_frame(self, speed: int) -> list[int]:
        speed = max(ControlParams.SPEED_MIN, min(ControlParams.SPEED_MAX, speed))
        speed_bytes = struct.pack("<H", speed)
        return [0x23, 0x80, 0x60, 0x00, speed_bytes[0], speed_bytes[1], 0x00, 0x00]

    def _build_move_frame(self, distance: int) -> list[int]:
        data: list[int] = [0x23, 0x7A, 0x60, 0x00]
        dist_bytes = struct.pack("<i", distance)
        data.extend(dist_bytes)
        return data

    def _send_speed_frame(self, speed: int) -> bool:
        frame = self._build_speed_frame(speed)
        return self._send_frame(CanId.TX_SDO_ID, frame)

    def _send_move_frame(self, distance: int) -> bool:
        frame = self._build_move_frame(distance)
        return self._send_frame(CanId.TX_SDO_ID, frame)

    def _send_frame(self, can_id: int, data: list[int]) -> bool:
        return send_can_frame(self.bus, self.log, can_id, data, extended=False)

    def _start_runtime_thread(self) -> None:
        self._running.set()
        if self.simulation:
            self._sim_thread: threading.Thread = threading.Thread(target=self._sim_loop, daemon=True)
            self._sim_thread.start()
            return

        self._recv_thread: threading.Thread = threading.Thread(target=self._recv_loop, daemon=True)
        self._recv_thread.start()

    def _join_runtime_thread(self) -> None:
        self._running.clear()
        thread = getattr(self, "_sim_thread" if self.simulation else "_recv_thread", None)
        if thread:
            thread.join(timeout=1.0)

    def _build_recover_result(
        self,
        level: str,
        success: bool,
        steps: list[dict[str, Any]],
        position: int | None = None,
    ) -> dict[str, Any]:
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

    def recover_driver(self) -> dict[str, Any]:
        """Recover lift driver protocol without rebuilding CAN."""
        self.log.warning("Lift driver recovery requested")
        steps: list[dict[str, Any]] = []

        stop_ok = bool(self.stop())
        steps.append({"name": "stop", "success": stop_ok})

        # 初始化帧发送失败必须反映到步骤结果，不能硬编码 True
        init_ok = bool(self._init_driver())
        steps.append({"name": "init_driver", "success": init_ok})

        position = self.query()
        query_ok = position is not None
        steps.append({"name": "query", "success": query_ok})

        success = query_ok and self.is_enabled()
        if success:
            self.log.info("Lift driver recovery completed")
        else:
            self.log.error("Lift driver recovery failed")
        return self._build_recover_result("driver", success, steps, position)

    def recover_bus(self) -> dict[str, Any]:
        """Recover by rebuilding CAN bus and restarting feedback thread."""
        self.log.warning("Lift CAN bus recovery requested")
        steps: list[dict[str, Any]] = []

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

        # 初始化帧发送失败必须反映到步骤结果，不能硬编码 True
        init_ok = bool(self._init_driver())
        steps.append({"name": "init_driver", "success": init_ok})

        position = self.query()
        query_ok = position is not None
        steps.append({"name": "query", "success": query_ok})

        success = query_ok and self.is_enabled()
        if success:
            self.log.info("Lift CAN bus recovery completed")
        else:
            self.log.error("Lift CAN bus recovery failed")
        return self._build_recover_result("bus", success, steps, position)

    def _recv_loop(self) -> None:
        last_query_time = 0.0
        query_interval = 0.5

        while self._running.is_set():
            try:
                current_time = time.time()
                if current_time - last_query_time >= query_interval:
                    if self.bus:
                        self._send_frame(CanId.TX_SDO_ID, SDOCommands.QUERY)
                    last_query_time = current_time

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

    def _sim_loop(self) -> None:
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

    def _start_sim_motion(self, target: int, speed_param: int) -> bool:
        with self._lock:
            if not self._enabled:
                self.log.warning("Ignored simulated motion command while driver is disabled")
                self._speed = 0
                self._target_position = self._position
                return False
            prev_speed = self._speed
            self._target_position = target
            actual_speed = speed_param * 100
            if target > self._position:
                self._speed = actual_speed
            elif target < self._position:
                self._speed = -actual_speed
            else:
                self._speed = 0

            if prev_speed == 0 and self._speed != 0:
                self.log.info(
                    f"Starting motion to {target / 10000:.1f}mm "
                    f"from {self._position / 10000:.1f}mm"
                )
        return True

    def _ensure_motion_enabled(self, action: str) -> bool:
        with self._lock:
            enabled = self._enabled
        if enabled:
            return True
        self.log.error(f"Cannot {action}: lift driver is disabled")
        return False

    def _process_frame(self, msg: Message) -> None:
        d = msg.data
        if len(d) >= 8 and d[0] == 0x43 and d[1] == 0x64 and d[2] == 0x60:
            with self._lock:
                self._position = int.from_bytes(d[4:8], byteorder="little", signed=True)
            self._query_response_event.set()

    def query(self, timeout: float = ControlParams.QUERY_TIMEOUT) -> int | None:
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

    def up(self, distance: int = 100000, speed: int | None = None) -> bool:
        """Move up by ``distance`` pulses.

        Returns:
            ``True`` only if every frame involved (speed + move) was sent.
            ``False`` for non-positive distance, disabled driver, or send failure.
        """
        if not self._ensure_motion_enabled("move up"):
            return False

        if distance <= 0:
            self.log.error(f"Up distance must be positive, got {distance}")
            return False
        speed = speed if speed else self.default_speed

        start_pos = self.query()
        if start_pos is None:
            self.log.error("Query failed before up")
            return False

        target = start_pos + distance
        target = min(target, PositionLimits.MAX_POSITION_PULSE)

        with self._lock:
            self._target_position = target

        ok = True
        # 仅在本次速度与上次实际下发不同才重发速度帧（驱动器驻留上次速度）
        if speed != self._last_sent_speed:
            if self._send_speed_frame(speed):
                self._last_sent_speed = speed
            else:
                ok = False
            time.sleep(0.1)

        if self.mode == ControlMode.RELATIVE:
            ok = self._send_move_frame(distance) and ok
        else:
            ok = self._send_move_frame(target) and ok

        if self.simulation:
            if not self._start_sim_motion(target, speed):
                return False

        self.log.info(f"Up: {start_pos} -> {target} (dist: {distance})")
        return ok

    def down(self, distance: int = 100000, speed: int | None = None) -> bool:
        """Move down by ``distance`` pulses.

        Returns:
            ``True`` only if every frame involved (speed + move) was sent.
            ``False`` for non-positive distance, disabled driver, or send failure.
        """
        if not self._ensure_motion_enabled("move down"):
            return False

        if distance <= 0:
            self.log.error(f"Down distance must be positive, got {distance}")
            return False
        speed = speed if speed else self.default_speed

        start_pos = self.query()
        if start_pos is None:
            self.log.error("Query failed before down")
            return False

        target = start_pos - distance
        target = max(target, PositionLimits.MIN_POSITION_PULSE)

        with self._lock:
            self._target_position = target

        ok = True
        # 仅在本次速度与上次实际下发不同才重发速度帧（驱动器驻留上次速度）
        if speed != self._last_sent_speed:
            if self._send_speed_frame(speed):
                self._last_sent_speed = speed
            else:
                ok = False
            time.sleep(0.1)

        if self.mode == ControlMode.RELATIVE:
            ok = self._send_move_frame(-distance) and ok
        else:
            ok = self._send_move_frame(target) and ok

        if self.simulation:
            if not self._start_sim_motion(target, speed):
                return False

        self.log.info(f"Down: {start_pos} -> {target} (dist: {distance})")
        return ok

    def move_to(self, position: int, speed: int | None = None) -> bool:
        """Move to an absolute ``position`` (pulses).

        Returns:
            ``True`` only if every frame involved (speed + move) was sent.
        """
        if self.mode != ControlMode.ABSOLUTE:
            self.log.error("move_to requires absolute mode")
            return False

        if not self._ensure_motion_enabled("move to target"):
            return False

        position = max(
            PositionLimits.MIN_POSITION_PULSE,
            min(PositionLimits.MAX_POSITION_PULSE, position),
        )

        speed = speed if speed else self.default_speed

        with self._lock:
            self._target_position = position

        ok = True
        # 仅在本次速度与上次实际下发不同才重发速度帧（驱动器驻留上次速度）
        if speed != self._last_sent_speed:
            if self._send_speed_frame(speed):
                self._last_sent_speed = speed
            else:
                ok = False
            time.sleep(0.1)

        ok = self._send_move_frame(position) and ok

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
        return ok

    def stop(self) -> bool:
        """Stop and hold the current position.

        Warning: RELATIVE mode has no halt/controlword stop frame defined in
        ``SDOCommands``, so stop falls back to a "relative move 0" request —
        the driver may not abort an in-progress segment reliably.

        Returns:
            ``True`` only if the hold frame and query frame were sent.
        """
        with self._lock:
            enabled = self._enabled
            current_pos = self._position
            self._speed = 0
            self._target_position = current_pos

        if not enabled:
            self.log.warning("Lift stop requested while driver is disabled; no hold-stop command sent")
            return False

        if self.mode == ControlMode.ABSOLUTE:
            ok = self._send_move_frame(current_pos)
        else:
            # RELATIVE 模式：协议（config.SDOCommands）未定义 controlword halt 停止帧，
            # 只能发"相对移动 0"请驱动器保持；对进行中的相对段不一定可靠，勿凭空造协议帧
            ok = self._send_move_frame(0)
        ok = self._send_frame(CanId.TX_SDO_ID, SDOCommands.QUERY) and ok
        self.log.info("Stopped")
        return ok

    def enable(self) -> bool:
        """Reinitialize driver without closing CAN connection.

        Returns:
            ``True`` only if every init frame was sent successfully.
        """
        ok = self._init_driver()
        # 与 _init_driver 保持一致：发送失败时保持 disabled，避免谎报已使能
        with self._lock:
            self._enabled = ok
        self.log.info("Driver enabled (reinitialized)")
        return ok

    def disable(self) -> bool:
        """Disable driver (cuts current).

        Warning: motor loses holding force, platform may slide down!
        Only use when safe or before system shutdown.

        Returns:
            ``True`` if the disable frame was sent successfully.
        """
        disable_frame = [0x2B, 0x40, 0x60, 0x00, 0x00, 0x00, 0x00, 0x00]
        ok = self._send_frame(CanId.TX_SDO_ID, disable_frame)
        with self._lock:
            self._enabled = False
            self._speed = 0
            self._target_position = self._position
        self.log.info("Driver disabled (current off)")
        return ok

    def home(self) -> bool:
        """Return to position 0.

        Returns:
            ``True`` when already home or when the homing command was sent.
        """
        self.log.info("Homing to position 0...")
        if self.mode == ControlMode.ABSOLUTE:
            return self.move_to(0, self.default_speed)
        current = self.query()
        if current is None:
            self.log.error("Cannot home: query failed")
            return False
        if current > 0:
            return self.down(current, self.default_speed)
        if current < 0:
            # 支持负位置区间：负位置回零需向上走
            return self.up(-current, self.default_speed)
        self.log.info("Already at home position")
        return True

    def get_position(self) -> int:
        with self._lock:
            return self._position

    def get_target(self) -> int:
        with self._lock:
            return self._target_position

    def is_enabled(self) -> bool:
        with self._lock:
            return self._enabled

    def close(self, disable_on_close: bool = False) -> None:
        """Close controller.

        Shutdown order:
        1. Stop to hold current position.
        2. Optionally disable to cut current.
        3. Stop threads and shutdown bus.
        """
        self.stop()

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
