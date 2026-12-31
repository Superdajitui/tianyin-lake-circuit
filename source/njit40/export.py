"""Export the live Blender geometry and its standard PBR textures, preserving tree, window and rooftop instancing."""
import bpy,json,sys
from pathlib import Path
import numpy as np
from mathutils import kdtree
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
for k in ('pack','unpack'):sys.modules.pop(k,None)
from unpack import ROOT,encode,read,digest,GPU
WORK=ROOT/'build40'
s=bpy.context.scene
assert s.get('checked40') and bpy.data.collections['Backup_Original'].hide_render
assert all((WORK/(name+'.png')).exists() for name in ['west','east','west-grade','east-grade','surface','teach','roof','taper','junction'])
import base64
elev=np.load(WORK/'roads.npz')['grid'][:,2]
grid=base64.b64encode(np.rint(elev*1000).astype('<i2').tobytes()).decode('ascii')
doc=dict(asset=dict(version='2.0',generator='NJIT Jiangning 40 / Blender '+bpy.app.version_string),
    nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[],textures=[],images=[],scene=0,
    samplers=[dict(wrapS=10497,wrapT=10497,magFilter=9729,minFilter=9987)],
    extensionsUsed=[GPU],extensionsRequired=[GPU],extras=dict(terrain=grid))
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
from functools import lru_cache
@lru_cache(None)
def texture(key):
    im=add('images',dict(bufferView=view((WORK/(key+'.png')).read_bytes()),mimeType='image/png',name=key))
    return dict(index=add('textures',dict(source=im,sampler=0)))
material_ids={}
def material(mat):
    n=mat.name
    if n in material_ids:return material_ids[n]
    k=mat['bake'];pic=mat['pic']
    pbr=dict(baseColorFactor=list(mat['factor']),metallicFactor=mat['metal'],roughnessFactor=1,
             baseColorTexture=texture(pic),metallicRoughnessTexture=texture(k+'ORM'))
    item=dict(name=n,doubleSided=True,pbrMetallicRoughness=pbr,
        normalTexture={**texture(k+'Normal'),'scale':mat['strength']},extras=dict(bake=k,pic=pic))
    if pic=='Shoot':item.update(alphaMode='MASK',alphaCutoff=.32)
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
def extract(m,tree=False,road=False,mask=None):
    race=None
    m.calc_loop_triangles()
    v=yup(values(m.vertices,'co',3))
    fs=values(m.loop_triangles,'vertices',3,'i')
    slots=values(m.loop_triangles,'material_index',1,'i').ravel()
    # GLB has a single index for every attribute. Split UV seams here only.
    lt=values(m.loops,'vertex_index',1,'i').ravel()
    coords=values(m.uv_layers.active.data,'uv',2) if m.uv_layers.active else None
    vertex=np.arange(len(v))
    assert coords is not None and np.isfinite(coords).all(),m.name
    uv=np.zeros((len(v),2),dtype='f')
    uv[lt]=coords
    if not np.array_equal(uv[lt],coords):
        assert not tree
        table,ids=np.unique(np.column_stack((lt,coords)),axis=0,return_inverse=True)
        vertex=table[:,0].astype('i')
        v=v[vertex]
        uv=table[:,1:]
        fs=ids.reshape(-1)[values(m.loop_triangles,'loops',3,'i')]
    attributes=dict(POSITION=attr(v))
    if uv is not None:
        uv[:,1]=1-uv[:,1]
        attributes['TEXCOORD_0']=attr(uv)
    if tree:
        normals=yup(values(m.vertices,'normal',3))
        assert np.allclose(np.linalg.norm(normals,axis=1),1,atol=1e-4)
        attributes.update(NORMAL=attr(normals),COLOR_0=attr(np.round(255*values(m.color_attributes['COLOR_0'].data,'color',4)),5121))
    elif m.color_attributes.get('COLOR_0'):
        attributes['COLOR_0']=attr(np.round(255*values(m.color_attributes['COLOR_0'].data,'color',4)[vertex]),5121)
    prim=[]
    for j,mat in enumerate(m.materials):
        f=fs[slots==j]
        a,b,c=v[f].transpose(1,0,2)
        good=np.linalg.norm(np.cross(b-a,c-a),axis=1)>0
        if road or tree:assert good.all(),m.name
        f=f[good]
        if not len(f):continue
        if mask:
            # Race masks refer to Blender vertex IDs, before UV seam splits.
            excluded=np.zeros(len(m.vertices),bool)
            for a,b in mask:excluded[a:b]=True
            marked=excluded[vertex[f]]
            assert np.all(marked.any(1)==marked.all(1)),m.name
            keep=~marked[:,0]
        elif road:
            span=np.linalg.norm((v[f]-v[f[:,0],None])[:,:,[0,2]],axis=2).max(1)
            gap=np.array([clearance(p) for p in v])
            keep=gap[f[:,0]]>span+1.82
        if road or mask:
            assert len(m.materials)==1
            f=np.concatenate([f[keep],f[~keep]])
            race=int(keep.sum())*3
        idx=attr(f.ravel(),5123 if len(v)<65536 else 5125)
        prim.append(dict(attributes=attributes,indices=idx,material=material(mat)))
    assert prim,m.name
    return add('meshes',dict(name=m.name,primitives=prim)),race
