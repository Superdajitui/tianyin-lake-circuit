// Triangular masks authored against the actual V21.9 scene in Blender,
// after authoritative campus-boundary trim. The entire original paved deck,
// collision geometry and all model nodes not named in this recipe stay intact.
const works=new Map(),applied=new WeakMap();
function pieces(lite){
 const key=lite?'lite':'full';
 if(!works.has(key))works.set(key,lite?import('./interior-data-lite-v2210.mjs'):import('./interior-data-full-v2210.mjs'));
 return works.get(key);
}
async function unpack(item){
 if(!item.meshes.length)return [];
 const zip=Uint8Array.from(atob(item.payload),s=>s.charCodeAt(0));let raw;
 if(typeof DecompressionStream==='function')try{
  raw=new Uint8Array(await new Response(new Blob([zip]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
 }catch{}
 if(!raw){const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');raw=gunzipSync(zip);}
 if(raw.length!==item.meshes.reduce((sum,a)=>sum+a[5],0))throw Error('Campus priority recipe data invalid');
 return {raw,rows:item.meshes};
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


export async function applyInteriorPriorityV2210(T,layers,lite,hasNorth){
 const scope=layers.v19;
 if(!scope)return null;
 if(applied.has(scope))return applied.get(scope);
 const start=performance.now();
 try{
  const pkg=(await pieces(lite)).default;
  const sets=await Promise.all([unpack(pkg.all),unpack(hasNorth?pkg.modern:pkg.legacy)]);
  const seen=new Set(),edits=[];let faces=0;
  for(const set of sets){
   if(!set.rows)continue;
   const {raw,rows}=set;let i=0;
   for(const [key,id,vc,ic,n,bytes]of rows){
    const mesh=layers[key]?.getObjectByName(id);
    if(!mesh?.isMesh||!mesh.visible||seen.has(mesh)||mesh.isInstancedMesh)throw Error('Campus priority source mismatch '+id);
    seen.add(mesh);
    const patch=reframe(T,mesh.geometry,raw.subarray(i,i+bytes),n,vc,ic);i+=bytes;
    edits.push([mesh,patch.geom]);faces+=n;
   }
  }
  // Each data tier is understood and dimension-checked before any mutation.
  for(const [mesh,geom]of edits)mesh.geometry=geom;
  const result={tiles:edits.length,faces,withNorth:!!hasNorth,milliseconds:Math.round(performance.now()-start)};
  applied.set(scope,result);
  document.body.dataset.campusInterior=lite?'v2210-lite':'v2210-full';
  return result;
 }catch(e){
  console.warn('Campus interior priority left unchanged:',e.message);
  document.body.dataset.campusInterior='baseline';return null;
 }
}
