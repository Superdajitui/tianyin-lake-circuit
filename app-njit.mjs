import './boot-compat-v21.js?v=21';
import {createEntrance,screenStyles} from './entrance.mjs?r=41';
import {loadCampus40,closeupFloor} from './campus-v40.mjs?r=41';
import {SeasonWeatherManager} from './season-weather.mjs?r=41';
import {downloadJSON} from './boot-transport-v214.mjs?r=34';
import {requireStages,StageFailure} from './boot-stages-v214.mjs';
import {startupReport} from './startup-diagnostics-v214.mjs';
import {orbit,activateOrbit,setOrbitViewport,browseCameraDistance,orbitZoom,orbitMove} from './orbit-njit.mjs?r=40';
import {skyDome} from './scene-njit.mjs?r=40';
import {circuitGuide} from './guide-njit.mjs?r=36';

const $=id=>document.getElementById(id);
const mark=s=>globalThis.NjitBootV21?.mark(s);
const observerButton=$('start'), viewport=$('viewport'),enter=$('enter-drive');
const controls=document.querySelector('.experience-tools');
let world,race,preparing,course,from='choice';
const guide=circuitGuide($);
let phase='loading',pending=0,animation=0;
function animateCampus(now){
 animation=0;
 if(phase!=='browse'||document.hidden||!world)return;
 if(!pending&&world.environment.needsFrame(now))world.drawCampus();
 animation=requestAnimationFrame(animateCampus);
}

function switchTo(next){
 if(animation){cancelAnimationFrame(animation);animation=0;}
 if(phase==='brief')guide.close();
 if(phase==='drive')race.leave();
 phase=next;document.body.dataset.phase=next;
 world?.environment.phase(next);
 entrance.mode(next);
 $('brief').hidden=next!=='brief';
 controls.hidden=controls.inert=next!=='browse';
 if(next==='drive'){race.enter();return;}
 document.body.dataset.mode='map';
 if(next==='choice'){
   if(document.activeElement?.matches(':focus-visible')&&document.activeElement!==document.body)
     $('choose-browse').focus({preventScroll:true});
   else document.activeElement?.blur();
 }
 if(next==='brief'){
   $('brief').scrollTop=0;
   $('cancel-race').focus({preventScroll:true});
   guide.open();
 }
 if(next==='browse'){
   document.activeElement?.blur();
   // Avoid briefly showing the previous driving frame.
   world.drawCampus();
   animation=requestAnimationFrame(animateCampus);
 }
}
function invalidate(){
 if(phase!=='browse'||pending||document.hidden)return;
 pending=requestAnimationFrame(()=>{
   pending=0;
   if(phase==='browse')world.drawCampus();
 });
}
addEventListener('resize',invalidate,{passive:true});
window.visualViewport?.addEventListener('resize',invalidate,{passive:true});
document.addEventListener('visibilitychange',()=>{
 if(!document.hidden&&phase==='browse'&&!animation)animation=requestAnimationFrame(animateCampus);
 invalidate();
});
addEventListener('keydown',e=>{
 if(e.metaKey||e.ctrlKey||e.altKey)return;
 if(phase==='brief'&&e.key==='Escape'&&!document.fullscreenElement){switchTo(from);return;}
 if(phase!=='browse'||/INPUT|SELECT|A|BUTTON/.test(document.activeElement?.tagName||''))return;
 const moves={ArrowLeft:[24,0],ArrowRight:[-24,0],ArrowUp:[0,20],ArrowDown:[0,-20]};
 if(moves[e.key])orbitMove(...moves[e.key]);
 else if(e.key==='+'||e.key==='-')orbitZoom(e.key==='+'?.82:1.22);
 else return;
 $('campus-landmark').value='';invalidate();e.preventDefault();
});

