"""Review in Cycles without changing saved camera settings."""
from pathlib import Path
import bpy
from mathutils import Vector
s=bpy.context.scene
assert s.get('campus38_owned')
out=Path(__file__).resolve().parents[2]/'build38'
poses=[('drain',(619.6,-303.9,5.58),(617.75,-305.22,4.22),46),
       ('crossing',(-26.5,391.7,2.93),(-21,389.13,1.18),38),
       ('slope',(364.2,-77.3,5.2),(359.1,-71.14,2.36),39),
       ('arcade',(-47,548,4),(-46.9,538,.99),39)]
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
    s.cycles.samples=10
    s.cycles.max_bounces=3
    for title,where,target,lens in poses:
        view.location=where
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



