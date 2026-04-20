#!/usr/bin/env python3
"""Regression tests for ROS query behavior."""

import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sensor_manager_module.ros_query import RosQueryManager


def test_query_ros_nodes_prefers_xmlrpc_structure():
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    manager._xmlrpc = SimpleNamespace(
        list_nodes=lambda: ["/rosout"],
        system_state_map=lambda: {
            "publishers": {"/rosout_agg": ["/rosout"]},
            "subscribers": {"/rosout": ["/rosout"]},
            "services": {
                "/rosout/get_loggers": ["/rosout"],
                "/rosout/set_logger_level": ["/rosout"],
            },
        },
        lookup_node=lambda node_name: SimpleNamespace(
            ok=True,
            value="http://localhost:34503/",
        ),
    )

    nodes = manager.query_ros_nodes()

    assert nodes == [
        {
            "name": "/rosout",
            "publishing": ["/rosout_agg"],
            "subscribing": ["/rosout"],
            "services": ["/rosout/get_loggers", "/rosout/set_logger_level"],
            "alive": True,
            "uri": "http://localhost:34503/",
        }
    ]


def test_query_ros_topics_prefers_xmlrpc_structure():
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    manager._xmlrpc = SimpleNamespace(
        list_topics=lambda: ["/rosout", "/rosout_agg"],
        topic_type_map=lambda: {
            "/rosout": "rosgraph_msgs/Log",
            "/rosout_agg": "rosgraph_msgs/Log",
        },
        system_state_map=lambda: {
            "publishers": {
                "/rosout": ["/rosout"],
                "/rosout_agg": ["/rosout"],
            },
            "subscribers": {
                "/rosout": ["/rosout"],
                "/rosout_agg": [],
            },
            "services": {},
        },
    )

    topics = manager.query_ros_topics()

    assert topics == [
        {
            "name": "/rosout",
            "type": "rosgraph_msgs/Log",
            "publishers": ["/rosout"],
            "subscribers": ["/rosout"],
        },
        {
            "name": "/rosout_agg",
            "type": "rosgraph_msgs/Log",
            "publishers": ["/rosout"],
            "subscribers": [],
        },
    ]


def test_query_ros_nodes_falls_back_to_shell(monkeypatch):
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    manager._xmlrpc = SimpleNamespace(
        list_nodes=lambda: [],
    )

    outputs = iter(
        [
            SimpleNamespace(returncode=0, stdout="/rosout\n"),
            SimpleNamespace(
                returncode=0,
                stdout=(
                    "Node [/rosout]\n"
                    "Publications:\n"
                    " * /rosout_agg\n"
                    "Subscriptions:\n"
                    " * /rosout\n"
                    "Services:\n"
                    " * /rosout/get_loggers\n"
                ),
            ),
        ]
    )

    def fake_run(*args, **kwargs):
        return next(outputs)

    monkeypatch.setattr("sensor_manager_module.ros_query.subprocess.run", fake_run)

    nodes = manager.query_ros_nodes()

    assert nodes == [
        {
            "name": "/rosout",
            "publishing": ["/rosout_agg"],
            "subscribing": ["/rosout"],
            "services": ["/rosout/get_loggers"],
            "alive": True,
        }
    ]


def test_query_ros_topics_falls_back_to_shell(monkeypatch):
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    manager._xmlrpc = SimpleNamespace(
        list_topics=lambda: [],
    )

    outputs = iter(
        [
            SimpleNamespace(returncode=0, stdout="/rosout\n"),
            SimpleNamespace(returncode=0, stdout="rosgraph_msgs/Log\n"),
            SimpleNamespace(
                returncode=0,
                stdout=(
                    "Type: rosgraph_msgs/Log\n"
                    "Publishers:\n"
                    " * /rosout (http://localhost:34503/)\n"
                    "Subscribers:\n"
                    " * /rosout (http://localhost:34503/)\n"
                ),
            ),
        ]
    )

    def fake_run(*args, **kwargs):
        return next(outputs)

    monkeypatch.setattr("sensor_manager_module.ros_query.subprocess.run", fake_run)

    topics = manager.query_ros_topics()

    assert topics == [
        {
            "name": "/rosout",
            "type": "rosgraph_msgs/Log",
            "publishers": ["/rosout (http://localhost:34503/)"],
            "subscribers": ["/rosout (http://localhost:34503/)"],
        }
    ]
