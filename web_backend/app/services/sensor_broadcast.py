"""Sensor broadcast service extracted from HardwareManager."""

from __future__ import annotations

from typing import Any

from ._broadcast_base import CallbackBroadcastService


class SensorBroadcastService(CallbackBroadcastService[dict[str, Any]]):
    """Manage sensor-status callbacks and the sensor broadcast loop."""

    def __init__(self, interval: float = 0.5) -> None:
        super().__init__(
            interval=interval,
            callback_error_message="Sensor broadcast callback error",
            loop_error_message="Sensor broadcast loop error",
            error_backoff=1.0,
        )
