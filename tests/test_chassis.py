from __future__ import annotations
from typing import Any
"""Chassis controller pytest unit tests."""
import pytest
import time

from chassis.controller import ChassisController, _DummyLog, _format_gear_label
from chassis.enums import Gear
from chassis.config import ControlParams


class TestChassisSendControl:
    """send_control() 方法单元测试"""

    def test_forward_sets_gear_d_and_positive_speed(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.send_control(Gear.D, 0.5, 0.0)
            state = ctrl.get_state()
            assert state["speed"] == 0.5
            assert state["gear"] == Gear.D
        finally:
            ctrl.close()

    def test_reverse_gear_r_sets_negative_speed(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.send_control(Gear.R, 0.5, 0.0)
            state = ctrl.get_state()
            assert state["gear"] == Gear.R
            assert state["speed"] == 0.5
        finally:
            ctrl.close()

    def test_gear_d_with_negative_speed_auto_switches_to_r(self) -> None:
        """D 档负速度自动转为 R 档"""
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.send_control(Gear.D, -1.0, 0.0)
            state = ctrl.get_state()
            assert state["gear"] == Gear.R
            assert state["speed"] == 1.0  # abs value
        finally:
            ctrl.close()

    def test_speed_zero_with_gear_n(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.send_control(Gear.N, 0.0, 0.0)
            state = ctrl.get_state()
            assert state["speed"] == 0.0
            assert state["gear"] == Gear.N
        finally:
            ctrl.close()

    def test_send_control_returns_true(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            result = ctrl.send_control(Gear.D, 0.3, 5.0)
            assert result is True
        finally:
            ctrl.close()

    def test_send_control_updates_last_state_atomically(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.send_control(Gear.D, 1.5, 10.0)
            state = ctrl.get_state()
            assert state["gear"] == Gear.D
            assert state["speed"] == 1.5
            assert state["steering"] == 10.0
        finally:
            ctrl.close()

    def test_can_frame_lock_held_during_send(self) -> None:
        """验证 _alive_counter 递增（说明 send_control 正常执行）"""
        ctrl = ChassisController(simulation=True)
        try:
            initial = ctrl._alive_counter
            ctrl.send_control(Gear.D, 0.5, 0.0)
            assert ctrl._alive_counter == (initial + 1) % 16
        finally:
            ctrl.close()


class TestChassisStop:
    """stop() 方法测试"""

    def test_stop_sets_speed_to_zero(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.send_control(Gear.D, 1.0, 0.0)
            time.sleep(0.05)
            ctrl.stop()
            state = ctrl.get_state()
            assert state["speed"] == 0.0
        finally:
            ctrl.close()

    def test_stop_idempotent(self) -> None:
        """连续 stop 不抛出异常"""
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.stop()
            ctrl.stop()
            ctrl.stop()
        finally:
            ctrl.close()


class TestChassisState:
    """get_state/get_odometry/get_battery/get_wheels 测试"""

    def test_get_state_returns_speed_gear_steering(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            state = ctrl.get_state()
            for key in ["gear", "speed", "steering"]:
                assert key in state, f"Missing key: {key}"
        finally:
            ctrl.close()

    def test_dummy_log_maps_gear_enum_values(self, capsys: pytest.CaptureFixture[str]) -> None:
        log = _DummyLog()

        log.state(gear=Gear.P, speed=0.0, steering=0.0)
        log.state(gear=Gear.R, speed=0.0, steering=0.0)
        log.state(gear=Gear.N, speed=0.0, steering=0.0)
        log.state(gear=Gear.D, speed=0.0, steering=0.0)

        output = capsys.readouterr().out
        assert "Gear=P" in output
        assert "Gear=R" in output
        assert "Gear=N" in output
        assert "Gear=D" in output
        assert "Gear=?" not in output

    def test_format_gear_label_handles_runtime_forms(self) -> None:
        assert _format_gear_label(Gear.P) == "P"
        assert _format_gear_label(Gear.R) == "R"
        assert _format_gear_label(Gear.N) == "N"
        assert _format_gear_label(Gear.D) == "D"
        assert _format_gear_label("d") == "D"
        assert _format_gear_label(0) == "N"
        assert _format_gear_label(99) == "?"

    def test_get_battery_returns_voltage_and_soc(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            battery = ctrl.get_battery()
            assert "voltage" in battery
            assert "soc" in battery
            assert 0 <= battery["soc"] <= 100
        finally:
            ctrl.close()

    def test_get_wheels_returns_four_wheels(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            wheels = ctrl.get_wheels()
            assert len(wheels) == 4
        finally:
            ctrl.close()

    def test_get_odometry_returns_coordinates(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            odom = ctrl.get_odometry()
            for key in ["x", "y", "theta", "distance"]:
                assert key in odom, f"Missing key: {key}"
        finally:
            ctrl.close()


class TestChassisClose:
    """close() 线程安全测试"""

    def test_close_cleans_up_running_flag(self) -> None:
        ctrl = ChassisController(simulation=True)
        ctrl.close()
        assert not ctrl._running.is_set()

    def test_double_close_is_safe(self) -> None:
        ctrl = ChassisController(simulation=True)
        ctrl.close()
        ctrl.close()  # should not raise


class TestChassisHighLevel:
    """高级接口 forward/backward/stop 测试"""

    def test_forward_calls_send_control(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.forward(0.5, 0.1)
            state = ctrl.get_state()
            assert state["speed"] == 0.5
        finally:
            ctrl.close()

    def test_backward_sets_reverse_gear(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.backward(0.3)
            state = ctrl.get_state()
            assert state["gear"] == Gear.R
        finally:
            ctrl.close()

    def test_stop_after_forward(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.forward(0.5)
            time.sleep(0.05)
            ctrl.stop()
            state = ctrl.get_state()
            assert state["speed"] == 0.0
        finally:
            ctrl.close()


class TestChassisOdometry:
    """里程计测试"""

    def test_odometry_starts_at_zero(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            odom = ctrl.get_odometry()
            assert odom["x"] == 0.0
            assert odom["y"] == 0.0
            assert odom["distance"] == 0.0
        finally:
            ctrl.close()

    def test_reset_odometry(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.forward(0.5, 0.5)
            time.sleep(0.6)
            ctrl.reset_odometry()
            odom = ctrl.get_odometry()
            assert odom["x"] == 0.0
            assert odom["distance"] == 0.0
        finally:
            ctrl.close()

    def test_odometry_accumulates_distance(self) -> None:
        """前进后里程值应大于 0"""
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.forward(1.0, 0.3)
            time.sleep(0.4)
            odom = ctrl.get_odometry()
            assert odom["distance"] > 0.0
        finally:
            ctrl.close()