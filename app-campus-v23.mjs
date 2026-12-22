import {prepareHallShellV2216,applyHallShellV2216} from './hall-shell-v2216.mjs';
import {settleEastRoadV2215} from './roadside-grade-v2215.mjs';
import {prepareRoadsideV2215,applyRoadsideV2215} from './roadside-seams-v2215.mjs';
import {clearMarkedPathPebbleV2214} from './marked-path-pebble-v2214.mjs';
import {loadMarkedTerrainV2214,trimMarkedTerrainV2214} from './marked-terrain-v2214.mjs';
import {prepareWildlifeRimV2213,applyWildlifeRimV2213} from './wildlife-rim-v2213.mjs';
import {applyOrphanShelfSidesV2213} from './orphan-shelf-sides-v2213.mjs';
import {prepareGroundedFieldV2213,applyGroundedFieldV2213} from './grounded-field-v2213.mjs';
import {applyFieldWalkGradeV2213} from './field-walk-grade-v2213.mjs';
import {applyFieldGradeV2213} from './field-grade-v2213.mjs';
import {applyGroundShelfV2212} from './ground-shelf-v2212.mjs';
import {applySouthApronV2212} from './south-apron-v2212.mjs';
import {prepareContinuousVergeV2212,applyContinuousVergeV2212} from './campus-continuous-verge-v2212.mjs';
import {applyTrainingShoulderV2211} from './training-shoulder-v2211.mjs';
import {seatWestParkTreesV2211} from './campus-tree-support-v2211.mjs';
import {applyCampusRoadFollowupV2211} from './campus-road-followup-v2211.mjs';
import {applyEastStrayTurfV2211} from './east-stray-turf-v2211.mjs';
import {applyEastBankV2211} from './east-bank-v2211.mjs';
import {prepareCampusTurfV2211,applyCampusTurfV2211} from './campus-turf-v2211.mjs';
import {prepareRoadRepairV2211,applyRoadRepairV2211} from './campus-road-repair-v2211.mjs';
import {createAtmosphereV2211} from './atmosphere-v2211.mjs';
import {applyStadiumFoliageV229} from './stadium-foliage-v229.mjs';
import {reviseCourseV228,loadTurnWallsV228} from './course-turn-v228.mjs';
import {prepareEastTurnV228,applyEastTurnV228} from './east-turn-mesh-v228.mjs';
import {prepareCampusPaveCutV228,stageCampusPaveCutV228} from './campus-pave-cut-v228.mjs';

import {prepareCampusArchitectureV227,applyCampusArchitectureV227} from "./campus-architecture-v227.mjs";
import {prepareCampusRoadsV227,applyCampusRoadsV227} from "./campus-roads-v227.mjs";
async function optionalV227(data,apply,flag){
 let timer;
 try {
  await Promise.race([data,new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('campus assets timeout')),4400);})]);
  clearTimeout(timer);
  return await apply();
 } catch(error) {
  clearTimeout(timer);
  document.body.dataset[flag]='baseline';
  console.warn('Optional campus model skipped:',flag,error.message);
 }
}
import {fixCampusSmallPathsV226} from './small-paths-v226.mjs';
import {captureWestBuildingsV226,restoreWestBuildingsV226} from './western-buildings-v226.mjs';
import {prepareSportsV226,applySportsV226} from './sports-v226.mjs';
import {prepareCampusEdgeV225,rebuildCampusEdgeV225} from './campus-edge-v225.mjs';
import {applyNorthwestSurfaceV222} from './nw-surface-v223.mjs';
import './boot-compat-v21.js?v=21';
import {selectSceneQuality} from './scene-quality-v20.mjs?v=20';
import {downloadJSON} from './boot-transport-v214.mjs';
import {touchDrive,driveInput} from './joysticks-v18.mjs?v=18';
import {createGamepad,mergeDrivingInputs} from './gamepad-v227.mjs';
import {createPadPauseEdges} from './race-pause-v2210.mjs';
import {raceAudio} from './engine-audio-v2210.mjs';
import {paintPapaya} from './livery-papaya-v15.mjs?v=15';
import {installMeshFence} from './fence-mesh-v2211.mjs';
import {applyInstancePruning} from './prune-instances-v19.mjs?v=19';
import {requireStages,StageFailure} from './boot-stages-v214.mjs';
import {startupReport,startupProgress} from './startup-diagnostics-v214.mjs';
import {loadBakedCampus} from './visual-v214.mjs';
import {loadTerrainHeight,makeTerrainRenderer,subtractHeightGrids} from './terrain-height-v214.mjs';
import {clearLitePaint,clearBasePaint,loadVisualTrack} from './track-visual-v214.mjs';
import {replacedRoadBatchNames} from './roads-v11-replaced.mjs';
import {surfaceFinish} from './photo-look.mjs?v=13';
import {loadCampus,loadScenery,loadRoads,loadTrackFinish,loadCar,loadLiteCampus,campusLive} from './campus-model-v214.mjs';
import {prepareCampusTrimV217,applyCampusTrimV217} from './campus-trim-v217.mjs';
import {rebuildLakeV218} from './lake-shore-v218.mjs';
import {applyCampusPerimeterV219} from './perimeter-v219.mjs';
import {prepareCampusCutV2210,applyCampusCutV2210} from './campus-cut-v2210.mjs';
import {applyInteriorPriorityV2210} from './interior-priority-v2210.mjs';
import {prepareNorthPlazaV219,applyNorthPlazaV219} from './north-plaza-v219.mjs';

