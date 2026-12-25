"""Bake a closed, graded street circuit from the V33 roads and V34 campus GLB."""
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

# Intersections of consecutive tangents in campus east/north metres, followed
# by desired bend radius and local half-width. Short survey edges in trace()
# are references only. The racing line and its derivatives must be cyclic.
DESIGN = [
    (-22.5,391.1,0,6.85),
    # North: two different braking zones and a long opening exit.
    (-207.4,391.1,25,6.18),(-207,615.3,24,5.86),
    (-325.4,616,19.5,5.6),(-324.6,373.3,34,5.86),
    (-379,344,88,6.36),(-418,311,155,6.55),(-462,250,132,6.75),
    # Late west turn and left-right-left chicane before the library.
    (-501,177,19,6.45),(-428,177,24,6.14),(-406,191,21,6.03),
    (-381,176,28,6.15),(-285,176,28,6.56),(-256,139,20,6.10),
    (-290,111,85,6.27),(-312,77,116,6.5),(-324,30,130,6.55),
    (-320,-14,154,6.36),(-306,-53,106,6.24),
    # The two entries around the island are linked by a tightening arc.
    (-273,-88,27,6.04),(-271,-116,19,5.96),(-242,-112,23,6.02),
    (-202,-126,95,6.25),(-159,-128,130,6.43),(-120,-120,29,6.05),
    (-95,-78,80,5.97),(-53,-40,23,5.6),
    # Opposing curves on the bay, with a double apex at its north end.
    (-46,20,63,5.78),(-70,82,36,5.96),(-65,108,27,5.87),
    (-33,124,41,5.8),(12,122,23,5.95),(40,91,20,6.12),
    (21,32,55,6.04),(33,-33,25,5.72),(85,-54,51,6.1),
    (121,-45,87,6.31),(220,4,92,6.58),(256,3,72,6.38),
    # Late apex past the southern tip of the triangular island.
    (297,-11,18,6.27),(315,5,19,6.07),(299,70,76,5.77),
    (304,146,95,5.85),(302,262,24,6.43),
    # A long acceleration zone then a progressively faster stadium sweep.
    (508.4,261,27,6.61),(509.3,448,26,6.04),(482,468,36,5.96),
    # Lower approach at Gate 4. A single flowing direction change replaces
    # the short re-entrant point where the two model roads almost touch.
    (415,469,32,5.76),(392,482,23,5.88),(255,343,29,6.6),
    (214,375,105,6.76),(163,391.1,118,6.85)
]


def smooth_loop():
    from shapely import get_coordinates
    via = np.asarray(DESIGN)[:,:2]
    incoming = via - np.roll(via,1,axis=0)
    legs = np.linalg.norm(incoming,axis=1)
    incoming /= legs[:,None]
    outgoing = np.roll(incoming,-1,axis=0)
    turns = np.arccos(np.clip((incoming*outgoing).sum(axis=1),-1,1))
    tan = np.tan(.5*turns)
    cuts = np.asarray(DESIGN)[:,2]*tan
    for i,l in enumerate(legs):
        total = cuts[i-1]+cuts[i]
        if total > .985*l:
            cuts[i-1] *= .985*l/total
            cuts[i] *= .985*l/total
    path = []
    for i,b in enumerate(via):
        if cuts[i]<.001:
            path.append(b)
            continue
        u,v = incoming[i],outgoing[i]
        radius = cuts[i]/tan[i]
        side = np.sign(u[0]*v[1]-v[0]*u[1])
        normal = side*np.array([-u[1],u[0]])
        pivot = b-u*cuts[i]+normal*radius
        for t in np.linspace(0,turns[i],max(4,math.ceil(radius*turns[i]/.36)+1)):
            path.append(pivot + radius*(math.sin(t)*u-math.cos(t)*normal))
    def sample(line,spacing):
        at = np.linspace(0,line.length,round(line.length/spacing),endpoint=False)
        return get_coordinates(line_interpolate_point(line,at))
    # Spread the onset of steering across several metres, not a single panel.
    dense = sample(LinearRing(path),.25)
    line = LinearRing(gaussian_filter1d(dense,21,axis=0,mode='wrap'))
    center = sample(line,1.32)
    anchors = np.array([np.argmin(np.linalg.norm(center-b,axis=1)) for b in via])
    assert anchors[0]==0 and np.all(np.diff(anchors)>0)
    half = np.interp(np.arange(len(center)),anchors,np.asarray(DESIGN)[:,3],period=len(center))
    return center,gaussian_filter1d(half,11,mode='wrap')

