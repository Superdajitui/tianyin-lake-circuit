// UI/render stalls are not equivalent to slower cars. This runs the race at
// wall-clock speed at ordinary frame rates, and treats tab suspensions as pause.
export const raceFrameSeconds=(now,prev)=>{
 if(!Number.isFinite(now)||!Number.isFinite(prev)||!prev)return 0;
 const t=(now-prev)/1000;
 return t>0&&t<=.25?t:0;
};
export const SPEEDOMETER_MAX=36.5;
export function followCamera(speed,portrait,hood,reduced){
 const speedRatio=Math.max(0,Math.min(1,Math.abs(speed)/SPEEDOMETER_MAX));
 if(hood)return {gap:0,height:.74,lead:16+12*speedRatio,fov:64+(reduced?0:9*speedRatio)};
 return {gap:(portrait?5.5:4.7)+speedRatio*.48,height:(portrait?2.07:1.82)+speedRatio*.22,lead:8+10*speedRatio,fov:61+(reduced?0:10*speedRatio)};
}
