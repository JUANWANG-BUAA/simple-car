from __future__ import annotations
"""
test_lift.py - 升降控制器单元测试
"""
from typing import Any

import pytest
import time
from unittest.mock import Mock, patch

from lift.controller import LiftController
from lift.enums import ControlMode
from lift.config import CanId, SDOCommands


@pytest.fixture
def mock_can_bus() -> Any:
    bus = Mock()
    bus.send = Mock(return_value=None)
    bus.recv = Mock(return_value=None)
    bus.shutdown = Mock(return_value=None)
    return bus


class TestLiftStop:
    @patch('lift.controller.platform.system', return_value='Linux')
    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_stop_in_absolute_mode_sends_hold_command(self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_class: Any, mock_platform: Any, mock_can_bus: Mock) -> None:
        """验证绝对模式下 stop() 发送保持当前位置的指令"""
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus_class.return_value = mock_can_bus

        ctrl = LiftController(mode=ControlMode.ABSOLUTE)
        ctrl._position = 123456  # 设置一个模拟位置

        ctrl.stop()

        # 查找发送的绝对位置停止帧 (0x601, data 以 [0x23, 0x7A, 0x60, 0x00] 开头)
        move_calls = [
            call for call in mock_can_bus.send.call_args_list
            if call.args[0].arbitration_id == CanId.TX_SDO_ID and
               list(call.args[0].data[:4]) == [0x23, 0x7A, 0x60, 0x00]
        ]
        assert len(move_calls) >= 1, "Expected at least one move frame after stop()"

        # 验证数据域包含当前位置 123456 (小端 int32)
        last_move = move_calls[-1].args[0]
        pos_bytes = list(last_move.data[4:8])
        pos_from_bytes = int.from_bytes(bytes(pos_bytes), byteorder='little', signed=True)
        assert pos_from_bytes == 123456, f"Expected position 123456, got {pos_from_bytes}"

        ctrl._running.clear()
        ctrl._recv_thread.join(timeout=1.0)
        ctrl.close()

    def test_stop_returns_false_when_driver_disabled_in_simulation(self) -> None:
        ctrl = LiftController()
        ctrl.disable()

        result = ctrl.stop()

        assert result is False
        assert ctrl.get_target() == ctrl.get_position()
        ctrl.close(disable_on_close=False)

    def test_move_to_is_rejected_when_driver_disabled_in_simulation(self) -> None:
        ctrl = LiftController()
        ctrl.disable()
        start_pos = ctrl.get_position()

        result = ctrl.move_to(start_pos + 100000)

        assert result is False
        assert ctrl.get_position() == start_pos
        assert ctrl.get_target() == start_pos
        ctrl.close(disable_on_close=False)

    def test_disable_stops_simulated_motion_and_blocks_new_motion(self) -> None:
        ctrl = LiftController()
        assert ctrl.move_to(200000, speed=200) is True
        time.sleep(0.05)

        ctrl.disable()
        pos_after_disable = ctrl.get_position()
        time.sleep(0.05)

        assert ctrl.get_position() == pos_after_disable
        assert ctrl.move_to(400000, speed=200) is False
        assert ctrl.get_target() == pos_after_disable
        ctrl.close(disable_on_close=False)

    @patch('lift.controller.platform.system', return_value='Linux')
    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_stop_in_relative_mode_sends_zero_distance(self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_class: Any, mock_platform: Any, mock_can_bus: Mock) -> None:
        """验证相对模式下 stop() 发送距离为 0 的指令"""
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus_class.return_value = mock_can_bus

        ctrl = LiftController(mode=ControlMode.RELATIVE)

        ctrl.stop()

        # 查找发送的相对位置停止帧 (距离应为 0)
        move_calls = [
            call for call in mock_can_bus.send.call_args_list
            if call.args[0].arbitration_id == CanId.TX_SDO_ID and
               list(call.args[0].data[:4]) == [0x23, 0x7A, 0x60, 0x00]
        ]
        assert len(move_calls) >= 1, "Expected at least one move frame after stop()"

        last_move = move_calls[-1].args[0]
        dist_bytes = list(last_move.data[4:8])
        dist_from_bytes = int.from_bytes(bytes(dist_bytes), byteorder='little', signed=True)
        assert dist_from_bytes == 0, f"Expected distance 0 in relative mode, got {dist_from_bytes}"

        ctrl._running.clear()
        ctrl._recv_thread.join(timeout=1.0)
        ctrl.close()