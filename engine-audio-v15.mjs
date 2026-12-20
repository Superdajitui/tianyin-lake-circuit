// Procedural V6-inspired blend. Web Audio nodes are created only on a driver's
// gesture. There are no third-party audio clips, downloads, or autoplay.
const ceilKmh=[55,82,111,144,177,210,241,275];
const phaseClamp=(x,max=1)=>Math.max(0,Math.min(max,x));
const approach=(a,b,dt,k)=>a+(b-a)*(1-Math.exp(-k*dt));
export function engineTone(){
 let gear=0,rpm=1330,load=0,cut=0,priorGas=0;
 const value={rpm,load,gear:1,cut:0};
 function reset(){gear=0;rpm=1330;load=0;cut=0;priorGas=0;}
 function tune(speed,gas,brake,dt){
  const kmh=Math.abs(speed)*3.6;
  dt=phaseClamp(dt,.25);
  const before=gear;
  while(gear<7&&kmh>ceilKmh[gear]*.94)gear++;
  while(gear>0&&kmh<ceilKmh[gear-1]*.74)gear--;
  if(gear!==before)cut=Math.max(cut,.105);
  if(priorGas>.65&&gas<.10&&rpm>6800)cut=Math.max(cut,.083);
  const clutch=phaseClamp(1-kmh/33);
  const coupled=11500*kmh/ceilKmh[gear];
  const target=speed<-.15?1350+kmh*(100+125*brake):phaseClamp(Math.max(1330,1330+clutch*gas*3740,coupled)+gas*170,12050);
  rpm=approach(rpm,target,dt,gear!==before||cut>.03?25:13);
  const onLoad=speed<-.12?.32*brake:gas*(1-.84*brake);
  load=approach(load,phaseClamp(onLoad),dt,16);
  const decay=Math.exp(-24*dt);
  value.cut=Math.min(.18,cut*1.3);cut*=decay;
  value.rpm=rpm;value.load=load;value.gear=gear+1;priorGas=gas;
  return value;
 }
 return {tune,reset};
}
const storageKey='tianyin.v15.engine-sound';
export function raceAudio(button){
 let engine=null,driving=false,muted=false,suspendTimer,silent=false;
 try{muted=localStorage.getItem(storageKey)==='off';}catch{}
 const tone=engineTone();
 function setLabel(){
  button.textContent=muted?'静音':'引擎声';
  button.setAttribute('aria-pressed',String(!muted));button.dataset.active=String(!muted);
 }
 function createAudio(){
  const C=window.AudioContext??window.webkitAudioContext;
  if(!C)throw Error('Web Audio unavailable');
  const ac=new C({latencyHint:'interactive'});
  const master=ac.createGain();master.gain.value=0;
  const limit=ac.createDynamicsCompressor();limit.threshold.value=-16;limit.knee.value=13;limit.ratio.value=6;master.connect(limit).connect(ac.destination);
  const pipe=ac.createBiquadFilter();pipe.type='lowpass';pipe.frequency.value=970;pipe.Q.value=.55;pipe.connect(master);
  const ig=ac.createGain();ig.connect(pipe);ig.gain.value=.17;
  const sub=ac.createOscillator();sub.type='triangle';sub.frequency.value=48;sub.connect(ig);sub.start();
  const pulse=ac.createOscillator();pulse.frequency.value=69;
  const real=new Float32Array(12);const imag=new Float32Array([0,.88,.56,.31,.28,.17,.10,.12,.05,.045,.036,.031]);
  const wave=ac.createPeriodicWave(real,imag);pulse.setPeriodicWave(wave);
  const pipeMix=ac.createGain();pipeMix.gain.value=.40;pulse.connect(pipeMix).connect(pipe);pulse.start();
  const wind=ac.createBufferSource(), hiss=ac.createBuffer(1,ac.sampleRate*2,ac.sampleRate);
  const samples=hiss.getChannelData(0);let seed=715827,fold=0;
  for(let i=0;i<samples.length;i++){
   seed=(Math.imul(seed,1664525)+1013904223)>>>0;fold=.74*fold+.26*(seed/2147483648-1);samples[i]=fold;
  }
  wind.buffer=hiss;wind.loop=true;
  const exhaust=ac.createBiquadFilter();exhaust.type='bandpass';exhaust.Q.value=.58;exhaust.frequency.value=360;
  const rumble=ac.createGain();rumble.gain.value=.045;wind.connect(exhaust).connect(rumble).connect(master);wind.start();
  const compressorWhine=ac.createOscillator();compressorWhine.type='sine';compressorWhine.frequency.value=520;
  const whine=ac.createGain();whine.gain.value=0;compressorWhine.connect(whine).connect(master);compressorWhine.start();
  return {ac,master,pipe,ig,sub,pulse,pipeMix,exhaust,rumble,compressorWhine,whine};
 }
 function arm(){
  if(!driving||muted||document.hidden||silent)return;
  clearTimeout(suspendTimer);
  try{
   if(!engine)engine=createAudio();
   if(engine.ac.state!=='running')void engine.ac.resume().catch(()=>{});
   engine.master.gain.setTargetAtTime(.22,engine.ac.currentTime,.047);
  }catch{silent=true;button.hidden=true;}
 }
 function hush(){
  if(!engine)return;
  engine.master.gain.setTargetAtTime(0,engine.ac.currentTime,.020);
  clearTimeout(suspendTimer);
  suspendTimer=setTimeout(()=>{if(engine&&(!driving||muted||document.hidden))void engine.ac.suspend().catch(()=>{});},145);
 }
 setLabel();
 return {
  enter(){driving=true;tone.reset();arm();},
  leave(){driving=false;hush();},
  hidden(){hush();},
  visible(){if(driving)arm();},
  toggle(){
   muted=!muted;setLabel();
   try{localStorage.setItem(storageKey,muted?'off':'on');}catch{}
   if(muted)hush();else arm();
  },
  update(speed,gas,brake,dt){
   const e=tone.tune(speed,gas,brake,dt);
   if(!engine||muted||!driving||document.hidden||engine.ac.state!=='running')return e;
   const t=engine.ac.currentTime,f=e.rpm/20;
   const set=(p,v,tau=.034)=>p.setTargetAtTime(v,t,tau);
   set(engine.pulse.frequency,f);
   set(engine.sub.frequency,Math.max(27,f*.69));
   set(engine.pipe.frequency,350+e.rpm*.116+e.load*1250);
   set(engine.pipeMix.gain,(.26+.30*e.load)*(e.cut>.080?.39:1));
   set(engine.ig.gain,.12+.19*e.load);
   set(engine.exhaust.frequency,270+e.rpm*.052);
   set(engine.rumble.gain,.060+e.load*.078+e.cut*1.55);
   set(engine.compressorWhine.frequency,285+e.rpm*.078);
   set(engine.whine.gain,e.load*phaseClamp((e.rpm-3500)/7500)*.034);
   return e;
  }
 };
}
