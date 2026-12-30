"""Prepare ENU survey coordinates. Blender constructs the final cross-sections and instances."""
from pathlib import Path
import json,sys,math
import numpy as np
from scipy.spatial import cKDTree
import shapely as sh
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'build37'
OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'source/njit34'))
import course

def planting():
    # V24 landscape trunks have four quads with the base circle at grade - 41 cm.
    data={n:v[:,[0,2,1]]*[1,-1,1] for n,v,t in course.glb() if n in ('trunk','cherry','leaf','lime','fern','willow','pine')}
    p=data.pop('trunk').reshape(-1,4,4,3)
    foot=p[:,:,:2].reshape(-1,8,3)
    d=foot[:,1:,:2]-foot[:,:1,:2]
    xy=np.linalg.pinv(d)@(.5*np.sum(d*d,2,keepdims=True))
    xy=xy[:,:,0]+foot[:,0,:2]
    assert np.max(abs(np.linalg.norm(foot[:,:,:2]-xy[:,None],axis=2)-.24))<.002
    z=foot[:,0,2]+.41
    h=(p[:,0,2,2]-z)/.69
    assert np.max(abs(course.ground()(*xy.T)-z))<.003
    # Match the distinctive offset of the old top vertex to recover the species.
    labels=list(data)
    dist=np.empty((len(z),len(labels),2))
    for i,k in enumerate(labels):
        tree=cKDTree(data[k])
        for j,q in enumerate((2.35,2.8)):
            dist[:,i,j]=tree.query(np.c_[xy+h[:,None]/q*[.23,-.13],z+h])[0]
    assert dist.min(axis=(1,2)).max()<.004
    j=dist.reshape(len(z),-1).argmin(1)
    radius=h/np.where(j%2,2.8,2.35)
    course_rows=np.array(json.loads((ROOT/'course-njit.json').read_text())['points'])
    clearance=cKDTree(course_rows[:,[0,2]])
    dr,ii=clearance.query(xy*[1,-1]+[49,265])
    rng=np.random.default_rng(3701)
    rows=[]
    for i,(x,y) in enumerate(xy):
        kind=labels[j[i]//2]
        v={'cherry':0,'pine':3,'lime':1,'willow':4,'fern':2,'leaf':2}[kind]
        # Groups of ginkgo on avenues, flowering trees in compact lakeside stands.
        if v==2 and (i<20 or math.sin(.018*x+.012*y)>.71):v=1
        if v==4 and math.sin(.026*x-.012*y)>.76:v=0
        if i<20 and i%6 in (0,1):v=0
        r=radius[i]*rng.uniform(.93,1.015)
        size=h[i]*rng.uniform(.955,1.055)
        hide=dr[i] < course_rows[ii[i],3]+r*1.5+1.32
        rows.append((v,int(hide),x,y,z[i],r,size,rng.uniform(-math.pi,math.pi),*rng.uniform(-.041,.041,2)))
    print('Tree counts',np.bincount(np.array(rows)[:,0].astype(int)), 'race hidden',sum(a[1] for a in rows))
    return np.array(rows)

def tiles(shape):
    # Clip to the terrain's exact NW-SE diagonal, including the verge on grades.
    pts=np.arange(385*385).reshape(385,385)[:-1,:-1].ravel()
    vs=next(course.glb())[1][:,[0,2]]*[1,-1]
    tri=vs[(pts[:,None]+np.array([0,385,386,0,386,1])).reshape(-1,3)]
    shape=sh.set_precision(shape,.001)
    sh.prepare(shape)
    center=tri.mean(axis=1)
    selection=sh.contains_xy(shape.buffer(5,quad_segs=2),*center.T)
    cells=sh.polygons(tri[selection])
    inside=sh.contains_properly(shape,cells)
    border=cells[~inside & sh.intersects(shape,cells)]
    # Cut in local tiles so the clipper never has to traverse the whole road network per cell.
    mid=sh.get_coordinates(sh.centroid(border))
    keys=np.floor(mid/80).astype(int)
    chunks=[tri[selection][inside]]
    for a,b in np.unique(keys,axis=0):
        region=sh.clip_by_rect(shape,a*80-7,b*80-7,a*80+87,b*80+87)
        parts=sh.get_parts(sh.intersection(border[(keys==[a,b]).all(1)],sh.make_valid(region),grid_size=.001))
        parts=parts[sh.area(parts)>.0003]
        if len(parts):
            tris=sh.get_parts(sh.constrained_delaunay_triangles(parts))
            chunks.append(sh.get_coordinates(tris).reshape(-1,4,2)[:,:3])
    tris=np.round(np.concatenate(chunks),3)
    a,b,c=tris.transpose(1,0,2)
    area=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])
    tris[area<0]=tris[area<0,::-1]
    xy,idx=np.unique(tris[abs(area)>.0001].reshape(-1,2),axis=0,return_inverse=True)
    return xy,idx.reshape(-1,3)

