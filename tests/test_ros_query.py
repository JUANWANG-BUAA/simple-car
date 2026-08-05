#!/usr/bin/env python3
from __future__ import annotations
"""Regression tests for ROS query behavior."""
from typing import Any
import pytest

from types import SimpleNamespace

import xmlrpc.client as xmlrpclib

from sensor.providers.xmlrpc_query import (
    DEFAULT_CALLER_ID,
    RosMasterXmlRpcQuery,
    TimeoutTransport,
    build_argument_parser,
    main,
)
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

# ---------------------------------------------------------------------------
# TimeoutTransport / xmlrpc_query error branches
# ---------------------------------------------------------------------------

def test_timeout_transport_sets_connection_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    transport = TimeoutTransport(timeout=3.5)

    class _Conn:
        def __init__(self) -> None:
            self.timeout = None

    monkeypatch.setattr(xmlrpclib.Transport, "make_connection", lambda _self, _host: _Conn())

    conn = transport.make_connection("localhost")

    assert conn.timeout == 3.5


def test_timeout_transport_falls_back_when_connection_lacks_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    transport = TimeoutTransport(timeout=2.5)

    class _BareConn:
        pass

    monkeypatch.setattr(xmlrpclib.Transport, "make_connection", lambda _self, _host: _BareConn())
    created: dict[str, Any] = {}

    def fake_http_connection(host: str, timeout: float = 0) -> Any:
        created["conn"] = (host, timeout)
        return _BareConn()

    monkeypatch.setattr("sensor.providers.xmlrpc_query.http.client.HTTPConnection", fake_http_connection)

    transport.make_connection("remote")

    assert created["conn"] == ("remote", 2.5)


def test_xmlrpc_call_wraps_success_and_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    query = RosMasterXmlRpcQuery(master_uri="http://localhost:11311")
    query._proxy = SimpleNamespace(
        getUri=lambda *args: (1, "ok", "http://localhost:11311/"),
        getSystemState=lambda *args: (_ for _ in ()).throw(RuntimeError("conn refused")),
        getTopicTypes=lambda *args: (1, "ok", []),
    )

    ok_result = query.get_uri()

    assert ok_result.ok is True
    assert ok_result.value == "http://localhost:11311/"

    err_result = query.get_system_state()

    assert err_result.ok is False
    assert err_result.code == -1
    assert err_result.message == "conn refused"

    assert query.get_topic_types().ok is True


def test_xmlrpc_list_and_topic_helpers(monkeypatch: pytest.MonkeyPatch) -> None:
    query = RosMasterXmlRpcQuery(master_uri="http://localhost:11311")
    query._proxy = SimpleNamespace(
        getSystemState=lambda *args: (
            1,
            "ok",
            [
                [["/topic", ["/node_b", "/node_a"]], ["/t2", ["/node_a"]]],
                [["/t3", ["/node_c"]]],
                [["/srv", ["/node_a"]]],
            ],
        ),
        getTopicTypes=lambda *args: (1, "ok", [["/t1", "std_msgs/String"], ["/t0", "std_msgs/Bool"]]),
    )

    assert query.list_nodes() == ["/node_a", "/node_b", "/node_c"]
    assert query.list_topics() == ["/t0", "/t1"]
    assert query.topic_type_map() == {"/t1": "std_msgs/String", "/t0": "std_msgs/Bool"}
    assert query.system_state_map() == {
        "publishers": {"/topic": ["/node_b", "/node_a"], "/t2": ["/node_a"]},
        "subscribers": {"/t3": ["/node_c"]},
        "services": {"/srv": ["/node_a"]},
    }


def test_xmlrpc_helpers_return_empty_on_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    query = RosMasterXmlRpcQuery(master_uri="http://localhost:11311")
    query._proxy = SimpleNamespace(
        getSystemState=lambda *args: (0, "master down", None),
        getTopicTypes=lambda *args: (0, "master down", None),
    )

    assert query.list_nodes() == []
    assert query.list_topics() == []
    assert query.topic_type_map() == {}
    assert query.system_state_map() == {"publishers": {}, "subscribers": {}, "services": {}}


def test_system_state_map_handles_empty_pairs(monkeypatch: pytest.MonkeyPatch) -> None:
    query = RosMasterXmlRpcQuery(master_uri="http://localhost:11311")
    query._proxy = SimpleNamespace(getSystemState=lambda *args: (1, "ok", [[], [], []]))

    assert query.system_state_map() == {"publishers": {}, "subscribers": {}, "services": {}}


def test_xmlrpc_shutdown_node_failure_when_lookup_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    query = RosMasterXmlRpcQuery(master_uri="http://localhost:11311")
    query._proxy = SimpleNamespace(lookupNode=lambda *args: (0, "no such node", None))

    result = query.shutdown_node("/ghost")

    assert result.ok is False
    assert result.code == 0
    assert result.message == "no such node"


