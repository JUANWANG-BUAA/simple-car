#!/usr/bin/env python3
from __future__ import annotations
"""Regression tests for sensor runtime warning paths."""
from typing import Any
import pytest

from types import SimpleNamespace

from sensor.core import SensorManagerV2
from sensor import core as sensor_core
from sensor import runtime as sensor_runtime
from sensor.updater import SensorUpdater
from sensor import updater as sensor_updater
from sensor.runtime import SensorRuntime


def _set_closing_and_return(stage: Any, value: Any) -> Any:
    stage["closing"] = True
    return value


def _build_manager() -> Any:
    manager = object.__new__(SensorManagerV2)
    manager.is_closing_or_closed = lambda: False
    return manager


def _build_updater() -> Any:
    owner = SimpleNamespace(status=None, is_closing_or_closed=lambda: False)
    return SensorUpdater(owner)


def test_shutdown_expected_nodes_handles_list_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._runtime = SensorRuntime(manager)
    manager._ros_query = SimpleNamespace(
        list_node_names=lambda: (_ for _ in ()).throw(RuntimeError("master down"))
    )
    warnings = []
    monkeypatch.setattr(sensor_runtime, "_log_warning", warnings.append)

    manager._shutdown_expected_nodes(["/camera_compress"])

    assert warnings == ["Failed to list residual ROS nodes during stop: master down"]


def test_shutdown_expected_nodes_handles_single_node_shutdown_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager._runtime = SensorRuntime(manager)
    manager._ros_query = SimpleNamespace(
        list_node_names=lambda: ["/camera_compress", "/livox"],
        shutdown_node=lambda node_name, reason: (_ for _ in ()).throw(RuntimeError(f"{node_name} failed"))
        if node_name == "/camera_compress"
        else True,
    )
    warnings = []
    infos = []
    monkeypatch.setattr(sensor_runtime, "_log_warning", warnings.append)
    monkeypatch.setattr(sensor_runtime, "_log_info", infos.append)

    manager._shutdown_expected_nodes(["/camera_compress", "/livox"])

    assert warnings == ["ROS shutdown request for residual node /camera_compress failed: /camera_compress failed"]
    assert infos == ["Requested ROS shutdown for residual node /livox"]


def test_status_loop_logs_callback_failure_and_continues(monkeypatch: pytest.MonkeyPatch) -> None:
    updater = _build_updater()
    updater._running = True
    warnings = []
    callback_data = []

    def bad_callback(_data: Any) -> None:
        raise RuntimeError("callback boom")

    def good_callback(data: Any) -> None:
        callback_data.append(data)

    updater.register_callback(bad_callback)
    updater.register_callback(good_callback)
    updater._owner.status = lambda: SimpleNamespace(to_dict=lambda: {"ok": True})

    def fake_sleep(_interval: Any) -> None:
        updater._running = False

    monkeypatch.setattr(sensor_updater, "_log_warning", warnings.append)
    monkeypatch.setattr(sensor_updater.time, "sleep", fake_sleep)

    updater._status_loop(0)

    assert warnings == ["Status callback failed: callback boom"]
    assert callback_data == [{"ok": True}]


def test_status_loop_logs_outer_error(monkeypatch: pytest.MonkeyPatch) -> None:
    updater = _build_updater()
    updater._running = True
    warnings = []
    call_count = {"status": 0}

    def bad_status() -> None:
        call_count["status"] += 1
        raise RuntimeError("state boom")

    def fake_sleep(_interval: Any) -> None:
        updater._running = False

    updater._owner.status = bad_status
    monkeypatch.setattr(sensor_updater, "_log_warning", warnings.append)
    monkeypatch.setattr(sensor_updater.time, "sleep", fake_sleep)

    updater._status_loop(0)

    assert call_count["status"] == 1
    assert warnings == ["Status loop error: state boom"]


