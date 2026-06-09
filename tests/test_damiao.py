from __future__ import annotations
"""
test_damiao.py - 达妙电机控制器单元测试
验证周期性状态查询帧功能
"""
from typing import Any

import pytest
import time
from unittest.mock import Mock, patch

from damiao.controller import MotorController, _DummyLog
from damiao.enums import DM_Motor_Type, Control_Mode
from damiao.config import CanId, Commands, DmActData


@pytest.fixture
def mock_can_bus() -> Any:
    """Mock CAN bus with send/recv/shutdown methods"""
    bus = Mock()
    bus.send = Mock(return_value=None)
    bus.recv = Mock(return_value=None)
    bus.shutdown = Mock(return_value=None)
    return bus


@pytest.fixture
def sample_motor_config() -> Any:
    return [
        DmActData(
            motor_type=DM_Motor_Type.DM10010L,
            mode=Control_Mode.POS_VEL_MODE,
            can_id=0x001,
            mst_id=0x701,
        ),
        DmActData(
            motor_type=DM_Motor_Type.DM10010L,
            mode=Control_Mode.POS_VEL_MODE,
            can_id=0x002,
            mst_id=0x702,
        ),
    ]


class TestQueryConstants:
    def test_can_id_query_exists(self) -> None:
        assert hasattr(CanId, 'QUERY')
        assert CanId.QUERY == 0x7FF

    def test_commands_query_exists(self) -> None:
        assert hasattr(Commands, 'QUERY')
        assert Commands.QUERY == 0xCC


class TestPeriodicQuery:
    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_recv_loop_sends_query_frames_periodically(self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_class: Any, mock_can_bus: Mock, sample_motor_config: list[Any]) -> None:
        """验证 _recv_loop 每 500ms 为每个电机发送查询帧"""
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus_class.return_value = mock_can_bus

        ctrl = MotorController(
            motor_configs=sample_motor_config,
            simulation=False,
            logger=_DummyLog(),
        )

        # 等待足够时间让 _recv_loop 发送至少一轮查询帧
        time.sleep(0.7)

        # 停止循环
        ctrl._running.clear()
        ctrl._recv_thread.join(timeout=1.0)
        ctrl.close()

        # 收集所有发送的查询帧 (CAN ID == 0x7FF)
        query_calls = [
            call for call in mock_can_bus.send.call_args_list
            if call.args[0].arbitration_id == CanId.QUERY
        ]

        # 700ms 内应该至少发送一轮 (2 个电机)
        assert len(query_calls) >= 2, f"Expected at least 2 query frames, got {len(query_calls)}"

        # 验证查询帧格式: [ID_LOW, ID_HIGH, 0xCC, 0, 0, 0, 0, 0]
        for call in query_calls:
            msg = call.args[0]
            assert msg.is_extended_id is False
            assert len(msg.data) == 8
            assert msg.data[2] == Commands.QUERY
            assert list(msg.data[3:]) == [0, 0, 0, 0, 0]

    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_query_frame_contains_correct_slave_id(self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_class: Any, mock_can_bus: Mock, sample_motor_config: list[Any]) -> None:
        """验证查询帧包含正确的 slave_id 低/高字节"""
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus_class.return_value = mock_can_bus

        ctrl = MotorController(
            motor_configs=sample_motor_config,
            simulation=False,
            logger=_DummyLog(),
        )

        time.sleep(0.6)

        ctrl._running.clear()
        ctrl._recv_thread.join(timeout=1.0)
        ctrl.close()

        # 查找第一轮查询帧，验证 slave_id
        slave_ids_found = set()
        for call in mock_can_bus.send.call_args_list:
            msg = call.args[0]
            if msg.arbitration_id == CanId.QUERY:
                slave_id = msg.data[0] | (msg.data[1] << 8)
                slave_ids_found.add(slave_id)

        expected_slave_ids = {0x001, 0x002}
        assert expected_slave_ids.issubset(slave_ids_found), (
            f"Missing slave IDs in query frames. Found: {slave_ids_found}"
        )

    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_simulation_mode_does_not_send_query_frames(self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_class: Any, mock_can_bus: Mock, sample_motor_config: list[Any]) -> None:
        """验证 simulation=True 时不发送任何查询帧"""
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus_class.return_value = mock_can_bus

        ctrl = MotorController(
            motor_configs=sample_motor_config,
            simulation=True,
            logger=_DummyLog(),
        )

        time.sleep(0.3)

        ctrl._running.clear()
        ctrl._sim_thread.join(timeout=1.0)
        ctrl.close()

        # simulation 模式下 bus 为 None，不应调用 Bus.send
        mock_can_bus.send.assert_not_called()


class TestStopDeadlock:
    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_stop_does_not_deadlock(self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_class: Any, mock_can_bus: Mock, sample_motor_config: list[Any]) -> None:
        """验证 stop() 不会在同一线程内重复获取 _lock 导致死锁"""
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus_class.return_value = mock_can_bus

        ctrl = MotorController(
            motor_configs=sample_motor_config,
            simulation=False,
            logger=_DummyLog(),
        )

        # 如果 stop() 存在死锁，这个调用会在 2 秒内超时
        import threading
        result = {'ok': False}

        def _stop() -> None:
            try:
                ctrl.stop()
                result['ok'] = True
            except Exception as e:
                result['error'] = str(e)

        t = threading.Thread(target=_stop)
        t.start()
        t.join(timeout=2.0)

        assert not t.is_alive(), "stop() deadlocked - thread still alive after timeout"
        assert result['ok'], f"stop() failed: {result.get('error', 'unknown')}"

        ctrl._running.clear()
        ctrl._recv_thread.join(timeout=1.0)
        ctrl.close()