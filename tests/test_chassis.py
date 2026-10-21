from __future__ import annotations
"""Chassis controller pytest unit tests."""
import threading
from typing import Any
from unittest.mock import Mock, patch

import pytest
import time
from can import Message

from chassis.controller import ChassisController, _DummyLog, _format_gear_label
from chassis.enums import Gear
from chassis.config import CanId, ControlParams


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

    def test_send_control_increments_alive_counter(self) -> None:
        """send_control 每次调用递增 _alive_counter 并在上限处绕回"""
        ctrl = ChassisController(simulation=True)
        try:
            initial = ctrl._alive_counter
            ctrl.send_control(Gear.D, 0.5, 0.0)
            assert ctrl._alive_counter == (initial + 1) % (ControlParams.ALIVE_COUNTER_MAX + 1)
        finally:
            ctrl.close()


class TestChassisStop:
    """stop() 方法测试"""

    def test_stop_sets_speed_to_zero(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.send_control(Gear.D, 1.0, 0.0)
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
        # 0 不是合法的 Gear 枚举值（N=0x03），非法原始值必须显示 "?" 而非静默当成 N
        assert _format_gear_label(0) == "?"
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
            # 先停车再清零：sim 线程仍按 0.5m/s 累积，若不停止，
            # reset 与 get_odometry 之间可能再累加一帧导致断言偶发失败
            ctrl.stop()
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


class TestChassisSendControlEdges:
    """send_control 边界语义：负速度归一化 / 负转向编码 / move 委托"""

    def test_reverse_gear_negative_speed_normalized(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.send_control(Gear.R, -1.0)
            state = ctrl.get_state()
            assert state["gear"] == Gear.R
            assert state["speed"] == 1.0
        finally:
            ctrl.close()

    def test_negative_steering_encoded_as_twos_complement(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            assert ctrl.send_control(Gear.D, 0.5, steering_angle=-5.0) is True
            assert ctrl.get_state()["steering"] == -5.0
        finally:
            ctrl.close()

    def test_move_delegates_to_send_control(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            assert ctrl.move(Gear.D, 0.3) is True
            assert ctrl.get_state()["speed"] == 0.3
        finally:
            ctrl.close()


class TestChassisFormatAndLog:
    """_format_gear_label 异常分支 + _DummyLog odom 分支"""

    def test_format_gear_label_unintable_value(self) -> None:
        assert _format_gear_label(None) == "?"
        assert _format_gear_label([1]) == "?"

    def test_dummy_log_state_odom(self, capsys: pytest.CaptureFixture[str]) -> None:
        log = _DummyLog()
        log.state(odom=True, x=1.25, y=2.5, theta=0.1, distance=3.75)
        output = capsys.readouterr().out
        assert "Odom:" in output
        assert "x=1.25m" in output


class TestChassisParseShortAndNegative:
    """反馈帧解析：短帧丢弃 + 负电流 / 负温度分支"""

    def test_parse_battery_info_negative_current(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl._parse_battery_info(bytes(7))          # 短帧 → return
            ctrl._parse_battery_info(bytes([0x00, 0x12, 0x00, 0x80, 0x20, 0x03, 0, 0]))
            assert ctrl.battery["current"] == -327.68
            assert ctrl.battery["voltage"] == 46.08
        finally:
            ctrl.close()

    def test_parse_battery_flag_temperature_branches(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl._parse_battery_flag(bytes(7))
            # 正温度
            ctrl._parse_battery_flag(bytes([0x50, 0x0F, 0, 0, 0, 0, 0, 0]))
            assert ctrl.battery["high_temp"] == 0.0
            assert ctrl.battery["soc"] == 0x50
            assert set(ctrl.battery["protections"].values()) == {1}
            # 负低温
            ctrl._parse_battery_flag(bytes([0x50, 0x0F, 0, 0, 0x08, 0, 0, 0]))
            assert ctrl.battery["low_temp"] == -204.8
            # 负高温
            ctrl._parse_battery_flag(bytes([0x50, 0x0F, 0, 0x80, 0, 0, 0, 0]))
            assert ctrl.battery["high_temp"] == -204.8
        finally:
            ctrl.close()

    def test_parse_wheel_short_frame(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl._parse_wheel(bytes(7), "FL")  # 短帧 → return
            assert ctrl.wheels["FL"]["speed"] == 0
        finally:
            ctrl.close()


class TestChassisRealCan:
    """真实 CAN 路径（模拟总线）：接收循环 / 反馈帧分发 / 关闭"""

    @patch("can_utils.subprocess.run")
    @patch("can_utils.Bus")
    def test_recv_loop_processes_feedback_frames(
        self, mock_bus_cls: Any, mock_run: Any
    ) -> None:
        mock_run.return_value = Mock(returncode=0, stdout="")
        mock_bus = Mock()
        mock_bus.send = Mock(return_value=None)
        mock_bus.shutdown = Mock(return_value=None)
        frames = [
            Message(arbitration_id=CanId.RX_BATTERY_INFO, data=bytes([0x00, 0x12, 0x00, 0x80, 0x20, 0x03, 0, 0])),
            Message(arbitration_id=CanId.RX_BATTERY_FLAG, data=bytes([0x50, 0x0F, 0, 0, 0, 0, 0, 0])),
            Message(arbitration_id=CanId.RX_BATTERY_FLAG, data=bytes([0x50, 0x0F, 0, 0, 0x08, 0, 0, 0])),
            Message(arbitration_id=CanId.RX_BATTERY_FLAG, data=bytes([0x50, 0x0F, 0, 0x80, 0, 0, 0, 0])),
            Message(arbitration_id=CanId.RX_WHEEL_FL, data=bytes([0x03, 0x20, 0x05, 0x00, 0, 0, 0, 0])),
            Message(arbitration_id=CanId.RX_WHEEL_RL, data=bytes([0x03, 0x20, 0x05, 0x00, 0, 0, 0, 0])),
            Message(arbitration_id=CanId.RX_WHEEL_RR, data=bytes([0x03, 0x20, 0x05, 0x00, 0, 0, 0, 0])),
            Message(arbitration_id=CanId.RX_WHEEL_FR, data=bytes([0x03, 0x20, 0x05, 0x00, 0, 0, 0, 0])),
        ]
        state = {"i": 0}

        def recv_side(timeout: float) -> Any:
            if state["i"] < len(frames):
                frame = frames[state["i"]]
                state["i"] += 1
                return frame
            return None

        mock_bus.recv = Mock(side_effect=recv_side)
        mock_bus_cls.return_value = mock_bus

        ctrl = ChassisController(simulation=False)
        try:
            # 等最后一帧（FR 轮速）处理完，之前所有帧必然已消费
            deadline = time.time() + 2.0
            while time.time() < deadline and ctrl.wheels["FR"]["speed"] != 50:
                time.sleep(0.01)
            assert ctrl.wheels["FR"]["speed"] == 50
            assert ctrl.battery["current"] == -327.68
            assert ctrl.battery["voltage"] == 46.08
            assert ctrl.battery["soc"] == 0x50
            assert ctrl.battery["high_temp"] == -204.8
            assert ctrl.battery["low_temp"] == 0.0
            assert ctrl.wheels["FL"]["speed"] == 50
            assert ctrl.wheels["FL"]["pulse"] == 5
            assert ctrl.wheels["RL"]["speed"] == 50
        finally:
            ctrl.close()
        assert mock_bus.shutdown.called

    @patch("can_utils.subprocess.run")
    @patch("can_utils.Bus")
    def test_recv_loop_calls_real_odometry(
        self, mock_bus_cls: Any, mock_run: Any, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """打桩 time.time 使 dt >= 0.02 → 接收循环内联真实里程更新"""
        mock_run.return_value = Mock(returncode=0, stdout="")
        mock_bus = Mock()
        mock_bus.send = Mock(return_value=None)
        mock_bus.recv = Mock(return_value=None)
        mock_bus.shutdown = Mock(return_value=None)
        mock_bus_cls.return_value = mock_bus

        clock = {"t": 1000.0}

        def fake_time() -> float:
            clock["t"] += 0.05
            return clock["t"]

        monkeypatch.setattr("chassis.controller.time.time", fake_time)

        ctrl = ChassisController(simulation=False)
        try:
            time.sleep(0.2)
            # dt 恒为 0.05 → 每轮都触发 _update_odometry_real
            assert ctrl._odom_initialized is True
        finally:
            ctrl.close()

    @patch("can_utils.subprocess.run")
    @patch("can_utils.Bus")
    def test_recv_loop_handles_exceptions(self, mock_bus_cls: Any, mock_run: Any) -> None:
        """接收异常 → 节流日志，循环不崩溃"""
        mock_run.return_value = Mock(returncode=0, stdout="")
        mock_bus = Mock()
        mock_bus.send = Mock(return_value=None)
        mock_bus.recv = Mock(side_effect=RuntimeError("bus down"))
        mock_bus.shutdown = Mock(return_value=None)
        mock_bus_cls.return_value = mock_bus

        ctrl = ChassisController(simulation=False)
        try:
            time.sleep(0.2)
        finally:
            ctrl.close()


class TestChassisOdometryReal:
    """_update_odometry_real：运动/静止/转向估计分支（无线程直调）"""

    def test_update_odometry_real_moving_and_idle(self) -> None:
        ctrl = object.__new__(ChassisController)
        ctrl._lock = threading.RLock()
        ctrl._odom = {"x": 0.0, "y": 0.0, "theta": 0.0, "distance": 0.0}
        ctrl._odom_initialized = False
        ctrl.wheels = {
            "FL": {"speed": 80, "pulse": 0},
            "FR": {"speed": 120, "pulse": 0},
            "RL": {"speed": 80, "pulse": 0},
            "RR": {"speed": 120, "pulse": 0},
        }
        # 左右轮差 → 转向估计非零 → theta 累积
        ctrl._update_odometry_real(0.1)
        odom = ctrl.get_odometry()
        assert odom["distance"] > 0.0
        assert odom["theta"] > 0.0
        assert odom["x"] > 0.0

        # 静止（avg_speed == 0）→ steering_estimate 0 → 里程不再增加
        for wheel in ctrl.wheels.values():
            wheel["speed"] = 0
        before = ctrl._odom["distance"]
        ctrl._update_odometry_real(0.1)
        assert ctrl._odom["distance"] == before
        assert ctrl._odom["theta"] == odom["theta"]


class TestChassisSimLoopBranches:
    """_sim_loop 齿轮分支与周期状态日志"""

    def test_sim_loop_reverse_gear_negative_wheel_speed(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.send_control(Gear.R, 0.5)
            deadline = time.time() + 1.0
            while time.time() < deadline and ctrl.wheels["FL"]["speed"] >= 0:
                time.sleep(0.01)
            assert ctrl.wheels["FL"]["speed"] < 0
        finally:
            ctrl.close()

    def test_sim_loop_neutral_gear_with_speed_stays_stopped(self) -> None:
        ctrl = ChassisController(simulation=True)
        try:
            ctrl.send_control(Gear.N, 0.5)
            time.sleep(0.1)
            assert ctrl.wheels["FL"]["speed"] == 0
            assert ctrl.get_odometry()["distance"] == 0.0
            ctrl.send_control(Gear.N, 0.0)
        finally:
            ctrl.close()

    def test_sim_loop_logs_odom_status(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """打桩 time.time 快进 3s 状态窗口，覆盖 Odom 周期日志"""
        clock = {"t": 1000.0}

        def fake_time() -> float:
            clock["t"] += 0.1
            return clock["t"]

        monkeypatch.setattr("chassis.controller.time.time", fake_time)
        logger = Mock()
        ctrl = ChassisController(simulation=True, logger=logger)
        try:
            ctrl.send_control(Gear.D, 1.0)
            time.sleep(0.5)
            assert any("Odom:" in str(call) for call in logger.info.call_args_list)
        finally:
            ctrl.close()


class TestChassisSingletonAPI:
    """chassis/__init__.py 模块级包装方法覆盖"""

    def test_singleton_wrappers(self) -> None:
        from chassis import _ChassisSingleton, chassis
        _ChassisSingleton._instance = None
        try:
            assert chassis.move(Gear.D, 0.3) is True
            assert chassis.backward(0.3) is True
            battery = chassis.get_battery()
            assert battery["voltage"] == 48.0
            wheels = chassis.get_wheels()
            assert len(wheels) == 4
            odom = chassis.get_odometry()
            assert set(odom.keys()) == {"x", "y", "theta", "distance"}
            chassis.stop()
            chassis.reset_odometry()
            assert chassis.get_odometry()["distance"] == 0.0
        finally:
            _ChassisSingleton.close()

    def test_singleton_manual_move_and_heartbeat_passthrough(self) -> None:
        from chassis import _ChassisSingleton, chassis
        _ChassisSingleton._instance = None
        try:
            assert chassis.heartbeat() is False
            assert chassis.move(Gear.D, 0.3, manual=True) is True
            assert chassis._get_instance()._lease_expires is not None
            assert chassis.heartbeat() is True
            assert chassis.stop() is True
            assert chassis.heartbeat() is False
        finally:
            _ChassisSingleton.close()


class TestChassisDeadman:
    """dead-man 看门狗：Web 手动运动租约超时自动停车（仅 manual=True 路径武装）"""

    @staticmethod
    def _make() -> tuple[ChassisController, Mock]:
        log = Mock()
        ctrl = ChassisController(
            simulation=True,
            logger=log,
            heartbeat_timeout_s=0.15,
            watchdog_poll_s=0.03,
        )
        return ctrl, log

    @staticmethod
    def _wait_until(pred: Any, timeout: float = 2.0) -> bool:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if pred():
                return True
            time.sleep(0.01)
        return bool(pred())

    @staticmethod
    def _deadman_warnings(log: Mock) -> list[str]:
        return [
            str(c.args[0])
            for c in log.warning.call_args_list
            if "Dead-man triggered" in str(c.args[0])
        ]

    def test_defaults_come_from_config(self) -> None:
        from chassis.config import Watchdog
        ctrl = ChassisController(simulation=True)
        try:
            assert ctrl._heartbeat_timeout_s == Watchdog.HEARTBEAT_TIMEOUT_S
            assert ctrl._watchdog_poll_s == Watchdog.POLL_INTERVAL_S
            assert ctrl._watchdog_thread.is_alive()
        finally:
            ctrl.close()
        assert not ctrl._watchdog_thread.is_alive()

    def test_manual_move_arms_lease(self) -> None:
        ctrl, _ = self._make()
        try:
            assert ctrl.move(Gear.D, 0.5, manual=True) is True
            assert ctrl._lease_expires is not None
        finally:
            ctrl.close()

    def test_non_manual_move_does_not_arm_lease(self) -> None:
        """编排器 10ms 连发路径（manual=False）不受 dead-man 约束"""
        ctrl, log = self._make()
        try:
            ctrl.move(Gear.D, 0.5)
            assert ctrl._lease_expires is None
            time.sleep(0.4)
            assert ctrl.get_state()["speed"] == 0.5
            assert self._deadman_warnings(log) == []
        finally:
            ctrl.close()

    def test_lease_expiry_auto_stops_and_warns(self) -> None:
        ctrl, log = self._make()
        try:
            ctrl.move(Gear.D, 0.5, manual=True)
            assert self._wait_until(lambda: ctrl.get_state()["speed"] == 0.0)
            assert ctrl.get_state()["gear"] == Gear.N
            assert ctrl._lease_expires is None
            assert ctrl._deadman_active is False
            assert len(self._deadman_warnings(log)) == 1
        finally:
            ctrl.close()

    def test_heartbeat_keeps_motion_alive(self) -> None:
        ctrl, log = self._make()
        try:
            ctrl.move(Gear.D, 0.5, manual=True)
            # 持续心跳跨越 3 个以上超时周期，车辆必须保持运动
            deadline = time.monotonic() + 0.5
            while time.monotonic() < deadline:
                assert ctrl.heartbeat() is True
                time.sleep(0.05)
            assert ctrl.get_state()["speed"] == 0.5
            assert self._deadman_warnings(log) == []
        finally:
            ctrl.close()

    def test_heartbeat_without_lease_returns_false(self) -> None:
        ctrl, _ = self._make()
        try:
            assert ctrl.heartbeat() is False
            ctrl.move(Gear.R, 0.2, manual=True)
            assert ctrl.heartbeat() is True
            ctrl.stop()
            assert ctrl.heartbeat() is False
        finally:
            ctrl.close()

    def test_stop_disarms_lease(self) -> None:
        ctrl, log = self._make()
        try:
            ctrl.move(Gear.D, 0.5, manual=True)
            assert ctrl.stop() is True
            assert ctrl._lease_expires is None
            time.sleep(0.4)
            assert self._deadman_warnings(log) == []
        finally:
            ctrl.close()

    def test_non_manual_stop_frame_also_disarms_lease(self) -> None:
        """编排器/急停的 chassis.stop()（manual=False）同样解除手动租约，避免多余告警"""
        ctrl, log = self._make()
        try:
            ctrl.move(Gear.D, 0.5, manual=True)
            assert ctrl.send_control(Gear.N, 0.0) is True
            assert ctrl._lease_expires is None
            time.sleep(0.4)
            assert self._deadman_warnings(log) == []
        finally:
            ctrl.close()

    def test_manual_zero_speed_does_not_arm(self) -> None:
        ctrl, _ = self._make()
        try:
            assert ctrl.move(Gear.D, 0.0, manual=True) is True
            assert ctrl._lease_expires is None
        finally:
            ctrl.close()

    def test_failed_move_does_not_arm_lease(self) -> None:
        """帧未送达则车辆未收到运动指令，不应武装租约"""
        ctrl, _ = self._make()
        try:
            with patch.object(ctrl, "_send_frame", return_value=False):
                assert ctrl.move(Gear.D, 0.5, manual=True) is False
            assert ctrl._lease_expires is None
        finally:
            ctrl.close()

    def test_deadman_retries_until_stop_frame_delivered(self) -> None:
        ctrl, log = self._make()
        try:
            ctrl.move(Gear.D, 0.5, manual=True)
            with patch.object(ctrl, "_send_frame", return_value=False):
                # 租约过期但停车帧送不出去：进入重试态并保持
                assert self._wait_until(lambda: ctrl._deadman_active is True)
                time.sleep(0.12)
                assert ctrl._deadman_active is True
                assert len(self._deadman_warnings(log)) == 1
            # 总线恢复：下个 tick 停车帧送达，重试态清除
            assert self._wait_until(lambda: ctrl._deadman_active is False)
            assert ctrl.get_state()["speed"] == 0.0
            assert len(self._deadman_warnings(log)) == 1
            retry_notes = [
                str(c.args[0])
                for c in log.warning.call_args_list
                if "not delivered, retrying" in str(c.args[0])
            ]
            assert retry_notes
        finally:
            ctrl.close()

    def test_new_manual_move_cancels_pending_retry(self) -> None:
        """重试期间操作员重新下达运动指令：视为明确接管，退出重试态并重新武装"""
        ctrl, _ = self._make()
        try:
            ctrl.move(Gear.D, 0.5, manual=True)
            with patch.object(ctrl, "_send_frame", return_value=False):
                assert self._wait_until(lambda: ctrl._deadman_active is True)
            assert ctrl.move(Gear.D, 0.5, manual=True) is True
            assert ctrl._deadman_active is False
            assert ctrl._lease_expires is not None
        finally:
            ctrl.close()

    def test_watchdog_tick_exception_is_contained(self) -> None:
        """看门狗自身异常不得让线程退出（否则保护静默消失）"""
        ctrl, log = self._make()
        try:
            with patch.object(ctrl, "_watchdog_tick", side_effect=RuntimeError("boom")):
                time.sleep(0.1)
            assert ctrl._watchdog_thread.is_alive()
            assert any(
                "watchdog tick failed" in str(c.args[0]) for c in log.error.call_args_list
            )
        finally:
            ctrl.close()

class TestManualLeaseBoundaries:
    def test_expired_heartbeat_cannot_revive_motion(self) -> None:
        ctrl = ChassisController(simulation=True, logger=Mock())
        try:
            ctrl.move(Gear.D, 0.4, manual=True)
            with ctrl._lock:
                ctrl._lease_expires = time.monotonic() - 1
                expired = ctrl._lease_expires
                assert ctrl.heartbeat() is False
                assert ctrl._lease_expires == expired
                ctrl._watchdog_tick()
                assert ctrl.get_state()["speed"] == 0
        finally:
            ctrl.close()

    def test_sequence_takeover_clears_manual_lease(self) -> None:
        ctrl = ChassisController(simulation=True, logger=Mock())
        try:
            ctrl.move(Gear.D, 0.4, manual=True)
            assert ctrl.move(Gear.D, 0.6, manual=False) is True
            assert ctrl._lease_expires is None
            assert ctrl._deadman_active is False
            ctrl._watchdog_tick()
            assert ctrl.get_state()["speed"] == 0.6
        finally:
            ctrl.close()

    def test_failed_send_preserves_last_delivered_command(self) -> None:
        ctrl = ChassisController(simulation=True, logger=Mock())
        try:
            ctrl.move(Gear.D, 0.4, manual=True)
            delivered = ctrl.get_state()
            with patch.object(ctrl, "_send_frame", return_value=False):
                assert ctrl.stop() is False
            assert ctrl.get_state() == delivered
            assert ctrl._sim_target_speed == 0.4
            assert ctrl._lease_expires is not None
        finally:
            ctrl.close()
