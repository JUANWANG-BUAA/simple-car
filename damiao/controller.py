"""Damiao motor controller with multi-motor management and simulation support."""
from __future__ import annotations
import struct
import time
import math
import threading
import types
from typing import Any, ClassVar
from can import BusABC, Message
from base import BaseDummyLog, RepeatedLogLimiter
from can_utils import init_can_with_fallback, send_can_frame, throttle_error_log

from .enums import DM_Motor_Type, Control_Mode
from .config import (
    CanId,
    Commands,
    LIMIT_PARAMS,
    CAN_CHANNEL,
    BITRATE,
    DmActData,
)


class _DummyLog(BaseDummyLog):
    """Damiao-specific fallback logger."""

    def __init__(self) -> None:
        super().__init__("[Damiao]")

    def state(self, **kwargs: Any) -> None:
        if "target_pos" in kwargs:
            print(
                f"{self.GREEN}{self._prefix} Motor {kwargs.get('motor_id', '?')} "
                f"reached target {kwargs['target_pos']:.2f} deg{self.RESET}"
            )
        elif "position" in kwargs:
            print(
                f"{self.MAGENTA}{self._prefix} {kwargs.get('motor_id', '?')}: "
                f"pos={kwargs['position']:.2f} deg "
                f"vel={kwargs.get('velocity', 0):.2f} deg/s{self.RESET}"
            )


class Motor:
    """Single motor state."""

    def __init__(
        self,
        motor_type: DM_Motor_Type,
        mode: Control_Mode,
        can_id: int,
        master_id: int,
    ) -> None:
        self.motor_type: DM_Motor_Type = motor_type
        self.mode: Control_Mode = mode
        self.can_id: int = can_id
        self.master_id: int = master_id
        self.limit: list[float] = (
            LIMIT_PARAMS[motor_type.value]
            if motor_type.value < len(LIMIT_PARAMS)
            else [12.5, 25, 200]
        )
        self.pos: float = 0.0
        self.vel: float = 0.0
        self.tau: float = 0.0
        self._cmd_pos: float = 0.0
        self._cmd_vel: float = 0.0


