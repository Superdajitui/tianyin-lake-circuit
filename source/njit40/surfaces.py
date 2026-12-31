"""Metric projections and shared, lossless PBR tile library for the live Blender scene."""
from pathlib import Path
import json,bpy,numpy as np,collections,re
D=Path(__file__).resolve().parents[2]/'build40'
s=bpy.context.scene
assert s['base40']
art=json.loads((D/'artwork.json').read_text())
cache={};formats=collections.Counter()
def get(a,k,n,t='f'):
    v=np.empty(len(a)*n,t);a.foreach_get(k,v);return v.reshape(-1,n)
def remap(m,records):
    # The old legends fitted their own quads. Match old UV bounds, not polygon indices.
    layer=m.uv_layers.active
    data=get(layer.data,'uv',2);data[:,1]=1-data[:,1]
    old=np.array([r[0] for r in records])
    lo=old.min(1);hi=old.max(1)
    rect=np.array([r[1] for r in records])
    ix=get(m.polygons,'loop_start',1,'i').ravel()
    bounds=np.minimum.reduceat(data,ix)+np.maximum.reduceat(data,ix)
    dist=np.sum((bounds[:,None,:]-lo-hi)**2,axis=2)
    i=dist.argmin(1)
    if np.max(dist.min(1))>.0001:print('Verify UV',m.name,np.sqrt(dist.min(1).max()))
    i=np.repeat(i,get(m.polygons,'loop_total',1,'i').ravel())
    t=np.clip((data-lo[i])/(hi[i]-lo[i]),0,1)
    data[:]=(rect[i,:2]+t*rect[i,2:])/2048.
    data[:,1]=1-data[:,1];layer.data.foreach_set('uv',data.ravel())
def metric(m,xyz,tile):
    ind=get(m.loops,'vertex_index',1,'i').ravel()
    p=xyz[ind].astype(float)
    norm=get(m.polygons,'normal',3).astype(float)
    sizes=get(m.polygons,'loop_total',1,'i').ravel()
    # Re-evaluate in double precision for thin trim members at campus-scale distances.
    if np.all(sizes==3):
        a,b,c=p.reshape(-1,3,3).transpose(1,0,2)
        norm=np.cross(b-a,c-a)
    norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1.e-12)
    uv=p[:,:2].copy()
    wall=(np.abs(norm[:,2])<.94)&(np.linalg.norm(norm,axis=1)>.9)
    if wall.any():
        n=norm[wall]
        side=np.cross([0,0,1],n)
        side/=np.linalg.norm(side,axis=1)[:,None]
        mask=np.repeat(wall,sizes)
        uv[mask]=np.einsum('ij,ijk->ik',p[mask],np.repeat(np.stack((side,np.cross(n,side)),axis=2),sizes[wall],axis=0))
    if m.name=='Roof_Inner_Coping':
        uv-=np.repeat(np.floor(uv[get(m.polygons,'loop_start',1,'i').ravel()]/tile)*tile,sizes,axis=0)
    layer=m.uv_layers.active or m.uv_layers.new(name='UVMap')
    layer.data.foreach_set('uv',np.ascontiguousarray(uv/tile,dtype='f').ravel())
def macro(m,v,amount):
    if 'COLOR_0' in m.color_attributes:return
    x,y,z=v.T
    t=.42*np.sin(x*.109+y*.078)+.31*np.cos(y*.177-x*.036)+.27*np.sin(x*.48-y*.327+.27*z)
    c=1-amount*(1+t)
    a=m.color_attributes.new(name='COLOR_0',type='FLOAT_COLOR',domain='POINT')
    a.data.foreach_set('color',np.column_stack((c,c,1-.87*(1-c),np.ones_like(c))).astype('f').ravel())
def plan(m,ob):
    n=m.name;k=n.lower().split('_')[-1];w=[1.]*4;rgb=list(m.diffuse_color[:3])+[1.]
    if ob in art:return 'Alloy',art[ob][0],w
    if ob.endswith('solar32'):return 'PV',None,w
    if ob.endswith('Louvers'):return 'Louver',None,w
    if ob.endswith('_Study'):return 'Study',None,w
    if n in ('Mat_Leaf_Ginkgo','Mat_Leaf_Sakura','Mat_Leaf_Deciduous','Mat_Leaf_Evergreen'):return 'Vein','Shoot',rgb
    if n=='Mat_Water':return 'Ripple',None,w
    if n=='Mat_Bank':return 'Gravel',None,w
    if n.startswith('Mat_Grass'):return 'Fescue',None,rgb if n in ('Mat_Grass','Mat_Grass_Woods') else [.96,1,.92,1]
    if n.startswith(('Mat_Sports_','Mat_Leaf_','Mat_Road_Marking')):return 'Rubber',None,rgb
    if n=='Mat_Road_Plaza_Quad':return 'Flags',None,rgb
    if m.get('tile'):return m['tile'],None,w
    for a in ['Asphalt','Sidewalk','Curb']:
        if n.startswith('Mat_Road_'+a):return a,None,w
    if re.search('glass|mirror|turquoise|smoke|skylight|^dusk$|^sea$|^aqua$|^pool31$|^mist30$',k):return 'Glaze',None,rgb
    if re.search('iron|metal|steel|anodized|brass|zinc|silver|frame|alum|rail|mullion|blade|rib|sheet|louver|pvbeam|pvedge|p[vb]back|grille|drain|gasket|bearing|clad|post|copper|trim|equipment|vent|lamp|spandrel|slats|edge',k):return 'Alloy',None,rgb
    if n.startswith('Mat_Roof_'):return 'Zinc',None,w
    if re.search('paver|step|landing|tread|granite|walk|deck|coping|paving',k):return 'Flags',None,rgb
    return 'Plaster',None,rgb
