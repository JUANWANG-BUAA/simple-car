#!/usr/bin/env python3
"""Open-loop sequence orchestrator core."""

from __future__ import annotations

import json
import math
import time
import threading
from concurrent.futures import FIRST_EXCEPTION, ThreadPoolExecutor, wait
from dataclasses import dataclass
from pathlib import Path
from types import TracebackType
from typing import Any, ClassVar, cast

from chassis import chassis, Gear
from damiao import motors
from lift import lift, mm_to_pulse
from log import ModuleInterface
from base import BaseDummyLog
from .sequence_validation import (
    normalize_sequence_filename,
    validate_and_normalize_sequence_data,
)


class _DummyLog(BaseDummyLog):
    """Orchestrator-specific fallback logger."""

    def __init__(self) -> None:
        super().__init__("[Orchestrator]")

    def state(self, **kwargs: Any) -> None:
        status = kwargs.get("status", "")
        if status == "started":
            print(
                f"{self.GREEN}{self._prefix} Sequence started: {kwargs.get('points', 0)} points{self.RESET}"
            )
        elif status == "completed":
            print(f"{self.GREEN}{self._prefix} Sequence completed{self.RESET}")
        elif status == "stopped":
            print(
                f"{self.YELLOW}{self._prefix} Sequence stopped{self.RESET}"
            )
        elif status == "point_start":
            print(
                f"{self.BLUE}{self._prefix} Point "
                f"{kwargs.get('current', 0)}/{kwargs.get('total', 0)}: "
                f"t={kwargs.get('time', 0)}s{self.RESET}"
            )
        elif status == "point_done":
            print(
                f"{self.GREEN}{self._prefix} Point {kwargs.get('current', 0)} completed{self.RESET}"
            )

    def can_tx(self, can_id: int, data: bytes) -> None:
        pass

    def can_rx(self, can_id: int, data: bytes) -> None:
        pass


@dataclass
class Point:
    """Timeline point representing the target state at a given time."""

    time: float
    car_speed: float
    car_direction: str
    car_steering: float
    yaw: float
    pitch: float
    roll: float
    height: float  # mm


