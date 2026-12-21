// Tianyin Lake campus perimeter V22.5. Blender-authored grade trims and
// school-only landscape, fence panels, and road shoulders.
const ORDER=new Map(['base','lite','v13','v14','v14fix','v15','v16','v17','v19','connect','scenery','region','finish'].map((n,i)=>[n,i>0?i-1:0]));
const OLD=/^static_(?:19[3-8]|201)_/;
const loaded=new Map(),done=new WeakMap();
export function prepareCampusEdgeV225(lite){
 const key=!!lite;if(!loaded.has(key)){
  const value=key?import('./campus-edge-data-lite-v225.mjs'):import('./campus-edge-data-full-v225.mjs');value.catch(()=>{});loaded.set(key,value);
 }
 return loaded.get(key);
}
async function gunzip(s){
 const buf=Uint8Array.from(atob(s),c=>c.charCodeAt(0));if(typeof DecompressionStream==='function')try{return new Uint8Array(await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());}catch{}
 const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');return gunzipSync(buf);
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
function edgeLandscape(T,bytes,lite){
 const D=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);let o=0;
 const ushort=()=>{let q=D.getUint16(o,true);o+=2;return q;};
 const uint=()=>{let q=D.getUint32(o,true);o+=4;return q;};
 const int=()=>{let q=D.getInt32(o,true);o+=4;return q*.001;};
 const count=ushort(),surfaces=ushort(),patchBytes=uint(),root=new T.Group();
 root.name='v225_school_edge';
 if(count<200||count>5000||surfaces<1||surfaces>3)throw Error('Invalid campus edge counts');
 const M=new T.Matrix4(),box=new T.BoxGeometry(1,1,1),plans={foundation:[],piers:[],coping:[],rail:[]},corners=new Map();
 const push=(k,args)=>{plans[k].push(args);};
 const write=(kind,material)=>{
  const list=plans[kind];if(!list.length)return;
  const out=new T.InstancedMesh(box,material,list.length);out.name='v225_school_fence_'+kind;
  for(let j=0;j<list.length;j++)M.set(...list[j]),out.setMatrixAt(j,M);
  out.instanceMatrix.needsUpdate=true;out.computeBoundingSphere();root.add(out);
 };
 for(let j=0;j<count;j++){
  const x=int(),z=int(),a=int(),X=int(),Z=int(),b=int();const dx=X-x,dz=Z-z,dy=b-a,L=Math.hypot(dx,dz);if(L<.20||L>4.2||Math.abs(dy)>9)throw Error('Invalid fence panel');
  const nx=-dz/L,nz=dx/L;
  function segment(kind,height,width,vertical){push(kind,[dx,0,nx*width,(x+X)*.5,dy,vertical,0,(a+b)*.5+height,dz,0,nz*width,(z+Z)*.5,0,0,0,1]);}
  segment('foundation',-.24,.47,1.14);
  segment('coping',.335,.50,.095);
  for(const [p,q,y]of [[x,z,a],[X,Z,b]]){const k=Math.round(p*1000)+':'+Math.round(q*1000);if(corners.has(k))continue;corners.set(k,[p,q,y]);}
  segment('rail',.54,.052,.074);
  segment('rail',1.39,.052,.074);
  const parts=Math.max(1,Math.round(L/(lite?.50:.32)));
  for(let k=1;k<parts;k++){const s=k/parts;push('rail',[.04,0,0,x+dx*s,0,.83,0,a+dy*s+.96,0,0,.04,z+dz*s,0,0,0,1]);}
 }
 for(const [x,z,y] of corners.values()){
  push('piers',[.39,0,0,x,0,1.27,0,y+.865,0,0,.39,z,0,0,0,1]);
  push('coping',[.49,0,0,x,0,.092,0,y+1.52,0,0,.49,z,0,0,0,1]);
 }
 const mat=(name,color)=>{const v=new T.MeshStandardMaterial({color,roughness:.86,metalness:0});v.name=name;return v;};
 write('foundation',mat('v225_stone_plinth',0x7b8077));write('piers',mat('v225_masonry_piers',0xa3a69c));write('coping',mat('v225_dark_coping',0x6d756e));write('rail',mat('v225_charcoal_steel',0x303b38));
 for(let k=0;k<surfaces;k++){
  const n=ushort(),total=uint(),p=new Float32Array(n*3),i=new Uint16Array(total);if(n===0&&total===0)continue;
  if(n<3||total%3||total>180000)throw Error('Invalid campus edge surface');
  for(let j=0;j<n;j++){const x=int(),z=int(),y=int();p.set([x,y,z],j*3);}
  for(let j=0;j<total;j++){const value=ushort();if(value>=n)throw Error('Invalid campus surface index');i[j]=value;}
  const geom=new T.BufferGeometry();geom.setAttribute('position',new T.BufferAttribute(p,3));geom.setIndex(new T.BufferAttribute(i,1));geom.computeVertexNormals();
  const m=new T.Mesh(geom,k===0?mat('v225_sculpted_verge_grass',lite?0x4e6d5e:0x617b55):k===1?mat('v225_road_edge_gravel',0x8d9382):mat('v225_campus_gate_paving',0x81867b));
  m.name=k===0?'v225_perimeter_land_infill':k===1?'v225_perimeter_road_verge':'v225_gate_apron';root.add(m);
 }
 if(bytes.length!==o+patchBytes)throw Error('Incomplete campus edge payload');
 return {root,patch:bytes.subarray(o),spans:count};
}
export async function rebuildCampusEdgeV225(T,scenes,lite){
 if(done.has(scenes))return done.get(scenes);
 const started=performance.now();let timer;
 try{
 const {default:plan}=await Promise.race([prepareCampusEdgeV225(lite),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('campus edge optional pack timed out')),4200);})]);clearTimeout(timer);
 const {root,patch,spans}=edgeLandscape(T,await gunzip(plan.payload),lite);
 const refs=scenes.map(o=>{const map=new Map();o.traverseVisible(n=>{if(n.isMesh)map.set(n.name,n);});return map;});
 const apply=[];let at=0,faces=0;
 for(const [l,n,v,i,N,L]of plan.recipes){
  const o=refs[ORDER.get(l)]?.get(n);
  if(!o?.isMesh)throw Error('Missing edge terrain: '+n);
  const g=reframe(T,o.geometry,patch.subarray(at,at+=L),N,v,i).geom;apply.push([o,g]);faces+=N;
  if(apply.length%4===0)await new Promise(r=>setTimeout(r,0));
 }
 if(at!==patch.length)throw Error('Invalid edge trim length');
 const olds=Array.from(refs[0].values()).filter(o=>OLD.test(o.name));
 for(const [o,g]of apply)o.geometry=g;
 for(const o of olds)o.removeFromParent();
 scenes.push(root);
 const result={oldFenceRemoved:olds.length,edgeMeshes:apply.length,edgeFaces:faces,spans,milliseconds:Math.round(performance.now()-started)};
 document.body.dataset.campusEdge='v225';done.set(scenes,result);return result;
 }catch(e){clearTimeout(timer);console.warn('Campus edge optional model skipped:',e.message);document.body.dataset.campusEdge='baseline';return {baseline:true};}
}
