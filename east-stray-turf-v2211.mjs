// Remove a confirmed raised copy only where the correct same-material
// East Stadium grass remains underneath. This is after campus turf cleanup.
const PACK={"lite":{"mesh":"v19_keep_v17_keep_v14_safe_east_grass_lite","expected":[14080,35589],"faces":43,"cropA":65.1395,"cropB":286.5321,"payload":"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"},"full":{"mesh":"v19_keep_v17_keep_v14_safe_east_grass","expected":[26795,55884],"faces":90,"cropA":59.6969,"cropB":204.8147,"payload":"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"}};
const used=new WeakSet();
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







export async function applyEastStrayTurfV2211(T,scenes,layers,lite){
 if(used.has(scenes))return null;
 const d=PACK[lite?'lite':'full'];if(!d)return null;
 const h=layers.v19??scenes.find(q=>q.getObjectByName(d.mesh));
 const o=h?.getObjectByName(d.mesh);
 if(!o?.isMesh||o.isInstancedMesh||!/(?:safe_east_grass_solid)/.test(o.material?.name)
  ||o.geometry.attributes.position.count!==d.expected[0]||o.geometry.index?.count!==d.expected[1])throw Error('East stray turf source mismatch');
 const raw=await bytes(d.payload);
 const g=reframe(T,o.geometry,raw,d.faces,...d.expected).geom;
 o.geometry=g;
 used.add(scenes);
 return {faces:d.faces,atStanchions:d.cropA,atTreeLine:d.cropB};
}
