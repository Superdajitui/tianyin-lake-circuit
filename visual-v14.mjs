// Load the baked Blender improvements in small parts, keeping the basic scene
// usable if a newer layer fails to load or a caching proxy serves old assets.
const here=new URL('./assets/track-v14/',import.meta.url);
const types=new Set(['base','lite','scenery','connect','region','finish','v13','v14']);
const list=q=>Array.isArray(q)&&q.every(s=>typeof s==='string');
async function get(p){
 const res=await fetch(new URL(p,here));
 if(!res.ok)throw Error('V14 mesh missing: '+p);
 return res;
}
export async function loadBakedCampus(loader,correct=false){
 try{
  const m=await (await get(correct?'correction-manifest.json':'scene-manifest.json')).json();
  if(m.version!==(correct?'V14-Correction':'V14-Campus')||!list(m.parts)||!m.parts.length||m.parts.length>70||!m.parts.every(s=>(correct?/^patch-\d{2}\.bin$/:/^scene-\d{2}\.bin$/).test(s))||
    m.compressedBytes>12000000||m.unpackedBytes>80000000||!list(m.required)||!list(m.always??[])||
    !Array.isArray(m.rules)||!m.rules.every(r=>types.has(r.asset)&&list(r.hide)&&list(r.show)&&(r.show.length||typeof r.ifShown==='string')))throw Error('Unsupported V14 asset manifest');
  const bits=Array(m.parts.length);
  let i=0;
  await Promise.all(Array.from({length:Math.min(4,bits.length)},async()=>{
   for(let n;(n=i++)<bits.length;)bits[n]=await (await get(m.parts[n])).arrayBuffer();
  }));
  let out;const blob=new Blob(bits);
  if(blob.size!==m.compressedBytes)throw Error('Incomplete Blender package');
  if(typeof DecompressionStream==='function'){
   out=await new Response(blob.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  }else{
   const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');
   const plain=gunzipSync(new Uint8Array(await blob.arrayBuffer()));
   out=plain.buffer.slice(plain.byteOffset,plain.byteOffset+plain.byteLength);
  }
  if(out.byteLength!==m.unpackedBytes)throw Error('Unexpected Blender package size');
  const group=(await loader.parseAsync(out,here.href)).scene;
  const nodes=new Map([...m.required,...(m.always??[]),...m.rules.flatMap(r=>r.show)].map(n=>[n,group.getObjectByName(n)]));
  if([...nodes.values()].some(o=>!o))throw Error('Blender improvements incomplete');
  const named=(root,n)=>root?.getObjectByName(n);
  function update(layers){
   const show=new Set(m.always??[]);
   let deck=false;
   for(const r of m.rules){
    const source=layers[r.asset];if(!source||(r.asset==='lite'&&layers.base)||(r.ifShown&&!show.has(r.ifShown)))continue;
    const previous=r.hide.map(n=>named(source,n));if(previous.some(o=>!o))continue;
    previous.forEach(o=>o.visible=false);r.show.forEach(n=>show.add(n));
    if(r.deck)deck=true;
   }
   for(const [n,o] of nodes)o.visible=show.has(n);
   return deck?(layers.base?'v14':'v14-lite'):'';
  }
  return {group,update};
 }catch(err){console.warn('Blender campus detail layer unavailable:',err.message);return null;}
}
