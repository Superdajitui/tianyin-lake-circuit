import {loadPackedGLB} from './boot-transport-v20.mjs?v=20';
import {fetchManifest} from './asset-catalog-v19.mjs?v=19';
const here=new URL('./assets/campus-v8/',import.meta.url);
const change=(caption)=>{const el=document.getElementById('campus-state');if(el)el.textContent=caption};
const lite=new URLSearchParams(location.search).get('lite')==='1';
async function loadPack(loader,here,version){
  if(lite&&version!=='V19-Vehicle-Fast')return null;
  try{
    const manifest=await fetchManifest(here);
    if(manifest.version!==version||manifest.format!=='gltf+gzip'||!Array.isArray(manifest.parts)||manifest.parts.length<1||manifest.parts.length>80||!manifest.parts.every(x=>/^part-\d{2}\.bin$/.test(x))||manifest.bytes>25000000||manifest.unpackedBytes>120000000)throw Error('未识别的场景格式');
    const key=here.pathname.split('/').filter(Boolean).pop()+'/manifest.json';
    const {MeshoptDecoder}=await import('./vendor/addons/libs/meshopt_decoder.module.js');
    loader.setMeshoptDecoder(MeshoptDecoder);
    const parsed=await loadPackedGLB(key,(buffer)=>loader.parseAsync(buffer,here.href));
    if(!parsed.scene?.children.length)throw Error('校园场景为空');
    return parsed.scene;
  }catch(err){
    console.warn('Campus '+version+' not loaded:',err.message);return null;
  }
}
export async function loadCampus(loader){
 if(lite)return null;
 document.body.dataset.campus='loading';change('校园基础场景加载中…');
 const scene=await loadPack(loader,new URL('./assets/campus-fast-v19/',import.meta.url),'V19-Campus-Fast')??await loadPack(loader,here,'V8');
 if(!scene){document.body.dataset.campus='lite';change('完整校园素材尚未就绪');}
 return scene;
}
export async function loadScenery(loader){
 const scene=await loadPack(loader,new URL('./assets/scenery-fast-v19/',import.meta.url),'V19-Scenery-Fast')??await loadPack(loader,new URL('./assets/scenery-v9/',import.meta.url),'V9');
 if(!scene&&document.body.dataset.campus!=='v14')change('校园基础场景 · 附加景观未加载');
 return scene;
}
export async function loadRoads(loader){
 return loadPack(loader,new URL('./assets/roads-v11/',import.meta.url),'V11-Roads');
}
export async function loadRegion(loader){
 return loadPack(loader,new URL('./assets/region-v11/',import.meta.url),'V11-Region');
}
export async function loadTrackFinish(loader){
 return loadPack(loader,new URL('./assets/finish-v12/',import.meta.url),'V12-Finish');
}
export async function loadCar(loader){
 return await loadPack(loader,new URL('./assets/vehicle-fast-v19/',import.meta.url),'V19-Vehicle-Fast')
   ??(await loader.loadAsync(new URL('./assets/vehicle-v11/formula-v11.glb',import.meta.url).href)).scene;
}
export async function loadLiteCampus(loader){
 const here=new URL('./assets/',import.meta.url);
 return loadPackedGLB('route-v07.glb',async b=>(await loader.parseAsync(b,here.href)).scene);
}
export function campusLive(version='v16'){
 document.body.dataset.campus=version;
 change(({v20:'校园 V20 · 完整场景已加载','v20-lite':'校园 V20 · 轻量场景已加载',v9:'校园景观已加载',v8:'校园基础场景已加载'})[version]);
}
