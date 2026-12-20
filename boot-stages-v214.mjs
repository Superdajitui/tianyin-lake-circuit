import {beginStartupBatch,lastStartupProgress} from './startup-diagnostics-v214.mjs';
export class StageFailure extends Error {
 constructor(message,cause){super(message,{cause});this.name='StageFailure';}
}
// Exact existing readiness gate and deadline; add only per-stage observations.
export async function requireStages(jobs, progress=()=>{},deadlineMs=115000,phase='启动'){
 const names=Object.keys(jobs);
 const stage=beginStartupBatch(phase,names);
 let done=0,closed=false,guard;
 const started=Date.now();
 function deadline(reject){
  if(typeof deadlineMs==='number'){guard=setTimeout(()=>reject(new StageFailure('连接超时')),deadlineMs);return;}
  const {idleMs,hardMs}=deadlineMs;
  function check(){
   const now=Date.now();
   const idleLeft=Math.max(started,lastStartupProgress())+idleMs-now,hardLeft=started+hardMs-now;
   if(hardLeft<=0||idleLeft<=0){
    const err=new StageFailure('连接超时');
    err.deadlineNote=hardLeft<=0?'已到本次加载的最长等待时间。':'连续一段时间没有收到新的数据或完成新的模型。';
    return reject(err);
   }
   guard=setTimeout(check,Math.min(idleLeft,hardLeft));
  }
  check();
 }
 progress(0,names.length,'');
 try{
  return await Promise.race([
   Promise.all(names.map(async (name,i)=>{
    let v;stage(i,'active');
    try{v=await jobs[name]();if(v==null||v===false)throw Error('scene not available');}
    catch(err){stage(i,'failed');throw new StageFailure(name,err)}
    stage(i,'done');
    if(!closed)progress(++done,names.length,name);
    return [name,v];
   })).then(Object.fromEntries),
   new Promise((_,reject)=>deadline(reject))
  ]);
 }finally{closed=true;clearTimeout(guard);}
}