import {orbit,orbitZoom,orbitMove,orbitRegion,activateOrbit,setOrbitViewport,browseCameraDistance} from './modes-campus-v227.mjs';
import {createDrive} from './drive.mjs?v=19';
import {raceFrameSeconds,SPEEDOMETER_MAX,followCamera} from './drive-timing-v15.mjs?v=15';
const $=id=>document.getElementById(id);
const C=['#ff8171','#ffd680','#6ce2ee'];
const KM=3.6;
const reduceMotion=matchMedia('(prefers-reduced-motion: reduce)');
let terrainHeight=null,terrainDelta=null;
let sceneReady=false;
const params=new URLSearchParams(location.search);
const requestedCompatible=params.get('gpu')==='compat';
const mark=(label)=>globalThis.NjitBootV21?.mark(label);
mark('页面脚本已启动');
const quality=selectSceneQuality(params.get('lite'),navigator.connection,matchMedia('(any-pointer:coarse)').matches);
const liteMode=quality.lite;
document.body.dataset.sceneQuality=liteMode?'lite':'full';
document.body.dataset.sceneQualityReason=quality.reason;
let track,drive,world,live=false,mode='map',phase='loading',noticeUntil=0,time=0,anim=0,statusCache='';
const keys=new Set();
const parts=[...document.querySelectorAll('[data-sector]')];
const overlay=$('welcome'), notice=$('notice');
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
const observerButton=$('start');
const raceActions=$('race-actions'),raceOptions=$('race-options'),raceMore=$('race-more');
function setRaceOptions(open,returnFocus=false){
 if(open&&phase!=='drive')return;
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
  if(phase==='browse'&&!/BUTTON|INPUT|A/.test(document.activeElement?.tagName||'')){
    const moves={ArrowLeft:[24,0],ArrowRight:[-24,0],ArrowUp:[0,20],ArrowDown:[0,-20]};
    if(moves[e.key]){orbitMove(...moves[e.key]);world?.jump();e.preventDefault();return;}
    if(e.key==='+'||e.key==='-'){if(orbitZoom(e.key==='+'?.82:1.22))world?.jump();e.preventDefault();return;}
  }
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
// Let the system/browser rotate the viewport. Do not request motion permission
// or lock a direction. Three.js sizes its existing renderer on the next frame;
// releasing a held input here never resets the race or its clock.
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
 world?.jump();
}
if(landscapeViewport.addEventListener)landscapeViewport.addEventListener('change',syncDriveOrientation);
else landscapeViewport.addListener?.(syncDriveOrientation);
// Resize covers viewport-first browsers and WebViews where a native screen
// rotation event is missing, while the comparison above de-duplicates both.
addEventListener('resize',syncDriveOrientation,{passive:true});
addEventListener('orientationchange',syncDriveOrientation,{passive:true});
const hudButton=target=>target?.closest?.('button');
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
 world?.jump();
}
for(const b of document.querySelectorAll('.mode'))b.addEventListener('click',()=>{selectMode(b.dataset.mode);setRaceOptions(false,true);});
function reset(){if(!drive)return;clear();drive.reset();selectMode('chase');say('已回到起终点',1.1)}
$('reset').addEventListener('click',()=>{setRaceOptions(false);reset();});
$('landscape-reset').addEventListener('click',()=>{setRaceOptions(false,true);reset();});

// Quality is changed only by following an explicit link. Preserve the
// working renderer independently from scene detail, including auto fallback.
function qualityURL(lite){
 const target=new URL(location.href);
 target.searchParams.set('v','22.15');
 target.searchParams.set('lite',lite?'1':'0');
 if(requestedCompatible||document.body.dataset.renderer==='compat')target.searchParams.set('gpu','compat');
 else target.searchParams.delete('gpu');
 target.searchParams.delete('flat');
 target.hash='';
 return target.pathname+target.search;
}
function showQualityUpgrade(next){
 const playableLite=sceneReady&&liteMode&&document.body.dataset.render==='3d';
 const inChoice=playableLite&&next==='choice',inBrowse=playableLite&&next==='browse';
 $('quality-upgrade-card').hidden=!inChoice;
 $('quality-upgrade-browse').hidden=!inBrowse;
 if(inChoice||inBrowse){
  const link=qualityURL(false);
  $('quality-upgrade-choice').href=link;
  $('quality-upgrade-browse').href=link;
 }
}

function changePhase(next){
 if(next!=='loading'&&!sceneReady)return;
 const tools=document.querySelector('.experience-tools');tools.hidden=tools.inert=next!=='browse';
 setRaceOptions(false);raceActions.hidden=next!=='drive';
 setRacePaused(false,{quiet:true});padPauseEdges.clear();raceTone=null;
 clear();time=0;notice.hidden=true;noticeUntil=0;phase=next;live=next==='drive';
 document.body.dataset.phase=next;showQualityUpgrade(next);
 overlay.hidden=next!=='loading';$('experience-choice').hidden=next!=='choice';
 $('switch-experience').textContent=live?'自由浏览校园':'驶上赛道';
 if(next==='drive'){selectMode('chase');engineAudio.enter();say(matchMedia('(any-pointer:coarse)').matches?'右杆上推开始计时':'按下油门开始计时',1.7);}else engineAudio.leave();
 if(next==='browse'||next==='choice')selectMode('map');
 if(next==='choice')$('choose-drive').focus({preventScroll:true});
 if(next==='browse')$('switch-experience').focus({preventScroll:true});
 if(next==='drive')raceMore.focus({preventScroll:true});
}

$('choose-drive').addEventListener('click',()=>changePhase('drive'));
$('choose-browse').addEventListener('click',()=>{orbitRegion();changePhase('browse')});



