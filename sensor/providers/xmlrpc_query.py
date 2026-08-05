#!/usr/bin/env python3
"""
Minimal ROS Master XML-RPC query spike for Python 3 validation.

Run directly:
    python -m sensor.providers.xmlrpc_query
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
from dataclasses import dataclass
from typing import Any

# 保留模块级 `xmlrpclib` 别名（测试经 monkeypatch 修改其属性；py2 fallback 兼容）。
# 声明为 Any：该绑定在 py2 fallback 下由外部模块提供，无法静态解析。
xmlrpclib: Any
try:
    import xmlrpc.client as xmlrpclib
except ImportError:  # pragma: no cover
    import xmlrpclib  # type: ignore


DEFAULT_MASTER_URI = "http://127.0.0.1:11311"
DEFAULT_CALLER_ID = "/simplecar_xmlrpc_probe"
DEFAULT_TIMEOUT = 5.0


@dataclass
class XmlRpcResult:
    ok: bool
    code: int
    message: str
    value: Any = None


class TimeoutTransport(xmlrpclib.Transport):
    """XML-RPC transport with a finite socket timeout."""

    def __init__(self, timeout: float = DEFAULT_TIMEOUT, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.timeout: float = timeout

    def make_connection(self, host: str) -> http.client.HTTPConnection:
        connection = super().make_connection(host)
        if hasattr(connection, "timeout"):
            connection.timeout = self.timeout
            return connection
        return http.client.HTTPConnection(host, timeout=self.timeout)


class RosMasterXmlRpcQuery:
    """Thin Python 3 client for the ROS Master XML-RPC API."""

    def __init__(
        self,
        master_uri: str | None = None,
        caller_id: str = DEFAULT_CALLER_ID,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self.master_uri: str = master_uri or os.environ.get("ROS_MASTER_URI", DEFAULT_MASTER_URI)
        self.caller_id: str = caller_id
        self.timeout: float = timeout
        self._transport: TimeoutTransport = TimeoutTransport(timeout=timeout)
        self._proxy: Any = self._make_proxy(self.master_uri)

    def get_uri(self) -> XmlRpcResult:
        return self._call("getUri")

    def get_system_state(self) -> XmlRpcResult:
        return self._call("getSystemState")

    def get_topic_types(self) -> XmlRpcResult:
        return self._call("getTopicTypes")

    def lookup_node(self, node_name: str) -> XmlRpcResult:
        return self._call("lookupNode", node_name)

    def shutdown_node(self, node_name: str, reason: str = "shutdown requested by SimpleCar") -> XmlRpcResult:
        lookup = self.lookup_node(node_name)
        if not lookup.ok or not lookup.value:
            return XmlRpcResult(
                ok=False,
                code=lookup.code,
                message=lookup.message or f"lookupNode failed for {node_name}",
                value=None,
            )

        try:
            node_proxy = self._make_proxy(lookup.value)
            code, message, value = node_proxy.shutdown(self.caller_id, reason)
        except Exception as exc:
            return XmlRpcResult(ok=False, code=-1, message=str(exc), value=None)

        return XmlRpcResult(ok=(code == 1), code=code, message=message, value=value)

    def list_nodes(self) -> list[str]:
        result = self.get_system_state()
        if not result.ok or not result.value:
            return []

        names: set[str] = set()
        publishers, subscribers, services = result.value
        for items in (publishers, subscribers, services):
            for _, node_names in items:
                for node_name in node_names:
                    names.add(node_name)
        return sorted(names)

    def list_topics(self) -> list[str]:
        result = self.get_topic_types()
        if not result.ok or not result.value:
            return []
        return sorted(topic_name for topic_name, _ in result.value)

    def topic_type_map(self) -> dict[str, str]:
        result = self.get_topic_types()
        if not result.ok or not result.value:
            return {}
        return {topic_name: topic_type for topic_name, topic_type in result.value}

    def system_state_map(self) -> dict[str, dict[str, list[str]]]:
        result = self.get_system_state()
        if not result.ok or not result.value:
            return {"publishers": {}, "subscribers": {}, "services": {}}

        publishers, subscribers, services = result.value
        return {
            "publishers": self._pairs_to_map(publishers),
            "subscribers": self._pairs_to_map(subscribers),
            "services": self._pairs_to_map(services),
        }

    def probe(self, lookup_node_name: str | None = None) -> dict[str, Any]:
        uri_result = self.get_uri()
        system_state_result = self.get_system_state()
        topic_types_result = self.get_topic_types()

        payload: dict[str, Any] = {
            "master_uri": self.master_uri,
            "caller_id": self.caller_id,
            "master": self._normalize(uri_result),
            "system_state": self._normalize(system_state_result),
            "topic_types": self._normalize(topic_types_result),
        }

        if lookup_node_name:
            payload["lookup_node"] = {
                "node_name": lookup_node_name,
                **self._normalize(self.lookup_node(lookup_node_name)),
            }

        payload["summary"] = self._build_summary(payload)
        return payload

    def _call(self, method_name: str, *args: Any) -> XmlRpcResult:
        method = getattr(self._proxy, method_name)
        try:
            code, message, value = method(self.caller_id, *args)
        except Exception as exc:
            return XmlRpcResult(ok=False, code=-1, message=str(exc), value=None)
        return XmlRpcResult(ok=(code == 1), code=code, message=message, value=value)

    def _make_proxy(self, uri: str) -> Any:
        return xmlrpclib.ServerProxy(uri, transport=self._transport, allow_none=True)

    def _normalize(self, result: XmlRpcResult) -> dict[str, Any]:
        return {
            "ok": result.ok,
            "code": result.code,
            "message": result.message,
            "value": result.value,
        }

    def _build_summary(self, payload: dict[str, Any]) -> dict[str, Any]:
        system_state = payload["system_state"]["value"] if payload["system_state"]["ok"] else None
        topic_types = payload["topic_types"]["value"] if payload["topic_types"]["ok"] else None

        publishers = len(system_state[0]) if system_state else 0
        subscribers = len(system_state[1]) if system_state else 0
        services = len(system_state[2]) if system_state else 0
        topic_type_count = len(topic_types) if topic_types else 0

        return {
            "master_reachable": payload["master"]["ok"],
            "system_state_ok": payload["system_state"]["ok"],
            "topic_types_ok": payload["topic_types"]["ok"],
            "publishers": publishers,
            "subscribers": subscribers,
            "services": services,
            "topic_types": topic_type_count,
        }

    def _pairs_to_map(self, pairs: Any) -> dict[str, list[str]]:
        result: dict[str, list[str]] = {}
        if not pairs:
            return result
        for name, values in pairs:
            result[name] = list(values)
        return result


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Probe ROS Master XML-RPC from Python 3")
    parser.add_argument("--master-uri", default=None, help="ROS master URI, defaults to ROS_MASTER_URI")
    parser.add_argument("--caller-id", default=DEFAULT_CALLER_ID, help="XML-RPC caller ID")
    parser.add_argument("--lookup-node", default=None, help="Optional node name for lookupNode()")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    return parser


def main() -> int:
    parser = build_argument_parser()
    args = parser.parse_args()

    query = RosMasterXmlRpcQuery(master_uri=args.master_uri, caller_id=args.caller_id)
    payload = query.probe(lookup_node_name=args.lookup_node)

    if args.pretty:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(json.dumps(payload, ensure_ascii=False))

    return 0 if payload["summary"]["master_reachable"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
