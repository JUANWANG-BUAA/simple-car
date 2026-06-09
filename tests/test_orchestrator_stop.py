from __future__ import annotations
from typing import Any
"""编排器核心逻辑测试: stop, load, execute_point"""
import pytest
import json
import tempfile
from pathlib import Path
from orchestrator import Orchestrator, Point


class TestOrchestratorStop:
    def test_stop_sets_event(self) -> None:
        orch = Orchestrator()
        orch._stopped.clear()
        orch.stop()
        assert orch._stopped.is_set()

    def test_stop_does_not_raise_when_running_flag_unset(self) -> None:
        orch = Orchestrator()
        orch._running = False
        orch.stop()  # should not raise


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
        pulses = mm_to_pulse(500)
        param = pulses / (1.0 * 100)
        assert 0 <= param <= 120000  # extreme upper bound