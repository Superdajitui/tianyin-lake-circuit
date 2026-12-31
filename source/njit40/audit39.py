"""Read only. Measure the top faces read through MCP against their design centrelines."""
from pathlib import Path
import sys,math,numpy as np,shapely as sh,csv,json,collections
R=Path(__file__).resolve().parents[2];D=R/'build40'
sys.path.insert(0,str(R/'source/njit34'))
import course
A=np.load(D/'blender39.npz')
def top(name):
    v=A[name];q=v[A[name+'_ix']]
    n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
    return sh.polygons(q[n[:,2]>0,:,:2])
def save(name,rows):
    with (D/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
def measure():
    routes=course.roads33()
    import world as w,perimeter as rim
    car=[(sh.LineString(v),b) for b,v in routes]+rim.approach+[(line,b) for _,line,b in rim.roads]
    ped=[(p,b) for b,ls in w.roads.items() if b<5 for p in ls]
    lines=car+ped
    # Split all true intersections, including centreline crossovers without source vertices.
    nodes=collections.defaultdict(dict)
    segs=sh.get_parts(sh.node(sh.MultiLineString([line for line,b in lines])))
    tree=sh.STRtree([line for line,_ in lines])
    for seg in segs:
        for a,b in zip(seg.coords, list(seg.coords)[1:]):
            if math.dist(a,b)<.001:continue
            i=tree.nearest(sh.Point((np.array(a)+b)*.5))
            for p,q in [(a,b),(b,a)]:
                nodes[tuple(np.round(p,3))][tuple(np.round(q,3))]=(int(i),float(lines[i][1]))
    veh=sh.coverage_union_all(np.concatenate([top('Road_'+k) for k in ('Asphalt','Drain','Grille','Marking')]))
    veh=sh.simplify(veh,.014)
    corners=[]
    for ring in sh.get_rings(sh.get_parts(sh.orient_polygons(veh))):
        xy=sh.get_coordinates(ring)[:-1]
        for i,p in enumerate(xy):
            u=p-xy[i-1];v=xy[(i+1)%len(xy)]-p
            theta=math.degrees(math.atan2(u[0]*v[1]-v[0]*u[1],u@v))
            if abs(theta)>38:corners.append([*p,theta])
    c=np.array(corners);idx=sh.STRtree(sh.points(c[:,:2]))
    results=[];plans=[]
    for xy,edges in nodes.items():
        n=len(edges);m=[v for v in edges.values() if v[1]>=5]
        widths=sorted(set(b for i,b in edges.values()))
        if n<2 or (n==2 and len(widths)==1):continue
        a=sh.Point(xy)
        cut=sh.box(-59.3,114.7,29.1,130.1)
        if cut.contains(a):continue
        if m and a.distance(veh)>max(widths):continue
        k='步道节点' if not m else '步行汇入口' if len(m)<n and len(m)<3 else '变宽' if n==2 else '三岔' if n==3 else '十字或多岔'
        cs=c[idx.query(a,predicate='dwithin',distance=max(widths)*1.05)]
        hard=int((cs[:,2]<-45).sum());spike=int((cs[:,2]>55).sum())
        issue=[]
        if len(set(b for _,b in m))>1:issue.append('不同车宽直接并接')
        if hard:issue.append('内角未圆顺')
        if spike:issue.append('凸角转折陡')
        if len(m)==0:issue=['步道宽度突变'] if len(widths)>1 else []
        if len(m)==2 and n==2 and len(set(b for _,b in m))>1:
            issue.append('无渐变段')
        results.append([*xy,k,n,'/'.join(str(w) for w in widths),'/'.join(str(i) for i,b in edges.values()),hard if m else 0,spike if m else 0,'、'.join(issue) or '未见宽差或硬角'])
        plans.append([list(xy),[[list(q),i,b] for q,(i,b) in edges.items()]])
    save('junctions.csv',[['东向X','北向Y','类型','分支数','各路宽 m','源线号','附近内角转折>45°','附近凸角转折>55°','初检']]+results)
    save('corners.csv',[['东向X','北向Y','有向转角°']]+np.round(c,4).tolist())
    (D/'nodes.json').write_text(json.dumps(plans))
    print('nodes',len(results),collections.Counter(q[2] for q in results),'width changes',sum('不同车宽' in q[-1] for q in results),'issues',sum('未见' not in q[-1] for q in results))
    print('raw corners',len(c),'inner',sum(c[:,2]<-45),'points',sum(c[:,2]>55),'examples',[r for r in results if '不同车宽' in r[-1]][:3])
    # Each paint island is expected to retain its design dimensions.
    marks=sh.get_parts(sh.coverage_union_all(top('Road_Marking')))
    defects=[]
    for poly in marks:
        ring=sh.get_coordinates(sh.oriented_envelope(poly));d=np.linalg.norm(np.diff(ring,axis=0),axis=1)
        if not (abs(d.max()-2.96)<.008 and abs(d.min()-.118)<.008 or abs(d.max()-3.34)<.008 and abs(d.min()-.416)<.008):
            defects.append([*np.round(poly.centroid.coords[0],3),round(d.max(),4),round(d.min(),4)])
    save('markings.csv',[['东向X','北向Y','长度m','宽度m']]+defects)
    print('marks',len(marks),'nonstandard',len(defects))
    # The original lower slab and half of the two sidewalks face inward.
    with (D/'bridge39.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))[1:]
    for side in ('西','东'):
        a=[r for r in rows if r[0]==side];print(side,collections.Counter(r[7] for r in a),np.min([float(r[-1]) for r in a]),np.max([float(r[-1]) for r in a]))
    with (D/'materials39.csv').open(encoding='utf-8-sig') as f:header,*rows=list(csv.reader(f))
    issues=[]
    for r in rows:
        if r[8]=='JPEG':issue='低密度整区 JPEG'
        elif r[8] and min(map(int,r[6:8]))<1024:issue='低分辨率'
        elif not r[5]:issue='无颜色贴图或微表面图'
        elif int(r[12]):issue='退化UV'
        elif float(r[10])<100:issue='标识图集文字密度偏低'
        elif r[14]=='1':issue='单通道图集或叶片'
        else:issue='保留并复核'
        issues.append(r+[issue])
    save('material-issues.csv',[header+['初检']]+issues)
    print('slots',collections.Counter(r[-1] for r in issues))
if __name__=='__main__':measure()
