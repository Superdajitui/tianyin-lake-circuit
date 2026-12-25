"""Reconstruct and verify the local GLB using the Python standard library."""
from pathlib import Path
import gzip,hashlib,json
root=Path(__file__).resolve().parents[2]
folder=root/'assets/campus-v32'
m=json.loads((folder/'manifest.json').read_text(encoding='utf8'))
parts=[]
for index,(name,n) in enumerate(m['parts']):
    if name!=f'part-{index:02}.bin':raise ValueError('Unexpected part name')
    part=(folder/name).read_bytes()
    if len(part)!=n:raise ValueError('Size mismatch for '+name)
    parts.append(part)
glb=gzip.decompress(b''.join(parts))
if len(glb)!=m['unpackedBytes'] or hashlib.sha256(glb).hexdigest()!=m['sha256']:
    raise ValueError('GLB checksum failed')
out=root/'NJIT-32.glb'
if out.exists() and out.read_bytes()!=glb:
    raise FileExistsError('Keep a copy of the modified GLB first')
if not out.exists():out.write_bytes(glb)
print(out.name,len(glb),m['sha256'])
