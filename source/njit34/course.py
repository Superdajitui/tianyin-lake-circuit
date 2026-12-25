"""Bake a closed, graded street circuit from the actual V33 road splines and GLB."""
import sys, json, struct, hashlib, math
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from shapely import LineString, LinearRing, union_all, points, distance, line_interpolate_point

ROOT = Path(__file__).resolve().parents[2]
for version in (24, 25, 26, 27, 28, 30, 32, 33):
    sys.path.insert(0, str(ROOT / 'source' / ('njit' + str(version))))

def roads33():
    import world, perimeter, lakeside, places32, sports32, site32, axis32
    for m in (perimeter, lakeside, places32, sports32, site32):
        m.grade()
    axis32.footways()
    return [(w, list(r.coords)) for w, lines in world.roads.items()
            if w >= 5 for r in lines if r.length > 0]

# Indices refer to V33's ordered road list after the site32 grading pass.
# Each pair of end indices is inclusive. The shared junction must coincide.
def trace(roads):
    pts, widths = [], []
    def join(i, a, b):
        w, road = roads[i]
        step = 1 if b > a else -1
        line = [road[j] for j in range(a, b+step, step)]
        if pts:
            assert math.dist(pts[-1], line[0]) < .02, (i, pts[-1], line[0])
        else:
            pts.append(line[0])
        pts.extend(line[1:])
        widths.extend([w]*(len(line)-1))
    # Start westbound in front of Cuiyuan. Four turns through the north dorms.
    join(15, 42, 37)
    join(33, 19, 15)
    join(35, 2, 0)
    join(34, 4, 0)
    join(15, 33, 21)
    join(71, 2, 0)
    # West carriageway, southern half of the small island, short link to the bay.
    join(49, 0, 2)
    join(70, 0, 16)
    join(57, 21, 22)
    join(57, 0, 9)
    join(47, 0, 7)
    join(14, 9, 1)
    join(53, 0, 11)
    join(94, 0, 4)
    join(54, 0, 13)
    # Southern and eastern edges of the triangular island. No east-bank detour.
    join(18, 15, 6)
    join(12, 0, 5)
    join(21, 0, 3)
    join(11, 6, 10)
    join(15, 69, 60)
    # East track perimeter, then the lower lane at the Gate 4 fork.
    join(28, 5, 1)
    join(27, 6, 18)
    join(13, 4, 0)
    join(15, 55, 42)
    assert pts[0] == pts[-1] and LinearRing(pts).is_simple
    return pts, widths

def smooth_loop(pts):
    # Remove short collinear survey splits before rounding a junction.
    via = np.asarray(LineString(pts).simplify(.52).coords)[:-1]
    path = []
    for i, b in enumerate(via):
        a, c = via[i-1], via[(i+1) % len(via)]
        la, lb = math.dist(b,a), math.dist(b,c)
        u, v = (b-a)/la, (c-b)/lb
        angle = math.acos(np.clip(np.dot(u,v), -1, 1))
        if angle < .02:
            path.append(b)
            continue
        tan = math.tan(angle*.5)
        # A fillet tangent to both legs. Limit the apex cut to ~2.6 m.
        radius = min(35, 2.62/(1-math.cos(angle*.5)), .48*min(la,lb)/tan)
        side = np.sign(u[0]*v[1]-v[0]*u[1])
        n = side*np.array([-u[1],u[0]])
        center = b - u*radius*tan + n*radius
        for t in np.linspace(0,angle,max(3,math.ceil(radius*angle/.42)+1)):
            path.append(center + radius*(math.sin(t)*u-math.cos(t)*n))
    line = LinearRing(path)
    p = line_interpolate_point(line, np.arange(0,line.length,.32))
    from shapely import get_coordinates
    trace = gaussian_filter1d(get_coordinates(p), 5.6, axis=0, mode='wrap')
    line = LinearRing(trace)
    result = get_coordinates(line_interpolate_point(line, np.linspace(0,line.length,round(line.length/1.32),endpoint=False)))
    assert LinearRing(result).is_simple
    return result

