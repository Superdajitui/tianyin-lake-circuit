const here=new URL('./assets/campus-v8/',import.meta.url);
const change=(caption)=>{const el=document.getElementById('campus-state');if(el)el.textContent=caption};
const lite=new URLSearchParams(location.search).get('lite')==='1';
async function check(res){if(!res.ok)throw Error(`校园素材暂不可用 (${res.status})`);return res}
export async function loadCampus(loader){
  if(lite){document.body.dataset.campus='lite';change('基础画面');return null;}
  document.body.dataset.campus='loading';change('校园 V8 加载中…');
  try{
    const manifest=await (await check(await fetch(new URL('manifest.json',here)))).json();
    if(manifest.version!=='V8'||manifest.format!=='gltf+gzip'||!Array.isArray(manifest.parts)||manifest.parts.length<1||manifest.parts.length>80||!manifest.parts.every(x=>/^part-\d{2}\.bin$/.test(x))||manifest.bytes>25000000||manifest.unpackedBytes>120000000)throw Error('未识别的场景格式');
    const pieces=Array(manifest.parts.length);let i=0;
    await Promise.all(Array.from({length:Math.min(4,pieces.length)},async()=>{
      for(let slot;(slot=i++)<pieces.length;){pieces[slot]=await (await check(await fetch(new URL(manifest.parts[slot],here)))).arrayBuffer();}
    }));
    const payload=new Blob(pieces);
    if(payload.size!==manifest.bytes)throw Error('校园场景下载不完整');
    let glb;
    if(typeof DecompressionStream==='function'){
      glb=await new Response(payload.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
    }else{
      const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');
      const bytes=gunzipSync(new Uint8Array(await payload.arrayBuffer()));glb=bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength);
    }
    if(glb.byteLength!==manifest.unpackedBytes)throw Error('校园场景解压不完整');
    const {MeshoptDecoder}=await import('./vendor/addons/libs/meshopt_decoder.module.js');
    loader.setMeshoptDecoder(MeshoptDecoder);
    const parsed=await loader.parseAsync(glb,here.href);
    if(!parsed.scene?.children.length)throw Error('校园场景为空');
    return parsed.scene;
  }catch(err){
    document.body.dataset.campus='lite';change('基础画面仍可驾驶');console.warn('Campus V8 not loaded:',err.message);return null;
  }
}
export function campusLive(){document.body.dataset.campus='v8';change('校园 V8 已加载')}
export function campus2D(){document.body.dataset.campus='lite';change('平面驾驶')}
