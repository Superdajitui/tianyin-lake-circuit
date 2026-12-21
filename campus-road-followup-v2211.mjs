// Blender: mask the old verge against the exact main carriageway and retire
// the redundant sports-area concrete/pedestrian underlay on the same footprint.
// Keep both race deck buffers, all race marks, and the body collider unchanged.
const recipes={"full":{"meshes":[["v13","v13_trim_finish_v12_verge_repair",135,264,35,2494],["Scene","v19_keep_v14_safe_east_concrete",1351,4410,32,678],["Scene","v19_east_continuous_walk",835,1857,36,462]],"payload":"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"},"lite":{"meshes":[["Scene","v19_east_continuous_walk",856,1884,33,320]],"payload":"ogMAAAEBArR9AwABUAAAAAAAAAACAAEAKwEBApfOPAIAAwICAgHXmDQC6o8xAwQCAwIAAAECAuixAwGo5wsBAwQAAQIAlfAOAsr4JAMEAgABAgDjwBsC5I4kAgMEAAICArWHGwCcvyQAAQMDBAAAAQIA4qkdAq+tIgIDBAACAgKb8RsAndYiAAEDAwQAAAECAOroHwLN8B8CAwQAAgIC0NIdAJWXIAABAwMEAAABAgCJhiQC5dcbAgMEAAICArKPIAD2+RsDBAAAAQMAAQIA0qgpAtO2FgIDBAACAgKaqCQArdcWAAEDAwQAAAECAPW2MQLtrw4DBAIAAgICrMkpAIrJDgADBAMAAQACAgKS0DEAmngDBAAAAQMAAQIA5Yc/AoR2AgMEAAECAvuJPwGq9TwBAwQAAAAAAAAAAAAAAQA="}};
const eligible=new Set(['v13_trim_finish_v12_verge_repair','v19_keep_v14_safe_east_concrete','v19_east_continuous_walk']);
function reframe(T,g,bytes,n,vcount,icount){
 let p=0;const get=()=>{let n=0,f=1;for(let k=0;k<5&&p<bytes.length;k++){const b=bytes[p++];n+=(b&127)*f;if(b<128)return n;f*=128;}throw Error('mesh recipe');};
 const index=g.index?.array, old=k=>index?index[k]:k, polygonCount=icount/3;
 const positions=g.attributes.position;if((index?.length??positions.count)!==icount||positions.count!==vcount||g.groups.length||g.morphAttributes.position?.length)throw Error('road detail topology');
 const added=[],weights=[],out=[];let face=-1,prev=0;
 const Q=1048575;
 for(let j=0;j<n;j++){
  face+=get()+1;if(face>=polygonCount)throw Error('out of range face');
  const end=3*face;for(let i=prev;i<end;i++)out.push(old(i));prev=end+3;
  const nt=get();if(!nt)continue;if(nt>10000)throw Error('road detail face size');
  const a=old(end),b=old(end+1),c=old(end+2),refs=[a,b,c];
  for(let i=0,N=get();i<N;i++){
   const tag=bytes[p++];let u=0,v=0;
   if(tag===0)v=get();else if(tag===1)u=get();else if(tag===2){u=get();v=Q-u;}else if(tag===3){u=get();v=get();}else throw Error('surface vertex tag');
   if(u<0||v<0||u+v>Q)throw Error('surface weights');
   refs.push(vcount+added.length/3);added.push(a,b,c);weights.push(u/Q,v/Q);
  }
  for(let i=0;i<nt*3;i++){const r=get();if(r>=refs.length)throw Error('road detail surface index');out.push(refs[r]);}
 }
 if(p!==bytes.length)throw Error('road detail trailing bytes');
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


export function applyCampusRoadFollowupV2211(T,scenes,layers,lite){
 const d=recipes[lite?'lite':'full'],plan=[];
 if(!d||!Array.isArray(d.meshes)||d.meshes.length>3)throw Error('Invalid follow-up recipes');
 const src=Uint8Array.from(atob(d.payload),c=>c.charCodeAt(0));let offset=0;
 const seen=new Set();
 for(const [layer,name,pn,i,faces,len] of d.meshes){
  if(!eligible.has(name)||!Number.isSafeInteger(faces)||faces<1||!Number.isSafeInteger(len)||len<2||offset+len>src.length)throw Error('Road detail invalid mesh '+name);
  const roots=new Set([layers[layer],...scenes.filter(q=>q.name===layer)].filter(Boolean));
  const matches=new Set();
  for(const r of roots){
   const o=r.getObjectByName(name),g=o?.geometry;
   if(o?.isMesh&&!o.isInstancedMesh&&o.visible&&g?.attributes?.position?.count===pn&&(g.index?.count??pn)===i)matches.add(o);
  }
  if(matches.size!==1)throw Error('Road detail source changed: '+name);
  const m=matches.values().next().value;
  if(seen.has(m))throw Error('Road detail duplicate target');
  seen.add(m);const {geom}=reframe(T,m.geometry,src.subarray(offset,offset+len),faces,pn,i);
  plan.push([m,geom]);offset+=len;
 }
 if(offset!==src.length)throw Error('Road detail payload mismatch');
 for(const [m,g] of plan)m.geometry=g;
 document.body.dataset.campusRoadFollowup='v2211';return plan.length;
}
