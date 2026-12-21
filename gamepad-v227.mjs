// W3C standard mapping: left X, LT/L2 (6), RT/R2 (7).
// No device fingerprint, library, persisted controller ID, or runtime dependency.
const ZERO=Object.freeze({steer:0,throttle:0,brake:0});
const num=value=>Number.isFinite(value)?value:0;
const clamp=(value,min,max)=>Math.max(min,Math.min(max,num(value)));
const gate=(value,deadzone)=>Math.abs(value)<=deadzone?0:value;
const button=(pad,index)=>{
 const b=pad?.buttons?.[index];
 return clamp(typeof b==='number'?b:(Number.isFinite(b?.value)?b.value:Number(b?.pressed??false)),0,1);
};
export function rawGamepadInput(pad){
 if(!pad||pad.connected===false||pad.mapping!=='standard'||(pad.axes?.length??0)<1||(pad.buttons?.length??0)<8)return null;
 return {steer:clamp(pad.axes[0],-1,1),throttle:button(pad,7),brake:button(pad,6)};
}
// Steering-only response to the raw horizontal thumbstick. Preserve the original
// physical 8% resting zone; remap its edge to zero rather than jumping to 8%.
// No temporal filtering here: lock-to-lock and reversal have no added delay.
export function steeringFromStick(axis){
 const v=clamp(axis,-1,1), mag=Math.abs(v);
 if(mag<=.08)return 0;
 const t=(mag-.08)/.92;
 return Math.sign(v)*t*(.65+.35*t*t);
}
export function standardGamepadInput(pad){
 const raw=rawGamepadInput(pad);
 if(!raw)return null;
 const dpad=Number(button(pad,15)>.5)-Number(button(pad,14)>.5);
 // D-pad remains digital; L2/R2 retain their original direct analog response.
 return {steer:dpad||steeringFromStick(raw.steer),throttle:gate(raw.throttle,.02),brake:gate(raw.brake,.02)};
}
const active=x=>!!(x.steer||x.throttle||x.brake);
export function mergeDrivingInputs(local,pad,{steering=false,pedals=false}={}){
 const steer=steering?local.steer:(pad?.steer??0);
 const brake=pedals?local.brake:(pad?.brake??0);
 const throttle=pedals?local.throttle:(pad?.throttle??0);
 return {steer,throttle,brake};
}
export function createGamepad({getPads=()=>navigator.getGamepads(),onStatus=()=>{}}={}){
 let selected=null,armed=false,wasEnabled=false,lastStatus='',lastRaw=ZERO;
 function status(next){
  if(next!==lastStatus){lastStatus=next;onStatus(next);}
 }
 function suspend(){
  armed=false;wasEnabled=false;
 }
 function poll(enabled=false){
  let raw;
  try{raw=Array.from(getPads?.()??[]).filter(pad=>pad&&pad.connected!==false);}
  catch{selected=null;lastRaw=ZERO;suspend();status('offline');return ZERO;}
  const candidates=raw.map((pad,i)=>({index:Number.isInteger(pad.index)?pad.index:i,
   input:standardGamepadInput(pad),raw:rawGamepadInput(pad)})).filter(x=>x.input);
  if(!candidates.length){
   selected=null;lastRaw=ZERO;suspend();status(raw.length?'unmapped':'offline');return ZERO;
  }
  let candidate=candidates.find(x=>x.index===selected);
  if(!candidate)candidate=candidates.find(x=>active(x.input))??candidates[0];
  else if(!active(candidate.input)){
   // A second pad can take over only if the selected one is idle.
   const contender=candidates.find(x=>x.index!==selected&&active(x.input));
   if(contender)candidate=contender;
  }
  lastRaw=candidate.raw;
  if(selected!==candidate.index){selected=candidate.index;armed=false;}
  if(!enabled){suspend();status('connected');return ZERO;}
  if(!wasEnabled){armed=false;wasEnabled=true;}
  if(!armed){
   if(active(candidate.input)){status('center');return ZERO;}
   armed=true;
  }
  status('connected');return candidate.input;
 }
 return {poll,suspend,reading:()=>({raw:lastRaw,status:lastStatus})};
}
