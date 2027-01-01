import {requireStages,StageFailure} from './boot-stages-v214.mjs';
import {unpack} from './campus-v33.mjs?r=40';
import {downloadJSON,downloadBytes} from './boot-transport-v214.mjs?r=34';
import {surfaceKind} from './climate-shaders.mjs?r=40';

const root=new URL('./assets/campus-v40/',import.meta.url);
const deployed=root.href==='https://superdajitui.github.io/tianyin-lake-circuit/assets/campus-v40/';
const mirror='https://raw.githubusercontent.com/Superdajitui/tianyin-lake-circuit/0dd97171d0a9e93e18e838a5fd3a29abab041dd6/assets/campus-v40/';
const validHash=h=>typeof h==='string'&&/^[0-9a-f]{64}$/.test(h);

// Inverse of source/njit40/pack.py. The GLB header and images are unchanged.
export function restoreLayer(raw){
 const n=new DataView(raw).getUint32(12,true);
 const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,20,n)));
 for(const a of doc.accessors){
   const v=doc.bufferViews[a.bufferView],size=v.byteLength,count=a.count;
   if(size<8192)continue;
   const offset=28+n+v.byteOffset,stride=size/count;
   if(!Number.isInteger(stride)||stride<1||stride>16)throw Error('校园模型步长异常');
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
async function loadModel(loader,mobile,onProgress,onDecode,signal){
 const m=await downloadJSON(new URL('manifest.json',root));
 if(m.version!==40||m.encoding!=='delta-planes-gzip'||!validHash(m.sha256)||
    !Array.isArray(m.parts)||!m.parts.length||m.parts.length>240||m.unpackedBytes>165e6||
    m.parts.some(([key,size,sha],i)=>key!=='part-'+String(i).padStart(3,'0')+'.bin'||
       !Number.isInteger(size)||size<1||size>320000||!validHash(sha))||
    m.parts.reduce((n,p)=>n+p[1],0)!==m.bytes)throw Error('校园资源清单无效');
 const zipped=new Uint8Array(m.bytes);
 let next=0,offset=0,completed=0;
 async function worker(){
   while(next<m.parts.length){
     if(signal?.aborted)throw signal.reason;
     const [file,bytes,expectedSHA256]=m.parts[next++],at=offset;
     offset+=bytes;
     zipped.set(new Uint8Array(await downloadBytes(new URL(file,root),{
       source:'campus40',bytes,expectedSHA256,keep:false,alternate:deployed?new URL(file,mirror):undefined
     })),at);
     completed+=bytes;
     onProgress?.(completed,m.bytes);
   }
 }
 await Promise.all(Array.from({length:mobile?4:6},worker));
 if(signal?.aborted)throw signal.reason;
 const raw=await unpack(zipped);
 if(raw.byteLength!==m.unpackedBytes)throw Error('校园模型长度异常');
 restoreLayer(raw);
 if(globalThis.crypto?.subtle){
   const sum=new Uint8Array(await crypto.subtle.digest('SHA-256',raw));
   if(Array.from(sum,x=>x.toString(16).padStart(2,'0')).join('')!==m.sha256)throw Error('校园模型校验失败');
 }
 if(signal?.aborted)throw signal.reason;
 onDecode?.();
 const {scene,parser}=await loader.parseAsync(raw,root.href);
 // GLTFLoader may resolve a failed embedded image as a null texture.
 // This reuses the parser cache, without another fetch or image decode.
 const textures=await parser.getDependencies('texture');
 if(!textures.length||textures.some(t=>!t?.image))throw new StageFailure('校园材质贴图');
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
     g.setAttribute('uv',new T.Float32BufferAttribute([0,0,2,0,2,2,0,2],2));
     g.setAttribute('normal',new T.Float32BufferAttribute([0,0,1,0,0,1,0,0,1,0,0,1],3));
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

// The drive camera has a much shorter horizon. Keep its index buffers
// separate, including terrain and architecture, so returning to the campus
// immediately restores the exact full scene. No copies of vertex data.
function drivingTiles(T,o){
 const g=o.geometry,full=g.index,idx=full.array,p=g.attributes.position.array;
 const tiles=new Map(),count=o.userData.raceIndices??idx.length;
 for(let j=0;j<count;j+=3){
   const a=idx[j]*3;
   const x=Math.floor(p[a]/48),z=Math.floor(p[a+2]/48),key=x*128+z;
   let tile=tiles.get(key);
   if(!tile)tiles.set(key,tile={bounds:new T.Box3(),ix:[],visible:false});
   for(let k=j;k<j+3;k++){
     const q=idx[k]*3,b=tile.bounds;
     b.min.x=Math.min(b.min.x,p[q]);b.max.x=Math.max(b.max.x,p[q]);
     b.min.y=Math.min(b.min.y,p[q+1]);b.max.y=Math.max(b.max.y,p[q+1]);
     b.min.z=Math.min(b.min.z,p[q+2]);b.max.z=Math.max(b.max.z,p[q+2]);
     tile.ix.push(idx[k]);
   }
 }
 const cells=Array.from(tiles.values());
 for(const t of cells){
   t.ix=new idx.constructor(t.ix);
   t.bounds.applyMatrix4(o.matrixWorld).expandByScalar(37);
 }
 const reduced=new T.BufferAttribute(new idx.constructor(count),1).setUsage(T.DynamicDrawUsage);
 return {update(frustum){
   let changed=g.index!==reduced;
   for(const t of cells){
     const on=frustum.intersectsBox(t.bounds);
     if(on!==t.visible){changed=true;t.visible=on;}
   }
   if(!changed)return;
   let n=0;
   for(const t of cells)if(t.visible){reduced.array.set(t.ix,n);n+=t.ix.length;}
   if(n){
     reduced.clearUpdateRanges();reduced.addUpdateRange(0,n);
     reduced.needsUpdate=true;
   }
   g.setIndex(reduced);g.setDrawRange(0,n);
 },restore(){g.setIndex(full);g.setDrawRange(0,full.count);}};
}

function groves(T,layer,mobile,expected){
 const trees=[],roads=[],bays=[];
 let total=0;
 for(const node of layer.children){
   if(node.userData.architecture){
     if(/^(Module_|Roof_Plant)/.test(node.name))bays.push(facadeLOD(T,node));
     continue;
   }
   if(node.isMesh&&Number.isInteger(node.userData.raceIndices)){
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
 if(total!==expected||roads.filter(o=>o.name.startsWith('Road_')).length!==7||bays.length!==4)throw Error('校园绿化或道路不完整');
 let race=false,moved=true,tiles,lastAspect=0,lastFov=0;
 const frustum=new T.Frustum(),vp=new T.Matrix4();
 const last=new T.Vector3(),dir=new T.Vector3(),previous=new T.Vector3();
 function update(camera){
   camera.getWorldDirection(dir);
   if(!moved&&lastAspect===camera.aspect&&Math.abs(lastFov-camera.fov)<3&&last.distanceToSquared(camera.position)<256&&previous.dot(dir)>.996)return;
   lastAspect=camera.aspect;lastFov=camera.fov;
   moved=false;last.copy(camera.position);previous.copy(dir);
   const x=last.x-49,y=last.y,z=last.z-265;
   const cone=Math.tan(camera.fov*Math.PI/360)*camera.aspect+.24;
   if(race){
     frustum.setFromProjectionMatrix(vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
     for(const t of tiles)t.update(frustum);
   }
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
   if(race){
     if(!tiles){
       const staticMeshes=layer.parent.children.filter(o=>o.isMesh&&o.geometry.index?.count>10000);
       tiles=roads.concat(staticMeshes).map(o=>drivingTiles(T,o));
     }
   }
   else if(tiles)for(const t of tiles)t.restore();
 }
 return {update,mode};
}
// Keep UVs and material-specific channel maps. Only the solid tint and
// weather class are moved into vertex attributes on the static batches.
function batchBuildings(T,campus){
 const groups=new Map(), palette=new Map();
 for(const mesh of campus.children.slice()){
   if(!mesh.isMesh||!mesh.userData.batch)continue;
   const m=mesh.material,g=mesh.geometry;
   const bake=m.userData.bake;
   if(!bake||!g.index||!g.attributes.uv)throw Error('缺少表面材质 '+mesh.name);
   const x=g.boundingSphere.center.x,z=g.boundingSphere.center.z;
   const key=[bake,Math.floor(x/340),Math.floor(z/340)].join('_');
   if(!groups.has(key))groups.set(key,{members:[],n:0,k:0,bake});
   const q=groups.get(key);
   q.members.push(mesh);q.n+=g.attributes.position.count;q.k+=g.index.count;
   if(!palette.has(bake)){
     const mat=m.clone();mat.name='Campus_Blocks';mat.color.setRGB(1,1,1);
     mat.vertexColors=true;mat.flatShading=true;
     palette.set(bake,mat);
   }
 }
 for(const [key,{members,n,k,bake}] of groups){
   const xyz=new Float32Array(n*3),uv=new Float32Array(n*2);
   const rgb=new Uint8Array(n*3),tag=new Uint8Array(n);
   const ix=n<65536?new Uint16Array(k):new Uint32Array(k);
   let i=0,j=0;
   for(const mesh of members){
     const g=mesh.geometry,m=mesh.material,c=m.color;
     const {position,uv:st,color}=g.attributes;
     xyz.set(position.array,i*3);uv.set(st.array,i*2);
     tag.fill(bake==='Glaze'?11:surfaceKind(m.name),i,i+position.count);
     for(let q=0;q<position.count;q++){
       rgb[i*3]=Math.round(c.r*255*(color?color.getX(q):1));
       rgb[i*3+1]=Math.round(c.g*255*(color?color.getY(q):1));
       rgb[i*3+2]=Math.round(c.b*255*(color?color.getZ(q):1));
       i++;
     }
     const base=i-position.count;
     for(let q=0;q<g.index.count;q++)ix[j++]=base+g.index.array[q];
     campus.remove(mesh);g.dispose();m.dispose();
   }
   const g=new T.BufferGeometry();
   g.setAttribute('position',new T.BufferAttribute(xyz,3));
   g.setAttribute('uv',new T.BufferAttribute(uv,2));
   g.setAttribute('color',new T.BufferAttribute(rgb,3,true));
   g.setAttribute('campusKind',new T.BufferAttribute(tag,1));
   g.setIndex(new T.BufferAttribute(ix,1));g.computeBoundingSphere();
   const obj=new T.Mesh(g,palette.get(bake));
   obj.name='Block_'+key;campus.add(obj);
 }
}

function tuneSurfaces(T,campus,probe,mobile,limit){
 const textures=new Set();
 campus.traverse(o=>{
   if(!o.isMesh)return;
   const g=o.geometry,m=o.material;
   if(!g.attributes.normal)g.computeVertexNormals();
   // Vertical risers have independent UV islands. Interpolate the top-face
   // normals across survey diagonals so wet highlights follow the grade.
   if(/^(Road_(Asphalt|Sidewalk|Marking)|Terrain|Woodland|Quad|Water_Surface|Bank)$/.test(o.name)){
     m.flatShading=false;
   }
   if(probe&&m.userData.bake==='Glaze'){
     m.envMap=probe;m.envMapIntensity=1.47;
   }
   if(m.userData.pic==='Shoot'){
     m.alphaTest=.32;m.shadowSide=T.DoubleSide;
   }
   for(const map of [m.map,m.normalMap,m.roughnessMap,m.metalnessMap]){
     if(!map||textures.has(map))continue;
     textures.add(map);
     map.colorSpace=map===m.map?T.SRGBColorSpace:T.NoColorSpace;
     map.wrapS=map.wrapT=T.RepeatWrapping;
     map.repeat.set(1,1);map.generateMipmaps=true;
     map.minFilter=T.LinearMipmapLinearFilter;
     map.magFilter=T.LinearFilter;
     map.anisotropy=Math.min(limit||1,mobile?8:16);
     map.needsUpdate=true;
   }
 });
}

export async function loadCampus40(T,loader,mobile,limit,onProgress,onDecode,signal){
 const [{scene:campus,meta,m},reflection]=await Promise.all([
   loadModel(loader,mobile,onProgress,onDecode,signal),
   requireStages({'玻璃反射贴图':()=>new T.TextureLoader().loadAsync(new URL('probe.jpg',root).href)},
     undefined,45000,'环境贴图')
 ]);
 if(signal?.aborted)throw signal.reason;
 const probe=reflection['玻璃反射贴图'];
 probe.colorSpace=T.SRGBColorSpace;
 probe.mapping=T.EquirectangularReflectionMapping;
 setupSite(T,campus,meta.terrain,m.sha256);
 const layer=new T.Group();
 layer.name='Campus_Dynamic';
 for(const node of campus.children.slice()){
   const a=node.userData;
   if(a.architecture||Number.isInteger(a.raceIndices)||Number.isInteger(a.raceInstances))layer.add(node);
 }
 batchBuildings(T,campus);
 campus.add(layer);
 tuneSurfaces(T,campus,probe,mobile,limit);
 const grove=groves(T,layer,mobile,m.instances);
 campus.updateMatrixWorld(true);
 return {campus,mode:grove.mode,update:grove.update};
}

// Conservative height envelope for the extra few metres of close zoom.
// Bake only on the first low orbit. Look up neighbouring cells on close views.
// No per-frame intersection tests against the full campus.
export function closeupFloor(T,campus){
 const terrain=campus.getObjectByName('Terrain');
 const ground=campus.userData.heightAt;
 const cell=1.5,side=Math.ceil(2048/cell)+2;
 const first=new T.Vector3(-981,0,-835);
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

function setupSite(T,scene,terrain,digest){
 const floor=scene.getObjectByName('Water_Surface');
 scene.position.set(49,0,265);
 scene.name='NJIT_Hongjing_1';
 scene.userData.baseSHA256=digest;
 const water={surface:{value:null},transform:{value:new T.Matrix4()},weight:{value:0}};
 floor.material.onBeforeCompile=shader=>{
   Object.assign(shader.uniforms,{lakeImage:water.surface,lakeClip:water.transform,lakeMix:water.weight});
   shader.vertexShader='varying vec3 vSite;\n'+shader.vertexShader.replace('#include <project_vertex>',
     'vSite=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
   shader.fragmentShader='uniform sampler2D lakeImage; uniform mat4 lakeClip; uniform float lakeMix; varying vec3 vSite;\n'+shader.fragmentShader
     .replace('#include <color_fragment>',`#include <color_fragment>
       vec2 p=vSite.xz;
       float footprint=max(length(dFdx(p)),length(dFdy(p)));
       float shore=1.;
       vec3 ray=normalize(cameraPosition-vSite);
       float fresnel=pow(1.-abs(ray.y),3.);
       float wave=.6*sin(dot(p,vec2(.19,.56)))+.4*sin(dot(p,vec2(-.31,.47)));
       float detail=(1.-smoothstep(.23,.93,footprint))*sin(.4*p.x+3.6*p.y+2.*wave);
       diffuseColor.rgb=mix(diffuseColor.rgb,
         diffuseColor.rgb*(1.+.05*wave+.043*detail)+vec3(.11,.16,.19)*fresnel,shore);
`)
     .replace('#include <opaque_fragment>',`if(lakeMix>0. && shore>.01){
       vec4 projected=lakeClip*vec4(vSite.x,-1.55,vSite.z,1.);
       vec2 coord=projected.xy/projected.w*.5+.5;
       float dist=length(cameraPosition-vSite);
       float shimmer=sin(7.8*p.y+2.9*wave)*sin(1.79*p.x+p.y)+.51*sin(4.2*p.x-15.9*p.y);
       coord+=vec2(.0018*detail,.003*shimmer)*mix(.45,1.,smoothstep(1.,20.,dist));
       vec3 reflection=texture2D(lakeImage,clamp(coord,.002,.998)).rgb;
       vec3 lakeColour=mix(vec3(.04,.147,.104),reflection*vec3(.72,.91,.81),
                           .56+.28*fresnel);
       outgoingLight=mix(outgoingLight,lakeColour+.006*shimmer,lakeMix*shore);
     }
     #include <opaque_fragment>`)
     .replace('#include <fog_fragment>',`#include <fog_fragment>
       // Match the presentation ground after tone mapping, with no second overlay.
       gl_FragColor.rgb=mix(gl_FragColor.rgb,vec3(.514,.573,.525),
                           1.-smoothstep(-4.97,-2.92,vSite.y));`);
 };
 floor.material.customProgramCacheKey=()=> 'njit40-water';
 // The clipped surface is no longer a regular grid. Keep the original
 // survey in millimetres for particle landings and camera clearance.
 const raw=Uint8Array.from(atob(terrain),c=>c.charCodeAt(0));
 const side=385,x0=-981,z0=-835,scale=384/2048;
 if(raw.length!==2*side*side)throw Error('校园高程网格无效');
 const grid=new DataView(raw.buffer),p={getY:i=>.001*grid.getInt16(i*2,true)};
 scene.userData.heightAt=(x,z)=>{
   const u=(x-x0)*scale,v=(z-z0)*scale,i=Math.floor(u),j=Math.floor(v);
   if(i<0||j<0||i>=side-1||j>=side-1)return 0;
   const k=i+j*side,a=u-i,b=v-j;
   return p.getY(k)*(1-Math.max(a,b))+p.getY(k+side+1)*Math.min(a,b)
     +p.getY(k+1)*Math.max(a-b,0)+p.getY(k+side)*Math.max(b-a,0);
 };
 // Use a daylight horizon at pedestrian height. Never attach the backdrop
 // to the terrain, and leave the racing sky and its lighting alone.
 const day=new T.Mesh(new T.SphereGeometry(3000,24,16),new T.ShaderMaterial({
   uniforms:{dusk:{value:0}},
   side:T.BackSide,depthTest:false,depthWrite:false,fog:false,toneMapped:false,
   vertexShader:'varying vec3 dir;void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:`uniform float dusk;varying vec3 dir;
   float hash(vec2 p){return fract(sin(dot(mod(p,113.),vec2(12.189,79.43)))*3197.193);}
   float noise2(vec2 p){
     vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
     return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
   }
   void main(){
     vec3 d=normalize(dir);float h=d.y;
     vec2 uv=d.xz/max(.08,h+.13)*vec2(1.7,2.9);
     float n=.51*noise2(uv)+.28*noise2(uv*2.75)+.14*noise2(uv*6.2)+.07*noise2(uv*15.);
     vec3 sky=mix(vec3(.92,.946,.94),vec3(.21,.553,.866),smoothstep(-.067,.46,h));
     vec3 daylight=mix(sky,vec3(.97,.98,1.),smoothstep(.475,.79,n)*smoothstep(0.,.29,h)*.74);
     vec3 twilight=mix(vec3(.75,.47,.37),vec3(.132,.196,.363),smoothstep(-.06,.31,h))+.079*n;
     gl_FragColor=vec4(mix(daylight,twilight,dusk),1.);
   }`
 }));
 day.name='CuiyuanDay';day.frustumCulled=false;day.renderOrder=-scene.children.length-1000;
 // Only the lake viewpoints need a second pass. Cache it while the camera is still.
 const reflectionCamera=new T.PerspectiveCamera();
 const reflected=new T.Matrix4(),previous=new T.Matrix4(),clip=[new T.Plane(new T.Vector3(0,1,0),1.44)];
 let target=null;
 const led=scene.getObjectByName('CY_Skywalk_edgeLED').material;
 const glass=scene.getObjectByName('CY_Towers_mist30').material;
 const glow=new T.Group();
 for(const [x,y,z,c,p,r] of [[33.5,12.35,1.9,0xffa337,43,16],[33.5,4.95,1.9,0xffdfac,29,15],
   [28,9.4,7.7,0xffab40,11,8],[39,9.4,7.7,0xffab40,11,8]]){
   const light=new T.PointLight(c,p,r,1.6);light.position.set(x,y,z);glow.add(light);
 }
 glow.visible=false;glow.name='XuehaiEvening';
 scene.userData.daylight=(on,camera,root,sun,renderer,amb,night)=>{
   if(!glow.parent)root.add(glow);
   const dusk=!!(on&&night);
   if(dusk!==glow.visible){
     glow.visible=dusk;
     day.material.uniforms.dusk.value=Number(dusk);
     led.emissive.set(dusk?0xffbf46:0);led.emissiveIntensity=dusk?3.7:0;
     glass.emissive.set(dusk?0xf6c48a:0);glass.emissiveIntensity=dusk?.44:0;
     if(scene.visible){amb.intensity=dusk?.52:1.92;sun.intensity=dusk?.27:2.63;}
   }
   if(!day.parent)root.add(day);
   const managed=!!root.getObjectByName('JiangningSky');
   if(on&&!managed){
     day.position.copy(camera.position);
     sun.position.set(445,620,510);
     root.fog.color.set(dusk?0x736674:0xe1e8ee);root.fog.density=dusk?.005:.00136;
   }else if(!managed&&day.visible&&scene.visible){
     sun.position.set(490,570,-388);
     root.fog.color.set(0x9ea89b);root.fog.density=.00025;
   }
   day.visible=!!on&&!managed;
   water.weight.value=0;
   if(!on||camera.position.y>35||Math.abs(camera.position.x-33.5)>72
      ||camera.position.z<63||camera.position.z>775)return;
   camera.updateMatrixWorld();
   reflected.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
   if(!target||!previous.equals(reflected)||Math.abs((scene.userData.reflectPower??0)-sun.intensity)>.08){
     scene.userData.reflectPower=sun.intensity;
     if(!target)target=new T.WebGLRenderTarget(960,640,{depthBuffer:true});
     previous.copy(reflected);
     const m=reflectionCamera;
     m.copy(camera);
     m.position.y=-3.1-camera.position.y;
     const direction=camera.getWorldDirection(new T.Vector3());direction.y*=-1;
     m.up.setFromMatrixColumn(camera.matrixWorld,1);m.up.y*=-1;
     m.lookAt(direction.add(m.position));m.updateMatrixWorld();
     water.transform.value.multiplyMatrices(m.projectionMatrix,m.matrixWorldInverse);
     const old=renderer.getRenderTarget(),planes=renderer.clippingPlanes;
     water.surface.value=null;
     try{
       renderer.clippingPlanes=clip;
       renderer.setRenderTarget(target);
       renderer.render(root,m);
     }finally{
       renderer.setRenderTarget(old);
       renderer.clippingPlanes=planes;
     }
   }
   water.surface.value=target.texture;
   water.weight.value=1;
 };
 return scene;
}
