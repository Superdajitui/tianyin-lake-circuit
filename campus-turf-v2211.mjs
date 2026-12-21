// Exact duplicate turf face cuts over verified support surfaces. Geometry
// sources are the assembled full/light campus after all V22.10 patches.
const cache=new Map(),applied=new WeakMap();
export function prepareCampusTurfV2211(lite){
 const k=!!lite;
 if(!cache.has(k)){
  const p=k?import('./campus-turf-data-lite-v2211.mjs'):import('./campus-turf-data-full-v2211.mjs');
  p.catch(()=>cache.delete(k));cache.set(k,p);
 }
 return cache.get(k);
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






export async function applyCampusTurfV2211(T,scenes,layers,lite,pending=prepareCampusTurfV2211(lite)){
 if(applied.has(scenes))return applied.get(scenes);
 const {default:d}=await pending;
 if(!Array.isArray(d.meshes)||d.meshes.length>30||!Number.isInteger(d.bytes)||d.bytes>2_500_000)throw Error('Invalid turf recipe index');
 const raw=await bytes(d.payload);
 if(raw.length!==d.bytes)throw Error('Invalid turf recipe bytes');
 let at=0;const transformed=[],seen=new Set();
 for(const [layer,n,v,i,c,len]of d.meshes){
  const roots=[layers[layer],...scenes.filter(q=>q.name===layer)].filter(Boolean);
  const matches=new Set(roots.map(q=>q.getObjectByName(n)).filter(o=>o?.isMesh&&!o.isInstancedMesh&&o.geometry?.attributes?.position?.count===v&&(o.geometry.index?.count??v)===i));
  const m=matches.values().next().value;
  if(matches.size!==1||seen.has(m)||!/(?:outer_grass|ground_|grass_solid|lake_turf|(?:^|\s)grass[235])/i.test(n+' '+m.material?.name))throw Error('Invalid turf source '+n);
  if(!Number.isInteger(len)||len<2||at+len>raw.length)throw Error('Invalid turf source payload');
  const obj=reframe(T,m.geometry,raw.subarray(at,at+len),c,v,i);at+=len;
  seen.add(m);transformed.push([m,obj.geom,c]);
  if(transformed.length%3===0)await new Promise(r=>setTimeout(r,0));
 }
 if(at!==raw.length)throw Error('Invalid turf payload trailing bytes');
 for(const [m,g]of transformed)m.geometry=g;
 const result={meshes:transformed.length,faces:transformed.reduce((n,i)=>n+i[2],0)};
 applied.set(scenes,result);return result;
}
