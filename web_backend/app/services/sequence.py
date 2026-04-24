"""Sequence execution service extracted from HardwareManager."""

import asyncio
from typing import Any, Callable, Optional

from orchestrator import Orchestrator


class SequenceService:
    """Coordinate orchestrator lifecycle and sequence execution state."""

    def __init__(self) -> None:
        self._orchestrator: Optional[Orchestrator] = None
        self._running = False
        self._task: Optional[asyncio.Task] = None
        self._start_lock = asyncio.Lock()
        self._stop_timeout = 5.0
        self._logger = None

    def set_logger(self, logger: Any) -> None:
        self._logger = logger

    def is_running(self) -> bool:
        return self._running

    async def start_background(
        self,
        sequence_file: str,
        auto_enable: bool = True,
        status_callback: Optional[Callable] = None,
    ) -> bool:
        async with self._start_lock:
            if self._task and not self._task.done():
                return False

            # Preflight validation so invalid sequences fail at command entry.
            Orchestrator(sequence_file)

            self._task = asyncio.create_task(
                self.run(sequence_file, auto_enable, status_callback)
            )
            self._task.add_done_callback(self._on_task_done)
            return True

    def _on_task_done(self, task: asyncio.Task) -> None:
        if self._task is task:
            self._task = None
        try:
            task.result()
        except asyncio.CancelledError:
            pass
        except Exception as exc:
            if self._logger:
                self._logger.error(f"Sequence task failed: {exc}")

    async def run(
        self,
        sequence_file: str,
        auto_enable: bool = True,
        status_callback: Optional[Callable] = None,
    ) -> None:
        if self._running:
            raise RuntimeError("Sequence already running")

        self._running = True

        try:
            if self._orchestrator is None:
                self._orchestrator = Orchestrator(sequence_file)
            else:
                self._orchestrator.load(sequence_file)

            if auto_enable:
                hardware_ready = self._orchestrator.start()
                if not hardware_ready and self._logger:
                    self._logger.warning(
                        "Hardware not fully enabled, sequence may not run properly"
                    )

            loop = asyncio.get_running_loop()
            result = await loop.run_in_executor(None, self._orchestrator.run)

            if status_callback:
                final_status = result.get("status", "completed")
                payload = {
                    "status": final_status,
                    "message": result.get("message", ""),
                }
                if asyncio.iscoroutinefunction(status_callback):
                    await status_callback(payload)
                else:
                    status_callback(payload)

        except Exception as e:
            if status_callback:
                payload = {"status": "error", "error": str(e)}
                if asyncio.iscoroutinefunction(status_callback):
                    await status_callback(payload)
                else:
                    status_callback(payload)
            raise
        finally:
            self._running = False

    async def stop(self) -> None:
        loop = asyncio.get_running_loop()
        if self._orchestrator and self._running:
            await loop.run_in_executor(None, self._orchestrator.stop)

        task = self._task
        if task and not task.done():
            try:
                await asyncio.wait_for(asyncio.shield(task), timeout=self._stop_timeout)
            except asyncio.TimeoutError as exc:
                if self._logger:
                    self._logger.error(
                        f"Sequence stop timed out after {self._stop_timeout:.1f}s"
                    )
                raise TimeoutError(
                    f"Sequence stop timed out after {self._stop_timeout:.1f}s"
                ) from exc
            return

        # Fallback path for direct run() callers without start_background().
        if self._running:
            deadline = loop.time() + self._stop_timeout
            while self._running and loop.time() < deadline:
                await asyncio.sleep(0.05)
            if self._running:
                if self._logger:
                    self._logger.error(
                        f"Sequence stop timed out after {self._stop_timeout:.1f}s"
                    )
                raise TimeoutError(
                    f"Sequence stop timed out after {self._stop_timeout:.1f}s"
                )
