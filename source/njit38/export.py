"""Export the live Blender geometry and its standard PBR textures, retaining V34 architecture."""
import bpy,json,sys
from pathlib import Path
import numpy as np
from mathutils import kdtree
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from unpack import ROOT,encode,read,merge,digest,GPU
WORK=ROOT/'build38'
s=bpy.context.scene
assert s.get('campus38_owned') and bpy.data.collections['Backup_Original'].hide_render
assert all((WORK/(name+'.png')).exists() for name in ['crossing','drain','slope','arcade'])
base=(ROOT/'NJIT-34.glb').read_bytes()
assert digest(base)==json.loads((ROOT/'assets/campus-v34/manifest.json').read_text())['sha256']
doc=dict(asset=dict(version='2.0',generator='NJIT Jiangning 38 / Blender '+bpy.app.version_string),
    nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[],textures=[],images=[],scene=0,
    samplers=[dict(wrapS=10497,wrapT=10497,magFilter=9729,minFilter=9987)],
    extensionsUsed=[GPU],extensionsRequired=[GPU],extras=json.loads((WORK/'names.json').read_text()))
doc['extras']['moves']=json.loads((WORK/'moves.json').read_text())
blob=bytearray()
def add(k,v):
    doc[k].append(v)
    return len(doc[k])-1
def view(b):
    off=len(blob);blob.extend(b);blob.extend(bytes(-len(blob)%4))
    return add('bufferViews',dict(buffer=0,byteOffset=off,byteLength=len(b)))
