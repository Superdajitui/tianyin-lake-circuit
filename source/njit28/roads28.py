"""Resolve gate apron, pavement and verge overlaps on the shared ground texture."""
import numpy as np
from shapely import LineString,Point,box,union_all
from PIL import Image
import world as w, precinct, perimeter, lakeside
from cykit import Front

checks={}
# In the old bake the verge of the long access road to Gate 5 covered all
# crossing streets. These samples are also checked against the exported file.
EAST=[(435.86,-170.32),(490.17,-212.35),(528.77,-242.21),
      (554.29,-261.63),(594.35,-290.35),(642,-312.65)]

def pave(pic,shade):
    from landscape import fill,xy,S
    global clearance
    precinct.pave(pic,shade)
    clearance=precinct.clearance
    # Unite road surfaces before applying them. Round caps fill the notch at
    # the end of a polyline and mitred verges cannot occlude a junction.
    roads=[(r,b) for b,ls in w.roads.items() if b>=5 for r in ls]
    lanes=union_all([r.buffer(b*.5,quad_segs=6) for r,b in roads]+
                    [r.buffer(b*.5,quad_segs=6) for r,b in perimeter.approach])
    # Connect each gate throat to its closest mapped inbound lane.
    for i,(x,y,a,r,paired) in enumerate(perimeter.gates):
        f=Front(x,y,0,a)
        p=Point(*f.pt(0,-16,0)[:2])
        ln,b=min(perimeter.approach,key=lambda it:it[0].distance(p))
        q=ln.interpolate(ln.project(p))
        throat=LineString([(x,y),f.pt(0,-11,0)[:2],q.coords[0]])
        lanes=lanes.union(throat.buffer(min(5.5,b*.56),quad_segs=5))
    # The marked ring and causeway have independent striping. Never restore
    # the old surface below the raised bridge, even from a cached approach.
    protect=union_all([perimeter.asphalt,lakeside.road.buffer(3.92),
                       box(-48,-48,28,-12),w.lake])
    bed=lanes.difference(protect)
    # Store a crop of each gate's markings, then put back the paint alone.
    # The base road albedo remains continuous across the entire throat.
    paint=[]
    for x,y,_,_,_ in perimeter.gates:
        a,b=xy(x-22,y+22)
        tile=pic.crop((a,b,a+S*44,b+S*44))
        rgb=np.asarray(tile)
        markings=(rgb[:,:,0]>235)&(rgb[:,:,1]>211)&(rgb[:,:,2]<230)
        paint.append((tile,(a,b),Image.fromarray(markings.astype('uint8')*255)))
    # Join any sidewalks obscured specifically by the outer grass band.
    paths=union_all([g for width,g in w.paths.items() if width<5])
    dry=paths.intersection(perimeter.verges.buffer(4.22)).difference(protect)
    fill(pic,dry,'#c5bcab')
    # Retain the five internal crossings from the original landscape bake.
    for x,y in [(-14,253),(294,174),(187,-14),(-232,-100),(-327,155)]:
        p=Point(x,y)
        r=min(roads,key=lambda it:it[0].distance(p))[0]
        q=r.interpolate(r.project(p))
        bed=bed.difference(q.buffer(3.42))
    def gaps():
        broken=0
        for r,b in roads:
            for a in (0,r.length):
                p=r.interpolate(a)
                if not w.boundary.contains(p) or protect.distance(p)<2:continue
                for t in (.35,1.45,2.85,4.45,6.05):
                    q=r.interpolate(t if not a else max(0,a-t))
                    if not bed.contains(q):continue
                    rgb=pic.getpixel(xy(q.x,q.y))
                    if rgb[0]>132 or rgb[1]-rgb[2]>18:broken+=1
        return broken
    before=gaps()
    fill(pic,bed,'#60676a')
    after=gaps()
    for tile,pt,mask in paint:pic.paste(tile,pt,mask)
    assert after==0, ('blocked road samples',after)
    assert all(pic.getpixel(xy(x,y))[0]<133 for x,y in EAST[:-1])
    for x in range(-32,13,3):
        for y in range(-39,-18,2):
            r,g,b=pic.getpixel(xy(x,y))
            assert b-r>32 and g-r>26,('bridge channel',x,y,r,g,b)
    checks.update(roadLines=len(roads),before=before,after=after,channelSamples=165)
    print('Road continuity:',checks)

