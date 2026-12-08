"""Reconstruct the bundled retail CSV archive and verify its SHA-256 digest."""
from pathlib import Path
import hashlib
import json
import os
import tempfile


def file_digest(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def ensure_retail_data(root):
    root = Path(root)
    data_dir = root / 'data'
    metadata = json.loads((data_dir / 'retail_parts_manifest.json').read_text())
    destination = data_dir / metadata['assembled_file']
    if destination.exists():
        if file_digest(destination) != metadata['assembled_sha256']:
            raise ValueError('The existing retail archive does not match the bundled data manifest.')
        return destination
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='wb', dir=data_dir, prefix='retail_assembly_', suffix='.tmp', delete=False) as output:
            temporary = Path(output.name)
            for part in metadata['parts']:
                source = data_dir / part['file']
                if source.stat().st_size != part['bytes'] or file_digest(source) != part['sha256']:
                    raise ValueError('A retail data part failed verification: ' + part['file'])
                with source.open('rb') as handle:
                    for block in iter(lambda: handle.read(1024 * 1024), b''):
                        output.write(block)
        if temporary.stat().st_size != metadata['assembled_bytes'] or file_digest(temporary) != metadata['assembled_sha256']:
            raise ValueError('The assembled retail archive failed verification.')
        os.replace(temporary, destination)
        temporary = None
        return destination
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


if __name__ == '__main__':
    print(ensure_retail_data(Path(__file__).resolve().parents[1]))