def setmat(m,ob,col):
    bake,pic,color=plan(m,ob);pic=pic or bake+'Color'
    strength={'Ripple':.37,'Glaze':.14,'Alloy':.32,'Rubber':.42,'Vein':.22,'Gravel':.7,'Fescue':.62}.get(bake,.56)
    metal={'Glaze':.28,'Alloy':.43,'PV':.19,'Louver':.31}.get(bake,0.)
    m['bake']=bake;m['pic']=pic;m['factor']=color;m['metal']=metal;m['strength']=strength
    formats[bake]+=1
    m.use_nodes=True
    nt=m.node_tree;nt.nodes.clear();link=nt.links.new
    def node(key,x,y):
        q=nt.nodes.new('ShaderNode'+key);q.location=(x,y);return q
    def image(key,nc,y):
        if key not in cache:
            im=bpy.data.images.load(str(D/(key+'.png')),check_existing=False)
            im.colorspace_settings.name='Non-Color' if nc else 'sRGB';im.pack()
            cache[key]=im
        q=node('TexImage',-1150,y);q.image=cache[key]
        q.interpolation='Linear';q.extension='REPEAT';return q
    p=node('BsdfPrincipled',-5,230)
    link(p.outputs[0],node('OutputMaterial',320,230).inputs[0])
    tex=image(pic,False,660)
    out=tex.outputs[0]
    if color!=[1]*4:
        tint=node('MixRGB',-790,700);tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1
        tint.inputs[2].default_value=color;link(out,tint.inputs[1]);out=tint.outputs[0]
    if col:
        vc=node('VertexColor',-790,480);vc.layer_name='COLOR_0'
        mix=node('MixRGB',-466,615);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
        link(out,mix.inputs[1]);link(vc.outputs[0],mix.inputs[2]);out=mix.outputs[0]
    link(out,p.inputs['Base Color'])
    if pic=='Shoot':
        alpha=node('Math',-295,885);alpha.operation='GREATER_THAN';alpha.inputs[1].default_value=.32
        link(tex.outputs[1],alpha.inputs[0]);link(alpha.outputs[0],p.inputs['Alpha'])
    p.inputs['Metallic'].default_value=metal
    rm=node('SeparateColor',-530,160)
    link(image(bake+'ORM',True,175).outputs[0],rm.inputs[0]);link(rm.outputs[1],p.inputs['Roughness'])
    normal=node('NormalMap',-510,-135);normal.inputs[0].default_value=strength
    link(image(bake+'Normal',True,-210).outputs[0],normal.inputs[1]);link(normal.outputs[0],p.inputs['Normal'])
seen=set();mats=set()
for o in s.objects:
    if o.type!='MESH' or not o.visible_get() or o.hide_render or o.data in seen:continue
    m=o.data;seen.add(m)
    if m.name=='Roof_Inner_Coping':
        import bmesh
        b=bmesh.new();b.from_mesh(m);bmesh.ops.triangulate(b,faces=list(b.faces))
        bmesh.ops.dissolve_degenerate(b,dist=.000002,edges=list(b.edges))
        bmesh.ops.recalc_face_normals(b,faces=list(b.faces))
        b.normal_update();b.to_mesh(m);b.free();m.update()
    v=get(m.vertices,'co',3)
    if o.name in art:
        if not m.get('print40'):remap(m,art[o.name][1]);m['print40']=True
    elif not (o.name.startswith('Road_') or m.name.startswith('Tree_') or o.name.endswith(('Louvers','_Study','solar32'))):
        tile=plan(m.materials[0],o.name)[0]
        repeat={'Zinc':2.56,'Plaster':2.56,'Fescue':2.4,'Ripple':3.84,'Flags':2.4,'Bark':1.3,'Cast':2.56}.get(tile,1.92)
        metric(m,v,repeat);m['metres_per_tile']=repeat
    if o.name in ('Terrain','Woodland','Quad','Bank','Water_Surface','Road_Asphalt','Road_Sidewalk','Road_Curb'):
        macro(m,v,.143 if o.name in ('Terrain','Woodland') else .052)
    for mat in m.materials:
        if mat not in mats:
            setmat(mat,o.name,m.color_attributes.get('COLOR_0') is not None)
            mats.add(mat)
    assert m.uv_layers.active,m.name
    m.update()
bpy.data.batch_remove(ids=[im for im in bpy.data.images if im.users==0 and im.type=='IMAGE'])
s['owned40']=True
bpy.context.view_layer.update()
print('Materials',len(mats),'maps',len(cache),'meshes',len(seen),formats)
