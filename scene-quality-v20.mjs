// Explicit selections always win. A reported slow link can start with the
// smaller fully-loaded 3D scene; no scene changes are made mid-drive.
export function selectSceneQuality(choice,connection,coarsePointer=false){
 if(choice==='1')return {lite:true,reason:'explicit'};
 if(choice==='0')return {lite:false,reason:'explicit'};
 const downlink=connection?.downlink;
 const weak=!!connection?.saveData||['slow-2g','2g','3g'].includes(connection?.effectiveType)
  ||(coarsePointer&&Number.isFinite(downlink)&&downlink>0&&downlink<5);
 return {lite:weak,reason:weak?'network':'default'};
}
