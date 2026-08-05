from __future__ import annotations
"""
test_damiao.py - 达妙电机控制器单元测试
验证周期性状态查询帧功能
"""
from typing import Any

import math
import pytest
import time
from unittest.mock import Mock, patch
from can import Message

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
        # 跳过 close 前 5s 安全轮询：模拟中 pitch 恒 0°，达不到 -10° 安全阈值
        ctrl._ensure_safe_pitch_before_close = lambda: True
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
        # 跳过 close 前 5s 安全轮询：模拟中 pitch 恒 0°，达不到 -10° 安全阈值
        ctrl._ensure_safe_pitch_before_close = lambda: True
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
        # 跳过 close 前 5s 安全轮询：模拟中 pitch 恒 0°，达不到 -10° 安全阈值
        ctrl._ensure_safe_pitch_before_close = lambda: True
        ctrl.close()

        # simulation 模式下 bus 为 None、不建 recv 线程，不应调用 Bus.send
        assert ctrl.bus is None
        assert not hasattr(ctrl, "_recv_thread")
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
        # 跳过 close 前 5s 安全轮询：模拟中 pitch 恒 0°，达不到 -10° 安全阈值
        ctrl._ensure_safe_pitch_before_close = lambda: True
        ctrl.close()


class TestDamiaoDummyLog:
    """_DummyLog.state 的 target_pos 分支"""

    def test_state_target_pos_branch(self, capsys: pytest.CaptureFixture[str]) -> None:
        log = _DummyLog()
        log.state(target_pos=1.5, motor_id=0x001)
        output = capsys.readouterr().out
        assert "reached target 1.50 deg" in output


class TestDamiaoFeedback:
    """真实 CAN 路径：反馈帧解析 / 接收循环异常"""

    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_recv_loop_processes_feedback_frames(
        self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_cls: Any,
        mock_can_bus: Mock, sample_motor_config: list[Any],
    ) -> None:
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus_cls.return_value = mock_can_bus
        frames = [
            Message(arbitration_id=0x701, data=bytes([0x00, 0x10, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00])),
            Message(arbitration_id=0x999, data=bytes(8)),           # 未知电机 → 丢弃
            Message(arbitration_id=0x001, data=bytes(8)),           # can_id 键但非 master → 丢弃
            Message(arbitration_id=0x702, data=bytes([0x00, 0x00, 0x10, 0x00, 0x01, 0x00, 0x00, 0x00])),
            Message(arbitration_id=0x701, data=bytes([0x00, 0x10])),  # 短帧 → 丢弃
        ]
        state = {"i": 0}

        def recv_side(timeout: float) -> Any:
            if state["i"] < len(frames):
                frame = frames[state["i"]]
                state["i"] += 1
                return frame
            return None

        mock_can_bus.recv = Mock(side_effect=recv_side)

        ctrl = MotorController(
            sample_motor_config, simulation=False, logger=_DummyLog(),
        )
        try:
            # 等 0x701/0x702 两路反馈都解析完
            deadline = time.time() + 2.0
            while time.time() < deadline and (
                ctrl.motors[0x001].pos == 0.0 or ctrl.motors[0x002].pos == 0.0
            ):
                time.sleep(0.01)
            assert ctrl.motors[0x001].pos != 0.0
            assert ctrl.motors[0x001].vel != 0.0
            assert ctrl.motors[0x001].tau != 0.0
            assert ctrl.motors[0x002].pos != 0.0
        finally:
            ctrl._running.clear()
            ctrl._recv_thread.join(timeout=1.0)
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()

    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_recv_loop_handles_exceptions(
        self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_cls: Any,
        mock_can_bus: Mock, sample_motor_config: list[Any],
    ) -> None:
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_can_bus.recv = Mock(side_effect=RuntimeError("bus down"))
        mock_bus_cls.return_value = mock_can_bus

        ctrl = MotorController(
            sample_motor_config, simulation=False, logger=_DummyLog(),
        )
        try:
            # 让接收循环踩几次异常（节流日志），不应崩溃
            time.sleep(0.2)
        finally:
            ctrl._running.clear()
            ctrl._recv_thread.join(timeout=1.0)
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()


