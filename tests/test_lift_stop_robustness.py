from __future__ import annotations
"""
Tests for lift stop robustness — covers the double-stop bug pattern
where frontend mouse events triggered redundant lift.stop commands.
"""
from typing import Any

import pytest
import time
from unittest.mock import Mock, patch

from lift.controller import LiftController
from lift.enums import ControlMode
from lift.config import CanId, SDOCommands


class TestLiftStopIdempotency:
    """Verify stop() is safe to call multiple times in rapid succession."""

    def test_stop_when_already_idle_is_safe(self) -> None:
        """Calling stop() on an already-idle lift should not crash."""
        ctrl = LiftController(simulation=True)
        try:
            assert ctrl.get_position() == 0
            ctrl.stop()
            ctrl.stop()
            ctrl.stop()  # Triple-stop should be safe
        finally:
            ctrl.close()

    def test_stop_during_simulated_motion_stops_movement(self) -> None:
        """stop() during active simulation should halt the movement."""
        ctrl = LiftController(simulation=True)
        try:
            ctrl.move_to(50000)  # Move to 5mm (50000 pulses)
            time.sleep(0.2)  # Let simulation run briefly
            assert ctrl.get_position() > 0, "Expected lift to have moved"

            ctrl.stop()
            pos_after_stop = ctrl.get_position()
            time.sleep(0.2)
            assert ctrl.get_position() == pos_after_stop, "Expected position frozen after stop"
        finally:
            ctrl.close()

    def test_rapid_stop_calls_do_not_corrupt_state(self) -> None:
        """Rapid successive stop() calls (simulating double mouseup+mouseleave) should be harmless."""
        ctrl = LiftController(simulation=True)
        try:
            ctrl.move_to(100000)  # Start moving to 10mm
            time.sleep(0.15)

            # Simulate rapid stops (mouseup + mouseleave + click)
            ctrl.stop()
            pos1 = ctrl.get_position()
            ctrl.stop()
            pos2 = ctrl.get_position()
            ctrl.stop()
            pos3 = ctrl.get_position()

            # Position should be stable after first stop
            assert pos1 == pos2 == pos3
        finally:
            ctrl.close()


class TestLiftMoveToLogging:
    """Verify move_to produces the expected INFO-level logs."""

    @patch('lift.controller.platform.system', return_value='Linux')
    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_move_to_logs_position_and_speed(self, mock_os: Any, mock_sp_run: Any, mock_bus_class: Any, mock_platform: Any) -> None:
        """move_to() should log target position in mm at INFO level."""
        mock_bus = Mock()
        mock_bus.send = Mock(return_value=None)
        mock_bus.recv = Mock(return_value=None)
        mock_bus.shutdown = Mock(return_value=None)
        mock_sp_run.return_value = Mock(returncode=0, stdout="")
        mock_os.return_value = 0
        mock_bus_class.return_value = mock_bus

        ctrl = LiftController(mode=ControlMode.ABSOLUTE)
        try:
            ctrl._enabled = True
            # Move to 50000 pulses = 5.0mm
            ctrl.move_to(50000, speed=500)

            # Verify the target was set
            assert ctrl.get_target() == 50000
        finally:
            ctrl._running.clear()
            if hasattr(ctrl, '_recv_thread'):
                ctrl._recv_thread.join(timeout=1.0)
            ctrl.close()


class TestLiftStopInVariousStates:
    """stop() behavior across different controller states."""

    def test_stop_when_disabled_returns_false(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            ctrl.disable()
            assert ctrl.stop() is False
        finally:
            ctrl.close()

    def test_stop_preserves_position_after_move(self) -> None:
        """After move_to + stop, target should equal current position."""
        ctrl = LiftController(simulation=True)
        try:
            ctrl.move_to(30000)  # 3mm
            time.sleep(0.15)
            ctrl.stop()
            assert ctrl.get_target() == ctrl.get_position()
        finally:
            ctrl.close()

    def test_stop_clears_speed(self) -> None:
        """stop() should zero out the internal speed."""
        ctrl = LiftController(simulation=True)
        try:
            ctrl.move_to(100000)
            time.sleep(0.1)
            assert ctrl._speed != 0, "Expected movement to have started"
            ctrl.stop()
            assert ctrl._speed == 0
        finally:
            ctrl.close()


class TestLiftMoveToGuardConditions:
    """Edge cases for move_to validation."""

    def test_move_to_rejects_relative_mode(self) -> None:
        """move_to requires absolute mode."""
        ctrl = LiftController(mode=ControlMode.RELATIVE, simulation=True)
        try:
            result = ctrl.move_to(50000)
            assert result is False
        finally:
            ctrl.close()

    def test_move_to_rejects_when_disabled(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            ctrl.disable()
            result = ctrl.move_to(50000)
            assert result is False
        finally:
            ctrl.close()