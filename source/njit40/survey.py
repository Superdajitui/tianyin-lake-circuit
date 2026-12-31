"""Build a single planar subdivision for every road material and every terrain facet."""
import sys,json
from pathlib import Path
import math
import shapely as sh
from shapely import LineString,Point,box,union_all
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'build40'
OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'source/njit34'))
import course
sys.path.insert(0,str(ROOT/'source/njit40'))
from datum import ease,cy
GRID=.0005
KEYS=('Asphalt','Sidewalk','Curb','GardenEdge','Marking','Drain','Grille')
LEVELS=np.array([0,32,158,184,173,32,32,32,151]) # mm, index 0 is ground, 8 is the curb shoulder

def around(poly,r=.99,round_tip=.16):
    # Close reentrant kerb corners and trim projecting points on both verges.
    return poly.buffer(r,quad_segs=6).buffer(-r-round_tip,quad_segs=6).buffer(round_tip,quad_segs=5).simplify(.014,preserve_topology=True)
def transitions(lines):
    from shapely.ops import substring
    shapes=[]
    for xy,arms in json.loads((OUT/'nodes.json').read_text()):
        if len(arms)!=2 or min(a[2] for a in arms)<5:continue
        (p,i,b),(_,_,w)=sorted(arms,key=lambda r:r[2])
        if w<=b:continue
        r=lines[i][0];t=r.project(Point(*xy))
        sign=1 if r.project(Point(*p))>t else -1
        L=min(max((w-b)*4.4,7.5),r.length-t if sign>0 else t)
        if L<1:continue
        steps=np.linspace(0,L,18)
        pts=np.array([r.interpolate(max(0,t+sign*d)).coords[0] for d in steps])
        normal=np.gradient(pts,axis=0)[:,::-1]*[-1,1]
        normal/=np.maximum(1.e-7,np.linalg.norm(normal,axis=1))[:,None]
        shift=normal*((w+(b-w)*ease(steps/L))*.5)[:,None]
        shapes.append(sh.Polygon(np.vstack((pts+shift,(pts-shift)[::-1]))).buffer(0))
    return union_all(shapes)
def section(x):
    if x< -48:
        t=(-48-x)/13.83
        y=cy(-48)+.488*(x+48)+(-45.89-cy(-48)+.488*13.83)*ease(t)
    elif x>28:
        t=(x-28)/15
        y=cy(28)-.4392*(x-28)+(-39.38-cy(28)+.4392*15)*ease(t)
    else:y=cy(x);t=0
    return y,5.4-1.4*ease(t),8.3-2.54*ease(t)
def ribbon(start,end,s0,s1):
    keys=[start]+list(range(math.floor(start)+1,math.ceil(end)))+[end]
    return sh.Polygon([(x,section(x)[0]+s0(*section(x)[1:])) for x in keys]+[(x,section(x)[0]+s1(*section(x)[1:])) for x in keys[::-1]])
