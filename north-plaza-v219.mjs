import {northPlazaData as DATA} from './north-plaza-data-v219.mjs';
import {getModelDecoder} from './model-decoder-v21.mjs?v=21';
const directory=new URL('./assets/north-plaza-v219/',import.meta.url);
const hex=bytes=>Array.from(new Uint8Array(bytes),x=>x.toString(16).padStart(2,'0')).join('');
const agrees=async(buffer,want)=>hex(await crypto.subtle.digest('SHA-256',buffer))===want;
function glbCheck(bytes,want){
 if(bytes.byteLength!==want||want<20)return false;
 const v=new DataView(bytes);
 return v.getUint32(0,true)===0x46546c67&&v.getUint32(4,true)===2&&v.getUint32(8,true)===want;
}
async function unpack(zip,pack){
 let buf;
 if(typeof DecompressionStream==='function'){
  try{buf=await new Response(new Blob([zip]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();}catch{}
 }
 if(!buf){
  const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');
  const d=gunzipSync(zip);buf=d.buffer.slice(d.byteOffset,d.byteOffset+d.byteLength);
 }
 if(!glbCheck(buf,pack.unpacked)||!await agrees(buf,pack.sha))throw Error('North plaza GLB mismatch');
 return buf;
}
// Safe to call immediately after the main stage requests are queued. At most
// two small requests, independently authenticated, never a core startup gate.
export function prepareNorthPlazaV219(lite){
 const pack=DATA.bundle[lite?'lite':'full'],aborter=new AbortController();
 let hard=0,why='pending';
 const promise=(async()=>{
  if(typeof globalThis.crypto?.subtle?.digest!=='function'){why='no verification';return null;}
  hard=setTimeout(()=>aborter.abort(),28000);
  const blocks=new Array(pack.parts.length);
  let cursor=0;
  async function worker(){
   while(cursor<pack.parts.length){
    const i=cursor++,p=pack.parts[i];
    const r=await fetch(new URL(p.file,directory),{cache:'force-cache',credentials:'same-origin',signal:aborter.signal});
    if(!r.ok||r.type==='opaque')throw Error('North plaza data unavailable');
    const data=await r.arrayBuffer();
    if(data.byteLength!==p.bytes||!await agrees(data,p.sha))throw Error('North plaza compressed part mismatch');
    blocks[i]=new Uint8Array(data);
   }
  }
  await Promise.all([worker(),worker()]);
  const bytes=new Uint8Array(pack.bytes);let i=0;
  for(const b of blocks){bytes.set(b,i);i+=b.length;}
  if(i!==bytes.length)throw Error('North plaza pack incomplete');
  const result=await unpack(bytes,pack);why='ok';return result;
 })().catch(e=>{why=e.message||'optional';aborter.abort();return null;}).finally(()=>clearTimeout(hard));
 return {promise,abort:()=>aborter.abort(),status:()=>why};
}
function sliceIndex(T,object,contains){
 if(!object?.isMesh||object.isInstancedMesh||Array.isArray(object.material))return null;
 object.updateWorldMatrix(true,false);
 const g=object.geometry,p=g.getAttribute('position'),idx=g.index?.array;
 if(!p||g.groups.length)return null;
 const a=idx?.length??p.count;if(a%3)return null;
 const inside=new Uint8Array(p.count),v=new T.Vector3();
 for(let i=0;i<p.count;i++){
  v.fromBufferAttribute(p,i).applyMatrix4(object.matrixWorld);
  if(contains(v.x,v.z))inside[i]=1;
 }
 const result=[];let removed=0;
 for(let i=0;i<a;i+=3){
  const j=idx?idx[i]:i,k=idx?idx[i+1]:i+1,l=idx?idx[i+2]:i+2;
  if(inside[j]&&inside[k]&&inside[l])removed++;
  else result.push(j,k,l);
 }
 if(!removed||!result.length)return removed?{hide:object,removed}:null;
 const geom=new T.BufferGeometry();geom.name=g.name;
 for(const [key,attr]of Object.entries(g.attributes))geom.setAttribute(key,attr);
 geom.setIndex(result);geom.boundingBox=g.boundingBox?.clone()??null;geom.boundingSphere=g.boundingSphere?.clone()??null;
 return {object,geom,removed};
}
const rect=[-98.4,-219.8,-30.4,-139.6];
const within=(x,z,r)=>x>=r[0]&&x<=r[2]&&z>=r[1]&&z<=r[3];
function find(root,id){const o=root?.getObjectByName(id);if(!o?.isMesh)throw Error('North plaza source missing '+id);return o;}
function finish(status){document.body.dataset.northPlaza=status;return null;}
export async function applyNorthPlazaV219(T,loader,layers,lite,pending){
 if(!pending?.promise)return finish('baseline');
 let timeout;
 try{
  // If the main scene has already loaded, the optional plaza can delay entry
  // for at most four seconds (including decode). On failure no geometry changes.
  const expiry=new Promise(resolve=>{timeout=setTimeout(()=>{pending.abort();resolve(null);},4000);});
  const loaded=(async()=>{
   const bytes=await pending.promise;if(!bytes)return null;
   loader.setMeshoptDecoder(await getModelDecoder());
   return (await loader.parseAsync(bytes,directory.href)).scene;
  })();
  const group=await Promise.race([loaded,expiry]);
  if(!group)return finish('baseline');
  group.name='north_plaza_v219';let meshes=0;
  const section=new Set();
  group.traverse(o=>{
   if(!o.isMesh)return;
   if(!o.geometry.attributes.position?.count)throw Error('Empty north mesh');
   const f=o.name.match(/^v219_(0[1-9]|10)_/);if(f)section.add(f[1]);
   meshes++;
  });
  if(meshes!==DATA.bundle[lite?'lite':'full'].meshes||!['01','02','03','05','06','07','08'].every(s=>section.has(s)))throw Error('North plaza topology mismatch');
  const expected=new T.Box3().setFromObject(group);
  if(!expected.isEmpty()&&expected.min.x>=-103&&expected.max.x<=97&&expected.min.z>=-260&&expected.max.z<=-130&&expected.min.y>=-4&&expected.max.y<28){
   const hide=DATA.oldParcel.map(n=>find(layers.v17,n)),edits=[];
   let diningRemoved=0, plantRemoved=0;
   if(lite)for(const n of DATA.litePlaceholder)hide.push(find(layers.lite,n));
   else for(const n of DATA.baseDining){
    const o=find(layers.base,n);
    const r=sliceIndex(T,o,(x,z)=>within(x,z,rect));
    if(r){diningRemoved+=r.removed;edits.push(r);}
   }
   if(!lite&&diningRemoved<600)throw Error('Legacy first canteen source incomplete');
   for(const n of ['v17_trackside_canopies_0','v17_trackside_canopies_1','v17_trackside_canopies_2','v17_trackside_tree_trunks']){
    const o=layers.v17?.getObjectByName(n);
    const r=sliceIndex(T,o,(x,z)=>DATA.plantMasks.some(a=>within(x,z,a)));
    if(r){edits.push(r);plantRemoved+=r.removed;}
   }
   // Commit only after all named meshes, bounds and edits prepared.
   for(const o of hide)o.visible=false;
   for(const r of edits){if(r.hide)r.hide.visible=false;else r.object.geometry=r.geom;}
   document.body.dataset.northPlaza=lite?'v219-lite':'v219-full';
   return {group,meshes,hidden:hide.length,diningRemoved,plantRemoved};
  }
  throw Error('North plaza geometry outside its review area');
 }catch(e){
  console.warn('Optional north plaza left unchanged:',e.message);
  return finish('baseline');
 }finally{clearTimeout(timeout);}
}
