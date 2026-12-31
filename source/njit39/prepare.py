from pathlib import Path
import sys,json,math
import numpy as np
from scipy.spatial import cKDTree
import shapely as sh
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from registry import ROOT,D,doc,access,record,course
def relocate():
    V=np.load(D/'scene.npz');M=json.loads((D/'objects.json').read_text())
    registry=json.loads((D/'registry.json').read_text())
    problems={q[0]:q[4] for q in json.loads((D/'issues.json').read_text())}
    station=np.array(json.loads((ROOT/'course-njit.json').read_text())['points'])
    kd=cKDTree(station[:,[0,2]])
    ground=course.ground()
    rows=[q for q in registry if problems.get(q[0]) not in ('人行道内','车行道内','路缘压线','树干侵占车道或路缘')]
    positions=np.array([q[2][:2] for q in rows]);changes={}
    core=np.load(D/'roads.npz')
    tri=np.vstack([core[k][core[k+'Faces']][:,:,:2] for k in ('Asphalt','Sidewalk','GardenEdge','Curb','Marking','Drain','Grille')])
    road=sh.STRtree(sh.polygons(tri))
    for i,(key,kind,(x,y,z),scale,rot,old,r) in enumerate(rows):
        if key not in problems:continue
        # Project only real building and porch triangles near the affected stem.
        solids=[]
        for name,(_,_,lo,hi,mat,_) in M.items():
            if name.startswith(('Road_','Terrain','CY_Paving30')) or mat.startswith(('Mat_Leaf','Mat_Tree')):continue
            if x+20<lo[0] or x-20>hi[0] or y+20<lo[1] or y-20>hi[1]:continue
            t=V[name][V[name+'_ix']]
            high=t[(t[:,:,2].max(1)>z+1.25)&(t[:,:,2].min(1)<z+14)]
            if len(high):solids.append(high[:,:,:2])
        building=sh.STRtree(sh.polygons(np.vstack(solids))) if solids else None
        trial=np.arange(-70,71)*.18
        q=np.stack(np.meshgrid(trial,trial),-1).reshape(-1,2)+[x,y]
        ix=np.linalg.norm(q-[x,y],axis=1).argsort()
        q=q[ix];elev=ground(*q.T)
        ok=(elev>-1.35)&(cKDTree(np.delete(positions,i,axis=0)).query(q)[0]>2.55)
        ok[road.query(sh.points(q),predicate='dwithin',distance=r+.25)[0]]=False
        if building:ok[building.query(sh.points(q),predicate='dwithin',distance=1.86)[0]]=False
        j=np.flatnonzero(ok)[0]
        positions[i]=q[j]
        rows[i][2]=[*q[j],elev[j]]
        changes[key]=[[x,y,z],rows[i][2]]
        print(key,np.round(rows[i][2],2))
    dist,index=kd.query(positions*[1,-1]+[49,265])
    for i,row in enumerate(rows):
        row[5]=bool(row[5] or dist[i]<station[index[i],3]+max(row[3][0]*3.99+1.7,4.1))
    (D/'accepted.json').write_text(json.dumps(rows))
    (D/'relocations.json').write_text(json.dumps(changes))
    print('Retain',len(rows),'moved',len(changes),'race hidden',sum(q[5] for q in rows))

def glazing():
    # Preserve solid building plan lines; infer structural bays from the original UVs.
    groups={}
    for m in doc['meshes']:
        name=m['name'];suffix=name.split('_')[-1]
        if suffix not in ('Faculty','Class','Seminar','Stacks','Atrium','Lab','Office','Residence','Workshop','North','East','Alley','Study'):continue
        if name=='CY_Business_Study':continue # this building has a purpose-built facade atlas and a fitted viewport
        p=m['primitives'][0]
        if 'TEXCOORD_0' not in p['attributes']:continue
        uv=access(p['attributes']['TEXCOORD_0'])
        v,t=record(m);rows=[]
        for i in range(0,len(v),4):
            a,b,c,d=v[i:i+4];dx,dy,dz=b-a;h=d[2]-a[2];w=math.hypot(dx,dy)
            assert abs(dz)<.004 and h>0 and np.linalg.norm(c[:2]-b[:2])<.01,name
            count=round(abs(float(uv[i+1,0]-uv[i,0])))
            n=count if count>0 and 2.24<w/count<6.8 else max(1,round(w/4.16))
            floors=max(1,round(abs(float(uv[i,1]-uv[i+2,1]))))
            if h/floors>5.8:floors=max(1,round(h/3.8))
            k='Atrium' if suffix=='Atrium' else 'Brick' if suffix in ('Residence','East','North','Stacks','Alley') else 'Cast'
            rows.append([*a,dx,dy,h,n,floors,k])
        groups[name]=rows
    (D/'panels.json').write_text(json.dumps(groups))
    print('Window bays',len(groups),sum(b[6]*b[7] for g in groups.values() for b in g))
if __name__=='__main__':
    relocate();glazing()
