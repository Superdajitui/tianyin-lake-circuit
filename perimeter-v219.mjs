// Campus perimeter V21.9, classified against the source campus line in Blender.
// Retains local roads, terrain, and the confirmed Mechanical Engineering blocks
// along the western border. Only verified exterior building pieces are detached.
// This patch changes no source textures, race route, timing or vehicle geometry.
const EXTERIOR={"base":["static_165_-5_-4","static_165_-5_-3","static_165_-5_-2","static_165_-5_4","static_165_-5_5","static_165_-4_-4","static_165_-4_2","static_165_-1_-4","static_165_-1_5","static_165_-1_6","static_165_0_-5","static_165_0_6","static_165_0_7","static_165_1_-5","static_165_1_-4","static_165_1_6","static_165_2_-5","static_165_2_-4","static_165_2_-3","static_165_2_6","static_165_3_-5","static_165_3_-4","static_165_3_-2","static_165_3_-1","static_165_3_1","static_165_3_6","static_165_3_7","static_165_4_0","static_165_4_2","static_165_4_6","static_165_5_-1","static_165_5_0","static_165_5_2","static_166_-5_-3","static_166_-5_1","static_166_-4_-4","static_166_-4_-3","static_166_-4_2","static_166_-4_3","static_166_-4_4","static_166_-1_-4","static_166_-1_5","static_166_0_-5","static_166_0_-4","static_166_0_-3","static_166_1_-4","static_166_2_-4","static_166_2_-3","static_166_2_-2","static_166_2_4","static_166_3_-2","static_166_3_-1","static_166_3_0","static_166_3_1","static_166_3_2","static_167_-5_-4","static_167_-5_-3","static_167_-5_-2","static_167_-5_4","static_167_-5_5","static_167_-4_-4","static_167_-4_2","static_167_-1_-4","static_167_-1_5","static_167_-1_6","static_167_0_-5","static_167_0_6","static_167_0_7","static_167_1_-5","static_167_1_-4","static_167_1_6","static_167_2_-5","static_167_2_-4","static_167_2_-3","static_167_2_6","static_167_3_-5","static_167_3_-4","static_167_3_-2","static_167_3_-1","static_167_3_1","static_167_3_6","static_167_3_7","static_167_4_0","static_167_4_2","static_167_4_6","static_167_5_-1","static_167_5_0","static_167_5_2","static_168_-6_4","static_168_-6_5","static_168_-5_-4","static_168_-5_-3","static_168_-5_1","static_168_-5_5","static_168_-4_-4","static_168_-4_4","static_168_-1_6","static_168_-1_7","static_168_0_-4","static_168_0_6","static_168_1_-5","static_168_1_-4","static_168_1_-2","static_168_1_7","static_168_2_-5","static_168_2_-4","static_168_2_-3","static_168_2_4","static_168_3_-5","static_168_3_-1","static_168_3_0","static_168_3_2","static_168_3_6","static_168_4_2","static_168_5_-1","static_168_5_0","static_168_5_2","static_169_-6_4","static_169_-6_5","static_169_-5_-4","static_169_-5_-3","static_169_-5_1","static_169_-5_5","static_169_-4_-4","static_169_-4_4","static_169_-1_6","static_169_-1_7","static_169_0_-4","static_169_0_6","static_169_1_-5","static_169_1_-4","static_169_1_-2","static_169_1_7","static_169_2_-5","static_169_2_-4","static_169_2_-3","static_169_2_4","static_169_3_-5","static_169_3_-1","static_169_3_0","static_169_3_2","static_169_3_6","static_169_4_2","static_169_5_-1","static_169_5_0","static_169_5_2","static_170_-5_-3","static_170_-5_4","static_170_-5_5","static_170_-4_-4","static_170_-4_-3","static_170_-4_-2","static_170_-4_2","static_170_-4_4","static_170_-4_5","static_170_-1_7","static_170_0_-4","static_170_0_-3","static_170_0_6","static_170_0_7","static_170_1_-4","static_170_2_-4","static_170_2_-3","static_170_2_6","static_170_3_-5","static_170_3_-4","static_170_3_-1","static_170_3_1","static_170_3_6","static_170_3_7","static_170_4_-1","static_170_4_2","static_170_5_-1","static_170_5_0","static_170_5_2","static_171_-6_5","static_171_-5_-4","static_171_-5_-3","static_171_-5_4","static_171_-5_5","static_171_-4_-4","static_171_-4_-3","static_171_-4_-2","static_171_-4_2","static_171_-4_4","static_171_-4_5","static_171_-1_6","static_171_-1_7","static_171_0_-4","static_171_0_-3","static_171_0_6","static_171_0_7","static_171_1_-5","static_171_1_-4","static_171_1_6","static_171_2_-5","static_171_2_-4","static_171_2_-3","static_171_2_-2","static_171_2_6","static_171_2_7","static_171_3_-5","static_171_3_-4","static_171_3_-1","static_171_3_0","static_171_3_1","static_171_3_6","static_171_3_7","static_171_4_-1","static_171_4_0","static_171_4_2","static_171_4_3","static_171_5_-1","static_171_5_0","static_171_5_2","static_171_5_3","static_172_-6_5","static_172_-5_-4","static_172_-5_-3","static_172_-5_4","static_172_-5_5","static_172_-4_-4","static_172_-4_-3","static_172_-4_4","static_172_-1_6","static_172_0_6","static_172_0_7","static_172_1_-5","static_172_1_6","static_172_2_-5","static_172_2_-4","static_172_2_-3","static_172_2_-2","static_172_2_7","static_172_3_-5","static_172_3_-4","static_172_3_0","static_172_3_1","static_172_3_6","static_172_3_7","static_172_4_-1","static_172_4_0","static_172_4_3","static_172_5_-1","static_172_5_0","static_172_5_3"],"scenery":["static_1_-3_-2","static_1_-2_-3","static_2_-3_-2","static_2_-2_-3","static_5_-3_-2","static_5_-2_-3"],"region":["V11_context_block_roof_-1_-3","V11_context_block_roof_-1_-4","V11_context_block_roof_-1_1","V11_context_block_roof_-2_-1","V11_context_block_roof_-2_-2","V11_context_block_roof_-2_-3","V11_context_block_roof_-2_0","V11_context_block_roof_-2_1","V11_context_block_roof_-2_2","V11_context_block_roof_-3_0","V11_context_block_roof_-3_1","V11_context_block_roof_-3_2","V11_context_block_roof_0_1","V11_context_block_roof_0_2","V11_context_block_roof_1_-3","V11_context_block_roof_1_0","V11_context_block_roof_1_1","V11_context_block_roof_1_2","V11_context_block_roof_2_-1","V11_context_block_roof_2_-2","V11_context_block_roof_2_-3","V11_context_block_roof_2_-4","V11_context_block_roof_2_1","V11_context_block_side_-1_-3","V11_context_block_side_-1_-4","V11_context_block_side_-1_1","V11_context_block_side_-2_-1","V11_context_block_side_-2_-2","V11_context_block_side_-2_-3","V11_context_block_side_-2_0","V11_context_block_side_-2_1","V11_context_block_side_-2_2","V11_context_block_side_-3_0","V11_context_block_side_-3_1","V11_context_block_side_-3_2","V11_context_block_side_0_1","V11_context_block_side_0_2","V11_context_block_side_1_-1","V11_context_block_side_1_-3","V11_context_block_side_1_0","V11_context_block_side_1_1","V11_context_block_side_1_2","V11_context_block_side_2_-1","V11_context_block_side_2_-2","V11_context_block_side_2_-3","V11_context_block_side_2_-4","V11_context_block_side_2_1","V11_context_roof_lip_-1_-3","V11_context_roof_lip_-1_1","V11_context_roof_lip_-2_-3","V11_context_roof_lip_-2_0","V11_context_roof_lip_-2_1","V11_context_roof_lip_-2_2","V11_context_roof_lip_-3_-1","V11_context_roof_lip_-3_0","V11_context_roof_lip_-3_1","V11_context_roof_lip_-3_2","V11_context_roof_lip_0_1","V11_context_roof_lip_0_2","V11_context_roof_lip_1_-1","V11_context_roof_lip_1_-3","V11_context_roof_lip_1_-4","V11_context_roof_lip_1_0","V11_context_roof_lip_1_1","V11_context_roof_lip_2_-1","V11_context_roof_lip_2_-2","V11_context_roof_lip_2_-3","V11_context_roof_lip_2_-4","V11_context_roof_lip_2_1","V11_context_suburb_roof_-1_-3","V11_context_suburb_roof_-1_1","V11_context_suburb_roof_-2_-1","V11_context_suburb_roof_-2_-3","V11_context_suburb_roof_-2_0","V11_context_suburb_roof_-2_1","V11_context_suburb_roof_-2_2","V11_context_suburb_roof_-3_-1","V11_context_suburb_roof_-3_0","V11_context_suburb_roof_-3_1","V11_context_suburb_roof_-3_2","V11_context_suburb_roof_0_1","V11_context_suburb_roof_0_2","V11_context_suburb_roof_1_-1","V11_context_suburb_roof_1_-2","V11_context_suburb_roof_1_-3","V11_context_suburb_roof_1_-4","V11_context_suburb_roof_1_0","V11_context_suburb_roof_1_1","V11_context_suburb_roof_1_2","V11_context_suburb_roof_2_-1","V11_context_suburb_roof_2_-2","V11_context_suburb_roof_2_-4","V11_context_suburb_roof_2_1","V11_context_suburb_roof_2_2","V11_context_suburb_side_-1_-3","V11_context_suburb_side_-1_1","V11_context_suburb_side_-2_-1","V11_context_suburb_side_-2_-3","V11_context_suburb_side_-2_0","V11_context_suburb_side_-2_1","V11_context_suburb_side_-2_2","V11_context_suburb_side_-3_-1","V11_context_suburb_side_-3_0","V11_context_suburb_side_-3_1","V11_context_suburb_side_-3_2","V11_context_suburb_side_0_1","V11_context_suburb_side_0_2","V11_context_suburb_side_1_-1","V11_context_suburb_side_1_-2","V11_context_suburb_side_1_-3","V11_context_suburb_side_1_-4","V11_context_suburb_side_1_0","V11_context_suburb_side_1_1","V11_context_suburb_side_1_2","V11_context_suburb_side_2_-1","V11_context_suburb_side_2_-2","V11_context_suburb_side_2_-4","V11_context_suburb_side_2_1","V11_context_suburb_side_2_2"]};
const WALK={"meshes":[["connect","V11_v11road_walk_1_-1",357,981,16,111]],"payload":"H4sIAAAAAAAC/23KIRZAUBSE4bkz7wnYiSpZo+QcQXoEK9IE51XFGlxUE7/5ayPWueOUIxUoaTvj3pcch8I+FCFE/I3kkiscqYV3MCcj09WYsyk8gZ/2BhTCDSRRjkpvAAAA"};
const done=new WeakMap();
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

