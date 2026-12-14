#!/usr/bin/env python3
"""
State snapshot helpers for sensor runtime status assembly.
"""

from __future__ import annotations

import os
import sys
from typing import TYPE_CHECKING, Any, cast

from .enums import RecordStatus, SensorStatus
from .models import ProcessInfo, SensorManagerState, SensorNodeInfo
from .system_monitor import get_system_resources

if TYPE_CHECKING:
    from .core import SensorManagerV2


class SensorStateView:
    """Builds public sensor state snapshots from manager internals."""

    def __init__(self, owner: "SensorManagerV2") -> None:
        self._owner: "SensorManagerV2" = owner

    def status(self) -> SensorManagerState:
        with self._owner._lock:
            if self._owner.is_closing_or_closed():
                snapshot = self._collect_shutdown_status_snapshot()
            elif self._owner._mode == "simulation":
                snapshot = self._collect_sim_status_snapshot()
            else:
                snapshot = self._collect_real_status_snapshot()
        return self._build_status(snapshot)

    def _sim_status(self) -> SensorManagerState:
        with self._owner._lock:
            snapshot = self._collect_sim_status_snapshot()
        return self._build_status(snapshot)

    def _real_status(self) -> SensorManagerState:
        with self._owner._lock:
            snapshot = self._collect_real_status_snapshot()
        return self._build_status(snapshot)

    def _collect_shutdown_status_snapshot(self) -> dict[str, Any]:
        nodes: dict[str, SensorNodeInfo] = {}
        for name, pkg, launch in self._owner._active_sensor_nodes():
            nodes[name] = SensorNodeInfo(
                name=name,
                package=pkg,
                launch=launch,
                status=SensorStatus.STOPPED,
                process=ProcessInfo(name=name, alive=False),
                topics=[],
            )

        return {
            "mode": self._owner._mode,
            "available": True,
            "roscore": ProcessInfo(name="roscore", alive=False),
            "nodes": nodes,
            "record_status": RecordStatus.IDLE.value,
            "record_process": ProcessInfo(name="kitti_recorder", alive=False),
            "replay_process": ProcessInfo(name="rosbag_play", alive=False),
            "bag_files": self._owner._file_browser.get_bag_files if hasattr(self._owner, "_file_browser") else [],
            "ros_nodes": [],
            "ros_topics": [],
        }

    def _collect_sim_status_snapshot(self) -> dict[str, Any]:
        ros_nodes, ros_topics = self._owner._updater.get_ros_graph_snapshot()
        roscore_alive = self._owner._sim_state["roscore"]
        roscore_info = self._owner._sim_get_process_info("roscore", roscore_alive)

        nodes: dict[str, SensorNodeInfo] = {}
        for name, pkg, launch in self._owner._active_sensor_nodes():
            node_state = self._owner._sim_state["nodes"].get(name, {})
            alive = node_state.get("alive", False)

            process_info = ProcessInfo(
                pid=node_state.get("pid"),
                pgid=node_state.get("pgid"),
                name=name,
                alive=alive,
                start_time=node_state.get("start_time"),
            )

            status = SensorStatus.RUNNING if alive else SensorStatus.STOPPED

            nodes[name] = SensorNodeInfo(
                name=name,
                package=pkg,
                launch=launch,
                status=status,
                process=process_info,
                topics=self._owner._sim_get_topics(name) if alive else [],
            )

        recording = self._owner._sim_state["recording"]
        record_info = self._owner._sim_get_process_info("kitti_recorder", recording)
        record_status = RecordStatus.RECORDING if recording else RecordStatus.IDLE

        replaying = self._owner._sim_state["replaying"]
        replay_info = self._owner._sim_get_process_info("rosbag_play", replaying)
        if replaying:
            record_status = RecordStatus.REPLAYING

        return {
            "mode": "simulation",
            "available": True,
            "roscore": roscore_info,
            "nodes": nodes,
            "record_status": record_status.value,
            "record_process": record_info,
            "replay_process": replay_info,
            "bag_files": [],
            "ros_nodes": ros_nodes,
            "ros_topics": ros_topics,
        }

    def _collect_real_status_snapshot(self) -> dict[str, Any]:
        ros_nodes, ros_topics = self._owner._updater.get_ros_graph_snapshot()

        def is_alive(proc: Any) -> bool:
            return proc is not None and proc.poll() is None

        def get_pid(proc: Any) -> int | None:
            return proc.pid if proc else None

        def get_pgid(pid: int | None) -> int | None:
            if pid is None or sys.platform == "win32":
                return None
            try:
                return os.getpgid(pid)
            except OSError:
                return None

        roscore_pid = get_pid(self._owner._roscore)
        roscore_pgid = get_pgid(roscore_pid)
        roscore_alive = is_alive(self._owner._roscore)

        roscore_info = ProcessInfo(
            pid=roscore_pid,
            pgid=roscore_pgid,
            name="roscore",
            alive=roscore_alive,
        )

        nodes: dict[str, SensorNodeInfo] = {}
        for name, pkg, launch in self._owner._active_sensor_nodes():
            proc = self._owner._nodes.get(name)
            pid = get_pid(proc)
            pgid = get_pgid(pid)
            alive = is_alive(proc)

            process_info = ProcessInfo(
                pid=pid,
                pgid=pgid,
                name=name,
                alive=alive,
            )

            status = SensorStatus.RUNNING if alive else SensorStatus.STOPPED

            nodes[name] = SensorNodeInfo(
                name=name,
                package=pkg,
                launch=launch,
                status=status,
                process=process_info,
            )

        recorder_proc = self._owner._nodes.get("kitti_recorder")
        recorder_pid = get_pid(recorder_proc)
        recorder_pgid = get_pgid(recorder_pid)
        recording = is_alive(recorder_proc)

        record_info = ProcessInfo(
            pid=recorder_pid,
            pgid=recorder_pgid,
            name="kitti_recorder",
            alive=recording,
        )

        record_status = RecordStatus.RECORDING if recording else RecordStatus.IDLE

        replay_pid = get_pid(self._owner._replay_proc)
        replay_pgid = get_pgid(replay_pid)
        replaying = is_alive(self._owner._replay_proc)

        replay_info = ProcessInfo(
            pid=replay_pid,
            pgid=replay_pgid,
            name="rosbag_play",
            alive=replaying,
        )

        if replaying:
            record_status = RecordStatus.REPLAYING

        return {
            "mode": "real",
            "available": True,
            "roscore": roscore_info,
            "nodes": nodes,
            "record_status": record_status.value,
            "record_process": record_info,
            "replay_process": replay_info,
            "bag_files": self._owner._file_browser.get_bag_files,
            "ros_nodes": ros_nodes,
            "ros_topics": ros_topics,
        }

    def _build_status(self, snapshot: dict[str, Any]) -> SensorManagerState:
        bag_files = snapshot["bag_files"]
        if callable(bag_files):
            bag_files = bag_files()

        return SensorManagerState(
            mode=snapshot["mode"],
            available=snapshot["available"],
            roscore=snapshot["roscore"],
            nodes=snapshot["nodes"],
            record_status=snapshot["record_status"],
            record_process=snapshot["record_process"],
            replay_process=snapshot["replay_process"],
            bag_files=cast("list[str]", bag_files),
            ros_nodes=snapshot["ros_nodes"],
            ros_topics=snapshot["ros_topics"],
            system_resources=get_system_resources(),
        )