const entrance=createEntrance($,mark);
const showProgress=entrance.progress;
const startup=new AbortController();
function bootError(message,graphicsUnavailable=false,deadlineNote=''){
 if(startup.signal.aborted)return;
 startup.abort();
 entrance.fail();
 switchTo('loading');
 observerButton.hidden=false;$('percent').hidden=true;
 document.body.dataset.ready='error';
 $('load-status').textContent=message;
 $('welcome-note').textContent=graphicsUnavailable?'需要 WebGL 2 支持。请打开设备检测，或在系统浏览器中打开。':'已校验的分片会保留。请检查网络后重新加载。';
 $('boot-details').hidden=false;
 $('boot-details').open=false;
 $('boot-report').value=startupReport(message+(deadlineNote?'\n'+deadlineNote:''),{lastStage:globalThis.NjitBootV21?.stage});
 $('copy-boot-status').textContent='';
 $('load-progress').hidden=true;
 observerButton.disabled=false;observerButton.textContent='重新加载';
 observerButton.onclick=()=>location.reload();
}
$('copy-boot-report').addEventListener('click',async()=>{
 const report=$('boot-report'),status=$('copy-boot-status');
 if(!report.value)return;
 try{
  if(navigator.clipboard?.writeText){await navigator.clipboard.writeText(report.value);status.textContent='已复制，可以粘贴发送。';return;}
 }catch{}
 report.focus();report.select();report.setSelectionRange(0,report.value.length);
 status.textContent='已选中报告，可长按复制。';
});
addEventListener('trackassetretry',()=>{
 if(phase==='loading'&&!startup.signal.aborted)$('welcome-note').textContent='正在重试未完成的分片，已校验的进度会保留。';
});

