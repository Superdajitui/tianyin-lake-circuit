// The east pedestrian road, adjoining stadium shoulder and outer verge use one
// local Blender-graded carrier plane. Never touch the racing deck or its barriers.
import variants,{plane} from './roadside-grade-data-v2215.mjs';
const applied=new WeakMap();
export function settleEastRoadV2215(T,scenes,trackLayers,lite){
 if(applied.has(scenes))return applied.get(scenes);
 const list=variants[lite?'lite':'full'],changes=[],up=new T.Vector3(-plane[0],1,-plane[1]).normalize();
 for(const {layer,n,pn,ic,v} of list){
  if(!['v227_east_satellite_road','v2213_level_stadium_grass','v2212_continuous_verge'].includes(n))throw Error('invalid verge source');
  const roots=[trackLayers[layer],...scenes.filter(r=>r.name===layer),...scenes].filter(Boolean);
  const found=new Set(roots.map(r=>r.getObjectByName(n)).filter(m=>m?.isMesh&&m.geometry.attributes.position.count===pn&&m.geometry.index?.count===ic));
  if(found.size!==1)throw Error('east shoulder source mismatch '+n);
  const m=found.values().next().value,g=m.geometry.clone(),p=g.attributes.position;
  const xyz=new Float32Array(3*pn),nn=new Float32Array(3*pn),normal=g.attributes.normal,tmp=new T.Vector3();
  for(let i=0;i<pn;i++){
   tmp.fromBufferAttribute(p,i).toArray(xyz,3*i);
   if(normal)tmp.fromBufferAttribute(normal,i).toArray(nn,3*i);
  }
  for(const [i,y,w] of v){
   if(!Number.isInteger(i)||i<0||i>=pn||!Number.isFinite(y)||!Number.isFinite(w)||w<0||w>1)throw Error('invalid verge grade');
   xyz[3*i+1]=y;
   if(normal)tmp.fromArray(nn,3*i).lerp(up,w).normalize().toArray(nn,3*i);
  }
  g.setAttribute('position',new T.BufferAttribute(xyz,3));
  if(normal)g.setAttribute('normal',new T.BufferAttribute(nn,3));else g.computeVertexNormals();
  g.computeBoundingBox();g.computeBoundingSphere();
  changes.push([m,g]);
 }
 for(const [m,g]of changes)m.geometry=g;
 applied.set(scenes,changes.length);return changes.length;
}
