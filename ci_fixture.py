"""Read byte-exact releases for offline upgrade and compatibility tests."""
from pathlib import Path
import gzip
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parent / 'ci-fixtures'


def fixture(tag):
    pins = json.loads((ROOT / 'sha256.json').read_text())
    if tag not in pins:
        raise ValueError(f'Unknown Cove fixture {tag}')
    data = gzip.decompress((ROOT / (tag + '.html.gz')).read_bytes())
    if hashlib.sha256(data).hexdigest() != pins[tag]:
        raise ValueError(f'Cove fixture fingerprint mismatch for {tag}')
    return data


if __name__ == '__main__':
    tag, destination = sys.argv[1:]
    Path(destination).write_bytes(fixture(tag))
