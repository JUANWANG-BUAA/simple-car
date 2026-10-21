from __future__ import annotations
"""
Protective tests for DRY refactoring safety.

Tests the contracts/behaviors that must remain unchanged after
extracting shared code from chassis/damiao/lift controllers.

Covers:
  - _DummyLog behavior across all three modules
  - Singleton lifecycle (set_logger, configure_runtime, close, double-checked locking)
  - _send_frame behavior (simulation mode + error handling)
  - CAN bus init simulation fallback
  - Module-level convenience functions
  - Context manager protocol (__enter__ / __exit__)
"""

import platform
import pytest
import threading
from types import SimpleNamespace
from typing import Any
from unittest.mock import Mock, patch


# ============================================================================
# _DummyLog tests
# ============================================================================

class TestDummyLogBehavior:
    """Verify _DummyLog across all three modules has consistent interface."""

    def test_chassis_dummy_log_has_all_required_methods(self) -> None:
        from chassis.controller import _DummyLog
        log = _DummyLog()
        required = ['info', 'debug', 'warning', 'error', 'state', 'sensor', 'can_tx', 'can_rx']
        for method in required:
            assert hasattr(log, method), f"Chassis _DummyLog missing method: {method}"

    def test_damiao_dummy_log_has_all_required_methods(self) -> None:
        from damiao.controller import _DummyLog
        log = _DummyLog()
        required = ['info', 'debug', 'warning', 'error', 'state', 'sensor', 'can_tx', 'can_rx']
        for method in required:
            assert hasattr(log, method), f"Damiao _DummyLog missing method: {method}"

    def test_lift_dummy_log_has_all_required_methods(self) -> None:
        from lift.controller import _DummyLog
        log = _DummyLog()
        required = ['info', 'debug', 'warning', 'error', 'state', 'sensor', 'can_tx', 'can_rx']
        for method in required:
            assert hasattr(log, method), f"Lift _DummyLog missing method: {method}"

    def test_dummy_log_methods_accept_correct_args(self) -> None:
        """All _DummyLog variants must accept the same calling conventions."""
        from chassis.controller import _DummyLog as ChassisLog
        from damiao.controller import _DummyLog as DamiaoLog
        from lift.controller import _DummyLog as LiftLog

        for log_cls in [ChassisLog, DamiaoLog, LiftLog]:
            log = log_cls()
            log.info("test")
            log.debug("test")
            log.warning("test")
            log.error("test")
            log.state(key="value")
            log.sensor(key="value")
            log.can_tx(0x100, b"\x01\x02")
            log.can_rx(0x100, b"\x01\x02")

    def test_dummy_log_has_ansi_color_constants(self) -> None:
        """Each _DummyLog must expose ANSI color constants."""
        from chassis.controller import _DummyLog as ChassisLog
        from damiao.controller import _DummyLog as DamiaoLog
        from lift.controller import _DummyLog as LiftLog

        for log_cls in [ChassisLog, DamiaoLog, LiftLog]:
            log = log_cls()
            assert hasattr(log, 'CYAN')
            assert hasattr(log, 'GREEN')
            assert hasattr(log, 'YELLOW')
            assert hasattr(log, 'RED')
            assert hasattr(log, 'DIM')
            assert hasattr(log, 'RESET')


# ============================================================================
# Singleton lifecycle tests
# ============================================================================

class TestChassisSingletonLifecycle:
    """Verify _ChassisSingleton contract."""

    def test_initial_state_no_instance(self) -> None:
        from chassis import _ChassisSingleton
        cls = type('_TestCopy', (_ChassisSingleton,), {'_instance': None})
        assert cls._instance is None
        # _get_instance 缓存实例、close 清空引用，构成完整生命周期契约
        inst = cls._get_instance()
        assert cls._instance is inst
        cls.close()
        assert cls._instance is None

    def test_configure_before_init_does_not_raise(self) -> None:
        from chassis import configure_chassis_runtime
        from chassis import _ChassisSingleton
        _ChassisSingleton._instance = None
        try:
            configure_chassis_runtime(force_simulation=True, auto_sim_fallback=False)
            assert _ChassisSingleton._force_simulation is True
            assert _ChassisSingleton._auto_sim_fallback is False
        finally:
            # 恢复默认运行时策略，避免污染会话内后续测试
            _ChassisSingleton._instance = None
            _ChassisSingleton._force_simulation = None
            _ChassisSingleton._auto_sim_fallback = True

    def test_set_logger_before_init(self) -> None:
        from chassis import set_chassis_logger, _ChassisSingleton
        _ChassisSingleton._instance = None
        try:
            set_chassis_logger(None)  # Should not crash
            assert _ChassisSingleton._logger is None
        finally:
            _ChassisSingleton._instance = None

    def test_double_close_is_safe(self) -> None:
        from chassis import _ChassisSingleton
        _ChassisSingleton._instance = None
        _ChassisSingleton.close()
        _ChassisSingleton.close()  # Second close should not raise
        assert _ChassisSingleton._instance is None


