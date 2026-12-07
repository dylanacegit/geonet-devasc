"""Install the CI-built Windows Python 3.14 wheel bundle into the current venv."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys


def main():
    if sys.platform != 'win32' or sys.version_info[:2] != (3, 14) or struct.calcsize('P') != 8:
        raise SystemExit('This bundle requires 64-bit Windows Python 3.14.')
    if sys.prefix == sys.base_prefix:
        raise SystemExit('Use the project virtual environment to avoid modifying global Python.')
    root = Path(sys.argv[1]).resolve()
    manifest = json.loads((root / 'manifest.json').read_text(encoding='utf-8'))
    if manifest['python'] != '3.14' or manifest['platform'] != 'win-amd64':
        raise SystemExit('Incompatible bundle.')
    for relative, digest in manifest['files'].items():
        file = (root / relative).resolve()
        if not file.is_relative_to(root) or hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            raise SystemExit('Bundle checksum validation failed.')
    # Reject unlisted wheels as well as altered files.
    actual = {p.relative_to(root).as_posix() for p in (root / 'wheels').glob('*') if p.is_file()}
    expected = {p for p in manifest['files'] if p.startswith('wheels/')}
    if actual != expected:
        raise SystemExit('Unexpected wheel files in bundle.')
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--no-index', '--find-links', str(root / 'wheels'),
                    '-r', str(root / 'requirements-dev.txt')], check=True)
    print('Installed verified offline bundle from commit', manifest['commit'])


if __name__ == '__main__':
    main()
