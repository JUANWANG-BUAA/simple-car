"""Sensor control service extracted from HardwareManager."""

from typing import Callable, Optional


class SensorControlService:
    """Wrap sensor-service commands behind the shared async executor."""

    def __init__(self, exec_async: Callable, sensor_service_getter: Callable[[], Optional[object]]):
        self._exec_async = exec_async
        self._get_sensor_service = sensor_service_getter

    async def start(self) -> bool:
        sensor_service = self._get_sensor_service()
        if not sensor_service:
            return False
        return await self._exec_async(sensor_service.start)

    async def stop(self) -> bool:
        sensor_service = self._get_sensor_service()
        if not sensor_service:
            return False
        return await self._exec_async(sensor_service.stop)

    async def record(self) -> bool:
        sensor_service = self._get_sensor_service()
        if not sensor_service:
            return False
        return await self._exec_async(sensor_service.record)

    async def stop_record(self) -> bool:
        sensor_service = self._get_sensor_service()
        if not sensor_service:
            return False
        return await self._exec_async(sensor_service.stop_record)

    async def replay(self, bag_file: str = None, loop: bool = False) -> bool:
        sensor_service = self._get_sensor_service()
        if not sensor_service:
            return False
        return await self._exec_async(sensor_service.replay, bag_file, loop)

    async def stop_replay(self) -> bool:
        sensor_service = self._get_sensor_service()
        if not sensor_service:
            return False
        return await self._exec_async(sensor_service.stop_replay)

    async def kill_all(self) -> bool:
        sensor_service = self._get_sensor_service()
        if not sensor_service:
            return False
        return await self._exec_async(sensor_service.kill_all)

    async def status(self) -> dict:
        sensor_service = self._get_sensor_service()
        if not sensor_service:
            return {"error": "Sensor manager not initialized"}

        def _get_status():
            state = sensor_service.status()
            return state.to_dict()

        return await self._exec_async(_get_status)

    async def get_recording_folders(self) -> list:
        sensor_service = self._get_sensor_service()
        if not sensor_service:
            return []
        return await self._exec_async(sensor_service.get_recording_folders)

    async def get_folder_contents(self, folder_name: str) -> Optional[dict]:
        sensor_service = self._get_sensor_service()
        if not sensor_service:
            return None
        return await self._exec_async(sensor_service.get_folder_contents, folder_name)
