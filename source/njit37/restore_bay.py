from pathlib import Path
import json,sys
import numpy as np,shapely as sh
ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'build37'
sys.path.insert(0,str(ROOT/'source/njit34'))
import course
course.roads33()
import bay,mesh
records=[]
def capture(f):
    def record(x,y,r,*args):
        before={mat:len(buf[0]) for mat,buf in mesh.buffers.items()}
        f(x,y,r,*args)
        ranges={'CY_Bay_'+k:[before.get(k,0),len(b[0])] for k,b in mesh.buffers.items() if len(b[0])!=before.get(k,0)}
        records.append([x,y,r,ranges])
    return record
bay.tree=capture(bay.tree)
bay.willows=capture(bay.willows)
data=json.loads((ROOT/'course-njit.json').read_text())
course.planting(data)
road=sh.from_wkb((WORK/'lane.wkb').read_bytes())
import world
from scipy.spatial import cKDTree
p=np.asarray(data['points'])
clearance=cKDTree(p[:,[0,2]])
ground=course.ground()
# On the banks, use the closest dry spot clear of other trunks and the carriageway.
taken=np.array([r[:2] for r in records])
lane=road.buffer(1.99)
water=world.lake.buffer(1.5)
sh.prepare(lane);sh.prepare(water)
moves={};indices={}
for i,(x,y,r,ranges) in enumerate(records):
    if road.distance(sh.Point(x,y))>=.3:continue
    q=np.mgrid[-13:13:.5,-13:13:.5].reshape(2,-1).T+[x,y]
    keep=~sh.contains_xy(lane,*q.T)&~sh.contains_xy(water,*q.T)&(ground(*q.T)>-1.1)
    q=q[keep]
    diff=cKDTree(np.delete(taken,i,0)).query(q)[0]
    pos=q[np.argmin(np.linalg.norm(q-[x,y],axis=1)+np.maximum(0,5.2-diff)*2.5)]
    taken[i]=pos
    a,b=pos
    dz=ground(a,b)-ground(np.float64(x),np.float64(y))
    dist,j=clearance.query([a+49,265-b])
    print('Bay',np.round([x,y],1),pos,'race margin',round(dist-p[j,3],2))
    for key,(lo,hi) in ranges.items():
        moves.setdefault(key,[]).append([lo,hi,round(a-x,5),round(float(dz),5),round(y-b,5)])
for name,v,ix in course.glb():
    if name not in moves:continue
    ids=np.unique(ix)
    indices[name]=v[ids][:,[0,2,1]]*[1,-1,1]
    indices[name+'_id']=ids
np.savez(WORK/'bay.npz',**indices)
(WORK/'moves.json').write_text(json.dumps(moves))
