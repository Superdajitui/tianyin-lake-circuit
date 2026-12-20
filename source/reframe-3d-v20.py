"""Reframe existing compressed GLBs exactly. Preserve the historical asset URLs."""
from pathlib import Path
import collections,gzip,hashlib,json
repo=Path(__file__).resolve().parents[1]; a=repo/'assets'; fast=a/'boot-packs-v20'; fast.mkdir(exist_ok=True)
names={
 'track-v13/manifest.json':'fence','track-v14/scene-manifest.json':'course-details','track-v14/correction-manifest.json':'sports-correct',
 'track-v15/scene-manifest.json':'uphill','track-v16/scene-manifest.json':'turn','track-v17/scene-manifest.json':'courts','track-v19/scene-manifest.json':'east-campus'
}
rest=['campus-fast-v19','campus-v8','scenery-fast-v19','scenery-v9','roads-v11','region-v11','finish-v12','vehicle-fast-v19']
def digest(b):return hashlib.sha256(b).hexdigest()
def packed(tag,data,chunk=360000):
 result=[]
 for i,at in enumerate(range(0,len(data),chunk)):
  name=f'{tag}-{i:02d}.bin'; payload=data[at:at+chunk]; (fast/name).write_bytes(payload);result.append([name,len(payload)])
 return result
for old in fast.glob('*.bin'):old.unlink()
registry={}
for key in list(names)+[r+'/manifest.json' for r in rest]:
 p=a/key;m=json.loads(p.read_text());parts=[[x,(p.parent/x).stat().st_size]for x in m['parts']]
 z=b''.join((p.parent/x).read_bytes()for x,_ in parts);raw=gzip.decompress(z)
 assert len(z)==m.get('compressedBytes',m.get('bytes')) and len(raw)==m['unpackedBytes'] and raw[:4]==b'glTF',key
 e={'zip':len(z),'raw':len(raw),'sha256':digest(z),'legacy':parts};registry[key]=e
 if key in names:e['boot']=packed(names[key],z)
raw=(a/'route-v07.glb').read_bytes();z=gzip.compress(raw,9,mtime=0)
registry['route-v07.glb']={'zip':len(z),'raw':len(raw),'sha256':digest(z),'boot':packed('lite-campus',z),'emergency':[['route-v07.glb',len(raw)]]}
s='''// Generated from the published GLB bytes. Bundles change HTTP framing, not meshes.
export const assetPacks=DATA;
'''.replace('DATA',json.dumps(registry,ensure_ascii=True,separators=(',',':')))
(repo/'asset-packs-v20.mjs').write_text(s)
for k,v in registry.items():
 if 'boot'in v:print(k,len(v.get('legacy',v.get('emergency'))),'→',len(v['boot']),v['zip'])