def test_xmlrpc_shutdown_node_fallback_message_when_lookup_message_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    query = RosMasterXmlRpcQuery(master_uri="http://localhost:11311")
    query._proxy = SimpleNamespace(lookupNode=lambda *args: (1, "", None))

    result = query.shutdown_node("/ghost")

    assert result.ok is False
    assert result.message == "lookupNode failed for /ghost"


def test_xmlrpc_shutdown_node_error_when_proxy_call_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    query = RosMasterXmlRpcQuery(master_uri="http://localhost:11311")
    query._proxy = SimpleNamespace(lookupNode=lambda *args: (1, "ok", "http://node:9999/"))

    class _NodeProxy:
        def shutdown(self, caller_id: Any, reason: str) -> Any:
            raise OSError("node unreachable")

    def fake_server_proxy(uri: Any, transport: Any = None, allow_none: Any = False) -> Any:
        return _NodeProxy()

    monkeypatch.setattr("sensor.providers.xmlrpc_query.xmlrpclib.ServerProxy", fake_server_proxy)

    result = query.shutdown_node("/node")

    assert result.ok is False
    assert result.code == -1
    assert "node unreachable" in result.message


def test_xmlrpc_probe_builds_payload_and_summary(monkeypatch: pytest.MonkeyPatch) -> None:
    query = RosMasterXmlRpcQuery(master_uri="http://localhost:11311", caller_id="/probe")
    query._proxy = SimpleNamespace(
        getUri=lambda *args: (1, "ok", "http://localhost:11311/"),
        getSystemState=lambda *args: (1, "ok", [[], [], []]),
        getTopicTypes=lambda *args: (1, "ok", []),
        lookupNode=lambda *args: (1, "ok", "http://localhost:11311/"),
    )

    payload = query.probe(lookup_node_name="/camera_publisher")

    assert payload["master_uri"] == "http://localhost:11311"
    assert payload["caller_id"] == "/probe"
    assert payload["master"]["ok"] is True
    assert payload["lookup_node"]["node_name"] == "/camera_publisher"
    assert payload["lookup_node"]["value"] == "http://localhost:11311/"
    assert payload["summary"] == {
        "master_reachable": True,
        "system_state_ok": True,
        "topic_types_ok": True,
        "publishers": 0,
        "subscribers": 0,
        "services": 0,
        "topic_types": 0,
    }


def test_xmlrpc_probe_summary_counts_when_system_state_present(monkeypatch: pytest.MonkeyPatch) -> None:
    query = RosMasterXmlRpcQuery(master_uri="http://localhost:11311")
    query._proxy = SimpleNamespace(
        getUri=lambda *args: (0, "master down", None),
        getSystemState=lambda *args: (
            1,
            "ok",
            [
                [["/a", ["/n1"]], ["/b", ["/n2"]]],
                [["/c", ["/n3"]]],
                [["/s", ["/n4"]]],
            ],
        ),
        getTopicTypes=lambda *args: (1, "ok", [["/t1", "T"], ["/t2", "T"]]),
    )

    payload = query.probe()

    assert payload["summary"]["master_reachable"] is False
    assert payload["summary"]["publishers"] == 2
    assert payload["summary"]["subscribers"] == 1
    assert payload["summary"]["services"] == 1
    assert payload["summary"]["topic_types"] == 2


def test_build_argument_parser_defaults() -> None:
    parser = build_argument_parser()

    args = parser.parse_args([])

    assert args.master_uri is None
    assert args.caller_id == DEFAULT_CALLER_ID
    assert args.lookup_node is None
    assert args.pretty is False


def test_main_returns_nonzero_when_master_unreachable(monkeypatch: pytest.MonkeyPatch) -> None:
    created: dict[str, Any] = {}

    class _FakeQuery:
        def __init__(self, master_uri: Any = None, caller_id: str = DEFAULT_CALLER_ID) -> None:
            created["uri"] = master_uri
            created["caller"] = caller_id

        def probe(self, lookup_node_name: Any = None) -> Any:
            return {"master": {"ok": False}, "summary": {"master_reachable": False}}

    monkeypatch.setattr("sensor.providers.xmlrpc_query.RosMasterXmlRpcQuery", _FakeQuery)
    monkeypatch.setattr(
        "sensor.providers.xmlrpc_query.build_argument_parser",
        lambda: SimpleNamespace(
            parse_args=lambda: SimpleNamespace(
                master_uri="http://127.0.0.1:11311",
                caller_id="/cli",
                lookup_node=None,
                pretty=False,
            )
        ),
    )

    assert main() == 1
    assert created["caller"] == "/cli"