async function createCampus(){
 showProgress(3,'正在准备校园全景…');
 const modules=await requireStages({
   '三维引擎':()=>import('./vendor/three.module.min.js'),
   '模型加载器':()=>import('./vendor/addons/loaders/GLTFLoader-v21.js'),
   '界面样式':screenStyles
 },undefined,45000,'启动');
 const T=modules['三维引擎'],L=modules['模型加载器'];
 const loader=new L.GLTFLoader(),mobile=matchMedia('(any-pointer: coarse)').matches;
 let renderer;
 try{
   renderer=new T.WebGLRenderer({antialias:true,powerPreference:'default',alpha:false,failIfMajorPerformanceCaveat:false});
 }catch(error){throw new StageFailure('浏览器未能开启 WebGL 2',error);}
 const canvas=renderer.domElement;
 canvas.setAttribute('aria-hidden','true');canvas.style.touchAction='none';
 canvas.addEventListener('webglcontextlost',e=>{
   e.preventDefault();canvas.hidden=true;bootError('图形连接中断，请重新加载校园。');
 });
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(62,1,1,7600);
 renderer.outputColorSpace=T.SRGBColorSpace;
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.13;
 scene.fog=new T.FogExp2(0xe1edf4,.00043);
 const sky=skyDome(T),amb=new T.HemisphereLight(0xe0edff,0x626651,1.89);
 const sun=new T.DirectionalLight(0xffedd6,2.62);
 sun.position.set(445,620,510);
 scene.add(amb,sun,sky);
 showProgress(7,'正在加载校园建筑与湖景…');
 // Only count verified blocks once, including hits on the local cache.
 function modelProgress(bytes,total){
   if(startup.signal.aborted)return;
   const done=bytes===total;
   $('welcome-note').textContent=done?'':'已校验 '+(bytes/1e6).toFixed(1)+' / '+(total/1e6).toFixed(1)+' MB';
   showProgress(7+74*bytes/total,done?'正在展开校园模型…':'正在加载校园模型…');
 }
 const ready=await requireStages({
   '校园模型':()=>loadCampus40(T,loader,mobile,renderer.capabilities.getMaxAnisotropy(),modelProgress,
     ()=>showProgress(84,'正在准备材质与贴图…'),startup.signal)
 },undefined,{idleMs:75000,hardMs:900000},'校园模型');

 const {campus,mode:setTrees,update:prepareTrees}=ready['校园模型'];
 showProgress(89,'正在构建光影与四季环境…');
 await new Promise(resolve=>setTimeout(resolve,0));
 scene.add(campus);viewport.appendChild(canvas);
 const clearance=closeupFloor(T,campus);
 const environment=new SeasonWeatherManager({T,scene,camera,renderer,sun,amb,sky,campus,mobile,invalidate});
 function renderWeather(fog){
   prepareTrees(camera);
   environment.update(performance.now(),fog);
 }
 let w=0,h=0,dpr=0,frames=0,average=.016,driving=false;
 const high=Math.min(devicePixelRatio||1,mobile?1.5:1.85);
 let lastDrivePaint=0,latePaints=0;
 let driveScale=Math.min(high,mobile?1.24:1.5);
 function resized(){return w!==viewport.clientWidth||h!==viewport.clientHeight;}
 function resize(dt=0){
   const a=viewport.clientWidth||innerWidth,b=viewport.clientHeight||innerHeight;
   if(driving){
     const now=performance.now();
     // Recover even on very slow GPUs, where the physics stall guard returns zero dt.
     if(lastDrivePaint&&now-lastDrivePaint>260&&now-lastDrivePaint<10000){
       if(++latePaints>=2){driveScale=Math.min(driveScale,.61);latePaints=0;}
     }else latePaints=0;
     lastDrivePaint=now;
   }
   if(driving&&dt>0&&dt<.3){
     average+=(dt-average)*.055;
     if(++frames>=70){
       if(average>.041&&driveScale>.76)driveScale=Math.max(.76,driveScale-.12);
       else if(average<.02)driveScale=Math.min(high,driveScale+.055);
       frames=0;
     }
   }
   const budget=driving?1.65e6:3.4e6;
   const ratio=Math.min(driving?driveScale:high,Math.sqrt(budget/(a*b)));
   if(w!==a||h!==b||ratio!==dpr){
     w=a;h=b;dpr=ratio;
     renderer.setDrawingBufferSize(w,h,ratio);
     camera.aspect=w/h;camera.updateProjectionMatrix();setOrbitViewport(w,h);
   }
   return {w,h};
 }
 let reflecting=false;
 function reflection(on){
   if(!on&&!reflecting)return;
   campus.userData.daylight(on,camera,scene,sun,renderer,amb,false);
   // Reuse the V33 water pass. The new sky is common to both modes.
   scene.getObjectByName('CuiyuanDay').visible=false;
   reflecting=on;

 }
 function raceView(active){
   reflection(false);
   driving=active;lastDrivePaint=latePaints=0;setTrees(active,course.clearTrees);
   camera.far=active?485:7600;camera.near=active?.24:1;
   camera.updateProjectionMatrix();
   scene.fog.density=active?.00335:.00043;
 }
 function place(){
   resize();
   const d=browseCameraDistance(),r=Math.cos(orbit.pitch)*d;
   const close=Math.min(1,Math.max(0,(d-4)/34));
   const grade=campus.userData.heightAt(orbit.x,orbit.z);
   const aim=grade+.26+close*close*(3-2*close)*(1.74+7*Math.max(0,1-d/480));
   camera.fov=62;camera.near=Math.max(.65,d*.018);
   camera.updateProjectionMatrix();
   camera.position.set(orbit.x+Math.cos(orbit.yaw)*r,aim+Math.sin(orbit.pitch)*d,orbit.z+Math.sin(orbit.yaw)*r);
   const eye=camera.position;
   if(eye.y<39)eye.y=Math.max(eye.y,clearance(eye.x,eye.z)+1.45);
   camera.lookAt(orbit.x,aim,orbit.z);
   scene.fog.density=Math.min(.0013,.44/d);
 }
 function drawCampus(){
   place();
   const p=camera.position,fog=scene.fog.density;
   renderWeather(fog);
   reflection(p.y<35&&Math.abs(p.x-33.5)<72&&p.z>63&&p.z<775);
   renderer.render(scene,camera);
 }
 showProgress(94,'正在准备校园光影…');place();renderWeather(scene.fog.density);
 let problem='';
 renderer.debug.onShaderError=(gl,program,vertex,fragment)=>{
   problem=gl.getShaderInfoLog(vertex)||gl.getShaderInfoLog(fragment)||'图形着色器异常';
   console.error(problem);
 };
 await requireStages({'校园首帧':async()=>{
   if(renderer.compileAsync)await renderer.compileAsync(scene,camera);
   else renderer.compile(scene,camera);
   return true;
 }},undefined,60000,'图形准备');
 showProgress(98,'正在绘制校园全景…');
 drawCampus();
 const gl=renderer.getContext();
 if(problem||gl.isContextLost()||gl.getError()===gl.OUT_OF_MEMORY)
   throw new StageFailure('校园首帧绘制失败');
 document.body.dataset.campus='v40';
 return {T,scene,camera,renderer,loader,drawCampus,raceView,resize,resized,environment,renderWeather};
}