class Orchestrator:
    """Open-loop sequence orchestrator.

    Each Point's ``time`` is the target arrival time. Speeds are computed
    as distance / duration and sent as open-loop commands.
    """

    THRESHOLD_GIMBAL: ClassVar[float] = 0.3  # degrees
    THRESHOLD_LIFT: ClassVar[int] = 5000  # pulses = 0.5mm

    MAX_GIMBAL_VELOCITY_DEG: ClassVar[float] = 30.0
    MAX_LIFT_SPEED_PARAM: ClassVar[int] = 1200
    MIN_LIFT_SPEED_PARAM: ClassVar[int] = 1
    _PROJECT_ROOT: ClassVar[Path] = Path(__file__).resolve().parent.parent

    def __init__(
        self,
        sequence_file: str | None = None,
        logger: ModuleInterface | None = None,
    ) -> None:
        """Initialize the orchestrator, optionally loading a sequence file."""
        self.timeline: list[Point] = []
        self._running: bool = False
        self._stopped: threading.Event = threading.Event()
        self._sequence_file: str | None = None
        self.log: ModuleInterface | BaseDummyLog

        if logger:
            self.log = logger
        else:
            from . import get_orchestrator_logger

            module_logger = get_orchestrator_logger()
            self.log = module_logger if module_logger else _DummyLog()

        if sequence_file:
            self.load(sequence_file)

    def start(self) -> bool:
        """Check hardware enable status (call before ``run()``)."""
        self.log.info("Checking hardware status...")

        gimbal_enabled = motors.is_enabled()
        lift_enabled = lift.is_enabled()

        self.log.info(
            f"Gimbal enabled: {gimbal_enabled}, Lift enabled: {lift_enabled}"
        )

        if not gimbal_enabled:
            self.log.warning(
                "Gimbal not enabled! Please enable before running sequence."
            )

        if not lift_enabled:
            self.log.warning(
                "Lift not enabled! Please enable before running sequence."
            )

        return gimbal_enabled and lift_enabled

    def stop(self) -> None:
        """Emergency stop all motion.

        ``_running`` is intentionally left untouched: it is only reset in
        ``run()``'s finally block, so a second ``run()`` is rejected while the
        previous one is still winding down (closes the stop->run race window).
        """
        self._stopped.set()
        self._stop_all_motion()

        self.log.info("Orchestrator stopped")

    def _stop_all_motion(self) -> None:
        """Stop all motion subsystems controlled by the orchestrator."""
        self.log.info("Stopping all motion subsystems (chassis, gimbal, lift)...")
        stop_actions = (
            ("chassis", chassis.stop),
            ("motors", motors.stop),
            ("lift", lift.stop),
        )
        for name, action in stop_actions:
            try:
                action()
            except Exception as e:
                self.log.warning(f"Failed to stop {name}: {e}")

    def close(self) -> None:
        """Close the orchestrator."""
        self.stop()
        self.log.info("Orchestrator closed (hardware remains active)")

    def _wait(self, wait_time: float) -> None:
        """Wait for the specified time, respecting stop signals."""
        if wait_time <= 0:
            return

        elapsed = 0.0
        while elapsed < wait_time and not self._stopped.is_set():
            sleep_interval = min(0.5, wait_time - elapsed)
            time.sleep(sleep_interval)
            elapsed += sleep_interval

    def load(self, path: str) -> Orchestrator:
        """Load a sequence file."""
        found_path = self._resolve_sequence_path(path)
        self._sequence_file = str(found_path)

        with open(found_path, encoding="utf-8") as f:
            data = json.load(f)

        normalized_timeline = validate_and_normalize_sequence_data(data)
        self.timeline = []
        for p in normalized_timeline:
            self.timeline.append(
                Point(
                    time=p["time"],
                    car_speed=p["car"]["speed"],
                    car_direction=p["car"]["direction"],
                    car_steering=p["car"]["steering"],
                    yaw=p["gimbal"]["yaw"],
                    pitch=p["gimbal"]["pitch"],
                    roll=p["gimbal"]["roll"],
                    height=p["height"],
                )
            )

        self.log.info(f"Loaded {len(self.timeline)} points from {path}")
        self._stopped.clear()

        return self

    def _resolve_sequence_path(self, path: str) -> Path:
        """Resolve a sequence file path while keeping access inside the project root."""
        project_root = self._PROJECT_ROOT
        raw_path = Path(path)
        candidate_paths: list[Path] = []

        if raw_path.is_absolute():
            candidate_paths.append(raw_path)
        else:
            try:
                normalized = normalize_sequence_filename(path)
                candidate_paths.append(project_root / normalized)
            except ValueError:
                pass

            candidate_paths.append(project_root / raw_path)
            candidate_paths.append(Path.cwd() / raw_path)

        search_paths: list[str] = []
        for candidate in candidate_paths:
            try:
                resolved = candidate.resolve(strict=False)
                search_paths.append(str(resolved))
                resolved.relative_to(project_root)
            except ValueError as exc:
                raise ValueError(
                    f"Sequence path must stay within project root: {path}"
                ) from exc

            if resolved.exists() and resolved.is_file():
                return resolved

        raise FileNotFoundError(
            f"Sequence file not found: {path} (searched: {search_paths})"
        )

    def run(self) -> dict[str, Any]:
        """Execute the loaded sequence with open-loop velocity preset strategy.

        Returns:
            dict: ``{"status": "completed"/"stopped"/"error", "message": str}``
        """
        if not self.timeline:
            msg = "No sequence loaded"
            self.log.warning(msg)
            return {"status": "error", "message": msg}

        if self._running:
            msg = "Sequence already running"
            self.log.warning(msg)
            return {"status": "error", "message": msg}

        self._running = True
        if self._stopped.is_set():
            # stop() 恰好在启动竞态窗口内被调用：不执行任何动作，直接返回停止状态
            self._running = False
            msg = "Sequence stopped before execution started"
            self.log.info(msg)
            return {"status": "stopped", "message": msg}

        self.log.info(f"Starting sequence: {len(self.timeline)} points")

        result: dict[str, Any] = {"status": "error", "message": "Sequence did not finish"}
        stop_error: str | None = None
        try:
            positioning_result = self._position_to_first_point()
            if positioning_result is not None:
                result = positioning_result
            else:
                self._execute_timeline_loop()
                status = "stopped" if self._stopped.is_set() else "completed"
                result = {"status": status, "message": f"Sequence {status}"}

        except Exception as e:
            self.log.error(f"Sequence error: {e}")
            self._stopped.set()
            self._stop_all_motion()
            result = {"status": "error", "message": str(e)}

        finally:
            try:
                if chassis.stop() is False:
                    stop_error = "Final chassis stop was not delivered"
            except Exception as e:
                stop_error = f"Final chassis stop failed: {e}"
            if stop_error:
                self.log.error(stop_error)
                self._stopped.set()
                self._stop_all_motion()
            self._running = False

        if stop_error:
            message = f"{result['message']}; {stop_error}" if result["status"] == "error" else stop_error
            result = {"status": "error", "message": message}
        self.log.info(f"Sequence {result['status']}")
        return result

    def _position_to_first_point(self) -> dict[str, Any] | None:
        """Move all subsystems to the first timeline point (t=0).

        Returns ``None`` on success, or an error dict on failure.
        """
        first_point = self.timeline[0]
        self.log.info("Moving to initial position (t=0)...")

        current_gimbal = self._normalize_gimbal_positions(motors.get_all_pos())
        current_lift = lift.get_position()

        with ThreadPoolExecutor(3) as executor:
            futures = {
                executor.submit(self._move_car_to_target, first_point, 2.0): "car",
                executor.submit(
                    self._move_gimbal_to_target, first_point, current_gimbal, 10.0
                ): "gimbal",
                executor.submit(
                    self._move_lift_to_target, first_point, current_lift, 10.0
                ): "lift",
            }

            for future, name in futures.items():
                try:
                    if future.result() is False:
                        if self._stopped.is_set():
                            # 用户主动停止导致的 False 不算定位超时，走正常停止路径
                            self.log.info(
                                f"Sequence stopped during {name} initial positioning"
                            )
                            return {"status": "stopped", "message": "Sequence stopped"}
                        self.log.error(
                            f"{name} failed to reach initial position within timeout"
                        )
                        self.stop()
                        return {
                            "status": "error",
                            "message": f"{name} initial positioning timeout",
                        }
                except Exception as e:
                    self.log.error(
                        f"{name} error during initial positioning: {e}"
                    )
                    self.stop()
                    return {"status": "error", "message": str(e)}

        if self._stopped.is_set():
            self.log.info("Sequence stopped during initial positioning")
            return {"status": "stopped", "message": "Sequence stopped"}

        self.log.info(
            "Initial position reached. Starting timeline execution..."
        )
        return None

    @staticmethod
    def _coerce_gimbal_axis_value(value: Any) -> float | None:
        """Normalize gimbal feedback values to finite floats when possible."""
        try:
            numeric = float(value)
        except (TypeError, ValueError):
            return None
        return numeric if math.isfinite(numeric) else None

    def _normalize_gimbal_positions(
        self, positions: dict[str, Any] | None
    ) -> dict[str, float | None]:
        """Normalize partial or invalid gimbal feedback to a fixed axis map."""
        source = positions or {}
        return {
            axis: self._coerce_gimbal_axis_value(source.get(axis))
            for axis in ("yaw", "pitch", "roll")
        }

    def _execute_timeline_loop(self) -> None:
        """Execute open-loop timeline from point 1 onwards."""
        start_time = time.monotonic()
        first_point = self.timeline[0]

        prev_gimbal_pos = {
            "yaw": first_point.yaw,
            "pitch": first_point.pitch,
            "roll": first_point.roll,
        }
        prev_lift_pos = mm_to_pulse(first_point.height)

        # 整个 run 复用同一个线程池，避免每个时间点重复创建/销毁 3 个线程
        with ThreadPoolExecutor(
            max_workers=3, thread_name_prefix="sequence-exec"
        ) as executor:
            for i, point in enumerate(self.timeline):
                if self._stopped.is_set():
                    self.log.info("Sequence stopped by user")
                    break

                if i == 0:
                    self.log.info(
                        f"Point 1/{len(self.timeline)}: t=0s (initial position)"
                    )
                    continue

                prev_point = self.timeline[i - 1]
                target_time = point.time
                duration = target_time - prev_point.time

                elapsed = time.monotonic() - start_time
                wait_time = target_time - duration - elapsed
                if wait_time > 0:
                    self.log.info(
                        f"Wait {wait_time:.1f}s before moving to t={point.time}s"
                    )
                    self._wait(wait_time)

                if self._stopped.is_set():
                    break

                self.log.info(
                    f"Point {i + 1}/{len(self.timeline)}: t={point.time}s, duration={duration:.1f}s"
                )

                gimbal_speeds = self._calc_gimbal_speeds(
                    prev_gimbal_pos, point, duration
                )
                lift_speed_param = self._calc_lift_speed(prev_lift_pos, point, duration)

                # 车辆按"区间起始态保持"模型执行：在 [t_{i-1}, t_i) 内保持上一个点的车状态
                # （末点无后续区间，车状态由 run() 的 finally 统一停车收尾）。
                # 注意不要改成 point——那会让车辆在 t=0 就跳变到下一时间点的状态。
                futures = [
                    executor.submit(self._send_car_command, prev_point, duration),
                    executor.submit(self._send_gimbal_command, point, gimbal_speeds),
                    executor.submit(self._send_lift_command, point, lift_speed_param),
                ]
                done, not_done = wait(
                    futures, timeout=max(duration * 2, 10.0), return_when=FIRST_EXCEPTION
                )
                for future in done:
                    error = future.exception()
                    if error is not None:
                        self.stop()
                        raise RuntimeError(f"Command error at t={point.time}s: {error}") from error
                if not_done:
                    self.stop()
                    raise TimeoutError(f"Timeout waiting for futures at t={point.time}s")

                prev_gimbal_pos = {
                    "yaw": point.yaw,
                    "pitch": point.pitch,
                    "roll": point.roll,
                }
                prev_lift_pos = mm_to_pulse(point.height)

                self.log.info(f"Completed point {i + 1} at t={point.time}s")

    def _calc_gimbal_speeds(
        self, start_pos: dict[str, float], point: Point, duration: float
    ) -> dict[str, float]:
        """Calculate gimbal axis speeds (deg/s)."""
        targets = {"yaw": point.yaw, "pitch": point.pitch, "roll": point.roll}
        speeds: dict[str, float] = {}

        for axis, target_val in targets.items():
            distance = target_val - start_pos[axis]
            if duration > 0:
                speed = abs(distance) / duration
            else:
                speed = self.MAX_GIMBAL_VELOCITY_DEG

            speed = min(speed, self.MAX_GIMBAL_VELOCITY_DEG)
            speeds[axis] = speed

        return speeds

    def _calc_lift_speed(self, start_pos: float, point: Point, duration: float) -> int:
        """Calculate lift speed parameter (1-1200)."""
        target = mm_to_pulse(point.height)
        distance = abs(target - start_pos)

        if duration > 0:
            # speed_param * 100 = actual speed (pps)；向上取整避免开环速度偏小
            speed_param = math.ceil(distance / (duration * 100))
        else:
            speed_param = 1000

        speed_param = max(
            self.MIN_LIFT_SPEED_PARAM, min(self.MAX_LIFT_SPEED_PARAM, speed_param)
        )

        return speed_param

    def _send_car_command(self, point: Point, duration: float) -> None:
        """Send car command (open-loop)."""
        if point.car_direction == "stop":
            # "stop" 方向表示本拍车辆保持停止，不能像 "backward" 那样换算成倒挡指令
            self.log.info("[Car] Command: stop (held during the point duration)")
            if chassis.stop() is False:
                raise RuntimeError('Chassis stop frame not delivered')
            return

        speed = (
            point.car_speed if point.car_direction == "forward" else -point.car_speed
        )

        self.log.info(
            f"[Car] Command: speed={speed:.2f}m/s, steering={point.car_steering}°, duration={duration:.2f}s"
        )

        start = time.monotonic()
        while time.monotonic() - start < duration:
            if self._stopped.is_set():
                break
            gear = Gear.D if point.car_direction == "forward" else Gear.R
            if chassis.move(gear, abs(speed), point.car_steering) is False:
                raise RuntimeError('Chassis motion frame not delivered')
            time.sleep(0.01)

        self.log.info(
            f"[Car] Command completed: speed={speed:.2f}m/s for {duration:.2f}s"
        )

    def _send_gimbal_command(self, point: Point, speeds: dict[str, float]) -> None:
        """Send gimbal command (open-loop)."""
        targets = {"yaw": point.yaw, "pitch": point.pitch, "roll": point.roll}

        self.log.info(f"[Gimbal] Command: targets={targets}, speeds={speeds}")

        for axis, target_val in targets.items():
            if self._stopped.is_set():
                return
            if motors.set_pos(axis, target_val, velocity=speeds[axis]) is False:
                raise RuntimeError(f'Gimbal {axis} frame not delivered')

    def _send_lift_command(self, point: Point, speed_param: int) -> None:
        """Send lift command (open-loop)."""
        target = mm_to_pulse(point.height)

        self.log.info(
            f"[Lift] Command: target={point.height:.1f}mm ({target} pulses), speed_param={speed_param}"
        )

        if self._stopped.is_set():
            return
        if lift.move_to(target, speed=speed_param) is False:
            raise RuntimeError('Lift motion frame not delivered')

    def _move_car_to_target(self, point: Point, timeout: float = 2.0) -> bool:
        """Car initial positioning (sets initial state, no actual motion)."""
        self.log.info(
            f"[Car] Initial position: speed={point.car_speed:.2f}m/s (will start at t=0)"
        )

        if chassis.stop() is False:
            return False

        self.log.info("[Car] Initial position ready (stopped, waiting for t=0)")
        return True

    def _move_gimbal_to_target(
        self, point: Point, start_pos: dict[str, float | None], timeout: float = 5.0
    ) -> bool:
        """Gimbal initial positioning (closed-loop)."""
        targets = {"yaw": point.yaw, "pitch": point.pitch, "roll": point.roll}
        start_pos = self._normalize_gimbal_positions(start_pos)
        start = time.monotonic()

        self.log.info(f"[Gimbal] Initial move: {start_pos} -> {targets}")

        while True:
            if self._stopped.is_set():
                return False

            elapsed = time.monotonic() - start
            currents = self._normalize_gimbal_positions(motors.get_all_pos())

            done = False
            if all(currents[axis] is not None for axis in targets):
                errors = {
                    axis: targets[axis] - cast(float, currents[axis]) for axis in targets
                }
                done = all(
                    abs(errors[axis]) < self.THRESHOLD_GIMBAL for axis in targets
                )
            if done:
                finals = self._normalize_gimbal_positions(motors.get_all_pos())
                self.log.info(f"[Gimbal] Initial position reached: {finals}")
                return True

            if elapsed >= timeout:
                finals = self._normalize_gimbal_positions(motors.get_all_pos())
                self.log.warning(
                    f"[Gimbal] Initial position timeout! Current: {finals}, Target: {targets}"
                )
                return False

            for axis in targets:
                motors.set_pos(axis, targets[axis], velocity=20.0)

            time.sleep(0.05)

    def _move_lift_to_target(
        self, point: Point, start_pos: float, timeout: float = 5.0
    ) -> bool:
        """Lift initial positioning (closed-loop)."""
        target = mm_to_pulse(point.height)
        start = time.monotonic()

        self.log.info(
            f"[Lift] Initial move: {start_pos / 1e4:.1f}mm -> {point.height:.1f}mm"
        )

        # 绝对目标只需下发一次（发送失败才重发），避免每拍重发引起驱动器抖动
        sent = False
        while True:
            if self._stopped.is_set():
                return False

            elapsed = time.monotonic() - start
            current = lift.get_position()
            error = target - current

            if abs(error) < self.THRESHOLD_LIFT:
                final = lift.get_position()
                self.log.info(
                    f"[Lift] Initial position reached: {final / 1e6:.3f}m"
                )
                return True

            if elapsed >= timeout:
                final = lift.get_position()
                self.log.warning(
                    f"[Lift] Initial position timeout! Current: {final / 1e6:.3f}m, Target: {point.height / 1e3:.3f}m"
                )
                return False

            if not sent:
                sent = lift.move_to(target, speed=1000)
            time.sleep(0.05)

    def __enter__(self) -> Orchestrator:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self.close()


__all__ = ["Orchestrator", "Point"]