def roads():
    routes=course.roads33()
    import world as w,perimeter as rim,lakeside
    from shapely import box,union_all,LineString,Point
    lanes=[(LineString(r),b) for b,r in routes]+rim.approach
    openland=w.boundary.buffer(1).difference(union_all([w.lake.buffer(.18),box(-48,-48,28,-12),rim.asphalt.buffer(.18),lakeside.road.buffer(4),rim.portals]))
    excl=union_all([p for _,p in w.buildings.values()]).buffer(.35)
    safe=openland.difference(excl)
    road=union_all([r.buffer(b/2,quad_segs=4) for r,b in lanes]).intersection(safe).simplify(.09)
    sh.prepare(road)
    (OUT/'lane.wkb').write_bytes(road.wkb)
    paths=union_all([r.buffer(b/2,quad_segs=3) for b,ls in w.roads.items() if b<5 for r in ls])
    major=union_all([r.buffer(b/2+1.76,quad_segs=4) for r,b in lanes if b>=7.9])
    sidewalk=union_all([paths,major,road.buffer(1.16,quad_segs=2)]).intersection(safe).difference(road).simplify(.095)
    # Close tiny pockets between adjacent pedestrian paths.
    sidewalk=sh.union_all([sh.Polygon(p.exterior,[r for r in p.interiors if sh.Polygon(r).area>11 or sh.Polygon(r).intersects(road.buffer(-.3))])
                           for p in sh.get_parts(sidewalk) if p.geom_type=='Polygon' and p.area>.4])
    result={'grid':next(course.glb())[1][:,[0,2,1]]*[1,-1,1]}
    for key,shape in [('Asphalt',road),('Sidewalk',sidewalk)]:
        vertices,ids=tiles(shape)
        result[key]=vertices
        result[key+'Faces']=ids
        print(key,len(vertices),len(ids),round(shape.area),'m2',flush=True)
    # Open dropped kerbs at path mouths. Skip road caps at protected areas.
    lines=[]
    edge=road.boundary.difference(union_all([safe.boundary.buffer(.22),paths.buffer(.17)]))
    for line in sh.get_parts(edge):
        if line.length<2.8:continue
        xy=np.asarray(line.simplify(.13).segmentize(3.25).coords)
        if len(xy)<2:continue
        delta=xy[1:]-xy[:-1]
        length=np.linalg.norm(delta,axis=1)
        if not length.min()>.0001:continue
        direction=delta/length[:,None]
        normal=direction[:,[1,0]]*[1,-1]
        i=length.argmax()
        if road.contains(Point((xy[i+1]+xy[i])*.5+.09*normal[i])):normal=-normal
        mid=np.vstack([normal[0],(normal[1:]+normal[:-1])*.5,normal[-1]])
        if np.allclose(xy[0],xy[-1]):mid[0]=mid[-1]=(normal[0]+normal[-1])*.5
        mid/=np.maximum((mid*mid).sum(1),.48)[:,None]
        lines.append(np.c_[xy,mid,np.full(len(xy),len(lines))])
    result['curb']=np.concatenate(lines)
    rims=[]
    garden=sidewalk.boundary.difference(road.buffer(.43)).difference(safe.boundary.buffer(.13))
    for line in sh.get_parts(garden):
        if line.length<12:continue
        xy=np.array(line.simplify(.14).segmentize(3.6).coords)
        d=np.diff(xy,axis=0)
        n=np.linalg.norm(d,axis=1)
        if n.min()<.001:continue
        normal=d[:,[1,0]]*[1,-1]/n[:,None]
        j=n.argmax()
        if sidewalk.contains(Point((xy[j]+xy[j+1])*.5+.075*normal[j])):normal=-normal
        mid=np.vstack([normal[0],(normal[1:]+normal[:-1])*.5,normal[-1]])
        rims.append(np.c_[xy,mid,np.full(len(xy),len(rims))])
    result['rim']=np.concatenate(rims)
    # Model the risers at pedestrian connections where the raised curb stops.
    breaks=road.boundary.intersection(paths.buffer(.22))
    returns=[]
    for line in sh.get_parts(breaks):
        if line.length<.1:continue
        xy=np.array(line.segmentize(1.4).coords)
        d=xy[1]-xy[0]
        if road.contains(Point(xy[:2].mean(0)+np.array([d[1],-d[0]])*.042)):xy=xy[::-1]
        returns.append(np.c_[xy,np.full(len(xy),len(returns))])
    result['returns']=np.concatenate(returns)
    trims=[];covers=[];cross=[]
    boundary=road.boundary
    candidates=[(-14,253),(294,174),(187,-14),(-232,-100),(-327,155),(-22.5,391.1),(-8.7,391.1),(-209,444),(-320,403),(-153,265),(306,397),(154,137),(-195,610),(-326,591)]
    for x,y in candidates:
        r,b=min(lanes,key=lambda it:it[0].distance(Point(x,y)))
        at=r.project(Point(x,y))
        if at<2 or r.length-at<2:continue
        a=np.array(r.interpolate(at).coords[0])
        d=np.array(r.interpolate(at+1).coords[0])-a
        d/=np.linalg.norm(d)
        if road.contains(Point(a).buffer(min(2.0,b*.42))):
            cross.append([*a,*d,b])
    for r,b in lanes:
        if r.length<30 or b<7.8:continue
        for i,t in enumerate(np.arange(6,r.length-5,8.4)):
            a=np.array(r.interpolate(t).coords[0])
            if not road.contains(Point(a).buffer(b*.455)) or any(np.linalg.norm(a-q[:2])<6 for q in cross):continue
            d=np.array(r.interpolate(t+1).coords[0])-a
            if np.linalg.norm(d)<.1:continue
            d/=np.linalg.norm(d)
            side=np.array([-d[1],d[0]])
            if all(abs(boundary.distance(Point(a+s*side*b*.5)))<.24 for s in (1,-1)):
                trims.append([*a,*d])
                if i%5==1:covers.append([*(a+side*(b*.5-.48)),*d])
    for k,l in [('zebra',cross),('paint',trims),('covers',covers)]:result[k]=np.array(l)
    print('Roadside', {k:len(a) for k,a in result.items()})
    return result

