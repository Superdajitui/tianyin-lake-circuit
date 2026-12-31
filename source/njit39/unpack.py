"""Lossless splice of the V34 building and terrain buffers with the V39 Blender export."""
import gzip,hashlib,json,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
FOLDER=ROOT/'assets/campus-v39'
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
    # Retain the exact original vertex/index/atlas bytes for every untouched component.
    source=doc;original=buf
    doc={**source}
    for key in ('nodes','meshes','materials','accessors','images','textures','bufferViews'):doc[key]=[]
    buf=bytearray()
    seen={}
    def copy(key,i):
        if (key,i) in seen:return seen[key,i]
        data=source[key][i]
        if key=='bufferViews':
            off=data.get('byteOffset',0)
            data['byteOffset']=len(buf)
            buf.extend(original[off:off+data['byteLength']]);buf.extend(bytes(-len(buf)%4))
        if key in ('accessors','images'):data['bufferView']=copy('bufferViews',data['bufferView'])
        if key=='textures':data['source']=copy('images',data['source'])
        if key=='materials':
            name=data['name'];data['name']=metadata['rename'].get(name,name)
            pbr=data['pbrMetallicRoughness']
            if name in metadata['tints']:
                a=metadata['tints'][name]
                pbr.update(baseColorFactor=a[:3]+[1],roughnessFactor=a[3],metallicFactor=a[4])
            for slot in (data,pbr):
                for k,v in slot.items():
                    if k.endswith('Texture'):v['index']=copy('textures',v['index'])
        if key=='meshes':
            for p in data['primitives']:
                p['material']=copy('materials',p['material'])
                p['indices']=copy('accessors',p['indices'])
                for k,v in p['attributes'].items():p['attributes'][k]=copy('accessors',v)
        if key=='nodes':data['mesh']=copy('meshes',data['mesh'])
        seen[key,i]=len(doc[key])
        doc[key].append(data)
        return seen[key,i]
    removed=set(metadata['remove'])
    for i,node in enumerate(source['nodes']):
        if node['name'] not in removed:copy('nodes',i)
    assert len(doc['nodes'])+len(removed)==len(source['nodes'])
    assert doc['samplers']==part['samplers']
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
    output=ROOT/'NJIT-39.glb'
    if output.exists() and output.read_bytes()!=assemble():raise FileExistsError(output)
    output.write_bytes(assemble())
    print('Verified',output,output.stat().st_size)

