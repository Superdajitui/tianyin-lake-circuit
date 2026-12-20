// Splits are measured at the three actual timing lines, independently of the HUD.
export function classifySector(seconds, personal, record){
 const better=(reference)=>reference==null||Math.round(seconds*1000)<Math.round(reference*1000);
 return better(record)?'purple':better(personal)?'green':'yellow';
}
export function createSectorTiming(length, marks, prior=[], onRecords=()=>{}){
 if(length<=0||marks.length!==2||marks[0]<=0||marks[1]<=marks[0]||marks[1]>=length)throw Error('Invalid sector lines');
 const valid=x=>Number.isFinite(x)&&x>0&&x<86400;
 const records=[0,1,2].map(i=>valid(prior[i])?prior[i]:null), personal=[null,null,null];
 const state={active:0,splits:[null,null,null],last:null,completed:0,best:null,lastLap:null};
 let gates=[],armed=true;
 let lineElapsed=0;
 const reset=()=>{
  gates=[];armed=true;lineElapsed=0;personal.fill(null);
  Object.assign(state,{active:0,splits:[null,null,null],last:null,completed:0,best:null,lastLap:null});
 };
 const stamp=(i,crossing)=>{
  const seconds=crossing-lineElapsed-(gates.at(-1)?.cum??0);
  if(!valid(seconds))return false;
  gates.push({seconds,cum:crossing-lineElapsed,color:classifySector(seconds,personal[i],records[i])});
  state.splits=gates.concat([null,null,null]).slice(0,3);
  return true;
 };
 function advance(from,to,delta,timeBefore,dt){
  if(Math.abs(delta)<1e-9)return;
  if(delta<0){
   if(from<length*.25&&to>length*.75){gates=[];armed=false;state.splits=[null,null,null];}
   else if(armed){
    while(gates.length&&gates.length<=2&&from>=marks[gates.length-1]&&to<marks[gates.length-1])gates.pop();
    state.splits=gates.concat([null,null,null]).slice(0,3);
   }
   state.active=armed?gates.length:0;
   return;
  }
  const adjusted=from+delta;
  const timeAt=line=>timeBefore+Math.max(0,Math.min(1,(line-from)/delta))*dt;
  for(let i=0;i<2;i++){
   if(armed&&i===gates.length&&from<marks[i]&&adjusted>=marks[i])stamp(i,timeAt(marks[i]));
  }
  if(adjusted>=length-1e-8&&to<length*.25){
   const t=timeAt(length);
   if(armed&&gates.length===2&&stamp(2,t)){
    state.last=gates.slice();state.completed++;
    state.lastLap=t-lineElapsed;state.best=Math.min(state.best??Infinity,state.lastLap);
    let update=false;
    for(let i=0;i<3;i++){
     const {seconds}=gates[i];personal[i]=Math.min(personal[i]??Infinity,seconds);
     if(records[i]==null||seconds<records[i]){records[i]=seconds;update=true;}
    }
    if(update)try{onRecords([...records]);}catch{}
   }
   armed=true;gates=[];lineElapsed=t;
  }
  state.active=armed?gates.length:0;
 }
 return {state,reset,advance,clock:session=>Math.max(0,session-lineElapsed)};
}
