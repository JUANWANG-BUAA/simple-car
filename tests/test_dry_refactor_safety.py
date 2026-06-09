from __future__ import annotations
from typing import Any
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

import pytest
import threading
import platform
import time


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

    def test_configure_before_init_does_not_raise(self) -> None:
        from chassis import configure_chassis_runtime
        from chassis import _ChassisSingleton
        # Reset to allow config
        _ChassisSingleton._instance = None
        try:
            configure_chassis_runtime(force_simulation=True, auto_sim_fallback=False)
        finally:
            _ChassisSingleton._instance = None

    def test_set_logger_before_init(self) -> None:
        from chassis import set_chassis_logger, _ChassisSingleton
        _ChassisSingleton._instance = None
        try:
            set_chassis_logger(None)  # Should not crash
        finally:
            _ChassisSingleton._instance = None

    def test_double_close_is_safe(self) -> None:
        from chassis import _ChassisSingleton
        _ChassisSingleton._instance = None
        _ChassisSingleton.close()
        _ChassisSingleton.close()  # Second close should not raise


class TestDamiaoSingletonLifecycle:
    """Verify _MotorsSingleton contract."""

    def test_configure_before_init_does_not_raise(self) -> None:
        from damiao import configure_damiao_runtime, _MotorsSingleton
        _MotorsSingleton._instance = None
        try:
            configure_damiao_runtime(force_simulation=True, auto_sim_fallback=False)
        finally:
            _MotorsSingleton._instance = None

    def test_set_logger_before_init(self) -> None:
        from damiao import set_damiao_logger, _MotorsSingleton
        _MotorsSingleton._instance = None
        try:
            set_damiao_logger(None)
        finally:
            _MotorsSingleton._instance = None

    def test_double_close_is_safe(self) -> None:
        from damiao import _MotorsSingleton
        _MotorsSingleton._instance = None
        _MotorsSingleton.close()
        _MotorsSingleton.close()


class TestLiftSingletonLifecycle:
    """Verify _LiftSingleton contract."""

    def test_configure_before_init_does_not_raise(self) -> None:
        from lift import configure_lift_runtime, _LiftSingleton
        _LiftSingleton._instance = None
        try:
            configure_lift_runtime(force_simulation=True, auto_sim_fallback=False)
        finally:
            _LiftSingleton._instance = None

    def test_set_logger_before_init(self) -> None:
        from lift import set_lift_logger, _LiftSingleton
        _LiftSingleton._instance = None
        try:
            set_lift_logger(None)
        finally:
            _LiftSingleton._instance = None

    def test_double_close_is_safe(self) -> None:
        from lift import _LiftSingleton
        _LiftSingleton._instance = None
        _LiftSingleton.close()
        _LiftSingleton.close()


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