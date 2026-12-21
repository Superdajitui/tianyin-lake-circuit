// Local Blender surface repairs for visible intersections only.
// Route, fence/collider, markings and newer pavement are kept untouched.
const dataByMode=new Map();
export function prepareRoadRepairV2211(lite){
 const mode=!!lite;
 if(!dataByMode.has(mode)){
  const p=mode?import('./campus-road-repair-data-lite-v2211.mjs'):import('./campus-road-repair-data-full-v2211.mjs');
  p.catch(()=>{});dataByMode.set(mode,p);
 }
 return dataByMode.get(mode);
}
async function bytes(s){
 const p=Uint8Array.from(atob(s),c=>c.charCodeAt(0));
 if(typeof DecompressionStream==='function')try{return new Uint8Array(await new Response(new Blob([p]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());}catch{}
 const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');return gunzipSync(p);
}
function reframe(T,g,bytes,n,vcount,icount){
 let p=0;const get=()=>{let n=0,f=1;for(let k=0;k<5&&p<bytes.length;k++){const b=bytes[p++];n+=(b&127)*f;if(b<128)return n;f*=128;}throw Error('mesh recipe');};
 const index=g.index?.array, old=k=>index?index[k]:k, polygonCount=icount/3;
 const positions=g.attributes.position;if((index?.length??positions.count)!==icount||positions.count!==vcount||g.groups.length||g.morphAttributes.position?.length)throw Error('exterior topology');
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

export async function applyRoadRepairV2211(T,scenes,layers,lite,pending){
 const {default:d}=await (pending??prepareRoadRepairV2211(lite));
 if(!Array.isArray(d.meshes)||d.meshes.length>250)throw Error('Invalid road repair recipe');
 const src=await bytes(d.payload),plan=[],seen=new Set();
 let offset=0;
 for(const [layer,name,positions,indices,faces,len] of d.meshes){
   if(!Number.isSafeInteger(faces)||faces<1||!Number.isSafeInteger(len)||len<2||offset+len>src.length||
     /(?:circuit.deck|raceway|east_turn_deck|(?:^|_)grid|timing|fence|curb|post|roof|(?:^|_)paint)/i.test(name))throw Error('Invalid road repair surface '+name);
   const roots=new Set([layers[layer],...scenes.filter(q=>q.name===layer)].filter(Boolean));
   const matches=new Set();
   for(const root of roots){
     const o=root.getObjectByName(name),g=o?.geometry;
     if(o?.isMesh&&!o.isInstancedMesh&&o.visible&&g?.attributes?.position?.count===positions&&(g.index?.count??positions)===indices)matches.add(o);
   }
   if(matches.size!==1)throw Error('Road repair source changed: '+name);
   const m=matches.values().next().value;
   if(seen.has(m))throw Error('Repeated road repair target '+name);
   seen.add(m);
   const frame=reframe(T,m.geometry,src.subarray(offset,offset+len),faces,positions,indices);
   plan.push([m,frame.geom]);offset+=len;
 }
 if(offset!==src.length)throw Error('Road repair recipe trailing bytes');
 for(const [m,next] of plan)m.geometry=next;
 document.body.dataset.roadRepair='v2211';return plan.length;
}
