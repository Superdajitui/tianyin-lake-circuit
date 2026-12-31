import {loadCampus34, unpack} from './campus-v33.mjs?r=39';
import {downloadJSON,downloadBytes} from './boot-transport-v214.mjs?r=34';
import {batchCampus} from './scene-njit.mjs?r=39';

const root=new URL('./assets/campus-v39/',import.meta.url);
const validHash=h=>typeof h==='string'&&/^[0-9a-f]{64}$/.test(h);

// Inverse of source/njit39/pack.py. The GLB header and images are unchanged.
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
 if(m.version!==39||m.encoding!=='delta-planes-gzip'||!validHash(m.layerSHA256)||
    !Array.isArray(m.parts)||!m.parts.length||m.parts.length>72||m.unpackedBytes>40e6||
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
       source:'campus39',bytes,expectedSHA256,keep:false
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

// The first five rings form the trunk. Crown quads are interleaved by
// branch. A prefix retains shoots at every height, with the original UVs.
function distantGeometry(T,g,bark){
 const coarse=new T.BufferGeometry();
 for(const [name,a] of Object.entries(g.attributes))coarse.setAttribute(name,a);
 coarse.setIndex(new T.BufferAttribute(g.index.array.subarray(0,bark?180:192),1));
 return coarse;
}

// Far window bays need just the stone surround and glazing. The first eight
// front triangles of each module already carry the matching stone UVs.
function facadeLOD(T,node){
 const parts=node.children.filter(o=>o.isInstancedMesh),n=parts[0].count;
 const src=parts[0].instanceMatrix.array.slice(),coarse=[];
 const plant=node.name.startsWith('Roof_Plant');
 for(const o of parts){
   o.instanceMatrix=parts[0].instanceMatrix;
   o.frustumCulled=false;
   if(plant||o.material.name==='Mat_Mullion')continue;
   const glass=o.material.name==='Mat_ArchitecturalGlass';
   const g=new T.BufferGeometry();
   if(glass){
     g.setAttribute('position',new T.Float32BufferAttribute([-2,0,-.04,2,0,-.04,2,4,-.04,-2,4,-.04],3));
     // glTF is Y-up. The original wall faces +Z. Back the opening by 4 cm.
     g.setIndex([0,1,2,0,2,3]);
   }else{
     for(const [key,a] of Object.entries(o.geometry.attributes))g.setAttribute(key,a);
     g.setIndex(new T.BufferAttribute(o.geometry.index.array.subarray(0,24),1));
   }
   const low=new T.InstancedMesh(g,o.material,n);
   if(coarse.length)low.instanceMatrix=coarse[0].instanceMatrix;
   low.name=o.name+'_Distant';low.frustumCulled=false;
   coarse.push(low);node.add(low);
 }
 return {parts,coarse,n,source:src,plant};
}

// Split the driving index prefix once. Keep the survey vertices and UVs
// shared with the campus view and upload only nearby road indices in a race.
function roadTiles(T,o){
 const g=o.geometry,idx=g.index.array,p=g.attributes.position.array;
 const tiles=new Map(),count=o.userData.raceIndices;
 for(let j=0;j<count;j+=3){
   const a=idx[j]*3;
   const x=Math.floor(p[a]/145),z=Math.floor(p[a+2]/145),key=x*128+z;
   let tile=tiles.get(key);
   if(!tile)tiles.set(key,tile={x:(x+.5)*145,z:(z+.5)*145,ix:[]});
   tile.ix.push(idx[j],idx[j+1],idx[j+2]);
 }
 const cells=Array.from(tiles.values());
 for(const t of cells)t.ix=new idx.constructor(t.ix);
 const reduced=new T.BufferAttribute(new idx.constructor(count),1).setUsage(T.DynamicDrawUsage);
 const full=g.index;
 return {update(x,z,dir,cone){
   let n=0;
   for(const t of cells){
     const dx=t.x-x,dz=t.z-z,forward=dir.x*dx+dir.z*dz;
     if(forward< -162||dx*dx+dz*dz>685*685||
        Math.abs(dx*dir.z-dz*dir.x)>Math.max(0,forward)*cone+170*(1+cone))continue;
     reduced.array.set(t.ix,n);n+=t.ix.length;
   }
   reduced.needsUpdate=true;g.setIndex(reduced);g.setDrawRange(0,n);
 },restore(){g.setIndex(full);g.setDrawRange(0,full.count);}};
}

function groves(T,layer,mobile,expected,limit){
 const trees=[],roads=[],bays=[];
 let total=0;
 for(const node of layer.children){
   if(node.userData.architecture){
     if(/^(Module_|Roof_Plant)/.test(node.name))bays.push(facadeLOD(T,node));
     continue;
   }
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
 if(total!==expected||roads.length!==7||bays.length!==4)throw Error('校园绿化或道路不完整');
 let race=false,moved=true,tiles,lastAspect=0,lastFov=0;
 const last=new T.Vector3(),dir=new T.Vector3(),previous=new T.Vector3();
 function update(camera){
   camera.getWorldDirection(dir);
   if(!moved&&lastAspect===camera.aspect&&Math.abs(lastFov-camera.fov)<3&&last.distanceToSquared(camera.position)<256&&previous.dot(dir)>.996)return;
   lastAspect=camera.aspect;lastFov=camera.fov;
   moved=false;last.copy(camera.position);previous.copy(dir);
   const x=last.x-49,y=last.y,z=last.z-265;
   const cone=Math.tan(camera.fov*Math.PI/360)*camera.aspect+.24;
   if(race)for(const t of tiles)t.update(x,z,dir,cone);
   const radius=race?(mobile?88:126):mobile?180:295,limit=race?Math.min(camera.far+35,560):Infinity;
   for(const {source,n,parts,coarse,plant} of bays){
     const near=parts[0].instanceMatrix,far=coarse[0]?.instanceMatrix;
     const range=race?(mobile?79:112):plant?(mobile?165:305):(mobile?117:212);
     let hi=0,lo=0;
     for(let i=0;i<n*16;i+=16){
       const dx=source[i+12]-x,dy=source[i+13]-y,dz=source[i+14]-z;
       const ahead=dx*dir.x+dy*dir.y+dz*dir.z;
       if(ahead< -56||race&&Math.abs(dx*dir.z-dz*dir.x)>Math.max(0,ahead)*cone+56)continue;
       const d=dx*dx+dy*dy+dz*dz,fine=d<range*range;
       if(d>limit*limit||(!fine&&plant))continue;
       const out=fine?near.array:far.array,at=(fine?hi++:lo++)*16;
       for(let j=0;j<16;j++)out[at+j]=source[i+j];
     }
     near.needsUpdate=true;
     if(far)far.needsUpdate=true;
     for(const o of parts)o.count=hi;
     for(const o of coarse)o.count=lo;
   }
   for(const {source,n,keep,parts,coarse} of trees){
     const near=parts[0].instanceMatrix,far=coarse[0].instanceMatrix;
     let hi=0,lo=0;
     for(let i=0,end=(race?keep:n)*16;i<end;i+=16){
       const dx=source[i+12]-x,dy=source[i+13]-y,dz=source[i+14]-z;
       const ahead=dx*dir.x+dy*dir.y+dz*dir.z;
       if(ahead< -52||race&&Math.abs(dx*dir.z-dz*dir.x)>Math.max(0,ahead)*cone+56)continue;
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
   if(race)tiles??=roads.map(o=>roadTiles(T,o));
   else if(tiles)for(const t of tiles)t.restore();
 }
 return {update,mode};
}
export async function loadCampus39(T,loader,mobile,limit){
 const reflected=new T.TextureLoader().loadAsync(new URL('probe.jpg',root).href).catch(()=>null);
 const [campus,{scene:layer,meta,m}]=await Promise.all([loadCampus34(T,loader),loadLayer(loader)]);
 if(campus.userData.baseSHA256!==m.baseSHA256)throw Error('校园底模版本不一致');
 const removed=new Set(meta.remove),glazing=new Set(meta.glass);
 for(const obj of campus.children.slice()){
   if(!obj.isMesh)continue;
   if(removed.has(obj.name)){
     campus.remove(obj);obj.geometry.dispose();obj.material.dispose();continue;
   }
   if(meta.rename[obj.name])obj.material.name=meta.rename[obj.name];
   const t=meta.tints[obj.name];
   if(t){
     obj.material.color.fromArray(t);
     obj.material.roughness=t[3];obj.material.metalness=t[4];
   }
   if(glazing.has(obj.name))obj.userData.glazing=true;
 }
 const probe=await reflected;
 if(probe){
    probe.colorSpace=T.SRGBColorSpace;
    probe.mapping=T.EquirectangularReflectionMapping;
 }
 // Small legacy shrubs remain eligible for the original static tile batches.
 for(const node of layer.children.slice()){
   if(node.userData.plain)campus.add(node);
 }
 layer.traverse(o=>{
   if(!o.isMesh)return;
   const mat=o.material;
   // Flat surfaces reconstruct their fragment normal but the shadow vertex
   // offset also needs a real normal on WebGL implementations.
   if(!o.geometry.attributes.normal&&mat.map)o.geometry.computeVertexNormals();
   if(mat.name==='Mat_ArchitecturalGlass'&&probe){
     mat.envMap=probe;mat.envMapIntensity=1.72;
   }
   if(mat.name.startsWith('Mat_Leaf_')){
     mat.alphaTest=.315;
     mat.shadowSide=T.DoubleSide;
   }
   for(const map of [mat.map,mat.normalMap,mat.roughnessMap]){
     if(map)map.anisotropy=Math.min(limit||1,mobile?4:8);
   }
 });
 const original=batchCampus(T,campus);
 const grove=groves(T,layer,mobile,m.instances,limit);
 campus.add(layer);
 let clear;
 function mode(active,ranges){
   if(active&&!clear){
     // Residual low hedges use compact vertex IDs after the old trunk
     // and crown spans were removed. Only retract them for racing.
     clear={CY_GateBank_olive:[[3400,3460]],CY_GateBank_cypress:[[0,100]]};
     for(const [key,v] of Object.entries(ranges))if(!removed.has(key))clear[key]=v.slice();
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