class TestDamiaoSingletonLifecycle:
    """Verify _MotorsSingleton contract."""

    def test_configure_before_init_does_not_raise(self) -> None:
        from damiao import configure_damiao_runtime, _MotorsSingleton
        _MotorsSingleton._instance = None
        try:
            configure_damiao_runtime(force_simulation=True, auto_sim_fallback=False)
            assert _MotorsSingleton._force_simulation is True
            assert _MotorsSingleton._auto_sim_fallback is False
        finally:
            # 恢复默认运行时策略，避免污染会话内后续测试
            _MotorsSingleton._instance = None
            _MotorsSingleton._force_simulation = None
            _MotorsSingleton._auto_sim_fallback = True

    def test_set_logger_before_init(self) -> None:
        from damiao import set_damiao_logger, _MotorsSingleton
        _MotorsSingleton._instance = None
        try:
            set_damiao_logger(None)
            assert _MotorsSingleton._logger is None
        finally:
            _MotorsSingleton._instance = None

    def test_double_close_is_safe(self) -> None:
        from damiao import _MotorsSingleton
        _MotorsSingleton._instance = None
        _MotorsSingleton.close()
        _MotorsSingleton.close()
        assert _MotorsSingleton._instance is None


class TestLiftSingletonLifecycle:
    """Verify _LiftSingleton contract."""

    def test_configure_before_init_does_not_raise(self) -> None:
        from lift import configure_lift_runtime, _LiftSingleton
        _LiftSingleton._instance = None
        try:
            configure_lift_runtime(force_simulation=True, auto_sim_fallback=False)
            assert _LiftSingleton._force_simulation is True
            assert _LiftSingleton._auto_sim_fallback is False
        finally:
            # 恢复默认运行时策略，避免污染会话内后续测试
            _LiftSingleton._instance = None
            _LiftSingleton._force_simulation = None
            _LiftSingleton._auto_sim_fallback = True

    def test_set_logger_before_init(self) -> None:
        from lift import set_lift_logger, _LiftSingleton
        _LiftSingleton._instance = None
        try:
            set_lift_logger(None)
            assert _LiftSingleton._logger is None
        finally:
            _LiftSingleton._instance = None

    def test_double_close_is_safe(self) -> None:
        from lift import _LiftSingleton
        _LiftSingleton._instance = None
        _LiftSingleton.close()
        _LiftSingleton.close()
        assert _LiftSingleton._instance is None


# ============================================================================
# Module-level convenience functions
# ============================================================================

class TestModuleConvenienceFunctions:
    """Verify set_*_logger and configure_*_runtime exist and work."""

    def test_chassis_convenience_functions_exist(self) -> None:
        from chassis import set_chassis_logger, configure_chassis_runtime
        assert callable(set_chassis_logger)
        assert callable(configure_chassis_runtime)

    def test_damiao_convenience_functions_exist(self) -> None:
        from damiao import set_damiao_logger, configure_damiao_runtime
        assert callable(set_damiao_logger)
        assert callable(configure_damiao_runtime)

    def test_lift_convenience_functions_exist(self) -> None:
        from lift import set_lift_logger, configure_lift_runtime
        assert callable(set_lift_logger)
        assert callable(configure_lift_runtime)


# ============================================================================
# _send_frame behavior contracts
# ============================================================================