class TestDamiaoEdgeCases:
    """enable/disable 失败传播、set_pos_vel 守卫、get_status 未知电机"""

    def test_enable_disable_failure_paths(self, sample_motor_config: list[Any]) -> None:
        ctrl = MotorController(sample_motor_config, simulation=True)
        try:
            with patch.object(ctrl, '_send_frame', return_value=False):
                assert ctrl.enable() is False
                assert ctrl.is_enabled() is False
                assert ctrl.disable() is False
        finally:
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()

    def test_set_pos_vel_unknown_and_disabled(self, sample_motor_config: list[Any]) -> None:
        ctrl = MotorController(sample_motor_config, simulation=True)
        try:
            assert ctrl.set_pos_vel(0x999, 0.1, 1.0) is False
            ctrl.disable()
            assert ctrl.set_pos_vel(0x001, 0.1, 1.0) is False
            ctrl.enable()
            # 删除 limiter 属性 → set_pos_vel 内部兜底重建
            del ctrl._command_log_limiter
            assert ctrl.set_pos_vel(0x001, 0.1, 1.0) is True
        finally:
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()

    def test_get_status_unknown_motor(self, sample_motor_config: list[Any]) -> None:
        ctrl = MotorController(sample_motor_config, simulation=True)
        try:
            assert ctrl.get_status(0x999) is None
        finally:
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()

    def test_stop_when_disabled_returns_false(self, sample_motor_config: list[Any]) -> None:
        ctrl = MotorController(sample_motor_config, simulation=True)
        try:
            ctrl.disable()
            assert ctrl.stop() is False
        finally:
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()


class TestDamiaoSimulation:
    """仿真线程：到达分支 / 移动周期日志 / 关闭安全检查"""

    def test_sim_loop_arrival_branch(self, sample_motor_config: list[Any]) -> None:
        logger = Mock()
        ctrl = MotorController(sample_motor_config, simulation=True, logger=logger)
        try:
            # 先让电机运动起来（vel != 0）
            assert ctrl.set_pos_vel(0x001, 0.5, 0.5) is True
            deadline = time.time() + 1.0
            while time.time() < deadline and ctrl.get_status(0x001)["velocity"] == 0.0:
                time.sleep(0.01)
            assert ctrl.get_status(0x001)["velocity"] != 0.0

            # 下发当前位置附近的微小目标 → 到达分支（此时 vel 仍非零）
            pos = ctrl.get_status(0x001)["position"]
            assert ctrl.set_pos_vel(0x001, pos + 0.001, 0.5) is True
            deadline = time.time() + 1.0
            while time.time() < deadline and ctrl.get_status(0x001)["velocity"] != 0.0:
                time.sleep(0.01)
            assert ctrl.get_status(0x001)["velocity"] == 0.0
            assert any("arrived at" in str(call) for call in logger.info.call_args_list)
        finally:
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()

    def test_sim_loop_logs_moving_status(
        self, monkeypatch: pytest.MonkeyPatch, sample_motor_config: list[Any]
    ) -> None:
        """打桩 time.time 快进 2s 状态窗口，覆盖 MOVING 周期日志"""
        clock = {"t": 1000.0}

        def fake_time() -> float:
            clock["t"] += 0.1
            return clock["t"]

        monkeypatch.setattr("damiao.controller.time.time", fake_time)
        logger = Mock()
        ctrl = MotorController(sample_motor_config, simulation=True, logger=logger)
        try:
            assert ctrl.set_pos_vel(0x001, 0.5, 0.5) is True
            time.sleep(0.4)
            assert any("moving" in str(call) for call in logger.info.call_args_list)
        finally:
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()

    def test_safe_close_pitch_already_safe(self, sample_motor_config: list[Any]) -> None:
        ctrl = MotorController(sample_motor_config, simulation=True)
        try:
            with ctrl._lock:
                ctrl.motors[0x002].pos = math.radians(-15)
            assert ctrl._ensure_safe_pitch_before_close() is True
        finally:
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()

    def test_safe_close_pitch_disabled_reenable_fails(self, sample_motor_config: list[Any]) -> None:
        ctrl = MotorController(sample_motor_config, simulation=True)
        try:
            ctrl.disable()
            with patch.object(ctrl, 'enable', return_value=False):
                assert ctrl._ensure_safe_pitch_before_close() is False
        finally:
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()

    def test_safe_close_pitch_timeout(
        self, monkeypatch: pytest.MonkeyPatch, sample_motor_config: list[Any]
    ) -> None:
        ctrl = MotorController(sample_motor_config, simulation=True)
        # 停掉仿真线程，避免其消费打桩后的 time.time 序列
        ctrl._running.clear()
        ctrl._sim_thread.join(timeout=1.0)
        values = iter([1000.0, 1000.0, 1006.0, 1006.0])
        monkeypatch.setattr("damiao.controller.time.time", lambda: next(values))
        try:
            assert ctrl._ensure_safe_pitch_before_close() is False
        finally:
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()


