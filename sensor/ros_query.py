#!/usr/bin/env python3
"""
ROS node/topic query helpers.

Strategy:
- Prefer ROS Master XML-RPC for graph and topic type queries.
- Fall back to shell commands only for details XML-RPC does not expose directly.
"""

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

    def query_ros_nodes(self) -> List[Dict]:
        """Query ROS nodes and their graph relationships."""
        node_names = self._xmlrpc.list_nodes()
        if node_names:
            nodes = []
            for node_name in node_names:
                node_info = self._get_node_info(node_name)
                if node_info:
                    nodes.append(node_info)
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
        topic_names = self._xmlrpc.list_topics()
        if topic_names:
            topics = []
            for topic_name in topic_names[:50]:
                topic_info = self._get_topic_info(topic_name)
                if topic_info:
                    topics.append(topic_info)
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
                ["bash", "-c", f"source {self.ros_path} && rosnode list"],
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
                ["bash", "-c", f"source {self.ros_path} && rosnode info {node_name}"],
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
                ["bash", "-c", f"source {self.ros_path} && rostopic list"],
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
                ["bash", "-c", f"source {self.ros_path} && rostopic type {topic_name}"],
                capture_output=True,
                text=True,
                timeout=2,
            )
            msg_type = type_result.stdout.strip() if type_result.returncode == 0 else "unknown"

            info_result = subprocess.run(
                ["bash", "-c", f"source {self.ros_path} && rostopic info {topic_name}"],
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
