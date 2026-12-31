"""Read V38 objects only, in world metres, including planting batches."""
import bpy, numpy as np,json,collections
from pathlib import Path
s=bpy.context.scene
D=Path(__file__).resolve().parents[2]/'build39'
D.mkdir(exist_ok=True)
print(bpy.data.filepath,'units',s.unit_settings.scale_length,'objects',len(s.objects))
print([(c.name,len(c.objects)) for c in bpy.data.collections if c.name.startswith(('Campus','Backup'))])
meta={};out={};plants=[]
for o in s.objects:
 if o.type!='MESH' or not o.visible_get() or o.name.startswith('V37_'):continue
 if bpy.data.collections['Campus_Trees'] in o.users_collection:
    plants.append([o.name,o.data.name,list(o.location),list(o.scale),list(o.rotation_euler),o['raceHide']])
    continue
 m=o.data;k=o.name
 def get(seq,prop,n,t):
    a=np.empty(len(seq)*n,dtype=t);seq.foreach_get(prop,a);return a.reshape(-1,n)
 v=get(m.vertices,'co',3,'f')
 w=np.asarray(o.matrix_world)
 v=np.float32(v@w[:3,:3].T+w[:3,3])
 m.calc_loop_triangles()
 out[k]=v
 out[k+'_ix']=get(m.loop_triangles,'vertices',3,'i')
 meta[k]=[len(v),len(m.loop_triangles),np.round(v.min(0),2).tolist(),np.round(v.max(0),2).tolist(),o.active_material.name,len(m.uv_layers)]
print('trees',collections.Counter(t[1] for t in plants))
print('legacy',len([(k,m[0]) for k,m in meta.items() if m[4].startswith('Mat_Tree') or k.endswith(('bark','trunk','stalk','branch'))]))
print('geo',len(meta),sum(q[1] for q in meta.values()))
np.savez(D/'scene.npz',**out)
(D/'objects.json').write_text(json.dumps(meta))
(D/'trees.json').write_text(json.dumps(plants))

