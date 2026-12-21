// Blender-produced pedestrian bypass and lane paint corrections. All racing
// geometry and existing campus structures are intentionally out of scope.
const prepared=new Map(),adopted=new WeakMap();
export function prepareSportsV226(lite){
 const key=!!lite;
 if(!prepared.has(key)){
  const task=key?import('./sports-data-lite-v226.mjs'):import('./sports-data-full-v226.mjs');
  task.catch(()=>{});prepared.set(key,task);
 }
 return prepared.get(key);
}
async function bytes(s){
 const p=Uint8Array.from(atob(s),c=>c.charCodeAt(0));
 if(typeof DecompressionStream==='function')try{return new Uint8Array(await new Response(new Blob([p]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());}catch{}
 const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');return gunzipSync(p);
}
async function unpack(item){
 if(!item.meshes.length)return [];
 const raw=await bytes(item.payload);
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



export async function applySportsV226(T,scenes,layers,lite){
 if(adopted.has(scenes))return adopted.get(scenes);
 const {default:config}=await prepareSportsV226(lite);
 const [geometryBytes,work]=await Promise.all([bytes(config.meshes),unpack(config.edits)]);
 const group=new T.Group();group.name='v226_sports_paths';
 const dv=new DataView(geometryBytes.buffer,geometryBytes.byteOffset,geometryBytes.byteLength);
 const paints=new T.MeshStandardMaterial({color:0xf5eddb,roughness:.82,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1});
 paints.name='v226_athletics_paint';
 const pavement=new T.MeshStandardMaterial({color:0x8c9385,roughness:.91});
 pavement.name='v226_grandstand_walk_concrete';
 let o=0,triangles=0;
 for(const {id,pn,ind}of config.art){
  if(!id?.startsWith('v226_')||pn<12||pn%3||pn>72000||ind<3||ind%3||ind>120000||o+pn*4+ind*2>dv.byteLength)throw Error('Sports geometry data mismatch');
  const v=new Float32Array(pn),idx=new Uint16Array(ind);
  for(let j=0;j<pn;j++,o+=4)v[j]=dv.getInt32(o,true)*.0001;
  for(let j=0;j<ind;j++,o+=2){const t=dv.getUint16(o,true);if(t>=pn/3)throw Error('Sports index range');idx[j]=t;}
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.BufferAttribute(v,3));g.setIndex(new T.BufferAttribute(idx,1));
  g.computeVertexNormals();g.computeBoundingSphere();
  const m=new T.Mesh(g,id==='v226_grandstand_walk'?pavement:paints);m.name=id;group.add(m);triangles+=ind/3;
 }
 if(o!==dv.byteLength||group.children.length!==3)throw Error('Sports geometry completeness');
 const edits=[],hidden=[];let read=0;
 for(const [layer,name,vc,ic,n,length]of work.rows??[]){
  const m=layers[layer]?.getObjectByName(name);
  if(!m?.isMesh||m.isInstancedMesh||!name.startsWith('V11_v11road_'))throw Error('Sports path source '+name);
  const next=reframe(T,m.geometry,work.raw.subarray(read,read+length),n,vc,ic).geom;
  edits.push([m,next]);read+=length;
 }
 if(read!==(work.raw?.length??0))throw Error('Sports path payload mismatch');
 for(const [layer,name]of config.hide){
   const m=layers[layer]?.getObjectByName(name);
   if(!m?.isMesh||m.isInstancedMesh||!/^v14_sport_[01]_clay_mark$/.test(name))throw Error('Sports paint source '+name);
   hidden.push(m);
 }
 // Apply all visual edits atomically after confirming the installed source.
 for(const [m,g]of edits)m.geometry=g;
 for(const m of hidden)m.visible=false;
 scenes.push(group);
 const result={group,triangles,hidden:hidden.length,paths:edits.length};
 adopted.set(scenes,result);document.body.dataset.campusSports='v226';return result;
}
