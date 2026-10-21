from __future__ import annotations
"""
test_lift.py - 升降控制器单元测试
"""
from typing import Any

import pytest
import time
from unittest.mock import Mock, patch
from can import Message

from lift.controller import LiftController
from lift.enums import ControlMode
from lift.config import CanId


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


class TestLiftUpDown:
    """up()/down() 主路径与守卫条件"""

    def test_up_absolute_mode(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            assert ctrl.up(100000, speed=200) is True
            assert ctrl.get_target() == 100000
            assert ctrl._last_sent_speed == 200
            # 同速度重复调用 → 不重发速度帧
            assert ctrl.up(100000, speed=200) is True
        finally:
            ctrl.close(disable_on_close=False)

    def test_up_relative_mode(self) -> None:
        ctrl = LiftController(mode=ControlMode.RELATIVE, simulation=True)
        try:
            assert ctrl.up(100000, speed=200) is True
        finally:
            ctrl.close(disable_on_close=False)

    def test_up_guards(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            assert ctrl.up(0) is False
            assert ctrl.up(-5) is False
            ctrl.disable()
            assert ctrl.up(100000) is False
        finally:
            ctrl.close(disable_on_close=False)

    def test_up_clamps_to_max_position(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            assert ctrl.up(20000000, speed=200) is True
            assert ctrl.get_target() == 10000000
        finally:
            ctrl.close(disable_on_close=False)

    def test_up_query_failure(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            with patch.object(ctrl, 'query', return_value=None):
                assert ctrl.up(100000) is False
        finally:
            ctrl.close(disable_on_close=False)

    def test_up_speed_frame_failure(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            with patch.object(ctrl, '_send_speed_frame', return_value=False):
                assert ctrl.up(100000, speed=200) is False
        finally:
            ctrl.close(disable_on_close=False)

    def test_down_absolute_mode(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            ctrl._position = 500000
            assert ctrl.down(100000, speed=200) is True
            assert ctrl.get_target() == 400000
        finally:
            ctrl.close(disable_on_close=False)

    def test_down_relative_mode(self) -> None:
        ctrl = LiftController(mode=ControlMode.RELATIVE, simulation=True)
        try:
            assert ctrl.down(100000, speed=200) is True
        finally:
            ctrl.close(disable_on_close=False)

    def test_down_guards(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            assert ctrl.down(0) is False
            ctrl.disable()
            assert ctrl.down(100000) is False
        finally:
            ctrl.close(disable_on_close=False)

    def test_down_clamps_to_min_position(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            assert ctrl.down(99999999, speed=200) is True
            assert ctrl.get_target() == -5000000
        finally:
            ctrl.close(disable_on_close=False)

    def test_up_sim_motion_rejected(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            with patch.object(ctrl, '_start_sim_motion', return_value=False):
                assert ctrl.up(100000, speed=200) is False
        finally:
            ctrl.close(disable_on_close=False)

    def test_down_query_failure(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            with patch.object(ctrl, 'query', return_value=None):
                assert ctrl.down(100000) is False
        finally:
            ctrl.close(disable_on_close=False)

    def test_down_speed_frame_failure(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            with patch.object(ctrl, '_send_speed_frame', return_value=False):
                assert ctrl.down(100000, speed=200) is False
        finally:
            ctrl.close(disable_on_close=False)

    def test_down_sim_motion_rejected(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            with patch.object(ctrl, '_start_sim_motion', return_value=False):
                assert ctrl.down(100000, speed=200) is False
        finally:
            ctrl.close(disable_on_close=False)


class TestLiftQuery:
    """query() 各分支"""

    def test_query_simulation_returns_position(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            ctrl._position = 123456
            assert ctrl.query() == 123456
            assert ctrl.is_enabled() is True
        finally:
            ctrl.close(disable_on_close=False)

    @patch('lift.controller.platform.system', return_value='Linux')
    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_query_times_out_without_response(self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_cls: Any, mock_platform: Any) -> None:
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus = Mock()
        mock_bus.send = Mock(return_value=None)
        mock_bus.recv = Mock(return_value=None)
        mock_bus.shutdown = Mock(return_value=None)
        mock_bus_cls.return_value = mock_bus

        ctrl = LiftController(mode=ControlMode.ABSOLUTE)
        try:
            assert ctrl.query(timeout=0.1) is None
        finally:
            ctrl._running.clear()
            if hasattr(ctrl, '_recv_thread'):
                ctrl._recv_thread.join(timeout=1.0)
            ctrl.close(disable_on_close=False)

    @patch('lift.controller.platform.system', return_value='Linux')
    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_query_returns_none_when_stopped(self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_cls: Any, mock_platform: Any) -> None:
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus = Mock()
        mock_bus.send = Mock(return_value=None)
        mock_bus.recv = Mock(return_value=None)
        mock_bus.shutdown = Mock(return_value=None)
        mock_bus_cls.return_value = mock_bus

        ctrl = LiftController(mode=ControlMode.ABSOLUTE)
        ctrl._running.clear()
        if hasattr(ctrl, '_recv_thread'):
            ctrl._recv_thread.join(timeout=1.0)
        try:
            assert ctrl.query(timeout=0.1) is None
        finally:
            ctrl.close(disable_on_close=False)


class TestLiftMoveToEdges:
    """move_to 发送失败 / 仿真拒绝 / limiter 兜底"""

    def test_move_to_speed_frame_failure(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            with patch.object(ctrl, '_send_speed_frame', return_value=False):
                assert ctrl.move_to(100000, speed=200) is False
        finally:
            ctrl.close(disable_on_close=False)

    def test_move_to_sim_motion_rejected(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            with patch.object(ctrl, '_start_sim_motion', return_value=False):
                assert ctrl.move_to(100000, speed=200) is False
        finally:
            ctrl.close(disable_on_close=False)

    def test_move_to_limiter_fallback(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            del ctrl._command_log_limiter
            assert ctrl.move_to(100000, speed=200) is True
        finally:
            ctrl.close(disable_on_close=False)


class TestLiftEnableHome:
    """enable() 与 home() 各分支"""

    def test_enable_reinitializes_driver(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            ctrl.disable()
            assert ctrl.is_enabled() is False
            assert ctrl.enable() is True
            assert ctrl.is_enabled() is True
        finally:
            ctrl.close(disable_on_close=False)

    def test_home_absolute_mode(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            ctrl._position = 300000
            assert ctrl.home() is True
            assert ctrl.get_target() == 0
        finally:
            ctrl.close(disable_on_close=False)

    def test_home_relative_above_zero(self) -> None:
        ctrl = LiftController(mode=ControlMode.RELATIVE, simulation=True)
        try:
            ctrl._position = 300000
            assert ctrl.home() is True
            assert ctrl.get_target() == 0
        finally:
            ctrl.close(disable_on_close=False)

    def test_home_relative_below_zero(self) -> None:
        ctrl = LiftController(mode=ControlMode.RELATIVE, simulation=True)
        try:
            ctrl._position = -300000
            assert ctrl.home() is True
            assert ctrl.get_target() == 0
        finally:
            ctrl.close(disable_on_close=False)

    def test_home_relative_at_zero(self) -> None:
        ctrl = LiftController(mode=ControlMode.RELATIVE, simulation=True)
        try:
            assert ctrl.home() is True
        finally:
            ctrl.close(disable_on_close=False)

    def test_home_relative_query_failure(self) -> None:
        ctrl = LiftController(mode=ControlMode.RELATIVE, simulation=True)
        try:
            with patch.object(ctrl, 'query', return_value=None):
                assert ctrl.home() is False
        finally:
            ctrl.close(disable_on_close=False)


class TestLiftSimLoop:
    """仿真线程：ARRIVED_DOWN / 移动周期日志 / _start_sim_motion 分支"""

    def test_sim_loop_arrived_down(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            assert ctrl.move_to(20000, speed=1000) is True
            time.sleep(0.05)
            assert ctrl.move_to(0, speed=1000) is True
            deadline = time.time() + 2.0
            while time.time() < deadline and (ctrl._speed != 0 or ctrl._position != 0):
                time.sleep(0.01)
            assert ctrl.get_position() == 0
            assert ctrl._speed == 0
        finally:
            ctrl.close(disable_on_close=False)

    def test_sim_loop_status_block_while_moving(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """打桩 time.time 快进 2s 状态窗口，覆盖 Moving 周期日志"""
        clock = {"t": 1000.0}

        def fake_time() -> float:
            clock["t"] += 0.1
            return clock["t"]

        monkeypatch.setattr("lift.controller.time.time", fake_time)
        logger = Mock()
        ctrl = LiftController(simulation=True, logger=logger)
        try:
            assert ctrl.move_to(100000, speed=1000) is True
            time.sleep(0.4)
            assert any("Moving" in str(call) for call in logger.info.call_args_list)
        finally:
            ctrl.close(disable_on_close=False)

    def test_start_sim_motion_disabled(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            ctrl.disable()
            assert ctrl._start_sim_motion(100000, 10) is False
            assert ctrl._speed == 0
        finally:
            ctrl.close(disable_on_close=False)

    def test_start_sim_motion_same_position(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            assert ctrl._start_sim_motion(0, 10) is True
            assert ctrl._speed == 0
        finally:
            ctrl.close(disable_on_close=False)


class TestLiftRecvLoop:
    """真实 CAN 路径：SDO 响应帧处理 / 接收循环异常"""

    @patch('lift.controller.platform.system', return_value='Linux')
    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_recv_loop_processes_sdo_response(self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_cls: Any, mock_platform: Any) -> None:
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus = Mock()
        mock_bus.send = Mock(return_value=None)
        mock_bus.shutdown = Mock(return_value=None)
        state = {"n": 0}

        def recv_side(timeout: float) -> Any:
            state["n"] += 1
            if state["n"] == 1:
                # 合法位置响应：index 0x6064，位置 0x00030D40 = 200000
                return Message(arbitration_id=CanId.RX_SDO_ID, data=bytes([0x43, 0x64, 0x60, 0x00, 0x40, 0x0D, 0x03, 0x00]))
            if state["n"] == 2:
                # 错误 index → 丢弃
                return Message(arbitration_id=CanId.RX_SDO_ID, data=bytes([0x43, 0x00, 0x00, 0x00, 0, 0, 0, 0]))
            if state["n"] == 3:
                # 短帧 → 丢弃
                return Message(arbitration_id=CanId.RX_SDO_ID, data=bytes([0x43, 0x64]))
            return None

        mock_bus.recv = Mock(side_effect=recv_side)
        mock_bus_cls.return_value = mock_bus

        ctrl = LiftController(mode=ControlMode.ABSOLUTE)
        try:
            deadline = time.time() + 1.0
            while time.time() < deadline and ctrl.get_position() != 200000:
                time.sleep(0.01)
            assert ctrl.get_position() == 200000
        finally:
            ctrl._running.clear()
            if hasattr(ctrl, '_recv_thread'):
                ctrl._recv_thread.join(timeout=1.0)
            ctrl.close(disable_on_close=False)

    @patch('lift.controller.platform.system', return_value='Linux')
    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_recv_loop_handles_exceptions(self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_cls: Any, mock_platform: Any) -> None:
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus = Mock()
        mock_bus.send = Mock(return_value=None)
        mock_bus.recv = Mock(side_effect=RuntimeError("bus down"))
        mock_bus.shutdown = Mock(return_value=None)
        mock_bus_cls.return_value = mock_bus

        ctrl = LiftController(mode=ControlMode.ABSOLUTE)
        try:
            # 让接收循环踩几次异常（节流日志），不应崩溃
            time.sleep(0.2)
        finally:
            ctrl._running.clear()
            if hasattr(ctrl, '_recv_thread'):
                ctrl._recv_thread.join(timeout=1.0)
            ctrl.close(disable_on_close=False)


class TestLiftRecoverAndClose:
    """recover_driver / recover_bus / close(disable_on_close) 路径"""

    def test_recover_driver_simulation(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            result = ctrl.recover_driver()
            assert result["level"] == "driver"
            assert result["success"] is True
            assert [s["name"] for s in result["steps"]] == ["stop", "init_driver", "query"]
        finally:
            ctrl.close(disable_on_close=False)

    def test_recover_bus_simulation(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            result = ctrl.recover_bus()
            assert result["level"] == "bus"
            assert result["success"] is True
            assert result["simulation"] is True
        finally:
            ctrl.close(disable_on_close=False)

    def test_build_recover_result_position_default(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            result = ctrl._build_recover_result("x", True, [])
            assert result["position"] == ctrl.get_position()
            assert result["position_mm"] == ctrl.get_position() / 10000
        finally:
            ctrl.close(disable_on_close=False)

    @patch('lift.controller.platform.system', return_value='Linux')
    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_recover_bus_real_query_timeout(self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_cls: Any, mock_platform: Any) -> None:
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus = Mock()
        mock_bus.send = Mock(return_value=None)
        mock_bus.recv = Mock(return_value=None)
        mock_bus.shutdown = Mock(return_value=None)
        mock_bus_cls.return_value = mock_bus

        ctrl = LiftController(mode=ControlMode.ABSOLUTE)
        try:
            result = ctrl.recover_bus()
            assert result["level"] == "bus"
            assert result["simulation"] is False
            # 无反馈帧 → query 超时 → recover 失败分支
            assert result["success"] is False
        finally:
            ctrl._running.clear()
            if hasattr(ctrl, '_recv_thread'):
                ctrl._recv_thread.join(timeout=1.0)
            ctrl.close(disable_on_close=False)

    @patch('lift.controller.platform.system', return_value='Linux')
    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_close_with_disable_on_close(self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_cls: Any, mock_platform: Any) -> None:
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus = Mock()
        mock_bus.send = Mock(return_value=None)
        mock_bus.recv = Mock(return_value=None)
        mock_bus.shutdown = Mock(return_value=None)
        mock_bus_cls.return_value = mock_bus

        ctrl = LiftController(mode=ControlMode.ABSOLUTE)
        ctrl._running.clear()
        if hasattr(ctrl, '_recv_thread'):
            ctrl._recv_thread.join(timeout=1.0)
        ctrl.close(disable_on_close=True)
        assert mock_bus.shutdown.called


class TestLiftInitRecoverEdges:
    """_init_driver 速度帧失败 / recover 失败与回退分支"""

    def test_init_driver_speed_frame_failure(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            with patch.object(ctrl, '_send_speed_frame', return_value=False):
                assert ctrl._init_driver() is False
                assert ctrl.is_enabled() is False
        finally:
            ctrl.close(disable_on_close=False)

    def test_recover_driver_query_failure(self) -> None:
        ctrl = LiftController(simulation=True)
        try:
            with patch.object(ctrl, 'query', return_value=None):
                result = ctrl.recover_driver()
            assert result["success"] is False
        finally:
            ctrl.close(disable_on_close=False)

    @patch('lift.controller.platform.system', return_value='Linux')
    @patch('can_utils.Bus')
    @patch('can_utils.subprocess.run')
    @patch('os.system')
    def test_recover_bus_real_falls_back_to_simulation(self, mock_os_system: Any, mock_subprocess_run: Any, mock_bus_cls: Any, mock_platform: Any) -> None:
        mock_subprocess_run.return_value = Mock(returncode=0, stdout="")
        mock_os_system.return_value = 0
        mock_bus = Mock()
        mock_bus.send = Mock(return_value=None)
        mock_bus.recv = Mock(return_value=None)
        mock_bus.shutdown = Mock(return_value=None)
        mock_bus_cls.return_value = mock_bus
        with patch(
            'lift.controller.init_can_with_fallback',
            side_effect=[(mock_bus, False), (None, True)],
        ):
            ctrl = LiftController(mode=ControlMode.ABSOLUTE)
            try:
                result = ctrl.recover_bus()
                # 二次初始化失败 → 回退仿真模式
                assert result["simulation"] is True
                assert result["success"] is True
            finally:
                ctrl._running.clear()
                if hasattr(ctrl, '_recv_thread'):
                    ctrl._recv_thread.join(timeout=1.0)
                ctrl.close(disable_on_close=False)


class TestLiftSingletonAPI:
    """lift/__init__.py 转换函数与单例包装覆盖"""

    def test_conversion_functions(self) -> None:
        from lift import m_to_pulse, mm_to_pulse, pulse_to_m, pulse_to_mm
        assert mm_to_pulse(1) == 10000
        assert pulse_to_mm(10000) == 1.0
        assert m_to_pulse(0.1) == 1000000
        assert pulse_to_m(1000000) == 0.1

    def test_set_mode_before_init(self) -> None:
        from lift import _LiftSingleton
        _LiftSingleton._instance = None
        try:
            _LiftSingleton.set_mode(ControlMode.RELATIVE)
            assert _LiftSingleton._mode == ControlMode.RELATIVE
        finally:
            _LiftSingleton._mode = ControlMode.ABSOLUTE

    def test_set_mode_after_init_raises(self) -> None:
        from lift import _LiftSingleton
        _LiftSingleton._instance = None
        try:
            _LiftSingleton._get_instance()
            with pytest.raises(RuntimeError, match="Cannot change mode after initialization"):
                _LiftSingleton.set_mode(ControlMode.RELATIVE)
        finally:
            _LiftSingleton._instance = None
            _LiftSingleton.close()

    def test_singleton_wrappers(self) -> None:
        from lift import _LiftSingleton, lift
        _LiftSingleton._instance = None
        try:
            assert lift.up(100000, speed=200) is True
            assert lift.move_to(100000, speed=200) is True
            assert lift.query() is not None
            assert lift.is_enabled() is True
            assert lift.enable() is True
            assert lift.disable() is True
            assert lift.down(100000, speed=200) is False
            driver = lift.recover_driver()
            assert driver["success"] is True
            bus = lift.recover_bus()
            assert bus["success"] is True
            assert lift.home() is True
        finally:
            _LiftSingleton.close()

    def test_singleton_close_clears_instance_even_when_close_raises(self) -> None:
        """close() 抛异常时也必须清空单例引用，避免后续拿到半关闭实例。"""
        from lift import _LiftSingleton
        _LiftSingleton._instance = None
        ctrl = LiftController(simulation=True)
        _LiftSingleton._instance = ctrl
        try:
            with patch.object(ctrl, "close", side_effect=RuntimeError("boom")):
                with pytest.raises(RuntimeError, match="boom"):
                    _LiftSingleton.close(disable_on_close=False)
            assert _LiftSingleton._instance is None
        finally:
            _LiftSingleton._instance = None