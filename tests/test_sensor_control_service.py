"""Tests for SensorControlService — covers all 10 command methods."""

import asyncio
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web_backend.app.services.sensor_control import SensorControlService  # noqa: E402


class _FakeSensorService:
    """Simulates the real sensor service for testing command dispatch."""

    def start(self):
        return True

    def stop(self):
        return True

    def record(self):
        return True

    def stop_record(self):
        return True

    def replay(self, bag_file=None, loop=False):
        return True

    def stop_replay(self):
        return True

    def kill_all(self):
        return True

    def status(self):
        return _FakeState()

    def get_recording_folders(self):
        return [{"name": "20260430_test"}]

    def get_folder_contents(self, folder_name):
        return {"folder": folder_name, "contents": []}


class _FakeState:
    def to_dict(self):
        return {"mode": "simulation", "nodes": {}}


@pytest.fixture
def fake_sensor():
    return _FakeSensorService()


@pytest.fixture
def exec_async():
    async def _exec(fn, *args, **kwargs):
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, fn, *args)
    return _exec


@pytest.fixture
def service(fake_sensor, exec_async):
    return SensorControlService(exec_async, lambda: fake_sensor)


@pytest.fixture
def service_no_sensor(exec_async):
    return SensorControlService(exec_async, lambda: None)


@pytest.mark.asyncio
async def test_start(service):
    result = await service.start()
    assert result is True


@pytest.mark.asyncio
async def test_slow_sensor_lifecycle_commands_use_long_timeout(fake_sensor):
    calls = []

    async def exec_with_timeout(fn, *args, **kwargs):
        calls.append((fn.__name__, kwargs.get("timeout"), kwargs.get("op_name")))
        return fn(*args)

    service = SensorControlService(
        exec_with_timeout,
        lambda: fake_sensor,
        command_timeout=42.0,
    )

    assert await service.start() is True
    assert await service.stop() is True
    assert await service.kill_all() is True

    assert calls == [
        ("start", 42.0, "sensor.start"),
        ("stop", 42.0, "sensor.stop"),
        ("kill_all", 42.0, "sensor.kill_all"),
    ]


@pytest.mark.asyncio
async def test_sensor_status_uses_short_timeout(fake_sensor):
    calls = []

    async def exec_with_timeout(fn, *args, **kwargs):
        calls.append((kwargs.get("timeout"), kwargs.get("op_name")))
        return fn()

    service = SensorControlService(
        exec_with_timeout,
        lambda: fake_sensor,
        status_timeout=3.0,
    )

    assert await service.status() == {"mode": "simulation", "nodes": {}}
    assert calls == [(3.0, "sensor.status")]


@pytest.mark.asyncio
async def test_stop(service):
    result = await service.stop()
    assert result is True


@pytest.mark.asyncio
async def test_record(service):
    result = await service.record()
    assert result is True


@pytest.mark.asyncio
async def test_stop_record(service):
    result = await service.stop_record()
    assert result is True


@pytest.mark.asyncio
async def test_replay(service):
    result = await service.replay(bag_file="test.bag", loop=False)
    assert result is True


@pytest.mark.asyncio
async def test_replay_defaults(service):
    result = await service.replay()
    assert result is True


@pytest.mark.asyncio
async def test_stop_replay(service):
    result = await service.stop_replay()
    assert result is True


@pytest.mark.asyncio
async def test_kill_all(service):
    result = await service.kill_all()
    assert result is True


@pytest.mark.asyncio
async def test_status(service):
    result = await service.status()
    assert result["mode"] == "simulation"


@pytest.mark.asyncio
async def test_get_recording_folders(service):
    result = await service.get_recording_folders()
    assert len(result) == 1
    assert result[0]["name"] == "20260430_test"


@pytest.mark.asyncio
async def test_get_folder_contents(service):
    result = await service.get_folder_contents("test")
    assert result["folder"] == "test"


# --- Null sensor service tests (sensor manager not initialized) ---


@pytest.mark.asyncio
async def test_start_no_sensor(service_no_sensor):
    result = await service_no_sensor.start()
    assert result is False


@pytest.mark.asyncio
async def test_stop_no_sensor(service_no_sensor):
    result = await service_no_sensor.stop()
    assert result is False


@pytest.mark.asyncio
async def test_record_no_sensor(service_no_sensor):
    result = await service_no_sensor.record()
    assert result is False


@pytest.mark.asyncio
async def test_stop_record_no_sensor(service_no_sensor):
    result = await service_no_sensor.stop_record()
    assert result is False


@pytest.mark.asyncio
async def test_replay_no_sensor(service_no_sensor):
    result = await service_no_sensor.replay()
    assert result is False


@pytest.mark.asyncio
async def test_stop_replay_no_sensor(service_no_sensor):
    result = await service_no_sensor.stop_replay()
    assert result is False


@pytest.mark.asyncio
async def test_kill_all_no_sensor(service_no_sensor):
    result = await service_no_sensor.kill_all()
    assert result is False


@pytest.mark.asyncio
async def test_status_no_sensor(service_no_sensor):
    result = await service_no_sensor.status()
    assert "error" in result


@pytest.mark.asyncio
async def test_get_recording_folders_no_sensor(service_no_sensor):
    result = await service_no_sensor.get_recording_folders()
    assert result == []


@pytest.mark.asyncio
async def test_get_folder_contents_no_sensor(service_no_sensor):
    result = await service_no_sensor.get_folder_contents("test")
    assert result is None


@pytest.mark.asyncio
async def test_replay_with_all_params(service):
    result = await service.replay(bag_file="test.bag", loop=True)
    assert result is True


@pytest.mark.asyncio
async def test_stop_record_with_params(service):
    result = await service.stop_record()
    assert result is True
