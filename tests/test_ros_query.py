#!/usr/bin/env python3
from __future__ import annotations
"""Regression tests for ROS query behavior."""
from typing import Any
import pytest

import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sensor.providers.xmlrpc_query import DEFAULT_CALLER_ID, RosMasterXmlRpcQuery, TimeoutTransport
from sensor.ros_query import RosQueryManager


def test_query_ros_nodes_prefers_xmlrpc_structure() -> None:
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


def test_query_ros_topics_prefers_xmlrpc_structure() -> None:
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


def test_query_ros_nodes_falls_back_to_shell(monkeypatch: pytest.MonkeyPatch) -> None:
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

    def fake_run(*args: Any, **kwargs: Any) -> Any:
        return next(outputs)

    monkeypatch.setattr("sensor.ros_query.subprocess.run", fake_run)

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


def test_query_ros_topics_falls_back_to_shell(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    manager._xmlrpc = SimpleNamespace(
        list_topics=lambda: [],
    )

    outputs = iter(
        [
            SimpleNamespace(returncode=0, stdout="/rosout\n"),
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

    def fake_run(*args: Any, **kwargs: Any) -> Any:
        return next(outputs)

    monkeypatch.setattr("sensor.ros_query.subprocess.run", fake_run)

    topics = manager.query_ros_topics()

    assert topics == [
        {
            "name": "/rosout",
            "type": "rosgraph_msgs/Log",
            "publishers": ["/rosout (http://localhost:34503/)"],
            "subscribers": ["/rosout (http://localhost:34503/)"],
        }
    ]


def test_query_ros_topics_shell_falls_back_to_type_command_when_info_lacks_type(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    manager._xmlrpc = SimpleNamespace(
        list_topics=lambda: [],
    )

    outputs = iter(
        [
            SimpleNamespace(returncode=0, stdout="/rosout\n"),
            SimpleNamespace(
                returncode=0,
                stdout=(
                    "Publishers:\n"
                    " * /rosout (http://localhost:34503/)\n"
                    "Subscribers:\n"
                    " * /rosout (http://localhost:34503/)\n"
                ),
            ),
            SimpleNamespace(returncode=0, stdout="rosgraph_msgs/Log\n"),
        ]
    )

    def fake_run(*args: Any, **kwargs: Any) -> Any:
        return next(outputs)

    monkeypatch.setattr("sensor.ros_query.subprocess.run", fake_run)

    topics = manager.query_ros_topics()

    assert topics == [
        {
            "name": "/rosout",
            "type": "rosgraph_msgs/Log",
            "publishers": ["/rosout (http://localhost:34503/)"],
            "subscribers": ["/rosout (http://localhost:34503/)"],
        }
    ]


def test_xmlrpc_query_uses_timeout_transport(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = []

    def fake_server_proxy(uri: Any, transport: Any=None, allow_none: Any=False) -> Any:
        calls.append((uri, transport, allow_none))
        return SimpleNamespace()

    monkeypatch.setattr("sensor.providers.xmlrpc_query.xmlrpclib.ServerProxy", fake_server_proxy)

    query = RosMasterXmlRpcQuery(master_uri="http://localhost:11311", timeout=3.5)

    assert len(calls) == 1
    uri, transport, allow_none = calls[0]
    assert uri == "http://localhost:11311"
    assert allow_none is True
    assert isinstance(transport, TimeoutTransport)
    assert transport.timeout == 3.5
    assert query.timeout == 3.5


def test_xmlrpc_shutdown_node_reuses_timeout_proxy(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = []

    class FakeNodeProxy:
        def shutdown(self, caller_id: Any, reason: str) -> Any:
            return 1, "shutdown requested", 0

    def fake_server_proxy(uri: Any, transport: Any=None, allow_none: Any=False) -> Any:
        calls.append((uri, transport, allow_none))
        if uri == "http://localhost:11311":
            return SimpleNamespace(lookupNode=lambda caller_id, node_name: (1, "", "http://node:1234/"))
        if uri == "http://node:1234/":
            return FakeNodeProxy()
        raise AssertionError(f"unexpected uri: {uri}")

    monkeypatch.setattr("sensor.providers.xmlrpc_query.xmlrpclib.ServerProxy", fake_server_proxy)

    query = RosMasterXmlRpcQuery(master_uri="http://localhost:11311", timeout=4.0)
    result = query.shutdown_node("/camera_compress", "manual validation")

    assert result.ok is True
    assert result.message == "shutdown requested"
    assert len(calls) == 2
    assert calls[0][0] == "http://localhost:11311"
    assert calls[1][0] == "http://node:1234/"
    assert isinstance(calls[0][1], TimeoutTransport)
    assert calls[0][1] is calls[1][1]
    assert calls[1][1].timeout == 4.0
    assert calls[1][2] is True