class TestDamiaoRecover:
    """recover_driver / recover_bus 各级恢复路径"""

    def test_recover_driver_simulation(self, sample_motor_config: list[Any]) -> None:
        ctrl = MotorController(sample_motor_config, simulation=True)
        try:
            result = ctrl.recover_driver()
            assert result["success"] is True
            assert result["level"] == "driver"
            assert [s["name"] for s in result["steps"]] == ["stop", "disable", "enable"]
            assert all(s["success"] for s in result["steps"])
        finally:
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()

    def test_recover_driver_when_disabled(self, sample_motor_config: list[Any]) -> None:
        ctrl = MotorController(sample_motor_config, simulation=True)
        try:
            ctrl.disable()
            result = ctrl.recover_driver()
            # stop 在 disabled 下返回 False，但 disable/enable 帧仍成功
            assert result["steps"][0]["success"] is False
            assert result["success"] is True
        finally:
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()

    def test_recover_bus_simulation(self, sample_motor_config: list[Any]) -> None:
        ctrl = MotorController(sample_motor_config, simulation=True)
        try:
            result = ctrl.recover_bus()
            assert result["level"] == "bus"
            assert result["success"] is True
            assert result["simulation"] is True
        finally:
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()

    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_recover_bus_real(
        self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_cls: Any,
        mock_can_bus: Mock, sample_motor_config: list[Any],
    ) -> None:
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus_cls.return_value = mock_can_bus

        ctrl = MotorController(
            sample_motor_config, simulation=False, logger=_DummyLog(),
        )
        try:
            result = ctrl.recover_bus()
            assert result["level"] == "bus"
            assert result["simulation"] is False
        finally:
            ctrl._running.clear()
            ctrl._recv_thread.join(timeout=1.0)
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()


class TestDamiaoRecoverFailures:
    """recover 失败分支：发送失败 / 重建总线时回退到仿真"""

    def test_recover_driver_fails_on_send_failure(self, sample_motor_config: list[Any]) -> None:
        ctrl = MotorController(sample_motor_config, simulation=True)
        try:
            with patch.object(ctrl, '_send_frame', return_value=False):
                result = ctrl.recover_driver()
            assert result["success"] is False
            assert result["steps"][0]["success"] is False  # stop 也随发送失败
        finally:
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()

    def test_recover_bus_fails_on_send_failure(self, sample_motor_config: list[Any]) -> None:
        ctrl = MotorController(sample_motor_config, simulation=True)
        try:
            with patch.object(ctrl, '_send_frame', return_value=False):
                result = ctrl.recover_bus()
            assert result["success"] is False
        finally:
            ctrl._ensure_safe_pitch_before_close = lambda: True
            ctrl.close()

    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_recover_bus_real_falls_back_to_simulation(
        self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_cls: Any,
        mock_can_bus: Mock, sample_motor_config: list[Any],
    ) -> None:
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus_cls.return_value = mock_can_bus
        with patch(
            'damiao.controller.init_can_with_fallback',
            side_effect=[(mock_can_bus, False), (None, True)],
        ):
            ctrl = MotorController(
                sample_motor_config, simulation=False, logger=_DummyLog(),
            )
            try:
                result = ctrl.recover_bus()
                # 二次初始化失败 → 回退仿真模式
                assert result["simulation"] is True
            finally:
                ctrl._running.clear()
                ctrl._ensure_safe_pitch_before_close = lambda: True
                ctrl.close()


class TestMotorsSingletonAPI:
    """damiao/__init__.py 模块级包装覆盖"""

    def test_set_pos_and_unknown_axis(self) -> None:
        from damiao import _MotorsSingleton, motors
        _MotorsSingleton._instance = None
        try:
            assert motors.set_pos('yaw', 15) is True
            assert motors.set_pos('pitch', 100) is True
            assert motors.set_pos('roll', -100) is True
            assert motors.set_pos('unknown', 10) is False
        finally:
            _MotorsSingleton.close()

    def test_set_multi_and_home(self) -> None:
        from damiao import _MotorsSingleton, motors
        _MotorsSingleton._instance = None
        try:
            assert motors.set_multi({'yaw': 5, 'pitch': -5}) is True
            assert motors.home(['yaw']) is True
            assert motors.home() is True
        finally:
            _MotorsSingleton.close()

    def test_get_pos_variants(self) -> None:
        from damiao import _MotorsSingleton, motors
        from damiao.controller import MotorController
        _MotorsSingleton._instance = None
        try:
            assert motors.get_pos('yaw') is not None
            assert motors.get_pos('unknown') is None
            all_pos = motors.get_all_pos()
            assert all_pos['yaw'] is not None
            with patch.object(MotorController, 'get_status', return_value=None):
                assert motors.get_pos('yaw') is None
        finally:
            _MotorsSingleton.close()

    def test_enable_disable_and_recover(self) -> None:
        from damiao import _MotorsSingleton, motors
        _MotorsSingleton._instance = None
        try:
            assert motors.enable() is True
            assert motors.is_enabled() is True
            assert motors.disable() is True
            assert motors.is_enabled() is False
            driver = motors.recover_driver()
            assert driver["success"] is True
            bus = motors.recover_bus()
            assert bus["success"] is True
        finally:
            _MotorsSingleton.close()