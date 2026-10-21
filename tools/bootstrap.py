"""Prepare and run the local simulation with the standard Python library."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parents[1]


def run(command: list[str], *, cwd: Path = ROOT) -> None:
    """Run a preparation command and preserve its failure exit status."""
    subprocess.run(command, cwd=cwd, check=True)


def fingerprint(paths: list[Path]) -> str:
    """Hash file contents to rebuild only when inputs change."""
    digest = hashlib.sha256()
    for path in sorted(paths):
        digest.update(str(path.relative_to(ROOT)).encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def prepare(*, skip_install: bool, dev: bool, reinstall: bool) -> Path:
    """Install dependencies in a project-local venv and build the frontend."""
    if sys.version_info < (3, 10):
        raise RuntimeError("Python 3.10+ is required; Python 3.12 or 3.13 is recommended.")
    venv = ROOT / '.venv'
    python = venv / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    if skip_install:
        if not python.is_file():
            python = Path(sys.executable)
        run([str(python), '-c', 'import fastapi, uvicorn, can, numpy, psutil'])
        if not (ROOT / 'web_backend/app/static/index.html').is_file():
            raise RuntimeError("Frontend missing: run the launcher once without --skip-install.")
        return python

    npm = shutil.which('npm.cmd' if os.name == 'nt' else 'npm')
    node = shutil.which('node')
    if not npm or not node:
        raise RuntimeError("Install Node.js 22.12+ (22 or 24 LTS), then reopen the terminal.")
    version = subprocess.check_output([node, '--version'], text=True).strip().lstrip('v')
    major, minor, *_ = map(int, version.split('.'))
    if not (major == 22 and minor >= 12 or major >= 24):
        raise RuntimeError(f"Node {version} is unsupported. Use Node.js 22.12+ or 24 LTS.")
    created = not python.is_file()
    if created:
        run([sys.executable, '-m', 'venv', str(venv)])
    stamp = venv / 'simplecar-setup.json'
    try:
        previous = json.loads(stamp.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        previous = {}
    requirements = [ROOT / 'requirements.txt']
    if dev:
        requirements.append(ROOT / 'requirements-dev.txt')
    python_key = fingerprint(requirements)
    if reinstall or created or previous.get('python') != python_key:
        run([str(python), '-m', 'pip', 'install', '--upgrade', 'pip'])
        args = [str(python), '-m', 'pip', 'install']
        for path in requirements:
            args.extend(['-r', str(path)])
        run(args)
    frontend = ROOT / 'web_frontend'
    npm_key = fingerprint([frontend / 'package.json', frontend / 'package-lock.json'])
    install_frontend = reinstall or previous.get('npm') != npm_key or not (frontend / 'node_modules').is_dir()
    if install_frontend:
        run([npm, 'ci'], cwd=frontend)
    sources = [p for p in (frontend / 'src').rglob('*') if p.is_file()]
    sources.extend([frontend / 'index.html', frontend / 'vite.config.ts'])
    sources.extend(frontend.glob('tsconfig*.json'))
    sources.extend(p for p in (frontend / 'public').rglob('*') if p.is_file())
    build_key = fingerprint(sources)
    if install_frontend or previous.get('build') != build_key or not (ROOT / 'web_backend/app/static/index.html').is_file():
        run([npm, 'run', 'build'], cwd=frontend)
    stamp.write_text(json.dumps({'python': python_key, 'npm': npm_key, 'build': build_key}), encoding='utf-8')
    return python


def open_when_ready(url: str) -> None:
    """Open the console only after its HTML endpoint is ready."""
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1) as response:
                if response.status == 200:
                    webbrowser.open(url)
                    return
        except (OSError, urllib.error.URLError):
            time.sleep(0.3)


def main() -> int:
    """Run a repeatable single-process demo without CAN, ROS, or shell activation."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--setup-only', action='store_true')
    parser.add_argument('--skip-install', action='store_true')
    parser.add_argument('--reinstall', action='store_true')
    parser.add_argument('--dev', action='store_true', help='Also install test and quality tools.')
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--port', type=int, default=8000)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error('--port must be between 1 and 65535')
    python = prepare(skip_install=args.skip_install, dev=args.dev, reinstall=args.reinstall)
    if args.setup_only:
        print('SimpleCar setup complete.', flush=True)
        return 0
    with socket.socket() as probe:
        try:
            probe.bind(('127.0.0.1', args.port))
        except OSError as exc:
            raise RuntimeError(f'Port {args.port} is busy. Close the old server or use --port 8001.') from exc
    env = os.environ.copy()
    env.update({
        'SIMPLECAR_HARDWARE_MODE': 'simulation',
        'SIMPLECAR_SENSOR_PROFILE': 'dummy',
        'SIMPLECAR_RECORD_BRIDGE_ENABLED': '0',
        'SIMPLECAR_SENSOR_BAG_PATH': str(ROOT / 'recordings'),
        'PYTHONUTF8': '1',
    })
    url = f'http://127.0.0.1:{args.port}'
    print(f'Simulation: {url} | Ctrl+C to stop. Existing auth token is preserved.', flush=True)
    if not args.no_browser:
        threading.Thread(target=open_when_ready, args=(url,), daemon=True).start()
    return subprocess.call(
        [str(python), str(ROOT / 'main.py'), '--host', '127.0.0.1', '--port', str(args.port)],
        cwd=ROOT, env=env,
    )


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(130)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f'Setup failed: {error}', file=sys.stderr)
        print('See docs/WINDOWS_QUICKSTART.md for recovery steps.', file=sys.stderr)
        raise SystemExit(1)