def glb():
    data=(ROOT/'NJIT-34.glb').read_bytes()
    manifest=json.loads((ROOT/'assets/campus-v34/manifest.json').read_text())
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

def redistribute(center,half,alt):
    # Curvature controls how many panels each bend needs. Keep the grid at
    # 1.32 m, allow up to 2.55 m on straights and shorten sharp inside panels.
    from scipy.interpolate import CubicSpline
    delta=np.roll(center,-1,axis=0)-center
    lengths=np.linalg.norm(delta,axis=1)
    s=np.r_[0,np.cumsum(lengths)]
    tangent=delta/lengths[:,None]
    k=np.linalg.norm(tangent-np.roll(tangent,1,axis=0),axis=1)/lengths
    density=np.maximum(1/2.55,maximum_filter1d(k,5,mode='wrap')/.038)
    density[np.minimum(s[:-1],s[-1]-s[:-1])<64]=1/1.32
    density=gaussian_filter1d(density,1.9,mode='wrap')
    mass=np.r_[0,np.cumsum(lengths*(density+np.roll(density,-1))*.5)]
    at=np.interp(np.linspace(0,mass[-1],round(mass[-1]),endpoint=False),mass,s)
    data=np.column_stack((center,half,alt))
    cubic=CubicSpline(s,np.vstack([data,data[0]]),bc_type='periodic')
    p=cubic(at)
    return p[:,:2],p[:,2],p[:,3]


