"""Exercise a real simulation server over HTTP and both WebSocket channels."""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
import secrets
import signal
import socket
import subprocess
import sys
import tempfile
import time
from typing import Any
import urllib.error
import urllib.request

from websockets.asyncio.client import connect

ROOT = Path(__file__).resolve().parents[1]


async def receive_type(ws: Any, message_type: str) -> dict[str, Any]:
    """Ignore periodic broadcasts while waiting for a specific reply."""
    deadline = time.monotonic() + 10
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError(f'No reply for {message_type}')
        message = json.loads(await asyncio.wait_for(ws.recv(), remaining))
        if message.get('type') == message_type:
            return message['data']
        if message.get('type') == 'error':
            raise RuntimeError(f'Command failed: {message}')


async def check_channels(port: int, token: str) -> None:
    """Verify commands, ownership, heartbeat, logs, and sensor simulation."""
    uri = f'ws://127.0.0.1:{port}'
    async with connect(uri + '/ws') as ws:
        await receive_type(ws, 'auth.required')
        await ws.send(json.dumps({'type': 'auth', 'data': {'token': token}}))
        assert (await receive_type(ws, 'auth.result'))['success']
        await ws.send(json.dumps({'type': 'get_state', 'data': {}}))
        state = await receive_type(ws, 'state')
        assert state['hardware_mode']['mode'] == 'simulation'
        async with connect(uri + f'/ws/logs?token={token}&history_limit=5') as logs:
            assert isinstance(await asyncio.wait_for(logs.recv(), 5), str)
        await ws.send(json.dumps({'type': 'sensor.start', 'data': {}}))
        assert (await receive_type(ws, 'sensor.start.result'))['success']
        await ws.send(json.dumps({'type': 'sensor.status', 'data': {}}))
        sensor = await receive_type(ws, 'sensor.status')
        assert sensor['mode'] == 'simulation'
        await ws.send(json.dumps({'type': 'sensor.stop', 'data': {}}))
        assert (await receive_type(ws, 'sensor.stop.result'))['success']
        await ws.send(json.dumps({'type': 'chassis.move', 'data': {'direction': 'forward', 'speed': 0.1}}))
        assert (await receive_type(ws, 'chassis.move.result'))['success']
        await ws.send(json.dumps({'type': 'chassis.heartbeat', 'data': {}}))
        assert (await receive_type(ws, 'chassis.heartbeat.result'))['refreshed']
        # 观察连接不能为手动控制者续租。
        async with connect(uri + f'/ws?token={token}') as observer:
            await receive_type(observer, 'status')
            await observer.send(json.dumps({'type': 'chassis.heartbeat', 'data': {}}))
            assert not (await receive_type(observer, 'chassis.heartbeat.result'))['refreshed']
        await ws.send(json.dumps({'type': 'chassis.stop', 'data': {}}))
        assert (await receive_type(ws, 'chassis.stop.result'))['success']


def main() -> None:
    """Start an isolated server and always stop the child process."""
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    token = secrets.token_urlsafe(24)
    env = os.environ.copy()
    env.update({
        'SIMPLECAR_HARDWARE_MODE': 'simulation',
        'SIMPLECAR_SENSOR_PROFILE': 'dummy',
        'SIMPLECAR_RECORD_BRIDGE_ENABLED': '0',
        'SIMPLECAR_AUTH_TOKEN': token,
        'PYTHONUTF8': '1',
    })
    with tempfile.TemporaryDirectory(prefix='simplecar-smoke-') as directory:
        env['SIMPLECAR_SENSOR_BAG_PATH'] = directory
        log_path = Path(directory) / 'server.log'
        with log_path.open('w', encoding='utf-8') as log:
            process = subprocess.Popen(
                [sys.executable, str(ROOT / 'main.py'), '--host', '127.0.0.1', '--port', str(port)],
                cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == 'nt' else 0,
            )
            try:
                base_url = f'http://127.0.0.1:{port}'
                deadline = time.monotonic() + 45
                while True:
                    if process.poll() is not None:
                        raise RuntimeError('Server exited during startup')
                    try:
                        with urllib.request.urlopen(base_url + '/api/auth/status', timeout=1) as response:
                            assert json.load(response)['required']
                        break
                    except (OSError, urllib.error.URLError):
                        if time.monotonic() >= deadline:
                            raise TimeoutError('Server startup timed out')
                        time.sleep(0.2)
                try:
                    urllib.request.urlopen(base_url + '/api/state', timeout=5)
                except urllib.error.HTTPError as error:
                    assert error.code == 401
                else:
                    raise AssertionError('HTTP state must require authentication')
                with urllib.request.urlopen(base_url + '/', timeout=5) as response:
                    assert '<html' in response.read().decode().lower()
                request = urllib.request.Request(base_url + '/api/state', headers={'Authorization': f'Bearer {token}'})
                with urllib.request.urlopen(request, timeout=5) as response:
                    assert json.load(response)['hardware_mode']['mode'] == 'simulation'
                asyncio.run(check_channels(port, token))
                print('Simulation smoke passed: SPA, HTTP auth, state, commands, heartbeat ownership, sensors, logs.')
            except BaseException:
                # 只输出脱敏日志，绝不把本轮临时凭据写入 CI 输出。
                print(log_path.read_text(encoding='utf-8', errors='replace').replace(token, '***'), file=sys.stderr)
                raise
            finally:
                if process.poll() is None:
                    process.send_signal(signal.CTRL_BREAK_EVENT if os.name == 'nt' else signal.SIGINT)
                    try:
                        process.wait(timeout=15)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=5)


if __name__ == '__main__':
    main()
