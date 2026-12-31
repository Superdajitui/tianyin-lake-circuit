"""Group and delta-code position, UV and index streams before gzip. No precision loss."""
import numpy as np,sys,gzip,json,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from unpack import ROOT,FOLDER,digest,assemble
def pack(info):
    layer=(ROOT/'NJIT-40.glb').read_bytes()
    assert digest(layer)==info['sha256']
    n=struct.unpack_from('<I',layer,12)[0]
    doc=json.loads(layer[20:20+n])
    packed=bytearray(layer)
    for a in doc['accessors']:
        v=doc['bufferViews'][a['bufferView']]
        start,size=28+n+v['byteOffset'],v['byteLength']
        if size<8192:continue
        count=a['count']
        dt={5123:'<u2',5125:'<u4'}.get(a['componentType'],'u1')
        values=np.frombuffer(layer[start:start+size],dt).reshape(count,-1)
        diff=np.diff(values,axis=0,prepend=np.zeros_like(values[:1]))
        packed[start:start+size]=diff.view('u1').reshape(count,-1).T.tobytes()
    payload=gzip.compress(packed,9,mtime=0)
    FOLDER.mkdir(exist_ok=True)
    import shutil
    shutil.copyfile(ROOT/'build40/probe.jpg',FOLDER/'probe.jpg')
    parts=[]
    for j in range(0,len(payload),315000):
        raw=payload[j:j+315000]
        name='part-%03d.bin'%len(parts)
        (FOLDER/name).write_bytes(raw)
        parts.append([name,len(raw),digest(raw)])
    info.update(parts=parts,bytes=len(payload),encoding='delta-planes-gzip')
    (FOLDER/'manifest.json').write_text(json.dumps(info,indent=2)+'\n')
    assert assemble()==(ROOT/'NJIT-40.glb').read_bytes()
    print(len(payload),'bytes in',len(parts),'verified parts')
if __name__=='__main__':
    pack(json.loads((ROOT/'build40/info.json').read_text()))

