"""Replot the original sign artwork from source glyphs and vector commands."""
import sys,math,json,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'build40'
sys.path.insert(0,str(R/'source/njit34'))
import course
course.roads33()
import bay,mesh,precinct,world,architecture,cuiyuan,landmarks,perimeter,lakeside,places32,academic32,cykit,nkit
from shapely import union_all
from PIL import Image,ImageFont,ImageDraw
world.paths={width:union_all(lines).buffer(width/2,quad_segs=3) for width,lines in world.roads.items()}
world.street=union_all(list(world.paths.values()))
world.surface()
def additions():
    lakeside.build()
    return landmarks.build()|perimeter.build()|places32.build()
architecture.build(lambda:cuiyuan.build(additions),landmarks)
print('labels',len(nkit.signs),'tiles',len(cykit.tiles))
print(list(cykit.tiles)[:16])
groups={}
for key,(v,uv,faces) in mesh.buffers.items():
    if not key.endswith(('Signs','Atlas')):continue
    slots=nkit.signs if key.endswith('Signs') else cykit.tiles
    bins={}
    for j in range(0,len(uv),4):
        xy=np.array(uv[j:j+4])*2048
        cx,cy=xy.mean(0)
        item=min(slots,key=lambda k:np.linalg.norm(np.array([cx,cy])-np.array(slots[k]).mean(0)*2048))
        bins[repr(item)]=[item,slots[item]]
    groups[key]=list(bins.values())
(D/'labels.json').write_text(json.dumps(groups,ensure_ascii=False),encoding='utf8')
print('groups',len(groups))