def attr(a,ct=5126):
    a=np.asarray(a,dtype={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[ct])
    assert np.isfinite(a).all()
    row=dict(bufferView=view(a.tobytes()),componentType=ct,count=len(a),type='SCALAR' if a.ndim==1 else 'VEC'+str(a.shape[1]))
    if a.ndim==2 and ct==5126:row.update(min=a.min(0).tolist(),max=a.max(0).tolist())
    if ct==5121:row['normalized']=True
    return add('accessors',row)
def texture(key):
    im=add('images',dict(bufferView=view((WORK/(key+'.png')).read_bytes()),mimeType='image/png',name=key))
    return dict(index=add('textures',dict(source=im,sampler=0)))
material_ids={}
def material(mat):
    n=mat.name
    if n in material_ids:return material_ids[n]
    p=next(node for node in mat.node_tree.nodes if node.type=='BSDF_PRINCIPLED')
    pbr=dict(baseColorFactor=list(mat.diffuse_color),metallicFactor=0,roughnessFactor=p.inputs['Roughness'].default_value)
    item=dict(name=n,doubleSided=True,pbrMetallicRoughness=pbr)
    if n in ('Mat_Road_Asphalt','Mat_Road_Curb','Mat_Road_Sidewalk'):
        k=n.split('_')[-1]
        item['normalTexture']={**texture(k+'Normal'),'scale':.59}
        pbr.update(metallicRoughnessTexture=texture(k+'ORM'),roughnessFactor=1)
        pbr.update(baseColorTexture=texture(k+'Color'),baseColorFactor=[1]*4)
    material_ids[n]=add('materials',item)
    return material_ids[n]
def values(seq,prop,n,kind='f'):
    a=np.empty(len(seq)*n,dtype=kind)
    seq.foreach_get(prop,a)
    return a.reshape(-1,n)
def yup(v):return v[:,[0,2,1]]*[1,1,-1]
rows=np.array(json.loads((ROOT/'course-njit.json').read_text())['points'])
track=kdtree.KDTree(len(rows))
for i,(x,_,z,*_) in enumerate(rows):track.insert((x-49,z-265,0),i)
track.balance()
def clearance(point):
    _,i,d=track.find((point[0],point[2],0))
    return d-rows[i,3]
def extract(m,tree=False):
    m.calc_loop_triangles()
    v=yup(values(m.vertices,'co',3))
    fs=values(m.loop_triangles,'vertices',3,'i')
    slots=values(m.loop_triangles,'material_index',1,'i').ravel()
    # GLB has a single index for every attribute. Split UV seams here only.
    lt=values(m.loops,'vertex_index',1,'i').ravel()
    coords=values(m.uv_layers.active.data,'uv',2)
    if tree:
        uv=np.zeros((len(v),2),dtype='f')
        uv[lt]=coords
    elif m.name in ('Road_Asphalt','Road_Sidewalk','Road_Curb'):
        table,ids=np.unique(np.column_stack((lt,coords)),axis=0,return_inverse=True)
        v=v[table[:,0].astype('i')]
        uv=table[:,1:]
        fs=ids.reshape(-1)[values(m.loop_triangles,'loops',3,'i')]
    else:
        uv=None
    attributes=dict(POSITION=attr(v))
    if uv is not None:
        uv[:,1]=1-uv[:,1]
        attributes['TEXCOORD_0']=attr(uv)
    if tree:
        normals=yup(values(m.vertices,'normal',3))
        assert np.allclose(np.linalg.norm(normals,axis=1),1,atol=1e-4)
        attributes.update(NORMAL=attr(normals),COLOR_0=attr(np.round(255*values(m.color_attributes['COLOR_0'].data,'color',4)),5121))
    prim=[]
    for j,mat in enumerate(m.materials):
        f=fs[slots==j]
        a,b,c=v[f].transpose(1,0,2)
        good=np.linalg.norm(np.cross(b-a,c-a),axis=1)>0
        assert good.all(),m.name
        f=f[good]
        if not tree:
            # The distance margin includes the whole face and the sampling interval.
            span=np.linalg.norm((v[f]-v[f[:,0],None])[:,:,[0,2]],axis=2).max(1)
            gap=np.array([clearance(p) for p in v])
            keep=gap[f[:,0]]>span+1.82
            f=np.concatenate([f[keep],f[~keep]])
            race=int(keep.sum())*3
        idx=attr(f.ravel(),5123 if len(v)<65536 else 5125)
        prim.append(dict(attributes=attributes,indices=idx,material=material(mat)))
    return add('meshes',dict(name=m.name,primitives=prim)),None if tree else race
for ob in bpy.data.collections['Campus_Roads'].objects:
    assert tuple(ob.scale)==(1.,1.,1.)
    idx,limit=extract(ob.data)
    add('nodes',dict(name=ob.name,mesh=idx,extras=dict(raceIndices=limit)))
groups={}
for ob in bpy.data.collections['Campus_Trees'].objects:groups.setdefault(ob.data,[]).append(ob)
assert len(groups)==5
for m,obs in groups.items():
    obs.sort(key=lambda o:o['raceHide'])
    positions=yup(np.array([list(o.location) for o in obs]))
    rotations=np.array([list(o.rotation_euler.to_quaternion()) for o in obs])[:,[1,3,2,0]]*[1,1,-1,1]
    scales=np.array([list(o.scale) for o in obs])[:,[0,2,1]]
    attrs=dict(TRANSLATION=attr(positions),ROTATION=attr(rotations),SCALE=attr(scales))
    keep=sum(not o['raceHide'] for o in obs)
    assert np.all([clearance(p)>3.9 for p in positions[:keep]])
    add('nodes',dict(name=m.name,mesh=extract(m,True)[0],extras=dict(raceInstances=keep),extensions={GPU:dict(attributes=attrs)}))
doc['scenes']=[dict(name='Campus_38',nodes=list(range(len(doc['nodes']))))]
layer=encode(doc,blob)
(WORK/'Campus-38.glb').write_bytes(layer)
full=merge(base,layer)
(ROOT/'NJIT-38.glb').write_bytes(full)
d,b=read(full)
triangles=sum(d['accessors'][p['indices']]['count']//3 for mesh in d['meshes'] for p in mesh['primitives'])
visible=triangles+sum((len(obs)-1)*len(m.loop_triangles) for m,obs in groups.items())
assert all(v['byteOffset']+v['byteLength']<=len(b) for v in d['bufferViews'])
info=dict(version=38,baseSHA256=digest(base),sha256=digest(full),layerSHA256=digest(layer),
          unpackedBytes=len(layer),modelBytes=len(full),triangles=triangles,expanded=visible,instances=sum(map(len,groups.values())))
from pack import pack
pack(info)
guide=bpy.data.texts.get('00  校园模型验收指引')
if guide and 'NJIT-38' not in guide.as_string():
    guide.cursor_set(len(guide.lines)-1,character=len(guide.lines[-1].body))
    guide.write('\nNJIT-38   /   道路与林木\nCampus_Roads 包含分层道路、石材步道和排水设施。Campus_Trees 为 5 套共享网格。Backup_Roads_37 保留上一版道路，Backup_Original 保留早期原件。\n')
s['model_version']=38
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'NJIT-38.blend'),compress=True,copy=True)
print(info)


