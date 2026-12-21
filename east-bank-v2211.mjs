// Local shape repair at the actual East Stadium verge visible in the user's
// reference. The old pale deck is removed where it obscures the newer grade.
const done=new WeakSet();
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







export async function applyEastBankV2211(T,scenes,layers,lite){
 if(lite||done.has(scenes))return null;
 const {default:d}=await import('./east-bank-data-v2211.mjs');
 const broad=layers.v19??scenes.find(q=>q.getObjectByName(d.target));
 const mesh=broad?.getObjectByName(d.target),sceneTurf=broad?.getObjectByName('v19_keep_v17_keep_v14_safe_east_grass');
 const g=mesh?.geometry;
 if(!g?.attributes?.position||!sceneTurf?.material?.isMaterial||g.attributes.position.count!==d.expected[0]||g.index?.count!==d.expected[1])throw Error('East stadium bank source mismatch');
 if(!(d.working>0&&d.working<20000&&d.verts>2&&d.verts<65536&&d.indices%3===0&&d.recipeBytes>1))throw Error('Invalid East stadium bank plan');
 const all=await bytes(d.payload),v=new DataView(all.buffer,all.byteOffset,all.byteLength);
 if(d.recipeBytes+d.verts*12+d.indices*2!==v.byteLength)throw Error('East stadium bank byte count');
 const kept=reframe(T,g,all.subarray(0,d.recipeBytes),d.working,d.expected[0],d.expected[1]).geom;
 const p=new Float32Array(d.verts*3),f=new Uint16Array(d.indices);
 let at=d.recipeBytes;
 for(let i=0;i<p.length;i++,at+=4){
  const n=v.getInt32(at,true)*.001;
  if(!Number.isFinite(n)||n<(i%3===0?465:i%3===1?-3.6:-191)||n>(i%3===0?490:i%3===1?3.1:-171))throw Error('Invalid East stadium bank coordinates');
  p[i]=n;
 }
 for(let i=0;i<f.length;i++,at+=2){
  const n=v.getUint16(at,true);if(n>=d.verts)throw Error('East stadium bank triangle invalid');
  f[i]=n;
 }
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.BufferAttribute(p,3));
 geo.setIndex(new T.BufferAttribute(f,1));
 geo.computeVertexNormals();geo.computeBoundingBox();geo.computeBoundingSphere();
 const matte=sceneTurf.material.clone();
 matte.name='v2211_stadium_grass_bank';
 const seat=new T.Mesh(geo,matte);
 seat.name='v2211_stadium_grass_bank';
 seat.userData.visualOnly=true;
 mesh.geometry=kept;
 scenes.push(seat);
 done.add(scenes);
 return {cutArea:d.cropArea,grassArea:d.neededGrass,faces:d.indices/3,trimmedFaces:d.working};
}
