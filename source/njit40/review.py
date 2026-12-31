"""Review in Cycles without changing saved camera settings."""
from pathlib import Path
import bpy
from mathutils import Vector
s=bpy.context.scene
assert s.get('owned40')
out=Path(__file__).resolve().parents[2]/'build40'
poses=[
('west',(-65,-55,18),(-48,-38.31,.2),35),('east',(45,-52,16),(28,-36.46,.2),34),
('west-grade',(-37,-61,2.4),(-47,-38.31,.1),45),('east-grade',(15,-57,2.35),(27,-36.46,.1),42),
('deck',(-24,-35,2.12),(-42,-37.8,1),30),('taper',(93,-521,32),(78.13,-530.1,0),37),
('junction',(-305,352,33),(-319.98,374.35,1),36),('crossroad',(-133,-102,32),(-119.83,-120.04,.1),35),('surface',(-42,-41,1.74),(-45,-43.4,.1),42),
('teach',(-90,248,6),(-69,270,10),36),('roof',(-88,260,29),(-67,276,20),40),
('bank',(-28,-46,2.3),(-41,-36,-.25),42),
('bay',(-15.5,52,98),(-15.5,124,0),36),('top',(0,0,1640),(0,0,0),35),
('causeway-n',(-91,-145,35),(-119.83,-120,0),35),('causeway-s',(48,-539,26),(69.39,-512,0),35)]
if s.get('galleries40'):
    poses=[]
    for row,(x,a,b,h) in enumerate([(-41.25,229.31,270.85,7.33),(10.25,229.31,270.85,7.33),(-15.5,187.64,211.23,7.31),
       (-41.25,280.18,307.91,7.41),(10.25,280.18,307.91,7.41),(-41.25,317.29,346.32,7.41),(10.25,317.29,346.32,7.41),(-73.92,490.48,506.38,8.75)]):
        for sign,y in [(1,a),(-1,b)]:
            poses.append(('gallery-%02d-%s'%(row,'S' if sign>0 else 'N'),(x+(11 if x<0 else -11),y+sign*9,h+3.85),(x,y,h),34))
    for sign,x in [(1,-39.15),(-1,8.15)]:
        poses.append(('gallery-08-'+('W' if sign>0 else 'E'),(x+sign*9,251,10.4),(x,263.1,7.33),34))
    for sign,x,y in [(1,-119.83,-120.04),(-1,69.39,-512.)]:
        poses.append(('causeway-grade-'+('n' if sign>0 else 's'),(x+12,y-sign*14,2.4),(x,y,.2),35))
    del s['galleries40']
for i,item in enumerate(poses):
    if item[0] in ('gallery-00-S','gallery-01-S'):
        x=-41.25 if '00' in item[0] else 10.25
        poses[i]=(item[0],(x+.5 if x<0 else x-.45,243.1,10.5),(x,229.31,7.5),36)
if poses[0][0]=='west':
    poses.extend([('lake-road',(-54.8,-42.7,2.2),(-50.2,-37.2,.35),46),('asphalt',(-34.3,-36.9,1.91),(-36.7,-38,.71),50),('grass-detail',(-50.8,-49,1.05),(-49.8,-48.1,.08),48)])
selector=out/'poses.json'
if selector.exists():
    import json
    poses=json.loads(selector.read_text())
r=s.render
cam=s.camera
marker=next(m for m in s.timeline_markers if m.frame==s.frame_current)
view=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
s.collection.objects.link(view)
settings=(r.resolution_x,r.resolution_y,r.resolution_percentage,s.cycles.samples,r.filepath,r.image_settings.file_format,s.cycles.max_bounces)
try:
    marker.camera=view; s.camera=view
    r.resolution_x,r.resolution_y,r.resolution_percentage=920,550,100
    r.image_settings.file_format='PNG'
    s.cycles.samples=4
    s.cycles.transparent_max_bounces=12
    s.cycles.max_bounces=3
    for title,where,target,lens in poses:
        view.location=where
        view.data.type='ORTHO' if title=='top' else 'PERSP'
        view.data.ortho_scale=2112
        r.resolution_x,r.resolution_y=(1900,1900) if title=='top' else (1120,672)
        view.rotation_euler=(Vector(target)-view.location).to_track_quat('-Z','Y').to_euler()
        view.data.lens=lens
        view.data.clip_end=4200
        r.filepath=str(out/(title+'.png'))
        bpy.context.view_layer.update()
        bpy.ops.render.render(write_still=True)
        print(r.filepath)
finally:
    marker.camera=cam; s.camera=cam
    (r.resolution_x,r.resolution_y,r.resolution_percentage,s.cycles.samples,r.filepath,r.image_settings.file_format,s.cycles.max_bounces)=settings
    bpy.data.cameras.remove(view.data,do_unlink=True)



