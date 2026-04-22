"""State broadcast service extracted from HardwareManager."""

import asyncio
from typing import Awaitable, Callable, List, Optional


class StateBroadcastService:
    """Manage status callbacks and the system-state broadcast loop."""

    def __init__(self, interval: float = 0.05) -> None:
        self._interval = interval
        self._callbacks: List[Callable[[dict], None]] = []
        self._task: Optional[asyncio.Task] = None

    def register_callback(self, callback: Callable[[dict], None]) -> None:
        if callback not in self._callbacks:
            self._callbacks.append(callback)

    def unregister_callback(self, callback: Callable[[dict], None]) -> None:
        if callback in self._callbacks:
            self._callbacks.remove(callback)

    def start(
        self,
        get_state: Callable[[], Awaitable],
        logger=None,
    ) -> asyncio.Task:
        self.stop_sync()
        self._task = asyncio.create_task(self._broadcast_loop(get_state, logger))
        return self._task

    async def stop(self) -> None:
        if not self._task:
            return
        self._task.cancel()
        try:
            await self._task
        except asyncio.CancelledError:
            pass
        finally:
            self._task = None

    def stop_sync(self) -> None:
        if self._task and self._task.done():
            self._task = None

    async def _broadcast_loop(
        self,
        get_state: Callable[[], Awaitable],
        logger=None,
    ) -> None:
        while True:
            try:
                state = await get_state()
                data = state.to_dict()
                for callback in list(self._callbacks):
                    try:
                        if asyncio.iscoroutinefunction(callback):
                            asyncio.create_task(callback(data))
                        else:
                            callback(data)
                    except Exception as exc:
                        if logger:
                            logger.error(f"Broadcast callback error: {exc}")
                await asyncio.sleep(self._interval)
            except asyncio.CancelledError:
                break
            except Exception as exc:
                if logger:
                    logger.error(f"Broadcast loop error: {exc}")
                await asyncio.sleep(max(self._interval, 0.1))
