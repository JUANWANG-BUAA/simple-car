from __future__ import annotations
"""Tests for SensorControlService."""
from typing import Any

import asyncio
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web_backend.app.services.sensor_control import SensorControlService  # noqa: E402


class _FakeSensorService:
    def start(self) -> None:
        return True

    def stop(self) -> None:
        return True

    def record(self) -> Any:
        return True

    def stop_record(self) -> Any:
        return True

    def replay(self, bag_file: str | None=None, loop: bool=False) -> Any:
        return True

    def stop_replay(self) -> Any:
        return True

    def kill_all(self) -> Any:
        return True

    def status(self) -> Any:
        return _FakeState()

    def get_recording_folders(self) -> Any:
        return [{"name": "20260430_test"}]

    def get_folder_contents(self, folder_name: Any) -> Any:
        return {"folder": folder_name, "contents": []}


class _FakeState:
    def to_dict(self) -> Any:
        return {"mode": "simulation", "nodes": {}}


def _make_exec_async() -> Any:
    async def _exec(fn: Any, *args: Any, **kwargs: Any) -> Any:
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, fn, *args)

    return _exec


class SensorControlServiceTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.fake_sensor = _FakeSensorService()
        self.exec_async = _make_exec_async()
        self.service = SensorControlService(self.exec_async, lambda: self.fake_sensor)
        self.service_no_sensor = SensorControlService(self.exec_async, lambda: None)

    async def test_start(self) -> None:
        self.assertTrue(await self.service.start())

    async def test_slow_sensor_lifecycle_commands_use_long_timeout(self) -> None:
        calls = []

        async def exec_with_timeout(fn: Any, *args: Any, **kwargs: Any) -> Any:
            calls.append((fn.__name__, kwargs.get("timeout"), kwargs.get("op_name")))
            return fn(*args)

        service = SensorControlService(
            exec_with_timeout,
            lambda: self.fake_sensor,
            command_timeout=42.0,
        )

        self.assertTrue(await service.start())
        self.assertTrue(await service.stop())
        self.assertTrue(await service.kill_all())
        self.assertEqual(
            calls,
            [
                ("start", 42.0, "sensor.start"),
                ("stop", 42.0, "sensor.stop"),
                ("kill_all", 42.0, "sensor.kill_all"),
            ],
        )

    async def test_sensor_status_uses_short_timeout(self) -> None:
        calls = []

        async def exec_with_timeout(fn: Any, *args: Any, **kwargs: Any) -> Any:
            calls.append((kwargs.get("timeout"), kwargs.get("op_name")))
            return fn()

        service = SensorControlService(
            exec_with_timeout,
            lambda: self.fake_sensor,
            status_timeout=3.0,
        )

        self.assertEqual(await service.status(), {"mode": "simulation", "nodes": {}})
        self.assertEqual(calls, [(3.0, "sensor.status")])

    async def test_stop(self) -> None:
        self.assertTrue(await self.service.stop())

    async def test_record(self) -> None:
        self.assertTrue(await self.service.record())

    async def test_stop_record(self) -> None:
        self.assertTrue(await self.service.stop_record())

    async def test_replay(self) -> None:
        self.assertTrue(await self.service.replay(bag_file="test.bag", loop=False))

    async def test_replay_defaults(self) -> None:
        self.assertTrue(await self.service.replay())

    async def test_stop_replay(self) -> None:
        self.assertTrue(await self.service.stop_replay())

    async def test_kill_all(self) -> None:
        self.assertTrue(await self.service.kill_all())

    async def test_status(self) -> None:
        result = await self.service.status()
        self.assertEqual(result["mode"], "simulation")

    async def test_get_recording_folders(self) -> None:
        result = await self.service.get_recording_folders()
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["name"], "20260430_test")

    async def test_get_folder_contents(self) -> None:
        result = await self.service.get_folder_contents("test")
        self.assertEqual(result["folder"], "test")

    async def test_start_no_sensor(self) -> None:
        self.assertFalse(await self.service_no_sensor.start())

    async def test_stop_no_sensor(self) -> None:
        self.assertFalse(await self.service_no_sensor.stop())

    async def test_record_no_sensor(self) -> None:
        self.assertFalse(await self.service_no_sensor.record())

    async def test_stop_record_no_sensor(self) -> None:
        self.assertFalse(await self.service_no_sensor.stop_record())

    async def test_replay_no_sensor(self) -> None:
        self.assertFalse(await self.service_no_sensor.replay())

    async def test_stop_replay_no_sensor(self) -> None:
        self.assertFalse(await self.service_no_sensor.stop_replay())

    async def test_kill_all_no_sensor(self) -> None:
        self.assertFalse(await self.service_no_sensor.kill_all())

    async def test_status_no_sensor(self) -> None:
        result = await self.service_no_sensor.status()
        self.assertEqual(result, {"error": "Sensor manager not initialized"})

    async def test_get_recording_folders_no_sensor(self) -> None:
        self.assertEqual(await self.service_no_sensor.get_recording_folders(), [])

    async def test_get_folder_contents_no_sensor(self) -> None:
        self.assertIsNone(await self.service_no_sensor.get_folder_contents("test"))

    async def test_replay_with_all_params(self) -> None:
        self.assertTrue(await self.service.replay(bag_file="test.bag", loop=True))

    async def test_stop_record_with_params(self) -> None:
        self.assertTrue(await self.service.stop_record())


if __name__ == "__main__":
    unittest.main()