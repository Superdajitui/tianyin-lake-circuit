import {loadCampus34, unpack} from './campus-v33.mjs?r=38';
import {downloadJSON,downloadBytes} from './boot-transport-v214.mjs?r=34';
import {batchCampus} from './scene-njit.mjs?r=38';

const root=new URL('./assets/campus-v38/',import.meta.url);
const validHash=h=>typeof h==='string'&&/^[0-9a-f]{64}$/.test(h);

// Inverse of source/njit38/pack.py. The GLB header and images are unchanged.
export function restoreLayer(raw){
 const n=new DataView(raw).getUint32(12,true);
 const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,20,n)));
 for(const a of doc.accessors){
   const v=doc.bufferViews[a.bufferView],size=v.byteLength,count=a.count;
   if(size<8192)continue;
   const offset=28+n+v.byteOffset,stride=size/count;
   if(!Number.isInteger(stride)||stride<1||stride>16)throw Error('校园增量步长异常');
   const dest=new Uint8Array(raw,offset,size),src=dest.slice();
   for(let j=0;j<stride;j++){
     let k=count*j;
     for(let i=j;i<size;i+=stride)dest[i]=src[k++];
   }
   const Type=a.componentType===5123?Uint16Array:a.componentType===5125?Uint32Array:Uint8Array;
   const data=new Type(raw,offset,size/Type.BYTES_PER_ELEMENT),step=stride/Type.BYTES_PER_ELEMENT;
   for(let i=step;i<data.length;i++)data[i]+=data[i-step];
 }
 return raw;
}
async function loadLayer(loader){
 const m=await downloadJSON(new URL('manifest.json',root));
 if(m.version!==38||m.encoding!=='delta-planes-gzip'||!validHash(m.layerSHA256)||
    !Array.isArray(m.parts)||!m.parts.length||m.parts.length>32||m.unpackedBytes>24e6||
    m.parts.some(([key,size,sha],i)=>key!=='part-'+String(i).padStart(2,'0')+'.bin'||
       !Number.isInteger(size)||size<1||size>320000||!validHash(sha))||
    m.parts.reduce((n,p)=>n+p[1],0)!==m.bytes)throw Error('林木与道路清单无效');
 const zipped=new Uint8Array(m.bytes);
 let next=0,offset=0;
 async function worker(){
   while(next<m.parts.length){
     const [file,bytes,expectedSHA256]=m.parts[next++],at=offset;
     offset+=bytes;
     zipped.set(new Uint8Array(await downloadBytes(new URL(file,root),{
       source:'campus38',bytes,expectedSHA256,keep:false
     })),at);
   }
 }
 await Promise.all([worker(),worker(),worker()]);
 const raw=await unpack(zipped);
 if(raw.byteLength!==m.unpackedBytes)throw Error('校园增量长度异常');
 restoreLayer(raw);
 if(globalThis.crypto?.subtle){
   const sum=new Uint8Array(await crypto.subtle.digest('SHA-256',raw));
   if(Array.from(sum,x=>x.toString(16).padStart(2,'0')).join('')!==m.layerSHA256)throw Error('校园增量校验失败');
 }
 const {scene,parser}=await loader.parseAsync(raw,root.href);
 return {scene,meta:parser.json.extras,m};
}

