// A separate tracker from driving input so suspending steering/throttle
// never rearms a held START button. Standard mapping: 9 = Start/Options/Menu.
const START=9;
export function createPadPauseEdges(){
 const held=new Map();
 function read(pads,enabled){
  const seen=new Set();let toggle=false;
  for(const pad of pads??[]){
   if(!pad||pad.connected===false||pad.mapping!=='standard'||!Number.isInteger(pad.index))continue;
   const key=pad.index,value=pad.buttons?.[START];
   if(value==null||seen.has(key))continue;
   seen.add(key);
   const pressed=typeof value==='number'?value>.5:value.pressed===true||value.value>.5;
   // A held button on focus/connection is not a deliberate new press.
   if(enabled&&pressed&&held.get(key)===false)toggle=true;
   held.set(key,pressed);
  }
  for(const key of held.keys())if(!seen.has(key))held.delete(key);
  return toggle;
 }
 function disconnect(index){held.delete(index);}
 function clear(){held.clear();}
 return {read,disconnect,clear};
}
