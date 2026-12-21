// Blender-authored real drivable East Stadium turnout, not a visual overlay.
let prepared;
export function prepareEastTurnV228(){
 if(!prepared)prepared=import('./east-turn-data-v228.mjs').then(async ({default:d})=>{
  const [common,cut]=await Promise.all([bytes(d.geom),unpack(d.edits)]);
  return {d,common,cut};
 });
 return prepared;
}
async function bytes(s){
 const p=Uint8Array.from(atob(s),c=>c.charCodeAt(0));
 if(typeof DecompressionStream==='function')try{return new Uint8Array(await new Response(new Blob([p]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());}catch{}
 const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');return gunzipSync(p);
}
async function unpack(item){
 if(!item.meshes.length)return [];
 const raw=await bytes(item.payload);
 if(raw.length!==item.meshes.reduce((sum,a)=>sum+a[4],0))throw Error('Campus priority recipe data invalid');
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




function artMesh(T,raw,descs,materials,group){
 let at=0,faces=0,meshes=0;
 const read=()=>{
  let n=0,s=0;
  while(at<raw.length&&s<28){
   const a=raw[at++];n+=(a&127)*2**s;
   if(a<128)return n%2?-(n+1)/2:n/2;
   s+=7;
  }
  throw Error('东操场网格编码无效');
 };
 for(const [name,P,F]of descs){
  const material=materials[name];
  if(!material||P<9||P%3||P>160000||F<3||F%3||F>270000)throw Error('东操场子网格数据不完整');
  const p=new Float32Array(P),ix=new Uint16Array(F),last=[0,0,0];
  for(let k=0;k<P;k++){
   const z=k%3;last[z]+=read();
   if(Math.abs(last[z])>10_000_000)throw Error('东操场顶点越界');
   p[k]=last[z]*.0001;
  }
  let n=0;
  for(let k=0;k<F;k++){
   n+=read();if(n<0||n>=P/3)throw Error('东操场子网格索引超出范围');ix[k]=n;
  }
  const u=new T.BufferGeometry();u.setAttribute('position',new T.BufferAttribute(p,3));u.setIndex(new T.BufferAttribute(ix,1));u.computeVertexNormals();u.computeBoundingBox();u.computeBoundingSphere();
  const m=new T.Mesh(u,material);m.name='v228_east_turn_'+name;group.add(m);faces+=F/3;meshes++;
 }
 if(at!==raw.byteLength)throw Error('东操场子网格数据不匹配');
 return {faces,meshes};
}
export async function applyEastTurnV228(T,scenes,layer,lite=false){
 const {d,common,cut}=await prepareEastTurnV228();
 const oldDeck=layer?.getObjectByName('v16_circuit_deck');
 if(!oldDeck?.isMesh||Array.isArray(oldDeck.material))throw Error('原路面几何不可用');
 const G=new T.Group();G.name='v228_east_turn';
 const standard=(name,color,metal=.0,rough=.93)=>{
  const m=new T.MeshStandardMaterial({color,metalness:metal,roughness:rough,side:T.DoubleSide});m.name=name;return m;
 };
 const materials={
  deck:oldDeck.material,
  plinth:standard('v228_barrier_concrete',0x747873),
  guard:standard('v228_galvanized_guard',0x747977,.23,.64),
  posts:standard('v228_open_fence_stanchions',0x555a56,.22,.67),
  screen:standard('v16_turn_fence_open_v228',0x505654,.10,.7),
  land:standard('v228_exposed_old_turn_turf',0x63764c,0.,.98)
 };
 const body=artMesh(T,common,d.art,materials,G);
 if(body.meshes!==5||!G.getObjectByName('v228_east_turn_deck'))throw Error('新赛道、路基或围栏网格不完整');
 const land=lite?d.lite:d.full;
 if(land.descriptors.length){
  const raw=await bytes(land.payload);
  artMesh(T,raw,land.descriptors,materials,G);
 }
 const edits=[];let offset=0,removed=0;
 for(const [name,p,i,n,len]of cut.rows??[]){
  const data=cut.raw.subarray(offset,offset+=len);
  const onlyLite=name.startsWith('v16_kept_v13_lite_fence_');
  const onlyFull=name.startsWith('v16_kept_static_');
  if(name!=='v16_circuit_deck'&&(lite?onlyFull:onlyLite))continue;
  const x=layer.getObjectByName(name);
  if(!x?.isMesh||x.isInstancedMesh)throw Error('旧赛道接缝几何不可用：'+name);
  const baked=reframe(T,x.geometry,data,n,p,i);
  edits.push([x,baked.geom]);removed+=n;
 }
 if(offset!==cut.raw.length||!edits.find(o=>o[0]===oldDeck)||edits.length!==(lite?3:9))
  throw Error('旧赛道拆除网格不完整');
 for(const [mesh,geometry]of edits)mesh.geometry=geometry;
 scenes.push(G);
 document.body.dataset.eastTurn='v228';
 return {group:G,faces:body.faces,edits:edits.length,cutSourceFaces:removed};
}
