"""Check the GLB, not the inputs. Returns every UV/format exception by primitive."""
from pathlib import Path
import sys,struct,collections,csv
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from unpack import ROOT,read
doc,buf=read((ROOT/'NJIT-40.glb').read_bytes())
def attr(i):
    a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
    size={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
    return np.frombuffer(buf,{5126:'f',5123:'H',5125:'I'}[a['componentType']],count=size*a['count'],offset=v['byteOffset']).reshape(-1,size)
images={}
for im in doc['images']:
    v=doc['bufferViews'][im['bufferView']];start=v['byteOffset']
    assert buf[start:start+8]==bytes.fromhex('89504e470d0a1a0a')
    w,h=struct.unpack_from('>II',buf,start+16)
    assert 1024<=min(w,h)<=max(w,h)<=2048
    images[im['name']]=(w,h)
print('PNG dimensions',collections.Counter(images.values()))
assert doc['samplers']==[dict(wrapS=10497,wrapT=10497,magFilter=9729,minFilter=9987)]
materials=doc['materials']
rows=[];total=zero=0
for m in doc['meshes']:
    for p in m['primitives']:
        mat=materials[p['material']];metal=mat['pbrMetallicRoughness']
        tex=[metal['baseColorTexture'],metal['metallicRoughnessTexture'],mat['normalTexture']]
        names=[doc['images'][doc['textures'][a['index']]['source']]['name'] for a in tex]
        assert names[1].endswith('ORM') and names[2].endswith('Normal')
        f=attr(p['indices']).reshape(-1,3)
        xyz=attr(p['attributes']['POSITION']).astype(float)
        uv=attr(p['attributes']['TEXCOORD_0']).astype(float)
        a,b,c=xyz[f].transpose(1,0,2)
        ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)
        assert ar.min()>0
        a,b,c=uv[f].transpose(1,0,2)
        den=abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]))
        d=np.sqrt(np.prod(images[names[0]])*den/ar)
        bad=int((den==0).sum())
        if bad:print('degenerate',m['name'],bad,'m2',float(ar[den==0].sum()*.5))
        rows.append([m['name'],mat['name'],len(ar),*names,*images[names[0]],*np.round(np.percentile(d,[1,50,99]),2),bad])
        total+=len(ar);zero+=bad
print('triangles',total,'slots',len(rows),'zero UV',zero)
with (ROOT/'build40/glb40.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows([['网格','材质','三角面','颜色','粗糙度与金属度','法线','宽','高','P01','中位密度 px/m','P99','退化UV'],*rows])
assert zero==0

