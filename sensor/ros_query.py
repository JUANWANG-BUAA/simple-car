#!/usr/bin/env python3
"""
ROS node/topic query helpers.

Strategy:
- Prefer ROS Master XML-RPC for graph and topic type queries.
- Fall back to shell commands only for details XML-RPC does not expose directly.
"""

import shlex
import subprocess
import time
from typing import Dict, List, Optional

from .providers.xmlrpc_query import RosMasterXmlRpcQuery
from .utils import _log_warning


class RosQueryManager:
    """ROS query manager with XML-RPC-first behavior."""

    def __init__(self, ros_path: str, master_uri: Optional[str] = None):
        self.ros_path = ros_path
        self._xmlrpc = RosMasterXmlRpcQuery(master_uri=master_uri)

    def _source_ros_cmd(self, command: str) -> str:
        return f"source {shlex.quote(self.ros_path)} && {command}"

    def query_ros_nodes(self) -> List[Dict]:
        """Query ROS nodes and their graph relationships."""
        system_state_getter = getattr(self._xmlrpc, "system_state_map", None)
        system_state = system_state_getter() if callable(system_state_getter) else {}
        if any(system_state.values()):
            node_map = self._build_node_graph(system_state)
            nodes = []
            for node_name in sorted(node_map):
                lookup = self._xmlrpc.lookup_node(node_name)
                node_info = node_map[node_name]
                nodes.append(
                    {
                        "name": node_name,
                        "publishing": node_info["publishing"],
                        "subscribing": node_info["subscribing"],
                        "services": node_info["services"],
                        "alive": lookup.ok or bool(
                            node_info["publishing"]
                            or node_info["subscribing"]
                            or node_info["services"]
                        ),
                        "uri": lookup.value if lookup.ok else None,
                    }
                )
            return nodes

        return self._query_ros_nodes_shell()

    def list_node_names(self) -> List[str]:
        """Return the current ROS node names when available."""
        return self._xmlrpc.list_nodes()

    def shutdown_node(self, node_name: str, reason: str = "shutdown requested by SimpleCar") -> bool:
        """Request shutdown for a ROS node via its XML-RPC API."""
        result = self._xmlrpc.shutdown_node(node_name, reason=reason)
        if result.ok:
            return True

        for _ in range(5):
            if node_name not in self.list_node_names():
                return True
            time.sleep(0.2)
        return False

    def _get_node_info(self, node_name: str) -> Optional[Dict]:
        """Get a single node's graph relationships."""
        system_state = self._xmlrpc.system_state_map()
        if any(system_state.values()):
            publishing = self._filter_relationships(system_state["publishers"], node_name)
            subscribing = self._filter_relationships(system_state["subscribers"], node_name)
            services = self._filter_relationships(system_state["services"], node_name)
            lookup = self._xmlrpc.lookup_node(node_name)
            return {
                "name": node_name,
                "publishing": publishing,
                "subscribing": subscribing,
                "services": services,
                "alive": lookup.ok or bool(publishing or subscribing or services),
                "uri": lookup.value if lookup.ok else None,
            }

        return self._get_node_info_shell(node_name)

    def query_ros_topics(self) -> List[Dict]:
        """Query ROS topics and their current publisher/subscriber sets."""
        topic_type_getter = getattr(self._xmlrpc, "topic_type_map", None)
        system_state_getter = getattr(self._xmlrpc, "system_state_map", None)
        topic_types = topic_type_getter() if callable(topic_type_getter) else {}
        system_state = system_state_getter() if callable(system_state_getter) else {}
        if topic_types or any(system_state.values()):
            topic_names = sorted(
                set(topic_types)
                | set(system_state["publishers"])
                | set(system_state["subscribers"])
            )
            topics = []
            for topic_name in topic_names[:50]:
                topics.append(
                    {
                        "name": topic_name,
                        "type": topic_types.get(topic_name, "unknown"),
                        "publishers": system_state["publishers"].get(topic_name, []),
                        "subscribers": system_state["subscribers"].get(topic_name, []),
                    }
                )
            return topics

        return self._query_ros_topics_shell()

    def _get_topic_info(self, topic_name: str) -> Optional[Dict]:
        """Get a single topic's type and relationships."""
        topic_types = self._xmlrpc.topic_type_map()
        system_state = self._xmlrpc.system_state_map()
        if topic_types or any(system_state.values()):
            return {
                "name": topic_name,
                "type": topic_types.get(topic_name, "unknown"),
                "publishers": system_state["publishers"].get(topic_name, []),
                "subscribers": system_state["subscribers"].get(topic_name, []),
            }

        return self._get_topic_info_shell(topic_name)

    def _query_ros_nodes_shell(self) -> List[Dict]:
        try:
            result = subprocess.run(
                ["bash", "-c", self._source_ros_cmd("rosnode list")],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode != 0:
                return []

            node_names = [name.strip() for name in result.stdout.strip().split("\n") if name.strip()]
            nodes = []
            for node_name in node_names:
                node_info = self._get_node_info_shell(node_name)
                if node_info:
                    nodes.append(node_info)
            return nodes
        except (subprocess.TimeoutExpired, Exception) as exc:
            _log_warning(f"Failed to query ROS nodes: {exc}")
            return []

    def _get_node_info_shell(self, node_name: str) -> Optional[Dict]:
        try:
            result = subprocess.run(
                ["bash", "-c", self._source_ros_cmd(f"rosnode info {shlex.quote(node_name)}")],
                capture_output=True,
                text=True,
                timeout=3,
            )
            if result.returncode != 0:
                return None

            publishing: List[str] = []
            subscribing: List[str] = []
            services: List[str] = []
            current_section = None

            for line in result.stdout.split("\n"):
                stripped = line.strip()
                if stripped.startswith("Publications:"):
                    current_section = "pub"
                elif stripped.startswith("Subscriptions:"):
                    current_section = "sub"
                elif stripped.startswith("Services:"):
                    current_section = "srv"
                elif stripped.startswith("*"):
                    item = stripped[1:].strip()
                    if current_section == "pub":
                        publishing.append(item)
                    elif current_section == "sub":
                        subscribing.append(item)
                    elif current_section == "srv":
                        services.append(item)

            return {
                "name": node_name,
                "publishing": publishing,
                "subscribing": subscribing,
                "services": services,
                "alive": True,
            }
        except (subprocess.TimeoutExpired, Exception):
            return None

    def _query_ros_topics_shell(self) -> List[Dict]:
        try:
            result = subprocess.run(
                ["bash", "-c", self._source_ros_cmd("rostopic list")],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode != 0:
                return []

            topic_names = [name.strip() for name in result.stdout.strip().split("\n") if name.strip()]
            topics = []
            for topic_name in topic_names[:20]:
                topic_info = self._get_topic_info_shell(topic_name)
                if topic_info:
                    topics.append(topic_info)
            return topics
        except (subprocess.TimeoutExpired, Exception) as exc:
            _log_warning(f"Failed to query ROS topics: {exc}")
            return []

    def _get_topic_info_shell(self, topic_name: str) -> Optional[Dict]:
        try:
            type_result = subprocess.run(
                ["bash", "-c", self._source_ros_cmd(f"rostopic type {shlex.quote(topic_name)}")],
                capture_output=True,
                text=True,
                timeout=2,
            )
            msg_type = type_result.stdout.strip() if type_result.returncode == 0 else "unknown"

            info_result = subprocess.run(
                ["bash", "-c", self._source_ros_cmd(f"rostopic info {shlex.quote(topic_name)}")],
                capture_output=True,
                text=True,
                timeout=2,
            )

            publishers: List[str] = []
            subscribers: List[str] = []
            if info_result.returncode == 0:
                current_section = None
                for line in info_result.stdout.split("\n"):
                    stripped = line.strip()
                    if stripped.startswith("Publishers:"):
                        current_section = "pub"
                    elif stripped.startswith("Subscribers:"):
                        current_section = "sub"
                    elif stripped.startswith("*"):
                        item = stripped[1:].strip()
                        if current_section == "pub":
                            publishers.append(item)
                        elif current_section == "sub":
                            subscribers.append(item)

            return {
                "name": topic_name,
                "type": msg_type,
                "publishers": publishers,
                "subscribers": subscribers,
            }
        except (subprocess.TimeoutExpired, Exception):
            return None

    def _filter_relationships(self, relation_map: Dict[str, List[str]], node_name: str) -> List[str]:
        related = []
        for relation_name, node_names in relation_map.items():
            if node_name in node_names:
                related.append(relation_name)
        return related

    def _build_node_graph(self, system_state: Dict[str, Dict[str, List[str]]]) -> Dict[str, Dict[str, List[str]]]:
        node_map: Dict[str, Dict[str, List[str]]] = {}

        def ensure_node(node_name: str) -> Dict[str, List[str]]:
            if node_name not in node_map:
                node_map[node_name] = {
                    "publishing": [],
                    "subscribing": [],
                    "services": [],
                }
            return node_map[node_name]

        for topic_name, node_names in system_state["publishers"].items():
            for node_name in node_names:
                ensure_node(node_name)["publishing"].append(topic_name)

        for topic_name, node_names in system_state["subscribers"].items():
            for node_name in node_names:
                ensure_node(node_name)["subscribing"].append(topic_name)

        for service_name, node_names in system_state["services"].items():
            for node_name in node_names:
                ensure_node(node_name)["services"].append(service_name)

        for node_info in node_map.values():
            node_info["publishing"].sort()
            node_info["subscribing"].sort()
            node_info["services"].sort()

        return node_map
