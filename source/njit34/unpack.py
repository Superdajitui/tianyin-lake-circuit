"""Reconstruct NJIT-34.glb from the cached base and the Zhicheng update."""
import gzip
import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / 'assets/campus-v34'


def verify(data, size, digest):
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Model data failed checksum or length check')


def assemble():
    base = ROOT / 'assets/campus-v33'
    m = json.loads((base / 'manifest.json').read_text())
    update = json.loads((FOLDER / 'manifest.json').read_text())
    if update['version'] != 34 or update['baseSHA256'] != m['sha256']:
        raise ValueError('Incorrect base model')
    payload = bytearray()
    for i, (name, n) in enumerate(m['parts']):
        if name != f'part-{i:02}.bin':
            raise ValueError('Unexpected campus part')
        part = (base / name).read_bytes()
        verify(part, n, m['partSHA256'][i])
        payload.extend(part)
    result = bytearray(gzip.decompress(payload))
    verify(result, m['unpackedBytes'], m['sha256'])
    patch = (FOLDER / 'zhicheng.bin').read_bytes()
    verify(patch, update['patchBytes'], update['patchSHA256'])
    edits = gzip.decompress(patch)
    if len(edits) != update['editBytes']:
        raise ValueError('Truncated updates')
    pos = end = 0
    while pos < len(edits):
        start, n = struct.unpack_from('<II', edits, pos)
        pos += 8
        if start < end or n == 0 or start + n > len(result) or pos + n > len(edits):
            raise ValueError('Invalid update range')
        end = start + n
        result[start:end] = edits[pos:pos+n]
        pos += n
    verify(result, update['unpackedBytes'], update['sha256'])
    return result


if __name__ == '__main__':
    data = assemble()
    out = ROOT / 'NJIT-34.glb'
    if out.exists() and out.read_bytes() != data:
        raise FileExistsError('Keep a copy of the modified GLB first')
    if not out.exists():
        out.write_bytes(data)
    print(out.name, len(data), hashlib.sha256(data).hexdigest())
