"""Build a single planar subdivision for every road material and every terrain facet."""
import sys,json
from pathlib import Path
import shapely as sh
from shapely import LineString,Point,box,union_all
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'build38'
OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'source/njit34'))
import course
GRID=.0005
KEYS=('Asphalt','Sidewalk','Curb','GardenEdge','Marking','Drain','Grille')
LEVELS=np.array([0,32,158,184,173,32,32,32,151]) # mm, index 0 is ground, 8 is the curb shoulder

def layout():
    routes=course.roads33()
    import world as w,perimeter as rim,lakeside
    lanes=[(LineString(r),b) for b,r in routes]+rim.approach
    # Surveyed facades do not include the projecting stairs at the north arcade.
    v,f=next((v,t) for n,v,t in course.glb() if n=='CY_NStreet_pavers')
    t=v[f][:,:,[0,2,1]]*[1,-1,1]
    t=t[np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2]>.001]
    stairs=union_all(sh.polygons(t[:,:,:2])).buffer(.04,quad_segs=1)
    buildings=union_all([p for _,p in w.buildings.values()]).buffer(.35,quad_segs=3)
    obstacle=union_all([buildings,stairs,box(-48,-48,28,-12)])
    land=w.boundary.buffer(1).difference(union_all([w.lake.buffer(.18),obstacle]))
    # Keep the original bridge and plaza, join approach roads to their true gate axes.
    gates=[]
    for j,(x,y,a,r,paired) in enumerate(rim.gates):
        f=rim.Front(x,y,0,a)
        gate=LineString([f.pt(0,v,0)[:2] for v in (-13,38 if j==1 else 15 if j in (0,4) else 6)])
        gates.append(gate.buffer(min(11,r*.56),cap_style='flat'))
    core=union_all([r.buffer(b/2,quad_segs=4) for r,b in lanes]).intersection(land)
    network=union_all([core,rim.asphalt,*gates,*[r.buffer(b/2,quad_segs=3) for r,b in rim.approach]])
    road=network.simplify(.035).difference(obstacle)
    paths=union_all([r.buffer(b/2,quad_segs=3) for b,ls in w.roads.items() if b<5 for r in ls])
    major=union_all([r.buffer(b/2+1.76,quad_segs=4) for r,b in lanes if b>=7.9])
    footprint=union_all([paths,major,core.buffer(1.16,quad_segs=2)]).simplify(.045)
    safe=land.difference(union_all([rim.portals,rim.asphalt.buffer(.29),lakeside.road.buffer(4)]))
    apron=footprint.intersection(safe)
    # Eliminate tiny orphan islands without independently simplifying shared edges.
    walk=union_all([p for p in sh.get_parts(apron.difference(road)) if p.area>.4])
    filled=union_all([walk,road])
    outer=union_all([sh.Polygon(p.exterior,[h for h in p.interiors if sh.Polygon(h).area>.45])
                     for p in sh.get_parts(filled) if p.geom_type=='Polygon'])
    walk=outer.difference(road).intersection(safe)
    mouths=paths.buffer(.15,quad_segs=2)
    curb=road.buffer(.20,quad_segs=3).intersection(walk).difference(mouths)
    bevel=road.buffer(.034,quad_segs=3).intersection(curb)
    edge=walk.difference(outer.buffer(-.105,quad_segs=2)).difference(road.buffer(.235,quad_segs=2))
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
            cross.append(a)
            n=int(b/.83)
            paint.extend(rect(a,d,3.34,.416,dw=.83*(j-(n-1)*.5)) for j in range(n))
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
            paint.append(rect(a,d,2.96,.118))
            if i%5==1 and r.length<1200:
                p=a+side*(b*.5-.48)
                cover=rect(p,d,.82,.44)
                if not road.contains(cover) or any(cover.distance(c)<.4 for c in covers):continue
                covers.append(cover)
                bars.extend(rect(p,d,.039,.35,dl=j*.085) for j in range(-4,5))
                bars.extend(rect(p,d,.82,.032,dw=j*.204) for j in [-1,1])
    shapes=[road,walk,curb,edge,union_all(paint).intersection(road),union_all(covers),union_all(bars),bevel]
    return [sh.set_precision(x,GRID) for x in shapes]

def tessellate(shapes):
    grid=next(course.glb())[1][:,[0,2]]*[1,-1]
    ii=np.arange(385**2).reshape(385,385)[:-1,:-1].ravel()
    cells=grid[ii[:,None]+[0,1,386,385]]
    hull=union_all(shapes[:2]).buffer(5,quad_segs=2)
    sh.prepare(hull)
    cells=cells[sh.contains_xy(hull,*cells.mean(1).T)]
    frame=sh.linestrings(cells[:,[0,1,2,0,3,2]])
    # Node all contacts once, including NW-SE terrain diagonals and inlaid paint.
    lines=sh.union_all([*frame,*[p.boundary for p in shapes]],grid_size=GRID)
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
    return pts*GRID,idx.reshape(-1,3),label[ix]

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
    # Preserve the exact tree moves and material names in the verified previous export.
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from unpack import read,restore,digest
    import gzip
    folder=ROOT/'assets/campus-v37'
    m=json.loads((folder/'manifest.json').read_text())
    layer=restore(gzip.decompress(b''.join((folder/file).read_bytes() for file,_,_ in m['parts'])))
    assert digest(layer)==m['layerSHA256']
    extras=read(layer)[0]['extras']
    (OUT/'moves.json').write_text(json.dumps(extras.pop('moves')))
    (OUT/'names.json').write_text(json.dumps(extras))

