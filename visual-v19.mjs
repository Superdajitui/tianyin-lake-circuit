import {fetchManifest} from './asset-catalog-v19.mjs?v=19';
// Load the baked Blender improvements in small parts, keeping the basic scene
// usable if a newer layer fails to load or a caching proxy serves old assets.
const rootV14=new URL('./assets/track-v14/',import.meta.url);
const rootV15=new URL('./assets/track-v15/',import.meta.url);
const rootV16=new URL('./assets/track-v16/',import.meta.url);
const rootV17=new URL('./assets/track-v17/',import.meta.url);
const rootV19=new URL('./assets/track-v19/',import.meta.url);
const types=new Set(['base','lite','scenery','connect','region','finish','v13','v14','v14fix','v15','v16','v17']);
const list=q=>Array.isArray(q)&&q.every(s=>typeof s==='string');
async function get(p,here){
 const res=await fetch(new URL(p,here),{signal:globalThis.AbortSignal?.timeout?.(55000)});
 if(!res.ok)throw Error('Scene mesh missing: '+p);
 return res;
}
export async function loadBakedCampus(loader,mode='base'){
 const v19=mode==='v19',v17=mode==='v17',v16=mode==='v16',v15=mode==='v15',correct=mode==='correction',here=v19?rootV19:v17?rootV17:v16?rootV16:v15?rootV15:rootV14;
 try{
  const m=await fetchManifest(here,correct?'correction-manifest.json':'scene-manifest.json');
  if(m.version!==(v19?'V19-Campus':v17?'V17-Campus':v16?'V16-Campus':v15?'V15-Campus':correct?'V14-Correction':'V14-Campus')||!list(m.parts)||!m.parts.length||m.parts.length>70||!m.parts.every(s=>(correct?/^patch-\d{2}\.bin$/:/^scene-\d{2}\.bin$/).test(s))||
    m.compressedBytes>12000000||m.unpackedBytes>80000000||!list(m.required)||!list(m.always??[])||!list(m.fullOnly??[])||!list(m.liteOnly??[])||
    !Array.isArray(m.rules)||!m.rules.every(r=>types.has(r.asset)&&list(r.hide)&&list(r.show)&&(r.show.length||typeof r.ifShown==='string')))throw Error('Unsupported scene asset manifest');
  const bits=Array(m.parts.length);
  let i=0;
  await Promise.all(Array.from({length:Math.min(4,bits.length)},async()=>{
   for(let n;(n=i++)<bits.length;)bits[n]=await (await get(m.parts[n],here)).arrayBuffer();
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
  if(v19||v17||v16){const {MeshoptDecoder}=await import('./vendor/addons/libs/meshopt_decoder.module.js');loader.setMeshoptDecoder(MeshoptDecoder);}
  const group=(await loader.parseAsync(out,here.href)).scene;
  const nodes=new Map([...m.required,...(m.always??[]),...(m.fullOnly??[]),...(m.liteOnly??[]),...m.rules.flatMap(r=>r.show)].map(n=>[n,group.getObjectByName(n)]));
  if([...nodes.values()].some(o=>!o))throw Error('Blender improvements incomplete');
  const named=(root,n)=>root?.getObjectByName(n);
  function update(layers){
   const show=new Set([...(m.always??[]),...(layers.base?m.fullOnly??[]:m.liteOnly??[])]);
   let deck=false, applied=0;
   for(const r of m.rules){
    if((r.mode==='full'&&!layers.base)||(r.mode==='lite'&&layers.base)||(r.asset==='lite'&&layers.base)||(r.ifShown&&!show.has(r.ifShown)))continue;
    const source=layers[r.asset];
    if(!source){if(v19||v17||v16)throw Error('Missing campus source '+r.asset);continue;}
    const previous=r.hide.map(n=>named(source,n));
    if(previous.some(o=>!o)){if(v19||v17||v16)throw Error('Missing campus objects: '+r.hide.filter(n=>!named(source,n)).join(', '));continue;}
    previous.forEach(o=>o.visible=false);applied++;r.show.forEach(n=>show.add(n));
    if(r.deck)deck=true;
   }
   for(const [n,o] of nodes)o.visible=show.has(n);
   return v19||v17||v16||v15?applied:deck?(layers.base?'v14':'v14-lite'):'';
  }
  return {group,update};
 }catch(err){console.warn('Blender campus detail layer unavailable:',err.message);return null;}
}
