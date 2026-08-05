"""Sensor control service extracted from HardwareManager."""

from __future__ import annotations

from typing import Any, Callable


class SensorControlService:
    """Wrap sensor-service commands behind the shared async executor."""

    def __init__(
        self,
        exec_async: Callable[..., Any],
        sensor_service_getter: Callable[[], Any],
        command_timeout: float = 60.0,
        status_timeout: float = 5.0,
    ) -> None:
        self._exec_async = exec_async
        self._get_sensor_service = sensor_service_getter
        self._command_timeout = command_timeout
        self._status_timeout = status_timeout

    async def _call(
        self,
        method_name: str,
        *args: Any,
        default: Any = False,
        timeout: float | None = None,
    ) -> Any:
        """Guard-and-delegate helper shared by all public methods.

        Returns ``default`` when the sensor service isn't available.
        """
        svc = self._get_sensor_service()
        if not svc:
            return default
        return await self._exec_async(
            getattr(svc, method_name),
            *args,
            timeout=timeout,
            op_name=f"sensor.{method_name}",
        )

    async def start(self) -> bool:
        return await self._call("start", timeout=self._command_timeout)

    async def stop(self) -> bool:
        return await self._call("stop", timeout=self._command_timeout)

    async def record(self) -> bool:
        return await self._call("record", timeout=self._command_timeout)

    async def stop_record(self) -> bool:
        return await self._call("stop_record", timeout=self._command_timeout)

    async def replay(self, bag_file: str | None = None, loop: bool = False) -> bool:
        return await self._call(
            "replay", bag_file, loop, timeout=self._command_timeout
        )

    async def stop_replay(self) -> bool:
        return await self._call("stop_replay", timeout=self._command_timeout)

    async def kill_all(self) -> bool:
        return await self._call("kill_all", timeout=self._command_timeout)

    async def status(self) -> dict[str, Any]:
        svc = self._get_sensor_service()
        if not svc:
            return {"error": "Sensor manager not initialized"}

        def _get_status() -> dict[str, Any]:
            return svc.status().to_dict()

        # 状态快照为只读，免锁获取，避免被长命令（如 start）阻塞
        return await self._exec_async(
            _get_status,
            timeout=self._status_timeout,
            use_lock=False,
            op_name="sensor.status",
        )

    async def get_recording_folders(self) -> list[dict[str, Any]]:
        return await self._call("get_recording_folders", default=[])

    async def get_folder_contents(self, folder_name: str) -> dict[str, Any] | None:
        return await self._call("get_folder_contents", folder_name, default=None)