async function walkPatch(T, layers){
 const zip=Uint8Array.from(atob(WALK.payload),s=>s.charCodeAt(0));
 let bytes;
 if(typeof DecompressionStream==='function')try{bytes=new Uint8Array(await new Response(new Blob([zip]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());}catch{}
 if(!bytes){
  const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');
  bytes=gunzipSync(zip);
 }
 if(bytes.length!==WALK.meshes.reduce((sum,m)=>sum+m[5],0))throw Error('campus walk patch payload size');
 let offset=0, altered=0;
 for(const [layer,name,nverts,nidx,n,len] of WALK.meshes){
  const buffer=bytes.subarray(offset,offset+=len),obj=layers[layer]?.getObjectByName(name);
  if(!obj?.isMesh)throw Error('campus path geometry missing');
  obj.geometry=reframe(T,obj.geometry,buffer,n,nverts,nidx).geom;
  altered++;
 }
 return altered;
}
export async function applyCampusPerimeterV219(T,layers,lite){
 const root=lite?layers.lite:layers.base;
 if(root&&done.has(root))return done.get(root);
 const start=performance.now();
 let removed=0, missing=0, walkMeshes=0;
 if(!lite)for(const [layer,names] of Object.entries(EXTERIOR)){
  const index=new Map();
  layers[layer]?.traverse(o=>{if(o.isMesh)index.set(o.name,o);});
  for(const name of names){
   const building=index.get(name);
   if(!building||!building.parent){missing++;continue;}
   building.removeFromParent();removed++;
  }
 }
 if(!lite)try{walkMeshes=await walkPatch(T,layers);}catch(e){console.warn('Legacy clinic path left unchanged:',e.message);}
 const result={removed, missing, walkMeshes, milliseconds:Math.round(performance.now()-start)};
 if(root)done.set(root,result);
 document.body.dataset.campusPerimeter=missing?'partial':'v219';
 return result;
}