def test_main_returns_zero_when_master_reachable_and_pretty(monkeypatch: pytest.MonkeyPatch) -> None:
    class _FakeQuery:
        def __init__(self, master_uri: Any = None, caller_id: str = DEFAULT_CALLER_ID) -> None:
            pass

        def probe(self, lookup_node_name: Any = None) -> Any:
            return {"master": {"ok": True}, "summary": {"master_reachable": True}}

    monkeypatch.setattr("sensor.providers.xmlrpc_query.RosMasterXmlRpcQuery", _FakeQuery)
    monkeypatch.setattr(
        "sensor.providers.xmlrpc_query.build_argument_parser",
        lambda: SimpleNamespace(
            parse_args=lambda: SimpleNamespace(
                master_uri=None,
                caller_id=DEFAULT_CALLER_ID,
                lookup_node="/x",
                pretty=True,
            )
        ),
    )

    assert main() == 0


# ---------------------------------------------------------------------------
# RosQueryManager branch coverage
# ---------------------------------------------------------------------------

def test_list_node_names_delegates_to_xmlrpc() -> None:
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    manager._xmlrpc = SimpleNamespace(list_nodes=lambda: ["/a", "/b"])

    assert manager.list_node_names() == ["/a", "/b"]


def test_shutdown_node_returns_true_when_ok() -> None:
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    manager._xmlrpc = SimpleNamespace(shutdown_node=lambda node_name, reason: SimpleNamespace(ok=True))

    assert manager.shutdown_node("/node", reason="stop") is True


def test_shutdown_node_polls_until_node_disappears(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    remaining = ["/node"]

    manager._xmlrpc = SimpleNamespace(
        shutdown_node=lambda node_name, reason: SimpleNamespace(ok=False),
        list_nodes=lambda: (remaining.remove("/node") if remaining else None) or list(remaining),
    )
    monkeypatch.setattr("sensor.ros_query.time.sleep", lambda _s: None)

    assert manager.shutdown_node("/node") is True


def test_shutdown_node_returns_false_when_node_never_disappears(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    manager._xmlrpc = SimpleNamespace(
        shutdown_node=lambda node_name, reason: SimpleNamespace(ok=False),
        list_nodes=lambda: ["/node"],
    )
    monkeypatch.setattr("sensor.ros_query.time.sleep", lambda _s: None)

    assert manager.shutdown_node("/node") is False


def test_query_ros_nodes_shell_returns_empty_on_nonzero(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    manager._xmlrpc = SimpleNamespace(system_state_map=lambda: {})
    monkeypatch.setattr(
        "sensor.ros_query.subprocess.run",
        lambda *args, **kwargs: SimpleNamespace(returncode=1, stdout=""),
    )

    assert manager.query_ros_nodes() == []


def test_query_ros_nodes_shell_returns_empty_on_exception(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    manager._xmlrpc = SimpleNamespace(system_state_map=lambda: {})
    warnings: list[str] = []

    def fake_run(*args: Any, **kwargs: Any) -> Any:
        raise RuntimeError("bash boom")

    monkeypatch.setattr("sensor.ros_query.subprocess.run", fake_run)
    monkeypatch.setattr("sensor.ros_query._log_warning", warnings.append)

    assert manager.query_ros_nodes() == []
    assert any("Failed to query ROS nodes" in w for w in warnings)


def test_get_node_info_shell_returns_none_on_nonzero(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    outputs = iter([SimpleNamespace(returncode=1, stdout="")])
    monkeypatch.setattr("sensor.ros_query.subprocess.run", lambda *args, **kwargs: next(outputs))

    assert manager._get_node_info_shell("/rosout") is None


def test_get_node_info_shell_returns_none_on_exception(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")

    def fake_run(*args: Any, **kwargs: Any) -> Any:
        raise RuntimeError("boom")

    monkeypatch.setattr("sensor.ros_query.subprocess.run", fake_run)

    assert manager._get_node_info_shell("/rosout") is None


def test_query_ros_topics_shell_returns_empty_on_nonzero(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    manager._xmlrpc = SimpleNamespace(topic_type_map=lambda: {}, system_state_map=lambda: {})
    monkeypatch.setattr(
        "sensor.ros_query.subprocess.run",
        lambda *args, **kwargs: SimpleNamespace(returncode=1, stdout=""),
    )

    assert manager.query_ros_topics() == []


def test_query_ros_topics_shell_returns_empty_on_exception(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")
    manager._xmlrpc = SimpleNamespace(topic_type_map=lambda: {}, system_state_map=lambda: {})
    warnings: list[str] = []

    def fake_run(*args: Any, **kwargs: Any) -> Any:
        raise RuntimeError("boom")

    monkeypatch.setattr("sensor.ros_query.subprocess.run", fake_run)
    monkeypatch.setattr("sensor.ros_query._log_warning", warnings.append)

    assert manager.query_ros_topics() == []
    assert any("Failed to query ROS topics" in w for w in warnings)


def test_get_topic_info_shell_returns_none_on_exception(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = RosQueryManager("/opt/ros/melodic/setup.bash")

    def fake_run(*args: Any, **kwargs: Any) -> Any:
        raise RuntimeError("boom")

    monkeypatch.setattr("sensor.ros_query.subprocess.run", fake_run)

    assert manager._get_topic_info_shell("/topic") is None
