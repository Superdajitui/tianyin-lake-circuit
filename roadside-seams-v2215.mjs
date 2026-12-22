// Blender-authored, local envelope cuts: east-road turf backfaces and the
// main-road plaza corner. Road decks, physics, and scenery outside each
// retained asphalt footprint remain unchanged.
const ready=new Map(),applied=new WeakMap();
export function prepareRoadsideV2215(lite){
 const q=!!lite;
 if(!ready.has(q)){
  const p=q?import('./roadside-data-lite-v2215.mjs'):import('./roadside-data-full-v2215.mjs');
  p.catch(()=>ready.delete(q));ready.set(q,p);
 }
 return ready.get(q);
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

export async function applyRoadsideV2215(T,scenes,layers,lite,pending=prepareRoadsideV2215(lite)){
 if(applied.has(scenes))return applied.get(scenes);
 const {default:d}=await pending;
 if(d.version!=='22.15'||d.mode!==(lite?'lite':'full')||!Number.isSafeInteger(d.count)||d.count>512000||
   !Array.isArray(d.sources)||d.sources.length>5)throw Error('invalid roadside repair manifest');
 const B=await bytes(d.payload);if(B.length!==d.count)throw Error('invalid roadside repair payload');
 const touched=[];const seen=new Set();let at=0;
 for(const [layer,n,v,i,c,N]of d.sources){
  if(!(layer==='Scene'&&n===('v19_keep_v17_keep_v14_safe_east_grass'+(lite?'_lite':'')))&&!(layer==='base'&&!lite&&n==='static_0_1_1'))throw Error('roadside repair unsafe source');
  const rs=[layers[layer],...scenes.filter(q=>q.name===layer),...scenes].filter(Boolean);
  const p=new Set(rs.map(q=>q.getObjectByName(n)).filter(o=>o?.isMesh&&!o.isInstancedMesh&&o.geometry.attributes.position.count===v&&o.geometry.index?.count===i));
  if(p.size!==1||!Number.isSafeInteger(N)||N<2||at+N>B.length)throw Error('roadside repair source mismatch '+n);
  const mesh=p.values().next().value;if(seen.has(mesh))throw Error('duplicate roadside repair recipe');
  seen.add(mesh);touched.push([mesh,reframe(T,mesh.geometry,B.subarray(at,at+N),c,v,i).geom]);at+=N;
 }
 if(at!==B.length)throw Error('roadside repair incomplete recipe');
 if(applied.has(scenes))return applied.get(scenes);
 for(const [m,g]of touched)m.geometry=g;
 const result={meshes:touched.length,faces:d.faces};applied.set(scenes,result);return result;
}
