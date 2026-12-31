"""Verify actual Blender inputs, PBR channels, road heights and race clearance."""
from pathlib import Path
import sys,json
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'source/njit34'))
import course,clearance
sys.path.insert(0,str(Path(__file__).resolve().parent))
from unpack import read,assemble,GPU,restore,FOLDER
import gzip
course_base=course.glb
def meshes(raw):
    doc,b=read(raw)
    def fetch(i):
        a=doc['accessors'][i]
        v=doc['bufferViews'][a['bufferView']]
        return np.frombuffer(b,{5126:'f',5125:'I',5123:'H'}[a['componentType']],count=a['count']*{'VEC3':3,'SCALAR':1,'VEC4':4}[a['type']],offset=v['byteOffset'])
    sys.path.append(str(ROOT/'source/njit38'))
    from grade38 import grade,sample
    terrain=next(course_base())[1][:,[0,2,1]]*[1,-1,1]
    raised=grade(terrain)
    from datum import profile
    for node in doc['nodes']:
        name=node['name']
        if 'extensions' in node:
            from scipy.spatial.transform import Rotation
            attrs=node['extensions'][GPU]['attributes']
            n=node['extras'].get('raceInstances',doc['accessors'][attrs['TRANSLATION']]['count'])
            t=fetch(attrs['TRANSLATION']).reshape(-1,3)[:n]
            s=fetch(attrs['SCALE']).reshape(-1,3)[:n]
            r=Rotation.from_quat(fetch(attrs['ROTATION']).reshape(-1,4)[:n]).as_matrix()
        for part in doc['meshes'][node['mesh']]['primitives']:
            xyz=fetch(part['attributes']['POSITION']).reshape(-1,3)
            idx=fetch(part['indices']).reshape(-1,3)
            if name.startswith('Road_'):
                assert np.isfinite(xyz).all() and idx.max()<len(xyz)
                if name in ('Road_Asphalt','Road_Sidewalk'):
                    offset=.032 if name=='Road_Asphalt' else .158
                    xy=xyz[:,[0,2]]*[1,-1]
                    dz=xyz[:,1]-profile(xy,sample(raised,xy))
                    foot=xyz[:,1]-profile(xy,sample(terrain,xy))
                    tri=xyz[idx].astype(float)
                    n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
                    assert n[:,1].min()>=-1.e-9
                    assert abs(dz[idx[n[:,1]>0]]-offset).max()<.0004
                    assert np.minimum.reduce((abs(dz-offset),abs(dz-.032),abs(foot))).max()<.0004
            if 'raceIndices' in node.get('extras',{}):
                idx=idx[:node['extras']['raceIndices']//3]
            if 'extensions' in node:
                coords=(xyz*s[:,None])@r.transpose(0,2,1)+t[:,None]
                ix=idx.astype(np.int32)[None]+len(xyz)*np.arange(n)[:,None,None]
                yield name,coords.reshape(-1,3),ix.reshape(-1,3)
            else:yield name,xyz,idx

if __name__=='__main__':
    model=assemble()
    assert model==(ROOT/'NJIT-40.glb').read_bytes()
    doc=read(model)[0]
    for m in doc['materials']:
        p=m['pbrMetallicRoughness']
        assert 'normalTexture' in m and 'metallicRoughnessTexture' in p and 'baseColorTexture' in p
    print('Verified unpacked model,',len(doc['materials']),'PBR materials')
    course.glb=lambda:meshes(model)
    race=json.loads((ROOT/'course-njit.json').read_text())
    race['clearTrees']={}
    # Check the same road and plant masks that appear in driving mode.
    class Inputs:
        @staticmethod
        def loads(_):return race
    clearance.json=Inputs
    clearance.audit()

