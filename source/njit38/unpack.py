"""Lossless splice of the V34 building and terrain buffers with the V38 Blender export."""
import gzip,hashlib,json,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
FOLDER=ROOT/'assets/campus-v38'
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

def merge(base,add):
    doc,buf=read(base)
    part,b=read(add)
    metadata=part['extras']
    count=len(metadata['remove'])
    assert [o['name'] for o in doc['nodes'][-count:]]==metadata['remove']
    # Seven global vegetation meshes are the final contiguous block in V34.
    first=doc['meshes'][-count]['primitives'][0]['attributes']['POSITION']
    view=doc['accessors'][first]['bufferView']
    del buf[doc['bufferViews'][view]['byteOffset']:]
    for k,i in [('nodes',-count),('meshes',-count),('materials',-count),('accessors',first),('bufferViews',view)]:del doc[k][i:]
    for mat in doc['materials']:
        mat['name']=metadata['rename'].get(mat['name'],mat['name'])
    for m in doc['meshes']:
        if m['name'] not in metadata['moves']:continue
        pos=doc['accessors'][m['primitives'][0]['attributes']['POSITION']]
        offset=doc['bufferViews'][pos['bufferView']]['byteOffset']
        for lo,hi,dx,dy,dz in metadata['moves'][m['name']]:
            for j in range(lo,hi):
                x,y,z=struct.unpack_from('<fff',buf,offset+j*12)
                struct.pack_into('<fff',buf,offset+j*12,x+dx,y+dy,z+dz)
        coords=list(struct.iter_unpack('<fff',buf[offset:offset+pos['count']*12]))
        pos['min']=list(map(min,zip(*coords)))
        pos['max']=list(map(max,zip(*coords)))
    for v in part['bufferViews']:v['byteOffset']+=len(buf)
    for v in part['accessors']+part['images']:v['bufferView']+=len(doc['bufferViews'])
    for tex in part['textures']:tex['source']+=len(doc['images'])
    for mat in part['materials']:
        for area in [mat,mat['pbrMetallicRoughness']]:
            for k,v in area.items():
                if k.endswith('Texture'):v['index']+=len(doc['textures'])
    for m in part['meshes']:
        for p in m['primitives']:
            p['indices']+=len(doc['accessors'])
            p['material']+=len(doc['materials'])
            for k in p['attributes']:p['attributes'][k]+=len(doc['accessors'])
    for n in part['nodes']:
        n['mesh']+=len(doc['meshes'])
        if 'extensions' in n:
            a=n['extensions'][GPU]['attributes']
            for k in a:a[k]+=len(doc['accessors'])
    for key in ('nodes','meshes','materials','images','textures','bufferViews','accessors'):doc[key].extend(part[key])
    doc['scenes'][0]['nodes']=list(range(len(doc['nodes'])))
    doc['asset']=part['asset']
    doc['extensionsUsed']=doc['extensionsRequired']=[GPU]
    return encode(doc,buf+b)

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
    base=ROOT/'NJIT-34.glb'
    if not base.exists():
        import runpy
        base.write_bytes(runpy.run_path(str(ROOT/'source/njit34/unpack.py'))['assemble']())
    m=json.loads((FOLDER/'manifest.json').read_text())
    data=base.read_bytes()
    assert digest(data)==m['baseSHA256']
    parts=[]
    for name,n,sha in m['parts']:
        chunk=(FOLDER/name).read_bytes()
        assert len(chunk)==n and digest(chunk)==sha
        parts.append(chunk)
    raw=restore(gzip.decompress(b''.join(parts)))
    assert digest(raw)==m['layerSHA256']
    result=merge(data,raw)
    assert digest(result)==m['sha256']
    return result

if __name__=='__main__':
    output=ROOT/'NJIT-38.glb'
    if output.exists() and output.read_bytes()!=assemble():raise FileExistsError(output)
    output.write_bytes(assemble())
    print('Verified',output,output.stat().st_size)

