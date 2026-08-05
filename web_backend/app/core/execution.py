"""Async execution helpers for running blocking hardware calls off the event loop.

One AsyncExecutor parametrizes one hardware path (motion or sensor): which
async lock serializes operations, whether a threading lock additionally
serializes the blocking calls themselves, and where timeout/failure logs go.
"""
from __future__ import annotations

import asyncio
import threading
from typing import Any, Callable


def get_loop_bound_lock(holder: Any, attr: str) -> asyncio.Lock:
    """Return an asyncio.Lock bound to the running loop, lazily stored on holder.

    The lock is recreated when missing or created on a different event loop,
    since asyncio locks cannot migrate across loops.
    """
    loop = asyncio.get_running_loop()
    lock = getattr(holder, attr, None)
    if lock is None or getattr(holder, f"{attr}_loop", None) is not loop:
        lock = asyncio.Lock()
        setattr(holder, attr, lock)
        setattr(holder, f"{attr}_loop", loop)
    return lock


class AsyncExecutor:
    """Execute blocking callables in the default thread pool with timeout protection."""

    def __init__(
        self,
        *,
        lock_getter: Callable[[], asyncio.Lock],
        logger_getter: Callable[[], Any | None],
        timeout_getter: Callable[[], float],
        lock_acquire_timeout_getter: Callable[[], float],
        serialize: bool,
        serial_lock_getter: Callable[[], threading.Lock] | None = None,
    ) -> None:
        self._lock_getter = lock_getter
        self._logger_getter = logger_getter
        self._timeout_getter = timeout_getter
        self._lock_acquire_timeout_getter = lock_acquire_timeout_getter
        self._serialize = serialize
        self._serial_lock_getter = serial_lock_getter

    def _log_error(self, message: str) -> None:
        logger = self._logger_getter()
        if logger:
            logger.module("hardware").error(message)

    async def _acquire_lock(self, lock: asyncio.Lock, op_name: str) -> None:
        """Acquire an async lock with a bounded wait to prevent dead-wait."""
        acquire_timeout = self._lock_acquire_timeout_getter()
        try:
            await asyncio.wait_for(lock.acquire(), timeout=acquire_timeout)
        except asyncio.TimeoutError as exc:
            self._log_error(
                f"{op_name} lock acquire timed out after {acquire_timeout:.1f}s"
            )
            raise TimeoutError(
                f"{op_name} lock acquire timed out after {acquire_timeout:.1f}s"
            ) from exc

    async def run_blocking(
        self,
        func: Callable[..., Any],
        *args: Any,
        timeout: float | None = None,
        op_name: str | None = None,
        serialize: bool | None = None,
        **kwargs: Any,
    ) -> Any:
        """Run a blocking operation in the thread pool with a unified timeout."""
        loop = asyncio.get_running_loop()
        op_name = op_name or getattr(func, "__name__", "blocking_operation")
        timeout = self._timeout_getter() if timeout is None else timeout
        if serialize is None:
            serialize = self._serialize
        if serialize and self._serial_lock_getter is not None:
            serial_lock = self._serial_lock_getter()

            def _call() -> Any:
                with serial_lock:
                    return func(*args, **kwargs)
        else:
            def _call() -> Any:
                return func(*args, **kwargs)

        future = loop.run_in_executor(None, _call)
        try:
            return await asyncio.wait_for(
                asyncio.shield(future),
                timeout=timeout,
            )
        except asyncio.TimeoutError as exc:
            self._log_error(f"{op_name} timed out after {timeout:.1f}s")

            def _log_late_result(done_future: asyncio.Future[Any]) -> None:
                logger = self._logger_getter()
                if not logger:
                    return
                try:
                    done_future.result()
                    logger.module("hardware").warning(
                        f"{op_name} completed after timeout"
                    )
                except asyncio.CancelledError:
                    logger.module("hardware").warning(
                        f"{op_name} was cancelled after timeout before it started"
                    )
                except Exception as late_exc:
                    logger.module("hardware").error(
                        f"{op_name} failed after timeout: "
                        f"{type(late_exc).__name__}: {late_exc}"
                    )

            future.add_done_callback(_log_late_result)
            raise TimeoutError(f"{op_name} timed out after {timeout:.1f}s") from exc
        except Exception as exc:
            self._log_error(f"{op_name} failed: {type(exc).__name__}: {exc}")
            raise

    async def run(
        self,
        func: Callable[..., Any],
        *args: Any,
        timeout: float | None = None,
        use_lock: bool = True,
        op_name: str | None = None,
        serialize: bool | None = None,
        **kwargs: Any,
    ) -> Any:
        """Run under the path's async lock unless use_lock=False."""
        if use_lock:
            op_name = str(op_name or getattr(func, "__name__", "blocking_operation"))
            lock = self._lock_getter()
            await self._acquire_lock(lock, op_name)
            try:
                return await self.run_blocking(
                    func,
                    *args,
                    timeout=timeout,
                    op_name=op_name,
                    serialize=serialize,
                    **kwargs,
                )
            finally:
                lock.release()
        return await self.run_blocking(
            func,
            *args,
            timeout=timeout,
            op_name=op_name,
            serialize=serialize,
            **kwargs,
        )
