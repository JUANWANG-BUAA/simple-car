#!/usr/bin/env python3
"""Regression tests for sensor ROS graph update consistency."""

import sys
import threading
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sensor.core import SensorManagerV2


def _build_manager():
    manager = object.__new__(SensorManagerV2)
    manager._lock = threading.RLock()
    manager._ros_info_update_lock = threading.Lock()
    manager._ros_info_update_lock.acquire()
    manager._ros_nodes = [{"name": "old_node"}]
    manager._ros_topics = [{"name": "old_topic"}]
    return manager


def test_async_update_ros_info_commits_nodes_and_topics_together():
    manager = _build_manager()
    manager._ros_query = SimpleNamespace(
        query_ros_nodes=lambda: [{"name": "new_node"}],
        query_ros_topics=lambda: [{"name": "new_topic"}],
    )

    manager._async_update_ros_info()

    assert manager._ros_nodes == [{"name": "new_node"}]
    assert manager._ros_topics == [{"name": "new_topic"}]
    assert manager._ros_info_update_lock.locked() is True


def test_async_update_ros_info_keeps_previous_snapshot_on_partial_failure():
    manager = _build_manager()
    manager._ros_query = SimpleNamespace(
        query_ros_nodes=lambda: [{"name": "new_node"}],
        query_ros_topics=lambda: (_ for _ in ()).throw(RuntimeError("topic query failed")),
    )

    manager._async_update_ros_info()

    assert manager._ros_nodes == [{"name": "old_node"}]
    assert manager._ros_topics == [{"name": "old_topic"}]
    assert manager._ros_info_update_lock.locked() is True


def test_auto_update_loop_releases_lock_via_future_callback():
    manager = _build_manager()
    manager._mode = "real"
    manager._roscore = object()
    manager._auto_update_running = True
    manager._auto_update_interval = 0

    def run_update():
        manager._async_update_ros_info()
        manager._auto_update_running = False

    manager._ros_query = SimpleNamespace(
        query_ros_nodes=lambda: [{"name": "new_node"}],
        query_ros_topics=lambda: [{"name": "new_topic"}],
    )
    executor = SimpleNamespace()

    class FakeFuture:
        def add_done_callback(self, callback):
            callback(self)

    def submit(fn):
        run_update()
        return FakeFuture()

    executor.submit = submit
    manager._executor = executor

    manager._ros_info_update_lock.release()
    manager._auto_update_loop()

    assert manager._ros_nodes == [{"name": "new_node"}]
    assert manager._ros_topics == [{"name": "new_topic"}]
    assert manager._ros_info_update_lock.locked() is False


def test_auto_update_loop_releases_lock_when_submit_fails():
    manager = _build_manager()
    manager._mode = "real"
    manager._roscore = object()
    manager._auto_update_running = True
    manager._auto_update_interval = 0

    def failing_submit(_fn):
        manager._auto_update_running = False
        raise RuntimeError("executor rejected task")

    manager._executor = SimpleNamespace(submit=Mock(side_effect=failing_submit))

    manager._ros_info_update_lock.release()
    manager._auto_update_loop()

    assert manager._ros_info_update_lock.locked() is False
