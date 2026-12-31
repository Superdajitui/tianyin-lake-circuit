"""Lossless splice of the V40 packed Blender export."""
import gzip,hashlib,json,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
FOLDER=ROOT/'assets/campus-v40'
GPU='EXT_mesh_gpu_instancing'

def read(raw):
    n=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+n]),bytearray(raw[n+28:])

def encode(doc,buf):
    doc['buffers']=[dict(byteLength=len(buf))]
    head=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
    head+=b' '*(-len(head)%4)
    return struct.pack('<4sIII4s',b'glTF',2,len(head)+len(buf)+28,len(head),b'JSON')+head+struct.pack('<I4s',len(buf),b'BIN\0')+buf

def digest(b):
    return hashlib.sha256(b).hexdigest()

def restore(raw):
    # Deinterleave byte planes and undo the delta transform used before gzip.
    n=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+n])
    fixed=bytearray(raw)
    for a in doc['accessors']:
        v=doc['bufferViews'][a['bufferView']]
        size=v['byteLength']
        if size<8192:continue
        start=n+28+v['byteOffset']
        count=a['count']
        stride=size//count
        for j in range(stride):
            fixed[start+j:start+size:stride]=raw[start+j*count:start+(j+1)*count]
        dt={5123:'H',5125:'I'}.get(a['componentType'],'B')
        view=memoryview(fixed)[start:start+size].cast(dt)
        step=stride//view.itemsize
        mask=(1<<(8*view.itemsize))-1
        for k in range(step,len(view)):view[k]=(view[k]+view[k-step])&mask
    return bytes(fixed)

def assemble():
    m=json.loads((FOLDER/'manifest.json').read_text())
    parts=[]
    for name,n,sha in m['parts']:
        chunk=(FOLDER/name).read_bytes()
        assert len(chunk)==n and digest(chunk)==sha
        parts.append(chunk)
    raw=restore(gzip.decompress(b''.join(parts)))
    assert digest(raw)==m['sha256'] and len(raw)==m['unpackedBytes']
    return raw

if __name__=='__main__':
    output=ROOT/'NJIT-40.glb'
    if output.exists() and output.read_bytes()!=assemble():raise FileExistsError(output)
    output.write_bytes(assemble())
    print('Verified',output,output.stat().st_size)

