"""Chassis controller with CAN bus communication and odometry tracking."""

from __future__ import annotations

import time
import threading
import math
from typing import Any
from can import BusABC, Message
from .enums import Gear
from .config import CanId, ControlParams, Defaults, Watchdog, CAN_CHANNEL, BITRATE
from base import BaseDummyLog, RepeatedLogLimiter
from can_utils import init_can_with_fallback, send_can_frame, throttle_error_log

BatteryDict = dict[str, Any]
WheelDict = dict[str, dict[str, int]]
OdomDict = dict[str, float]
ControlStateDict = dict[str, Any]


def _format_gear_label(gear: Gear | str | int | Any) -> str:
    if isinstance(gear, Gear):
        return {Gear.P: "P", Gear.R: "R", Gear.N: "N", Gear.D: "D"}.get(gear, "?")

    if isinstance(gear, str):
        label = gear.strip().upper()
        return label if label in {"P", "R", "N", "D"} else "?"

    try:
        raw_gear = int(gear)
    except (TypeError, ValueError):
        return "?"

    return {
        int(Gear.P): "P",
        int(Gear.R): "R",
        int(Gear.N): "N",
        int(Gear.D): "D",
    }.get(raw_gear, "?")


class _DummyLog(BaseDummyLog):
    """Chassis-specific fallback logger."""

    def __init__(self) -> None:
        super().__init__("[Chassis]")

    def state(self, **kwargs: Any) -> None:
        if "gear" in kwargs:
            gear_str = _format_gear_label(kwargs.get("gear", 0))
            print(
                f"{self.BRIGHT_CYAN}{self._prefix} Gear={gear_str} "
                f"Speed={kwargs.get('speed', 0):.2f}m/s "
                f"Steering={kwargs.get('steering', 0):.1f}deg{self.RESET}"
            )
        elif "odom" in kwargs:
            print(
                f"{self.GREEN}{self._prefix} Odom: "
                f"x={kwargs.get('x', 0):.2f}m y={kwargs.get('y', 0):.2f}m "
                f"theta={kwargs.get('theta', 0):.2f}rad "
                f"dist={kwargs.get('distance', 0):.2f}m{self.RESET}"
            )


