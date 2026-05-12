"""Shared callback-broadcast primitives for backend services."""

import asyncio
from typing import Awaitable, Callable, Generic, List, Optional, TypeVar


T = TypeVar("T")


class CallbackBroadcastService(Generic[T]):
    """Manage callback registration and a periodic async broadcast loop."""

    def __init__(
        self,
        interval: float,
        callback_error_message: str,
        loop_error_message: str,
        error_backoff: float,
        callback_timeout: float = 1.0,
    ) -> None:
        self._interval = interval
        self._callback_error_message = callback_error_message
        self._loop_error_message = loop_error_message
        self._error_backoff = error_backoff
        self._callback_timeout = callback_timeout
        self._callbacks: List[Callable[[T], None]] = []
        self._task: Optional[asyncio.Task] = None

    def register_callback(self, callback: Callable[[T], None]) -> None:
        if callback not in self._callbacks:
            self._callbacks.append(callback)

    def unregister_callback(self, callback: Callable[[T], None]) -> None:
        if callback in self._callbacks:
            self._callbacks.remove(callback)

    def start(self, producer: Callable[[], Awaitable[T]], logger=None) -> asyncio.Task:
        self.stop_sync()
        self._task = asyncio.create_task(self._broadcast_loop(producer, logger))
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
        producer: Callable[[], Awaitable[T]],
        logger=None,
    ) -> None:
        while True:
            try:
                payload = await producer()
                await self._notify_callbacks(payload, logger)
                await asyncio.sleep(self._interval)
            except asyncio.CancelledError:
                break
            except Exception as exc:
                if logger:
                    logger.error(f"{self._loop_error_message}: {exc}")
                await asyncio.sleep(max(self._interval, self._error_backoff))

    async def _notify_callbacks(self, payload: T, logger=None) -> None:
        async_callbacks = []
        for callback in list(self._callbacks):
            try:
                if asyncio.iscoroutinefunction(callback):
                    async_callbacks.append(
                        asyncio.create_task(
                            asyncio.wait_for(callback(payload), timeout=self._callback_timeout)
                        )
                    )
                else:
                    callback(payload)
            except Exception as exc:
                if logger:
                    logger.error(f"{self._callback_error_message}: {exc}")

        if async_callbacks:
            results = await asyncio.gather(*async_callbacks, return_exceptions=True)
            if logger:
                for result in results:
                    if isinstance(result, Exception):
                        logger.error(f"{self._callback_error_message}: {result}")
