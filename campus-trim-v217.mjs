// V21.7 Blender-authored clips of exterior ground at rendered campus pavements.
// Barycentric recipes retain every source vertex coordinate and original material.
// Only ordinary campus roads outside the barrier are fitted to terrain; the circuit and all driving/collision geometry stay untouched.
import {downloadBytes} from './boot-transport-v214.mjs';
const LITE={"meshes":[["v19","v19_keep_v17_keep_v14_ground_lite__Geographic_Base",46454,140145,82,1472],["v19","v19_keep_v17_keep_v14_safe_east_grass_lite",9232,27984,326,4769],["v19","v19_terrain_reclaimed_old_courts",367,528,8,123]],"payload":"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"}, FULL=[["base","static_86_0_3",156,288,45,2927],["v14","v14_ground_base__static_174_999_999",12343,71157,5,624],["v14","v14_ground_base__static_17_-2_2",151,690,16,11109],["v14","v14_ground_base__static_17_999_999",1195,4206,50,24238],["v14","v14_ground_base__static_1_-1_-1",465,1755,26,2029],["v14","v14_ground_base__static_1_0_4",127,570,3,370],["v14","v14_ground_base__static_1_2_3",198,819,2,100],["v14","v14_ground_base__static_1_999_999",507,2226,33,4491],["v17","v17_keep_v14_ground_base__static_1_-2_0",3707,4770,80,5363],["v19","v19_keep_v17_keep_v14_ground_base__static_11_999_999",71539,100293,270,10049],["v19","v19_keep_v17_keep_v14_safe_east_grass",7852,23865,962,44554],["v19","v19_keep_v17_keep_v16_kept_v15_lake_turf_clear",70262,273300,1317,165971],["v19","v19_terrain_reclaimed_old_courts",367,528,8,123]], PARTS=[64000, 64000, 50794], HASH='1f4051dd141540573fa3c2cbec0ab0f71a205e72cc671066f207f1d6b864f5a8';
const pending=new Map(),done=new WeakMap();
async function inflate(z){
 if(typeof DecompressionStream==='function')try{return new Uint8Array(await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());}catch{}
 const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');return gunzipSync(z);
}
export function prepareCampusTrimV217(lite){
 const key=!!lite;if(!pending.has(key))pending.set(key,(async()=>{
  let z;
  if(key)z=Uint8Array.from(atob(LITE.payload),s=>s.charCodeAt(0));
  else{
   const size=PARTS.reduce((a,c)=>a+c,0);z=new Uint8Array(size);
   // One extra request at a time, so bulk road/vehicle jobs keep their slots.
   let at=0;for(let i=0;i<PARTS.length;i++){
    const url=new URL('./assets/trim-v217/exterior-'+String(i).padStart(2,'0')+'.bin',import.meta.url);
    const chunk=await downloadBytes(url,{bytes:PARTS[i],attempts:2});z.set(new Uint8Array(chunk),at);at+=PARTS[i];
   }
   if(globalThis.crypto?.subtle){const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',z)),v=>v.toString(16).padStart(2,'0')).join('');if(digest!==HASH)throw Error('exterior package checksum');}
  }
  const meshes=key?LITE.meshes:FULL;const bytes=await inflate(z);
  const expected=meshes.reduce((sum,m)=>sum+m[5],0)+(key?0:59349);if(bytes.length!==expected)throw Error('exterior package size');
  return {bytes,meshes};
 })().catch(()=>null));return pending.get(key);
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
function fitRoads(T,layers,body,offset){
 if(!offset||offset>=body.length)return {roads:0,roadVertices:0};
 let cursor=offset,success=0,vertices=0;const count=new DataView(body.buffer,body.byteOffset+cursor,4).getUint32(0,true);cursor+=4;
 const names=JSON.parse(new TextDecoder().decode(body.subarray(cursor,cursor+count)));cursor+=count;
 const vu=()=>{let v=0,f=1;for(let i=0;i<5&&cursor<body.length;i++){const b=body[cursor++];v+=(b&127)*f;if(b<128)return v;f*=128;}throw Error('road heights');};
 for(const [layer,name,size,n] of names){
  const o=layers[layer]?.getObjectByName(name),g=o?.geometry,at=g?.attributes?.position,ok=at?.count===size;
  const arr=ok?new Float32Array(3*size):null;
  if(ok)for(let i=0,j=0;i<size;i++){arr[j++]=at.getX(i);arr[j++]=at.getY(i);arr[j++]=at.getZ(i);}
  if(ok)o.updateWorldMatrix(true,false);
  const e=ok?new T.Matrix4().copy(o.matrixWorld).invert().elements:null;let index=-1;
  for(let i=0;i<n;i++){
   index+=vu()+1;const h=vu()*.001;if(index>=size||h>6)throw Error('invalid campus grade');
   if(ok){const k=index*3;arr[k]+=h*e[4];arr[k+1]+=h*e[5];arr[k+2]+=h*e[6];}
  }
  if(!ok)continue;
  const geom=new T.BufferGeometry();geom.name=g.name;geom.setIndex(g.index);for(const [k,a] of Object.entries(g.attributes))if(k!=='position'&&k!=='normal')geom.setAttribute(k,a);
  geom.groups=g.groups.map(a=>({...a}));geom.setAttribute('position',new T.BufferAttribute(arr,3));geom.computeVertexNormals();geom.computeBoundingBox();geom.computeBoundingSphere();o.geometry=geom;success++;vertices+=n;
 }
 if(cursor!==body.length)throw Error('extra road heights');return {roads:success,roadVertices:vertices};
}
export async function applyCampusTrimV217(T,layers,lite){
 if(done.has(layers.v19))return done.get(layers.v19);
 const ready=prepareCampusTrimV217(lite);let timer;const bundle=await Promise.race([ready,new Promise(r=>{timer=setTimeout(()=>r(null),5000)})]);clearTimeout(timer);
 if(!bundle){document.body.dataset.campusTrim='baseline';return {baseline:true};}
 let at=0,changed=0,inserted=0,meshes=0,skipped=0,bytes=0;const start=performance.now();
 for(const [layer,name,vc,ic,n,len] of bundle.meshes){
  const view=bundle.bytes.subarray(at,at+=len),mesh=layers[layer]?.getObjectByName(name);
  if(!mesh?.isMesh||mesh.geometry?.attributes?.position?.count!==vc){skipped++;continue;}
  try{const r=reframe(T,mesh.geometry,view,n,vc,ic);mesh.geometry=r.geom;changed+=r.changed;inserted+=r.inserted;bytes+=r.indexBytes;meshes++;}catch{skipped++;}
  if(meshes%2===0)await new Promise(r=>setTimeout(r,0));
 }
 const roadData=lite?{roads:0,roadVertices:0}:fitRoads(T,layers,bundle.bytes,at);const result={...roadData,meshes,skipped,changed,inserted,indexBytes:bytes,milliseconds:Math.round(performance.now()-start)};done.set(layers.v19,result);
 document.body.dataset.campusTrim=skipped?'partial':'v217';return result;
}
