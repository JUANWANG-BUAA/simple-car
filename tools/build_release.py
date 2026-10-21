"""Bundle committed source and the built console into a simulation delivery zip."""

from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    """Package only committed files and explicit frontend output, never local secrets."""
    static = ROOT / 'web_backend/app/static'
    if not (static / 'index.html').is_file():
        raise RuntimeError('Build the frontend before packaging: npm run build')
    subprocess.run(['git', 'diff', '--exit-code', 'HEAD', '--', 'web_frontend'], cwd=ROOT, check=True)
    untracked = subprocess.check_output(
        ['git', 'ls-files', '--others', '--exclude-standard', '--', 'web_frontend'], cwd=ROOT, text=True,
    ).strip()
    if untracked:
        raise RuntimeError('Commit frontend inputs before packaging; untracked files were found.')
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    source = subprocess.check_output(['git', 'archive', '--format=tar', revision], cwd=ROOT)
    artifacts = ROOT / 'artifacts'
    artifacts.mkdir(exist_ok=True)
    destination = artifacts / f'simplecar-simulation-{revision[:12]}.zip'
    manifest: dict[str, object] = {
        'revision': revision,
        'mode': 'simulation',
        'python': '3.10+ (3.12/3.13 recommended)',
        'node': '22.12+ or 24 LTS, for rebuilding the frontend',
        'start': 'python tools/bootstrap.py --skip-install',
        'notes': 'Install requirements.txt first. No Python interpreter, wheels, CAN or ROS runtime included.',
    }
    assets: dict[str, str] = {}
    with zipfile.ZipFile(destination, 'w', compression=zipfile.ZIP_DEFLATED) as output:
        with tarfile.open(fileobj=io.BytesIO(source), mode='r:') as archive:
            for member in archive.getmembers():
                if member.isfile():
                    stream = archive.extractfile(member)
                    if stream is not None:
                        output.writestr('simplecar/' + member.name, stream.read())
        for path in sorted(static.rglob('*')):
            if path.is_file():
                relative = path.relative_to(ROOT).as_posix()
                data = path.read_bytes()
                output.writestr('simplecar/' + relative, data)
                assets[relative] = hashlib.sha256(data).hexdigest()
        manifest['assets_sha256'] = assets
        output.writestr('simplecar/RELEASE.json', json.dumps(manifest, indent=2) + '\n')
    checksum = hashlib.sha256(destination.read_bytes()).hexdigest()
    destination.with_suffix('.zip.sha256').write_text(f'{checksum}  {destination.name}\n', encoding='utf-8')
    print(f'Delivery artifact: {destination.relative_to(ROOT)} ({revision})')


if __name__ == '__main__':
    main()
