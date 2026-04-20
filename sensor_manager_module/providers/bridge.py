#!/usr/bin/env python3
"""
Bridge-backed sensor service skeleton for the future Python 2 ROS runtime.
"""

import json
from typing import Dict, Optional
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from ..enums import RecordStatus, SensorStatus
from ..interfaces import SensorService
from ..models import ProcessInfo, SensorManagerState, SensorNodeInfo
from .bridge_contract import BridgeEndpoints


class BridgeSensorService(SensorService):
    """HTTP client for a future local sensor bridge service."""

    def __init__(self, host: str = "127.0.0.1", port: int = 17831, timeout: float = 2.0):
        self._host = host
        self._port = port
        self._timeout = timeout

    @property
    def mode(self) -> str:
        return "bridge"

    @property
    def available(self) -> bool:
        try:
            payload = self._request("GET", BridgeEndpoints.HEALTH)
            return bool(payload.get("ok", False))
        except RuntimeError:
            return False

    def start(self) -> bool:
        return self._command(BridgeEndpoints.START)

    def stop(self) -> bool:
        return self._command(BridgeEndpoints.STOP)

    def record(self) -> bool:
        return self._command(BridgeEndpoints.RECORD)

    def stop_record(self) -> bool:
        return self._command(BridgeEndpoints.STOP_RECORD)

    def replay(self, bag_file: Optional[str] = None, loop: bool = False) -> bool:
        body = {"loop": loop}
        if bag_file:
            body["bag_file"] = bag_file
        return self._command(BridgeEndpoints.REPLAY, body)

    def stop_replay(self) -> bool:
        return self._command(BridgeEndpoints.STOP_REPLAY)

    def kill_all(self) -> bool:
        return self._command(BridgeEndpoints.KILL_ALL)

    def status(self) -> SensorManagerState:
        try:
            payload = self._request("GET", BridgeEndpoints.STATUS)
        except RuntimeError as exc:
            return self._unavailable_state(str(exc))
        return self._parse_state(payload)

    def get_recording_folders(self) -> list:
        try:
            payload = self._request("GET", BridgeEndpoints.RECORDING_FOLDERS)
        except RuntimeError:
            return []
        return payload.get("folders", [])

    def get_folder_contents(self, folder_name: str) -> Optional[dict]:
        try:
            return self._request(
                "GET",
                BridgeEndpoints.RECORDING_FOLDER,
                query={"name": folder_name},
            )
        except RuntimeError:
            return None

    def close(self) -> None:
        return None

    def _command(self, path: str, body: Optional[dict] = None) -> bool:
        try:
            payload = self._request("POST", path, body)
        except RuntimeError:
            return False
        return bool(payload.get("success", payload.get("ok", False)))

    def _request(
        self,
        method: str,
        path: str,
        body: Optional[dict] = None,
        query: Optional[dict] = None,
    ) -> dict:
        url = "http://{}:{}{}".format(self._host, self._port, path)
        if query:
            url = "{}?{}".format(url, urlencode(query))

        data = None
        headers = {}
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"

        request = Request(url=url, data=data, headers=headers, method=method)
        try:
            with urlopen(request, timeout=self._timeout) as response:
                payload = response.read().decode("utf-8")
        except (HTTPError, URLError, OSError) as exc:
            raise RuntimeError("bridge request failed: {}".format(exc))

        if not payload:
            return {}
        try:
            return json.loads(payload)
        except ValueError as exc:
            raise RuntimeError("bridge returned invalid json: {}".format(exc))

    def _parse_state(self, payload: dict) -> SensorManagerState:
        if "state" in payload and isinstance(payload["state"], dict):
            payload = payload["state"]

        roscore_data = payload.get("roscore", {})
        record_data = payload.get("record_process", {})
        replay_data = payload.get("replay_process", {})
        nodes_data = payload.get("nodes", {})

        nodes: Dict[str, SensorNodeInfo] = {}
        for name, node in nodes_data.items():
            process = self._parse_process(node.get("process", {}), default_name=name)
            status_value = node.get("status", SensorStatus.STOPPED.value)
            try:
                status = SensorStatus(status_value)
            except ValueError:
                status = SensorStatus.ERROR

            nodes[name] = SensorNodeInfo(
                name=node.get("name", name),
                package=node.get("package", ""),
                launch=node.get("launch", ""),
                status=status,
                process=process,
                topics=node.get("topics", []),
            )

        return SensorManagerState(
            mode=payload.get("mode", self.mode),
            available=bool(payload.get("available", True)),
            roscore=self._parse_process(roscore_data, default_name="roscore"),
            nodes=nodes,
            record_status=self._parse_record_status(payload.get("record_status")),
            record_process=self._parse_process(record_data, default_name="record"),
            replay_process=self._parse_process(replay_data, default_name="replay"),
            bag_files=payload.get("bag_files", []),
            error_message=payload.get("error_message"),
            ros_nodes=payload.get("ros_nodes", []),
            ros_topics=payload.get("ros_topics", []),
            system_resources=None,
        )

    def _parse_process(self, payload: dict, default_name: str) -> ProcessInfo:
        return ProcessInfo(
            pid=payload.get("pid"),
            pgid=payload.get("pgid"),
            name=payload.get("name", default_name),
            alive=bool(payload.get("alive", False)),
            start_time=payload.get("start_time"),
        )

    def _parse_record_status(self, value: Optional[str]) -> str:
        if value in (RecordStatus.IDLE.value, RecordStatus.RECORDING.value, RecordStatus.REPLAYING.value):
            return value
        return RecordStatus.IDLE.value

    def _unavailable_state(self, message: str) -> SensorManagerState:
        empty = ProcessInfo(name="bridge", alive=False)
        return SensorManagerState(
            mode=self.mode,
            available=False,
            roscore=empty,
            nodes={},
            record_status=RecordStatus.IDLE.value,
            record_process=ProcessInfo(name="record", alive=False),
            replay_process=ProcessInfo(name="replay", alive=False),
            bag_files=[],
            error_message=message,
            ros_nodes=[],
            ros_topics=[],
            system_resources=None,
        )
