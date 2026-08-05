from __future__ import annotations
from typing import Any
"""Tests for SystemStateService and state dataclasses."""

import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web_backend.app.services.state import (  # noqa: E402
    ChassisState,
    GimbalState,
    LiftState,
    SystemState,
    SystemStateService,
)


class TestGimbalState:
    def test_default_values(self) -> None:
        gs = GimbalState()
        assert gs.yaw == 0.0
        assert gs.pitch == 0.0
        assert gs.roll == 0.0
        assert gs.enabled is False

    def test_to_dict(self) -> None:
        gs = GimbalState(yaw=1.5, pitch=-2.0, roll=0.5, enabled=True)
        d = gs.to_dict()
        assert d == {"yaw": 1.5, "pitch": -2.0, "roll": 0.5, "enabled": True}

    def test_custom_constructor(self) -> None:
        gs = GimbalState(yaw=30.0, pitch=15.0, roll=-10.0, enabled=False)
        assert gs.yaw == 30.0
        assert gs.enabled is False


class TestLiftState:
    def test_default_values(self) -> None:
        ls = LiftState()
        assert ls.position_mm == 0.0
        assert ls.target_mm == 0.0
        assert ls.enabled is False

    def test_to_dict(self) -> None:
        ls = LiftState(position_mm=500.0, target_mm=750.0, enabled=True)
        d = ls.to_dict()
        assert d == {"position_mm": 500.0, "target_mm": 750.0, "enabled": True}


class TestChassisState:
    def test_default_values(self) -> None:
        cs = ChassisState()
        assert cs.speed == 0.0
        assert cs.gear == "P"
        assert cs.battery_voltage == 0.0
        assert cs.battery_soc == 0.0
        assert cs.odom_x == 0.0
        assert cs.odom_y == 0.0
        assert cs.odom_theta == 0.0

    def test_to_dict(self) -> None:
        cs = ChassisState(
            speed=1.5, steering=15.0, gear="D",
            battery_voltage=12.6, battery_soc=85.0,
            odom_x=10.0, odom_y=5.0, odom_theta=90.0,
        )
        d = cs.to_dict()
        assert d["speed"] == 1.5
        assert d["gear"] == "D"
        assert d["battery_voltage"] == 12.6
        assert d["odom_x"] == 10.0


class TestSystemState:
    def test_to_dict(self) -> None:
        gs = GimbalState(yaw=1.0, pitch=2.0, roll=3.0, enabled=True)
        ls = LiftState(position_mm=500.0, target_mm=600.0, enabled=True)
        cs = ChassisState(speed=0.5, gear="D", battery_voltage=12.0)
        ss = SystemState(
            gimbal=gs,
            lift=ls,
            chassis=cs,
            timestamp=1234567890.0,
            sequence_running=True,
            selected_sequence_file="seq_demo.json",
        )
        d = ss.to_dict()
        assert d["timestamp"] == 1234567890.0
        assert d["gimbal"]["yaw"] == 1.0
        assert d["lift"]["position_mm"] == 500.0
        assert d["chassis"]["gear"] == "D"
        assert d["sequence_running"] is True
        assert d["selected_sequence_file"] == "seq_demo.json"


class TestSystemStateService:
    @pytest.fixture
    def mock_motors(self) -> Any:
        m = MagicMock()
        m.get_all_pos.return_value = {"yaw": 15.0, "pitch": -5.0, "roll": 2.0}
        m.is_enabled.return_value = True
        return m

    @pytest.fixture
    def mock_lift(self) -> Any:
        m = MagicMock()
        m.get_position.return_value = 5000  # 5000 pulses = 0.5mm（10000 pulses/mm）
        m.get_target.return_value = 7500    # 7500 pulses = 0.75mm
        m.is_enabled.return_value = True
        return m

    @pytest.fixture
    def mock_chassis(self) -> Any:
        m = MagicMock()
        m.get_battery.return_value = {"voltage": 12.6, "soc": 85.0}
        m.get_odometry.return_value = {"x": 10.0, "y": 5.0, "theta": 90.0}
        m.get_state.return_value = {"speed": 1.5, "steering": 15.0, "gear": "D"}
        return m

    def test_build_state(self, mock_motors: MagicMock, mock_lift: MagicMock, mock_chassis: MagicMock) -> None:
        svc = SystemStateService()
        state = svc.build_state(
            mock_motors,
            mock_lift,
            mock_chassis,
            sequence_running=True,
            selected_sequence_file="seq_demo.json",
        )

        assert state.gimbal.yaw == 15.0
        assert state.gimbal.pitch == -5.0
        assert state.gimbal.roll == 2.0
        assert state.gimbal.enabled is True

        assert state.lift.enabled is True

        assert state.chassis.speed == 1.5
        assert state.chassis.gear == "D"
        assert state.chassis.battery_voltage == 12.6
        assert state.chassis.battery_soc == 85.0
        assert state.chassis.odom_x == 10.0
        assert state.chassis.odom_y == 5.0
        assert state.chassis.odom_theta == 90.0
        assert state.sequence_running is True
        assert state.selected_sequence_file == "seq_demo.json"

        assert state.timestamp > 0

    def test_build_state_with_none_returns(self, mock_motors: MagicMock, mock_lift: MagicMock, mock_chassis: MagicMock) -> None:
        """Hardware returns None — should use defaults."""
        mock_motors.get_all_pos.return_value = {}
        mock_lift.get_position.return_value = 0
        mock_lift.get_target.return_value = 0
        mock_chassis.get_battery.return_value = None
        mock_chassis.get_odometry.return_value = None
        mock_chassis.get_state.return_value = None

        svc = SystemStateService()
        state = svc.build_state(mock_motors, mock_lift, mock_chassis)

        assert state.gimbal.yaw == 0.0
        assert state.chassis.speed == 0.0
        assert state.chassis.gear == "P"
        assert state.chassis.battery_voltage == 0.0

    def test_build_state_gear_label_int_enum(self, mock_motors: MagicMock, mock_lift: MagicMock, mock_chassis: MagicMock) -> None:
        """gear 为整型/枚举原始值时映射到字母标签。"""
        mock_chassis.get_state.return_value = {"gear": 2}
        svc = SystemStateService()
        state = svc.build_state(mock_motors, mock_lift, mock_chassis)
        assert state.chassis.gear == "R"

    def test_build_state_gear_label_invalid_values(self, mock_motors: MagicMock, mock_lift: MagicMock, mock_chassis: MagicMock) -> None:
        """未知字符串与不可转 int 的 gear 值统一回退为 '?'。"""
        svc = SystemStateService()

        mock_chassis.get_state.return_value = {"gear": "X"}
        assert svc.build_state(mock_motors, mock_lift, mock_chassis).chassis.gear == "?"

        mock_chassis.get_state.return_value = {"gear": None}
        assert svc.build_state(mock_motors, mock_lift, mock_chassis).chassis.gear == "?"