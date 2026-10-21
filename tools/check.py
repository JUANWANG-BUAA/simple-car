"""Run the same quality gates locally, in GitHub Actions, and in Jenkins."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run(command: list[str], *, cwd: Path = ROOT) -> None:
    """Stop immediately when a quality gate fails."""
    print('+ ' + ' '.join(command), flush=True)
    subprocess.run(command, cwd=cwd, check=True)


def main() -> None:
    """Validate only the requested area, or the full deliverable by default."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('area', choices=['python', 'frontend', 'smoke', 'all'], default='all', nargs='?')
    args = parser.parse_args()
    os.environ.update({'SIMPLECAR_HARDWARE_MODE': 'simulation', 'PYTHONUTF8': '1'})
    if args.area in ('python', 'all'):
        reports = ROOT / 'reports'
        reports.mkdir(exist_ok=True)
        (ROOT / '.coverage').unlink(missing_ok=True)
        run([sys.executable, '-m', 'ruff', 'check', '.'])
        run([sys.executable, '-m', 'pyright', '--pythonpath', sys.executable])
        coverage = [f'--cov={name}' for name in (
            'chassis', 'damiao', 'lift', 'sensor', 'web_backend', 'orchestrator', 'log', 'base', 'can_utils'
        )]
        run([sys.executable, '-m', 'pytest', 'tests', '-q', *coverage,
             '--cov-report=term-missing', '--cov-report=xml:reports/coverage.xml',
             '--junitxml=reports/pytest.xml', '--cov-fail-under=95'])
    if args.area in ('frontend', 'all'):
        npm = shutil.which('npm.cmd' if os.name == 'nt' else 'npm')
        if npm is None:
            raise RuntimeError('npm is required. Install Node.js 22.12+ or 24 LTS.')
        for task in ('type-check', 'lint', 'stylelint', 'build', 'quality'):
            run([npm, 'run', task], cwd=ROOT / 'web_frontend')
    if args.area in ('smoke', 'all'):
        run([sys.executable, str(ROOT / 'tools/smoke_simulation.py')])


if __name__ == '__main__':
    main()
