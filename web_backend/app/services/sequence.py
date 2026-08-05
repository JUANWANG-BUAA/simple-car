"""Sequence execution service extracted from HardwareManager."""

from __future__ import annotations

import asyncio
from typing import Any, Callable

from orchestrator import Orchestrator


class SequenceService:
    """Coordinate orchestrator lifecycle and sequence execution state."""

    def __init__(self) -> None:
        self._orchestrator: Orchestrator | None = None
        self._running: bool = False
        self._stop_requested: bool = False
        self._task: asyncio.Task[Any] | None = None
        self._current_file: str | None = None
        self._start_lock: asyncio.Lock = asyncio.Lock()
        self._stop_timeout: float = 5.0
        self._logger: Any | None = None

    def set_logger(self, logger: Any | None) -> None:
        self._logger = logger

    def is_running(self) -> bool:
        return self._running or (self._task is not None and not self._task.done())

    def current_file(self) -> str | None:
        return self._current_file

    async def _notify_status(
        self,
        status_callback: Callable[[dict[str, Any]], Any] | None,
        payload: dict[str, Any],
    ) -> None:
        if not status_callback:
            return

        try:
            if asyncio.iscoroutinefunction(status_callback):
                await status_callback(payload)
                return

            result = status_callback(payload)
            if asyncio.iscoroutine(result):
                await result
        except Exception as exc:
            if self._logger:
                self._logger.error(f"Sequence status callback failed: {exc}")

    async def start_background(
        self,
        sequence_file: str,
        auto_enable: bool = True,
        status_callback: Callable[[dict[str, Any]], Any] | None = None,
    ) -> bool:
        async with self._start_lock:
            if self._task and not self._task.done():
                return False

            # Preflight validation so invalid sequences fail at command entry.
            Orchestrator(sequence_file)
            self._current_file = sequence_file

            # stop() 可能在拿到本锁之前已执行：记录其停止意愿并传给任务，
            # 否则下面无条件清空标志会把"先 stop 后 run"的停止请求吞掉
            stop_pending = self._stop_requested
            self._running = True
            self._stop_requested = False

            self._task = asyncio.create_task(
                self.run(
                    sequence_file,
                    auto_enable,
                    status_callback,
                    started=True,
                    stop_pending=stop_pending,
                )
            )
            self._task.add_done_callback(self._on_task_done)
            return True

    def _on_task_done(self, task: asyncio.Task[Any]) -> None:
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
        status_callback: Callable[[dict[str, Any]], Any] | None = None,
        started: bool = False,
        stop_pending: bool = False,
    ) -> None:
        if not started:
            if self._running:
                raise RuntimeError("Sequence already running")
            self._running = True
            self._stop_requested = False
        self._current_file = sequence_file

        try:
            # stop() 可能先于任务首次调度执行：此时编排器尚未创建，
            # 消费停止标志并立即退出，避免干等超时后序列仍继续跑完。
            # stop_pending 覆盖 start_background 锁竞争窗口（stop 先于 run 到达）
            if self._stop_requested or stop_pending:
                await self._notify_status(
                    status_callback,
                    {
                        "status": "stopped",
                        "message": "Sequence stopped",
                        "running": False,
                        "file": sequence_file,
                    },
                )
                return

            if self._orchestrator is None:
                self._orchestrator = Orchestrator(sequence_file)
            else:
                self._orchestrator.load(sequence_file)

            await self._notify_status(
                status_callback,
                {
                    "status": "running",
                    "running": True,
                    "file": sequence_file,
                },
            )

            if auto_enable:
                hardware_ready = self._orchestrator.start()
                if not hardware_ready and self._logger:
                    self._logger.warning(
                        "Hardware not fully enabled, sequence may not run properly"
                    )

            loop = asyncio.get_running_loop()
            result = await loop.run_in_executor(None, self._orchestrator.run)

            final_status = result.get("status", "completed")
            await self._notify_status(
                status_callback,
                {
                    "status": final_status,
                    "message": result.get("message", ""),
                    "running": False,
                    "file": sequence_file,
                },
            )

        except Exception as e:
            await self._notify_status(
                status_callback,
                {
                    "status": "error",
                    "error": str(e),
                    "running": False,
                    "file": sequence_file,
                },
            )
            raise
        finally:
            self._running = False
            self._current_file = None

    async def stop(self) -> None:
        loop = asyncio.get_running_loop()
        # 记录停止请求：即使 run() 尚未首次调度，启动阶段也会消费该标志立即退出
        self._stop_requested = True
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
