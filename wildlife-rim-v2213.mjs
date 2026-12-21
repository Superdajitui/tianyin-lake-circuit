// Re-seat the short artificial rim of the old wildlife-reserve extrusion
// into the real adjacent terrain. The baked interior uses the same elevations.
// Roads, useful vegetation, the collision mesh and all other landscape stay put.
const loads=new Map(),done=new WeakSet();
export function prepareWildlifeRimV2213(lite){
 const key=!!lite;
 if(!loads.has(key)){
    const p=key?import('./wildlife-rim-data-lite-v2213.mjs'):import('./wildlife-rim-data-full-v2213.mjs');
    p.catch(()=>{});loads.set(key,p);
 }
 return loads.get(key);
}
async function unpack(s){
 const p=Uint8Array.from(atob(s),c=>c.charCodeAt(0));
 if(typeof DecompressionStream==='function'){
  try{return new Uint8Array(await new Response(new Blob([p]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());}catch{}
 }
 const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');
 return gunzipSync(p);
}
export async function applyWildlifeRimV2213(T,layers,lite,pending){
 const {default:d}=await(pending??prepareWildlifeRimV2213(lite));
 if(d.name!==(lite?'v14_ground_lite__Wildlife_Reserve':'static_8_1_2')||
   !Number.isSafeInteger(d.v)||d.v<120||d.v>28000||![2,4].includes(d.iw)||
   !Number.isSafeInteger(d.index)||d.index<120||d.index>145000||d.index%3!==0)throw Error('Wildlife rim data mismatch');
 const m=layers[d.layer]?.getObjectByName(d.name),g=m?.geometry;
 if(!m?.isMesh||!m.visible||m.isInstancedMesh||m.material?.name!==d.material||
   g?.attributes?.position?.count!==d.oldv||g.index?.count!==d.oldi)throw Error('Wildlife rim source mismatch');
 if(done.has(m))return 0;
 const b=await unpack(d.data),size=d.v*12;
 if(b.length!==size+d.index*d.iw)throw Error('Wildlife rim data size mismatch');
 const p=new DataView(b.buffer,b.byteOffset,b.byteLength), xyz=new Float32Array(d.v*3);
 const index=d.iw===2?new Uint16Array(d.index):new Uint32Array(d.index),q=new T.Vector3();
 m.updateWorldMatrix(true,false);const inv=m.matrixWorld.clone().invert();
 for(let i=0;i<d.v;i++){
  const k=i*12,x=p.getInt32(k,true)*.001,y=p.getInt32(k+4,true)*.001,z=p.getInt32(k+8,true)*.001;
  if(x<45||x>485||y< -4||y>7||z<340||z>670)throw Error('Wildlife rim geometry outside verified bounds');
  q.set(x,y,z).applyMatrix4(inv).toArray(xyz,i*3);
 }
 for(let i=0;i<index.length;i++){
  const k=size+i*d.iw,v=d.iw===2?p.getUint16(k,true):p.getUint32(k,true);
  if(v>=d.v)throw Error('Wildlife rim out of topology bounds');
  index[i]=v;
 }
 const next=new T.BufferGeometry();next.setAttribute('position',new T.BufferAttribute(xyz,3));next.setIndex(new T.BufferAttribute(index,1));
 next.computeVertexNormals();next.computeBoundingBox();next.computeBoundingSphere();
 if(done.has(m))return 0;
 m.geometry=next;done.add(m);
 document.body.dataset.wildlifeRim='v2213';return d.index/3;
}
