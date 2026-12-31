"""Review in Cycles without changing saved camera settings."""
from pathlib import Path
import bpy
from mathutils import Vector
s=bpy.context.scene
assert s.get('campus39_owned')
out=Path(__file__).resolve().parents[2]/'build39'
poses=[('bay',(-15.5,52,98),(-15.5,124,0),36),('teach',(-90,248,6),(-69,270,10),36),('top',(0,0,1640),(0,0,0),35),('canopy',(-52,131,4),(-31,155,6),35)]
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
        r.resolution_x,r.resolution_y=(1900,1900) if title=='top' else (1280,768)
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



