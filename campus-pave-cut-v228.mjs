// Blender-authored spatial separation of overlapping campus paving and race deck.
// This topology is applied as a transaction after every source mesh validates.
const loaded=new Map();
export function prepareCampusPaveCutV228(lite){
 const key=!!lite;
 if(!loaded.has(key)){
  const p=key?import('./campus-pave-cut-data-lite-v228.mjs'):import('./campus-pave-cut-data-full-v228.mjs');
  p.catch(()=>{});loaded.set(key,p);
 }
 return loaded.get(key);
}
async function bytes(s){
 const p=Uint8Array.from(atob(s),c=>c.charCodeAt(0));
 if(typeof DecompressionStream==='function')try{return new Uint8Array(await new Response(new Blob([p]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());}catch{}
 const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');return gunzipSync(p);
}
function reframe(T,g,bytes,n,vcount,icount){
 let p=0;const get=()=>{let n=0,f=1;for(let k=0;k<5&&p<bytes.length;k++){const b=bytes[p++];n+=(b&127)*f;if(b<128)return n;f*=128;}throw Error('mesh recipe');};
 const index=g.index?.array, old=k=>index?index[k]:k, polygonCount=icount/3;
 const positions=g.attributes.position;if((index?.length??positions.count)!==icount||positions.count!==vcount||g.groups.length)throw Error('exterior topology');
 const added=[],weights=[],out=[];let face=-1,prev=0;
 const Q=1048575;
 for(let j=0;j<n;j++){
  face+=get()+1;if(face>=polygonCount)throw Error('out of range face');
  const end=3*face;for(let i=prev;i<end;i++)out.push(old(i));prev=end+3;
  const nt=get();if(!nt)continue;if(nt>10000)throw Error('exterior face size');
  const a=old(end),b=old(end+1),c=old(end+2),refs=[a,b,c];
  for(let i=0,N=get();i<N;i++){
   const tag=bytes[p++];let u=0,v=0;
   if(tag===0)v=get();else if(tag===1)u=get();else if(tag===2){u=get();v=Q-u;}else if(tag===3){u=get();v=get();}else throw Error('surface vertex tag');
   if(u<0||v<0||u+v>Q)throw Error('surface weights');
   refs.push(vcount+added.length/3);added.push(a,b,c);weights.push(u/Q,v/Q);
  }
  for(let i=0;i<nt*3;i++){const r=get();if(r>=refs.length)throw Error('surface index');out.push(refs[r]);}
 }
 if(p!==bytes.length)throw Error('exterior trailing bytes');
 for(let k=prev;k<icount;k++)out.push(old(k));
 const geom=new T.BufferGeometry();geom.name=g.name;geom.setIndex(out);
 for(const [name,at] of Object.entries(g.attributes)){
  const s=at.itemSize;if(s>4)throw Error('unsupported terrain attribute');
  const arr=new Float32Array((vcount+added.length/3)*s);
  const fn=[at.getX,at.getY,at.getZ,at.getW];let m=0;
  if(!at.normalized&&!at.isInterleavedBufferAttribute&&at.array instanceof Float32Array){arr.set(at.array);m=at.array.length;}
  else for(let i=0;i<vcount;i++)for(let c=0;c<s;c++)arr[m++]=fn[c].call(at,i);
  for(let i=0,w=0;i<added.length;i+=3){const a=added[i]*s,b=added[i+1]*s,c=added[i+2]*s,U=weights[w++],V=weights[w++],A=1-U-V;for(let k=0;k<s;k++)arr[m++]=A*arr[a+k]+U*arr[b+k]+V*arr[c+k];}
  geom.setAttribute(name,new T.BufferAttribute(arr,s));
 }
 geom.boundingSphere=g.boundingSphere?.clone()??null;geom.boundingBox=g.boundingBox?.clone()??null;
 return {geom,changed:n,inserted:added.length/3,indexBytes:geom.index.array.byteLength};
}





export async function stageCampusPaveCutV228(T,scenes,layers,lite,pending){
 const {default:d}=await (pending??prepareCampusPaveCutV228(lite));
 if(!Array.isArray(d.meshes)||d.meshes.length>35)throw Error('Campus turn road recipe count');
 const data=await bytes(d.payload);
 let at=0;const plan=[],seen=new Set();
 for(const [layer,n,v,i,changed,len] of d.meshes){
  const roots=[layers[layer],...scenes.filter(q=>q.name===layer)].filter(Boolean);
  const matches=new Set(roots.map(q=>q.getObjectByName(n)).filter(o=>o?.isMesh&&!o.isInstancedMesh&&o.geometry?.attributes?.position?.count===v&&(o.geometry.index?.count??v)===i));
  const m=matches.values().next().value;
  if(matches.size!==1||seen.has(m)||/(?:circu|race_|raceway|kerb|curb|fence|stripe|paint|sports?_(?:track|field)|roof)/i.test(n))throw Error('Missing or invalid campus paving source '+n);
  if (!Number.isInteger(len)||len<3||at+len>data.length)throw Error('Campus paving recipe length');
  const next=reframe(T,m.geometry,data.subarray(at,at+len),changed,v,i).geom;at+=len;
  seen.add(m);plan.push([m,next]);
 }
 if(at!==data.length)throw Error('Campus paving recipe trailing bytes');
 return ()=>{
  for(const [m,next] of plan)m.geometry=next;
  document.body.dataset.stadiumPaving='v228';
  return plan.length;
 };
}