def materials():
    # Periodic procedural height fields baked into standard tangent normal and ORM maps.
    rng=np.random.default_rng(37)
    for k,scale in [('Asphalt',1),('Curb',.48),('Sidewalk',.56)]:
        n=128
        h=rng.normal(0,.09*scale,(n,n))
        x,y=np.indices((n,n))
        if k=='Sidewalk':h-=(np.minimum((x+(y//32%2)*32)%64,y%32)==0)*.24
        if k=='Curb':h-=((x%64)==0)*.18
        normal=np.dstack([np.roll(h,1,i)-np.roll(h,-1,i) for i in (1,0)]+[np.ones_like(h)])
        normal/=np.linalg.norm(normal,axis=2)[:,:,None]
        rough=np.dstack([np.ones_like(h),np.clip(.86+h,.5,1),np.zeros_like(h)])
        for name,pix in [('Normal',.5+.5*normal),('ORM',rough)]:
            Image.fromarray(np.uint8(255*pix)).save(OUT/(k+name+'.png'))
        if k=='Sidewalk':
            rgb=np.clip((1+h[:,:,None]*.76)*[191,181,163],0,255)
            Image.fromarray(np.uint8(rgb)).save(OUT/'Slabs.png')

if __name__=='__main__':
    materials()
    np.save(OUT/'trees.npy',planting())
    np.savez(OUT/'roads.npz',**roads())