class ChassisController:
    """Chassis controller with control commands, battery/wheel feedback, and odometry."""

    log: Any = _DummyLog()

    def __init__(
        self,
        channel: str = CAN_CHANNEL,
        bitrate: int = BITRATE,
        simulation: bool = False,
        auto_sim_fallback: bool = True,
        logger: Any | None = None,
        heartbeat_timeout_s: float | None = None,
        watchdog_poll_s: float | None = None,
    ) -> None:
        self.channel: str = channel
        self.bitrate: int = bitrate
        self.simulation: bool = simulation
        self.auto_sim_fallback: bool = auto_sim_fallback
        self._running: threading.Event = threading.Event()
        self._lock: threading.RLock = threading.RLock()
        self._alive_counter: int = 0
        self._last_recv_error_log: float = 0.0

        # dead-man 租约：仅 Web 手动运动武装（manual=True），编排器连发路径不参与
        self._heartbeat_timeout_s: float = (
            Watchdog.HEARTBEAT_TIMEOUT_S
            if heartbeat_timeout_s is None
            else heartbeat_timeout_s
        )
        self._watchdog_poll_s: float = (
            Watchdog.POLL_INTERVAL_S if watchdog_poll_s is None else watchdog_poll_s
        )
        self._lease_expires: float | None = None
        self._deadman_active: bool = False
        self._deadman_error_log: float = 0.0

        self.log: Any = logger if logger else _DummyLog()
        self._control_log_limiter: RepeatedLogLimiter = RepeatedLogLimiter(interval=1.5)

        self.battery: BatteryDict = {
            "voltage": 48.0,
            "current": 0.0,
            "capacity": 50.0,
            "soc": 80,
            "high_temp": 30.0,
            "low_temp": 28.0,
            "protections": {},
        }
        self.wheels: WheelDict = {
            "FL": {"speed": 0, "pulse": 0},
            "RL": {"speed": 0, "pulse": 0},
            "RR": {"speed": 0, "pulse": 0},
            "FR": {"speed": 0, "pulse": 0},
        }
        self._last_state: ControlStateDict = {
            "gear": Gear.N,
            "speed": 0.0,
            "steering": 0.0,
        }

        self._odom: OdomDict = {
            "x": 0.0,
            "y": 0.0,
            "theta": 0.0,
            "distance": 0.0,
        }
        self._odom_initialized: bool = False

        self._sim_target_speed: float = 0.0
        self._sim_target_steering: float = 0.0
        self._sim_target_gear: Gear = Gear.N
        self._sim_target_brake: int = 0

        if simulation:
            self.bus: BusABC | None = None
            self.log.info("Simulation mode")
            self._running.set()
            self._sim_thread = threading.Thread(target=self._sim_loop, daemon=True)
            self._sim_thread.start()
        else:
            self.bus, fallback = init_can_with_fallback(
                channel, bitrate, self.auto_sim_fallback, self.log
            )
            if fallback:
                self.simulation = True
            self._running.set()
            if self.simulation:
                self._sim_thread = threading.Thread(
                    target=self._sim_loop, daemon=True
                )
                self._sim_thread.start()
            else:
                self._recv_thread = threading.Thread(
                    target=self._recv_loop, daemon=True
                )
                self._recv_thread.start()

        self._watchdog_thread = threading.Thread(
            target=self._watchdog_loop,
            daemon=True,
            name="chassis-deadman-watchdog",
        )
        self._watchdog_thread.start()

    def send_control(
        self,
        gear: Gear,
        speed: float,
        steering_angle: float = 0.0,
        brake: int = 0,
        manual: bool = False,
    ) -> bool:
        """Send one chassis control frame.

        Args:
            gear: Target gear.
            speed: Speed in m/s; negative values are normalized per gear.
            steering_angle: Steering angle in degrees.
            brake: Deprecated — the chassis protocol (see ``config.py``) defines
                no brake byte, so this value never goes on the bus; kept only
                for call-site compatibility.
            manual: Mark this as a web-manual motion command. A successful
                nonzero-speed frame arms/refreshes the dead-man lease, which
                ``heartbeat()`` must keep alive or the watchdog auto-stops the
                vehicle. Sequence motion (continuous re-send) passes False.

        Returns:
            ``True`` if the control frame was sent successfully, ``False`` otherwise.
        """
        gear_str = {Gear.N: "N", Gear.R: "R", Gear.D: "D", Gear.P: "P"}.get(gear, "?")
        limiter = getattr(self, "_control_log_limiter", None)
        if limiter is None:
            limiter = RepeatedLogLimiter(interval=1.5)
            self._control_log_limiter = limiter
        log_key = (gear_str, round(speed, 2), round(steering_angle, 1), int(brake))
        should_log, suppressed = limiter.check("send_control", log_key)
        if should_log:
            suffix = f" (suppressed {suppressed} repeats)" if suppressed else ""
            self.log.info(
                f"Control: gear={gear_str} speed={speed:.2f}m/s"
                f" steer={steering_angle:.1f}deg brake={brake}{suffix}"
            )
        if gear == Gear.D and speed < 0:
            gear = Gear.R
            speed = abs(speed)
        elif gear == Gear.R and speed < 0:
            # R 档负速度对称取绝对值（与 D 档负速度转正一致），避免被静默钳成 0
            speed = abs(speed)

        speed_value = int(speed / ControlParams.SPEED_PRECISION)
        speed_value = max(0, min(ControlParams.MAX_SPEED_VALUE, speed_value))

        steering_value = int(steering_angle / ControlParams.STEERING_PRECISION)
        steering_limit = int(
            ControlParams.STEERING_LIMIT / ControlParams.STEERING_PRECISION
        )
        steering_value = max(-steering_limit, min(steering_limit, steering_value))
        if steering_value < 0:
            steering_value = steering_value & 0xFFFF

        data = bytearray(8)
        data[0] = (gear & 0x0F) | ((speed_value & 0x0F) << 4)
        data[1] = (speed_value >> 4) & 0xFF
        data[2] = ((speed_value >> 12) & 0x0F) | ((steering_value & 0x0F) << 4)
        data[3] = (steering_value >> 4) & 0xFF
        with self._lock:
            data[6] = (self._alive_counter & 0x0F) << 4

            checksum = 0
            for i in range(7):
                checksum ^= data[i]
            data[7] = checksum

            ok = self._send_frame(CanId.TX_CMD_ID, data, extended=True)

            self._alive_counter = (self._alive_counter + 1) % (
                ControlParams.ALIVE_COUNTER_MAX + 1
            )

            if ok and self.simulation:
                self._sim_target_gear = gear
                self._sim_target_speed = speed
                self._sim_target_steering = steering_angle
                self._sim_target_brake = brake

            if ok:
                self._last_state = {
                    "gear": gear,
                    "speed": speed,
                    "steering": steering_angle,
                }
                if manual and speed > 0:
                    # 武装/续期 dead-man 租约：手动运动必须靠 heartbeat() 持续续期
                    self._lease_expires = (
                        time.monotonic() + self._heartbeat_timeout_s
                    )
                    self._deadman_active = False
                else:
                    # 序列接管或停车成功后，原手动租约不应再干预车辆。
                    self._lease_expires = None
                    self._deadman_active = False

        return ok

    def _sim_loop(self) -> None:
        dt = 0.01
        self.log.info("Simulation mode active")

        current_speed = 0.0
        current_steering = 0.0

        last_status_time = time.time()
        last_odom_log: dict[str, float] = {"x": 0, "y": 0, "distance": 0}

        while self._running.is_set():
            with self._lock:
                target_speed = self._sim_target_speed
                target_steering = self._sim_target_steering
                gear = self._sim_target_gear

            old_speed = current_speed
            if target_speed == 0:
                current_speed = 0.0
            elif gear == Gear.R:
                current_speed = -target_speed
            elif gear == Gear.D:
                current_speed = target_speed
            else:
                current_speed = 0.0

            current_steering = target_steering
            speed_changed = abs(old_speed - current_speed) > 0.01

            if current_speed != 0 or target_speed == 0:
                wheel_speed = int(current_speed * 100)

                with self._lock:
                    self.wheels["FL"]["speed"] = wheel_speed
                    self.wheels["FR"]["speed"] = wheel_speed
                    self.wheels["RL"]["speed"] = wheel_speed
                    self.wheels["RR"]["speed"] = wheel_speed

                    self.wheels["FL"]["pulse"] += wheel_speed
                    self.wheels["FR"]["pulse"] += wheel_speed
                    self.wheels["RL"]["pulse"] += wheel_speed
                    self.wheels["RR"]["pulse"] += wheel_speed

                self._update_odometry_sim(current_speed, current_steering, dt)

                if speed_changed:
                    gear_str = _format_gear_label(gear)
                    direction = (
                        "STOP"
                        if current_speed == 0
                        else ("FWD" if current_speed > 0 else "REV")
                    )
                    self.log.state(
                        gear=gear_str,
                        speed_ms=abs(current_speed),
                        steering_deg=current_steering,
                        direction=direction,
                    )
                    self.log.info(
                        f"Speed changed: {abs(old_speed):.2f} -> {abs(current_speed):.2f} m/s ({direction})"
                    )

            current_time = time.time()
            if current_time - last_status_time >= 3.0:
                with self._lock:
                    odom = self._odom.copy()

                gear_str = _format_gear_label(gear)
                status = "MOVING" if current_speed != 0 else "IDLE"

                self.log.state(
                    gear=gear_str,
                    speed_ms=abs(current_speed),
                    steering_deg=current_steering,
                    odom_x=odom["x"],
                    odom_y=odom["y"],
                    odom_dist=odom["distance"],
                    status=status,
                )

                dd = odom["distance"] - last_odom_log["distance"]

                if dd > 0.01:
                    self.log.info(
                        f"Odom: x={odom['x']:.2f}m y={odom['y']:.2f}m dist={odom['distance']:.2f}m"
                    )
                    last_odom_log = {
                        "x": odom["x"],
                        "y": odom["y"],
                        "distance": odom["distance"],
                    }

                last_status_time = current_time

            time.sleep(dt)

    def _send_frame(
        self, can_id: int, data: list[int] | bytes | bytearray, extended: bool = False
    ) -> bool:
        return send_can_frame(self.bus, self.log, can_id, data, extended)

    def _recv_loop(self) -> None:
        last_time = time.time()
        while self._running.is_set():
            try:
                msg = self.bus.recv(0.1) if self.bus else None
                if msg:
                    self.log.can_rx(msg.arbitration_id, bytes(msg.data))
                    self._process_frame(msg)

                current_time = time.time()
                dt = current_time - last_time
                if dt >= 0.02:
                    self._update_odometry_real(dt)
                    last_time = current_time
            except Exception as e:
                # 总线掉线后此处会持续报错：仅做节流避免日志风暴，
                # 恢复依赖上层重建控制器（chassis 暂无 damiao/lift 那样的 recover_bus 模式）
                self._last_recv_error_log = throttle_error_log(
                    self.log,
                    self._last_recv_error_log,
                    f"CAN receive loop error: {e}",
                )
                time.sleep(0.05)

    def _process_frame(self, msg: Message) -> None:
        aid = msg.arbitration_id
        d = msg.data

        if aid == CanId.RX_BATTERY_INFO:
            self._parse_battery_info(d)
        elif aid == CanId.RX_BATTERY_FLAG:
            self._parse_battery_flag(d)
        elif aid == CanId.RX_WHEEL_FL:
            self._parse_wheel(d, "FL")
        elif aid == CanId.RX_WHEEL_RL:
            self._parse_wheel(d, "RL")
        elif aid == CanId.RX_WHEEL_RR:
            self._parse_wheel(d, "RR")
        elif aid == CanId.RX_WHEEL_FR:
            self._parse_wheel(d, "FR")

    def _parse_battery_info(self, data: bytes | bytearray) -> None:
        if len(data) < 8:
            return
        current_raw = (data[3] << 8) | data[2]
        if current_raw & 0x8000:
            current_raw -= 0x10000
        with self._lock:
            self.battery["voltage"] = ((data[1] << 8) | data[0]) * 0.01
            self.battery["current"] = current_raw * 0.01
            self.battery["capacity"] = ((data[5] << 8) | data[4]) * 0.01

    def _parse_battery_flag(self, data: bytes | bytearray) -> None:
        if len(data) < 8:
            return
        high_temp_raw = ((data[3] << 4) | (data[4] >> 4)) & 0xFFF
        if high_temp_raw & 0x800:
            high_temp_raw -= 0x1000
        low_temp_raw = ((data[4] & 0x0F) << 8) | data[5]
        if low_temp_raw & 0x800:
            low_temp_raw -= 0x1000
        with self._lock:
            self.battery["soc"] = data[0]
            self.battery["protections"] = {
                "单体过压": (data[1] >> 0) & 0x01,
                "单体欠压": (data[1] >> 1) & 0x01,
                "整组过压": (data[1] >> 2) & 0x01,
                "整组欠压": (data[1] >> 3) & 0x01,
            }
            self.battery["high_temp"] = high_temp_raw * 0.1
            self.battery["low_temp"] = low_temp_raw * 0.1

    def _parse_wheel(self, data: bytes | bytearray, wheel: str) -> None:
        if len(data) < 8:
            return
        with self._lock:
            self.wheels[wheel] = {
                # TODO: 需对照底盘协议手册确认倒车速度编码（12 位补码？），当前按无符号解析
                "speed": (data[0] << 4) | (data[1] >> 4),
                "pulse": ((data[1] & 0x0F) << 8) | data[2] | (data[3] << 12),
            }

    def move(
        self,
        gear: Gear,
        speed: float,
        steering_angle: float = 0.0,
        brake: int = 0,
        manual: bool = False,
    ) -> bool:
        """Send a single control frame; returns True if the send succeeded."""
        return self.send_control(gear, speed, steering_angle, brake, manual=manual)

    def _drive_with_duration(
        self,
        gear: Gear,
        speed: float,
        steering_angle: float = 0.0,
        brake: int = 0,
        duration: float | None = None,
    ) -> bool:
        """Drive for ``duration`` seconds (repeating the command frame).

        Returns:
            ``True`` only if every frame sent during this call succeeded.
        """
        ok = True
        if duration:
            start = time.time()
            while time.time() - start < duration:
                ok = self.send_control(gear, speed, steering_angle, brake) and ok
                time.sleep(Defaults.SEND_INTERVAL)
        else:
            ok = self.send_control(gear, speed, steering_angle, brake)
        return ok

    def forward(
        self, speed: float = Defaults.SPEED, duration: float | None = None
    ) -> bool:
        """Drive forward; returns True if all command frames were sent."""
        self.log.info(
            f"Forward: speed={speed:.2f}m/s"
            + (f" duration={duration:.1f}s" if duration else "")
        )
        return self._drive_with_duration(Gear.D, speed, 0, 0, duration)

    def backward(
        self, speed: float = Defaults.SPEED, duration: float | None = None
    ) -> bool:
        """Drive backward; returns True if all command frames were sent."""
        self.log.info(
            f"Backward: speed={speed:.2f}m/s"
            + (f" duration={duration:.1f}s" if duration else "")
        )
        return self._drive_with_duration(Gear.R, speed, 0, 0, duration)

    def stop(self, duration: float | None = None) -> bool:
        """Stop the vehicle; returns True if the stop frame(s) were sent."""
        self.log.info("Stopped")
        return self._drive_with_duration(Gear.N, 0, 0, 0, duration)

    def heartbeat(self) -> bool:
        """Refresh the manual-motion dead-man lease.

        Returns ``True`` when an armed lease was refreshed, ``False`` when the
        chassis is not currently under a manual motion lease (nothing to keep
        alive — not an error).
        """
        with self._lock:
            now = time.monotonic()
            if self._lease_expires is None or now >= self._lease_expires:
                return False
            self._lease_expires = now + self._heartbeat_timeout_s
            return True

    def _watchdog_loop(self) -> None:
        while self._running.is_set():
            time.sleep(self._watchdog_poll_s)
            try:
                self._watchdog_tick()
            except Exception as e:
                # 看门狗自身故障绝不能带着异常退出，否则 dead-man 保护静默消失
                self.log.error(f"Dead-man watchdog tick failed: {e}")

    def _watchdog_tick(self) -> None:
        with self._lock:
            now = time.monotonic()
            expired = (
                self._lease_expires is not None and now >= self._lease_expires
            )
            retrying = self._deadman_active
            if not (expired or retrying):
                return
            if expired:
                self._lease_expires = None
            self._deadman_active = True
            first_trigger = expired and not retrying

            if first_trigger:
                self.log.warning(
                    "Dead-man triggered: no heartbeat within "
                    f"{self._heartbeat_timeout_s:.2f}s while moving — auto-stopping chassis"
                )

            # 检查与停车共用 RLock，避免过期检查后误停刚接管的序列或新手动命令。
            if not self.send_control(Gear.N, 0.0, 0.0, 0):
                self._deadman_error_log = throttle_error_log(
                    self.log,
                    self._deadman_error_log,
                    "Dead-man auto-stop frame not delivered, retrying",
                )

    def get_battery(self) -> BatteryDict:
        with self._lock:
            return self.battery.copy()

    def get_wheels(self) -> WheelDict:
        with self._lock:
            return {k: v.copy() for k, v in self.wheels.items()}

    def get_state(self) -> ControlStateDict:
        with self._lock:
            return self._last_state.copy()

    def _update_odometry_sim(
        self, speed: float, steering_angle: float, dt: float
    ) -> None:
        with self._lock:
            if not self._odom_initialized:
                self._odom_initialized = True

            steering_rad = math.radians(steering_angle)
            distance = speed * dt
            heading_change = steering_rad * dt * 0.1
            self._odom["theta"] += heading_change

            theta = self._odom["theta"]
            self._odom["x"] += distance * math.cos(theta)
            self._odom["y"] += distance * math.sin(theta)
            self._odom["distance"] += abs(distance)

    def _update_odometry_real(self, dt: float) -> None:
        with self._lock:
            if not self._odom_initialized:
                self._odom_initialized = True

            fl_speed = self.wheels["FL"]["speed"] / 100.0
            fr_speed = self.wheels["FR"]["speed"] / 100.0
            rl_speed = self.wheels["RL"]["speed"] / 100.0
            rr_speed = self.wheels["RR"]["speed"] / 100.0

            avg_speed = (fl_speed + fr_speed + rl_speed + rr_speed) / 4.0

            left_avg = (fl_speed + rl_speed) / 2.0
            right_avg = (fr_speed + rr_speed) / 2.0
            if abs(avg_speed) > 0.01:
                steering_estimate = (
                    (right_avg - left_avg) / abs(avg_speed) * 15.0
                )
            else:
                steering_estimate = 0.0

            steering_rad = math.radians(steering_estimate)
            distance = avg_speed * dt
            heading_change = steering_rad * dt * 0.1
            self._odom["theta"] += heading_change

            theta = self._odom["theta"]
            self._odom["x"] += distance * math.cos(theta)
            self._odom["y"] += distance * math.sin(theta)
            self._odom["distance"] += abs(distance)

    def get_odometry(self) -> OdomDict:
        with self._lock:
            return self._odom.copy()

    def reset_odometry(self) -> None:
        with self._lock:
            self._odom = {
                "x": 0.0,
                "y": 0.0,
                "theta": 0.0,
                "distance": 0.0,
            }
            self._odom_initialized = False
        self.log.info("Odometry reset")

    def close(self) -> None:
        self._running.clear()
        if self.simulation:
            if hasattr(self, "_sim_thread"):
                self._sim_thread.join(timeout=1.0)
        else:
            if hasattr(self, "_recv_thread"):
                self._recv_thread.join(timeout=1.0)
        if hasattr(self, "_watchdog_thread"):
            self._watchdog_thread.join(timeout=1.0)
        if self.bus:
            self.bus.shutdown()
        self.log.info("Closed")

    def __enter__(self) -> ChassisController:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: Any | None,
    ) -> None:
        self.close()
