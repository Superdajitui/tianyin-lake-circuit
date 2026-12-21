// The off-track roads are baked in Blender against the local campus terrain.
// Race deck, timing, kerbs and collision meshes are deliberately never edited.
const ready=new Map(),completed=new WeakMap();
export function prepareCampusRoadsV227(lite){
 const k=!!lite;
 if(!ready.has(k)){
  const p=k?import('./campus-roads-data-lite-v227.mjs'):import('./campus-roads-data-full-v227.mjs');
  ready.set(k,p);p.catch(()=>{});
 }
 return ready.get(k);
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




function construct(T,data,raw){
 const b=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
 const group=new T.Group();group.name='v227_satellite_campus_roads';
 const colors={west:0x656963,north:0x80807a,east:0x7c807a,east_verge:0x657654};
 let at=0,t=0;
 for(const [n,P,I]of data.art){
  if(!(n in colors)||P<9||P%3||I<3||I%3||at+P*4+I*2>b.byteLength)throw Error('Campus road data size mismatch');
  const p=new Float32Array(P),idx=new Uint16Array(I);
  for(let j=0;j<P;j++,at+=4)p[j]=b.getInt32(at,true)*.001;
  for(let j=0;j<I;j++,at+=2){
   idx[j]=b.getUint16(at,true);if(idx[j]>=P/3)throw Error('Campus roadway index mismatch');
  }
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setIndex(new T.BufferAttribute(idx,1));g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
  const m=new T.MeshStandardMaterial({color:colors[n],roughness:.94,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1});
  m.name='v227_'+n+'_terrain_draped_paving';
  const mesh=new T.Mesh(g,m);mesh.name=n==='east_verge'?'v227_east_sport_verge':'v227_'+n+'_satellite_road';group.add(mesh);t+=I/3;
 }
 if(at!==b.byteLength||group.children.length!==4)throw Error('Incomplete campus road mesh');
 return {group,triangles:t};
}
function translatedCourt(T,o,expected){
 const g=o.geometry, p=g.attributes.position,a=new Float32Array(p.count*3),v=new T.Vector3();
 const inv=new T.Matrix4().copy(o.matrixWorld).invert();
 let i=0;
 for(let j=0;j<p.count;j++){
  v.fromBufferAttribute(p,j).applyMatrix4(o.matrixWorld);
  if(v.x<450){v.x-=6.2;i++;}
  v.applyMatrix4(inv).toArray(a,3*j);
 }
 if(i!==expected)throw Error('Campus court shift partition mismatch');
 const next=g.clone();next.setAttribute('position',new T.BufferAttribute(a,3));next.computeBoundingBox();next.computeBoundingSphere();
 return next;
}
export async function applyCampusRoadsV227(T,scenes,layers,lite){
 if(completed.has(scenes))return completed.get(scenes);
 const t=performance.now();let timer;
 try{
  const {default:d}=await Promise.race([prepareCampusRoadsV227(lite),new Promise((_,rej)=>{timer=setTimeout(()=>rej(Error('Campus road decoration timed out')),4600)})]);clearTimeout(timer);
  const [raw,edited,green]=await Promise.all([bytes(d.mesh),unpack(d.edits),unpack(d.courtEdits)]);
  const made=construct(T,d,raw),old=[],court=[],legacy=[];let offset=0;
  for(const [layer,name,p,i,n,len]of edited.rows??[]){
   const o=layers[layer]?.getObjectByName(name);
   if(!o?.isMesh||o.isInstancedMesh||!(/^(?:v17_keep_)?V11_v11road_/.test(name)))throw Error('Missing campus road patch '+name);
   const next=reframe(T,o.geometry,edited.raw.subarray(offset,offset+=len),n,p,i).geom;
   old.push([o,next]);
  }
    offset=0;
  for(const [layer,name,p,i,n,len]of green.rows??[]){
   const o=layers[layer]?.getObjectByName(name);
   if(!o?.isMesh||o.isInstancedMesh||!/(?:ground_|grass|lake_turf|terrain_reclaimed)/i.test(name)||/(?:circuit|deck|kerb|fence)/i.test(name))
    throw Error('Missing campus court terrain source '+name);
   const next=reframe(T,o.geometry,green.raw.subarray(offset,offset+=len),n,p,i).geom;
   old.push([o,next]);
  }
  for(const [name,P,I,C]of d.courts){
   const o=layers.v19?.getObjectByName(name),g=o?.geometry,pts=g?.attributes?.position;
   if(!o?.isMesh||o.isInstancedMesh||pts?.count!==P||(g.index?.count??P)!==I||!/^v19_(?:basket_|volley_|court_|sport_)/.test(name))throw Error('Missing campus court bank '+name);
   o.updateWorldMatrix(true,false);court.push([o,translatedCourt(T,o,C)]);
  }
  for(const g of scenes){
   const o=g.getObjectByName('v226_grandstand_walk');
   if(o?.isMesh)legacy.push(o);
  }
  // No visible geometry changes happen until every source has been verified.
  for(const [o,g]of old)o.geometry=g;
  for(const [o,g]of court)o.geometry=g;
  legacy.forEach(o=>{o.visible=false;});
  scenes.push(made.group);
  const result={triangles:made.triangles,roadTiles:old.length,courtMeshes:court.length,retiredWalks:legacy.length,milliseconds:Math.round(performance.now()-t)};
  completed.set(scenes,result);document.body.dataset.campusRoads='v227';
  return result;
 }catch(e){
  clearTimeout(timer);document.body.dataset.campusRoads='baseline';console.warn('Optional campus road reconstruction left unchanged:',e.message);
  const result={baseline:true,reason:e.message};completed.set(scenes,result);return result;
 }
}
