#!/usr/bin/env python3
"""Regression tests for sensor updater ROS graph consistency."""

import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sensor.updater import SensorUpdater


def _build_updater():
    owner = SimpleNamespace(
        _mode="real",
        _roscore=object(),
        _ros_query=SimpleNamespace(),
        _sim_state={"roscore": False, "nodes": {}},
        _sim_get_topics=lambda _name: [],
    )
    updater = SensorUpdater(owner)
    updater._ros_info_update_lock.acquire()
    updater.set_ros_graph([{"name": "old_node"}], [{"name": "old_topic"}])
    return updater


def test_async_update_ros_info_commits_nodes_and_topics_together():
    updater = _build_updater()
    updater._owner._ros_query = SimpleNamespace(
        query_ros_nodes=lambda: [{"name": "new_node"}],
        query_ros_topics=lambda: [{"name": "new_topic"}],
    )

    updater._async_update_ros_info()
    nodes, topics = updater.get_ros_graph_snapshot()

    assert nodes == [{"name": "new_node"}]
    assert topics == [{"name": "new_topic"}]
    assert updater._ros_info_update_lock.locked() is True


def test_async_update_ros_info_keeps_previous_snapshot_on_partial_failure():
    updater = _build_updater()
    updater._owner._ros_query = SimpleNamespace(
        query_ros_nodes=lambda: [{"name": "new_node"}],
        query_ros_topics=lambda: (_ for _ in ()).throw(RuntimeError("topic query failed")),
    )

    updater._async_update_ros_info()
    nodes, topics = updater.get_ros_graph_snapshot()

    assert nodes == [{"name": "old_node"}]
    assert topics == [{"name": "old_topic"}]
    assert updater._ros_info_update_lock.locked() is True


def test_auto_update_loop_releases_lock_via_future_callback():
    updater = _build_updater()
    updater._auto_update_running = True
    updater._auto_update_interval = 0
    updater._owner._ros_query = SimpleNamespace(
        query_ros_nodes=lambda: [{"name": "new_node"}],
        query_ros_topics=lambda: [{"name": "new_topic"}],
    )

    def run_update():
        updater._async_update_ros_info()
        updater._auto_update_running = False

    class FakeFuture:
        def add_done_callback(self, callback):
            callback(self)

    def submit(_fn):
        run_update()
        return FakeFuture()

    updater._executor = SimpleNamespace(submit=submit)
    updater._ros_info_update_lock.release()

    updater._auto_update_loop()
    nodes, topics = updater.get_ros_graph_snapshot()

    assert nodes == [{"name": "new_node"}]
    assert topics == [{"name": "new_topic"}]
    assert updater._ros_info_update_lock.locked() is False


def test_auto_update_loop_releases_lock_when_submit_fails():
    updater = _build_updater()
    updater._auto_update_running = True
    updater._auto_update_interval = 0

    def failing_submit(_fn):
        updater._auto_update_running = False
        raise RuntimeError("executor rejected task")

    updater._executor = SimpleNamespace(submit=Mock(side_effect=failing_submit))
    updater._ros_info_update_lock.release()

    updater._auto_update_loop()

    assert updater._ros_info_update_lock.locked() is False