class MotorController:
    """Multi-motor controller for yaw/pitch/roll gimbal."""

    log: Any = _DummyLog()

    SAFE_CLOSE_PITCH_THRESHOLD_DEG: ClassVar[float] = -10.0
    SAFE_CLOSE_PITCH_TARGET_DEG: ClassVar[float] = -30.0
    SAFE_CLOSE_PITCH_ATTEMPTS: ClassVar[int] = 3
    SAFE_CLOSE_PITCH_SEND_INTERVAL: ClassVar[float] = 0.1
    SAFE_CLOSE_PITCH_TIMEOUT: ClassVar[float] = 5.0
    SAFE_CLOSE_PITCH_POLL_INTERVAL: ClassVar[float] = 0.05

    def __init__(
        self,
        motor_configs: list[DmActData],
        channel: str = CAN_CHANNEL,
        bitrate: int = BITRATE,
        simulation: bool = False,
        auto_sim_fallback: bool = True,
        logger: Any | None = None,
    ) -> None:
        self.channel: str = channel
        self.bitrate: int = bitrate
        self.simulation: bool = simulation
        self.auto_sim_fallback: bool = auto_sim_fallback
        self._running: threading.Event = threading.Event()
        self.motors: dict[int, Motor] = {}
        self._sim_threads: dict[int, threading.Thread] = {}
        self._lock: threading.RLock = threading.RLock()
        self._last_recv_error_log: float = 0.0

        self._enabled: bool = False

        self.log: Any = logger if logger else _DummyLog()
        self._command_log_limiter: RepeatedLogLimiter = RepeatedLogLimiter(interval=1.5)

        for cfg in motor_configs:
            motor = Motor(cfg.motor_type, cfg.mode, cfg.can_id, cfg.mst_id)
            self.motors[cfg.can_id] = motor
            self.motors[cfg.mst_id] = motor

        if simulation:
            self.bus: BusABC | None = None
            self.log.info("Simulation mode")
            self._running.set()
            self._sim_thread: threading.Thread = threading.Thread(target=self._sim_loop, daemon=True)
            self._sim_thread.start()
        else:
            self.bus, fallback = init_can_with_fallback(
                channel, bitrate, self.auto_sim_fallback, self.log, check=True,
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
                time.sleep(0.5)

        self._enable_all()

        if not simulation:
            time.sleep(0.5)

    @staticmethod
    def _uint_to_float(x: int, xmin: float, xmax: float, bits: int) -> float:
        span = xmax - xmin
        return (x / ((1 << bits) - 1)) * span + xmin

    def _send_frame(self, can_id: int, data: list[int], extended: bool = False) -> bool:
        return send_can_frame(self.bus, self.log, can_id, data, extended)

    def _unique_motors(self) -> list[Motor]:
        """Return each physical motor exactly once.

        ``self.motors`` maps both ``can_id`` and ``master_id`` to the same
        ``Motor`` object, so deduplicate by object identity.
        """
        return list({id(m): m for m in self.motors.values()}.values())

    def _start_runtime_thread(self) -> None:
        self._running.set()
        if self.simulation:
            self._sim_thread = threading.Thread(target=self._sim_loop, daemon=True)
            self._sim_thread.start()
            return

        self._recv_thread = threading.Thread(target=self._recv_loop, daemon=True)
        self._recv_thread.start()
        time.sleep(0.5)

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
    ) -> dict[str, Any]:
        return {
            "success": bool(success),
            "level": level,
            "simulation": bool(self.simulation),
            "enabled": self.is_enabled(),
            "steps": steps,
        }

    def recover_driver(self) -> dict[str, Any]:
        """Recover motor driver protocol without rebuilding CAN bus."""
        self.log.warning("Gimbal driver recovery requested")
        steps: list[dict[str, Any]] = []

        stop_ok = bool(self.stop())
        steps.append({"name": "stop", "success": stop_ok})

        disable_ok = bool(self._disable_all())
        steps.append({"name": "disable", "success": disable_ok})
        time.sleep(0.1)

        enable_ok = bool(self._enable_all())
        steps.append({"name": "enable", "success": enable_ok})

        success = disable_ok and enable_ok
        if success:
            self.log.info("Gimbal driver recovery completed")
        else:
            self.log.error("Gimbal driver recovery failed")
        return self._build_recover_result("driver", success, steps)

    def recover_bus(self) -> dict[str, Any]:
        """Recover by rebuilding CAN bus and restarting feedback thread."""
        self.log.warning("Gimbal CAN bus recovery requested")
        steps: list[dict[str, Any]] = []

        stop_ok = bool(self.stop())
        steps.append({"name": "stop", "success": stop_ok})

        disable_ok = bool(self._disable_all())
        steps.append({"name": "disable", "success": disable_ok})

        self._join_runtime_thread()
        steps.append({"name": "stop_feedback_thread", "success": True})

        if self.bus:
            self.bus.shutdown()
        self.bus = None
        steps.append({"name": "shutdown_bus", "success": True})

        if not self.simulation:
            self.bus, fallback = init_can_with_fallback(
                self.channel, self.bitrate, self.auto_sim_fallback, self.log, check=True
            )
            if fallback:
                self.simulation = True
            steps.append({"name": "init_bus", "success": self.bus is not None or self.simulation})
        else:
            steps.append({"name": "init_bus", "success": True})

        self._start_runtime_thread()
        steps.append({"name": "start_feedback_thread", "success": True})

        enable_ok = bool(self._enable_all())
        steps.append({"name": "enable", "success": enable_ok})

        success = disable_ok and enable_ok
        if success:
            self.log.info("Gimbal CAN bus recovery completed")
        else:
            self.log.error("Gimbal CAN bus recovery failed")
        return self._build_recover_result("bus", success, steps)

    def _recv_loop(self) -> None:
        last_query_time: float = 0.0
        query_interval: float = 0.5

        self.log.info("CAN receive thread started")
        while self._running.is_set():
            try:
                current_time = time.time()
                if current_time - last_query_time >= query_interval:
                    if self.bus:
                        for can_id in self.motors:
                            motor = self.motors[can_id]
                            if can_id == motor.can_id:
                                data = [
                                    motor.can_id & 0xFF,
                                    (motor.can_id >> 8) & 0xFF,
                                    Commands.QUERY,
                                    0x00, 0x00, 0x00, 0x00, 0x00,
                                ]
                                self._send_frame(CanId.QUERY, data, extended=False)
                                time.sleep(0.001)
                    last_query_time = current_time

                msg = self.bus.recv(0.1) if self.bus else None
                if msg:
                    self.log.can_rx(msg.arbitration_id, bytes(msg.data))
                    self._process_frame(msg)
            except Exception as e:
                self._last_recv_error_log = throttle_error_log(
                    self.log, self._last_recv_error_log,
                    f"CAN receive loop error: {e}",
                )
                time.sleep(0.05)

    def _process_frame(self, msg: Message) -> None:
        can_id = msg.arbitration_id

        motor: Motor | None = self.motors.get(can_id)
        if not motor or motor.master_id != can_id:
            return

        d = msg.data
        if len(d) < 6:
            # 解析需要 d[1]..d[5]，短帧直接丢弃
            return

        pos_uint = (d[1] << 8) | d[2]
        vel_uint = (d[3] << 4) | (d[4] >> 4)
        tau_uint = ((d[4] & 0x0F) << 8) | d[5]

        with self._lock:
            motor.pos = self._uint_to_float(
                pos_uint, -motor.limit[0], motor.limit[0], 16
            )
            motor.vel = self._uint_to_float(
                vel_uint, -motor.limit[1], motor.limit[1], 12
            )
            motor.tau = self._uint_to_float(
                tau_uint, -motor.limit[2], motor.limit[2], 12
            )

            pos_deg = math.degrees(motor.pos)
            vel_deg = math.degrees(motor.vel)
            tau = motor.tau

        self.log.state(
            motor_id=f"0x{motor.can_id:03X}",
            position=pos_deg,
            velocity=vel_deg,
            torque=tau,
        )

    def _enable_all(self) -> bool:
        success = True
        for can_id in self.motors:
            motor = self.motors[can_id]
            if motor.can_id == can_id:
                for _ in range(5):
                    if not self._send_frame(can_id, [0xFF] * 7 + [Commands.ENABLE]):
                        success = False
                    time.sleep(0.002)
        with self._lock:
            self._enabled = success
        if success:
            self.log.info("All motors enabled")
        else:
            self.log.warning("Some motors failed to enable")
        return success

    def _disable_all(self) -> bool:
        success = True
        for can_id in self.motors:
            motor = self.motors[can_id]
            if motor.can_id == can_id:
                for _ in range(5):
                    if not self._send_frame(can_id, [0xFF] * 7 + [Commands.DISABLE]):
                        success = False
                    time.sleep(0.002)
        with self._lock:
            self._enabled = False
        if success:
            self.log.info("All motors disabled")
        else:
            self.log.warning("Some motors failed to disable")
        return success

    def enable(self) -> bool:
        return self._enable_all()

    def disable(self) -> bool:
        return self._disable_all()

    def is_enabled(self) -> bool:
        with self._lock:
            return self._enabled

    def set_pos_vel(self, motor_id: int, position: float, velocity: float) -> bool:
        """Command one motor to ``position`` (rad) at ``velocity`` (rad/s).

        Returns:
            ``True`` if the command frame was sent successfully, ``False``
            if the motor is unknown, the gimbal is disabled, or the send failed.
        """
        motor: Motor | None = self.motors.get(motor_id)
        if not motor:
            return False

        with self._lock:
            if not self._enabled:
                self.log.warning(
                    f"Ignored motor command for 0x{motor_id:03X} while gimbal is disabled"
                )
                return False

        position = max(-motor.limit[0], min(motor.limit[0], position))
        velocity = max(-motor.limit[1], min(motor.limit[1], velocity))

        with self._lock:
            motor._cmd_pos = position
            motor._cmd_vel = velocity

        can_id = motor.can_id | CanId.CMD_OFFSET
        pos_bytes = struct.pack("<f", position)
        vel_bytes = struct.pack("<f", velocity)
        data = list(pos_bytes) + list(vel_bytes)

        pos_deg = math.degrees(position)
        vel_deg = math.degrees(velocity)
        limiter = getattr(self, "_command_log_limiter", None)
        if limiter is None:
            limiter = RepeatedLogLimiter(interval=1.5)
            self._command_log_limiter = limiter
        log_key = (int(motor_id), round(pos_deg, 1), round(vel_deg, 1))
        should_log, suppressed = limiter.check("set_pos", log_key)
        if should_log:
            suffix = f" (suppressed {suppressed} repeats)" if suppressed else ""
            self.log.info(
                f"Motor 0x{motor_id:03X}: pos={pos_deg:.1f}deg"
                f" vel={vel_deg:.1f}deg/s{suffix}"
            )
        return self._send_frame(can_id, data)

    def _sim_loop(self) -> None:
        dt: float = 0.01
        self.log.info("Simulation mode active")

        last_status_time: float = time.time()

        while self._running.is_set():
            with self._lock:
                enabled = self._enabled
                if not enabled:
                    # 去重：self.motors 双键指向同一 Motor，避免重复清零
                    for motor in self._unique_motors():
                        motor._cmd_pos = motor.pos
                        motor._cmd_vel = 0.0
                        motor.vel = 0.0
                else:
                    # 去重遍历，避免同一电机每拍积分两次（仿真速度翻倍）
                    for motor in self._unique_motors():
                        error = motor._cmd_pos - motor.pos
                        step = motor._cmd_vel * dt

                        if abs(error) <= step or abs(error) < 0.001:
                            if motor.vel != 0:
                                pos_deg = math.degrees(motor.pos)
                                self.log.state(
                                    motor_id=f"0x{motor.can_id:03X}",
                                    position=pos_deg,
                                    velocity=0.0,
                                    torque=motor.tau,
                                    status="ARRIVED",
                                )
                                self.log.info(
                                    f"Motor 0x{motor.can_id:03X} arrived at {math.degrees(motor._cmd_pos):.2f} deg"
                                )
                            motor.pos = motor._cmd_pos
                            motor.vel = 0.0
                        else:
                            direction = 1 if error > 0 else -1
                            motor.vel = motor._cmd_vel
                            motor.pos += step * direction
                            motor.pos = max(-motor.limit[0], min(motor.limit[0], motor.pos))

            if not enabled:
                # 休眠放在锁外，避免长时间阻塞命令线程
                time.sleep(dt)
                continue

            current_time = time.time()
            if current_time - last_status_time >= 2.0:
                with self._lock:
                    for motor in self._unique_motors():
                        status = "MOVING" if motor.vel != 0 else "IDLE"
                        self.log.state(
                            motor_id=f"0x{motor.can_id:03X}",
                            position=math.degrees(motor.pos),
                            velocity=math.degrees(motor.vel),
                            torque=motor.tau,
                            status=status,
                        )
                        if motor.vel != 0:
                            self.log.info(
                                f"Motor 0x{motor.can_id:03X} moving: "
                                f"{math.degrees(motor.pos):.1f} -> "
                                f"{math.degrees(motor._cmd_pos):.1f} deg"
                            )
                last_status_time = current_time

            time.sleep(dt)

    def get_status(self, motor_id: int) -> dict[str, float] | None:
        motor: Motor | None = self.motors.get(motor_id)
        if not motor:
            self.log.error(f"Motor 0x{motor_id:03X} not found")
            return None

        with self._lock:
            return {"position": motor.pos, "velocity": motor.vel, "torque": motor.tau}

    def stop(self) -> bool:
        """Hold current positions on all motors; True only if every frame sent."""
        if not self.is_enabled():
            self.log.warning(
                "Gimbal stop requested while motors are disabled; no hold-stop command sent"
            )
            return False
        self.log.info("Stopped")
        ok = True
        with self._lock:
            for can_id in self.motors:
                motor: Motor = self.motors[can_id]
                if motor.can_id == can_id:
                    ok = self.set_pos_vel(can_id, motor.pos, 0) and ok
        return ok

    def _get_pitch_degrees(self) -> float | None:
        pitch_motor = self.motors.get(0x002)
        if not pitch_motor:
            return None
        with self._lock:
            return math.degrees(pitch_motor.pos)

    def _ensure_safe_pitch_before_close(self) -> bool:
        """Ensure pitch is in safe zone before close; attempt to move down if not."""
        pitch_deg = self._get_pitch_degrees()
        if pitch_deg is None:
            self.log.error("Pitch motor not found before close; forcing shutdown")
            return False

        if pitch_deg < self.SAFE_CLOSE_PITCH_THRESHOLD_DEG:
            return True

        self.log.warning(
            "Pitch angle is unsafe before close "
            f"({pitch_deg:.2f} deg); gimbal motor may be at risk, moving pitch to "
            f"{self.SAFE_CLOSE_PITCH_TARGET_DEG:.1f} deg before shutdown"
        )

        if not self.is_enabled():
            self.log.warning(
                "Gimbal is disabled before close safety check; attempting re-enable "
                "before forcing pitch into safe zone"
            )
            if not self.enable():
                self.log.error(
                    "Failed to re-enable gimbal before close safety check; forcing shutdown"
                )
                return False

        target_rad = math.radians(self.SAFE_CLOSE_PITCH_TARGET_DEG)
        velocity_rad = math.radians(10.0)
        for _ in range(self.SAFE_CLOSE_PITCH_ATTEMPTS):
            self.set_pos_vel(0x002, target_rad, velocity_rad)
            time.sleep(self.SAFE_CLOSE_PITCH_SEND_INTERVAL)

        deadline = time.time() + self.SAFE_CLOSE_PITCH_TIMEOUT
        while time.time() < deadline:
            pitch_deg = self._get_pitch_degrees()
            if pitch_deg is not None and pitch_deg < self.SAFE_CLOSE_PITCH_THRESHOLD_DEG:
                return True
            time.sleep(self.SAFE_CLOSE_PITCH_POLL_INTERVAL)

        last_pitch = self._get_pitch_degrees()
        pitch_text = f"{last_pitch:.2f} deg" if last_pitch is not None else "unknown"
        self.log.error(
            "Pitch angle did not reach safe zone before close timeout "
            f"(last={pitch_text}); forcing shutdown"
        )
        return False

    def close(self) -> None:
        self._ensure_safe_pitch_before_close()
        if self.simulation:
            self._running.clear()
            self._sim_thread.join(timeout=1.0)
        else:
            self.stop()
            self._disable_all()
            self._running.clear()
            self._recv_thread.join(timeout=1.0)
        if self.bus:
            self.bus.shutdown()
        self.log.info("Closed")

    def __enter__(self) -> MotorController:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: types.TracebackType | None,
    ) -> None:
        self.close()