def test_status_loop_stops_when_owner_is_closing(monkeypatch: pytest.MonkeyPatch) -> None:
    owner = SimpleNamespace(
        status=lambda: (_ for _ in ()).throw(RuntimeError("should not run")),
        is_closing_or_closed=lambda: True,
    )
    updater = SensorUpdater(owner)
    updater._running = True

    def fail_sleep(_interval: Any) -> None:
        raise AssertionError("sleep should not be reached once closing starts")

    monkeypatch.setattr(sensor_updater.time, "sleep", fail_sleep)

    updater._status_loop(0)

    assert updater._running is False


def test_auto_update_loop_stops_when_owner_is_closing(monkeypatch: pytest.MonkeyPatch) -> None:
    owner = SimpleNamespace(
        _mode="simulation",
        _roscore=None,
        is_closing_or_closed=lambda: True,
    )
    updater = SensorUpdater(owner)
    updater._auto_update_running = True

    def fail_sleep(_interval: Any) -> None:
        raise AssertionError("sleep should not be reached once closing starts")

    monkeypatch.setattr(sensor_updater.time, "sleep", fail_sleep)

    updater._auto_update_loop()

    assert updater._auto_update_running is False


def test_runtime_cmd_refuses_spawn_while_closing(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    manager.is_closing_or_closed = lambda: True
    runtime = SensorRuntime(manager)
    warnings = []
    called = {"popen": False}

    def fake_popen(*args: Any, **kwargs: Any) -> None:
        called["popen"] = True
        raise AssertionError("popen should not be called while closing")

    monkeypatch.setattr(sensor_runtime, "_log_warning", warnings.append)
    monkeypatch.setattr(sensor_runtime.subprocess, "Popen", fake_popen)

    result = runtime.cmd(["bash", "-c", "echo hi"])

    assert result is None
    assert called["popen"] is False
    assert warnings == ["Refusing to spawn sensor subprocess while manager is closing"]


def test_runtime_cmd_logs_spawn_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _build_manager()
    runtime = SensorRuntime(manager)
    warnings = []

    def fake_popen(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("spawn boom")

    monkeypatch.setattr(sensor_runtime, "_log_warning", warnings.append)
    monkeypatch.setattr(sensor_runtime.subprocess, "Popen", fake_popen)

    result = runtime.cmd(["bash", "-c", "echo hi"])

    assert result is None
    assert warnings == ["Failed to spawn sensor subprocess bash -c echo hi: spawn boom"]


def test_stop_auto_update_logs_executor_shutdown_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    updater = _build_updater()
    warnings = []

    class BrokenExecutor:
        def shutdown(self, wait: Any=False) -> None:
            raise RuntimeError("shutdown boom")

    updater._executor = BrokenExecutor()
    monkeypatch.setattr(sensor_updater, "_log_warning", warnings.append)

    updater.stop_auto_update()

    assert updater._executor is None
    assert warnings == ["Auto update executor shutdown failed: shutdown boom"]


def test_set_ros_graph_ignores_late_write_while_closing() -> None:
    owner = SimpleNamespace(is_closing_or_closed=lambda: False)
    updater = SensorUpdater(owner)

    updater.set_ros_graph([{"name": "/before"}], [{"name": "/topic_before"}])
    owner.is_closing_or_closed = lambda: True
    updater.set_ros_graph([{"name": "/after"}], [{"name": "/topic_after"}])

    nodes, topics = updater.get_ros_graph_snapshot()

    assert nodes == [{"name": "/before"}]
    assert topics == [{"name": "/topic_before"}]


def test_clear_ros_graph_still_works_while_closing() -> None:
    owner = SimpleNamespace(is_closing_or_closed=lambda: False)
    updater = SensorUpdater(owner)

    updater.set_ros_graph([{"name": "/before"}], [{"name": "/topic_before"}])
    owner.is_closing_or_closed = lambda: True
    updater.clear_ros_graph()

    nodes, topics = updater.get_ros_graph_snapshot()

    assert nodes == []
    assert topics == []


def test_async_update_ros_info_does_not_write_after_close() -> None:
    stage = {"closing": False}
    owner = SimpleNamespace(
        is_closing_or_closed=lambda: stage["closing"],
        _ros_query=SimpleNamespace(
            query_ros_nodes=lambda: [{"name": "/late_node"}],
            query_ros_topics=lambda: _set_closing_and_return(stage, [{"name": "/late_topic"}]),
        ),
    )
    updater = SensorUpdater(owner)
    updater.set_ros_graph([{"name": "/before"}], [{"name": "/topic_before"}])

    updater._async_update_ros_info()

    nodes, topics = updater.get_ros_graph_snapshot()

    assert nodes == [{"name": "/before"}]
    assert topics == [{"name": "/topic_before"}]


def test_sensor_manager_destructor_logs_close_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = object.__new__(SensorManagerV2)
    warnings = []
    manager.close = lambda: (_ for _ in ()).throw(RuntimeError("close boom"))

    monkeypatch.setattr(sensor_core, "_log_warning", warnings.append)

    SensorManagerV2.__del__(manager)

    assert warnings == ["Sensor manager destructor close failed: close boom"]

# ---------------------------------------------------------------------------
# Updater lifecycle: broadcast threads, executor recycling, sim graph
# ---------------------------------------------------------------------------

class _FakeThread:
    """Recording stand-in for threading.Thread that never runs the target."""

    def __init__(self, target: Any = None, args: Any = (), daemon: bool = False, name: str = "") -> None:
        self.target = target
        self.args = args
        self.daemon = daemon
        self.name = name
        self._joined = False

    def start(self) -> None:
        pass

    def is_alive(self) -> bool:
        return False

    def join(self, timeout: float = None) -> None:
        self._joined = True


class _AliveThread:
    def __init__(self) -> None:
        self._joined = False

    def start(self) -> None:
        pass

    def is_alive(self) -> bool:
        return True

    def join(self, timeout: float = None) -> None:
        self._joined = True


def test_get_ros_graph_returns_snapshot_dict() -> None:
    updater = _build_updater()
    updater.set_ros_graph([{"name": "/a"}], [{"name": "/t"}])

    graph = updater.get_ros_graph()

    assert graph == {"nodes": [{"name": "/a"}], "topics": [{"name": "/t"}]}


def test_register_and_unregister_callbacks() -> None:
    updater = _build_updater()
    callback = lambda data: None

    updater.register_callback(callback)
    updater.register_callback(callback)  # duplicate ignored
    updater.unregister_callback(callback)
    updater.unregister_callback(callback)  # absent -> no-op

    with updater._callback_lock:
        assert updater._status_callbacks == []


def test_start_status_broadcast_starts_thread(monkeypatch: pytest.MonkeyPatch) -> None:
    owner = SimpleNamespace(is_closing_or_closed=lambda: False)
    updater = SensorUpdater(owner)
    created: list[Any] = []
    monkeypatch.setattr(sensor_updater.threading, "Thread", lambda **kw: created.append(kw) or _FakeThread(**kw))

    updater.start_status_broadcast(0.5)
    updater.start_status_broadcast(0.5)  # previous fake thread is "dead" -> restart

    assert len(created) == 2

    updater.stop_status_broadcast()

    assert updater._status_thread is None


def test_start_status_broadcast_skips_when_thread_alive(monkeypatch: pytest.MonkeyPatch) -> None:
    owner = SimpleNamespace(is_closing_or_closed=lambda: False)
    updater = SensorUpdater(owner)
    created: list[Any] = []
    monkeypatch.setattr(sensor_updater.threading, "Thread", lambda **kw: created.append(kw) or _AliveThread())

    updater.start_status_broadcast(1.0)
    updater.start_status_broadcast(1.0)

    assert len(created) == 1


def test_start_status_broadcast_noop_when_closing(monkeypatch: pytest.MonkeyPatch) -> None:
    owner = SimpleNamespace(is_closing_or_closed=lambda: True)
    updater = SensorUpdater(owner)
    created: list[Any] = []
    monkeypatch.setattr(sensor_updater.threading, "Thread", lambda **kw: created.append(kw) or _FakeThread(**kw))

    updater.start_status_broadcast(1.0)

    assert created == []


def test_start_auto_update_recycles_executor(monkeypatch: pytest.MonkeyPatch) -> None:
    owner = SimpleNamespace(is_closing_or_closed=lambda: False)
    updater = SensorUpdater(owner)
    created_threads: list[Any] = []
    shutdowns: list[Any] = []

    class _FakeExecutor:
        def __init__(self, max_workers: int = 2) -> None:
            pass

        def shutdown(self, wait: Any = False) -> None:
            shutdowns.append(wait)

    monkeypatch.setattr(sensor_updater.threading, "Thread", lambda **kw: created_threads.append(kw) or _FakeThread(**kw))
    monkeypatch.setattr(sensor_updater.concurrent.futures, "ThreadPoolExecutor", _FakeExecutor)

    updater.start_auto_update()
    updater.start_auto_update()

    assert len(created_threads) == 2
    assert shutdowns == [False]
    assert updater._auto_update_running is True

    updater.stop_auto_update()


def test_start_auto_update_logs_executor_shutdown_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    owner = SimpleNamespace(is_closing_or_closed=lambda: False)
    updater = SensorUpdater(owner)
    warnings: list[str] = []

    class _BrokenExecutor:
        def __init__(self, max_workers: int = 2) -> None:
            pass

        def shutdown(self, wait: Any = False) -> None:
            raise RuntimeError("shutdown boom")

    monkeypatch.setattr(sensor_updater.threading, "Thread", lambda **kw: _FakeThread(**kw))
    monkeypatch.setattr(sensor_updater.concurrent.futures, "ThreadPoolExecutor", _BrokenExecutor)
    monkeypatch.setattr(sensor_updater, "_log_warning", warnings.append)

    updater.start_auto_update()
    updater.start_auto_update()

    assert warnings == ["Auto update executor shutdown failed: shutdown boom"]


def test_start_auto_update_noop_when_closing(monkeypatch: pytest.MonkeyPatch) -> None:
    owner = SimpleNamespace(is_closing_or_closed=lambda: True)
    updater = SensorUpdater(owner)
    created: list[Any] = []
    monkeypatch.setattr(sensor_updater.threading, "Thread", lambda **kw: created.append(kw) or _FakeThread(**kw))

    updater.start_auto_update()

    assert created == []


def test_stop_auto_update_joins_thread(monkeypatch: pytest.MonkeyPatch) -> None:
    owner = SimpleNamespace(is_closing_or_closed=lambda: False)
    updater = SensorUpdater(owner)
    thread = _FakeThread()
    updater._auto_update_thread = thread
    monkeypatch.setattr(sensor_updater, "_log_info", lambda msg: None)

    updater.stop_auto_update()

    assert thread._joined is True
    assert updater._auto_update_thread is None


def test_release_ros_info_update_lock_ignores_release_error(monkeypatch: pytest.MonkeyPatch) -> None:
    owner = SimpleNamespace(is_closing_or_closed=lambda: False)
    updater = SensorUpdater(owner)

    class _FakeLock:
        def locked(self) -> bool:
            return True

        def release(self) -> None:
            raise RuntimeError("cannot release un-acquired lock")

    updater._ros_info_update_lock = _FakeLock()

    updater._release_ros_info_update_lock()  # release error swallowed


def test_start_auto_update_skips_when_thread_alive(monkeypatch: pytest.MonkeyPatch) -> None:
    owner = SimpleNamespace(is_closing_or_closed=lambda: False)
    updater = SensorUpdater(owner)
    created: list[Any] = []
    monkeypatch.setattr(sensor_updater.threading, "Thread", lambda **kw: created.append(kw) or _AliveThread())

    updater.start_auto_update()
    updater.start_auto_update()

    assert len(created) == 1


def test_close_clears_callbacks(monkeypatch: pytest.MonkeyPatch) -> None:
    owner = SimpleNamespace(is_closing_or_closed=lambda: False)
    updater = SensorUpdater(owner)
    updater.register_callback(lambda data: None)
    monkeypatch.setattr(sensor_updater, "_log_info", lambda msg: None)

    updater.close()

    with updater._callback_lock:
        assert updater._status_callbacks == []
