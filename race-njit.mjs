import {touchDrive,driveInput} from './joysticks-v18.mjs?v=18';
import {createGamepad,mergeDrivingInputs} from './gamepad-v227.mjs';
import {createPadPauseEdges} from './race-pause-v2210.mjs';
import {raceAudio} from './engine-audio-v2210.mjs';
import {paintPapaya} from './livery-papaya-v15.mjs?v=15';
import {createDrive} from './drive.mjs?v=19';
import {raceFrameSeconds,SPEEDOMETER_MAX,followCamera} from './drive-timing-v15.mjs?v=15';
const $=id=>document.getElementById(id);
const C=['#ff8171','#ffd680','#6ce2ee'];
const KM=3.6;
const reduceMotion=matchMedia('(prefers-reduced-motion: reduce)');
import {loadCar} from './campus-model-v25.mjs';
import {createBodyCollision} from './body-collision-v214.mjs';
import {downloadJSON} from './boot-transport-v214.mjs';
import {StageFailure,requireStages} from './boot-stages-v214.mjs';
import {buildStreet} from './street-njit.mjs?r=38';

export async function assembleRace(world,course,progress){
 const {T,loader,scene,camera}=world;
 const {elevation,track,rings}=course;
 const assets=await requireStages({
  '赛车模型':()=>loadCar(loader),
  '车身轮廓':()=>downloadJSON(new URL('./assets/track-v14/car-footprint.json',import.meta.url))
 },progress,{idleMs:60000,hardMs:300000},'赛车');
 const bodyWalls=createBodyCollision({rings},assets['车身轮廓']);
 const recordsKey='njit.35.street-circuit.local-sector-records';
 const drive=createDrive(track,{bodyWalls,elevation,sectorRecords:readRecords(),onSectorRecords:saveRecords});
 const racing=buildStreet(T,course);
 world.environment.attachRace(racing);
 const ride=new T.Group();racing.add(ride);
 const shadow=new T.Mesh(new T.PlaneGeometry(2.7,3.55,4,4),new T.ShaderMaterial({
   transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1,
   vertexShader:`varying vec2 contactUV;
    #include <common>
    #include <logdepthbuf_pars_vertex>
    void main(){
     contactUV=uv;
     gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);
     #include <logdepthbuf_vertex>
    }`,
   fragmentShader:`varying vec2 contactUV;
    #include <logdepthbuf_pars_fragment>
    void main(){
     #include <logdepthbuf_fragment>
     vec2 p=(contactUV-.5)*2.;
     float a=.66*(1.-smoothstep(.47,1.,length(p)));
     vec2 tyre=abs(abs(p)-vec2(.477,.466));
     a=max(a,.69*(1.-smoothstep(.04,.19,length(tyre))));
     gl_FragColor=vec4(.035,.045,.055,a);
    }`
 }));
 shadow.rotation.x=-Math.PI/2;shadow.position.y=.022;ride.add(shadow);
 const wheelKeys=['FL','FR','RL','RR'];
 const axisX=new T.Vector3(1,0,0),axisY=new T.Vector3(0,1,0),deltaWheel=new T.Quaternion();
 const car=assets['赛车模型'];
 const formulaWheels=wheelKeys.map((key,id)=>{
  const pivot=car.getObjectByName('Wheel_'+key),spin=car.getObjectByName('Spin_'+key);
  if(!pivot||!spin)throw new StageFailure('赛车轮组匹配');
  return {pivot,spin,steer:id<2,baseSteer:pivot.quaternion.clone(),baseSpin:spin.quaternion.clone()};
 });
 const bounds=new T.Box3().setFromObject(car), size=bounds.getSize(new T.Vector3());
 if(size.x<1.15||size.x>1.85||size.z<1.8||size.z>2.8||bounds.min.y<-.13||bounds.max.y>1.3)throw new StageFailure('赛车外形匹配');
 paintPapaya(car);ride.add(car);document.body.dataset.livery='papaya';
 let wheelAngle=0,jump=true,speedFov=62;
 const head=new T.Vector3(),eye=new T.Vector3(),target=new T.Vector3(),desire=new T.Vector3();
 const {renderer}=world;
 // Compile only this layer before enabling the start button.
 await requireStages({'赛道首帧':async()=>{
   if(renderer.compileAsync)await renderer.compileAsync(racing,camera,scene);
   else renderer.compile(racing,camera,scene);
   return true;
 }},undefined,45000,'赛道');
 racing.visible=false;scene.add(racing);
 let live=false,mode='chase',noticeUntil=0,time=0,anim=0;
const keys=new Set();
const parts=[...document.querySelectorAll('[data-sector]')];
const notice=$('notice');
let racePaused=false,raceTone=null;
const touchControls=document.querySelector('.touch');
const sticks=touchDrive(touchControls,()=>live&&!racePaused);
const racePause=$('race-pause'),racePausedStatus=$('race-paused-status');
const padPauseEdges=createPadPauseEdges();
let padSnapshot=[];
function setRacePaused(next,{quiet=false}={}){
 next=!!next;
 if(next&&(!live||padDialog.open)||next===racePaused)return false;
 racePaused=next;document.body.dataset.racePaused=String(next);
 racePause.textContent=next?'继续':'暂停';
 racePause.setAttribute('aria-pressed',String(next));
 racePausedStatus.hidden=!next;touchControls.inert=next;
 clear();time=0;notice.hidden=true;noticeUntil=0;
 if(!quiet)engineAudio.setPaused(next);
 return true;
}
function togglingRacePause(){
 if(!live||padDialog.open)return false;
 setRaceOptions(false,!raceOptions.hidden&&raceOptions.contains(document.activeElement));
 return setRacePaused(!racePaused);
}
racePause.addEventListener('click',togglingRacePause);
const raceActions=$('race-actions'),raceOptions=$('race-options'),raceMore=$('race-more');
function setRaceOptions(open,returnFocus=false){
 if(open&&!live)return;
 raceOptions.hidden=!open;if(open)notice.hidden=true;raceMore.setAttribute('aria-expanded',String(open));
 // A disclosure retains native tab order; Escape returns to its trigger.
 if(open||returnFocus)raceMore.focus({preventScroll:true});
}
raceMore.addEventListener('click',()=>setRaceOptions(raceOptions.hidden));
document.addEventListener('pointerdown',e=>{
 if(!raceOptions.hidden&&!raceActions.contains(e.target))setRaceOptions(false);
},true);

const engineAudio=raceAudio($('engine-sound'));
const padLabel=$('gamepad-status'), padOpen=$('gamepad-open'), padDialog=$('gamepad-check');
const controller=createGamepad({getPads:()=>padSnapshot,onStatus(status){
 padLabel.hidden=status==='offline';padOpen.hidden=status==='offline'&& !padDialog.open;
 padLabel.dataset.state=status;
 if(status!=='offline')padLabel.textContent=status==='unmapped'?'手柄未映射':status==='center'?'手柄 · 请回中':'手柄已连接';
}});
addEventListener('gamepaddisconnected',event=>{padPauseEdges.disconnect(event.gamepad?.index);controller.suspend();});
const padRows=[...padDialog.querySelectorAll('[data-pad-channel]')].map(row=>({
 key:row.dataset.padChannel,raw:row.querySelector('[data-pad-raw]'),out:row.querySelector('[data-pad-out]')
}));
const percent=n=>((n||0)*100).toFixed(1)+'%';
const showText=(node,value)=>{if(node.textContent!==value)node.textContent=value;};
function refreshPadPanel(input){
 const {raw,status}=controller.reading();
 showText($('gamepad-message'),({
   connected:'已检测到标准手柄 · 赛车暂停',
   center:'松开摇杆和扳机，回到中位后开始检测。',
   unmapped:'浏览器检测到手柄，但没有提供标准布局。可尝试系统的兼容手柄模式。',
   offline:'未检测到手柄。连接后回到此页，按一下手柄任意键。'
 })[status]??'等待手柄…');
 for(const row of padRows){
  showText(row.raw,percent(raw[row.key]));
  showText(row.out,percent(input[row.key]));
 }
}
padOpen.addEventListener('click',()=>{
 if(!live||padDialog.open)return;
 clear();if(typeof padDialog.showModal==='function')padDialog.showModal();else padDialog.setAttribute('open','');
 refreshPadPanel({steer:0,throttle:0,brake:0});
});
$('gamepad-close').addEventListener('click',()=>{
 if(typeof padDialog.close==='function')padDialog.close();else{padDialog.removeAttribute('open');clear();}
});
padDialog.addEventListener('close',()=>{clear();time=0;padOpen.hidden=controller.reading().status==='offline';});


$('engine-sound').addEventListener('click',()=>engineAudio.toggle());
function say(s,until=2.2){notice.textContent=s;notice.hidden=false;noticeUntil=performance.now()+until*1000}
const keyMap={ArrowUp:'gas',KeyW:'gas',ArrowDown:'brake',KeyS:'brake',ArrowLeft:'left',KeyA:'left',ArrowRight:'right',KeyD:'right'};
addEventListener('keydown',e=>{
  if(e.metaKey||e.ctrlKey||e.altKey||padDialog.open)return;
  if(e.key==='Escape'&&!raceOptions.hidden){setRaceOptions(false,true);e.preventDefault();return;}
  if(!live)return;
  if(e.code==='KeyP'||e.key==='Escape'){
   if(!e.repeat)togglingRacePause();
   e.preventDefault();return;
  }
  if(keyMap[e.code]){
   const action=keyMap[e.code];e.preventDefault();
   // Clearing controls at pause/blur must not rearm a keyboard key that
   // remains physically held and keeps sending browser autorepeat events.
   if(!racePaused&&(!e.repeat||keys.has(action)))keys.add(action);
  }
  if(e.repeat)return;
  if(e.code==='KeyR'){reset();e.preventDefault();}
  if(e.code==='KeyC')selectMode(mode==='chase'?'hood':'chase');
});
addEventListener('keyup',e=>{if(keyMap[e.code])keys.delete(keyMap[e.code])});
function clear(){keys.clear();sticks.reset();controller.suspend();}
addEventListener('blur',()=>{clear();padPauseEdges.clear();});
document.addEventListener('visibilitychange',()=>{if(document.hidden){clear();padPauseEdges.clear();time=0;engineAudio.hidden();}else if(live&&!racePaused){engineAudio.visible();}});
// Touch taps on HUD controls should also work directly after a swipe or a joystick hold.
// Some mobile browsers omit the synthesized click in that sequence.
const hud=$('app'), pendingTaps=new Map();
let manualTap=null;
const landscapeViewport=matchMedia('(orientation: landscape)');
const touchViewport=matchMedia('(any-pointer: coarse)');
const visual=window.visualViewport;
let measuredRaceRect='', measuredLayout='';
function syncRaceViewport(){
 const touchLandscape=landscapeViewport.matches&&(touchViewport.matches||navigator.maxTouchPoints>0);
 document.body.toggleAttribute('data-touch-landscape',touchLandscape);
 if(!touchLandscape){measuredRaceRect='';measuredLayout='';return;}
 // URL/tool bars can obscure part of the layout viewport. A stale fixed pixel
 // width may momentarily make the browser zoom itself during a window resize.
 // The document element's client bounds don't expand with that overflow.
 const layoutW=document.documentElement.clientWidth||innerWidth;
 const layoutH=document.documentElement.clientHeight||innerHeight;
 const layout=layoutW+':'+layoutH, resized=layout!==measuredLayout;
 measuredLayout=layout;
 const zoomed=visual&&Math.abs((visual.scale||1)-1)>.05;
 if(zoomed&&!resized&&measuredRaceRect)return; // intentional pinch is not a new layout
 const viewport=zoomed?null:visual;
 const x=Math.max(0,Math.round(viewport?.offsetLeft||0)),y=Math.max(0,Math.round(viewport?.offsetTop||0));
 const box=[
  Math.floor(Math.min(viewport?.width||layoutW,layoutW-x)),
  Math.floor(Math.min(viewport?.height||layoutH,layoutH-y)),x,y,
 ];
 if(box[0]<120||box[1]<90)return;
 const sample=box.join(':');
 if(sample===measuredRaceRect)return;
 if(measuredRaceRect&&live){
  // Chrome can resize its bars without delivering a pointercancel. A held
  // thumb may safely begin a new drag after the rail has moved.
  sticks.reset();pendingTaps.clear();manualTap=null;
 }
 measuredRaceRect=sample;
 for(const [i,key] of ['w','h','x','y'].entries())hud.style.setProperty('--race-v'+key,box[i]+'px');
}
syncRaceViewport();
// Some mobile WebViews deliver the visual resize before window resize.
visual?.addEventListener?.('resize',syncDriveOrientation,{passive:true});
visual?.addEventListener?.('scroll',syncDriveOrientation,{passive:true});
// Record the input method before a touch button's synthetic click requests
// focus. Real Tab/keyboard interaction retains its visible focus indicator.
raceActions.addEventListener('pointerdown',e=>{raceActions.dataset.input=e.pointerType||'pointer';},true);
document.addEventListener('keydown',()=>{raceActions.dataset.input='keyboard';},true);
let driveLandscape=landscapeViewport.matches;
document.body.dataset.orientation=driveLandscape?'landscape':'portrait';
function syncDriveOrientation(){
 syncRaceViewport();
 const landscape=landscapeViewport.matches;
 if(landscape===driveLandscape)return;
 driveLandscape=landscape;
 document.body.dataset.orientation=landscape?'landscape':'portrait';
 if(!touchViewport.matches&&!(navigator.maxTouchPoints>0))return;
 pendingTaps.clear();manualTap=null;
 if(live)clear();
 jump=true;
}
if(landscapeViewport.addEventListener)landscapeViewport.addEventListener('change',syncDriveOrientation);
else landscapeViewport.addListener?.(syncDriveOrientation);
// Resize covers viewport-first browsers and WebViews where a native screen
// rotation event is missing, while the comparison above de-duplicates both.
addEventListener('resize',syncDriveOrientation,{passive:true});
addEventListener('orientationchange',syncDriveOrientation,{passive:true});
const hudButton=target=>live&&target?.closest?.('button');
hud.addEventListener('pointerdown',e=>{
 const button=hudButton(e.target);
 if(e.pointerType==='mouse'||!button||button.disabled)return;
 pendingTaps.set(e.pointerId,{button,x:e.clientX,y:e.clientY});
});
hud.addEventListener('pointerup',e=>{
 const tap=pendingTaps.get(e.pointerId);pendingTaps.delete(e.pointerId);
 if(!tap||Math.hypot(e.clientX-tap.x,e.clientY-tap.y)>11||hudButton(document.elementFromPoint(e.clientX,e.clientY))!==tap.button)return;
 manualTap={x:e.clientX,y:e.clientY,time:performance.now()};
 tap.button.click();
});
hud.addEventListener('pointermove',e=>{
 const tap=pendingTaps.get(e.pointerId);
 if(tap&&Math.hypot(e.clientX-tap.x,e.clientY-tap.y)>11)pendingTaps.delete(e.pointerId);
});
hud.addEventListener('pointercancel',e=>pendingTaps.delete(e.pointerId));
addEventListener('blur',()=>pendingTaps.clear());
hud.addEventListener('click',e=>{
 // On a view switch the compatibility click can land on a *different*
 // button now occupying the coordinates of the original one.
 if(!manualTap||!e.isTrusted||!e.detail||performance.now()-manualTap.time>=500||e.pointerType==='mouse'&&!e.sourceCapabilities?.firesTouchEvents)return;
 if(Math.hypot(e.clientX-manualTap.x,e.clientY-manualTap.y)<14){e.preventDefault();e.stopImmediatePropagation();}
},true);
const fmt=s=>{if(s==null)return '—';s=Math.max(0,Math.floor(s*1000+1e-5));return String(Math.floor(s/60000))+':'+String(Math.floor(s/1000)%60).padStart(2,'0')+'.'+String(s%1000).padStart(3,'0')};
function selectMode(m){
 mode=m;document.body.dataset.mode=m;
 for(const b of document.querySelectorAll('.mode'))b.setAttribute('aria-pressed',String(b.dataset.mode===m));
 jump=true;
}
for(const b of document.querySelectorAll('.mode'))b.addEventListener('click',()=>{selectMode(b.dataset.mode);setRaceOptions(false,true);});
function reset(){if(!drive)return;clear();drive.reset();selectMode('chase');say('已回到起终点',1.1)}
$('reset').addEventListener('click',()=>{setRaceOptions(false);reset();});
$('landscape-reset').addEventListener('click',()=>{setRaceOptions(false,true);reset();});

const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const mvec=document.createElement('canvas');mvec.width=366;mvec.height=246;
let mapRange;
function mapPrepare(){
 const actualLength=track.points.reduce((sum,p,i,a)=>sum+Math.hypot(p[0]-a[(i+1)%a.length][0],p[2]-a[(i+1)%a.length][2]),0);
 $('course-length').textContent=(actualLength/1000).toFixed(2)+' KM';
 document.body.dataset.courseLengthM=actualLength.toFixed(2);
 const p=track.points, c=mvec.getContext('2d'), allX=p.map(x=>x[0]), allZ=p.map(x=>x[2]);
 const lowX=Math.min(...allX),hiX=Math.max(...allX),lowZ=Math.min(...allZ),hiZ=Math.max(...allZ);
 const sc=Math.min((mvec.width-30)/(hiX-lowX),(mvec.height-27)/(hiZ-lowZ));
 const f=(x,z)=>[mvec.width/2+(x-(lowX+hiX)/2)*sc,mvec.height/2+(z-(lowZ+hiZ)/2)*sc];mapRange=f;
 for(let s=0;s<3;s++){
  const a=track.sectors[s],b=track.sectors[s+1]??p.length;
  c.beginPath();
  for(let j=a;j<=b;j++){const u=p[j%p.length],[x,z]=f(u[0],u[2]);j===a?c.moveTo(x,z):c.lineTo(x,z)}
  c.strokeStyle=C[s];c.lineWidth=5;c.lineJoin='round';c.lineCap='round';c.stroke();
 }
 const [i,j]=f(p[0][0],p[0][2]);c.fillStyle='#eef3dc';c.fillRect(i-3,j-3,6,6);
}
function miniUpdate(s){
 const c=$('mini').getContext('2d');if(!mapRange)return;
 c.clearRect(0,0,mvec.width,mvec.height);c.drawImage(mvec,0,0);
 const [x,y]=mapRange(s.x,s.z);c.beginPath();c.arc(x,y,8,0,Math.PI*2);c.fillStyle='#e5ffb8';c.fill();c.strokeStyle='#06131d';c.lineWidth=1.5;c.stroke();
}
function readRecords(){try{return JSON.parse(localStorage.getItem(recordsKey))??[];}catch{return [];}}
function saveRecords(values){try{localStorage.setItem(recordsKey,JSON.stringify(values));}catch{}}
function sectorHUD(timing){
 if(!timing)return;
 const prior=timing.last&&timing.active===0;
 const reading=prior?timing.last:timing.splits;
 for(let i=0;i<3;i++){
   const el=parts[i],value=reading[i],textValue=value?value.seconds.toFixed(3):'—';
   const time=el.children[1];if(time.textContent!==textValue)time.textContent=textValue;
   const flag=value?.color??'none';if(el.dataset.color!==flag)el.dataset.color=flag;
   const active=String(i===timing.active);if(el.dataset.active!==active)el.dataset.active=active;
 }
}
const lapResultNodes=[[$('last-lap'),'last'],[$('best'),'best']];
function lapResultHUD(state){
 for(const [field,name] of lapResultNodes){
   const actual=state[name],label=fmt(actual),timed=String(actual!=null);
   if(field.textContent!==label)field.textContent=label;
   if(field.parentElement.dataset.timed!==timed)field.parentElement.dataset.timed=timed;
 }
}
let lastMotion=0,slowFrames=0;
function frame(now){
 anim=requestAnimationFrame(frame);
 if(!live||document.hidden)return;

 // Keep the pause guard for a single stall or a suspended tab. Consecutive
 // slow frames in a focused, visible race still need bounded solver ticks.
 const gap=time?now-time:0;
 slowFrames=gap>750&&gap<5000&&document.hasFocus()?slowFrames+1:0;
 const dt=raceFrameSeconds(now,time)||(gap>0&&gap<=750?.25:slowFrames>=2?.18:0);
 time=now;
 const padTesting=padDialog.open,focused=document.hasFocus();
 try{padSnapshot=Array.from(navigator.getGamepads?.()??[]);}catch{padSnapshot=[];}
 const padToggled=padPauseEdges.read(padSnapshot,live&&!padTesting&&focused)&&togglingRacePause();
 const {steer,pedal}=sticks.values();
 const local=driveInput(steer,pedal,action=>keys.has(action));
 const pad=controller.poll(((live&&!racePaused)||padTesting)&&focused);
 const i=mergeDrivingInputs(local,pad,{
  steering:steer!==0||keys.has('left')||keys.has('right'),
  pedals:pedal!==0||keys.has('gas')||keys.has('brake')
 });
 if(padTesting&&now-(window.lastPadRead??0)>64){window.lastPadRead=now;refreshPadPanel(i);}
 const simDt=padToggled?0:dt;
 const s=live&&!padTesting&&!racePaused?drive.step(simDt,i):drive.state;
 if(live&&!racePaused)raceTone=engineAudio.update(padTesting?0:s.speed,padTesting?0:i.throttle,padTesting?0:i.brake,simDt);
 const tone=live?raceTone:null;
 // Keep polling for input while parked, without repainting a stationary car.
 if(Math.abs(s.speed)>.001||Math.abs(s.steering)>.001||jump)lastMotion=now;
 if(jump||world.resized()||world.environment.needsFrame(now)||(!racePaused&&!padTesting&&now-lastMotion<550))draw(s,(padTesting||racePaused)?0:simDt);
 if(now<noticeUntil&&raceOptions.hidden)notice.hidden=false;else if(!notice.hidden)notice.hidden=true;
 if(now-(window.lastHud??0)>37){
   window.lastHud=now;sectorHUD(s.sectors);
   const speedCue=live&&!reduceMotion.matches?clamp((Math.abs(s.speed)-30)/38,0,1):0;
   $('speed-wash').style.opacity=String(speedCue*.45);
   $('lap').textContent=String(s.lap).padStart(2,'0');$('elapsed').textContent=fmt(s.elapsed);lapResultHUD(s);
   $('speed').textContent=String(Math.round(Math.abs(s.speed)*KM)).padStart(2,'0');
   $('gear').textContent=s.speed<-.12?'倒车':s.crash>.22?'碰撞':s.onKerb?'路肩':tone&&s.speed>.8?`${tone.gear} 挡`:'前进';
   $('power').style.width=Math.min(100,Math.abs(s.speed)/SPEEDOMETER_MAX*100)+'%';miniUpdate(s);
   document.body.dataset.segment=s.segment;document.body.dataset.distanceM=s.distance.toFixed(1);document.body.dataset.completed=s.completed;
 }
}

 function draw(s,dt){
   const {w,h}=world.resize(dt);
     ride.position.set(s.x,s.y,s.z);ride.rotation.set(-Math.atan(s.grade||0),s.heading,0,'YXZ');ride.visible=mode!=='hood'||!live;
     wheelAngle=(wheelAngle+s.speed*dt/.23)%(Math.PI*2);
     for(const f of formulaWheels){
       if(f.steer)f.pivot.quaternion.copy(f.baseSteer).multiply(deltaWheel.setFromAxisAngle(axisY,-s.steering*.39));
       f.spin.quaternion.copy(f.baseSpin).multiply(deltaWheel.setFromAxisAngle(axisX,wheelAngle));
     }
     head.set(Math.sin(s.heading),0,Math.cos(s.heading));
   const hood=mode==='hood',cam=followCamera(s.speed,w/h<.8,hood,reduceMotion.matches);
   desire.copy(ride.position).addScaledVector(head,hood?.48:-cam.gap);desire.y+=cam.height;
   target.copy(ride.position).addScaledVector(head,cam.lead);target.y+=hood?.49:.46;
   desire.y+=elevation(desire.x,desire.z)-s.y;
   target.y+=elevation(target.x,target.z)-s.y;
   const desiredFov=cam.fov;
     speedFov+=jump||!live?desiredFov-speedFov:(desiredFov-speedFov)*(1-Math.exp(-dt*4.5));
     if(Math.abs(camera.fov-speedFov)>.10){camera.fov=speedFov;camera.updateProjectionMatrix();}
     if(jump||!live){eye.copy(desire);jump=false;}else{eye.lerp(desire,1-Math.exp(-dt*(mode==='hood'?46:24)));}
   camera.position.copy(eye);camera.lookAt(target);
   world.renderWeather(.00335);
   renderer.render(scene,camera);
 }
 document.body.dataset.car='formula-v11';document.body.dataset.collision='body';
 mapPrepare();
 return {
   enter(){
     clear();time=0;live=true;
     racing.visible=true;raceActions.hidden=false;
     world.raceView(true);selectMode('chase');engineAudio.enter();
     say(touchViewport.matches?'右杆上推开始计时':'按下油门开始计时',1.7);
     raceMore.focus({preventScroll:true});
     anim=requestAnimationFrame(frame);
   },
   leave(){
     live=false;cancelAnimationFrame(anim);
     setRacePaused(false,{quiet:true});padPauseEdges.clear();clear();
     setRaceOptions(false);raceActions.hidden=true;racing.visible=false;
     notice.hidden=true;$('speed-wash').style.opacity='0';
     engineAudio.leave();world.raceView(false);
   }
 };
}
