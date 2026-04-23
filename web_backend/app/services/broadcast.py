"""State broadcast service extracted from HardwareManager."""

from ._broadcast_base import CallbackBroadcastService


class StateBroadcastService(CallbackBroadcastService[dict]):
    """Manage status callbacks and the system-state broadcast loop."""

    def __init__(self, interval: float = 0.05) -> None:
        super().__init__(
            interval=interval,
            callback_error_message="Broadcast callback error",
            loop_error_message="Broadcast loop error",
            error_backoff=0.1,
        )

    def start(self, get_state, logger=None):
        async def producer():
            state = await get_state()
            return state.to_dict()

        return super().start(producer, logger)
