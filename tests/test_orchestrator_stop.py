from __future__ import annotations
"""编排器核心逻辑测试: stop, load, execute_point"""
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock

import pytest

import orchestrator.core as orch_core
from orchestrator import (
    Orchestrator,
    Point,
    get_orchestrator_logger,
    set_orchestrator_logger,
)
from chassis import Gear
from lift import mm_to_pulse


class TestOrchestratorStop:
    def test_stop_sets_event(self) -> None:
        orch = Orchestrator()
        orch._stopped.clear()
        orch.stop()
        assert orch._stopped.is_set()

    def test_stop_on_fresh_orchestrator_sets_stop_event(self) -> None:
        """未启动过序列的编排器 stop() 必须安全且置位停止事件。"""
        orch = Orchestrator()
        assert not orch._stopped.is_set()
        orch.stop()  # should not raise
        assert orch._stopped.is_set()
        assert orch._running is False


class TestOrchestratorLoad:
    def test_load_from_file_path(self) -> None:
        seq_data = {
            "name": "test",
            "description": "load test",
            "timeline": [
                {"time": 0, "car": {"speed": 0, "direction": "forward", "steering": 0},
                 "gimbal": {"yaw": 0, "pitch": 0, "roll": 0}, "lift": {"height": 0}},
                {"time": 1, "car": {"speed": 1, "direction": "forward", "steering": 0},
                 "gimbal": {"yaw": 10, "pitch": 0, "roll": 0}, "lift": {"height": 100}},
            ],
        }
        project_root = Path(__file__).resolve().parents[1]
        seq_file = project_root / "_orch_test.json"
        with open(seq_file, "w", encoding="utf-8") as f:
            json.dump(seq_data, f)

        try:
            orch = Orchestrator()
            orch.load(str(seq_file))
            assert orch.timeline is not None
            assert len(orch.timeline) == len(seq_data["timeline"])
        finally:
            seq_file.unlink(missing_ok=True)

    def test_load_missing_file_raises(self) -> None:
        orch = Orchestrator()
        with pytest.raises((FileNotFoundError, OSError)):
            orch.load("seq_missing_test_file.json")

    def test_load_rejects_absolute_path_outside_project_root(self) -> None:
        orch = Orchestrator()
        outside_file = Path(__file__).resolve().parents[1].parent / "seq_outside_project.json"
        with pytest.raises(ValueError, match="project root"):
            orch.load(str(outside_file))


class TestOrchestratorSpeedCalc:
    def test_gimbal_speeds_within_limit(self) -> None:
        orch = Orchestrator()
        start = {"yaw": 0, "pitch": 0, "roll": 0}
        point = Point(time=0.5, car_speed=0, car_direction="forward",
                       car_steering=0, yaw=60, pitch=0, roll=0, height=0)
        speeds = orch._calc_gimbal_speeds(start, point, 0.5)
        assert speeds["yaw"] <= orch.MAX_GIMBAL_VELOCITY_DEG

    def test_lift_speed_within_range(self) -> None:
        from lift import mm_to_pulse
        orch = Orchestrator()
        start = mm_to_pulse(0)
        point = Point(time=100.0, car_speed=0, car_direction="forward",
                      car_steering=0, yaw=0, pitch=0, roll=0, height=500)
        speed = orch._calc_lift_speed(start, point, 100.0)
        assert orch.MIN_LIFT_SPEED_PARAM <= speed <= orch.MAX_LIFT_SPEED_PARAM
        # 500mm / 100s → 500 pps，应落在速度参数范围内
        assert speed == 500