masks={k:v for k,v in json.loads((ROOT/'course-njit.json').read_text())['clearTrees'].items() if k in ('CY_Bay_hedge','CY_GateBank_hedge','CY_GateBank_sprouts')}
masks.update(CY_GateBank_olive=[[3400,3460]],CY_GateBank_cypress=[[0,100]])
shared={'Campus_Trees','Campus_Facades','Campus_Equipment'}
for ob in s.objects:
    if ob.type!='MESH' or not ob.visible_get() or ob.hide_render or any(c.name in shared for c in ob.users_collection):continue
    assert tuple(ob.scale)==(1.,1.,1.) and ob.location.length<1e-5 and ob.rotation_euler.to_quaternion().angle<.00001,ob.name
    n=ob.name;mat=ob.active_material
    bridge=n.startswith('CY_Bridge_')
    idx,limit=extract(ob.data,road=n.startswith('Road_') or bridge,mask=masks.get(n))
    extras={}
    if limit is not None:extras['raceIndices']=limit
    elif (len(ob.data.materials)==1 and n not in ('CY_Skywalk_edgeLED','CY_Towers_mist30','Bay_Granite','Roof_Inner_Coping') and
          not any(c.name=='Campus_Surface' for c in ob.users_collection) and mat['pic']==mat['bake']+'Color' and not n.endswith(('solar32','Louvers','_Study'))):
        extras.update(batch=True)
    add('nodes',dict(name=n,mesh=idx,extras=extras))
groups={}
for col in ('Campus_Trees','Campus_Facades','Campus_Equipment'):
    for ob in bpy.data.collections[col].objects:groups.setdefault(ob.data,[]).append(ob)
assert len(groups)==9
for m,obs in groups.items():
    tree=m.name.startswith('Tree_')
    if tree:obs.sort(key=lambda o:o['raceHide'])
    positions=yup(np.array([list(o.location) for o in obs]))
    rotations=np.array([list(o.rotation_euler.to_quaternion()) for o in obs])[:,[1,3,2,0]]*[1,1,-1,1]
    scales=np.array([list(o.scale) for o in obs])[:,[0,2,1]]
    attrs=dict(TRANSLATION=attr(positions),ROTATION=attr(rotations),SCALE=attr(scales))
    extras=dict(architecture=True)
    if tree:
        keep=sum(not o['raceHide'] for o in obs)
        assert np.all([clearance(p)>3.9 for p in positions[:keep]])
        extras=dict(raceInstances=keep)
    add('nodes',dict(name=m.name,mesh=extract(m,tree)[0],extras=extras,extensions={GPU:dict(attributes=attrs)}))
doc['scenes']=[dict(name='Campus_40',nodes=list(range(len(doc['nodes']))))]
full=encode(doc,blob)
(ROOT/'NJIT-40.glb').write_bytes(full)
d,b=read(full)
triangles=sum(d['accessors'][p['indices']]['count']//3 for mesh in d['meshes'] for p in mesh['primitives'])
visible=triangles+sum((doc['accessors'][node['extensions'][GPU]['attributes']['TRANSLATION']]['count']-1)*
    sum(doc['accessors'][p['indices']]['count']//3 for p in doc['meshes'][node['mesh']]['primitives'])
    for node in doc['nodes'] if 'extensions' in node)
assert all(v['byteOffset']+v['byteLength']<=len(b) for v in d['bufferViews'])
info=dict(version=40,sha256=digest(full),unpackedBytes=len(full),modelBytes=len(full),triangles=triangles,expanded=visible,instances=len(bpy.data.collections['Campus_Trees'].objects),windows=len(bpy.data.collections['Campus_Facades'].objects),equipment=len(bpy.data.collections['Campus_Equipment'].objects))
(WORK/'info.json').write_text(json.dumps(info,indent=2))
guide=bpy.data.texts.get('00  校园模型验收指引')
if guide and 'NJIT-40' not in guide.as_string():
    guide.cursor_set(len(guide.lines)-1,character=len(guide.lines[-1].body))
    guide.write('\nNJIT-40   /   Campus_Roads 含桥面与引道，Campus_Bridges 为下部结构、路灯与护栏，Campus_Surface 为地面分区。单位为米。可见网格共享无损平铺贴图。旧场景见备份 NJIT-39.blend。\n')
s['model_version']=40
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'NJIT-40.blend'),compress=True,copy=True)
print({k:v for k,v in info.items() if k!='parts'})


