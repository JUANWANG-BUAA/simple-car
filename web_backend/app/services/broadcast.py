"""State broadcast service extracted from HardwareManager."""

from __future__ import annotations

import asyncio
from typing import Any, Awaitable, Callable

from .state import SystemState
from ._broadcast_base import CallbackBroadcastService


class StateBroadcastService(CallbackBroadcastService[dict[str, Any]]):
    """Manage status callbacks and the system-state broadcast loop."""

    def __init__(self, interval: float = 0.05) -> None:
        super().__init__(
            interval=interval,
            callback_error_message="Broadcast callback error",
            loop_error_message="Broadcast loop error",
            error_backoff=0.1,
        )

    def start(
        self,
        get_state: Callable[[], Awaitable[SystemState]],
        logger: Any | None = None,
    ) -> asyncio.Task[Any]:
        async def producer() -> dict[str, Any]:
            state = await get_state()
            return state.to_dict()

        return super().start(producer, logger)
