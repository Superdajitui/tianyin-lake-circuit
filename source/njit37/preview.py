"""Review in Cycles without changing saved camera settings."""
from pathlib import Path
import bpy
from mathutils import Vector
s=bpy.context.scene
assert s.get('campus37_owned')
out=Path(__file__).resolve().parents[2]/'build37'
poses=[('avenue',(-19.3,275.1,6.6),(-21,304,5.45),37),
       ('crossing',(-36,384,7.4),(-18,395,1.6),41),
       ('lake',(54,49,72),(-58,72,3),36)]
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
    bpy.data.objects.remove(view,do_unlink=True)