def layout():
    routes=course.roads33()
    import world as w,perimeter as rim,lakeside
    lanes=[(LineString(r),b) for b,r in routes]+rim.approach
    # Move each side junction out of the span itself. Preserve the next
    # original intersection and the complete remaining centreline.
    lanes[14]=(LineString(routes[14][1][3:]),8)
    lanes[18]=(LineString(routes[18][1][:-3]+[(43,-39.38)]),8)
    lanes[53]=(LineString([(-55.8,-42.56),(-55,-36),(-52.6,-30.2),(-51.7,-23.8),(-49.35,-15.4)]+routes[53][1][3:]),5.5)
    lanes[54]=(LineString(routes[54][1][:-2]+[(31.25,-16),(32.7,-24.4),(35.3,-31),(36.8,-38.3)]),5.5)
    join=transitions(lanes+[(r,b) for _,r,b in rim.roads])
    # Surveyed facades do not include the projecting stairs at the north arcade.
    v,f=next((v,t) for n,v,t in course.glb() if n=='CY_NStreet_pavers')
    t=v[f][:,:,[0,2,1]]*[1,-1,1]
    t=t[np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2]>.001]
    stairs=union_all(sh.polygons(t[:,:,:2])).buffer(.04,quad_segs=1)
    buildings=union_all([p for _,p in w.buildings.values()]).buffer(.35,quad_segs=3)
    obstacle=union_all([buildings,stairs,box(-48,-48,28,-22)])
    land=w.boundary.buffer(1).difference(union_all([w.lake.buffer(.18),obstacle]))
    # Keep the original bridge and plaza, join approach roads to their true gate axes.
    gates=[]
    for j,(x,y,a,r,paired) in enumerate(rim.gates):
        f=rim.Front(x,y,0,a)
        gate=LineString([f.pt(0,v,0)[:2] for v in (-13,38 if j==1 else 15 if j in (0,4) else 6)])
        gates.append(gate.buffer(min(11,r*.56),cap_style='flat'))
    core=union_all([r.buffer(b/2,quad_segs=4) for r,b in lanes]).intersection(land)
    network=union_all([core,rim.asphalt,*gates,*[r.buffer(b/2,quad_segs=3) for r,b in rim.approach]])
    corridor=ribbon(-48.5,28.5,lambda b,w:-w-.2,lambda b,w:w+.17)
    heading=ribbon(-61.83,43,lambda b,w:-b,lambda b,w:b)
    whole=ribbon(-61.83,43,lambda b,w:-w,lambda b,w:w)
    road=around(network.union(join).union(heading),1.18,.24).difference(obstacle)
    # Preserve the exact deck polygon independently of junction rounding.
    road=road.difference(corridor).union(heading)
    # Remove the whole lake-front link, including the two curved mouths.
    # The plaza and the independent temporary race strip have different meshes.
    cut=box(-59.3,114.70,29.1,130.10)
    road=road.difference(cut).buffer(-.31,quad_segs=5).buffer(.31,quad_segs=5).simplify(.006).difference(corridor).union(heading)
    # Round the branch mouths again after clipping against the span. The centre
    # of the bridge is a protected section with surveyed X stations.
    span=ribbon(-48,28,lambda b,w:-w-.21,lambda b,w:w+.21)
    road=around(road,1.29,.19).difference(span).union(heading).difference(cut)
    paths=union_all([r.buffer(b/2,quad_segs=3) for b,ls in w.roads.items() if b<5 for r in ls])
    paths=paths.difference(box(-52,-48,32,-19))
    major=union_all([r.buffer(b/2+1.76,quad_segs=4) for r,b in lanes if b>=7.9])
    footprint=union_all([paths,major,core.buffer(1.16,quad_segs=2)]).simplify(.045)
    # The old fixed offset curb strips had no information about T junctions.
    # Repartition the causeway and perimeter from the actual vehicle contour.
    outer_strip=rim.asphalt.buffer(1.75,quad_segs=4).difference(buildings)
    safe=land.difference(rim.portals).union(outer_strip)
    footprint=footprint.union(lakeside.road.buffer(5.28,quad_segs=4)).union(outer_strip)
    apron=around(footprint.union(join.buffer(1.64)).union(whole),1.22,.26).intersection(safe).union(whole)
    apron=apron.difference(cut.buffer(.04,quad_segs=1)).difference(corridor).union(whole)
    # Maintain a connected footway around the backs of both bridge returns.
    # Blend into the existing verges just beyond the rail posts on land.
    ends=sh.union_all([box(-68,-55,-48,-13),box(28,-51,47,-13)])
    ends=ends.union(box(-52,-28.6,-39,-10)).union(box(23,-26.5,33,-11)).difference(span)
    strip=road.buffer(1.32,quad_segs=7).intersection(ends).difference(buildings)
    apron=around(apron.union(strip),1.02,.23).difference(span).union(whole).difference(cut)
    trees=json.loads((OUT/'accepted.json').read_text())
    probe=sh.STRtree([apron,road])
    near=set(probe.query(sh.points([t[2][:2] for t in trees]),predicate='dwithin',distance=1.25)[0].tolist())
    wells=union_all([Point(*p[:2]).buffer(max(.36,.224*sc[0]+.18),quad_segs=6) for i,(_,_,p,sc,*_) in enumerate(trees) if i in near])
    road=road.difference(wells);apron=apron.difference(wells)
    # Eliminate tiny orphan islands without independently simplifying shared edges.
    walk=union_all([p for p in sh.get_parts(apron.difference(road)) if p.area>.4])
    filled=union_all([walk,road])
    outer=union_all([sh.Polygon(p.exterior,[h for h in p.interiors if sh.Polygon(h).area>.45])
                     for p in sh.get_parts(filled) if p.geom_type=='Polygon'])
    walk=outer.difference(road).intersection(safe.union(whole).union(ends)).difference(wells)
    mouths=paths.buffer(.15,quad_segs=2).difference(ends)
    curb=road.buffer(.20,quad_segs=3).intersection(walk).difference(mouths)
    bevel=road.buffer(.034,quad_segs=3).intersection(curb)
    edge=walk.difference(outer.buffer(-.105,quad_segs=2)).difference(road.buffer(.235,quad_segs=2)).difference(whole.buffer(.15))
    boundary=road.boundary
    sh.prepare(road)
    cross=[];paint=[];covers=[];bars=[]
    def rect(a,d,l,b,dl=0,dw=0):
        s=np.array([-d[1],d[0]])
        return sh.Polygon([a+d*(x*l+dl)+s*(y*b+dw) for x,y in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
    candidates=[(-14,253),(294,174),(187,-14),(-232,-100),(-327,155),(-22.5,391.1),(-8.7,391.1),(-209,444),(-320,403),(-153,265),(306,397),(154,137),(-195,610),(-326,591)]
    for x,y in candidates:
        r,b=min(lanes,key=lambda it:it[0].distance(Point(x,y)))
        at=r.project(Point(x,y))
        if at<2 or r.length-at<2:continue
        a=np.array(r.interpolate(at).coords[0])
        d=np.array(r.interpolate(at+1).coords[0])-a
        d/=np.linalg.norm(d)
        if road.contains(Point(a).buffer(min(2.0,b*.42))):
            n=int(b/.83)
            stripes=[rect(a,d,3.34,.416,dw=.83*(j-(n-1)*.5)) for j in range(n)]
            if all(road.covers(p) for p in stripes):cross.append(a);paint.extend(stripes)
    for r,b in lanes+[(r,b) for _,r,b in rim.roads]:
        if r.length<30 or b<7.8:continue
        for i,t in enumerate(np.arange(6,r.length-5,8.4)):
            a=np.array(r.interpolate(t).coords[0])
            if not road.contains(Point(a).buffer(b*.455)) or any(np.linalg.norm(a-q)<6 for q in cross):continue
            d=np.array(r.interpolate(t+1).coords[0])-a
            if np.linalg.norm(d)<.1:continue
            d/=np.linalg.norm(d)
            side=np.array([-d[1],d[0]])
            if not all(boundary.distance(Point(a+s*side*b*.5))<.24 for s in (1,-1)):continue
            stripe=rect(a,d,2.96,.118)
            if not road.contains(stripe) or stripe.intersects(whole) or any(stripe.distance(q)<.18 for q in paint[-10:]):continue
            paint.append(stripe)
            if i%5==1 and r.length<1200:
                p=a+side*(b*.5-.48)
                cover=rect(p,d,.82,.44)
                if not road.contains(cover) or any(cover.distance(c)<.4 for c in covers):continue
                covers.append(cover)
                bars.extend(rect(p,d,.039,.35,dl=j*.085) for j in range(-4,5))
                bars.extend(rect(p,d,.82,.032,dw=j*.204) for j in [-1,1])
    # Edge stripes and centre dashes are inlaid, following the bend. No decals.
    for sign in [-1,1]:
        paint.append(ribbon(-47.6,27.6,lambda b,w:sign*5.00,lambda b,w:sign*5.14))
    for x in range(-39,20,6):
        paint.append(ribbon(x,x+3,lambda b,w:-.082,lambda b,w:.082))
    for x in [-44.5,24.5]:
        for i in range(12):
            t=-4.67+.81*i
            paint.append(ribbon(x-1.57,x+1.57,lambda b,w:t,lambda b,w:t+.39))
    shapes=[road,walk,curb,edge,union_all(paint).intersection(road),union_all(covers),union_all(bars),bevel]
    def surfaces(g):
        polygons=[p for p in sh.get_parts(g) if p.geom_type=='Polygon' and p.area>0]
        return sh.set_precision(sh.MultiPolygon(polygons),GRID)
    return [surfaces(x) for x in shapes]

def tessellate(shapes):
    grid=next(course.glb())[1][:,[0,2]]*[1,-1]
    ii=np.arange(385**2).reshape(385,385)[:-1,:-1].ravel()
    cells=grid[ii[:,None]+[0,1,386,385]]
    hull=union_all(shapes[:2]).buffer(5,quad_segs=2)
    sh.prepare(hull)
    cells=cells[sh.contains_xy(hull,*cells.mean(1).T)]
    frame=sh.linestrings(cells[:,[0,1,2,0,3,2]])
    # Node all contacts once, including NW-SE terrain diagonals and inlaid paint.
    section_lines=sh.linestrings([[(x,-48),(x,-12)] for x in range(-48,29)])
    lines=sh.union_all([*section_lines,*frame,*[p.boundary for p in shapes]],grid_size=GRID)
    regions=sh.get_parts(sh.polygonize(sh.get_parts(lines)))
    xy=sh.get_coordinates(sh.point_on_surface(regions))
    label=np.zeros(len(xy),dtype='i1')
    for i,shape in enumerate(shapes,1):
        sh.prepare(shape)
        label[sh.contains_xy(shape,*xy.T)]=i
    regions=regions[label>0];label=label[label>0]
    pieces,ix=sh.get_parts(sh.constrained_delaunay_triangles(regions),return_index=True)
    xy=sh.get_coordinates(pieces).reshape(-1,4,2)[:,:3]
    a,b,c=xy.transpose(1,0,2)
    area=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])
    xy[area<0]=xy[area<0,::-1]
    assert np.all(abs(area)>1.e-10)
    pts,idx=np.unique(np.rint(xy.reshape(-1,2)/GRID).astype('i'),axis=0,return_inverse=True)
    # Snap to the precision that will actually be stored by Blender. At the
    # perimeter even a 0.04 mm rounding difference can invert a sliver.
    xy=pts*GRID;faces=idx.reshape(-1,3)
    def det(xy,f):
        a,b,c=xy.astype('f').astype(float)[f].transpose(1,0,2)
        return (b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
    for face in faces[det(xy,faces)<=0]:
        for j in face:
            hood=faces[np.any(faces==j,axis=1)]
            v=xy[j].copy()
            for shift in [[GRID,0],[-GRID,0],[0,GRID],[0,-GRID]]:
                xy[j]=v+shift
                if det(xy,hood).min()>1.e-7:break
            else:
                xy[j]=v
                continue
            break
    assert det(xy,faces).min()>0
    return xy,faces,label[ix]

def sections(xy,faces,labels):
    # Each oriented halfedge has at most one reverse neighbour. Connect levels once.
    elev=np.broadcast_to(LEVELS[labels,None],faces.shape).copy()
    shoulder=labels==8
    toe=np.zeros(len(xy),bool)
    toe[faces[labels==1]]=True
    lip=(labels==3)|shoulder
    # Taper to the sidewalk datum at curb returns to avoid crossed risers.
    shared=np.zeros(len(xy),bool)
    shared[faces[np.isin(labels,[2,4])]]=True
    elev[lip]=np.where(toe[faces[lip]],np.where(shared[faces[lip]],158,151),184)
    labels[shoulder]=3
    a,b=faces.ravel(),np.roll(faces,-1,axis=1).ravel()
    z,w=elev.ravel(),np.roll(elev,-1,axis=1).ravel()
    key=a*len(xy)+b; reverse=b*len(xy)+a
    order=np.argsort(key)
    assert np.diff(key[order]).min()>0
    back=order[np.searchsorted(key[order],reverse).clip(max=len(order)-1)]
    outside=key[back]!=reverse
    low=np.where(outside,0,w[back]);other=np.where(outside,0,z[back])
    assert not np.any((z-low)*(w-other)<0)
    # Upper pavement closes downwards. CCW top has its exterior on the right.
    hi=a*1000+z;last=b*1000+w
    foot=a*1000+low;end=b*1000+other
    edgekind=np.repeat(labels,3)
    result={}
    for k,name in enumerate(KEYS,1):
        use=edgekind==k
        f=faces[labels==k]*1000+elev[labels==k]
        riser=np.column_stack((hi,foot,end))[use&(z>low)]
        second=np.column_stack((hi,end,last))[use&(w>other)]
        unique,t=np.unique(np.vstack([f,riser,second]),return_inverse=True)
        result[name]=np.c_[xy[unique//1000],(unique%1000)*.001]
        result[name+'Faces']=t.reshape(-1,3)
        print(name,len(unique),len(f),len(riser)+len(second),'walls')
    assert np.all([np.isfinite(v).all() for v in result.values()])
    return result

if __name__=='__main__':
    shapes=layout()
    print('Road, path, curb, edge, paint, drain, grille, bevel m²',np.round(sh.area(shapes),1),flush=True)
    xy,f,k=tessellate(shapes)
    np.savez(OUT/'graph.npz',xy=xy,f=f,k=k)
    print('Unified vertices, triangles',len(xy),len(f),flush=True)
    roads=sections(xy,f,k)
    roads['grid']=next(course.glb())[1][:,[0,2,1]]*[1,-1,1]
    np.savez(OUT/'roads.npz',**roads)
