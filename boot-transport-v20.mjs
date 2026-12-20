import {assetPacks} from './asset-packs-v20.mjs';
const assetRoot=new URL('./assets/',import.meta.url),bootRoot=new URL('boot-packs-v20/',assetRoot);
const pending=new Map(),downloaded=new Map(),waiting=[];
let work=0,retained=0;
const cap=7,maxRetained=19e6;
class AssetFailure extends Error {
 constructor(kind,message,cause){super(message,{cause});this.name='AssetFailure';this.kind=kind;}
}
function reportRetry(){
 if(typeof window!=='undefined')window.dispatchEvent(new Event('trackassetretry'));
}
function queue(run){
 return new Promise((res,rej)=>{
  waiting.push(()=>{
   work++;
   Promise.resolve().then(run).then(res,rej).finally(()=>{
    work--;
    if(waiting.length)waiting.shift()();
   });
  });
  if(work<cap)waiting.shift()();
 });
}
const delay=ms=>new Promise(r=>setTimeout(r,ms));
function retain(key,buf){
 if(downloaded.has(key))retained-=downloaded.get(key).byteLength;
 downloaded.delete(key);downloaded.set(key,buf);retained+=buf.byteLength;
 while(retained>maxRetained&&downloaded.size>1){
  const oldest=downloaded.keys().next().value;
  retained-=downloaded.get(oldest).byteLength;downloaded.delete(oldest);
 }
}
function forget(url){
 const key=String(url),old=downloaded.get(key);if(old)retained-=old.byteLength;
 downloaded.delete(key);
}
export async function downloadBytes(url,{bytes=0,attempts=3,fresh=false}={}){
 const href=String(url);
 if(fresh)forget(href);
 const previous=downloaded.get(href);
 if(previous&&(!bytes||bytes===previous.byteLength))return previous;
 if(pending.has(href))return pending.get(href);
 const task=(async()=>{
  let last;
  for(let attempt=0;attempt<attempts;attempt++){
   if(attempt){reportRetry();await delay(attempt===1?250:700);}
   try{
    return await queue(async()=>{
     // Use AbortController directly; older WebViews lack AbortSignal.timeout().
     const abort=new AbortController();
     const timeout=setTimeout(()=>abort.abort(),48000);
     try{
      const address=new URL(href,assetRoot);
      if(attempt>=2)address.searchParams.set('_retry','v20');
      const response=await fetch(address,{signal:abort.signal,cache:fresh||attempt?'reload':'default',credentials:'same-origin'});
      if(!response.ok)throw new AssetFailure('http','HTTP '+response.status);
      const result=await response.arrayBuffer();
      if(!result.byteLength||(bytes&&result.byteLength!==bytes))throw new AssetFailure('size','Incomplete download');
      retain(href,result);return result;
     }catch(e){
      if(abort.signal.aborted)throw new AssetFailure('timeout','Asset download timed out',e);
      throw e instanceof AssetFailure?e:new AssetFailure('network','Asset transfer interrupted',e);
     }finally{clearTimeout(timeout);}
    });
   }catch(e){last=e;}
  }
  throw last;
 })();
 pending.set(href,task);
 try{return await task;}finally{if(pending.get(href)===task)pending.delete(href);}
}
export async function downloadJSON(url){
 try{const r=await downloadBytes(url);return JSON.parse(new TextDecoder().decode(r));}
 catch(err){if(err instanceof AssetFailure)throw err;}
 reportRetry();
 try{const r=await downloadBytes(url,{fresh:true});return JSON.parse(new TextDecoder().decode(r));}
 catch(e){throw e instanceof AssetFailure?e:new AssetFailure('size','Invalid scene JSON',e);}
}
async function integrity(buf,want){
 if(typeof globalThis.crypto?.subtle?.digest!=='function')return true;
 const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',buf));
 return [...bytes].map(b=>b.toString(16).padStart(2,'0')).join('')===want;
}
function glb(buf,bytes){
 if(buf.byteLength!==bytes||buf.byteLength<20)throw new AssetFailure('size','Incomplete 3D model');
 const d=new DataView(buf);
 if(d.getUint32(0,true)!==0x46546c67||d.getUint32(4,true)!==2||d.getUint32(8,true)!==bytes)throw new AssetFailure('format','Wrong 3D model header');
 return buf;
}
async function uncompress(buf,p){
 const d=new DataView(buf);
 if(buf.byteLength!==p.zip||d.getUint16(0,false)!==0x1f8b||d.getUint32(buf.byteLength-4,true)!==p.raw||!await integrity(buf,p.sha256))
  throw new AssetFailure('integrity','Invalid compressed 3D model');
 if(typeof DecompressionStream==='function'){
  try{
   const stream=new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'));
   return glb(await new Response(stream).arrayBuffer(),p.raw);
  }catch{} // Some browser decoders exist but fail on a particular stream.
 }
 try{
  const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');
  const bytes=gunzipSync(new Uint8Array(buf));
  return glb(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),p.raw);
 }catch(cause){throw new AssetFailure('decode','Unable to unpack 3D model',cause);}
}
function group(pairs,root,attempts,fresh=false){
 const urls=pairs.map(([name])=>new URL(name,root));
 return {
  urls,
  async bytes(){
   const results=await Promise.allSettled(urls.map((url,i)=>downloadBytes(url,{bytes:pairs[i][1],attempts,fresh})));
   const bad=results.find(x=>x.status==='rejected');if(bad)throw bad.reason;
   return new Blob(results.map(x=>x.value)).arrayBuffer();
  }
 };
}
export async function loadPackedGLB(key,decode){
 const p=assetPacks[key];
 if(!p)throw new AssetFailure('format','Unknown 3D package');
 const groups=[];
 if(p.boot)groups.push({...group(p.boot,bootRoot,2),compressed:true});
 if(p.legacy){
  const root=new URL(key,assetRoot);
  groups.push({...group(p.legacy,root,3),compressed:true});
  if(!p.boot)groups.push({...group(p.legacy,root,2,true),compressed:true});
 }
 if(p.emergency)groups.push({...group(p.emergency,assetRoot,3),compressed:false});
 let last;
 for(let i=0;i<groups.length;i++){
  const variant=groups[i];if(i)reportRetry();
  try{
   const b=await variant.bytes();
   const raw=variant.compressed?await uncompress(b,p):glb(b,p.raw);
   try{const decoded=await decode(raw);variant.urls.forEach(forget);return decoded;}
   catch(e){throw new AssetFailure('decode','3D model could not be opened',e);}
  }catch(e){
   last=e;if(['integrity','decode','format'].includes(e?.kind))variant.urls.forEach(forget);
  }
 }
 throw last;
}
