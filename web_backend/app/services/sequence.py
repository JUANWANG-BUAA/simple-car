"""Sequence execution service extracted from HardwareManager."""

import asyncio
from typing import Any, Callable, Optional

from orchestrator import Orchestrator


class SequenceService:
    """Coordinate orchestrator lifecycle and sequence execution state."""

    def __init__(self) -> None:
        self._orchestrator: Optional[Orchestrator] = None
        self._running = False
        self._logger = None

    def set_logger(self, logger: Any) -> None:
        self._logger = logger

    def is_running(self) -> bool:
        return self._running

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
        if self._orchestrator and self._running:
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(None, self._orchestrator.stop)
        self._running = False
