import {beginStartupBatch} from './startup-diagnostics-v213.mjs';
export class StageFailure extends Error {
 constructor(message,cause){super(message,{cause});this.name='StageFailure';}
}
// Exact existing readiness gate and deadline; add only per-stage observations.
export async function requireStages(jobs, progress=()=>{},deadlineMs=115000,phase='启动'){
 const names=Object.keys(jobs);
 const stage=beginStartupBatch(phase,names);
 let done=0,closed=false,guard;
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
   new Promise((_,reject)=>{guard=setTimeout(()=>reject(new StageFailure('连接超时')),deadlineMs)})
  ]);
 }finally{closed=true;clearTimeout(guard);}
}
