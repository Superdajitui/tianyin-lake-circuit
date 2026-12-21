// Lite-only earth connection below the actual east stadium red oval. No
// athletics geometry, pedestrian geometry or race/collider data are modified.
const used=new WeakMap();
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

export async function seatLiteOvalEarthV2214(T,scenes,layers,lite){
 if(!lite)return null;
 if(used.has(scenes))return used.get(scenes);
 const {default:d}=await import('./oval-edge-earth-data-v2214.mjs');
 const ready=[];
 for(const r of d.replacements){
  if(!['v2213_level_stadium_grass','v2212_continuous_verge','v19_keep_v17_keep_v14_ground_lite__Geographic_Base'].includes(r.name))throw Error('oval support unexpected material');
  const rs=[layers[r.layer],...scenes.filter(q=>q.name===r.layer),...scenes].filter(Boolean);
  const S=new Set(rs.map(n=>n.getObjectByName(r.name)).filter(o=>o?.isMesh&&o.geometry?.attributes?.position?.count===r.pv&&o.geometry.index?.count===r.pf));
  if(S.size!==1)throw Error('oval support source mismatch '+r.name);
  const m=S.values().next().value;
  const b=await bytes(r.payload);
  ready.push([m,reframe(T,m.geometry,b,r.c,r.pv,r.pf).geom]);
 }
 const [np,nf]=d.stats.size;
 if(!Number.isInteger(np)||np<4||np>2500||!Number.isInteger(nf)||nf<3||nf%3||nf>12500)throw Error('invalid oval support topology');
 const p=await bytes(d.payload);if(p.length!==np*12+nf*2)throw Error('invalid oval support payload');
 const W=new DataView(p.buffer,p.byteOffset,p.byteLength),positions=new Float32Array(np*3),index=new Uint16Array(nf);
 let u=0;
 for(let i=0;i<positions.length;i++,u+=4){
  const V=W.getInt32(u,true)*.001,j=i%3;
  if(V<[458,-2.2,-180][j]||V>[475,1.25,-165][j])throw Error('oval support vertex outside isolated world region');
  positions[i]=V;
 }
 for(let i=0;i<index.length;i++,u+=2){const k=W.getUint16(u,true);if(k>=np)throw Error('oval support index overflow');index[i]=k;}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(positions,3));g.setIndex(new T.BufferAttribute(index,1));g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
 const m=scenes.find(o=>o.name==='v2213_level_stadium_grass')?.material;
 const mat=new T.MeshStandardMaterial({color:m?.color??new T.Color(0x767d54),name:'v2214_level_oval_earth',roughness:.98});
 const bank=new T.Mesh(g,mat);bank.name='v2214_level_oval_earth';bank.userData.visualOnly=true;bank.receiveShadow=true;
 if(used.has(scenes))return used.get(scenes);
 for(const [o,q]of ready)o.geometry=q;
 scenes.push(bank);
 const result={...d.stats,mesh:bank};used.set(scenes,result);return result;
}