def glb():
    data=(ROOT/'NJIT-33.glb').read_bytes()
    manifest=json.loads((ROOT/'assets/campus-v33/manifest.json').read_text())
    assert hashlib.sha256(data).hexdigest()==manifest['sha256']
    end=20+struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:end])
    def array(i):
        a=doc['accessors'][i]
        v=doc['bufferViews'][a['bufferView']]
        return np.frombuffer(data, {5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],
                             count=v['byteLength']//(2 if a['componentType']==5123 else 4),
                             offset=end+8+v['byteOffset'])
    for m in doc['meshes']:
        p=m['primitives'][0]
        yield m['name'],array(p['attributes']['POSITION']).reshape((-1,3)),array(p['indices']).reshape((-1,3))

def ground():
    name,p,_=next(glb())
    assert name=='Terrain' and len(p)==385**2
    def sample(x,y):
        u,v=(x-p[0,0])*384/2048,(-y-p[0,2])*384/2048
        i,j=u.astype(int),v.astype(int)
        k=i+j*385
        a,b=u-i,v-j
        return (p[k,1]*(1-np.maximum(a,b))+p[k+386,1]*np.minimum(a,b)
                +p[k+1,1]*np.maximum(a-b,0)+p[k+385,1]*np.maximum(b-a,0))
    return sample

def bake(roads):
    pts,widths=trace(roads)
    route=LineString(pts)
    paved=union_all([LineString([a,b]).buffer(w/2) for a,b,w in zip(pts,pts[1:],widths)])
    center=smooth_loop(pts)
    from shapely import line_locate_point
    station=line_locate_point(route,points(center))
    old_s=np.cumsum(np.hypot(*np.diff(pts,axis=0).T))
    # The temporary barriers use some of the paved shoulders.
    half=gaussian_filter1d(np.where(np.asarray(widths)[np.searchsorted(old_s,station).clip(max=len(widths)-1)]>6,4.55,3.60),9,mode='wrap')
    def window(x,a,b,ease=14):
        t=np.clip(np.minimum(x-a,b-x)/ease,0,1)
        return t*t*(3-2*t)
    # Leave the projecting bay windows of the western dorms and the clinic trees clear.
    x,y=center.T
    dorm=window(y,384,531,21)*window(x,-330,-310,4)
    clinic=window(y,91,219,23)*window(x,290,318,5)
    center[:,0]-=1.28*dorm+.83*clinic
    half-=.36*dorm+.32*clinic
    def nearest(x,y):return int(np.argmin(np.linalg.norm(center-[x,y],axis=1)))
    def normals(c):
        tangent=np.roll(c,-1,0)-np.roll(c,1,0)
        tangent/=np.linalg.norm(tangent,axis=1)[:,None]
        return np.column_stack((-tangent[:,1],tangent[:,0]))
    n=normals(center)
    for s in [-1,1]:assert LinearRing(center+n*(half[:,None]+.43)*s).is_simple
    # Sample the GLB triangles, including the high-resolution repaved patches.
    height=ground()
    def levels(c,n,w):
        return np.stack([height(*(c+n*(w*u)[:,None]).T) for u in np.linspace(-1,1,13)])
    y=levels(center,n,half).max(axis=0)
    # The two bridge ends, lake terrace, and gate curb sit above the height field.
    x,north=center.T
    y+=.58*window(north,-62,2,20)*window(x,-78,58)
    y+=.38*window(north,90,142,16)*window(x,-74,46,15)
    y+=.16*window(north,449,515)*window(x,349,513)
    # Smooth the crest without burying the outside wheel. Test mid-panels too.
    alt=gaussian_filter1d(y,3,mode='wrap')+.082
    for _ in range(3):
        lift=np.maximum(0,y+.052-alt)
        for t in [0,.25,.5,.75]:
            def interp(v):return v*(1-t)+np.roll(v,-1,axis=0)*t
            xy=interp(center)
            top=levels(xy,interp(n*half[:,None]),np.ones(len(xy))).max(axis=0)
            deficit=top+.052-interp(alt)
            lift=np.maximum(lift,np.maximum(deficit,np.roll(deficit,1)))
        alt+=gaussian_filter1d(maximum_filter1d(lift,7,mode='wrap'),1.8,mode='wrap')
    def world(x,y,z,w):return [round(x+49,3),round(z,3),round(265-y,3),round(w,3)]
    rows=[world(*p,z,w) for p,z,w in zip(center,alt,half)]
    lengths=np.linalg.norm(np.roll(center,-1,axis=0)-center,axis=1)
    sectors=[0,nearest(-286,176),nearest(76,-50)]
    course=dict(sectors=sectors,points=rows)
    off=distance(points(center),paved)
    grade=abs((np.roll(alt,-1)-alt)/lengths)
    print('length %.2f m, sectors %s, %d samples, max road departure %.3f m, grade %.2f%%' %
          (lengths.sum(),sectors,len(rows),off.max(),grade.max()*100))
    print('gate 4', [rows[nearest(*p)] for p in [(506,342),(483,471),(406,473),(396,487),(322,414)]])
    print('largest lift', (alt-height(*center.T)).max(), 'min clearance', min(alt-y))
    assert max(off) < .1 and max(grade)<.11 and min(alt-y)>.02
    return course

