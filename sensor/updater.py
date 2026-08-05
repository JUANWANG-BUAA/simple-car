#!/usr/bin/env python3
"""
Updater and broadcast helpers for sensor runtime state.
"""

from __future__ import annotations

import concurrent.futures
import copy
import threading
import time
from typing import TYPE_CHECKING, Any, Callable

from .utils import _log_info, _log_warning

if TYPE_CHECKING:
    from .core import SensorManagerV2


class SensorUpdater:
    """Encapsulates ROS graph refresh and status broadcasting."""

    def __init__(self, owner: SensorManagerV2) -> None:
        self._owner: SensorManagerV2 = owner
        self._status_callbacks: list[Callable[[dict], None]] = []
        self._callback_lock: threading.Lock = threading.Lock()
        self._status_thread: threading.Thread | None = None
        self._running: bool = False

        self._auto_update_thread: threading.Thread | None = None
        self._auto_update_running: bool = False
        self._auto_update_interval: float = 1.0
        self._executor: concurrent.futures.ThreadPoolExecutor | None = None
        self._ros_info_update_lock: threading.Lock = threading.Lock()

        self._graph_lock: threading.RLock = threading.RLock()
        self._ros_nodes: list[dict[str, Any]] = []
        self._ros_topics: list[dict[str, Any]] = []

    def get_ros_graph(self) -> dict[str, Any]:
        nodes, topics = self.get_ros_graph_snapshot()
        return {"nodes": nodes, "topics": topics}

    def _owner_is_closing_or_closed(self) -> bool:
        checker = getattr(self._owner, "is_closing_or_closed", None)
        if checker is None:
            return False
        return checker()

    def get_ros_graph_snapshot(self) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        with self._graph_lock:
            return copy.deepcopy(self._ros_nodes), copy.deepcopy(self._ros_topics)

    def set_ros_graph(self, nodes: list[dict[str, Any]], topics: list[dict[str, Any]]) -> None:
        if (nodes or topics) and self._owner_is_closing_or_closed():
            return
        with self._graph_lock:
            self._ros_nodes = nodes
            self._ros_topics = topics

    def clear_ros_graph(self) -> None:
        self.set_ros_graph([], [])

    def register_callback(self, callback: Callable[[dict], None]) -> None:
        with self._callback_lock:
            if callback not in self._status_callbacks:
                self._status_callbacks.append(callback)

    def unregister_callback(self, callback: Callable[[dict], None]) -> None:
        with self._callback_lock:
            if callback in self._status_callbacks:
                self._status_callbacks.remove(callback)

    def start_status_broadcast(self, interval: float = 1.0) -> None:
        if self._owner_is_closing_or_closed():
            return
        if self._status_thread is not None and self._status_thread.is_alive():
            return

        self._running = True
        self._status_thread = threading.Thread(target=self._status_loop, args=(interval,))
        self._status_thread.daemon = True
        self._status_thread.start()

    def stop_status_broadcast(self) -> None:
        self._running = False
        if self._status_thread:
            self._status_thread.join(timeout=2)
            self._status_thread = None

    def _status_loop(self, interval: float) -> None:
        while self._running:
            try:
                if self._owner_is_closing_or_closed():
                    self._running = False
                    break
                data = self._owner.status().to_dict()
                with self._callback_lock:
                    callbacks = list(self._status_callbacks)
                for callback in callbacks:
                    try:
                        callback(data)
                    except Exception as e:
                        _log_warning(f"Status callback failed: {e}")
                time.sleep(interval)
            except Exception as e:
                _log_warning(f"Status loop error: {e}")
                time.sleep(interval)

    def start_auto_update(self) -> None:
        if self._owner_is_closing_or_closed():
            return
        if self._auto_update_thread is not None and self._auto_update_thread.is_alive():
            return

        # 上一轮循环可能已自行退出（如 owner 进入关闭态），先回收残留线程池，
        # 避免反复 start 时每次都新建 executor 造成工作线程泄漏
        self._auto_update_thread = None
        if self._executor is not None:
            try:
                self._executor.shutdown(wait=False)
            except Exception as e:
                _log_warning(f"Auto update executor shutdown failed: {e}")
            self._executor = None

        self._auto_update_running = True
        self._executor = concurrent.futures.ThreadPoolExecutor(max_workers=2)
        self._auto_update_thread = threading.Thread(target=self._auto_update_loop)
        self._auto_update_thread.daemon = True
        self._auto_update_thread.start()
        _log_info("Auto update thread started (1s interval, async ROS queries)")

    def stop_auto_update(self) -> None:
        self._auto_update_running = False
        if self._auto_update_thread:
            self._auto_update_thread.join(timeout=2)
            self._auto_update_thread = None
        if self._executor:
            try:
                self._executor.shutdown(wait=False)
            except Exception as e:
                _log_warning(f"Auto update executor shutdown failed: {e}")
            self._executor = None
        self._release_ros_info_update_lock()
        _log_info("Auto update thread stopped")

    def _release_ros_info_update_lock(self, _future: concurrent.futures.Future[Any] | None = None) -> None:
        try:
            if self._ros_info_update_lock.locked():
                self._ros_info_update_lock.release()
        except RuntimeError:
            pass

    def _auto_update_loop(self) -> None:
        while self._auto_update_running:
            try:
                if self._owner_is_closing_or_closed():
                    self._auto_update_running = False
                    break
                if self._owner._mode == "real" and self._owner._roscore is not None:
                    if self._ros_info_update_lock.acquire(blocking=False):
                        executor = self._executor
                        if executor is None:
                            self._release_ros_info_update_lock()
                            time.sleep(self._auto_update_interval)
                            continue
                        try:
                            future = executor.submit(self._async_update_ros_info)
                            future.add_done_callback(self._release_ros_info_update_lock)
                        except Exception:
                            self._release_ros_info_update_lock()
                            raise
                elif self._owner._mode == "simulation":
                    self._sim_update_ros_info()

                time.sleep(self._auto_update_interval)
            except Exception as e:
                _log_warning(f"Auto update error: {e}")
                time.sleep(self._auto_update_interval)

    def _async_update_ros_info(self) -> None:
        try:
            new_nodes = self._owner._ros_query.query_ros_nodes()
            new_topics = self._owner._ros_query.query_ros_topics()
            self.set_ros_graph(new_nodes, new_topics)
        except Exception as e:
            _log_warning(f"Async ROS info update error: {e}")

    def _sim_update_ros_info(self) -> None:
        sim_nodes: list[dict[str, Any]] = []
        sim_topics: list[dict[str, Any]] = []

        if self._owner._sim_state["roscore"]:
            sim_nodes.append(
                {
                    "name": "/rosout",
                    "publishing": ["/rosout_agg"],
                    "subscribing": ["/rosout"],
                    "services": ["/rosout/get_loggers", "/rosout/set_logger_level"],
                    "alive": True,
                }
            )

            sim_topics.append(
                {
                    "name": "/rosout_agg",
                    "type": "rosgraph_msgs/Log",
                    "publishers": ["/rosout"],
                    "subscribers": [],
                }
            )

            for name, state in self._owner._sim_state["nodes"].items():
                if state.get("alive"):
                    node_name = f"/{name}"
                    topics = self._owner._sim_get_topics(name)

                    sim_nodes.append(
                        {
                            "name": node_name,
                            "publishing": topics,
                            "subscribing": ["/rosout"],
                            "services": [f"{node_name}/get_loggers", f"{node_name}/set_logger_level"],
                            "alive": True,
                        }
                    )

                    for topic in topics:
                        sim_topics.append(
                            {
                                "name": topic,
                                "type": "sensor_msgs/Image",
                                "publishers": [node_name],
                                "subscribers": [],
                            }
                        )

        self.set_ros_graph(sim_nodes, sim_topics)

    def close(self) -> None:
        self.stop_status_broadcast()
        self.stop_auto_update()
        with self._callback_lock:
            self._status_callbacks.clear()
