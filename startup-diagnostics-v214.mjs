/* Local-only startup evidence. Render a fixed snapshot when startup fails. */
const stages=[], transfers=new Map(), packs=new Map(), failures=[];
const assetRoot=new URL('./assets/',import.meta.url);
const startedAt=Date.now();
let lastProgress=startedAt,availableBytes=0;
const coverage=new Map();
export function advanceStartup(){lastProgress=Date.now();}
export function lastStartupProgress(){return lastProgress;}
// The same bytes still count once after retry or switching archive framing.
function addAvailable(key,start,length){
 if(!key||!(length>0))return;
 const ranges=coverage.get(key)||[];
 let a=start,b=start+length,i=0,j=0,covered=0;
 while(i<ranges.length&&ranges[i][1]<a)i++;
 for(j=i;j<ranges.length&&ranges[j][0]<=b;j++){
  a=Math.min(a,ranges[j][0]);b=Math.max(b,ranges[j][1]);covered+=ranges[j][1]-ranges[j][0];
 }
 const distinct=b-a-covered;if(distinct<=0)return;
 ranges.splice(i,j-i,[a,b]);coverage.set(key,ranges);
 availableBytes+=distinct;advanceStartup();
}
export function startupProgress(){
 const known=[...transfers.values()];
 return {
  bytes:availableBytes,verified:known.filter(e=>e.phase==='done'&&e.verified).length,
  cached:known.filter(e=>e.phase==='cache'&&e.verified).length,
  unverified:known.filter(e=>e.phase==='done'&&!e.verified).length,
  last:seconds(lastProgress)
 };
}
const change=(entry,phase)=>{entry.phase=phase;entry.at=Date.now();};
const seconds=(from)=>Math.max(0,Math.round((Date.now()-from)/1000));
const reason=(error)=>{
 if(error?.kind==='http')return error.message;
 return ({idle:'传输停滞',timeout:'单次下载超时',network:'连接中断',size:'长度异常',integrity:'校验未通过',format:'格式异常',decode:'解包或模型解析失败'})[error?.kind]||'未能完成';
};
export function beginStartupBatch(label,names){
 const group={label,entries:names.map(name=>({name,phase:'waiting',at:Date.now()}))};
 stages.push(group);
 return (i,phase)=>{change(group.entries[i],phase);if(phase==='done')advanceStartup();};
}
export function transferEvent(href,details){
 try{
  const url=new URL(href,assetRoot);
  if(url.origin!==assetRoot.origin||!url.pathname.startsWith(assetRoot.pathname))return;
  const path='assets/'+url.pathname.slice(assetRoot.pathname.length);
  const previous=transfers.get(path);
  const entry={...previous,...details,path,at:Date.now()};
  if(details.phase==='receiving'||details.phase==='done'||details.phase==='cache')
   addAvailable(details.archiveKey||path,details.offset||0,details.received||0);
  if(details.phase==='failed'){
   entry.failure=reason(details.error);delete entry.error;
   failures.push({...entry});if(failures.length>20)failures.shift();
  }
  if(details.phase!=='failed')delete entry.failure;
  transfers.set(path,entry);
 }catch{} // Diagnostic collection cannot change asset delivery.
}
export function packEvent(key,source,phase,error){
 const entry={key,source,phase,at:Date.now()};
 if(error)entry.failure=reason(error);
 packs.set(key,entry);
}
const sourceLabel={boot:'主包',repair:'重试主包',mixed:'主备拼接',original:'原始主包',legacy:'备用包',refresh:'刷新备用包',raw:'原始应急包',direct:'独立资源'};
const phaseLabel={queued:'排队，尚未请求',connecting:'连接或等待响应',receiving:'已连接，下载中',retry:'等待重试',verify:'校验或解码中'};
function describe(entry){
 const where=sourceLabel[entry.source]||sourceLabel.direct;
 const tries=entry.attempt&&entry.attempts?'，第 '+entry.attempt+'/'+entry.attempts+' 次':'';
 const counts=entry.expected&&entry.received!==undefined?'，已收 '+entry.received+'/'+entry.expected+' B':'';
 return entry.path+'（'+where+tries+'，'+(entry.failure||phaseLabel[entry.phase]||entry.phase)+counts+'）';
}
export function startupReport(message,{lite=false,compatible=false,lastStage=''}={}){
 const lines=['天印湖 V21.4 · '+(lite?'轻量':'完整')+' 3D'+(compatible?' · 兼容渲染':''),message,'已等待 '+seconds(startedAt)+' 秒'];
 if(lastStage)lines.push('最后完成或进入：'+lastStage);
 const activity=startupProgress();
 lines.push('本次收到或读取的不重复数据 '+activity.bytes+' B · 已校验下载 '+activity.verified+' 块 · 已校验缓存复用 '+activity.cached+' 块');
 stages.forEach(group=>{
  const done=group.entries.filter(x=>x.phase==='done').length;
  const pending=group.entries.filter(x=>x.phase==='waiting'||x.phase==='active').map(x=>x.name);
  const failed=group.entries.filter(x=>x.phase==='failed').map(x=>x.name);
  lines.push(group.label+'：已完成 '+done+'/'+group.entries.length);
  if(pending.length)lines.push('  未完成：'+pending.join('、'));
  if(failed.length)lines.push('  失败：'+failed.join('、'));
 });
 const records=[...transfers.values()];
 const count=(phase)=>records.filter(x=>x.phase===phase).length;
 lines.push('资源记录：下载完成 '+count('done')+'，复用缓存 '+count('cache')+'，排队 '+count('queued'));
 const current=records.filter(x=>['connecting','receiving','retry'].includes(x.phase)).sort((a,b)=>a.at-b.at);
 if(current.length){
  lines.push('当时的请求：');
  current.slice(0,7).forEach(entry=>lines.push('  '+describe(entry)));
  if(current.length>7)lines.push('  另有 '+(current.length-7)+' 项连接、下载或等待重试。');
 }
 const queued=records.filter(x=>x.phase==='queued');
 if(queued.length)lines.push('排队示例（尚未请求，不等于失败）：'+queued.slice(0,3).map(describe).join('；'));
 const checking=[...packs.values()].filter(x=>x.phase==='verify');
 if(checking.length)lines.push('正在验解的包：'+checking.map(x=>x.key+'（'+(sourceLabel[x.source]||'包')+'）').join('、'));
 const packFailures=[...packs.values()].filter(x=>x.phase==='failed');
 if(packFailures.length)lines.push('未完成的模型包：'+packFailures.slice(-4).map(x=>x.key+'（'+(sourceLabel[x.source]||'包')+'，'+x.failure+'）').join('、'));
 if(failures.length){
  lines.push('此前请求异常（有些随后可能已恢复）：');
  failures.slice(-6).forEach(entry=>lines.push('  '+describe(entry)));
 }
 return lines.join('\n');
}