# Replay the V33 planting seed and keep whole trees in the same state, from
# the whitewash on a trunk to the last leaf of its canopy.
def planting(course):
    import world as w, bay, halls30, mesh, architecture, cuiyuan, landmarks, lakeside, perimeter, places32
    from scipy.spatial import cKDTree
    rows=np.asarray(course['points'])
    tree=cKDTree(rows[:,[0,2]])
    ranges={}
    total=cleared=0
    def trace_tree(func,key):
        def plant(*args,**kwargs):
            nonlocal total,cleared
            before={mat:len(buf[0]) for mat,buf in mesh.buffers.items()}
            func(*args,**kwargs)
            spans={}
            for mat,(vertices,_,_) in mesh.buffers.items():
                j=before.get(mat,0)
                if j<len(vertices):spans[mat]=[j,len(vertices)]
            pts=np.concatenate([mesh.buffers[mat][0][a:b] for mat,(a,b) in spans.items()])
            d,i=tree.query(pts[:,[0,1]]*[1,-1]+[49,265])
            total+=1
            if np.any((d<rows[i,3]+.25)&(pts[:,2]<rows[i,1]+3.74)):
                cleared+=1
                for mat,span in spans.items():
                    ranges.setdefault('CY_'+key+'_'+mat,[]).append(span)
        return plant
    bay.tree=trace_tree(bay.tree,'Bay')
    bay.willows=trace_tree(bay.willows,'Bay')
    halls30.tree=trace_tree(halls30.tree,'Clinic')
    w.paths={width:w.union_all(lines).buffer(width/2,quad_segs=3) for width,lines in w.roads.items()}
    w.street=w.union_all(list(w.paths.values()))
    w.surface()
    def additions():
        lakeside.build()
        return landmarks.build()|perimeter.build()|places32.build()
    architecture.build(lambda:cuiyuan.build(additions),landmarks)
    checked=0
    for name,v,ix in glb():
        if name not in ranges:continue
        raw=np.array(mesh.buffers[name][0])
        assert len(raw)==len(v) and np.allclose(raw[:,[0,2,1]]*[1,1,-1],v,atol=.0012),name
        checked+=1
    print('trees cleared',cleared,'of',total,'materials',len(ranges))
    assert checked==len(ranges) and 0<cleared<total
    return ranges

if __name__=='__main__':
    course=bake(roads33())
    course['clearTrees']=planting(course)
    (ROOT/'course-njit.json').write_text(json.dumps(course,separators=(',',':'))+'\n')