function raceProgress(value,text){
 $('race-progress').value=value;
 $('race-status').textContent=text;
}
async function prepareRace(){
 enter.disabled=true;enter.textContent='正在准备…';
 $('race-progress').hidden=false;
 raceProgress(5,'正在读取赛道路线…');
 try{
   const [,module]=await Promise.all([
     Promise.all([import('./layout-njit.mjs?r=35'),downloadJSON(new URL('./course-njit.json?r=35',import.meta.url))])
       .then(([layout,data])=>{
         course=layout.layout(data);
         $('brief-length').textContent=(course.track.length/1000).toFixed(3)+' km';
         guide.setMap(i=>layout.planView($('plan'),course,i));
         raceProgress(32,'正在加载赛车与护栏…');
       }),import('./race-njit.mjs?r=40')
   ]);
   race=await module.assembleRace(world,course,(n,m)=>{
     raceProgress(35+Math.round(45*n/m),n===m?'正在铺设赛道…':'正在加载赛车与护栏…');
   });
   $('race-progress').hidden=true;
   raceProgress(100,matchMedia('(any-pointer: coarse)').matches?'左杆转向 · 右杆上推加速，下拉刹车':'WASD 或方向键驾驶 · C 切换视角 · P 暂停');
   enter.textContent='驶上赛道  →';
 }catch(error){
   console.warn('Race resources unavailable',error);
   $('race-progress').hidden=true;
   $('race-status').textContent='赛道未能加载，可以重试或返回校园。';
   enter.textContent='重试加载';
 }finally{enter.disabled=false;preparing=null;}
}
function brief(){
 from=phase;switchTo('brief');
 if(!race&&!preparing)preparing=prepareRace();
}
$('choose-browse').onclick=()=>{if(phase==='choice')switchTo('browse');};
$('choose-drive').onclick=()=>{if(phase==='choice')brief();};
$('switch-experience').onclick=brief;
$('cancel-race').onclick=()=>switchTo(from);
$('drive-browse').onclick=()=>switchTo('browse');
$('back-home').onclick=()=>switchTo('choice');
enter.onclick=()=>{
 if(race)switchTo('drive');
 else if(!preparing)preparing=prepareRace();
};

async function main(){
 if(document.body.dataset.ready==='error')return;
 mark('正在启动校园导览');
 try{
   world=await createCampus();
   activateOrbit(()=>phase,invalidate);
   if(!await entrance.finish()||startup.signal.aborted)return;
   document.body.dataset.ready='yes';document.body.dataset.render='3d';
   switchTo('choice');
 }catch(error){
   console.error(error,error.cause);
   const failure=error.cause instanceof StageFailure?error.cause:error;
   const label=failure instanceof StageFailure?failure.message:'校园场景';
   const gpu=label?.includes('WebGL');
   const message=label==='连接超时'?'加载超时':label.includes('失败')?label:'未能加载'+label;
   bootError(gpu?label:message,gpu,failure.deadlineNote);
 }
}
main();
