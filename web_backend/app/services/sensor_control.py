"""Sensor control service extracted from HardwareManager."""

from typing import Any, Callable, Optional


class SensorControlService:
    """Wrap sensor-service commands behind the shared async executor."""

    def __init__(self, exec_async: Callable, sensor_service_getter: Callable[[], Optional[object]]):
        self._exec_async = exec_async
        self._get_sensor_service = sensor_service_getter

    async def _call(self, method_name: str, *args, default: Any = False) -> Any:
        """Guard-and-delegate helper shared by all public methods.

        Returns ``default`` when the sensor service isn't available.
        """
        svc = self._get_sensor_service()
        if not svc:
            return default
        return await self._exec_async(getattr(svc, method_name), *args)

    async def start(self) -> bool:
        return await self._call('start')

    async def stop(self) -> bool:
        return await self._call('stop')

    async def record(self) -> bool:
        return await self._call('record')

    async def stop_record(self) -> bool:
        return await self._call('stop_record')

    async def replay(self, bag_file: str = None, loop: bool = False) -> bool:
        return await self._call('replay', bag_file, loop)

    async def stop_replay(self) -> bool:
        return await self._call('stop_replay')

    async def kill_all(self) -> bool:
        return await self._call('kill_all')

    async def status(self) -> dict:
        svc = self._get_sensor_service()
        if not svc:
            return {"error": "Sensor manager not initialized"}

        def _get_status():
            return svc.status().to_dict()

        return await self._exec_async(_get_status)

    async def get_recording_folders(self) -> list:
        return await self._call('get_recording_folders', default=[])

    async def get_folder_contents(self, folder_name: str) -> Optional[dict]:
        return await self._call('get_folder_contents', folder_name, default=None)
