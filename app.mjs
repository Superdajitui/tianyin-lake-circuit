import {raceAudio} from './engine-audio-v17.mjs?v=17';
import {paintPapaya} from './livery-papaya-v15.mjs?v=15';
import {installMeshFence} from './fence-mesh-v17.mjs?v=17';
import {requireStages,checkedImage,StageFailure} from './boot-v15.mjs?v=15';
import {loadBakedCampus} from './visual-v17.mjs?v=17';
import {loadTerrainHeight,makeTerrainRenderer,subtractHeightGrids} from './terrain-height-v15.mjs?v=15';
import {loadBodyCollision} from './body-collision-v16.mjs?v=16';
import {clearLitePaint,clearBasePaint,loadVisualTrack} from './track-visual-v13.mjs?v=13';
import {replacedRoadBatchNames} from './roads-v11-replaced.mjs';
import {surfaceFinish} from './photo-look.mjs?v=13';
import {loadCampus,loadScenery,loadRoads,loadRegion,loadTrackFinish,campusLive,campus2D} from './campus-model.mjs?v=17';
import {createBroadcast} from './broadcast.mjs?v=13';
import {orbit,orbitZoom,orbitMove,orbitHome,activateOrbit} from './modes-v16.mjs?v=16';
import {createDrive} from './drive.mjs?v=17';
import {raceFrameSeconds,SPEEDOMETER_MAX,followCamera} from './drive-timing-v15.mjs?v=15';
const $=id=>document.getElementById(id);
const C=['#ff8171','#ffd680','#6ce2ee'];
const KM=3.6;
const reduceMotion=matchMedia('(prefers-reduced-motion: reduce)');
const feedback=()=>{for(const button of controls){if([...held.values()].includes(button.dataset.action))button.dataset.held='true';else delete button.dataset.held;}};
let terrainHeight=null,terrainDelta=null,visibleFences=null;
let sceneReady=false;
const params=new URLSearchParams(location.search);
const liteMode=params.get('lite')==='1',flatMode=params.get('flat')==='1';
let track,drive,world,live=false,mode='map',phase='loading',intro=null,noticeUntil=0,time=0,anim=0,statusCache='';
const held=new Map(),keys=new Set();
const parts=[...document.querySelectorAll('[data-sector]')];
const overlay=$('welcome'), fallback=$('fallback'), notice=$('notice'), controls=[...document.querySelectorAll('[data-action]')];
const observerButton=$('start');
const engineAudio=raceAudio($('engine-sound'));
$('engine-sound').addEventListener('click',()=>engineAudio.toggle());
function say(s,until=2.2){notice.textContent=s;notice.hidden=false;noticeUntil=performance.now()+until*1000}
const keyMap={ArrowUp:'gas',KeyW:'gas',ArrowDown:'brake',KeyS:'brake',ArrowLeft:'left',KeyA:'left',ArrowRight:'right',KeyD:'right'};
addEventListener('keydown',e=>{
  if(e.metaKey||e.ctrlKey||e.altKey)return;
  if(phase==='browse'&&!/BUTTON|INPUT|A/.test(document.activeElement?.tagName||'')){
    const moves={ArrowLeft:[24,0],ArrowRight:[-24,0],ArrowUp:[0,20],ArrowDown:[0,-20]};
    if(moves[e.key]){orbitMove(...moves[e.key],document.body.dataset.render==='2d');world?.jump();e.preventDefault();return;}
    if(e.key==='+'||e.key==='-'){orbitZoom(e.key==='+'?.82:1.22);world?.jump();e.preventDefault();return;}
  }
  if(!live)return;
  if(keyMap[e.code]){keys.add(keyMap[e.code]);e.preventDefault();}
  if(e.repeat)return;
  if(e.code==='KeyR'){reset();e.preventDefault();}
  if(e.code==='KeyC')selectMode(mode==='chase'?'hood':'chase');
});
addEventListener('keyup',e=>{if(keyMap[e.code])keys.delete(keyMap[e.code])});
function clear(){keys.clear();held.clear();controls.forEach(b=>delete b.dataset.held)}
addEventListener('blur',clear);
document.addEventListener('visibilitychange',()=>{if(document.hidden){clear();time=0;engineAudio.hidden();}else if(live){engineAudio.visible();}});
for(const b of controls){
  const unhold=id=>{if(held.delete(id))feedback();};
  const drop=e=>unhold(e.pointerId);
  const keyboardId='k-'+b.dataset.action;
  b.addEventListener('keydown',e=>{
    if(!live||!['Enter',' '].includes(e.key))return;
    e.preventDefault();held.set(keyboardId,b.dataset.action);feedback();
  });
  b.addEventListener('keyup',e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();unhold(keyboardId);}});
  b.addEventListener('blur',()=>unhold(keyboardId));
  for(const event of ['selectstart','contextmenu','dragstart'])b.addEventListener(event,e=>e.preventDefault());
  b.addEventListener('touchstart',e=>{if(live)e.preventDefault();},{passive:false});
  b.addEventListener('pointerdown',e=>{
    if(!live||(e.pointerType==='mouse'&&e.button!==0))return;
    e.preventDefault();b.setPointerCapture?.(e.pointerId);held.set(e.pointerId,b.dataset.action);feedback();
  });
  b.addEventListener('pointermove',e=>{
    if(!live||!held.has(e.pointerId)||e.pointerType==='mouse')return;
    for(const peer of b.parentElement.querySelectorAll('button[data-action]')){
      const r=peer.getBoundingClientRect();
      if(e.clientX>r.left+4&&e.clientX<r.right-4&&e.clientY>r.top+4&&e.clientY<r.bottom-4&&held.get(e.pointerId)!==peer.dataset.action){
        held.set(e.pointerId,peer.dataset.action);feedback();break;
      }
    }
  });
  for(const evt of ['pointerup','pointercancel','lostpointercapture'])b.addEventListener(evt,drop);
}
// Touch taps on HUD controls should also work directly after a swipe or a pedal hold.
// Some mobile browsers omit the synthesized click in that sequence.
const hud=$('app'), pendingTaps=new Map();
let manualTap=null;
const hudButton=target=>target?.closest?.('button:not([data-action])');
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
function active(a){return keys.has(a)||[...held.values()].includes(a)}
const fmt=s=>{if(s==null)return '—';s=Math.max(0,Math.floor(s*1000+1e-5));return String(Math.floor(s/60000))+':'+String(Math.floor(s/1000)%60).padStart(2,'0')+'.'+String(s%1000).padStart(3,'0')};
function selectMode(m){
 mode=m;document.body.dataset.mode=m;
 for(const b of document.querySelectorAll('.mode'))b.setAttribute('aria-pressed',String(b.dataset.mode===m));
 world?.jump();
}
for(const b of document.querySelectorAll('.mode'))b.addEventListener('click',()=>selectMode(b.dataset.mode));
function reset(){if(!drive)return;clear();drive.reset();selectMode('chase');say('已回到起终点',1.1)}
$('reset').addEventListener('click',reset);

