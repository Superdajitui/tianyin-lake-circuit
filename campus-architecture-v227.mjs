// Satellite-aligned campus architecture. Mode-specific, optional, and scene-only.
const loaded=new Map(),done=new WeakMap();
export function prepareCampusArchitectureV227(lite){
 const key=!!lite;
 if(!loaded.has(key)){
  const p=key?import('./campus-architecture-lite-v227.mjs'):import('./campus-architecture-full-v227.mjs');
  p.catch(()=>{});loaded.set(key,p);
 }
 return loaded.get(key);
}
async function inflate(b64){
 const a=Uint8Array.from(atob(b64),c=>c.charCodeAt(0));
 if(typeof DecompressionStream==='function')try{
  return new Uint8Array(await new Response(new Blob([a]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
 }catch{}
 const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');return gunzipSync(a);
}
const MATERIAL={
 cream:[0xb3aa99,.87,0],charcoal:[0x3b4448,.74,.04],glass:[0x375468,.66,.09],
 seam:[0x656c69,.78,.03],white:[0xd7d8d0,.80,.03],metal:[0xa3aaa6,.68,.11]
};
function old(T,layers,row){
 const [layer,n,v,i]=row;
 const m=layers[layer]?.getObjectByName(n);
 if(!m?.isMesh||m.isInstancedMesh||m.geometry.attributes.position.count!==v||(m.geometry.index?.count??v)!==i)
  throw Error('Campus architecture source mismatch '+n);
 return m;
}
export async function applyCampusArchitectureV227(T,scenes,layers,lite){
 if(done.has(scenes))return done.get(scenes);
 const {default:d}=await prepareCampusArchitectureV227(lite);
 const raw=await inflate(d.data),dv=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
 const material={};
 for(const [n,[color,roughness,metalness]] of Object.entries(MATERIAL)){
  const m=new T.MeshStandardMaterial({color,roughness,metalness,side:T.DoubleSide});m.name='v227_architecture_'+n;material[n]=m;
 }
 const team=new T.Group();team.name='v227_satellite_architecture';let at=0,total=0;
 for(const [name,kind,pn,ic]of d.groups){
  if(!name.startsWith('v227_')||!material[kind]||pn<12||pn%3||ic%3||ic<3||pn>180000||ic>340000||at+pn*4+ic*2>dv.byteLength)throw Error('Campus architecture mesh payload');
  const p=new Float32Array(pn),idx=new Uint16Array(ic);
  for(let j=0;j<pn;j++,at+=4)p[j]=dv.getInt32(at,true)*.001;
  for(let j=0;j<ic;j++,at+=2){const k=dv.getUint16(at,true);if(k>=pn/3)throw Error('Campus architecture index');idx[j]=k;}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setIndex(new T.BufferAttribute(idx,1));g.computeVertexNormals();g.computeBoundingSphere();
  const n=new T.Mesh(g,material[kind]);n.name=name;team.add(n);total+=ic/3;
 }
 if(at!==dv.byteLength||team.children.length<3)throw Error('Campus architecture payload incomplete');
 const hidden=d.hide.map(q=>old(T,layers,q));
 const partial=d.partial.map(q=>{
  const m=old(T,layers,q),g=m.geometry,ix=g.index?.array,reject=new Set(q[4]),n=q[3]/3,p=[];
  if(g.groups.length||reject.size===0||[...reject].some(j=>!Number.isInteger(j)||j<0||j>=n))throw Error('Campus architecture partial face layout');
  for(let i=0;i<n;i++)if(!reject.has(i)){const j=i*3;p.push(ix?ix[j]:j,ix?ix[j+1]:j+1,ix?ix[j+2]:j+2);}
  const out=g.clone();out.setIndex(p);return [m,out];
 });
 for(const m of hidden)m.visible=false;
 for(const [m,g]of partial)m.geometry=g;
 scenes.push(team);
 const result={group:team,triangles:total,footprints:d.footprints,hidden:hidden.length};
 document.body.dataset.campusArchitecture='v227';done.set(scenes,result);return result;
}
