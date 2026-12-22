// Blender-authored V22.16 east sports hall. Applies only to the corresponding
// mode's house, preserving the live glass/screen, stadium, track and terrain.
const installed=new WeakMap(),packs=new Map();
export function prepareHallShellV2216(lite){
 const k=!!lite;if(!packs.has(k)){const p=k?import('./hall-shell-lite-v2216.mjs'):import('./hall-shell-full-v2216.mjs');p.catch(()=>{});packs.set(k,p);}
 return packs.get(k);
}
const surfaces={roof:[0xd4d6d1,.72,.16],flashing:[0xa9aeab,.67,.23],reveal:[0x525d5c,.83,.08],silver:[0xa3aaa6,.65,.23],plinth:[0x97978c,.92,0],stone:[0xc1bdae,.93,0],glass:[0x344f59,.34,.19],frame:[0x55615e,.68,.17]};
async function inflate(data){
 const binary=Uint8Array.from(atob(data),c=>c.charCodeAt(0));
 if(typeof DecompressionStream==='function'){try{return new Uint8Array(await new Response(new Blob([binary]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());}catch{}}
 const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');return gunzipSync(binary);
}
export async function applyHallShellV2216(T,scenes,layers,lite){
 if(installed.has(scenes))return installed.get(scenes);
 const {default:p}=await prepareHallShellV2216(lite),arr=await inflate(p.data);
 const raw=new DataView(arr.buffer,arr.byteOffset,arr.byteLength);let at=0;
 const g=new T.Group();g.name='v2216_sports_hall_sealed';let triangles=0;
 const prep=[];
 try{
 for(const [tag,n,j] of p.groups){
  if(!Object.prototype.hasOwnProperty.call(surfaces,tag)||n<3||n>=65536||j!==n||j%3||at+n*12+j*2>raw.byteLength)throw Error('体育馆几何格式错误');
  const xyz=new Float32Array(n*3),idx=new Uint16Array(j);
  for(let i=0;i<xyz.length;i++,at+=4)xyz[i]=raw.getInt32(at,true)*.001;
  for(let i=0;i<idx.length;i++,at+=2){idx[i]=raw.getUint16(at,true);if(idx[i]>=n)throw Error('体育馆索引错误');}
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(xyz,3));geo.setIndex(new T.BufferAttribute(idx,1));geo.computeVertexNormals();geo.computeBoundingSphere();
  const [color,roughness,metalness]=surfaces[tag];const m=new T.MeshStandardMaterial({color,roughness,metalness});m.name='v2216_hall_'+tag;
  const mesh=new T.Mesh(geo,m);mesh.name='v2216_hall_'+tag;g.add(mesh);triangles+=idx.length/3;
 }
 if(at!==raw.byteLength||g.children.length<6)throw Error('体育馆数据不完整');
 const roofGroup=scenes.find(s=>s.name==='v227_satellite_architecture');
 const retired=['v227_east_sports_hall_roof','v227_east_sports_hall_frames'].map(n=>roofGroup?.getObjectByName(n));
 // No patch over an unexpected or previously skipped baseline. Never strip
 // assets until all replacements have decoded and their source is verified.
 if(retired.some(o=>!o?.isMesh))throw Error('未找到对应版本的体育馆屋面');
 const base=lite?layers.lite:layers.base;
 if(lite){
  if(base?.getObjectByName('Sports_Center_5')?.geometry?.attributes?.position?.count!==24)throw Error('体育馆轻量原件不匹配');
 }else{
  const old=base?.getObjectByName('static_76_1_-1'),a=old?.geometry?.attributes?.position,ix=old?.geometry?.index;
  if(a?.count!==480||ix?.count!==720||old.geometry.groups.length)throw Error('体育馆原铝框不匹配');
  const out=[];for(let i=0;i<ix.count;i+=3){const ids=[ix.getX(i),ix.getX(i+1),ix.getX(i+2)];if(ids.every(x=>x>=72&&x<432))continue;out.push(...ids);}
  if(out.length!==180)throw Error('体育馆旧装饰缝结构不匹配');
  const geo=old.geometry.clone();geo.setIndex(out);geo.computeBoundingSphere();prep.push([old,geo]);
 }
 for(const [obj,geo]of prep)obj.geometry=geo;
 for(const o of retired)o.visible=false;
 scenes.push(g);document.body.dataset.hallShell='v2216';
 const result={group:g,triangles,retired:retired.map(m=>m.name)};installed.set(scenes,result);return result;
 }catch(e){g.traverse(o=>{o.geometry?.dispose();o.material?.dispose();});throw e;}
}