$('drive-browse').addEventListener('click',()=>changePhase('browse'));
$('switch-experience').addEventListener('click',()=>changePhase(live?'browse':'drive'));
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
function prepare3D(){
 void prepareHallShellV2216(liteMode).catch(()=>{});
 void prepareCampusCutV2210(liteMode).catch(()=>{});
 void prepareRoadRepairV2211(liteMode).catch(()=>{});
 void prepareCampusTurfV2211(liteMode).catch(()=>{});
 void prepareContinuousVergeV2212(liteMode).catch(()=>{});
 void prepareGroundedFieldV2213(liteMode).catch(()=>{});
 void loadMarkedTerrainV2214(liteMode).catch(()=>{});
 void prepareRoadsideV2215(liteMode).catch(()=>{});
 void prepareWildlifeRimV2213(liteMode).catch(()=>{});
 void prepareCampusEdgeV225(liteMode).catch(()=>{});
 void prepareCampusArchitectureV227(liteMode).catch(()=>{});
 void prepareCampusRoadsV227(liteMode).catch(()=>{});
 void prepareCampusPaveCutV228(liteMode).catch(()=>{});
 void prepareEastTurnV228().catch(()=>{});
 void prepareSportsV226(liteMode).catch(()=>{});
 void prepareCampusTrimV217(liteMode);
 const modules=Promise.all([import('./vendor/three.module.min.js'),import('./vendor/addons/loaders/GLTFLoader-v21.js')]);
 const sceneAssets=modules.then(([T,L])=>{
 const jobs={
   '独立校园模型':async()=>{
     const {scene}=await new L.GLTFLoader().loadAsync('./assets/campus23.glb');
     // Align local ENU origin with the existing orbit controls' campus hull.
     scene.position.set(49,0,265);
     scene.name='NJIT_Hongjing_1';
     // Draw coplanar cartographic surfaces in order, avoiding precision
     // artifacts on shallow camera angles and 16-bit mobile depth buffers.
     const layers=['Surroundings','Lawn','Bank','Tianyin','Reserve','Shade',
       'Apron','Kerb','Walk','Road','Athletics','Infield','Pitch','Court','CourtBlue','SportLines'];
     const shade=new T.MeshBasicMaterial({color:0x53624b,side:T.DoubleSide});
     for(const o of [...scene.children]){
       if(!o.isMesh)continue;
       const kind=o.name.split('_')[0], index=layers.indexOf(kind);
       o.material.side=T.DoubleSide;
       if(index>=0){
         o.renderOrder=index-30;
         o.material.depthWrite=false;
       }
       if(kind==='Glass'){
         // GEOS exterior rings run clockwise. Move the glazing from the
         // inner face of each wall to the matching outer face.
         const {position,normal}=o.geometry.attributes;
         for(let i=0;i<position.count;i++){
           position.setX(i,position.getX(i)-normal.getX(i)*.16);
           position.setZ(i,position.getZ(i)-normal.getZ(i)*.16);
         }
         position.needsUpdate=true;
       }
       if(['Stone','Brick','Silver','Slate','Blue'].includes(kind)){
         const shadow=new T.Mesh(o.geometry,shade);
         shadow.matrixAutoUpdate=false;
         shadow.matrix.set(1,-.68,0,0, 0,0,0,.28, 0,.54,1,0, 0,0,0,1);
         shadow.renderOrder=-1;
         shadow.frustumCulled=false;
         scene.add(shadow);
       }
     }
     return scene;
   },
   '校园建筑与基础地形':()=>liteMode?loadLiteCampus(new L.GLTFLoader()):loadCampus(new L.GLTFLoader()),
   '赛道围栏':()=>loadVisualTrack(new L.GLTFLoader()),
   '精细路面和校园细节':()=>loadBakedCampus(new L.GLTFLoader()),
   '道路与操场修补层':()=>loadBakedCampus(new L.GLTFLoader(),'correction'),
   '上坡与周边建模':()=>loadBakedCampus(new L.GLTFLoader(),'v15'),
   '直角弯与半环岛':()=>loadBakedCampus(new L.GLTFLoader(),'v16'),
   '球场与道路场景更新':()=>loadBakedCampus(new L.GLTFLoader(),'v17'),
   '东区运动场与校园细节':()=>loadBakedCampus(new L.GLTFLoader(),'v19'),
   '东区旧植被校正':()=>downloadJSON(new URL('./assets/vegetation-v19/instance-pruning.json',import.meta.url)),
   '赛车模型':()=>loadCar(new L.GLTFLoader())
 };
 if(!liteMode)Object.assign(jobs,{
  '普通道路和步道':()=>loadRoads(new L.GLTFLoader()),
  '绿化和附属建筑':()=>loadScenery(new L.GLTFLoader()),
  // The colored far scenery is mounted after readiness, not a boot dependency.
  '校外建筑和地景':()=>Promise.resolve(new T.Group()),
  '起终点和发车格':()=>loadTrackFinish(new L.GLTFLoader())
 });
  return requireStages(jobs,loadProgress,{idleMs:75000,hardMs:420000},'3D 模型');
 });
 // The track route and the scene now load together. Handle an early error
 // while the route promise is still pending; make3D reports it afterward.
 void sceneAssets.catch(()=>{});
 const northPlaza=modules.then(()=>prepareNorthPlazaV219(liteMode)).catch(()=>null);
 const eastBankData=liteMode?null:import('./east-bank-data-v2211.mjs');
 void eastBankData?.catch(()=>{});
 return {modules,sceneAssets,northPlaza,eastBankData};
}
async function make3D({modules,sceneAssets,northPlaza,eastBankData}){
 const [T,L]=await modules;
 const lower=matchMedia('(any-pointer: coarse)').matches;
 const liftRetainedLayers=makeTerrainRenderer(T,terrainHeight),adjustBakedV14=makeTerrainRenderer(T,terrainDelta);
 let renderer,compatible=requestedCompatible;
 function destroy(r){
  if(!r)return;
  try{r.dispose();}catch{}
  try{r.forceContextLoss();}catch{}
 }
 function freshRenderer(safe){
  const r=new T.WebGLRenderer({antialias:!safe,powerPreference:safe?'low-power':'default',alpha:false,
   logarithmicDepthBuffer:!safe,failIfMajorPerformanceCaveat:false});
  r.setPixelRatio(safe?Math.min(1,devicePixelRatio||1):Math.min(lower?1.55:1.85,devicePixelRatio||1));
  r.outputColorSpace=T.SRGBColorSpace;r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.13;
  return r;
 }
 try{renderer=freshRenderer(compatible);}
 catch(first){
  if(compatible)throw new StageFailure('浏览器未能开启 WebGL 2',first);
  compatible=true;mark('正在重试兼容 3D');
  try{renderer=freshRenderer(true);}
  catch(e){throw new StageFailure('浏览器未能开启 WebGL 2',e);}
 }
 const scene =new T.Scene();
 const atmosphere=createAtmosphereV2211(T,scene);

 const assets=await sceneAssets.catch(err=>{destroy(renderer);throw err;});
 mark('正在拼合 3D 场景');
 const base=assets['校园建筑与基础地形'];
 const visualTrack=assets['赛道围栏'];
 const bakedCampus=assets['精细路面和校园细节'];
 const detailFix=assets['道路与操场修补层'];
 const v15Patch=assets['上坡与周边建模'];
 const v16Turn=assets['直角弯与半环岛'];
 const v17Detail=assets['球场与道路场景更新'];
 const v19Detail=assets['东区运动场与校园细节'];
 const trackLayers=liteMode?{lite:base}:{base};
 const camera=new T.PerspectiveCamera(62,1,.30,7600);
 const resnapped=new WeakSet(), decalRay=new T.Raycaster(), decalP=new T.Vector3(), decalDown=new T.Vector3(0,-1,0);
 function seatTimingPaint(deck,finish,paintNames=['v12_timing_white','v12_timing_black','v12_grid_white']){
   if(!deck?.isMesh||!finish||resnapped.has(finish))return;
   deck.updateWorldMatrix(true,false);finish.updateWorldMatrix(true,true);
   for(const name of paintNames){
     const paint=finish.getObjectByName(name),p=paint?.geometry?.attributes?.position;
     if(!p)continue;
     for(let i=0;i<p.count;i++){
       decalP.fromBufferAttribute(p,i);paint.localToWorld(decalP);decalP.y+=1.5;
       decalRay.set(decalP,decalDown);
       const match=decalRay.intersectObject(deck,false)[0];
       if(match){decalP.y=match.point.y+.013;paint.worldToLocal(decalP);p.setXYZ(i,decalP.x,decalP.y,decalP.z);}
     }
     p.needsUpdate=true;paint.geometry.computeBoundingBox();paint.geometry.computeBoundingSphere();
   }
   resnapped.add(finish);
 }
 const water=new T.MeshBasicMaterial({color:0x286174,fog:true});
 water.onBeforeCompile=sh=>{
   sh.vertexShader='varying vec3 vCampusWater;\n'+sh.vertexShader.replace('#include <project_vertex>',`vCampusWater=(modelMatrix*vec4(transformed,1.)).xyz;
#include <project_vertex>`);
   sh.fragmentShader='varying vec3 vCampusWater;\n'+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
vec3 toView=normalize(cameraPosition-vCampusWater);
float glancing=(1.-abs(toView.y));glancing*=glancing;
float broad=sin(dot(vCampusWater.xz,vec2(.035,.026))) * .53 + sin(dot(vCampusWater.xz,vec2(-.029,.017))) * .47;
diffuseColor.rgb=mix(diffuseColor.rgb * (1.+.10*broad),vec3(.238,.371,.415),.37*glancing);`);
 };
 const shadeWater=layer=>layer.traverse(o=>{
   if(o.isMesh&&!Array.isArray(o.material)&&/water|(?:lake|pond).*surface/i.test(o.material?.name||''))o.material=water;
 });
 if(!liteMode)shadeWater(base);
 (liteMode?clearLitePaint:clearBasePaint)(base);
 surfaceFinish(base,{mobile:lower});
 const scenes=[base,visualTrack.group,bakedCampus.group,detailFix.group,v15Patch.group,v16Turn.group,v17Detail.group,v19Detail.group];
 const lifted=[base,visualTrack.group];
 trackLayers.v13=visualTrack.group;trackLayers.v14=bakedCampus.group;trackLayers.v14fix=detailFix.group;trackLayers.v15=v15Patch.group;trackLayers.v16=v16Turn.group;trackLayers.v17=v17Detail.group;
 if(!liteMode){
   const roads=assets['普通道路和步道'], landscape=assets['绿化和附属建筑'], region=assets['校外建筑和地景'], finish=assets['起终点和发车格'];
   Object.assign(trackLayers,{connect:roads,scenery:landscape,region,finish});
   const required=['v12_verge_repair','v12_timing_white','v12_timing_black','v12_grid_white'];
   const replace=['static_44_1_1','static_18_-1_-1','static_51_-1_-1'].map(n=>base.getObjectByName(n));
   if(replace.some(o=>!o?.isMesh)||required.some(n=>!finish.getObjectByName(n)?.isMesh))throw new StageFailure('起终点标线匹配');
   replace.forEach(o=>{o.visible=false;});
   base.traverse(o=>{if(o.isMesh&&replacedRoadBatchNames.has(o.name))o.visible=false;});
   const landTone={context_plain:[.32,.365,.342],context_wood:[.237,.317,.275],context_lane:[.214,.249,.242],context_water:[.247,.34,.37]};
   region.traverse(o=>{if(o.isMesh&&o.material?.color&&landTone[o.material.name])o.material.color.setRGB(...landTone[o.material.name]);});
   shadeWater(landscape);surfaceFinish(roads,{mobile:lower});surfaceFinish(finish,{mobile:lower});
   scenes.push(roads,landscape,region,finish);lifted.push(roads,landscape,region,finish);
 }
 $('load-status').textContent='正在拼合校园、道面与围栏…';

 if(!visualTrack.setVisibility(trackLayers)||!bakedCampus.update(trackLayers))throw new StageFailure('赛道路面和校园细节匹配');
 detailFix.update(trackLayers);
 const refined=v15Patch.update(trackLayers);
 if(!liteMode&&!refined)throw new StageFailure('上坡与周边细节匹配');
 try{if(!v16Turn.update(trackLayers))throw Error('missing turn');}
 catch(err){throw new StageFailure('直角弯与环岛边界匹配',err);}
 try{if(!v17Detail.update(trackLayers))throw Error('missing campus refinements');}
 catch(err){throw new StageFailure('球场及道路边界匹配',err);}
 try{
  if(!v19Detail.update(trackLayers))throw Error('missing east campus refinements');
  const vegetation=applyInstancePruning(trackLayers.v14,assets['东区旧植被校正'],liteMode);
  document.body.dataset.prunedTrees=String(vegetation.removed);
 }
 catch(err){throw new StageFailure('东区运动场与校园模型边界匹配',err);}
 surfaceFinish(v17Detail.group,{mobile:lower});surfaceFinish(v19Detail.group,{mobile:lower});
 await Promise.all([...lifted.map(liftRetainedLayers),adjustBakedV14(bakedCampus.group),adjustBakedV14(detailFix.group)]);
 await applyCampusTrimV217(T,{...trackLayers,v19:v19Detail.group},liteMode);
 await rebuildLakeV218(T,{...trackLayers,v19:v19Detail.group},liteMode);
 await applyCampusPerimeterV219(T,{...trackLayers,v19:v19Detail.group},liteMode);
 const plaza=await applyNorthPlazaV219(T,new L.GLTFLoader(),{...trackLayers,v19:v19Detail.group},liteMode,await northPlaza);
 if(plaza)scenes.push(plaza.group);
 const raceDeck=v16Turn.group.getObjectByName('v16_circuit_deck')??bakedCampus.group.getObjectByName('v14_circuit_deck');
 if(liteMode){
  const decals=[];base.traverse(o=>{if(o.isMesh&&/^Timing_[0-9]+_[0-9]+$/.test(o.name))decals.push(o.name);});
  seatTimingPaint(raceDeck,base,decals);
 }else seatTimingPaint(raceDeck,trackLayers.finish);
 surfaceFinish(bakedCampus.group,{mobile:lower});surfaceFinish(detailFix.group,{mobile:lower});surfaceFinish(v15Patch.group,{mobile:lower});surfaceFinish(v16Turn.group,{mobile:lower});
 installMeshFence(T,v16Turn.group);
 if(!installMeshFence(T,v17Detail.group))throw new StageFailure('篮球场围网匹配');
 if(!installMeshFence(T,liteMode?visualTrack.group:base))throw new StageFailure('赛道围网匹配');
 const westBefore=captureWestBuildingsV226(base,liteMode);
 const cut=await applyCampusCutV2210(T,scenes,liteMode);
 if(cut?.base)scenes.push(cut.base);
 await applyInteriorPriorityV2210(T,{...trackLayers,v19:v19Detail.group},liteMode,!!plaza);
 if(plaza) await applyNorthwestSurfaceV222(T,v19Detail.group,liteMode);
 await rebuildCampusEdgeV225(T,scenes,liteMode);
 await fixCampusSmallPathsV226(T,{...trackLayers,v19:v19Detail.group},liteMode);
 restoreWestBuildingsV226(T,westBefore);
 {let sportsTimer; try{
  await Promise.race([prepareSportsV226(liteMode),new Promise((_,reject)=>{sportsTimer=setTimeout(()=>reject(Error('体育场细节未及时加载')),4800)})]);
  clearTimeout(sportsTimer);
  await applySportsV226(T,scenes,trackLayers,liteMode);
 }catch(e){clearTimeout(sportsTimer);document.body.dataset.campusSports='baseline';console.warn('Sports optional model skipped:',e.message);}}
 await optionalV227(prepareCampusRoadsV227(liteMode),()=>applyCampusRoadsV227(T,scenes,{...trackLayers,v19:v19Detail.group,north:plaza?.group,outer:cut?.base},liteMode),'campusRoads');
 await optionalV227(prepareCampusArchitectureV227(liteMode),()=>applyCampusArchitectureV227(T,scenes,{...trackLayers,v19:v19Detail.group,north:plaza?.group,outer:cut?.base},liteMode),'campusArchitecture');
 let campusTurnTimer;
 try {
  await Promise.race([prepareCampusPaveCutV228(liteMode),new Promise((_,reject)=>{campusTurnTimer=setTimeout(()=>reject(Error('新弯道衔接路面加载超时')),9500);})]);
  clearTimeout(campusTurnTimer);
  const commitPaving=await stageCampusPaveCutV228(T,scenes,{...trackLayers,v19:v19Detail.group,north:plaza?.group,outer:cut?.base},liteMode);
  const turn=await applyEastTurnV228(T,scenes,v16Turn.group,liteMode);
  installMeshFence(T,turn.group);
  commitPaving();
 } catch(err) {
  clearTimeout(campusTurnTimer);
  throw new StageFailure('体育场新弯道与校园道路匹配',err);
 }
 try{applyStadiumFoliageV229(T,scenes,trackLayers,liteMode); document.body.dataset.stadiumFoliage=liteMode?'lite-native':'v229';}catch(error){document.body.dataset.stadiumFoliage='baseline';console.warn('Optional stadium vegetation skipped:',error.message);}
 atmosphere.hideModelSlice(cut?.base);
 await optionalV227(prepareRoadRepairV2211(liteMode),()=>applyRoadRepairV2211(T,scenes,{...trackLayers,v19:v19Detail.group},liteMode),'roadRepair');
 await optionalV227(prepareCampusTurfV2211(liteMode),async()=>{
  const result=await applyCampusTurfV2211(T,scenes,{...trackLayers,v19:v19Detail.group,outer:cut?.base,north:plaza?.group},liteMode);
  document.body.dataset.campusTurf='v2211';
  document.body.dataset.campusTurfFaces=String(result.faces);
 },'campusTurf');
 if(eastBankData&&document.body.dataset.campusTurf==='v2211'){
  await optionalV227(eastBankData,async()=>{
   const result=await applyEastBankV2211(T,scenes,{...trackLayers,v19:v19Detail.group},false);
   document.body.dataset.stadiumGrassBank=result?'v2211':'baseline';
  },'stadiumGrassBank');
 }
 if(document.body.dataset.campusTurf==='v2211'){
  await optionalV227(Promise.resolve(),async()=>{
   const result=await applyEastStrayTurfV2211(T,scenes,{...trackLayers,v19:v19Detail.group},liteMode);
   document.body.dataset.eastStrayTurf=result?'v2211':'baseline';
  },'eastStrayTurf');
 }
 try{
  await applyCampusRoadFollowupV2211(T,scenes,{...trackLayers,v19:v19Detail.group},liteMode);
 }catch(error){
  document.body.dataset.campusRoadFollowup='baseline';
  console.warn('Road detail skipped:',error.message);
 }
 const rootedLiteTrees=seatWestParkTreesV2211(T,scenes,trackLayers,liteMode);
 if(rootedLiteTrees)document.body.dataset.westParkTreeSupports=String(rootedLiteTrees);
 if(liteMode)await optionalV227(Promise.resolve(),async()=>{
  const result=await applyTrainingShoulderV2211(T,scenes,{...trackLayers,v19:v19Detail.group},liteMode);
  document.body.dataset.trainingShoulder=result?'v2211':'baseline';
 },'trainingShoulder');
 const vergePlan=prepareContinuousVergeV2212(liteMode);
 await optionalV227(vergePlan,async()=>{
  const result=await applyContinuousVergeV2212(T,scenes,{...trackLayers,v19:v19Detail.group},liteMode,vergePlan);
  document.body.dataset.continuousVerge='v2212';
  document.body.dataset.continuousVergeSourceFaces=String(result.removed);
 },'continuousVerge');
 try{await applySouthApronV2212(T,scenes,trackLayers,liteMode);}
 catch(error){document.body.dataset.southApron='baseline';console.warn('Optional south apron cleanup skipped:',error.message);}
 try{const shelf=await applyGroundShelfV2212(T,scenes,trackLayers,liteMode);document.body.dataset.groundShelf=shelf?'v2212':'lite-native';}
 catch(error){document.body.dataset.groundShelf='baseline';console.warn('Optional legacy ground removal skipped:',error.message);}
 if(document.body.dataset.continuousVerge==='v2212'){
  await optionalV227(Promise.resolve(),async()=>{
   const grade=await applyFieldGradeV2213(T,scenes,liteMode);
   document.body.dataset.fieldGrade=grade?'v2213':'baseline';
  },'fieldGrade');
 }
 if(document.body.dataset.fieldGrade==='v2213'){
  await optionalV227(Promise.resolve(),async()=>{
   const walk=await applyFieldWalkGradeV2213(T,scenes,{...trackLayers,v19:v19Detail.group},liteMode,false);
   document.body.dataset.fieldWalkGrade=walk?'v2213':'baseline';
  },'fieldWalkGrade');
 }
 if(document.body.dataset.fieldGrade==='v2213'&&document.body.dataset.fieldWalkGrade==='v2213'){
  const groundedPlan=prepareGroundedFieldV2213(liteMode);
  await optionalV227(groundedPlan,async()=>{
   const field=await applyGroundedFieldV2213(T,scenes,{...trackLayers,v19:v19Detail.group},liteMode,groundedPlan);
   document.body.dataset.groundedField=field?'v2213':'baseline';
  },'groundedField');
 }
 try{
  const orphan=applyOrphanShelfSidesV2213(T,trackLayers,liteMode);
  document.body.dataset.orphanShelfSides=liteMode?'lite-native':orphan?'v2213':'baseline';
 }catch(error){document.body.dataset.orphanShelfSides='baseline';console.warn('Optional orphan slope trim skipped:',error.message);}
 const wildlifePlan=prepareWildlifeRimV2213(liteMode);
 await optionalV227(wildlifePlan,()=>applyWildlifeRimV2213(T,trackLayers,liteMode,wildlifePlan),'wildlifeRim');
 const markedPlan=loadMarkedTerrainV2214(liteMode);
 if(document.body.dataset.groundedField==='v2213'){
  await optionalV227(markedPlan,async()=>{
   const trimmed=await trimMarkedTerrainV2214(T,scenes,{...trackLayers,v19:v19Detail.group},liteMode,markedPlan);
   document.body.dataset.markedTerrain='v2214';
   document.body.dataset.trimmedMarkedFaces=String(trimmed.faces);
  },'markedTerrain');
 }
 if(liteMode&&document.body.dataset.markedTerrain==='v2214'){
  const ovalModule=import('./oval-edge-earth-v2214.mjs');
  await optionalV227(ovalModule,async()=>{
   const {seatLiteOvalEarthV2214}=await ovalModule;
   await seatLiteOvalEarthV2214(T,scenes,{...trackLayers,v19:v19Detail.group},true);
   document.body.dataset.ovalEarth='v2214';
  },'ovalEarth');
 }
 try{clearMarkedPathPebbleV2214(T,trackLayers,liteMode);}
 catch(error){document.body.dataset.markedProps='baseline';console.warn('Optional marked pebble removal skipped:',error.message);}
 if(document.body.dataset.markedTerrain==='v2214'){
  const plan=prepareRoadsideV2215(liteMode);
  await optionalV227(plan,async()=>{
   const repair=await applyRoadsideV2215(T,scenes,{...trackLayers,v19:v19Detail.group},liteMode,plan);
   const graded=settleEastRoadV2215(T,scenes,{...trackLayers,v19:v19Detail.group},liteMode);
   document.body.dataset.eastShoulderGrade=String(graded);
   document.body.dataset.roadsideSeams='v2215';
   document.body.dataset.roadsideFaces=String(repair.faces);
  },'roadsideSeams');
 }
 try{
  await applyHallShellV2216(T,scenes,{...trackLayers,v19:v19Detail.group},liteMode);
 }catch(error){document.body.dataset.hallShell='baseline';console.warn('Optional sports hall repair skipped:',error.message);}
 atmosphere.ground.renderOrder=-100;
 const campus=assets['独立校园模型'];
 const racing=new T.Group();
 racing.name='Circuit';
 racing.add(...scenes);
 racing.visible=false;
 scene.add(campus,racing);
 atmosphere.styleContext(scene.getObjectByName('v2211_colored_surroundings'));
 const amb=new T.HemisphereLight(0xd9e7f0,0x555948,1.92);
 const sun=new T.DirectionalLight(0xffeee0,2.63);sun.position.set(490,570,-388);scene.add(amb,sun);atmosphere.setLighting(amb,sun);
 const centreX=track.points.map(p=>p[0]),centreZ=track.points.map(p=>p[2]);
 const center=new T.Vector3((Math.min(...centreX)+Math.max(...centreX))/2,0,(Math.min(...centreZ)+Math.max(...centreZ))/2);
 const ride=new T.Group();racing.add(ride);
 const shadow=new T.Mesh(new T.PlaneGeometry(2.18,3.12,4,4),new T.ShaderMaterial({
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
     float a=.29*(1.-smoothstep(.12,1.,length(p)));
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
 let wheelAngle=0,jump=true,width=0,height=0;
 const yaw=-.85,zoom=1;
 let speedFov=62, ratio=Math.min(lower?1.55:1.85,devicePixelRatio||1),dtAvg=.016,slowFrames=0;
 const head=new T.Vector3(),eye=new T.Vector3(),target=new T.Vector3(),desire=new T.Vector3();
 const viewport=$('viewport');
 const w=viewport.clientWidth||innerWidth,h=viewport.clientHeight||innerHeight;
 camera.aspect=w/h;camera.position.set(center.x+1700,1800,center.z+1850);camera.lookAt(center);
 camera.updateProjectionMatrix();
 atmosphere.apply(camera,'loading','map');ride.position.set(drive.state.x,drive.state.y,drive.state.z);
 async function firstFrame(r,safe){
  const label=safe?'兼容 3D 首帧':'3D 首帧';
  mark(label);
  $('load-status').textContent=safe?'正在准备兼容 3D 画面…':'模型已齐，正在准备首帧画面…';
  let shaderProblem='';
  r.setSize(w,h,false);
  r.debug.onShaderError=(ctx,program,vertex,fragment)=>{
   shaderProblem=ctx.getShaderInfoLog(vertex)||ctx.getShaderInfoLog(fragment)||'shader rejected';
  };
  await requireStages({[label]:async()=>{
   await atmosphere.warmup(()=>r.compileAsync?r.compileAsync(scene,camera):r.compile(scene,camera));
   return true;
  }},()=>{},safe?45000:23000,'首帧图形');
  r.render(scene,camera);
  const gl=r.getContext();
  if(shaderProblem||gl.isContextLost()||gl.getError()===gl.OUT_OF_MEMORY)
   throw new StageFailure(label,new Error(shaderProblem?'shader rejected':'graphics resource exhausted'));
 }
 try{await firstFrame(renderer,compatible);}
 catch(first){
  destroy(renderer);
  if(compatible)throw first;
  compatible=true;mark('正在切换兼容 3D');
  try{renderer=freshRenderer(true);await firstFrame(renderer,true);}
  catch(e){destroy(renderer);throw new StageFailure('兼容 3D 首帧',e);}
 }
 ratio=renderer.getPixelRatio();
 document.body.dataset.renderer=compatible?'compat':'standard';
 const canvas=renderer.domElement;
 canvas.setAttribute('aria-hidden','true');canvas.style.touchAction='none';
 canvas.addEventListener('webglcontextlost',e=>{
  e.preventDefault();canvas.hidden=true;
  mark('图形连接已中断');
  bootError('图形连接中断。请试试兼容 3D，或在系统浏览器打开。');
 });
 viewport.append(canvas);
 document.body.dataset.trackDetail=liteMode?'v21-lite':'v21';
 if(!liteMode)document.body.dataset.region='v11';
 document.body.dataset.car='formula-v11';
 campusLive(liteMode?'v21-lite':'v21');
 $('campus-state').textContent='校园 V23 · 南京工程学院江宁校区';
 document.body.dataset.coloredSurroundings='pending';
 setTimeout(async()=>{
  try {
   const {loadColoredSurroundingsV2211}=await import('./colored-surroundings-v2211.mjs');
   const {group,triangles}=await loadColoredSurroundingsV2211(T);
   atmosphere.styleContext(group);
   racing.add(group);
   document.body.dataset.coloredSurroundings='v2211';
   document.body.dataset.coloredSurroundingTriangles=String(triangles);
  } catch(error) {
   document.body.dataset.coloredSurroundings='neutral-fallback';
   console.warn('Optional surroundings unavailable:',error.message);
  }
 },0);
 return {
   jump(){jump=true;},frame(s,dt){
     const w=$('viewport').clientWidth,h=$('viewport').clientHeight;
     if(!w||!h)return;
     if(lower&&dt>0){dtAvg+=(dt-dtAvg)*.045;slowFrames++;
       if(slowFrames>80&&dtAvg>.043&&ratio>1.02){ratio=Math.max(1,ratio-.13);renderer.setPixelRatio(ratio);slowFrames=0;}}

     if(w!==width||h!==height){renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();width=w;height=h;jump=true;}
     if(racing.visible!==live){
       racing.visible=live;
       campus.visible=!live;
       jump=true;
     }
     if(phase==='browse')setOrbitViewport(w,h);
     const near=phase==='browse'?Math.max(1,browseCameraDistance()*.025):mode==='map'||!live?20:compatible?.38:.24;
     const far=phase==='browse'||mode==='map'?7600:3900;
     if(camera.near!==near||camera.far!==far){camera.near=near;camera.far=far;camera.updateProjectionMatrix();}
     ride.position.set(s.x,s.y,s.z);ride.rotation.set(-Math.atan(s.grade||0),s.heading,0,'YXZ');ride.visible=mode!=='hood'||!live;
     wheelAngle=(wheelAngle+s.speed*dt/.23)%(Math.PI*2);
     for(const f of formulaWheels){
       if(f.steer)f.pivot.quaternion.copy(f.baseSteer).multiply(deltaWheel.setFromAxisAngle(axisY,-s.steering*.39));
       f.spin.quaternion.copy(f.baseSpin).multiply(deltaWheel.setFromAxisAngle(axisX,wheelAngle));
     }
     head.set(Math.sin(s.heading),0,Math.cos(s.heading));
     if(phase==='browse'||(mode==='map'&&live)){
       const d=phase==='browse'?browseCameraDistance():orbit.distance*(w/h<.78?1.22:1),r=Math.cos(orbit.pitch)*d;
       target.set(orbit.x,2,orbit.z);
       desire.set(orbit.x+Math.cos(orbit.yaw)*r,2+Math.sin(orbit.pitch)*d,orbit.z+Math.sin(orbit.yaw)*r);
     }else if(mode==='map'||!live){
       const radial=(w/h<.83?1880:1530)*zoom;target.copy(center);target.z+=22;
       desire.set(center.x+Math.cos(yaw)*radial*.67,radial,center.z+Math.sin(yaw)*radial*.67);
     }else{
       const hood=mode==='hood', cam=followCamera(s.speed,w/h<.8,hood,reduceMotion.matches);
       desire.copy(ride.position).addScaledVector(head,hood?.48:-cam.gap);desire.y+=cam.height;
       target.copy(ride.position).addScaledVector(head,cam.lead);target.y+=hood?.49:.46;
       if(terrainHeight){
         const here=terrainHeight(s.x,s.z);
         desire.y+=terrainHeight(desire.x,desire.z)-here;
         target.y+=terrainHeight(target.x,target.z)-here;
       }
     }
     const desiredFov=live&&['chase','hood'].includes(mode)?followCamera(s.speed,w/h<.8,mode==='hood',reduceMotion.matches).fov:62;
     speedFov+=jump?desiredFov-speedFov:(desiredFov-speedFov)*(1-Math.exp(-dt*4.5));
     if(Math.abs(camera.fov-speedFov)>.10){camera.fov=speedFov;camera.updateProjectionMatrix();}
     if(jump||!live){eye.copy(desire);jump=false;}else{eye.lerp(desire,1-Math.exp(-dt*(mode==='hood'?46:24)));}
     camera.position.copy(eye);camera.lookAt(target);atmosphere.apply(camera,phase,mode);renderer.render(scene,camera);
   }};
}
const recordsKey='tianyin.v228.local-sector-records';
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
function frame(now){
 anim=requestAnimationFrame(frame);
 if(!drive||document.hidden)return;

 const dt=raceFrameSeconds(now,time)||((time&&now-time<=750)?Math.min(.25,(now-time)/1000):0);time=now;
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
 world?.frame(s,(padTesting||racePaused)?0:simDt);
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
function loadProgress(done,total,label){
 if(document.body.dataset.ready!=='loading')return;
 if(label)mark(label);
 $('load-progress').max=total+1;
 $('load-progress').value=done;
 $('load-status').textContent=(done<total?`已准备 ${done}/${total} 项模型`:'模型文件已齐')+(label?` · ${label}`:'');
 document.body.dataset.preload=`${done}/${total}`;
 if(performance.now()>retryUntil)$('welcome-note').textContent=liteMode?'赛道、赛车与轻量校园全部准备好后进入。':'网速较慢时可选轻量 3D，赛车和计时照常。';
}
let progressTimer=0;
function beginNetworkProgress(){
 const line=$('network-load-progress');
 function update(){
  const state=startupProgress();
  if(!state.bytes)return;
  line.hidden=false;
  line.textContent='已收到或取回 '+(state.bytes/1048576).toFixed(1)+' MB · 已校验 '+state.verified+' 块 · 缓存 '+state.cached+' 块'
   +(state.last>=8?' · 等待新进展 '+state.last+' 秒':'');
 }
 update();progressTimer=setInterval(update,1000);
}
function endNetworkProgress(){clearInterval(progressTimer);$('network-load-progress').hidden=true;}
function bootError(message,graphicsUnavailable=false,deadlineNote=''){
 sceneReady=false;cancelAnimationFrame(anim);endNetworkProgress();
 $('broadcast-hud').hidden=true;changePhase('loading');
 document.body.dataset.ready='error';
 $('load-status').textContent=message;
 $('welcome-note').textContent=graphicsUnavailable?'两个模式都需要 WebGL 2。请打开设备检测，或在手机系统浏览器中打开。':'可以重试、试用兼容 3D，或打开设备检测定位。';
 $('open-compat').hidden=requestedCompatible||graphicsUnavailable;
 $('open-lite').href=qualityURL(true);
 $('open-full').href=qualityURL(false);
 if(graphicsUnavailable){$('open-lite').hidden=true;$('open-full').hidden=true;}
 $('boot-details').hidden=false;
 $('boot-details').open=true;
 $('boot-report').value=startupReport(message+(deadlineNote?'\n'+deadlineNote:''),{lite:liteMode,compatible:requestedCompatible||document.body.dataset.renderer==='compat',lastStage:globalThis.NjitBootV21?.stage});
 $('copy-boot-status').textContent='';
 $('load-progress').hidden=true;
 observerButton.disabled=false;observerButton.textContent='重试加载';
 observerButton.onclick=()=>location.reload();
}
$('open-lite').href=qualityURL(true);
$('open-full').href=qualityURL(false);
$('open-lite').hidden=liteMode;
$('open-full').hidden=!liteMode;
$('open-compat').hidden=requestedCompatible;
$('copy-boot-report').addEventListener('click',async()=>{
 const report=$('boot-report'),status=$('copy-boot-status');
 if(!report.value)return;
 try{
  if(navigator.clipboard?.writeText){await navigator.clipboard.writeText(report.value);status.textContent='已复制，可以粘贴发送。';return;}
 }catch{}
 report.focus();report.select();report.setSelectionRange(0,report.value.length);
 status.textContent='已选中报告，可长按复制。';
});
if(liteMode)$('welcome-lead').textContent=quality.reason==='network'?'当前网络较慢，先准备轻量 3D。也可选择完整场景。':'正在准备轻量 3D 场景。';
let retryUntil=0;
addEventListener('trackassetretry',()=>{
 if(document.body.dataset.ready!=='loading')return;
 retryUntil=performance.now()+1800;
 $('welcome-note').textContent='正在补下未成功的资源，已下载的部分会保留。';
});
async function main(){
 try{
  mark('读取赛道和高程');beginNetworkProgress();
  const preliminaryWork=requireStages({
    '赛道路线':()=>downloadJSON(new URL('./assets/track-v16/course-v16.json',import.meta.url)),
    '围栏碰撞数据':loadTurnWallsV228,
    '原场景高程':()=>loadTerrainHeight(),
    '修订后地形高程':()=>loadTerrainHeight('track-v15/terrain-v15.json')
  },undefined,115000,'赛道与高程');
  const pending3D=prepare3D();
  const preliminary=await preliminaryWork;
  const bodyWalls=preliminary['围栏碰撞数据'],elevation=preliminary['修订后地形高程'];
  terrainHeight=elevation;terrainDelta=subtractHeightGrids(elevation,preliminary['原场景高程']);
  track=reviseCourseV228(preliminary['赛道路线']);drive=createDrive(track,{bodyWalls,elevation,sectorRecords:readRecords(),onSectorRecords:saveRecords});mapPrepare();
  document.body.dataset.collision='body';

  activateOrbit(()=>phase,()=>mode,()=>world?.jump());
  world=await make3D(pending3D);document.body.dataset.render='3d';
  $('load-progress').value=$('load-progress').max;
  sceneReady=true;document.body.dataset.ready='yes';mark('3D 已就绪');endNetworkProgress();
  requestAnimationFrame(frame);
  changePhase('choice');
 }catch(err){
  console.warn('Scene stayed at loading:',err.message,err.cause?.message);
  const kind=err.cause?.kind;
  const shortage=['http','idle','timeout','network','size','integrity'].includes(kind)?'，资源传输未完成':kind==='decode'?'，模型未能解包':'';
  const last=globalThis.NjitBootV21?.stage;
  bootError(err instanceof StageFailure?`未就绪：${err.message}${shortage}。请重试。`:`未就绪：${last||'启动脚本'}。请打开设备检测。`,
    err instanceof StageFailure&&err.message.includes('WebGL 2'),err.deadlineNote||'');

 }
}
main();
