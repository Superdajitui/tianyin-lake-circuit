"""Rebuild just the five shell finishes of Zhicheng (OSM way 467545635)."""
import gzip
import hashlib
import json
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
FINISHES = ('basalt', 'Study', 'clad', 'roof', 'steel')


def shell(path):
    import course
    course.roads33()
    import world as w
    import mesh, academic32
    from nkit import front, corners, textures
    w.surface()
    textures()
    f = front(-392, -251, -302, -117, .12)
    outline = w.polys[467545635].simplify(.72)
    # Roof returns in World Imagery, relative to the entrance facade.
    # Leave the passage beside the west wing open to the rear path.
    slot = corners(f, -15, -65, -6.9, 2)
    court = corners(f, -15, -43.5, 7, 2)
    footprint = outline.difference(slot.union(court))
    assert footprint.is_valid and len(footprint.geoms) == 2
    assert footprint.covers(corners(f, -6.8, -60, 6.9, -43.6))
    assert footprint.disjoint(corners(f, -14.9, -43.4, 6.9, 0))
    mesh.meshes.clear()
    mesh.buffers.clear()
    academic32.business(footprint)
    mesh.buffers = {name: mesh.buffers[name] for name in FINISHES}
    mesh.export(path, 'NJIT Zhicheng')


def glb_parts(raw):
    size, = struct.unpack_from('<I', raw, 12)
    return json.loads(raw[20:20+size]), size + 28


def series(doc, name):
    mesh = next(m for m in doc['meshes'] if m['name'] == name)
    p, = mesh['primitives']
    return {**p['attributes'], 'indices': p['indices']}


def replace_shell(base, rebuilt):
    # Reuse the complete buffer range previously occupied by these five finishes.
    # Other meshes, textures, signs, and the road surface keep their exact bytes.
    doc, origin = glb_parts(base)
    src, start = glb_parts(rebuilt)
    fixed = bytearray(base)
    edits = []
    for finish in FINISHES:
        before = series(doc, 'CY_Business_' + finish)
        after = series(src, finish)
        assert before.keys() == after.keys()
        for attr, i in before.items():
            a = src['accessors'][after[attr]]
            b = doc['accessors'][i]
            assert a['type'] == b['type'] and a['componentType'] == b['componentType']
            v = src['bufferViews'][a['bufferView']]
            offset = start + v['byteOffset']
            edits.append((b['bufferView'], rebuilt[offset:offset+v['byteLength']]))
            doc['accessors'][i] = {**a, 'bufferView': b['bufferView']}
    views = doc['bufferViews']
    first, last = edits[0][0], edits[-1][0]
    assert [i for i, _ in edits] == list(range(first, last + 1))
    lo = views[first]['byteOffset']
    hi = views[last]['byteOffset'] + views[last]['byteLength']
    assert all(v['byteOffset'] >= hi or v['byteOffset'] + v['byteLength'] <= lo
               for i, v in enumerate(views) if not first <= i <= last)
    packed = bytearray()
    for i, buf in edits:
        views[i].update(byteOffset=lo+len(packed), byteLength=len(buf))
        packed.extend(buf)
        packed.extend(bytes(-len(packed) % 4))
    assert len(packed) <= hi - lo
    fixed[origin+lo:origin+hi] = packed.ljust(hi-lo, b'\0')
    doc['asset']['generator'] = 'NJIT Jiangning V34 / Blender'
    header = json.dumps(doc, separators=(',', ':')).encode()
    assert len(header) <= origin - 28, (len(header), origin - 28)
    fixed[20:origin-8] = header.ljust(origin-28)
    # Compact in-place updates avoid a second 64 MB allocation on mobile.
    runs = []
    for i in range(20, origin-8):
        if fixed[i] != base[i]:
            if not runs or i - runs[-1][1] > 128:
                runs.append([i, i+1])
            else:
                runs[-1][1] = i+1
    runs.append([origin+lo, origin+hi])
    payload = b''.join(struct.pack('<II', i, j-i) + fixed[i:j] for i, j in runs)
    count = sum(doc['accessors'][p['indices']]['count'] // 3
                for m in doc['meshes'] for p in m['primitives'])
    return fixed, payload, count


def build():
    base = (ROOT / 'NJIT-33.glb').read_bytes()
    orig = json.loads((ROOT / 'assets/campus-v33/manifest.json').read_text())
    assert hashlib.sha256(base).hexdigest() == orig['sha256']
    with tempfile.TemporaryDirectory() as tmp:
        model = Path(tmp) / 'shell.glb'
        shell(model)
        fixed, edits, triangles = replace_shell(base, model.read_bytes())
    payload = gzip.compress(edits, 9, mtime=0)
    assert len(payload) < 320000
    folder = ROOT / 'assets/campus-v34'
    folder.mkdir(exist_ok=True)
    meta = dict(version=34, baseSHA256=orig['sha256'], sha256=hashlib.sha256(fixed).hexdigest(),
                unpackedBytes=len(fixed), triangles=triangles, patchBytes=len(payload),
                patchSHA256=hashlib.sha256(payload).hexdigest(), editBytes=len(edits))
    (folder / 'zhicheng.bin').write_bytes(payload)
    (folder / 'manifest.json').write_text(json.dumps(meta, indent=2) + '\n', encoding='utf8')
    (ROOT / 'NJIT-34.glb').write_bytes(fixed)
    print(meta)


if __name__ == '__main__':
    build()