def directions(c):
    # Bisect the two unit headings even when the flanking panels differ in length.
    step=np.roll(c,-1,axis=0)-c
    forward=step/np.linalg.norm(step,axis=1)[:,None]
    tangent=forward+np.roll(forward,1,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    return np.column_stack((-tangent[:,1],tangent[:,0]))


def check_walls(center,half):
    assert 5.4<half.min() and half.max()<7.1
    normal=directions(center)
    lines=[]
    for sign in (-1,1):
        wall=center+sign*normal*half[:,None]
        line=LinearRing(wall)
        assert line.is_simple and LinearRing(wall+sign*.43*normal).is_simple
        lines.append(line)
        d=np.roll(wall,-1,axis=0)-wall
        l=np.linalg.norm(d,axis=1)
        u=d/l[:,None]
        angle=2*np.arcsin(np.linalg.norm(u-np.roll(u,1,axis=0),axis=1)*.5)
        radius=.5*(l+np.roll(l,1))/np.maximum(1e-8,angle)
        print('wall',sign,'min radius %.2f m, max turn %.2f deg'%(radius.min(),np.degrees(angle.max())))
        assert radius.min()>9 and np.degrees(angle.max())<3.1 and l.min()>.35
    assert lines[0].disjoint(lines[1])
    print('wall-to-wall width %.2f to %.2f m'%(2*half.min(),2*half.max()))

def bake(roads):
    pts,widths=trace(roads)
    paved=union_all([LineString([a,b]).buffer(w/2) for a,b,w in zip(pts,pts[1:],widths)])
    center,half=smooth_loop()
    def window(x,a,b,ease=14):
        t=np.clip(np.minimum(x-a,b-x)/ease,0,1)
        return t*t*(3-2*t)
    def nearest(x,y):return int(np.argmin(np.linalg.norm(center-[x,y],axis=1)))
    n=directions(center)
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
    def interp(v,t):return v*(1-t)+np.roll(v,-1,axis=0)*t
    for _ in range(3):
        lift=np.maximum(0,y+.052-alt)
        for t in [0,.25,.5,.75]:
            xy=interp(center,t)
            top=levels(xy,interp(n*half[:,None],t),np.ones(len(xy))).max(axis=0)
            deficit=top+.052-interp(alt,t)
            lift=np.maximum(lift,np.maximum(deficit,np.roll(deficit,1)))
        alt+=gaussian_filter1d(maximum_filter1d(lift,7,mode='wrap'),1.8,mode='wrap')
    center,half,alt=redistribute(center,half,alt)
    n=directions(center)
    # Recheck the final variable-length panels at all four quarter stations.
    z=levels(center,n,half).max(axis=0)
    clearance=float(np.min(alt-z))
    for t in (.25,.5,.75):
        ground_level=levels(interp(center,t),interp(n*half[:,None],t),np.ones(len(half))).max(axis=0)
        clearance=min(clearance,float(np.min(interp(alt,t)-ground_level)))
    def world(x,y,z,w):return [round(x+49,4),round(z,3),round(265-y,4),round(w,4)]
    rows=[world(*p,z,w) for p,z,w in zip(center,alt,half)]
    lengths=np.linalg.norm(np.roll(center,-1,axis=0)-center,axis=1)
    sectors=[0,nearest(-286,176),nearest(76,-50)]
    course=dict(sectors=sectors,points=rows)
    rounded=np.asarray(rows)
    check_walls(rounded[:,[0,2]],rounded[:,3])
    off=distance(points(center),paved)
    grade=abs((np.roll(alt,-1)-alt)/lengths)
    print('length %.2f m, sectors %s, %d samples, max road departure %.3f m, grade %.2f%%' %
          (lengths.sum(),sectors,len(rows),off.max(),grade.max()*100))
    print('gate 4', [rows[nearest(*p)] for p in [(506,342),(483,471),(406,473),(396,487),(322,414)]])
    print('largest lift', (alt-height(*center.T)).max(), 'min clearance', clearance)
    assert max(off)<12 and max(grade)<.11 and clearance>.012
    return course

# Replay the V33 planting seed. Hide complete plants in race mode only,
# including the trunks and crowns generated in different material batches.
def planting(course):
    import world as w, bay, halls30, mesh, architecture, cuiyuan, landmarks, lakeside, perimeter, places32, site32, precinct
    from scipy.spatial import cKDTree
    from PIL import Image
    rows=np.asarray(course['points'])
    tree=cKDTree(rows[:,[0,2]])
    ranges={}
    total=cleared=0
    def record(key,spans):
        nonlocal total,cleared
        if not spans:return
        pts=np.concatenate([mesh.buffers[mat][0][a:b] for mat,(a,b) in spans.items()])
        d,i=tree.query(pts[:,[0,1]]*[1,-1]+[49,265])
        total+=1
        if np.any((d<rows[i,3]+.65)&(pts[:,2]<rows[i,1]+4.55)):
            cleared+=1
            for mat,(a,b) in spans.items():
                intervals=ranges.setdefault(key+mat,[])
                if intervals and intervals[-1][1]==a:intervals[-1][1]=b
                else:intervals.append([a,b])
    def trace_tree(func,key):
        def plant(*args,**kwargs):
            before={mat:len(buf[0]) for mat,buf in mesh.buffers.items()}
            func(*args,**kwargs)
            spans={}
            for mat,(vertices,_,_) in mesh.buffers.items():
                j=before.get(mat,0)
                if j<len(vertices):spans[mat]=[j,len(vertices)]
            record('CY_'+key+'_',spans)
        return plant
    bay.tree=trace_tree(bay.tree,'Bay')
    bay.willows=trace_tree(bay.willows,'Bay')
    bay.crown=trace_tree(bay.crown,'Bay')
    halls30.tree=trace_tree(halls30.tree,'Clinic')
    site32.tree=trace_tree(site32.tree,'GateBank')
    site32.hedge=trace_tree(site32.hedge,'GateBank')
    w.paths={width:w.union_all(lines).buffer(width/2,quad_segs=3) for width,lines in w.roads.items()}
    w.street=w.union_all(list(w.paths.values()))
    import landscape
    w.surface()
    def additions():
        lakeside.build()
        return landmarks.build()|perimeter.build()|places32.build()
    architecture.build(lambda:cuiyuan.build(additions),landmarks)
    # Each landscape plant begins with the four trunk faces. Capture exactly
    # the vertex intervals up to the next plant, including secondary crowns.
    face=landscape.face
    spans={}
    last=None
    def traced_face(mat,verts,*args):
        nonlocal last
        if mat=='trunk' and last!='trunk':
            record('',spans)
            spans.clear()
        last=mat
        v=mesh.buffers[mat][0]
        current=spans.setdefault(mat,[len(v),len(v)])
        face(mat,verts,*args)
        current[1]=len(v)
    landscape.face=traced_face
    axis=[287.7,299.7,305.3,312.15,318.0,325.2,337.5,343.0,350.7,359.0]
    count=landscape.vegetation(None,Image.new('L',(1,1)),union_all(precinct.exclusions),axis)
    record('',spans)
    landscape.face=face
    checked=0
    for name,v,ix in glb():
        if name not in ranges:continue
        raw=np.array(mesh.buffers[name][0])
        assert len(raw)==len(v) and np.allclose(raw[:,[0,2,1]]*[1,1,-1],v,atol=.0012),(name,len(raw),len(v))
        checked+=1
    print('plants cleared',cleared,'of',total,'materials',len(ranges),'landscape',count)
    assert checked==len(ranges) and 0<cleared<total
    return ranges

if __name__=='__main__':
    course=bake(roads33())
    course['clearTrees']=planting(course)
    (ROOT/'course-njit.json').write_text(json.dumps(course,separators=(',',':'))+'\n')
