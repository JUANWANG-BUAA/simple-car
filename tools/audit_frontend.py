"""Audit npm dependencies and allow only explicitly documented temporary advisories."""

from __future__ import annotations

from datetime import date
import json
import os
from pathlib import Path
import shutil
import subprocess
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = 'https://registry.npmjs.org'


def main() -> None:
    """Fail for runtime vulnerabilities, new high findings, or expired exceptions."""
    npm = shutil.which('npm.cmd' if os.name == 'nt' else 'npm')
    if npm is None:
        raise RuntimeError('npm not found')
    frontend = ROOT / 'web_frontend'
    subprocess.run([npm, 'audit', '--omit=dev', '--audit-level=high', f'--registry={REGISTRY}'], cwd=frontend, check=True)
    result = subprocess.run(
        [npm, 'audit', '--json', f'--registry={REGISTRY}'], cwd=frontend, capture_output=True, text=True, check=False,
    )
    report = json.loads(result.stdout)
    reports = ROOT / 'reports'
    reports.mkdir(exist_ok=True)
    (reports / 'npm-audit.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    if 'error' in report or result.returncode not in (0, 1) or 'vulnerabilities' not in report:
        raise RuntimeError(f'Unable to audit dependencies: {report.get("error", result.stderr)}')
    exceptions = json.loads((ROOT / '.security/npm-exceptions.json').read_text(encoding='utf-8'))
    allowed = {entry['advisory']: entry for entry in exceptions}
    vulnerabilities = report['vulnerabilities']

    def advisories(name: str, visited: set[str]) -> list[dict[str, Any]]:
        if name in visited:
            return []
        visited.add(name)
        found: list[dict[str, Any]] = []
        for item in vulnerabilities.get(name, {}).get('via', []):
            if isinstance(item, dict):
                found.append(item)
            else:
                found.extend(advisories(item, visited))
        return found

    rejected: set[str] = set()
    accepted: set[str] = set()
    for name, item in vulnerabilities.items():
        if item['severity'] not in ('high', 'critical'):
            continue
        leaves = advisories(name, set())
        if not leaves:
            rejected.add(f'{name}: could not resolve advisory chain')
        for advisory in leaves:
            if advisory.get('severity') not in ('high', 'critical'):
                continue
            url = advisory['url']
            exception = allowed.get(url)
            if exception and date.today() <= date.fromisoformat(exception['expires']):
                accepted.add(f'{url} (expires {exception["expires"]})')
            else:
                rejected.add(url)
    for message in sorted(accepted):
        print('Temporary development-only exception: ' + message)
    if rejected:
        raise RuntimeError('Dependency audit failed: ' + ', '.join(sorted(rejected)))
    print('Dependency audit passed: runtime clean, no unaccepted high/critical advisories.')


if __name__ == '__main__':
    main()