function changePhase(next){
 if(next!=='loading'&&!sceneReady)return;
 const tools=document.querySelector('.experience-tools');tools.hidden=tools.inert=next!=='drive'&&next!=='browse';
 clear();time=0;notice.hidden=true;noticeUntil=0;phase=next;live=next==='drive';
 document.body.dataset.phase=next;
 overlay.hidden=next!=='loading';$('experience-choice').hidden=next!=='choice';
 $('switch-experience').textContent=live?'自由浏览校园':'驶上赛道';
 if(next==='drive'){selectMode('chase');engineAudio.enter();say('按下油门开始计时',1.7);}else engineAudio.leave();
 if(next==='browse'||next==='choice')selectMode('map');
 if(next==='choice')$('choose-drive').focus({preventScroll:true});
 if(next==='browse'||next==='drive')$('switch-experience').focus({preventScroll:true});
}
function startFilm(){
 if(!sceneReady||!intro)return;
 changePhase('broadcast');intro.start(performance.now());world?.jump();
}
$('choose-drive').addEventListener('click',()=>changePhase('drive'));
$('choose-browse').addEventListener('click',()=>{orbitHome();changePhase('browse')});
$('replay-intro').addEventListener('click',startFilm);
$('restart-broadcast').addEventListener('click',startFilm);
$('switch-experience').addEventListener('click',()=>changePhase(live?'browse':'drive'));
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const mvec=document.createElement('canvas');mvec.width=366;mvec.height=246;
let mapRange;
function mapPrepare(){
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
 const [x,y]=mapRange(s.x,s.z);c.beginPath();c.arc(x,y,6,0,Math.PI*2);c.fillStyle='#e5ffb8';c.fill();c.strokeStyle='#06131d';c.lineWidth=1.5;c.stroke();
}
function makeFallback(campusMap,regionMap){
 const c=fallback.getContext('2d');
 let fencePath=null;
 if(visibleFences&&typeof Path2D!=='undefined'){
   fencePath=new Path2D();
   for(const ring of visibleFences){
    for(let i=0;i<ring.length;i++){const [x,z]=ring[i];if(i===0)fencePath.moveTo(x,z);else fencePath.lineTo(x,z);}
    fencePath.closePath();
   }
 }
 fallback.hidden=false;
 return {
  jump(){},
  frame(s){
   const d=Math.min(1.5,devicePixelRatio||1),w=Math.round(fallback.clientWidth*d),h=Math.round(fallback.clientHeight*d);
   if(w!==fallback.width||h!==fallback.height){fallback.width=w;fallback.height=h;}
   const overview=mode==='map'||!live;
   const pano=phase==='browse'||(live&&mode==='map'),film=phase==='broadcast'&&intro?.pose;
   const size=pano?Math.min(w,h)/(1450*orbit.distance/1065):film?Math.min(w,h)/clamp(Math.hypot(film.eye[0]-film.target[0],film.eye[1]-film.target[1],film.eye[2]-film.target[2]),230,1850):overview?Math.min(w,h)/1450:Math.min(w,h)/(mode==='hood'?40:57);
   const X=pano?orbit.x:film?film.target[0]:overview?0:s.x, Z=pano?orbit.z:film?film.target[2]:overview?0:s.z;
   c.setTransform(1,0,0,1,0,0);c.fillStyle='#233938';c.fillRect(0,0,w,h);
   c.translate(w/2,overview?h/2:h*.60);if(!overview)c.rotate(s.heading+Math.PI);
   c.scale(size,size);c.translate(-X,-Z);
   if(regionMap.complete&&regionMap.naturalWidth)c.drawImage(regionMap,-2450,-2500,4900,5300);
   if(campusMap.complete&&campusMap.naturalWidth)c.drawImage(campusMap,-905*.923,-825*.923,1714*.923,2048*.923);
   const p=track.points;
   if(fencePath){
     c.fillStyle='#27353b';c.fill(fencePath,'evenodd');
     c.strokeStyle='#17252b';c.lineWidth=.32;c.stroke(fencePath);
   }else{
     c.beginPath();p.forEach((u,i)=>i?c.lineTo(u[0],u[2]):c.moveTo(u[0],u[2]));c.closePath();c.lineJoin='round';c.strokeStyle='#27353b';c.lineWidth=10.2;c.stroke();
   }
   if(!overview){
     const a=p[0],b=p[1];c.save();c.translate(a[0],a[2]);
     const angle=Math.atan2(b[0]-a[0],b[2]-a[2]);c.rotate(-angle);
     for(let col=0;col<8;col++)for(let row=0;row<2;row++){
       c.fillStyle=(col+row)%2?'#0a1821':'#eef3dc';c.fillRect(-4.08+col*1.02,-.62+row*.62,1.02,.62);
     }
     c.restore();
   }
   c.save();c.translate(s.x,s.z);c.rotate(-s.heading);c.fillStyle='#101820';
   for(const x of [-.62,.62])for(const z of [-.68,.68])c.fillRect(x-.115,z-.205,.23,.41);
   c.fillRect(-.65,-1.06,1.30,.21);c.fillRect(-.65,.94,1.30,.16);
   c.fillStyle='#ff820d';c.beginPath();c.moveTo(0,1.04);c.lineTo(.17,.46);c.lineTo(.47,.16);c.lineTo(.42,-.47);c.lineTo(.17,-.91);c.lineTo(-.17,-.91);c.lineTo(-.42,-.47);c.lineTo(-.47,.16);c.lineTo(-.17,.46);c.closePath();c.fill();
   c.fillStyle='#20343c';c.fillRect(-.20,-.31,.40,.55);c.restore();
  }
 };
}
async function make3D(mdl){
 const [T,L]=await Promise.all([import('three'),import('./vendor/addons/loaders/GLTFLoader.js')]);
 const lower=matchMedia('(any-pointer: coarse)').matches;
 const liftRetainedLayers=makeTerrainRenderer(T,terrainHeight),adjustBakedV14=makeTerrainRenderer(T,terrainDelta);
 let renderer;
 try{renderer=new T.WebGLRenderer({antialias:true,powerPreference:'default',alpha:false,logarithmicDepthBuffer:true});}
 catch(err){throw new StageFailure('设备暂时无法启动 3D',err);}
 renderer.setPixelRatio(Math.min(lower?1.55:1.85,devicePixelRatio||1));
 renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.13;
 const scene =new T.Scene();
 const skyC=new T.Color('#829ea6');scene.background=skyC;
 scene.fog=new T.FogExp2('#aabdc2',.00025);
 const sky=new T.Mesh(new T.SphereGeometry(3000,28,15),new T.ShaderMaterial({
  side:T.BackSide,depthWrite:false,fog:false,
  vertexShader:'varying vec3 vSky;void main(){vSky=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:'varying vec3 vSky;void main(){vec3 d=normalize(vSky);float y=smoothstep(-0.08,0.65,d.y);float sun=pow(max(0.,dot(d,normalize(vec3(.23,.48,-.72)))),12.);vec3 c=mix(vec3(.55,.67,.69),vec3(.18,.38,.54),y)+sun*vec3(.21,.15,.08);gl_FragColor=vec4(c,1.);}'
 }));sky.renderOrder=-10;sky.frustumCulled=false;scene.add(sky);

 const jobs={
   '校园建筑与基础地形':()=>liteMode?new L.GLTFLoader().loadAsync(mdl).then(gl=>gl.scene):loadCampus(new L.GLTFLoader()),
   '赛道围栏':()=>loadVisualTrack(new L.GLTFLoader()),
   '精细路面和校园细节':()=>loadBakedCampus(new L.GLTFLoader()),
   '道路与操场修补层':()=>loadBakedCampus(new L.GLTFLoader(),'correction'),
   '上坡与周边建模':()=>loadBakedCampus(new L.GLTFLoader(),'v15'),
   '直角弯与半环岛':()=>loadBakedCampus(new L.GLTFLoader(),'v16'),
   '球场与道路场景更新':()=>loadBakedCampus(new L.GLTFLoader(),'v17'),
   '赛车模型':()=>new L.GLTFLoader().loadAsync('./assets/vehicle-v11/formula-v11.glb').then(gl=>gl.scene)
 };
 if(!liteMode)Object.assign(jobs,{
  '普通道路和步道':()=>loadRoads(new L.GLTFLoader()),
  '绿化和附属建筑':()=>loadScenery(new L.GLTFLoader()),
  '校外建筑和地景':()=>loadRegion(new L.GLTFLoader()),
  '起终点和发车格':()=>loadTrackFinish(new L.GLTFLoader())
 });
 let assets;
 try{assets=await requireStages(jobs,loadProgress);}
 catch(err){renderer.dispose();throw err;}
 if(renderer.getContext().isContextLost())throw new StageFailure('显卡连接已中断');
 const base=assets['校园建筑与基础地形'];
 const visualTrack=assets['赛道围栏'];
 const bakedCampus=assets['精细路面和校园细节'];
 const detailFix=assets['道路与操场修补层'];
 const v15Patch=assets['上坡与周边建模'];
 const v16Turn=assets['直角弯与半环岛'];
 const v17Detail=assets['球场与道路场景更新'];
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
 const scenes=[base,visualTrack.group,bakedCampus.group,detailFix.group,v15Patch.group,v16Turn.group,v17Detail.group];
 const lifted=[base,visualTrack.group];
 trackLayers.v13=visualTrack.group;trackLayers.v14=bakedCampus.group;trackLayers.v14fix=detailFix.group;trackLayers.v15=v15Patch.group;trackLayers.v16=v16Turn.group;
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
 await Promise.all([...lifted.map(liftRetainedLayers),adjustBakedV14(bakedCampus.group),adjustBakedV14(detailFix.group)]);
 if(!visualTrack.setVisibility(trackLayers)||!bakedCampus.update(trackLayers))throw new StageFailure('赛道路面和校园细节匹配');
 detailFix.update(trackLayers);
 const refined=v15Patch.update(trackLayers);
 if(!liteMode&&!refined)throw new StageFailure('上坡与周边细节匹配');
 try{if(!v16Turn.update(trackLayers))throw Error('missing turn');}
 catch(err){throw new StageFailure('直角弯与环岛边界匹配',err);}
 try{if(!v17Detail.update(trackLayers))throw Error('missing campus refinements');}
 catch(err){throw new StageFailure('球场及道路边界匹配',err);}
 surfaceFinish(v17Detail.group,{mobile:lower});
 const raceDeck=v16Turn.group.getObjectByName('v16_circuit_deck')??bakedCampus.group.getObjectByName('v14_circuit_deck');
 if(liteMode){
  const decals=[];base.traverse(o=>{if(o.isMesh&&/^Timing_[0-9]+_[0-9]+$/.test(o.name))decals.push(o.name);});
  seatTimingPaint(raceDeck,base,decals);
 }else seatTimingPaint(raceDeck,trackLayers.finish);
 surfaceFinish(bakedCampus.group,{mobile:lower});surfaceFinish(detailFix.group,{mobile:lower});surfaceFinish(v15Patch.group,{mobile:lower});surfaceFinish(v16Turn.group,{mobile:lower});
 installMeshFence(T,v16Turn.group);
 if(!installMeshFence(T,v17Detail.group))throw new StageFailure('篮球场围网匹配');
 if(!installMeshFence(T,liteMode?visualTrack.group:base))throw new StageFailure('赛道围网匹配');
 scene.add(...scenes);
 const amb=new T.HemisphereLight(0xd9e7f0,0x555948,1.92);
 const sun=new T.DirectionalLight(0xffeee0,2.63);sun.position.set(490,570,-388);scene.add(amb,sun);
 const exterior=new T.Mesh(new T.PlaneGeometry(10000,10000),new T.MeshLambertMaterial({color:'#253c42'}));
 exterior.rotation.x=-Math.PI/2;exterior.position.y=-18;scene.add(exterior);
 const centreX=track.points.map(p=>p[0]),centreZ=track.points.map(p=>p[2]);
 const center=new T.Vector3((Math.min(...centreX)+Math.max(...centreX))/2,0,(Math.min(...centreZ)+Math.max(...centreZ))/2);
 const ride=new T.Group();scene.add(ride);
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
 $('load-status').textContent='模型已齐，正在准备首帧画面…';
 const canvas=renderer.domElement;
 canvas.setAttribute('aria-hidden','true');canvas.style.touchAction='none';
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();canvas.hidden=true;bootError('图形已中断，可以重试完整场景。');});
 const viewport=$('viewport');
 const w=viewport.clientWidth||innerWidth,h=viewport.clientHeight||innerHeight;
 renderer.setSize(w,h,false);
 camera.aspect=w/h;camera.position.set(center.x+1700,1800,center.z+1850);camera.lookAt(center);camera.updateProjectionMatrix();
 sky.position.copy(camera.position);ride.position.set(drive.state.x,drive.state.y,drive.state.z);
 let shaderProblem=false;
 renderer.debug.onShaderError=(ctx,program,vertex,fragment)=>{
   shaderProblem=true;console.error('3D shader failed',ctx.getShaderInfoLog(vertex),ctx.getShaderInfoLog(fragment));
 };
 await requireStages({'首帧图形准备':async()=>{if(renderer.compileAsync)await renderer.compileAsync(scene,camera);else renderer.compile(scene,camera);return true;}},()=>{},60000);
 renderer.render(scene,camera);
 if(shaderProblem||renderer.getContext().isContextLost()){renderer.dispose();throw new StageFailure('首帧渲染校验');}
 viewport.append(canvas);fallback.hidden=true;
 document.body.dataset.trackDetail=liteMode?'v17-lite':'v17';
 if(!liteMode)document.body.dataset.region='v11';
 document.body.dataset.car='formula-v11';
 campusLive(liteMode?'v17-lite':'v17');
 return {
   jump(){jump=true;},frame(s,dt){
     const w=$('viewport').clientWidth,h=$('viewport').clientHeight;
     if(!w||!h)return;
     if(lower&&dt>0){dtAvg+=(dt-dtAvg)*.045;slowFrames++;
       if(slowFrames>80&&dtAvg>.043&&ratio>1.02){ratio=Math.max(1,ratio-.13);renderer.setPixelRatio(ratio);slowFrames=0;}}

     if(w!==width||h!==height){renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();width=w;height=h;jump=true;}
     const near=phase==='browse'?Math.max(1,orbit.distance*.025):mode==='map'||!live?20:.24;
     const far=phase==='browse'||mode==='map'?7600:3900;
     if(camera.near!==near||camera.far!==far){camera.near=near;camera.far=far;camera.updateProjectionMatrix();}
     ride.position.set(s.x,s.y,s.z);ride.rotation.set(-Math.atan(s.grade||0),s.heading,0,'YXZ');ride.visible=mode!=='hood'||!live;
     wheelAngle=(wheelAngle+s.speed*dt/.23)%(Math.PI*2);
     for(const f of formulaWheels){
       if(f.steer)f.pivot.quaternion.copy(f.baseSteer).multiply(deltaWheel.setFromAxisAngle(axisY,-s.steering*.39));
       f.spin.quaternion.copy(f.baseSpin).multiply(deltaWheel.setFromAxisAngle(axisX,wheelAngle));
     }
     head.set(Math.sin(s.heading),0,Math.cos(s.heading));
     const shot=phase==='broadcast'?intro?.pose:null;
     if(shot){
       desire.set(...shot.eye);target.set(...shot.target);
     }else if(phase==='browse'||(mode==='map'&&live)){
       const d=orbit.distance*(w/h<.78?1.22:1),r=Math.cos(orbit.pitch)*d;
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
     camera.position.copy(eye);camera.lookAt(target);sky.position.copy(eye);renderer.render(scene,camera);
   }};
}
const recordsKey='tianyin.v16.local-sector-records';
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
function frame(now){
 anim=requestAnimationFrame(frame);
 if(!drive||document.hidden)return;
 if(phase==='broadcast')intro.tick(now);
 const dt=raceFrameSeconds(now,time)||((time&&now-time<=750)?Math.min(.25,(now-time)/1000):0);time=now;
 const i={throttle:active('gas')?1:0,brake:active('brake')?1:0,steer:Number(active('right'))-Number(active('left'))};
 const s=live?drive.step(dt,i):drive.state;
 const tone=live?engineAudio.update(s.speed,i.throttle,i.brake,dt):null;
 world?.frame(s,dt);
 if(now<noticeUntil)notice.hidden=false;else if(!notice.hidden)notice.hidden=true;
 if(now-(window.lastHud??0)>37){
   window.lastHud=now;sectorHUD(s.sectors);
   const speedCue=live&&!reduceMotion.matches?clamp((Math.abs(s.speed)-30)/38,0,1):0;
   $('speed-wash').style.opacity=String(speedCue*.45);
   $('lap').textContent=String(s.lap).padStart(2,'0');$('elapsed').textContent=fmt(s.elapsed);$('best').textContent=fmt(s.best);
   $('speed').textContent=String(Math.round(Math.abs(s.speed)*KM)).padStart(2,'0');
   $('gear').textContent=s.speed<-.12?'倒车':s.crash>.22?'碰撞':s.onKerb?'路肩':tone&&s.speed>.8?`${tone.gear} 挡`:'前进';
   $('power').style.width=Math.min(100,Math.abs(s.speed)/SPEEDOMETER_MAX*100)+'%';miniUpdate(s);
   document.body.dataset.segment=s.segment;document.body.dataset.distanceM=s.distance.toFixed(1);document.body.dataset.completed=s.completed;
 }
}
function loadProgress(done,total,label){
 $('load-progress').max=total+1;
 $('load-progress').value=done;
 $('load-status').textContent=(done<total?`已准备 ${done}/${total} 项模型`:'模型文件已齐')+(label?` · ${label}`:'');
 document.body.dataset.preload=`${done}/${total}`;
}
function bootError(message){
 sceneReady=false;cancelAnimationFrame(anim);
 $('broadcast-hud').hidden=true;changePhase('loading');
 document.body.dataset.ready='error';
 $('load-status').textContent=message;
 $('welcome-note').textContent='完整场景就绪前不会进入驾驶。';
 $('load-progress').hidden=true;
 $('open-flat').hidden=flatMode;
 observerButton.disabled=false;observerButton.textContent='重试加载';
 observerButton.onclick=()=>location.reload();
}
async function main(){
 try{
  const preliminary=await requireStages({
    '赛道路线':async()=>{const r=await fetch('./assets/track-v16/course-v16.json');return r.ok?r.json():null;},
    '围栏碰撞数据':loadBodyCollision,
    '原场景高程':()=>loadTerrainHeight(),
    '修订后地形高程':()=>loadTerrainHeight('track-v15/terrain-v15.json')
  });
  const bodyWalls=preliminary['围栏碰撞数据'],elevation=preliminary['修订后地形高程'];
  terrainHeight=elevation;terrainDelta=subtractHeightGrids(elevation,preliminary['原场景高程']);visibleFences=bodyWalls.rings;
  track=preliminary['赛道路线'];drive=createDrive(track,{bodyWalls,elevation,sectorRecords:readRecords(),onSectorRecords:saveRecords});mapPrepare();
  document.body.dataset.collision='body';
  intro=createBroadcast(track,{host:$('broadcast-hud'),onEnd:()=>changePhase('choice')});
  activateOrbit(()=>phase,()=>mode,()=>document.body.dataset.render,()=>world?.jump());
  if(flatMode){
   $('welcome-lead').textContent='正在准备平面驾驶地图。';
   const maps=await requireStages({
    '校园平面地图':()=>checkedImage('./assets/roads-v11/campus-map.webp'),
    '校外平面地图':()=>checkedImage('./assets/region-v11/region-map.webp')
   },loadProgress);
   world=makeFallback(maps['校园平面地图'],maps['校外平面地图']);
   document.body.dataset.render='2d';campus2D();
  }else{
   world=await make3D('./assets/route-v07.glb');document.body.dataset.render='3d';
  }
  $('load-progress').value=$('load-progress').max;
  sceneReady=true;document.body.dataset.ready='yes';
  requestAnimationFrame(frame);
  observerButton.disabled=false;observerButton.textContent='播放赛道介绍';observerButton.onclick=startFilm;
  if(document.hidden){
   const resume=()=>{if(!document.hidden){document.removeEventListener('visibilitychange',resume);if(phase==='loading')startFilm();}};
   document.addEventListener('visibilitychange',resume);
  }else startFilm();
 }catch(err){
  console.warn('Scene stayed at loading:',err.message,err.cause?.message);
  bootError(err instanceof StageFailure?`未就绪：${err.message}。请重试。`:'场景未能完成加载。请重试。');
 }
}
main();
