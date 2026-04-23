"""Sensor broadcast service extracted from HardwareManager."""

from ._broadcast_base import CallbackBroadcastService


class SensorBroadcastService(CallbackBroadcastService[dict]):
    """Manage sensor-status callbacks and the sensor broadcast loop."""

    def __init__(self, interval: float = 0.5) -> None:
        super().__init__(
            interval=interval,
            callback_error_message="Sensor broadcast callback error",
            loop_error_message="Sensor broadcast loop error",
            error_backoff=1.0,
        )
