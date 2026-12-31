"""Repeat the initial junction inventory on actual GLB positions, in metres."""
from pathlib import Path
import numpy as np,sys,shapely as sh,csv,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from unpack import read,ROOT
D=ROOT/'build40'
doc,buf=read((ROOT/'NJIT-40.glb').read_bytes())
def attr(i):
    a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
    return np.frombuffer(buf,{5126:'f',5125:'I',5123:'H'}[a['componentType']],count=a['count']*(3 if a['type']=='VEC3' else 1),offset=v['byteOffset'])
road=[];paint=[]
for m in doc['meshes']:
    if m['name'] not in ['Road_Asphalt','Road_Marking','Road_Grille','Road_Drain']:continue
    p=m['primitives'][0];a=attr(p['attributes']['POSITION']).reshape(-1,3)
    f=attr(p['indices']).reshape(-1,3)
    xyz=a[f][:,:,[0,2,1]]*[1,-1,1]
    q=xyz[np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])[:,2]>0,:,:2]
    road.append(sh.polygons(q))
    if m['name']=='Road_Marking':paint=sh.get_parts(sh.coverage_union_all(road[-1]))
surface=sh.coverage_union_all(np.concatenate(road))
vehicle=sh.simplify(surface,.014)
corners=[]
for ring in sh.get_rings(sh.get_parts(sh.orient_polygons(vehicle))):
    p=sh.get_coordinates(ring)[:-1];u=p-np.roll(p,1,0);q=np.roll(p,-1,0)-p
    t=np.degrees(np.arctan2(u[:,0]*q[:,1]-u[:,1]*q[:,0],(u*q).sum(1)))
    corners.extend(np.c_[p,t][abs(t)>38])
corners=np.array(corners).reshape(-1,3);tree=sh.STRtree(sh.points(corners[:,:2]))
print('inner turns >45',sum(corners[:,2]<-45),'outer >55',sum(corners[:,2]>55),np.round(corners[corners[:,2]<-45][:4],3))
with (D/'junctions.csv').open(encoding='utf-8-sig') as f:header,*rows=list(csv.reader(f))
out=[]
for row in rows:
    point=sh.Point(*map(float,row[:2]))
    q=corners[tree.query(point,predicate='dwithin',distance=max(map(float,row[4].split('/')))*1.05)]
    action='相邻区域统一剖分'
    if '不同车宽' in row[-1]:action='双向渐变' if row[2]=='变宽' else '合并路口，圆滑转角'
    if row[5] in ['14/14/53','18/18/54']:action='桥头支路外移，桥面共边'
    out.append(row+[int((q[:,2]<-45).sum()),int((q[:,2]>55).sum()),action])
with (D/'junctions40.csv').open('w',encoding='utf-8-sig',newline='') as f:
    csv.writer(f).writerows([header+['修复后内角>45°','修复后外角>55°','处理方式'],*out])
print('nodes',len(rows),collections.Counter(r[-1] for r in out))
marks=[];bad=[]
for poly in paint:
    r=sh.get_coordinates(sh.oriented_envelope(poly));d=np.linalg.norm(np.diff(r,axis=0),axis=1)
    x,y=poly.centroid.coords[0]
    if -48<x<28 and -48<y<-18:kind='桥面弧线'
    elif abs(d.max()-2.96)<.008 and abs(d.min()-.118)<.008:kind='车道虚线'
    elif abs(d.max()-3.34)<.008 and abs(d.min()-.416)<.008:kind='过街标线'
    else:
        kind='复查'
        bad.append((x,y,d.max(),d.min()))
    marks.append([round(x,3),round(y,3),round(d.max(),4),round(d.min(),4),kind])
with (D/'markings40.csv').open('w',encoding='utf-8-sig',newline='') as f:
    csv.writer(f).writerows([['X','Y','外接长','外接宽','类型'],*marks])
print('marks',collections.Counter(q[-1] for q in marks),'verify',bad[:4])
assert not bad

