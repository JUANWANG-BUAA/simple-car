#!/usr/bin/env python3
"""
Sensor service abstractions used by the Python 3 application layer.
"""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from .models import SensorManagerState


@runtime_checkable
class SensorService(Protocol):
    """Stable sensor-management contract for the application layer."""

    @property
    def mode(self) -> str:
        ...

    @property
    def available(self) -> bool:
        ...

    def start(self) -> bool:
        ...

    def stop(self) -> bool:
        ...

    def record(self) -> bool:
        ...

    def stop_record(self) -> bool:
        ...

    def replay(self, bag_file: str | None = None, loop: bool = False) -> bool:
        ...

    def stop_replay(self) -> bool:
        ...

    def kill_all(self) -> bool:
        ...

    def status(self) -> SensorManagerState:
        ...

    def get_recording_folders(self) -> list[dict[str, Any]]:
        ...

    def get_folder_contents(self, folder_name: str) -> dict[str, Any] | None:
        ...

    def close(self) -> None:
        ...
