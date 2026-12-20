import {assetPacks} from './asset-packs-v20.mjs';
import {transferEvent,packEvent} from './startup-diagnostics-v213.mjs';
const assetRoot=new URL('./assets/',import.meta.url),bootRoot=new URL('boot-packs-v20/',assetRoot);
const pending=new Map(),downloaded=new Map(),waiting=[];
let work=0,retained=0;
const cap=7,maxRetained=19e6;
let durable;
function bootCache(){
 if(!durable)durable=Promise.resolve().then(()=>globalThis.caches?.open('tianyin-verified-3d-v21')).catch(()=>null);
 return durable;
}
async function restore(href,n){
 try{
  const cache=await bootCache(),r=await cache?.match(href);
  if(!r)return null;
  const b=await r.arrayBuffer();
  if(b.byteLength===n)return b;
  await cache.delete(href);
 }catch{}
 return null;
}
function saveVerified(urls,parts){
 void bootCache().then(cache=>{
  if(!cache)return;
  return Promise.allSettled(urls.map((url,i)=>cache.put(String(url),new Response(parts[i],{headers:{'Content-Type':'application/octet-stream'}}))));
 }).catch(()=>{});
}
function evictVerified(urls){
 void bootCache().then(cache=>cache&&Promise.allSettled(urls.map(u=>cache.delete(String(u))))).catch(()=>{});
}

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
const STREAM_IDLE_MS=18000, TOTAL_REQUEST_MS=48000;
async function readExpected(response,bytes,onBytes){
 const reader=response.body.getReader(), out=new Uint8Array(bytes);
 let size=0;
 try{
  for(;;){
   const next=await reader.read();
   if(next.done)break;
   const chunk=next.value;
   if(!chunk?.byteLength)continue;
   if(size+chunk.byteLength>bytes){
    void reader.cancel().catch(()=>{});
    throw new AssetFailure('size','Incomplete download');
   }
   out.set(chunk,size);size+=chunk.byteLength;onBytes(size);
  }
  if(size!==bytes)throw new AssetFailure('size','Incomplete download');
  return out.buffer;
 }finally{reader.releaseLock();}
}
export async function downloadBytes(url,{bytes=0,attempts=3,fresh=false,source='direct'}={}){
 const href=String(url);
 if(fresh)forget(href);
 const previous=downloaded.get(href);
 if(previous&&(!bytes||bytes===previous.byteLength))return previous;
 if(pending.has(href))return pending.get(href);
 const task=(async()=>{
  if(bytes&&!fresh){
   const safe=await restore(href,bytes);
   if(safe){retain(href,safe);transferEvent(href,{phase:'cache',source,expected:bytes});return safe;}
  }
  let last;
  for(let attempt=0;attempt<attempts;attempt++){
   const meta={source,attempt:attempt+1,attempts,expected:bytes,received:0};
   const note=(phase,extra)=>transferEvent(href,{...meta,phase,...extra});
   if(attempt){note('retry');reportRetry();await delay(attempt===1?250:700);}
   note('queued');
   try{
    return await queue(async()=>{
     // Keep the existing 48s absolute protection. For known-sized model parts,
     // additionally retry only after no headers or no new body bytes for 18s.
     const abort=new AbortController(), mayStream=bytes>0&&typeof ReadableStream==='function'&&'body'in Response.prototype;
     let idle,stopped;
     const stop=(why)=>{if(!abort.signal.aborted){stopped=why;abort.abort();}};
     const kick=()=>{clearTimeout(idle);idle=setTimeout(()=>stop('idle'),STREAM_IDLE_MS);};
     const timeout=setTimeout(()=>stop('timeout'),TOTAL_REQUEST_MS);
     note('connecting');if(mayStream)kick();
     try{
      const address=new URL(href,assetRoot);
      if(attempt>=2)address.searchParams.set('_retry','v20');
      const response=await fetch(address,{signal:abort.signal,cache:fresh||attempt?'reload':'default',credentials:'same-origin'});
      if(!response.ok)throw new AssetFailure('http','HTTP '+response.status);
      note('receiving');
      let result;
      if(mayStream&&typeof response.body?.getReader==='function'){
       kick();result=await readExpected(response,bytes,received=>{meta.received=received;note('receiving');kick();});
      }else{
       // Keep the existing whole-body path for older/non-streaming WebViews.
       clearTimeout(idle);result=await response.arrayBuffer();
      }
      if(!result.byteLength||(bytes&&result.byteLength!==bytes))throw new AssetFailure('size','Incomplete download');
      retain(href,result);note('done',{received:result.byteLength});return result;
     }catch(e){
      if(abort.signal.aborted)throw new AssetFailure(stopped||'timeout','Asset download timed out',e);
      throw e instanceof AssetFailure?e:new AssetFailure('network','Asset transfer interrupted',e);
     }finally{clearTimeout(idle);clearTimeout(timeout);}
    });
   }catch(e){last=e;note('failed',{error:e});}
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
 try{
  if(typeof globalThis.crypto?.subtle?.digest!=='function')return null;
  const digest=await crypto.subtle.digest('SHA-256',buf);
  return [...new Uint8Array(digest)].map(x=>('0'+x.toString(16)).slice(-2)).join('')===want;
 }catch{return null;} // Disabled SubtleCrypto does not block verified gzip decode.
}
let crcTable;
function crc32(buffer){
 if(!crcTable){
  crcTable=new Uint32Array(256);
  for(let n=0;n<256;n++){let c=n;for(let i=0;i<8;i++)c=c&1?(0xedb88320^(c>>>1)):c>>>1;crcTable[n]=c;}
 }
 let c=0xffffffff;
 for(const byte of new Uint8Array(buffer))c=crcTable[(c^byte)&255]^(c>>>8);
 return (c^0xffffffff)>>>0;
}
function glb(buf,bytes){
 if(buf.byteLength!==bytes||buf.byteLength<20)throw new AssetFailure('size','Incomplete 3D model');
 const d=new DataView(buf);
 if(d.getUint32(0,true)!==0x46546c67||d.getUint32(4,true)!==2||d.getUint32(8,true)!==bytes)throw new AssetFailure('format','Wrong 3D model header');
 return buf;
}
async function uncompress(buf,p){
 const d=new DataView(buf);
 if(buf.byteLength!==p.zip||d.getUint16(0,false)!==0x1f8b||d.getUint32(buf.byteLength-4,true)!==p.raw)
  throw new AssetFailure('integrity','Invalid compressed 3D model');
 const shaOK=await integrity(buf,p.sha256);
 if(shaOK===false)throw new AssetFailure('integrity','Invalid downloaded model checksum');
 if(typeof DecompressionStream==='function'){
  try{
   const stream=new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'));
   return glb(await new Response(stream).arrayBuffer(),p.raw);
  }catch{} // Some browser decoders exist but fail on a particular stream.
 }
 try{
  const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');
  const bytes=gunzipSync(new Uint8Array(buf));
  const raw=glb(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),p.raw);
  if(shaOK===null&&crc32(raw)!==d.getUint32(buf.byteLength-8,true))
   throw new AssetFailure('integrity','Invalid decompressed model checksum');
  return raw;
 }catch(cause){throw new AssetFailure('decode','Unable to unpack 3D model',cause);}
}
function group(pairs,root,attempts,source,fresh=false){
 const urls=pairs.map(([name])=>new URL(name,root));
 return {
  urls,source,
  async bytes(){
   const results=await Promise.allSettled(urls.map((url,i)=>downloadBytes(url,{bytes:pairs[i][1],attempts,source,fresh})));
   const bad=results.find(x=>x.status==='rejected');if(bad)throw bad.reason;
   const parts=results.map(x=>x.value);
   return {combined:await new Blob(parts).arrayBuffer(),parts};
  }
 };
}
export async function loadPackedGLB(key,decode){
 const p=assetPacks[key];
 if(!p)throw new AssetFailure('format','Unknown 3D package');
 const groups=[];
 if(p.boot)groups.push({...group(p.boot,bootRoot,2,'boot'),compressed:true});
 if(p.legacy){
  const root=new URL(key,assetRoot);
  groups.push({...group(p.legacy,root,3,p.boot?'legacy':'original'),compressed:true});
  if(!p.boot)groups.push({...group(p.legacy,root,2,'refresh',true),compressed:true});
 }
 if(p.emergency)groups.push({...group(p.emergency,assetRoot,3,'raw'),compressed:false});
 let last;
 for(let i=0;i<groups.length;i++){
  const variant=groups[i];if(i)reportRetry();
  packEvent(key,variant.source,'fetch');
  try{
   const {combined,parts}=await variant.bytes();
   packEvent(key,variant.source,'verify');
   const raw=variant.compressed?await uncompress(combined,p):glb(combined,p.raw);
   try{
    const decoded=await decode(raw);
    if(variant.compressed)saveVerified(variant.urls,parts);
    variant.urls.forEach(forget);packEvent(key,variant.source,'done');return decoded;
   }
   catch(e){throw new AssetFailure('decode','3D model could not be opened',e);}
  }catch(e){
   last=e;packEvent(key,variant.source,'failed',e);if(['integrity','decode','format'].includes(e?.kind)){variant.urls.forEach(forget);evictVerified(variant.urls);}
  }
 }
 throw last;
}
