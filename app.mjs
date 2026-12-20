import {loadBakedCampus} from './visual-v14.mjs?v=14';
import {loadTerrainHeight,makeTerrainRenderer} from './terrain-height-v14.mjs?v=14';
import {loadBodyCollision} from './body-collision-v14.mjs?v=14';
import {loadFenceCollision} from './fence-collision-v13.mjs?v=13';
import {clearLitePaint,clearBasePaint,loadVisualTrack} from './track-visual-v13.mjs?v=13';
import {replacedRoadBatchNames} from './roads-v11-replaced.mjs';
import {surfaceFinish} from './photo-look.mjs?v=13';
import {loadCampus,loadScenery,loadRoads,loadRegion,loadTrackFinish,campusLive,campus2D} from './campus-model.mjs?v=14';
import {createBroadcast} from './broadcast.mjs?v=13';
import {orbit,orbitZoom,orbitMove,orbitHome,activateOrbit} from './modes.mjs?v=12';
import {createDrive} from './drive.mjs?v=14';
import {raceFrameSeconds,SPEEDOMETER_MAX,followCamera} from './drive-timing.mjs?v=11';
const $=id=>document.getElementById(id);
const C=['#ff8171','#ffd680','#6ce2ee'];
const KM=3.6;
const reduceMotion=matchMedia('(prefers-reduced-motion: reduce)');
const feedback=()=>{for(const button of controls){if([...held.values()].includes(button.dataset.action))button.dataset.held='true';else delete button.dataset.held;}};
let terrainHeight=null,visibleFences=null;
let track,drive,world,live=false,mode='map',phase='loading',intro=null,noticeUntil=0,time=0,anim=0,statusCache='';
const held=new Map(),keys=new Set();
const parts=[...document.querySelectorAll('[data-sector]')];
const overlay=$('welcome'), fallback=$('fallback'), notice=$('notice'), controls=[...document.querySelectorAll('[data-action]')];
const observerButton=$('start');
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
document.addEventListener('visibilitychange',()=>{if(document.hidden){clear();time=0}});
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
 clear();time=0;notice.hidden=true;noticeUntil=0;phase=next;live=next==='drive';
 document.body.dataset.phase=next;
 overlay.hidden=next!=='loading';$('experience-choice').hidden=next!=='choice';
 $('switch-experience').textContent=live?'自由浏览校园':'驶上赛道';
 if(next==='drive'){selectMode('chase');say('按下油门开始计时',1.7);}
 if(next==='browse'||next==='choice')selectMode('map');
 if(next==='choice')$('choose-drive').focus({preventScroll:true});
 if(next==='browse'||next==='drive')$('switch-experience').focus({preventScroll:true});
}
function startFilm(){
 if(!intro)return;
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
function makeFallback(){
 const c=fallback.getContext('2d');
 const campusMap=new Image(); campusMap.onerror=()=>{campusMap.onerror=null;campusMap.src='./assets/roads-v10/campus-map.webp'}; campusMap.src='./assets/roads-v11/campus-map.webp';
 const regionMap=new Image();regionMap.src='./assets/region-v11/region-map.webp';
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
   c.fillStyle='#b6eb82';c.beginPath();c.moveTo(0,1.04);c.lineTo(.17,.46);c.lineTo(.47,.16);c.lineTo(.42,-.47);c.lineTo(.17,-.91);c.lineTo(-.17,-.91);c.lineTo(-.42,-.47);c.lineTo(-.47,.16);c.lineTo(-.17,.46);c.closePath();c.fill();
   c.fillStyle='#20343c';c.fillRect(-.20,-.31,.40,.55);c.restore();
  }
 };
}
async function make3D(mdl){
 const [T,L]=await Promise.all([import('three'),import('./vendor/addons/loaders/GLTFLoader.js')]);
 const lower=matchMedia('(any-pointer: coarse)').matches;
 const liftRetainedLayers=makeTerrainRenderer(T,terrainHeight);
 const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'default',alpha:false,logarithmicDepthBuffer:true});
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

 const camera=new T.PerspectiveCamera(62,1,.30,3900);const model=(await new L.GLTFLoader().loadAsync(mdl)).scene;
 clearLitePaint(model);surfaceFinish(model,{mobile:lower});await liftRetainedLayers(model);scene.add(model);
 const trackLayers={lite:model};
 const resnapped=new WeakSet(), decalRay=new T.Raycaster(), decalP=new T.Vector3(), decalDown=new T.Vector3(0,-1,0);
 function seatTimingPaint(deck,finish){
   if(!deck?.isMesh||!finish||resnapped.has(finish))return;
   deck.updateWorldMatrix(true,false);finish.updateWorldMatrix(true,true);
   for(const name of ['v12_timing_white','v12_timing_black','v12_grid_white']){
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
 let visualTrack=null,bakedCampus=null,detailFix=null;
 const syncTrackLayers=()=>{
   if(renderer.getContext().isContextLost())return;
   const classic=visualTrack?.setVisibility(trackLayers);
   const baked=bakedCampus?.update(trackLayers);
   if(detailFix)detailFix.update(trackLayers);
   if(baked)seatTimingPaint(bakedCampus.group.getObjectByName('v14_circuit_deck'),trackLayers.finish);
   if(baked||classic)document.body.dataset.trackDetail=baked||classic;
 };
 void loadVisualTrack(new L.GLTFLoader()).then(async overlay=>{
   if(!overlay||renderer.getContext().isContextLost())return;
   await liftRetainedLayers(overlay.group);
   if(renderer.getContext().isContextLost())return;
   visualTrack=overlay;trackLayers.v13=overlay.group;syncTrackLayers();scene.add(overlay.group);
 });
 if(terrainHeight)void loadBakedCampus(new L.GLTFLoader()).then(layer=>{
   if(!layer||renderer.getContext().isContextLost())return;
   bakedCampus=layer;trackLayers.v14=layer.group;surfaceFinish(layer.group,{mobile:lower});syncTrackLayers();scene.add(layer.group);
 });
 if(terrainHeight)void loadBakedCampus(new L.GLTFLoader(),true).then(layer=>{
   if(!layer||renderer.getContext().isContextLost())return;
   detailFix=layer;surfaceFinish(layer.group,{mobile:lower});syncTrackLayers();scene.add(layer.group);
 });
 const amb=new T.HemisphereLight(0xd9e7f0,0x555948,1.92);
 const sun=new T.DirectionalLight(0xffeee0,2.63);sun.position.set(490,570,-388);scene.add(amb,sun);
 const exterior=new T.Mesh(new T.PlaneGeometry(10000,10000),new T.MeshLambertMaterial({color:'#253c42'}));
 exterior.rotation.x=-Math.PI/2;exterior.position.y=-18;scene.add(exterior);
 const bounds=new T.Box3().setFromObject(model);const center=bounds.getCenter(new T.Vector3());center.y=0;
 const ride=new T.Group(),backupRide=new T.Group();scene.add(ride);ride.add(backupRide);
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
 const colors={body:new T.MeshStandardMaterial({color:'#c7ed68',roughness:.51}),stripe:new T.MeshStandardMaterial({color:'#13201b',roughness:.7}),tyre:new T.MeshStandardMaterial({color:'#17181b',roughness:.96}),helmet:new T.MeshStandardMaterial({color:'#f0f4e4',roughness:.38}),rear:new T.MeshStandardMaterial({color:'#fc3d2a',emissive:'#d22d20',emissiveIntensity:.6})};
 const make=(g,m,x,y,z)=>{const q=new T.Mesh(g,m);q.position.set(x,y,z);backupRide.add(q);return q};
 const box=(w,h,d,m,x,y,z)=>make(new T.BoxGeometry(w,h,d),m,x,y,z);
 box(1.34,.15,2.01,colors.stripe,0,.22,0);box(1.04,.21,1.13,colors.body,0,.33,.17);box(.76,.22,.44,colors.body,0,.37,.79);
 box(.48,.32,.48,colors.stripe,0,.48,-.30);box(.38,.42,.38,colors.helmet,0,.74,-.15);
 box(.76,.105,.06,colors.rear,0,.35,-1.02);
 const wheel=[],front=[];
 for (const x of [-.62,.62])for(const z of [-.68,.68]){
  const pivot=new T.Group();pivot.position.set(x,.23,z);backupRide.add(pivot);
  const rolling=new T.Group();pivot.add(rolling);
  const q=new T.Mesh(new T.CylinderGeometry(.215,.215,.205,12),colors.tyre);q.rotation.z=Math.PI/2;rolling.add(q);wheel.push(rolling);if(z>0)front.push(pivot);
 }
 const wheelKeys=['FL','FR','RL','RR'];
 const axisX=new T.Vector3(1,0,0),axisY=new T.Vector3(0,1,0),deltaWheel=new T.Quaternion();
 let formulaWheels=null,wheelAngle=0;
 void new L.GLTFLoader().loadAsync('./assets/vehicle-v11/formula-v11.glb').then(gl=>{
   if(renderer.getContext().isContextLost())return;
   const next=wheelKeys.map((key,id)=>{
     const pivot=gl.scene.getObjectByName('Wheel_'+key),spin=gl.scene.getObjectByName('Spin_'+key);
     if(!pivot||!spin)return null;
     return {pivot,spin,steer:id<2,baseSteer:pivot.quaternion.clone(),baseSpin:spin.quaternion.clone()};
   });
   if(next.some(x=>!x))throw Error('Formula car wheel pivots missing');
   const bounds=new T.Box3().setFromObject(gl.scene), size=bounds.getSize(new T.Vector3());
   if(size.x<1.15||size.x>1.85||size.z<1.8||size.z>2.8||bounds.min.y<-.13||bounds.max.y>1.3)throw Error('Invalid formula car dimensions');
   formulaWheels=next;ride.add(gl.scene);ride.remove(backupRide);document.body.dataset.car='formula-v11';
 }).catch(e=>console.warn('Base car retained:',e.message));
 const startPos=new T.Vector3(...track.points[0]);let jump=true,width=0,height=0,yaw=-.85,zoom=1.0,pointer=null;
 let speedFov=62, ratio=Math.min(lower?1.55:1.85,devicePixelRatio||1),dtAvg=.016,slowFrames=0;
 const head=new T.Vector3(),eye=new T.Vector3(),target=new T.Vector3(),desire=new T.Vector3();
 renderer.domElement.setAttribute('aria-hidden','true');$('viewport').append(renderer.domElement);fallback.hidden=true;
 const canvas=renderer.domElement;canvas.style.touchAction='none';
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();canvas.hidden=true;world=makeFallback();document.body.dataset.render='2d';campus2D();say('3D 显示已切换到平面模式',3)});
 // Keep basic driving available while the static campus completes loading.
 void loadCampus(new L.GLTFLoader()).then(async upgraded=>{
   if(!upgraded||renderer.getContext().isContextLost())return;
   // The surveyed visual mesh uses several close water shells. For the real
   // time view one water shade prevents distant overlapping layers fighting.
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
   upgraded.traverse(o=>{
     if(o.isMesh&&!Array.isArray(o.material)&&/water|(?:lake|pond).*surface/i.test(o.material?.name||''))o.material=water;
   });
   clearBasePaint(upgraded);surfaceFinish(upgraded,{mobile:lower});await liftRetainedLayers(upgraded);
   if(renderer.getContext().isContextLost())return;
   trackLayers.base=upgraded;delete trackLayers.lite;syncTrackLayers();
   scene.remove(model); scene.add(upgraded);
   const oldMat=new Set(),oldGeom=new Set();
   model.traverse(o=>{if(o.isMesh){oldGeom.add(o.geometry);for(const m of [].concat(o.material))if(m)oldMat.add(m);}});
   oldGeom.forEach(g=>g.dispose());oldMat.forEach(m=>m.dispose());
   campusLive('v8');
   const addRoads=loadRoads(new L.GLTFLoader()),detail=loadTrackFinish(new L.GLTFLoader());
   const addRegion=addRoads.then(()=>loadRegion(new L.GLTFLoader()));
   void detail.then(async layer=>{
     if(!layer||renderer.getContext().isContextLost())return;
     const required=['v12_verge_repair','v12_timing_white','v12_timing_black','v12_grid_white'];
     const replace=['static_44_1_1','static_18_-1_-1','static_51_-1_-1'];
     const old=replace.map(n=>upgraded.getObjectByName(n));
     const fresh=required.map(n=>layer.getObjectByName(n));
     if(old.some(o=>!o?.isMesh)||fresh.some(o=>!o?.isMesh))return;
     surfaceFinish(layer,{mobile:lower});await liftRetainedLayers(layer);
     if(renderer.getContext().isContextLost())return;scene.add(layer);
     old.forEach(o=>{o.visible=false;});
     trackLayers.finish=layer;
     if(!visualTrack)document.body.dataset.trackDetail='v12';
     syncTrackLayers();
   });
   void addRegion.then(async region=>{
     if(!region||renderer.getContext().isContextLost())return;
     const landTone={context_plain:[.32,.365,.342],context_wood:[.237,.317,.275],context_lane:[.214,.249,.242],context_water:[.247,.34,.37]};
     region.traverse(o=>{if(o.isMesh&&o.material?.color&&landTone[o.material.name])o.material.color.setRGB(...landTone[o.material.name]);});
     await liftRetainedLayers(region);if(renderer.getContext().isContextLost())return;trackLayers.region=region;syncTrackLayers();scene.add(region);document.body.dataset.region='v11';
   });
   void loadScenery(new L.GLTFLoader()).then(async landscape=>{
     if(!landscape||renderer.getContext().isContextLost())return;
     landscape.traverse(o=>{
       if(o.isMesh&&!Array.isArray(o.material)&&/water|(?:lake|pond).*surface/i.test(o.material?.name||''))o.material=water;
     });
     await liftRetainedLayers(landscape);if(renderer.getContext().isContextLost())return;trackLayers.scenery=landscape;syncTrackLayers();scene.add(landscape);if(document.body.dataset.campus!=='v14')campusLive('v9');window.dispatchEvent(new Event('scenery-ready'));
   });
   void addRoads.then(async roads=>{
     if(!roads||renderer.getContext().isContextLost())return;
     upgraded.traverse(o=>{if(o.isMesh&&replacedRoadBatchNames.has(o.name))o.visible=false;});
     surfaceFinish(roads,{mobile:lower});await liftRetainedLayers(roads);
     if(renderer.getContext().isContextLost())return;
     trackLayers.connect=roads;syncTrackLayers();scene.add(roads);campusLive('v14');
   });
 });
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
     wheelAngle=(wheelAngle+s.speed*dt/(formulaWheels ? .23 : .215))%(Math.PI*2);
     if(formulaWheels){
       for(const f of formulaWheels){
         if(f.steer)f.pivot.quaternion.copy(f.baseSteer).multiply(deltaWheel.setFromAxisAngle(axisY,-s.steering*.39));
         f.spin.quaternion.copy(f.baseSpin).multiply(deltaWheel.setFromAxisAngle(axisX,wheelAngle));
       }
     }else{wheel.forEach(t=>t.rotation.x=wheelAngle);front.forEach(t=>t.rotation.y=-s.steering*.37);}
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
const recordsKey='tianyin.v14.local-sector-records';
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
 world?.frame(s,dt);
 if(now<noticeUntil)notice.hidden=false;else if(!notice.hidden)notice.hidden=true;
 if(now-(window.lastHud??0)>37){
   window.lastHud=now;sectorHUD(s.sectors);
   $('lap').textContent=String(s.lap).padStart(2,'0');$('elapsed').textContent=fmt(s.elapsed);$('best').textContent=fmt(s.best);
   $('speed').textContent=String(Math.round(Math.abs(s.speed)*KM)).padStart(2,'0');
   $('gear').textContent=s.speed<-.12?'倒车':s.crash>.22?'碰撞':s.onKerb?'路肩':'前进';
   $('power').style.width=Math.min(100,Math.abs(s.speed)/SPEEDOMETER_MAX*100)+'%';miniUpdate(s);
   document.body.dataset.segment=s.segment;document.body.dataset.distanceM=s.distance.toFixed(1);document.body.dataset.completed=s.completed;
 }
}
async function main(){
 try{
  const [r,bodyWalls,elevation]=await Promise.all([fetch('./assets/track.json'),loadBodyCollision(),loadTerrainHeight()]);
  terrainHeight=elevation;visibleFences=bodyWalls?.rings??null;
  const fences=bodyWalls?null:await loadFenceCollision();
  if(!r.ok)throw Error('未读取到路线');
  track=await r.json();drive=createDrive(track,{fences,bodyWalls,elevation,sectorRecords:readRecords(),onSectorRecords:saveRecords});mapPrepare();
  document.body.dataset.collision=bodyWalls?'body':fences?'fences':'legacy';
  intro=createBroadcast(track,{host:$('broadcast-hud'),onEnd:()=>changePhase('choice')});
  activateOrbit(()=>phase,()=>mode,()=>document.body.dataset.render,()=>world?.jump());
 }catch(e){
  observerButton.textContent='重试加载';observerButton.disabled=false;observerButton.addEventListener('click',()=>location.reload(),{once:true});$('welcome-note').textContent='路线文件暂时无法读取。';document.body.dataset.ready='error';return;
 }
 try{world=await make3D('./assets/route-v07.glb');document.body.dataset.render='3d';}
 catch(e){console.warn('Switching to 2D',e.message);world=makeFallback();document.body.dataset.render='2d';campus2D();$('welcome-note').textContent='当前设备用平面画面运行，驾驶和计时仍可用。'}
 observerButton.textContent='播放赛道介绍';observerButton.disabled=false;document.body.dataset.ready='yes';requestAnimationFrame(frame);
 observerButton.addEventListener('click',startFilm,{once:true});
 const launch=()=>{if(phase==='loading')startFilm()};
 if(document.body.dataset.render==='3d'&&document.body.dataset.campus!=='lite'){
   addEventListener('scenery-ready',launch,{once:true});setTimeout(launch,2600);
 }else launch();
}
main();