// At a distance keep all seven crown lobes. Their middle rings and the secondary
// limbs no longer resolve. The index-only LOD shares every original attribute.
function distantGeometry(T,g,bark){
 const coarse=new T.BufferGeometry(),idx=[];
 for(const [name,a] of Object.entries(g.attributes))coarse.setAttribute(name,a);
 if(bark){
   for(let j=0;j<7;j++){
     const k=(j+1)%7;
     idx.push(j,k,k+28,j,k+28,j+28);
   }
 }else{
   let head=Math.min(...g.index.array);
   for(let i=0;i<7;i++){
     const ring=head+2;
     for(let j=0;j<6;j++){
       const a=ring+j,b=ring+(j+1)%6;
       idx.push(a,b,head,b,a,head+1);
     }
     head+=2+(i===6?14:12);
   }
   if(head!==g.attributes.position.count)throw Error('树冠细节层与网格不匹配');
 }
 coarse.setIndex(idx);
 return coarse;
}
function groves(T,layer,mobile,expected,limit){
 const trees=[],roads=[];
 let total=0;
 for(const node of layer.children){
   if(node.isMesh&&Number.isInteger(node.userData.raceIndices)){
     const m=node.material;
     // Blender UVs already express 1.92 m per repeat, including the risers.
     for(const tex of new Set([m.map,m.normalMap,m.roughnessMap,m.metalnessMap])){
       if(!tex)continue;
       tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.repeat.set(1,1);
       tex.generateMipmaps=true;tex.minFilter=T.LinearMipmapLinearFilter;
       tex.magFilter=T.LinearFilter;tex.anisotropy=Math.min(limit||1,mobile?8:16);
       tex.needsUpdate=true;
     }
     roads.push(node);continue;
   }
   const keep=node.userData.raceInstances,parts=[];
   node.traverse(o=>{if(o.isInstancedMesh)parts.push(o);});
   if(!Number.isInteger(keep)||parts.length!==2)throw Error('林木实例数据缺失');
   const n=parts[0].count,source=parts[0].instanceMatrix.array.slice();
   total+=n;
   const coarse=parts.map(o=>{
     const low=new T.InstancedMesh(distantGeometry(T,o.geometry,o.material.name==='Mat_Tree_Bark'),o.material,n);
     low.name=o.name+'_Far';node.add(low);
     o.frustumCulled=low.frustumCulled=false;
     return low;
   });
   // The paired draw calls read one transform buffer for trunks and crowns.
   parts[1].instanceMatrix=parts[0].instanceMatrix;
   coarse[1].instanceMatrix=coarse[0].instanceMatrix;
   trees.push({source,n,keep,parts,coarse});
 }
 if(total!==expected||roads.length!==7)throw Error('校园绿化或道路不完整');
 let race=false,moved=true;
 const last=new T.Vector3(),dir=new T.Vector3(),previous=new T.Vector3();
 function update(camera){
   camera.getWorldDirection(dir);
   if(!moved&&last.distanceToSquared(camera.position)<256&&previous.dot(dir)>.996)return;
   moved=false;last.copy(camera.position);previous.copy(dir);
   const x=last.x-49,y=last.y,z=last.z-265;
   const radius=mobile?180:295,limit=race?Math.min(camera.far+35,560):Infinity;
   for(const {source,n,keep,parts,coarse} of trees){
     const near=parts[0].instanceMatrix,far=coarse[0].instanceMatrix;
     let hi=0,lo=0;
     for(let i=0,end=(race?keep:n)*16;i<end;i+=16){
       const dx=source[i+12]-x,dy=source[i+13]-y,dz=source[i+14]-z;
       if(dx*dir.x+dy*dir.y+dz*dir.z< -52)continue;
       const d=dx*dx+dy*dy+dz*dz;
       if(d>limit*limit)continue;
       const fine=d<radius*radius,out=fine?near.array:far.array,at=(fine?hi++:lo++)*16;
       for(let j=0;j<16;j++)out[at+j]=source[i+j];
     }
     near.needsUpdate=far.needsUpdate=true;
     parts[0].count=parts[1].count=hi;coarse[0].count=coarse[1].count=lo;
   }
 }
 function mode(active){
   race=active;moved=true;
   for(const o of roads)o.geometry.setDrawRange(0,race?o.userData.raceIndices:o.geometry.index.count);
 }
 return {update,mode};
}
export async function loadCampus38(T,loader,mobile,limit){
 const [campus,{scene:layer,meta,m}]=await Promise.all([loadCampus34(T,loader),loadLayer(loader)]);
 if(campus.userData.baseSHA256!==m.baseSHA256)throw Error('校园底模版本不一致');
 const removed=new Set(meta.remove);
 for(const obj of campus.children.slice()){
   if(!obj.isMesh)continue;
   if(removed.has(obj.name)){
     campus.remove(obj);obj.geometry.dispose();obj.material.dispose();continue;
   }
   if(meta.rename[obj.name])obj.material.name=meta.rename[obj.name];
   const moves=meta.moves[obj.name];
   if(!moves)continue;
   const a=obj.geometry.attributes.position.array;
   for(const [lo,hi,x,y,z] of moves)for(let i=3*lo;i<3*hi;i+=3){
     a[i]+=x;a[i+1]+=y;a[i+2]+=z;
   }
   obj.geometry.computeBoundingSphere();obj.geometry.computeBoundingBox();
 }
 const original=batchCampus(T,campus);
 const grove=groves(T,layer,mobile,m.instances,limit);
 campus.add(layer);
 let clear;
 function mode(active,ranges){
   if(active&&!clear){
     clear={};
     for(const [key,v] of Object.entries(ranges))if(!removed.has(key))clear[key]=v.slice();
     for(const [key,v] of Object.entries(meta.moves))(clear[key]??=[]).push(...v);
   }
   original(active,clear);grove.mode(active);
 }
 return {campus,mode,update:grove.update};
}

