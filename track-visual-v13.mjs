// A Blender-authored overlay only. Driving still uses the original track.json.
const asset=new URL('./assets/track-v13/',import.meta.url);
const stages=new Set(['base','finish','scenery','connect','region','lite']);
export function clearLitePaint(scene){
 scene.traverse(o=>{
  if(o.isMesh&&(/^S[123]_(?:Paint|Sector_Edge)_[01]$/.test(o.name)||o.name==='T10_Marker'))o.visible=false;
 });
}
export function clearBasePaint(scene){
 for(const name of ['static_51_-1_1','static_51_-2_-1','static_51_999_999','static_52_-2_-1','static_53_-1_1','static_54_999_999']){
  const obj=scene.getObjectByName(name);if(obj?.isMesh)obj.visible=false;
 }
}
export async function loadVisualTrack(loader){
 try{
  const meta=await fetch(new URL('manifest.json',asset)).then(r=>{if(!r.ok)throw Error('Replacement manifest unavailable');return r.json()});
  if(!Array.isArray(meta.parts)||meta.parts.length<1||meta.parts.length>5||!meta.parts.every(name=>/^part-0[0-4]\.bin$/.test(name))||meta.compressedBytes>650000||meta.unpackedBytes>2000000)throw Error('Invalid Blender track package');
  const bytes=await Promise.all(meta.parts.map(name=>fetch(new URL(name,asset)).then(r=>{if(!r.ok)throw Error('Missing track part');return r.arrayBuffer()})));
  const compressed=new Blob(bytes);
  if(compressed.size!==meta.compressedBytes)throw Error('Incomplete track package');
  let buffer;
  if(typeof DecompressionStream==='function'){
   buffer=await new Response(compressed.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  }else{
   const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');
   const plain=gunzipSync(new Uint8Array(await compressed.arrayBuffer()));
   buffer=plain.buffer.slice(plain.byteOffset,plain.byteOffset+plain.byteLength);
  }
  if(buffer.byteLength!==meta.unpackedBytes)throw Error('Wrong track package length');
  const group=(await loader.parseAsync(buffer,asset.href)).scene;
  if(!meta.patch_nodes?.includes('v13_circuit_deck')||!Array.isArray(meta.base_hide_static_deck)||meta.base_hide_static_deck.length!==3)throw Error('Invalid manifest');
  const nodes=Object.fromEntries(meta.patch_nodes.map(name=>[name,group.getObjectByName(name)]));
  if(Object.values(nodes).some(o=>!o?.isMesh))throw Error('Incomplete replacement meshes');
  const rules=meta.layer_specific_geometry_replacements;
  if(!rules.every(r=>stages.has(r.asset)&&nodes[r.replacement]))throw Error('Invalid replacement rules');
  const liteDeck=['Course_Surface_S1','Course_Surface_S2','Course_Surface_S3'];
  const setVisibility=(sceneLayers)=>{
   const full=!!sceneLayers.base;
   const source=sceneLayers.base??sceneLayers.lite;
   const old=(full?meta.base_hide_static_deck:liteDeck).map(n=>source?.getObjectByName(n));
   const canReplace=old.every(o=>o?.isMesh);
   nodes.v13_circuit_deck.visible=canReplace;
   (meta.visibility_lite_only??[]).forEach(n=>{if(nodes[n])nodes[n].visible=canReplace&&!full;});
   if(canReplace)old.forEach(o=>o.visible=false);
   for(const r of rules){
    const prev=sceneLayers[r.asset]?.getObjectByName(r.hide);
    const ready=canReplace&&!!prev?.isMesh&&(r.asset!=='lite'||!full);
    nodes[r.replacement].visible=ready;if(ready)prev.visible=false;
   }
   return canReplace?(full?'v13':'v13-lite'):'';
  };
  return {group,setVisibility};
 }catch(err){console.warn('Blender track overlay not loaded:',err.message);return null;}
}
