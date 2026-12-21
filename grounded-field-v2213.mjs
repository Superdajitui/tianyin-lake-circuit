// Unified landscape replacing overlapping historical ground after V22.11.
const pack=new Map(),success=new WeakMap();
export function prepareGroundedFieldV2213(lite){
 const k=!!lite;
 if(!pack.has(k)){
  const p=k?import('./grounded-field-data-lite-v2213.mjs'):import('./grounded-field-data-full-v2213.mjs');
  p.catch(()=>pack.delete(k));pack.set(k,p);
 }
 return pack.get(k);
}
async function bytes(s){
 const p=Uint8Array.from(atob(s),c=>c.charCodeAt(0));
 if(typeof DecompressionStream==='function')try{return new Uint8Array(await new Response(new Blob([p]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());}catch{}
 const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');return gunzipSync(p);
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

export async function applyGroundedFieldV2213(T,scenes,layers,lite,pending=prepareGroundedFieldV2213(lite)){
 if(success.has(scenes))return success.get(scenes);
 const {default:d}=await pending;
 const bounded=(n,min,max)=>Number.isInteger(n)&&n>=min&&n<=max;
 if(d.version!=='22.13-field'||d.mode!==(lite?'lite':'full')||!Array.isArray(d.meshes)||d.meshes.length>75||
   !bounded(d.raw,1,5e6)||!bounded(d.cuts,0,d.raw)||!bounded(d.v,1,2e5)||!bounded(d.i,3,1e6)||d.i%3||
   ![2,4].includes(d.iw)||d.raw!==d.cuts+d.v*12+d.i*d.iw)throw Error('invalid reconstructed campus verge manifest');
 const raw=await bytes(d.payload);
 if(raw.length!==d.raw)throw Error('invalid reconstructed campus verge length');
 let at=0;const compiled=[],seen=new Set();
 const unique=[...new Set([...Object.values(layers),...scenes].filter(q=>q?.isObject3D))];
 for(const [layer,n,v,i,c,len]of d.meshes){
  const roots=[layers[layer],...scenes.filter(q=>q.name===layer)].filter(q=>q?.isObject3D);
  const collect=rs=>new Set(rs.map(q=>q.getObjectByName(n)).filter(o=>o?.isMesh&&!o.isInstancedMesh&&o.geometry?.attributes?.position?.count===v&&(o.geometry.index?.count??v)===i));
  let matches=collect(roots);if(!matches.size)matches=collect(unique);
  const m=matches.values().next().value;
  if(matches.size!==1||seen.has(m)||!/(?:grass|ground|turf|lawn|geographic_base|land_infill|east_turn_land|soil|continuous_verge|rebuilt_verge)/i.test(n+' '+m.material?.name))throw Error('unexpected terrain source: '+n);
  if(!bounded(len,2,d.cuts-at)||!bounded(c,1,i/3))throw Error('invalid terrain source patch');
  const obj=reframe(T,m.geometry,raw.subarray(at,at+len),c,v,i);at+=len;
  seen.add(m);compiled.push([m,obj.geom,c]);
  if(compiled.length%4===0)await new Promise(r=>setTimeout(r,0));
 }
 if(at!==d.cuts)throw Error('invalid terrain cut length');
 const b=new DataView(raw.buffer,raw.byteOffset,raw.byteLength),p=new Float32Array(d.v*3);
 const f=d.iw===2?new Uint16Array(d.i):new Uint32Array(d.i);
 for(let i=0;i<p.length;i++,at+=4){
  const j=i%3,v=b.getInt32(at,true)*.001;if(v<(j===1?-8:-1400)||v>(j===1?12:1800))throw Error('invalid rebuilt terrain el/position');p[i]=v;
 }
 for(let i=0;i<f.length;i++,at+=d.iw){
  const k=d.iw===2?b.getUint16(at,true):b.getUint32(at,true);if(k>=d.v)throw Error('invalid reconstructed terrain triangle');f[i]=k;
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setIndex(new T.BufferAttribute(f,1));
 g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
 // Use the existing quiet olive ground as reference, with one material for
 // the continuous sheet; no material overdraw or fake 2D cover.
 const grassSource=scenes.find(s=>s.name==='v2212_continuous_verge')?.material??compiled.find(a=>a[0].name.includes('safe_east_grass'))?.[0].material;
 const color=grassSource?.color?.clone()??new T.Color(0x737e57);
 const mat=new T.MeshStandardMaterial({name:'v2213_level_stadium_grass',color,roughness:.98,metalness:0});
 const mesh=new T.Mesh(g,mat);mesh.name='v2213_level_stadium_grass';mesh.userData.visualOnly=true;mesh.receiveShadow=true;
 if(success.has(scenes))return success.get(scenes);
 for(const [m,x]of compiled)m.geometry=x;
 scenes.push(mesh);
 const result={mesh,meshes:compiled.length,faces:f.length/3,removed:compiled.reduce((n,q)=>n+q[2],0),stats:d.stats};
 success.set(scenes,result);return result;
}
