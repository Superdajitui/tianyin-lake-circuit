export class StageFailure extends Error {
 constructor(message,cause){super(message,{cause});this.name='StageFailure';}
}
// Gate the *assembled* world on every named operation, not a timer, the track
// outline, or the first 3D layer to finish downloading.
export async function requireStages(jobs, progress=()=>{},deadlineMs=115000){
 const names=Object.keys(jobs);
 let done=0,closed=false,guard;
 progress(0,names.length,'');
 try{
  return await Promise.race([
   Promise.all(names.map(async name=>{
    let v;
    try{v=await jobs[name]();if(v==null||v===false)throw Error('scene not available');}
    catch(err){throw new StageFailure(name,err)}
    if(!closed)progress(++done,names.length,name);
    return [name,v];
   })).then(Object.fromEntries),
   new Promise((_,reject)=>{guard=setTimeout(()=>reject(new StageFailure('连接超时')),deadlineMs)})
  ]);
 }finally{
  closed=true;clearTimeout(guard);
 }
}
export async function checkedImage(url){
 const img=new Image();
 await new Promise((resolve,reject)=>{img.onload=resolve;img.onerror=reject;img.src=url;});
 if(!img.naturalWidth)throw Error('地图文件为空');
 if(typeof img.decode==='function')await img.decode();
 return img;
}
