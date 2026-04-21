#!/usr/bin/env python3
"""Regression tests for sensor ROS graph update consistency."""

import sys
import threading
from pathlib import Path
from types import SimpleNamespace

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
    assert manager._ros_info_update_lock.locked() is False


def test_async_update_ros_info_keeps_previous_snapshot_on_partial_failure():
    manager = _build_manager()
    manager._ros_query = SimpleNamespace(
        query_ros_nodes=lambda: [{"name": "new_node"}],
        query_ros_topics=lambda: (_ for _ in ()).throw(RuntimeError("topic query failed")),
    )

    manager._async_update_ros_info()

    assert manager._ros_nodes == [{"name": "old_node"}]
    assert manager._ros_topics == [{"name": "old_topic"}]
    assert manager._ros_info_update_lock.locked() is False