// Conservative height envelope for the extra few metres of close zoom.
// Bake only on the first low orbit. Look up neighbouring cells on close views.
// No per-frame intersection tests against the full campus.
export function closeupFloor(T,campus){
 const terrain=campus.getObjectByName('Terrain');
 const ground=campus.userData.heightAt;
 const cell=1.5,side=Math.ceil(2048/cell)+2;
 const grid=terrain.geometry.attributes.position;
 const first=new T.Vector3().fromBufferAttribute(grid,0).applyMatrix4(terrain.matrixWorld);
 let peaks=null;
 function bake(){
   peaks=new Int16Array(side*side).fill(-30000);
   const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3();
   campus.traverse(o=>{
     if(!o.isMesh||o.isInstancedMesh||o===terrain||!o.geometry.index)return;
     const g=o.geometry,p=g.attributes.position,tag=g.attributes.campusKind,idx=g.index.array;
     const m=o.matrixWorld;
     for(let j=0;j<idx.length;j+=3){
       const i=idx[j];
       const kind=tag?tag.getX(i):0;
       if(kind>=3&&kind<=7)continue;
       a.fromBufferAttribute(p,i).applyMatrix4(m);
       b.fromBufferAttribute(p,idx[j+1]).applyMatrix4(m);
       c.fromBufferAttribute(p,idx[j+2]).applyMatrix4(m);
       // Include wall edges as well as roofs. Mark adjacent cells for a
       // little horizontal clearance from the facade at shallow angles.
       const h=Math.ceil(100*Math.max(a.y,b.y,c.y));
       const x0=Math.max(0,Math.floor((Math.min(a.x,b.x,c.x)-first.x-.65)/cell));
       const x1=Math.min(side-1,Math.floor((Math.max(a.x,b.x,c.x)-first.x+.65)/cell));
       const z0=Math.max(0,Math.floor((Math.min(a.z,b.z,c.z)-first.z-.65)/cell));
       const z1=Math.min(side-1,Math.floor((Math.max(a.z,b.z,c.z)-first.z+.65)/cell));
       for(let z=z0;z<=z1;z++)for(let x=x0;x<=x1;x++){
         const k=x+z*side;
         if(peaks[k]<h)peaks[k]=h;
       }
     }
   });
 }
 return (x,z)=>{
   if(!peaks)bake();
   const u=(x-first.x)/cell,v=(z-first.z)/cell,i=Math.floor(u),j=Math.floor(v);
   const base=ground(x,z);
   let floor=base;
   // Feather the approach to a high wall without lowering its safety envelope.
   for(let b=Math.max(0,j-4);b<=Math.min(side-1,j+4);b++){
     const dz=Math.max(0,Math.abs(b+.5-v)-.5);
     for(let a=Math.max(0,i-4);a<=Math.min(side-1,i+4);a++){
       const h=peaks[a+b*side]*.01;
       if(h<=floor)continue;
       const dx=Math.max(0,Math.abs(a+.5-u)-.5);
       const t=Math.min(1,Math.sqrt(dx*dx+dz*dz)/4);
       floor=Math.max(floor,h-(h-base)*t*t*(3-2*t));
     }
   }
   return floor;
 };
}
