// Original procedural motor, inspired by the 2026 1.6L turbo-hybrid V6.
// No sound recordings or remote assets. The mechanical sound follows virtual RPM,
// load, coast, and shift events, not a pitch-shifted recording.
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

// Twin-bank fire texture expressed as harmonics of half firing frequency.
// The second harmonic (three pulses per revolution on a four-stroke V6)
// dominates; fractional orders give the banks a little unequal color.
export function makeEngineVoice(ac){
  const master=ac.createGain();master.gain.value=0;
  const limiter=ac.createDynamicsCompressor();
  limiter.threshold.value=-15;limiter.knee.value=12;limiter.ratio.value=5;
  limiter.attack.value=.006;limiter.release.value=.14;
  master.connect(limiter).connect(ac.destination);
  const shelf=ac.createBiquadFilter();shelf.type='highshelf';shelf.frequency.value=930;shelf.gain.value=-4.5;
  const pipe=ac.createBiquadFilter();pipe.type='lowpass';pipe.Q.value=.44;
  pipe.connect(shelf).connect(master);

  function osc(freq,mix,real,imag){
    const source=ac.createOscillator(), level=ac.createGain();
    source.frequency.value=freq;level.gain.value=mix;
    source.setPeriodicWave(ac.createPeriodicWave(new Float32Array(real),new Float32Array(imag)));
    source.connect(level).connect(pipe);source.start();
    return {source,level};
  }
  const fire=osc(33.25,.25,[0,.13,0,-.11,.08,0,-.038,.028,0,.013,0], [0,.14,.84,.16,.39,.073,.13,.045,.064,.012,.025]);
  const casing=osc(45,.22,[0,0,.04,0,0],[0,.92,.34,.10,.025]);

  const src=ac.createBufferSource(), hiss=ac.createBuffer(1,ac.sampleRate*3,ac.sampleRate);
  const s=hiss.getChannelData(0);
  let seed=715827,fold=0;
  for(let i=0;i<s.length;i++){
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;
    const white=seed/2147483648-1;
    fold=.83*fold+.17*white;
    s[i]=fold*.80+white*.20;
  }
  // Crossfade the tail into the head to avoid a tick at the noise buffer seam.
  const n=Math.round(ac.sampleRate*.024);
  for(let i=0;i<n;i++){const t=(i+1)/n;s[s.length-n+i]=s[s.length-n+i]*(1-t)+s[i]*t;}
  src.buffer=hiss;src.loop=true;src.loopStart=n/ac.sampleRate;
  const breath=ac.createBiquadFilter();breath.type='bandpass';breath.Q.value=.58;
  const rasp=ac.createGain();rasp.gain.value=.06;src.connect(breath).connect(rasp).connect(master);
  const spool=ac.createBiquadFilter();spool.type='bandpass';spool.Q.value=1.15;
  const boost=ac.createGain();boost.gain.value=0;src.connect(spool).connect(boost).connect(shelf);
  src.start();
  return {ac,master,pipe,shelf,fire,casing,breath,rasp,spool,boost};
}
export function setEngineVoice(engine,e,t=engine.ac.currentTime){
  const set=(p,v,tau=.040)=>p.setTargetAtTime(v,t,tau);
  const f=e.rpm/20, throttle=e.load, loaded=throttle**.76;
  const high=phaseClamp((e.rpm-4300)/7400), cutting=phaseClamp(e.cut/.134);
  set(engine.fire.source.frequency,f*.5,.024);
  set(engine.casing.source.frequency,Math.max(29,e.rpm/30),.042);
  set(engine.pipe.frequency,420+high*570+loaded*460);
  set(engine.shelf.gain,-4.5-high*2.0);
  set(engine.fire.level.gain,(.21+.26*loaded)*(1-.60*cutting),.022);
  set(engine.casing.level.gain,(.16+.12*loaded)*(1-.27*cutting));
  set(engine.breath.frequency,185+high*310+loaded*95);
  set(engine.rasp.gain,.072+loaded*.135+cutting*.052,.046);
  set(engine.spool.frequency,470+high*680);
  set(engine.boost.gain,high*loaded*.071,.120);
}

const storageKey='tianyin.v15.engine-sound';
export function raceAudio(button){
 let engine=null,driving=false,paused=false,muted=false,suspendTimer,silent=false;
 try{muted=localStorage.getItem(storageKey)==='off';}catch{}
 const tone=engineTone();
 function setLabel(){
  button.textContent=muted?'静音':'引擎声';
  button.setAttribute('aria-pressed',String(!muted));button.dataset.active=String(!muted);
 }
 function createAudio(){
  const C=window.AudioContext??window.webkitAudioContext;
  if(!C)throw Error('Web Audio unavailable');
  return makeEngineVoice(new C({latencyHint:'interactive'}));
 }
 function arm(){
  if(!driving||paused||muted||document.hidden||silent)return;
  clearTimeout(suspendTimer);
  try{
   if(!engine)engine=createAudio();
   if(engine.ac.state!=='running')void engine.ac.resume().catch(()=>{});
   engine.master.gain.setTargetAtTime(.23,engine.ac.currentTime,.047);
  }catch{silent=true;button.hidden=true;}
 }
 function hush(){
  if(!engine)return;
  engine.master.gain.setTargetAtTime(0,engine.ac.currentTime,.020);
  clearTimeout(suspendTimer);
  suspendTimer=setTimeout(()=>{if(engine&&(!driving||paused||muted||document.hidden))void engine.ac.suspend().catch(()=>{});},145);
 }
 setLabel();
 return {
  enter(){driving=true;paused=false;tone.reset();arm();},
  leave(){driving=false;paused=false;hush();},
  setPaused(value){
   if(paused===!!value)return;
   paused=!!value;
   if(paused)hush();else arm();
  },
  hidden(){hush();},
  visible(){if(driving)arm();},
  toggle(){
   muted=!muted;setLabel();
   try{localStorage.setItem(storageKey,muted?'off':'on');}catch{}
   if(muted)hush();else arm();
  },
  update(speed,gas,brake,dt){
   const e=tone.tune(speed,gas,brake,dt);
   if(!engine||muted||!driving||paused||document.hidden||engine.ac.state!=='running')return e;
   setEngineVoice(engine,e);
   return e;
  }
 };
}