class TestSendFrameBehavior:
    """Verify _send_frame returns True in simulation mode across all controllers."""

    def test_chassis_send_frame_simulation_returns_true(self) -> None:
        from chassis.controller import ChassisController
        ctrl = ChassisController(simulation=True)
        try:
            result = ctrl._send_frame(0x100, b"\x01\x02\x03")
            assert result is True
        finally:
            ctrl.close()

    def test_damiao_send_frame_simulation_returns_true(self) -> None:
        from damiao.controller import MotorController
        from damiao.config import DmActData
        from damiao.enums import DM_Motor_Type, Control_Mode
        configs = [DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x001, 0x701)]
        ctrl = MotorController(configs, simulation=True)
        try:
            result = ctrl._send_frame(0x001, b"\x01\x02\x03")
            assert result is True
        finally:
            ctrl.close()

    def test_lift_send_frame_simulation_returns_true(self) -> None:
        from lift.controller import LiftController
        ctrl = LiftController(simulation=True)
        try:
            result = ctrl._send_frame(0x300, b"\x01\x02\x03")
            assert result is True
        finally:
            ctrl.close()


# ============================================================================
# Controller creation / context manager protocol
# ============================================================================

class TestControllerContextManager:
    """Verify __enter__/__exit__ protocol works."""

    def test_chassis_context_manager(self) -> None:
        from chassis.controller import ChassisController
        with ChassisController(simulation=True) as ctrl:
            assert ctrl is not None
            assert ctrl.simulation is True
        assert not ctrl._running.is_set()

    def test_damiao_context_manager(self) -> None:
        from damiao.controller import MotorController
        from damiao.config import DmActData
        from damiao.enums import DM_Motor_Type, Control_Mode
        configs = [DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x001, 0x701)]
        with MotorController(configs, simulation=True) as ctrl:
            assert ctrl is not None
        assert not ctrl._running.is_set()

    def test_orchestrator_context_manager(self) -> None:
        from orchestrator.core import Orchestrator
        with Orchestrator() as orch:
            assert orch is not None


# ============================================================================
# Simulation mode auto-detection
# ============================================================================

class TestSimulationAutoDetection:
    """Verify controllers auto-detect simulation on Windows."""

    def test_chassis_auto_simulation_on_windows(self) -> None:
        from chassis.controller import ChassisController
        ctrl = ChassisController(simulation=False, auto_sim_fallback=True)
        try:
            if platform.system() == 'Windows':
                # Should have fallen back to simulation
                assert ctrl.simulation is True
        finally:
            ctrl.close()

    def test_chassis_no_fallback_raises_on_windows_when_no_can(self) -> None:
        """When auto_sim_fallback=False and no CAN hardware on Windows,
        the controller should raise RuntimeError (not silently fall back)."""
        from chassis.controller import ChassisController
        if platform.system() == 'Windows':
            with pytest.raises(RuntimeError, match="CAN initialization failed"):
                ChassisController(simulation=False, auto_sim_fallback=False)

    def test_damiao_auto_simulation_on_windows(self) -> None:
        from damiao.controller import MotorController
        from damiao.config import DmActData
        from damiao.enums import DM_Motor_Type, Control_Mode
        configs = [DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x001, 0x701)]
        ctrl = MotorController(configs, simulation=False, auto_sim_fallback=True)
        try:
            if platform.system() == 'Windows':
                assert ctrl.simulation is True
        finally:
            ctrl.close()

    def test_lift_auto_simulation_on_windows(self) -> None:
        from lift.controller import LiftController
        ctrl = LiftController(simulation=False)
        try:
            if platform.system() == 'Windows':
                assert ctrl.simulation is True
        finally:
            ctrl.close()


# ============================================================================
# Public singleton API (chassis, motors, lift module-level objects)
# ============================================================================

