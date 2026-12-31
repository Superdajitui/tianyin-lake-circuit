"""Read the actual Blender scene, including linked templates once and instance counts."""
import bpy,numpy as np,collections,json,csv
from pathlib import Path
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[2];D=R/'build40';D.mkdir(exist_ok=True)
s=bpy.context.scene
rev=40 if s.get('owned40') else 39
assert s.get('campus39_owned') and (not s.get('building40') or s.get('owned40'))
print(bpy.data.filepath,s.unit_settings.scale_length,[(g.name,len(g.objects)) for g in bpy.data.collections if g.name.startswith('Campus')])
def get(group,prop,n,t='f'):
    a=np.empty(len(group)*n,t);group.foreach_get(prop,a);return a.reshape(-1,n)
refs=collections.defaultdict(list);meshes={};dots={};catalog=[]
for o in s.objects:
    if o.type=='MESH' and o.visible_get() and not o.hide_render:refs[o.data].append(o)
def save(name,rows):
    with (D/(name+str(rev)+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:csv.writer(f).writerows(rows)
for m,objects in refs.items():
    o=objects[0];key=o.name if len(objects)==1 else m.name
    m.calc_loop_triangles()
    v=get(m.vertices,'co',3)
    if len(objects)==1:
        w=np.array(o.matrix_world);v=v@w[:3,:3].T+w[:3,3]
    f=get(m.loop_triangles,'vertices',3,'i')
    slots=get(m.loop_triangles,'material_index',1,'i')[:,0]
    if key.startswith(('CY_Bridge','Road_','CY_Skywalk','CY_EastLinks','CY_WestLinks','CY_Bay_walk','CY_Bay_deck','CY_Boundary','Terrain','CY_Square_Paving','CY_Paving30','Bay_Granite','Bridge_')):
        meshes[key]=v;meshes[key+'_ix']=f
    a,b,c=v[f].astype(float).transpose(1,0,2)
    norm=np.cross(b-a,c-a);area=np.linalg.norm(norm,axis=1)
    if m.uv_layers.active:
        uv=get(m.uv_layers.active.data,'uv',2)
        q=get(m.loop_triangles,'loops',3,'i')
        aa,bb,cc=uv[q].astype(float).transpose(1,0,2)
    for i,mat in enumerate(m.materials):
        good=(slots==i)&(area>1e-8)
        if not good.any():continue
        nodes=mat.node_tree.nodes if mat.node_tree else []
        images=[n for n in nodes if n.type=='TEX_IMAGE' and n.image]
        colors=[n for n in images if n.image.colorspace_settings.name=='sRGB']
        image=colors[0].image if colors else None
        dims=list(image.size) if image else [0,0]
        dens=[0]*3;zero=0
        if image and m.uv_layers.active:
            ab=(bb-aa)*dims;ac=(cc-aa)*dims
            den=np.sqrt(np.abs(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0])[good]/area[good])
            dens=np.round(np.percentile(den,[1,50,99]),2).tolist()
            zero=int((den<.01).sum())
        row=[key,mat.name,len(objects),int(good.sum()),len(m.uv_layers),image.name if image else '',*dims,image.file_format if image else '',*dens,zero,','.join(sorted(set(n.interpolation for n in images))),len(images),round(area[good].sum()/2,2)]
        catalog.append(row)
    dots[key]=[len(objects),len(f),np.round(v.min(0),3).tolist(),np.round(v.max(0),3).tolist()]
np.savez(D/('blender%d.npz'%rev),**meshes)
(D/('mesh%d.json'%rev)).write_text(json.dumps(dots))
header=['网格或共享模板','材质','对象数','面数','UV层数','颜色图','宽','高','编码','密度P01 px/m','密度中位 px/m','密度P99 px/m','UV零面积面','采样','图片节点数','面积 m²']
save('materials',[header]+sorted(catalog))
print('visible meshes',len(refs),'instances',sum(r[0] for r in dots.values()),'triangles',sum(r[1]*r[0] for r in dots.values()))
print('materials',len({row[1] for row in catalog}),'maps',collections.Counter(row[14] for row in catalog),'images',collections.Counter(row[8] for row in catalog))
for r in catalog:
    if r[0] in ('Terrain','CY_Square_Paving','CY_Boundary_Road','CY_WestLabs_solar32','CY_Business_Study','Road_Asphalt','CY_Library_Louvers'):print(r)
def raymesh(name):
    return BVHTree.FromPolygons(meshes[name].tolist(),meshes[name+'_ix'].tolist(),all_triangles=True)
def sample(group,x,y):
    hit,n,i,d=group.ray_cast((x,y,8.4),(0,0,-1),22)
    return (round(hit.z,5),round(n.z,4)) if hit else ('','')
if rev==39:
    sets={k:raymesh(k) for k in ('CY_Bridge_asphalt27','CY_Bridge_pavers','CY_Bridge_slate','Terrain','Road_Asphalt','Road_Sidewalk','Road_Curb','Road_GardenEdge','Road_Marking')}
    rows=[['桥端','X','Y','横距','桥顶','桥顶法向Z','底面法向Z','引道网格','引道高程','地形','路桥高差']]
    for x,sg in [(-48,-1),(28,1)]:
        y=-28.55-.0061*(x+8)**2
        for delta in np.arange(-8.25,8.251,.125):
            deck,n=sample(sets['CY_Bridge_asphalt27' if abs(delta)<5.4 else 'CY_Bridge_pavers'],x-.002*sg,y+delta)
            soil,_=sample(sets['Terrain'],x+.002*sg,y+delta)
            bottom=sample(sets['CY_Bridge_slate'],x-.002*sg,y+delta)[1]
            other=[(k,sample(g,x+.002*sg,y+delta)[0]) for k,g in sets.items() if k.startswith('Road')]
            name,road=next(((k,z) for k,z in other if z!=''),('',soil))
            rows.append(['西' if sg<0 else '东',x,round(y+delta,4),delta,deck,n,bottom,name,road,soil,round(road-deck,4) if deck!='' else ''])
            if delta in (-7.,0.,7.):print(rows[-1])
    save('bridge',[*rows])