class _FakeClock:
    """Deterministic clock replacing time.time/time.sleep inside orchestrator."""

    def __init__(self) -> None:
        self.now = 0.0

    def time(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += max(seconds, 0.0)


@pytest.fixture
def fake_clock(monkeypatch: pytest.MonkeyPatch) -> _FakeClock:
    clock = _FakeClock()
    monkeypatch.setattr(
        orch_core, "time", SimpleNamespace(time=clock.time, monotonic=clock.time, sleep=clock.sleep)
    )
    return clock


@pytest.fixture
def hw(monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    """Mock the three hardware singletons used by orchestrator.core."""
    chassis_mock = MagicMock()
    motors_mock = MagicMock()
    lift_mock = MagicMock()
    monkeypatch.setattr(orch_core, "chassis", chassis_mock)
    monkeypatch.setattr(orch_core, "motors", motors_mock)
    monkeypatch.setattr(orch_core, "lift", lift_mock)
    return SimpleNamespace(chassis=chassis_mock, motors=motors_mock, lift=lift_mock)


@pytest.fixture
def no_module_logger(monkeypatch: pytest.MonkeyPatch) -> None:
    """Force Orchestrator to fall back to _DummyLog."""
    monkeypatch.setattr("orchestrator._orchestrator_logger", None)


def _point(
    t: float = 0.0,
    speed: float = 0.0,
    direction: str = "forward",
    steering: float = 0.0,
    yaw: float = 0.0,
    pitch: float = 0.0,
    roll: float = 0.0,
    height: float = 0.0,
) -> Point:
    return Point(
        time=t,
        car_speed=speed,
        car_direction=direction,
        car_steering=steering,
        yaw=yaw,
        pitch=pitch,
        roll=roll,
        height=height,
    )


def _write_seq(project_root: Path, name: str, timeline: list[dict[str, Any]]) -> Path:
    """Write a valid sequence file under the project root and return its path."""
    seq_file = project_root / name
    seq_file.write_text(json.dumps({"name": name, "timeline": timeline}), encoding="utf-8")
    return seq_file


_BASE_SEQ_TIMELINE = [
    {
        "time": 0,
        "car": {"speed": 0, "direction": "forward", "steering": 0},
        "gimbal": {"yaw": 0, "pitch": 0, "roll": 0},
        "lift": {"height": 0},
    },
    {
        "time": 2,
        "car": {"speed": 0.5, "direction": "forward", "steering": 3},
        "gimbal": {"yaw": 15, "pitch": -10, "roll": 5},
        "lift": {"height": 100},
    },
    {
        "time": 5,
        "car": {"speed": 0, "direction": "forward", "steering": 0},
        "gimbal": {"yaw": 0, "pitch": 0, "roll": 0},
        "lift": {"height": 0},
    },
]


class TestDummyLog:
    """Cover orchestrator.core._DummyLog state/can handlers."""

    def test_dummy_log_state_variants(
        self, no_module_logger: None, capsys: pytest.CaptureFixture[str]
    ) -> None:
        orch = Orchestrator()
        assert isinstance(orch.log, orch_core._DummyLog)

        orch.log.state(status="started", points=3)
        orch.log.state(status="completed")
        orch.log.state(status="stopped")
        orch.log.state(status="point_start", current=1, total=3, time=2.0)
        orch.log.state(status="point_done", current=1)
        orch.log.state(status="other")  # unknown status: no branch taken

        orch.log.can_tx(0x123, b"\xaa\xbb")
        orch.log.can_rx(0x456, b"\x01")

        out = capsys.readouterr().out
        assert "Sequence started: 3 points" in out
        assert "Sequence completed" in out
        assert "Sequence stopped" in out
        assert "Point 1/3: t=2.0s" in out
        assert "Point 1 completed" in out
        assert "other" not in out


class TestLoggerSelection:
    def test_custom_logger_is_used(self) -> None:
        logger = MagicMock()
        orch = Orchestrator(logger=logger)
        assert orch.log is logger

    def test_module_logger_is_used_when_set(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        logger = MagicMock()
        monkeypatch.setattr("orchestrator._orchestrator_logger", logger)
        orch = Orchestrator()
        assert orch.log is logger

    def test_set_and_get_module_logger(self) -> None:
        logger = MagicMock()
        set_orchestrator_logger(logger)
        try:
            assert get_orchestrator_logger() is logger
        finally:
            set_orchestrator_logger(None)

    def test_init_loads_sequence_file(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        logger = MagicMock()
        project_root = Path(__file__).resolve().parents[1]
        seq_file = _write_seq(project_root, "_orch_init_load.json", _BASE_SEQ_TIMELINE)
        try:
            orch = Orchestrator(sequence_file=str(seq_file), logger=logger)
            assert len(orch.timeline) == 3
            assert orch._sequence_file == str(seq_file)
        finally:
            seq_file.unlink(missing_ok=True)


class TestStart:
    @pytest.mark.parametrize(
        ("gimbal_enabled", "lift_enabled", "expected"),
        [
            (True, True, True),
            (True, False, False),
            (False, True, False),
            (False, False, False),
        ],
    )
    def test_start_checks_enable_status(
        self,
        hw: SimpleNamespace,
        gimbal_enabled: bool,
        lift_enabled: bool,
        expected: bool,
    ) -> None:
        hw.motors.is_enabled.return_value = gimbal_enabled
        hw.lift.is_enabled.return_value = lift_enabled
        orch = Orchestrator(logger=MagicMock())
        assert orch.start() is expected


class TestStopAndClose:
    def test_stop_calls_all_motion_stops(self, hw: SimpleNamespace) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch._stopped.clear()
        orch.stop()
        hw.chassis.stop.assert_called_once()
        hw.motors.stop.assert_called_once()
        hw.lift.stop.assert_called_once()
        assert orch._stopped.is_set()

    def test_stop_tolerates_stop_failures(self, hw: SimpleNamespace) -> None:
        hw.chassis.stop.side_effect = RuntimeError("chassis down")
        hw.motors.stop.side_effect = RuntimeError("motor down")
        hw.lift.stop.side_effect = RuntimeError("lift down")
        logger = MagicMock()
        orch = Orchestrator(logger=logger)
        orch._stopped.clear()
        orch.stop()  # must not raise
        assert logger.warning.call_count == 3

    def test_close_logs_and_stops(self, hw: SimpleNamespace) -> None:
        logger = MagicMock()
        orch = Orchestrator(logger=logger)
        orch.close()
        hw.chassis.stop.assert_called_once()
        logger.info.assert_any_call("Orchestrator closed (hardware remains active)")

    def test_context_manager_closes(self, hw: SimpleNamespace) -> None:
        logger = MagicMock()
        with Orchestrator(logger=logger) as orch:
            assert isinstance(orch, Orchestrator)
        hw.chassis.stop.assert_called_once()
        logger.info.assert_any_call("Orchestrator closed (hardware remains active)")


class TestWait:
    def test_wait_non_positive_returns_immediately(self, fake_clock: _FakeClock) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch._wait(0)
        orch._wait(-1.0)
        assert fake_clock.now == 0.0

    def test_wait_full_duration(self, fake_clock: _FakeClock) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch._wait(1.5)
        assert fake_clock.now == 1.5

    def test_wait_partial_interval(self, fake_clock: _FakeClock) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch._wait(0.3)
        assert fake_clock.now == 0.3

    def test_wait_respects_stop(self, fake_clock: _FakeClock) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch._stopped.set()
        orch._wait(5.0)
        assert fake_clock.now == 0.0


class TestResolvePath:
    def test_load_path_with_directory_component_raises_not_found(self) -> None:
        """normalize_sequence_filename() raises -> caught, then FileNotFoundError."""
        orch = Orchestrator(logger=MagicMock())
        with pytest.raises(FileNotFoundError):
            orch.load("sub_dir/seq_demo.json")


class TestRun:
    def test_run_without_timeline_returns_error(self) -> None:
        orch = Orchestrator(logger=MagicMock())
        result = orch.run()
        assert result["status"] == "error"
        assert "No sequence loaded" in result["message"]

    def test_run_rejects_second_run(self, hw: SimpleNamespace) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch.timeline = [_point()]
        orch._running = True
        result = orch.run()
        assert result["status"] == "error"
        assert "already running" in result["message"]

    def test_run_stop_race_window(
        self, hw: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """A stop before executor scheduling must prevent any motion."""
        orch = Orchestrator(logger=MagicMock())
        orch.timeline = [_point()]
        orch._stopped.set()
        result = orch.run()
        assert result["status"] == "stopped"
        hw.chassis.send_control.assert_not_called()
        hw.motors.set_pos.assert_not_called()

    def test_run_completed_full_flow(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        hw.motors.get_all_pos.return_value = {"yaw": 0.0, "pitch": 0.0, "roll": 0.0}
        hw.lift.get_position.return_value = 0
        logger = MagicMock()
        orch = Orchestrator(logger=logger)
        project_root = Path(__file__).resolve().parents[1]
        seq_file = _write_seq(project_root, "_orch_run_seq.json", _BASE_SEQ_TIMELINE)
        try:
            orch.load(str(seq_file))
            result = orch.run()
            assert result["status"] == "completed"
            # multi-axis commands were dispatched during timeline execution
            assert hw.motors.set_pos.call_count >= 3
            assert hw.lift.move_to.call_count >= 1
            assert hw.chassis.move.call_count >= 1
        finally:
            seq_file.unlink(missing_ok=True)

    def test_run_backward_car_direction(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        hw.motors.get_all_pos.return_value = {"yaw": 0.0, "pitch": 0.0, "roll": 0.0}
        hw.lift.get_position.return_value = 0
        orch = Orchestrator(logger=MagicMock())
        orch.timeline = [
            _point(t=0.0),
            _point(t=2.0, speed=0.5, direction="backward", steering=-5),
            _point(t=4.0),
        ]
        result = orch.run()
        assert result["status"] == "completed"
        assert hw.chassis.move.call_count > 0
        # backward -> reverse gear
        assert any(call.args[0] == Gear.R for call in hw.chassis.move.call_args_list)

    def test_run_stopped_during_initial_positioning(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        # gimbal never reaches target; stop flag (raised mid-positioning by the
        # first feedback read) makes positioning abort with a stopped status
        orch = Orchestrator(logger=MagicMock())
        orch.timeline = [_point()]

        def _get_all_pos() -> dict[str, float]:
            orch._stopped.set()
            return {"yaw": 90.0, "pitch": 90.0, "roll": 90.0}

        hw.motors.get_all_pos.side_effect = _get_all_pos
        hw.lift.get_position.return_value = 0
        result = orch.run()
        assert result["status"] == "stopped"

    def test_run_initial_positioning_timeout(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        # gimbal never converges and no stop -> timeout error
        hw.motors.get_all_pos.return_value = {"yaw": 90.0, "pitch": 90.0, "roll": 90.0}
        hw.lift.get_position.return_value = 0
        orch = Orchestrator(logger=MagicMock())
        orch.timeline = [_point()]
        result = orch.run()
        assert result["status"] == "error"
        assert "initial positioning timeout" in result["message"]
        hw.motors.stop.assert_called()
        hw.lift.stop.assert_called()
        assert orch._stopped.is_set()

    def test_run_exception_during_initial_positioning(
        self, hw: SimpleNamespace, fake_clock: _FakeClock, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch.timeline = [_point()]

        def boom(*_args: Any, **_kwargs: Any) -> bool:
            raise RuntimeError("car exploded")

        monkeypatch.setattr(orch, "_move_car_to_target", boom)
        result = orch.run()
        assert result["status"] == "error"
        assert "car exploded" in result["message"]
        hw.motors.stop.assert_called()
        hw.lift.stop.assert_called()
        assert orch._stopped.is_set()

    def test_run_exception_in_timeline_loop(
        self, hw: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch.timeline = [_point()]

        def boom() -> dict[str, Any] | None:
            raise RuntimeError("timeline boom")

        monkeypatch.setattr(orch, "_position_to_first_point", boom)
        result = orch.run()
        assert result["status"] == "error"
        assert "timeline boom" in result["message"]

    @pytest.mark.parametrize("failure", [False, RuntimeError("final stop failed")])
    def test_run_finally_reports_chassis_stop_failure(
        self, hw: SimpleNamespace, monkeypatch: pytest.MonkeyPatch, failure: Any
    ) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch.timeline = [_point()]
        monkeypatch.setattr(orch, "_position_to_first_point", lambda: None)
        monkeypatch.setattr(orch, "_execute_timeline_loop", lambda: None)
        if isinstance(failure, Exception):
            hw.chassis.stop.side_effect = failure
        else:
            hw.chassis.stop.return_value = failure
        result = orch.run()
        assert result["status"] == "error"
        assert "Final chassis stop" in result["message"]
        assert orch._running is False
        assert orch._stopped.is_set()
        hw.motors.stop.assert_called_once()
        hw.lift.stop.assert_called_once()


class TestPositionToFirstPoint:
    def test_success_returns_none(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        hw.motors.get_all_pos.return_value = {"yaw": 0.0, "pitch": 0.0, "roll": 0.0}
        hw.lift.get_position.return_value = 0
        orch = Orchestrator(logger=MagicMock())
        orch.timeline = [_point()]
        assert orch._position_to_first_point() is None

    def test_stop_flag_after_positioning(
        self, hw: SimpleNamespace, fake_clock: _FakeClock, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        hw.motors.get_all_pos.return_value = {"yaw": 0.0, "pitch": 0.0, "roll": 0.0}
        hw.lift.get_position.return_value = 0
        orch = Orchestrator(logger=MagicMock())
        orch.timeline = [_point()]

        # 三个 _move_* 全部成功（不因 stop 标志提前中止），stop 只在定位
        # 全部完成后置位，确定性覆盖 run() 主循环的最终 stop 检查
        monkeypatch.setattr(orch, "_move_car_to_target", lambda *_a, **_k: True)
        monkeypatch.setattr(orch, "_move_gimbal_to_target", lambda *_a, **_k: True)

        def move_then_stop(*_args: Any, **_kwargs: Any) -> bool:
            orch._stopped.set()
            return True

        monkeypatch.setattr(orch, "_move_lift_to_target", move_then_stop)
        result = orch._position_to_first_point()
        assert result == {"status": "stopped", "message": "Sequence stopped"}


class TestGimbalPositionHelpers:
    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("12.5", 12.5),
            (5, 5.0),
            (None, None),
            ("nan", None),
            ("inf", None),
            ("abc", None),
        ],
    )
    def test_coerce_gimbal_axis_value(
        self, raw: Any, expected: float | None
    ) -> None:
        assert orch_core.Orchestrator._coerce_gimbal_axis_value(raw) == expected

    def test_normalize_gimbal_positions_empty(self) -> None:
        orch = Orchestrator(logger=MagicMock())
        assert orch._normalize_gimbal_positions(None) == {
            "yaw": None,
            "pitch": None,
            "roll": None,
        }

    def test_normalize_gimbal_positions_partial(self) -> None:
        orch = Orchestrator(logger=MagicMock())
        assert orch._normalize_gimbal_positions({"yaw": 1.5}) == {
            "yaw": 1.5,
            "pitch": None,
            "roll": None,
        }


class TestExecuteTimelineLoop:
    def test_loop_breaks_when_stopped_at_start(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch.timeline = [_point(), _point(t=2.0, speed=0.5)]
        orch._stopped.set()
        orch._execute_timeline_loop()  # must return without dispatching
        assert hw.chassis.move.call_count == 0

    def test_loop_wait_then_stop_breaks(
        self, hw: SimpleNamespace, fake_clock: _FakeClock, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """A stop arriving right after a wait aborts the timeline loop."""
        orch = Orchestrator(logger=MagicMock())
        # 车命令使用 prev_point：point0 用 "stop" 使 i=1 的车命令不推进时钟，
        # 因此 i=2 时 elapsed=0、wait_time=4-2-0=2>0，触发 wait 分支
        orch.timeline = [
            _point(t=0.0, direction="stop"),
            _point(t=2.0, speed=0.5),
            _point(t=4.0),
        ]

        def _wait_then_stop(wait_time: float) -> None:
            original_wait(wait_time)
            orch._stopped.set()

        original_wait = orch._wait
        monkeypatch.setattr(orch, "_wait", _wait_then_stop)
        orch._execute_timeline_loop()
        # 第一点跳过；第二点下发（stop 车命令）；第三点在 wait 后被 stop 中止
        assert hw.chassis.stop.call_count >= 1
        assert hw.chassis.move.call_count == 0
        assert any(
            "Wait 2.0s" in str(call.args) for call in orch.log.info.call_args_list
        )

    def test_loop_future_timeout_warns(
        self, hw: SimpleNamespace, fake_clock: _FakeClock, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch.timeline = [_point(), _point(t=2.0, speed=0.5)]

        def fake_wait(futures: Any, timeout: float, **kwargs: Any) -> tuple[Any, Any]:
            return set(), set(futures)

        monkeypatch.setattr(orch_core, "wait", fake_wait)
        with pytest.raises(TimeoutError, match="Timeout waiting for futures"):
            orch._execute_timeline_loop()
        assert orch._stopped.is_set()

    def test_loop_command_exception_warns(
        self, hw: SimpleNamespace, fake_clock: _FakeClock, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch.timeline = [_point(), _point(t=2.0, speed=0.5)]

        def boom(_point: Point, _duration: float) -> None:
            raise RuntimeError("send failed")

        monkeypatch.setattr(orch, "_send_car_command", boom)
        with pytest.raises(RuntimeError, match="Command error at t=2.0s"):
            orch._execute_timeline_loop()
        assert orch._stopped.is_set()


class TestSpeedCalc:
    def test_lift_speed_duration_zero_uses_default(self) -> None:
        orch = Orchestrator(logger=MagicMock())
        point = _point(t=2.0, height=100.0)
        assert orch._calc_lift_speed(mm_to_pulse(0), point, 0) == 1000

    def test_lift_speed_clamps_to_min(self) -> None:
        orch = Orchestrator(logger=MagicMock())
        point = _point(t=2.0, height=0.0)  # zero distance -> ceil(0) = 0 -> clamped to 1
        assert orch._calc_lift_speed(mm_to_pulse(0), point, 2.0) == 1


class TestSendCommands:
    def test_send_car_command_stop(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch._send_car_command(_point(t=2.0, direction="stop"), 2.0)
        hw.chassis.stop.assert_called_once()
        assert hw.chassis.move.call_count == 0

    def test_send_car_command_forward(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        orch = Orchestrator(logger=MagicMock())
        point = _point(t=2.0, speed=0.5, steering=3.0)
        orch._send_car_command(point, 0.05)
        assert hw.chassis.move.call_count == 5  # 0.05s at 10ms cadence
        hw.chassis.move.assert_called_with(Gear.D, 0.5, 3.0)

    def test_send_car_command_backward(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        orch = Orchestrator(logger=MagicMock())
        point = _point(t=2.0, speed=0.4, direction="backward", steering=-2.0)
        orch._send_car_command(point, 0.05)
        hw.chassis.move.assert_called_with(Gear.R, 0.4, -2.0)

    def test_send_car_command_breaks_on_stop(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        orch = Orchestrator(logger=MagicMock())

        def _stop_on_first_move(*_args: Any, **_kwargs: Any) -> None:
            orch._stopped.set()

        hw.chassis.move.side_effect = _stop_on_first_move
        orch._send_car_command(_point(t=2.0, speed=0.5), 1.0)
        assert hw.chassis.move.call_count == 1

    def test_send_gimbal_command(self, hw: SimpleNamespace) -> None:
        orch = Orchestrator(logger=MagicMock())
        point = _point(t=2.0, yaw=15.0, pitch=-10.0, roll=5.0)
        speeds = {"yaw": 7.5, "pitch": 5.0, "roll": 2.5}
        orch._send_gimbal_command(point, speeds)
        assert hw.motors.set_pos.call_count == 3
        hw.motors.set_pos.assert_any_call("yaw", 15.0, velocity=7.5)
        hw.motors.set_pos.assert_any_call("pitch", -10.0, velocity=5.0)
        hw.motors.set_pos.assert_any_call("roll", 5.0, velocity=2.5)

    def test_send_lift_command(self, hw: SimpleNamespace) -> None:
        orch = Orchestrator(logger=MagicMock())
        point = _point(t=2.0, height=100.0)
        orch._send_lift_command(point, 500)
        hw.lift.move_to.assert_called_once_with(mm_to_pulse(100.0), speed=500)

    def test_move_car_to_target(self, hw: SimpleNamespace) -> None:
        orch = Orchestrator(logger=MagicMock())
        assert orch._move_car_to_target(_point(), 2.0) is True
        hw.chassis.stop.assert_called_once()


class TestMoveGimbalToTarget:
    def test_immediate_success(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        hw.motors.get_all_pos.return_value = {"yaw": 0.0, "pitch": 0.0, "roll": 0.0}
        orch = Orchestrator(logger=MagicMock())
        assert orch._move_gimbal_to_target(_point(), {"yaw": 0.0, "pitch": 0.0, "roll": 0.0}) is True

    def test_timeout_returns_false(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        hw.motors.get_all_pos.return_value = {"yaw": 90.0, "pitch": 90.0, "roll": 90.0}
        orch = Orchestrator(logger=MagicMock())
        point = _point(t=1.0, yaw=0.0, pitch=0.0, roll=0.0)
        assert (
            orch._move_gimbal_to_target(point, {"yaw": 0.0, "pitch": 0.0, "roll": 0.0}, timeout=0.5)
            is False
        )
        assert hw.motors.set_pos.call_count > 0  # repeated set_pos inside loop

    def test_partial_feedback_never_converges(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        hw.motors.get_all_pos.return_value = {"yaw": 1.0, "pitch": None, "roll": None}
        orch = Orchestrator(logger=MagicMock())
        point = _point(t=1.0, yaw=0.0, pitch=0.0, roll=0.0)
        assert (
            orch._move_gimbal_to_target(point, {"yaw": 0.0, "pitch": 0.0, "roll": 0.0}, timeout=0.5)
            is False
        )

    def test_stopped_returns_false(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch._stopped.set()
        point = _point(t=1.0, yaw=0.0, pitch=0.0, roll=0.0)
        assert orch._move_gimbal_to_target(point, {"yaw": 0.0, "pitch": 0.0, "roll": 0.0}) is False


class TestMoveLiftToTarget:
    def test_immediate_success(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        hw.lift.get_position.return_value = 0
        orch = Orchestrator(logger=MagicMock())
        assert orch._move_lift_to_target(_point(), 0) is True

    def test_timeout_returns_false(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        hw.lift.get_position.return_value = -100000  # 10mm below target
        orch = Orchestrator(logger=MagicMock())
        point = _point(t=1.0, height=100.0)
        assert orch._move_lift_to_target(point, mm_to_pulse(0.0), timeout=0.5) is False
        hw.lift.move_to.assert_called_once_with(mm_to_pulse(100.0), speed=1000)

    def test_stopped_returns_false(
        self, hw: SimpleNamespace, fake_clock: _FakeClock
    ) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch._stopped.set()
        point = _point(t=1.0, height=100.0)
        assert orch._move_lift_to_target(point, mm_to_pulse(0.0)) is False


class TestSequenceDeliveryFailures:
    @pytest.mark.parametrize("target", ["car", "gimbal", "lift"])
    def test_send_failure_aborts_command(self, target: str, hw: SimpleNamespace, fake_clock: _FakeClock) -> None:
        orch = Orchestrator(logger=MagicMock())
        point = _point(t=1, speed=0.2, yaw=5, height=10)
        hw.chassis.move.return_value = False
        hw.motors.set_pos.return_value = False
        hw.lift.move_to.return_value = False
        with pytest.raises(RuntimeError, match="not delivered"):
            if target == "car":
                orch._send_car_command(point, 0.1)
            elif target == "gimbal":
                orch._send_gimbal_command(point, {"yaw": 1, "pitch": 1, "roll": 1})
            else:
                orch._send_lift_command(point, 100)

    def test_initial_car_stop_failure_is_not_ready(self, hw: SimpleNamespace) -> None:
        hw.chassis.stop.return_value = False
        orch = Orchestrator(logger=MagicMock())
        assert orch._move_car_to_target(_point()) is False

    def test_cancelled_sequence_sends_no_gimbal_or_lift_commands(self, hw: SimpleNamespace) -> None:
        orch = Orchestrator(logger=MagicMock())
        orch._stopped.set()
        orch._send_gimbal_command(_point(), {"yaw": 1, "pitch": 1, "roll": 1})
        orch._send_lift_command(_point(), 100)
        hw.motors.set_pos.assert_not_called()
        hw.lift.move_to.assert_not_called()
