import {assetPacks} from './asset-packs-v20.mjs';
import {pieceDigests,byteIdenticalAlternates} from './piece-digests-v214.mjs';
import {transferEvent,packEvent} from './startup-diagnostics-v214.mjs';
const assetRoot=new URL('./assets/',import.meta.url),bootRoot=new URL('boot-packs-v20/',assetRoot);
const pending=new Map(),downloaded=new Map(),waiting=[],backupWaiting=[],authentic=new WeakSet();
let work=0,backups=0,retained=0,oldStorage,blockStorage;
const mobile=globalThis.matchMedia?.('(any-pointer:coarse)').matches===true;
const cap=mobile?4:7,maxRetained=19e6;
function oldCache(){if(!oldStorage)oldStorage=Promise.resolve().then(()=>globalThis.caches?.open('tianyin-verified-3d-v21')).catch(()=>null);return oldStorage;}
function pieceCache(){if(!blockStorage)blockStorage=Promise.resolve().then(()=>globalThis.caches?.open('tianyin-verified-blocks-v214')).catch(()=>null);return blockStorage;}
async function checkPiece(href,b,expectedSHA256){
 const url=new URL(href,assetRoot);
 const spec=url.origin===assetRoot.origin&&url.pathname.startsWith(assetRoot.pathname)?pieceDigests[url.pathname.slice(assetRoot.pathname.length)]:null;
 // Static package digests remain authoritative. Versioned campus parts
 // carry their own digests in the manifest and have no static entry.
 const expected=spec?spec[1]:expectedSHA256;
 if(!expected)return null;
 if(spec&&b.byteLength!==spec[0])return false;
 const match=await integrity(b,expected);if(match===true)authentic.add(b);
 return match;
}
async function savePiece(href,b){
 if(!authentic.has(b))return;
 try{const cache=await pieceCache();if(cache)await cache.put(href,new Response(b));}catch{}
}
async function restore(href,n,expectedSHA256){
 for(const [get,independent] of [[pieceCache,true],[oldCache,false]]){
  try{
   const store=await get(),res=await store?.match(href);
   if(!res)continue;
   const b=await res.arrayBuffer();
   if(b.byteLength!==n){await store.delete(href);continue;}
   const ok=await checkPiece(href,b,expectedSHA256);
   if(ok===false){await store.delete(href);continue;}
   if(independent&&ok!==true)continue;
   if(!independent&&ok===true)void savePiece(href,b);
   return b;
  }catch{}
 }
 return null;
}
function saveVerified(urls,parts){
 // The original cache is still written only after whole-pack validation.
 void oldCache().then(store=>store&&Promise.allSettled(urls.map((u,i)=>store.put(String(u),new Response(parts[i]))))).catch(()=>{});
}
function evictVerified(urls){
 void Promise.all([oldCache(),pieceCache()]).then(stores=>Promise.allSettled(stores.filter(Boolean).flatMap(store=>urls.map(u=>store.delete(String(u)))))).catch(()=>{});
}
class AssetFailure extends Error {
 constructor(kind,message,cause){super(message,{cause});this.name='AssetFailure';this.kind=kind;}
}
function reportRetry(){
 if(typeof window!=='undefined')window.dispatchEvent(new Event('trackassetretry'));
}
const secondary=source=>['legacy','refresh','raw'].includes(source);
function pump(){
 while(work<cap){
  const limit=work>backups?(mobile?2:3):(mobile?3:5);
  const item=waiting.shift()||(backups<limit?backupWaiting.shift():null);
  if(!item)return;
  work++;if(item.backup)backups++;
  Promise.resolve().then(item.run).then(item.resolve,item.reject).finally(()=>{
   work--;if(item.backup)backups--;pump();
  });
 }
}
function queue(run,source){
 return new Promise((resolve,reject)=>{
  const backup=secondary(source);
  (backup?backupWaiting:waiting).push({run,resolve,reject,backup});pump();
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
export async function downloadBytes(url,{bytes=0,attempts=3,fresh=false,source='direct',archiveKey,offset=0,expectedSHA256,alternate,keep=true}={}){
 const href=String(url);
 if(fresh)forget(href);
 const previous=downloaded.get(href);
 if(previous&&(!bytes||bytes===previous.byteLength))return previous;
 if(pending.has(href))return pending.get(href);
 const task=(async()=>{
  if(bytes&&!fresh){
   const safe=await restore(href,bytes,expectedSHA256);
   if(safe){if(keep)retain(href,safe);transferEvent(href,{phase:'cache',source,expected:bytes,received:safe.byteLength,verified:authentic.has(safe),archiveKey,offset});return safe;}
  }
  let last;
  for(let attempt=0;attempt<attempts;attempt++){
   const meta={source,attempt:attempt+1,attempts,expected:bytes,received:0,archiveKey,offset};
   const note=(phase,extra)=>transferEvent(href,{...meta,phase,...extra});
   if(attempt){note('retry');reportRetry();await delay(attempt===1?250:700);}
   note('queued');
   try{
    return await queue(async()=>{
     // The campus can still be receiving 320 KB pieces over a slow link.
     // Give its transfers a little more headroom between body chunks.
     const idleLimit=alternate?28000:STREAM_IDLE_MS;
     const abort=new AbortController(), mayStream=bytes>0&&typeof ReadableStream==='function'&&'body'in Response.prototype;
     let idle,stopped;
     const stop=(why)=>{if(!abort.signal.aborted){stopped=why;abort.abort();}};
     const kick=()=>{clearTimeout(idle);idle=setTimeout(()=>stop('idle'),idleLimit);};
     const timeout=setTimeout(()=>stop('timeout'),TOTAL_REQUEST_MS);
     note('connecting');if(mayStream)kick();
     try{
      // Retry an interrupted, checksummed piece at the pinned copy. Always
      // verify against the original site manifest and cache under the site URL.
      const backup=attempt===1&&alternate&&bytes&&expectedSHA256&&!!globalThis.crypto?.subtle;
      const address=new URL(backup?alternate:href,assetRoot);
      if(attempt>=2)address.searchParams.set('_retry','v20');
      const response=await fetch(address,{signal:abort.signal,cache:!backup&&(fresh||attempt)?'reload':'default',
        credentials:backup?'omit':'same-origin',...(backup?{referrerPolicy:'no-referrer'}:{})});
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
      if(bytes){
       const ok=await checkPiece(href,result,expectedSHA256);
       if(ok===false||(backup&&ok!==true))throw new AssetFailure('integrity','Invalid downloaded piece checksum');
       if(ok===true)void savePiece(href,result);
      }
      if(keep)retain(href,result);
      note('done',{received:result.byteLength,verified:authentic.has(result)});return result;
     }catch(e){
      if(abort.signal.aborted)throw new AssetFailure(stopped||'timeout','Asset download timed out',e);
      throw e instanceof AssetFailure?e:new AssetFailure('network','Asset transfer interrupted',e);
     }finally{clearTimeout(idle);clearTimeout(timeout);}
    },source);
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
function offsets(pairs){
 let pos=0;
 return pairs.map(pair=>{const at=pos;pos+=pair[1];return at;});
}
function group(key,pairs,root,attempts,source,{fresh=false,starts=offsets(pairs)}={}){
 const urls=pairs.map(([name])=>new URL(name,root));
 const archiveKey=key+(source==='raw'?'|raw':'');
 return {
  urls,pairs,starts,source,compressed:source!=='raw',
  async get(){
   const results=await Promise.allSettled(urls.map((u,i)=>downloadBytes(u,{bytes:pairs[i][1],attempts,source,fresh,archiveKey,offset:starts[i]})));
   return {parts:results.map(x=>x.status==='fulfilled'?x.value:null),bad:results.find(x=>x.status==='rejected')?.reason};
  }
 };
}
async function decodeVariant(key,p,v,parts,decode,combined){
 packEvent(key,v.source,'verify');
 try{
  if(!combined)combined=await new Blob(parts).arrayBuffer();
  const raw=v.compressed?await uncompress(combined,p):glb(combined,p.raw);
  try{
   const value=await decode(raw);
   if(v.compressed&&!parts.every(b=>authentic.has(b)))saveVerified(v.urls,parts);
   v.urls.forEach(forget);packEvent(key,v.source,'done');return value;
  }catch(e){throw new AssetFailure('decode','3D model could not be opened',e);}
 }catch(e){
  if(['integrity','decode','format'].includes(e?.kind)){v.urls.forEach(forget);evictVerified(v.urls);}
  throw e;
 }
}
async function refill(key,p,boot,parts,legacyRoot){
 const gaps=parts.map((b,i)=>b?null:[boot.starts[i],boot.starts[i]+boot.pairs[i][1],i]).filter(Boolean);
 const starts=offsets(p.legacy),selected=[];
 for(let i=0;i<starts.length;i++){
  const a=starts[i],b=a+p.legacy[i][1];if(gaps.some(([lo,hi])=>a<hi&&b>lo))selected.push(i);
 }
 if(!selected.length)throw new AssetFailure('format','Missing alternate model coverage');
 const backup=group(key,selected.map(i=>p.legacy[i]),legacyRoot,2,'legacy',{starts:selected.map(i=>starts[i])});
 reportRetry();packEvent(key,'legacy','fetch');
 const old=await backup.get();
 if(old.bad||!old.parts.every(b=>authentic.has(b))){
  if(old.bad)packEvent(key,'legacy','failed',old.bad);
  // Do not cascade through unrelated old pieces. One fresh pass of just the
  // remaining original pieces is the final request budget for this archive.
  const indices=gaps.map(x=>x[2]),repair=group(key,indices.map(i=>boot.pairs[i]),bootRoot,1,'repair',{fresh:true,starts:indices.map(i=>boot.starts[i])});
  reportRetry();packEvent(key,'repair','fetch');
  const next=await repair.get();if(next.bad){packEvent(key,'repair','failed',next.bad);throw next.bad;}
  const filled=parts.slice();indices.forEach((i,j)=>{filled[i]=next.parts[j];});
  return {parts:filled,variant:{...boot,source:'repair'}};
 }
 const bytes=new Uint8Array(p.zip);
 parts.forEach((b,i)=>{if(b)bytes.set(new Uint8Array(b),boot.starts[i]);});
 selected.forEach((i,j)=>bytes.set(new Uint8Array(old.parts[j]),starts[i]));
 const filled=parts.slice();
 for(const [a,b,i] of gaps){
  let covered=a;
  for(const j of selected)if(starts[j]<=covered&&starts[j]+p.legacy[j][1]>covered)covered=starts[j]+p.legacy[j][1];
  if(covered<b)throw new AssetFailure('format','Incomplete alternate model coverage');
  const reconstructed=bytes.buffer.slice(a,b),url=String(boot.urls[i]);
  if(await checkPiece(url,reconstructed)!==true)throw new AssetFailure('integrity','Invalid reconstructed model checksum');
  filled[i]=reconstructed;void savePiece(url,reconstructed);
 }
 backup.urls.forEach(forget);
 return {parts:filled,combined:bytes.buffer,variant:{...boot,source:'mixed'}};
}
export async function loadPackedGLB(key,decode){
 const p=assetPacks[key];if(!p)throw new AssetFailure('format','Unknown 3D package');
 const groups=[],legacyRoot=new URL(key,assetRoot);
 if(p.boot)groups.push(group(key,p.boot,bootRoot,2,'boot'));
 if(p.legacy){
  groups.push(group(key,p.legacy,legacyRoot,3,p.boot?'legacy':'original'));
  if(!p.boot)groups.push(group(key,p.legacy,legacyRoot,2,'refresh',{fresh:true}));
 }
 if(p.emergency)groups.push(group(key,p.emergency,assetRoot,3,'raw'));
 let last;
 for(let i=0;i<groups.length;i++){
  const v=groups[i];if(i)reportRetry();packEvent(key,v.source,'fetch');
  let boundedRepair=false,where=v.source;
  try{
   const {parts,bad}=await v.get();
   if(!bad)return await decodeVariant(key,p,v,parts,decode);
   const good=parts.filter(Boolean);
   if(v.source==='boot'&&p.legacy&&byteIdenticalAlternates.has(key)&&good.length&&good.every(b=>authentic.has(b))){
    boundedRepair=true;where='legacy';
    const recovered=await refill(key,p,v,parts,legacyRoot);where=recovered.variant.source;
    return await decodeVariant(key,p,recovered.variant,recovered.parts,decode,recovered.combined);
   }
   throw bad;
  }catch(e){last=e;packEvent(key,where,'failed',e);if(boundedRepair)throw e;}
 }
 throw last;
}
