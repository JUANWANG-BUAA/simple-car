"""Shared callback-broadcast primitives for backend services."""

from __future__ import annotations

import asyncio
from typing import Any, Awaitable, Callable, Generic, TypeVar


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
        self._interval: float = interval
        self._callback_error_message: str = callback_error_message
        self._loop_error_message: str = loop_error_message
        self._error_backoff: float = error_backoff
        self._callback_timeout: float = callback_timeout
        self._callbacks: list[Callable[[T], Any]] = []
        self._task: asyncio.Task[Any] | None = None

    def register_callback(self, callback: Callable[[T], Any]) -> None:
        if callback not in self._callbacks:
            self._callbacks.append(callback)

    def unregister_callback(self, callback: Callable[[T], Any]) -> None:
        if callback in self._callbacks:
            self._callbacks.remove(callback)

    def start(
        self,
        producer: Callable[[], Awaitable[T]],
        logger: Any | None = None,
    ) -> asyncio.Task[Any]:
        self.stop_sync()
        self._task = asyncio.create_task(self._broadcast_loop(producer, logger))
        return self._task

    async def stop(self) -> None:
        task = self._task
        if not task:
            return
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
        finally:
            # 并发 start() 可能已换掉当前任务，只清空本次 stop 的目标任务
            if self._task is task:
                self._task = None

    def stop_sync(self) -> None:
        """Cancel a running broadcast task and clear the handle.

        Called by ``start()`` to make restart safe: without the cancel a still
        running loop would keep producing after its task handle is overwritten.
        The loop breaks on CancelledError, so no exception is left unretrieved.
        """
        task = self._task
        if task and not task.done():
            task.cancel()
        self._task = None

    async def _broadcast_loop(
        self,
        producer: Callable[[], Awaitable[T]],
        logger: Any | None = None,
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

    async def _notify_callbacks(
        self,
        payload: T,
        logger: Any | None = None,
    ) -> None:
        async_callbacks: list[asyncio.Task[Any]] = []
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