class TestPublicSingletonAPI:
    """Verify the public singleton API remains functional."""

    def test_chassis_singleton_forward_stop(self) -> None:
        from chassis import chassis, _ChassisSingleton
        _ChassisSingleton._instance = None
        try:
            chassis.forward(0.5)
            state = chassis.get_state()
            assert state['speed'] == 0.5
            chassis.stop()
            assert chassis.get_state()['speed'] == 0.0
        finally:
            _ChassisSingleton.close()

    def test_motors_singleton_set_pos_get_pos(self) -> None:
        from damiao import motors, _MotorsSingleton
        _MotorsSingleton._instance = None
        try:
            motors.set_pos('yaw', 15)
            pos = motors.get_pos('yaw')
            assert pos is not None
        finally:
            _MotorsSingleton.close()

    def test_lift_singleton_basic_ops(self) -> None:
        from lift import lift, _LiftSingleton
        _LiftSingleton._instance = None
        try:
            pos = lift.get_position()
            assert isinstance(pos, (int, float))
            target = lift.get_target()
            assert isinstance(target, (int, float))
        finally:
            _LiftSingleton.close()


# ============================================================================
# Thread-safety: concurrent _get_instance calls
# ============================================================================

class TestSingletonThreadSafety:
    """Verify double-checked locking works under concurrent access."""

    def test_chassis_concurrent_get_instance(self) -> None:
        from chassis import _ChassisSingleton
        _ChassisSingleton._instance = None
        results = []

        def get() -> None:
            inst = _ChassisSingleton._get_instance()
            results.append(id(inst))

        threads = [threading.Thread(target=get) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # All threads should get the same instance
        unique = set(results)
        assert len(unique) == 1, f"Expected 1 instance, got {len(unique)}"
        _ChassisSingleton.close()

    def test_damiao_concurrent_get_instance(self) -> None:
        from damiao import _MotorsSingleton
        _MotorsSingleton._instance = None
        results = []

        def get() -> None:
            inst = _MotorsSingleton._get_instance()
            results.append(id(inst))

        threads = [threading.Thread(target=get) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        unique = set(results)
        assert len(unique) == 1, f"Expected 1 instance, got {len(unique)}"
        _MotorsSingleton.close()

    def test_lift_concurrent_get_instance(self) -> None:
        from lift import _LiftSingleton
        _LiftSingleton._instance = None
        results = []

        def get() -> None:
            inst = _LiftSingleton._get_instance()
            results.append(id(inst))

        threads = [threading.Thread(target=get) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        unique = set(results)
        assert len(unique) == 1, f"Expected 1 instance, got {len(unique)}"
        _LiftSingleton.close()


# ============================================================================
# SensorControlService method delegation
# ============================================================================

class TestSensorControlServiceDelegation:
    """Verify SensorControlService method contracts."""

    @pytest.mark.asyncio
    async def test_all_methods_exist(self) -> None:
        """Verify all key methods exist on SensorControlService."""
        from web_backend.app.services.sensor_control import SensorControlService
        methods = [
            'start', 'stop', 'record', 'stop_record', 'replay', 'stop_replay',
            'kill_all', 'status', 'get_recording_folders', 'get_folder_contents',
        ]
        for method in methods:
            assert hasattr(SensorControlService, method), f"Missing method: {method}"


# ============================================================================
# CAN bus error recovery pattern
# ============================================================================

class TestCanErrorRecovery:
    """Verify error rate-limiting pattern works in recv loops."""

    def test_chassis_error_rate_limit_attr_exists(self) -> None:
        from chassis.controller import ChassisController
        ctrl = ChassisController(simulation=True)
        try:
            assert hasattr(ctrl, '_last_recv_error_log')
            assert ctrl._last_recv_error_log == 0.0
        finally:
            ctrl.close()

    def test_damiao_error_rate_limit_attr_exists(self) -> None:
        from damiao.controller import MotorController
        from damiao.config import DmActData
        from damiao.enums import DM_Motor_Type, Control_Mode
        configs = [DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x001, 0x701)]
        ctrl = MotorController(configs, simulation=True)
        try:
            assert hasattr(ctrl, '_last_recv_error_log')
        finally:
            ctrl.close()

    def test_lift_error_rate_limit_attr_exists(self) -> None:
        from lift.controller import LiftController
        ctrl = LiftController(simulation=True)
        try:
            assert hasattr(ctrl, '_last_recv_error_log')
        finally:
            ctrl.close()


# ============================================================================
# base.HardwareSingleton / RepeatedLogLimiter direct unit tests
# ============================================================================

class TestHardwareSingletonBase:
    """Direct coverage of base.HardwareSingleton edge paths."""

    def test_create_controller_raises_not_implemented(self) -> None:
        from base import HardwareSingleton
        with pytest.raises(NotImplementedError):
            HardwareSingleton._create_controller(True)

    def test_set_logger_updates_existing_instance(self) -> None:
        from base import HardwareSingleton

        class Demo(HardwareSingleton):
            _instance = None
            _lock = threading.Lock()
            _logger = None

            @classmethod
            def _create_controller(cls, simulation: bool) -> Any:
                return SimpleNamespace(log=None, close=lambda: None)

        try:
            inst = Demo._get_instance()
            Demo.set_logger("custom-logger")
            assert Demo._logger == "custom-logger"
            assert inst.log == "custom-logger"
        finally:
            Demo.close()

    def test_configure_after_init_raises(self) -> None:
        from base import HardwareSingleton

        class Demo(HardwareSingleton):
            _instance = None
            _lock = threading.Lock()
            _force_simulation = None
            _auto_sim_fallback = True

            @classmethod
            def _create_controller(cls, simulation: bool) -> Any:
                return SimpleNamespace(close=lambda: None)

        try:
            Demo._get_instance()
            with pytest.raises(RuntimeError, match="after initialization"):
                Demo.configure_runtime(force_simulation=True, auto_sim_fallback=False)
        finally:
            Demo.close()

    def test_close_clears_instance_even_if_close_raises(self) -> None:
        from base import HardwareSingleton

        class Boom:
            def close(self) -> None:
                raise RuntimeError("close boom")

        class Demo(HardwareSingleton):
            _instance = None
            _lock = threading.Lock()

            @classmethod
            def _create_controller(cls, simulation: bool) -> Any:
                return Boom()

        Demo._get_instance()
        with pytest.raises(RuntimeError, match="close boom"):
            Demo.close()
        # 即使 close() 抛异常，实例引用也必须被清空（base.py 的 finally 语义）
        assert Demo._instance is None


class TestRepeatedLogLimiter:
    """RepeatedLogLimiter interval-elapsed / key-change paths."""

    def test_check_returns_suppressed_count_after_interval(self) -> None:
        from base import RepeatedLogLimiter
        limiter = RepeatedLogLimiter(interval=0.01)
        with patch("base.time.monotonic", side_effect=[100.0, 100.0, 101.0, 101.0]):
            assert limiter.check("name", "key1") == (True, 0)      # 新 key → 首次必打
            assert limiter.check("name", "key1") == (False, 0)     # 间隔内 → 抑制
            assert limiter.check("name", "key1") == (True, 1)      # 间隔已过 → 带抑制计数
            assert limiter.check("name", "key2") == (True, 0)      # key 变化 → 新槽


# ============================================================================
# can_utils direct unit tests
# ============================================================================

class TestThrottleErrorLog:
    """throttle_error_log 节流分支."""

    def test_logs_when_interval_elapsed(self) -> None:
        from can_utils import throttle_error_log
        log = Mock()
        with patch("can_utils.time.monotonic", return_value=200.0):
            updated = throttle_error_log(log, 199.0, "boom")
        assert updated == 200.0
        log.warning.assert_called_once_with("boom")

    def test_skips_log_when_interval_not_elapsed(self) -> None:
        from can_utils import throttle_error_log
        log = Mock()
        with patch("can_utils.time.monotonic", return_value=100.0):
            updated = throttle_error_log(log, 99.9, "boom")
        assert updated == 99.9
        log.warning.assert_not_called()


class TestSendFrameFailure:
    """send_can_frame 发送失败 / 仿真模式分支."""

    def test_send_frame_returns_false_on_bus_error(self) -> None:
        from can_utils import send_can_frame
        bus = Mock()
        bus.send = Mock(side_effect=RuntimeError("send failed"))
        log = Mock()
        assert send_can_frame(bus, log, 0x100, [1, 2, 3]) is False
        log.error.assert_called_once()
        log.can_tx.assert_called_once()

    def test_send_frame_simulation_returns_true(self) -> None:
        from can_utils import send_can_frame
        log = Mock()
        assert send_can_frame(None, log, 0x100, [1, 2, 3]) is True
        assert log.can_tx.call_count == 1