import {loadCampus,campusLive,campus2D} from './campus-model.mjs?v=8';
import {createDrive} from './drive.mjs';
const $=id=>document.getElementById(id);
const C=['#ff8171','#ffd680','#6ce2ee'];
const KM=3.6;
let track,drive,world,live=false,mode='chase',noticeUntil=0,time=0,anim=0,statusCache='';
const held=new Map(),keys=new Set();
const overlay=$('welcome'), fallback=$('fallback'), notice=$('notice'), controls=[...document.querySelectorAll('[data-action]')];
const observerButton=$('start');
function say(s,until=2.2){notice.textContent=s;notice.hidden=false;noticeUntil=performance.now()+until*1000}
const keyMap={ArrowUp:'gas',KeyW:'gas',ArrowDown:'brake',KeyS:'brake',ArrowLeft:'left',KeyA:'left',ArrowRight:'right',KeyD:'right'};
addEventListener('keydown',e=>{
  if(e.metaKey||e.ctrlKey||e.altKey||!live)return;
  if(keyMap[e.code]){keys.add(keyMap[e.code]);e.preventDefault();}
  if(e.repeat)return;
  if(e.code==='KeyR'){reset();e.preventDefault();}
  if(e.code==='KeyC')selectMode(({chase:'hood',hood:'map',map:'chase',t10:'chase'})[mode]);
});
addEventListener('keyup',e=>{if(keyMap[e.code])keys.delete(keyMap[e.code])});
function clear(){keys.clear();held.clear();controls.forEach(b=>delete b.dataset.held)}
addEventListener('blur',clear);
document.addEventListener('visibilitychange',()=>{if(document.hidden){clear();time=0}});
for(const b of controls){
  const drop=e=>{held.delete(e.pointerId);if(![...held.values()].includes(b.dataset.action))delete b.dataset.held};
  b.addEventListener('pointerdown',e=>{
    if(!live)return;
    e.preventDefault();b.setPointerCapture?.(e.pointerId);held.set(e.pointerId,b.dataset.action);b.dataset.held='true';
  });
  for(const evt of ['pointerup','pointercancel','lostpointercapture'])b.addEventListener(evt,drop);
  b.addEventListener('contextmenu',e=>e.preventDefault());
}
function active(a){return keys.has(a)||[...held.values()].includes(a)}
const fmt=s=>{if(s==null)return '—';s=Math.max(0,Math.floor(s*1000+1e-5));return String(Math.floor(s/60000))+':'+String(Math.floor(s/1000)%60).padStart(2,'0')+'.'+String(s%1000).padStart(3,'0')};
function selectMode(m){
 mode=m;document.body.dataset.mode=m;
 for(const b of document.querySelectorAll('.mode'))b.setAttribute('aria-pressed',String(b.dataset.mode===m));
 world?.jump();
 if(live&&m==='t10')say('T10 三角环岛 · 湖边进入，东侧出弯');
}
for(const b of document.querySelectorAll('.mode'))b.addEventListener('click',()=>selectMode(b.dataset.mode));
function reset(){if(!drive)return;clear();drive.reset();selectMode('chase');say('已回到起终点',1.1)}
$('reset').addEventListener('click',reset);
observerButton.addEventListener('click',()=>{live=true;overlay.hidden=true;selectMode('chase');say('计时从点下油门开始',2.3)});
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
 const T=p[track.t10];const [i,j]=f(T[0],T[2]);c.beginPath();c.arc(i,j,8,0,Math.PI*2);c.strokeStyle='#f7fff4';c.lineWidth=2;c.stroke();
}
function miniUpdate(s){
 const c=$('mini').getContext('2d');if(!mapRange)return;
 c.clearRect(0,0,mvec.width,mvec.height);c.drawImage(mvec,0,0);
 const [x,y]=mapRange(s.x,s.z);c.beginPath();c.arc(x,y,6,0,Math.PI*2);c.fillStyle='#e5ffb8';c.fill();c.strokeStyle='#06131d';c.lineWidth=1.5;c.stroke();
}
function makeFallback(){
 const c=fallback.getContext('2d');
 fallback.hidden=false;
 return {
  jump(){},
  frame(s){
   const d=Math.min(1.5,devicePixelRatio||1),w=Math.round(fallback.clientWidth*d),h=Math.round(fallback.clientHeight*d);
   if(w!==fallback.width||h!==fallback.height){fallback.width=w;fallback.height=h;}
   const overview=mode==='map'||!live, inspect=mode==='t10'&&live, spot=track.points[track.t10];
   const size=overview?Math.min(w,h)/1450:inspect?Math.min(w,h)/230:Math.min(w,h)/88;
   const X=overview?0:inspect?spot[0]:s.x, Z=overview?0:inspect?spot[2]:s.z;
   c.setTransform(1,0,0,1,0,0);c.fillStyle='#233938';c.fillRect(0,0,w,h);
   c.translate(w/2,overview?h/2:h*.53);if(!overview&&!inspect)c.rotate(s.heading+Math.PI);
   c.scale(size,size);c.translate(-X,-Z);
   const p=track.points;
   c.beginPath();p.forEach((u,i)=>i?c.lineTo(u[0],u[2]):c.moveTo(u[0],u[2]));c.closePath();c.lineJoin='round';c.strokeStyle='#dce2b7';c.lineWidth=11;c.stroke();c.strokeStyle='#26333c';c.lineWidth=9;c.stroke();
   c.save();c.translate(s.x,s.z);c.rotate(s.heading);c.fillStyle='#edfca2';c.fillRect(-.7,-1.08,1.4,2.15);c.fillStyle='#101820';c.fillRect(-.4,-.2,.8,.7);c.restore();
  }
 };
}
async function make3D(mdl){
 const [T,L]=await Promise.all([import('three'),import('./vendor/addons/loaders/GLTFLoader.js')]);
 const lower=matchMedia('(pointer: coarse)').matches;
 const renderer=new T.WebGLRenderer({antialias:!lower,powerPreference:'low-power',alpha:false,logarithmicDepthBuffer:true});
 renderer.setPixelRatio(Math.min(lower?1.25:1.8,devicePixelRatio||1));
 renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.24;
 const scene =new T.Scene();
 const skyC=new T.Color('#829ea6');scene.background=skyC;
 scene.fog=new T.FogExp2('#9ab3b4',.00026);
 const camera=new T.PerspectiveCamera(62,1,.30,3900);const model=(await new L.GLTFLoader().loadAsync(mdl)).scene;
 scene.add(model);
 const amb=new T.HemisphereLight(0xcde9f4,0x455247,2.0);
 const sun=new T.DirectionalLight(0xffe9d5,2.5);sun.position.set(310,750,-350);scene.add(amb,sun);
 const exterior=new T.Mesh(new T.PlaneGeometry(10000,10000),new T.MeshLambertMaterial({color:'#253c42'}));
 exterior.rotation.x=-Math.PI/2;exterior.position.y=-18;scene.add(exterior);
 const bounds=new T.Box3().setFromObject(model);const center=bounds.getCenter(new T.Vector3());center.y=0;
 const ride=new T.Group();scene.add(ride);
 const colors={body:new T.MeshStandardMaterial({color:'#c7ed68',roughness:.51}),stripe:new T.MeshStandardMaterial({color:'#13201b',roughness:.7}),tyre:new T.MeshStandardMaterial({color:'#17181b',roughness:.96}),helmet:new T.MeshStandardMaterial({color:'#f0f4e4',roughness:.38}),rear:new T.MeshStandardMaterial({color:'#fc3d2a',emissive:'#d22d20',emissiveIntensity:.6})};
 const make=(g,m,x,y,z)=>{const q=new T.Mesh(g,m);q.position.set(x,y,z);ride.add(q);return q};
 const box=(w,h,d,m,x,y,z)=>make(new T.BoxGeometry(w,h,d),m,x,y,z);
 box(1.34,.15,2.01,colors.stripe,0,.22,0);box(1.04,.21,1.13,colors.body,0,.33,.17);box(.76,.22,.44,colors.body,0,.37,.79);
 box(.48,.32,.48,colors.stripe,0,.48,-.30);box(.38,.42,.38,colors.helmet,0,.74,-.15);
 box(.76,.105,.06,colors.rear,0,.35,-1.02);
 const wheel=[],front=[];
 for (const x of [-.62,.62])for(const z of [-.68,.68]){
  const pivot=new T.Group();pivot.position.set(x,.23,z);ride.add(pivot);
  const rolling=new T.Group();pivot.add(rolling);
  const q=new T.Mesh(new T.CylinderGeometry(.215,.215,.205,12),colors.tyre);q.rotation.z=Math.PI/2;rolling.add(q);wheel.push(rolling);if(z>0)front.push(pivot);
 }
 const startPos=new T.Vector3(...track.points[0]);let jump=true,width=0,height=0,yaw=-.85,zoom=1.0,pointer=null;
 const head=new T.Vector3(),eye=new T.Vector3(),target=new T.Vector3(),desire=new T.Vector3();
 renderer.domElement.setAttribute('aria-hidden','true');$('viewport').append(renderer.domElement);fallback.hidden=true;
 const canvas=renderer.domElement;canvas.style.touchAction='none';
 canvas.addEventListener('pointerdown',e=>{if(mode!=='map')return;pointer={id:e.pointerId,x:e.clientX,y:e.clientY};canvas.setPointerCapture?.(e.pointerId)});
 canvas.addEventListener('pointermove',e=>{if(pointer?.id!==e.pointerId)return;yaw-=(e.clientX-pointer.x)*.009;zoom=clamp(zoom+(e.clientY-pointer.y)*.002,.55,1.9);pointer.x=e.clientX;pointer.y=e.clientY;});
 for(const a of ['pointerup','lostpointercapture','pointercancel'])canvas.addEventListener(a,e=>{if(pointer?.id===e.pointerId)pointer=null});
 canvas.addEventListener('wheel',e=>{if(mode==='map'){e.preventDefault();zoom=clamp(zoom+e.deltaY*.001,.55,1.9)}},{passive:false});
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();canvas.hidden=true;world=makeFallback();document.body.dataset.render='2d';campus2D();say('3D 显示已切换到平面模式',3)});
 // Keep basic driving available while the static campus completes loading.
 void loadCampus(new L.GLTFLoader()).then(upgraded=>{
   if(!upgraded||renderer.getContext().isContextLost())return;
   // The surveyed visual mesh uses several close water shells. For the real
   // time view one water shade prevents distant overlapping layers fighting.
   const water=new T.MeshBasicMaterial({color:0x285866,fog:true});
   upgraded.traverse(o=>{
     if(o.isMesh&&!Array.isArray(o.material)&&/water|(?:lake|pond).*surface/i.test(o.material?.name||''))o.material=water;
   });
   scene.remove(model); scene.add(upgraded);
   const oldMat=new Set(),oldGeom=new Set();
   model.traverse(o=>{if(o.isMesh){oldGeom.add(o.geometry);for(const m of [].concat(o.material))if(m)oldMat.add(m);}});
   oldGeom.forEach(g=>g.dispose());oldMat.forEach(m=>m.dispose());
   campusLive();
 });
 return {
   jump(){jump=true;},frame(s,dt){
     const w=$('viewport').clientWidth,h=$('viewport').clientHeight;
     if(!w||!h)return;
     if(w!==width||h!==height){renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();width=w;height=h;jump=true;}
     const near=(mode==='map'||!live)?32:mode==='t10'?4:.24;
     if(camera.near!==near){camera.near=near;camera.updateProjectionMatrix();}
     ride.position.set(s.x,s.y,s.z);ride.rotation.y=s.heading;ride.visible=mode!=='hood'||!live;
     wheel.forEach(t=>t.rotation.x+=s.speed*dt/.215);front.forEach(t=>t.rotation.y=-s.steering*.37);
     head.set(Math.sin(s.heading),0,Math.cos(s.heading));
     if(mode==='t10'&&live){
       const [x,y,z]=track.points[track.t10];target.set(x-18,0,z-21);desire.set(x+84,153,z-111);
     }else if(mode==='map'||!live){
       const radial=(w/h<.83?1880:1530)*zoom;target.copy(center);target.z+=22;
       desire.set(center.x+Math.cos(yaw)*radial*.67,radial,center.z+Math.sin(yaw)*radial*.67);
     }else if(mode==='hood'){
       desire.copy(ride.position).addScaledVector(head,.48);desire.y+=1.0;
       target.copy(ride.position).addScaledVector(head,16);target.y+=.85;
     }else{
       const gap=w/h<.8?7.4:6.1;
       desire.copy(ride.position).addScaledVector(head,-gap);desire.y+=3.1;
       target.copy(ride.position).addScaledVector(head,11);target.y+=.78;
     }
     if(jump||!live){eye.copy(desire);jump=false;}else{eye.lerp(desire,1-Math.exp(-dt*(mode==='hood'?42:18)));}
     camera.position.copy(eye);camera.lookAt(target);renderer.render(scene,camera);
   }};
}
function frame(now){
 anim=requestAnimationFrame(frame);
 if(!drive||document.hidden)return;
 const dt=time?Math.min(.033,(now-time)/1000):.016;time=now;
 const i={throttle:active('gas')?1:0,brake:active('brake')?1:0,steer:Number(active('right'))-Number(active('left'))};
 const s=live?drive.step(dt,i):drive.state;
 world?.frame(s,dt);
 if(now<noticeUntil)notice.hidden=false;else if(!notice.hidden)notice.hidden=true;
 if(now-(window.lastHud??0)>37){
   window.lastHud=now;
   $('lap').textContent=String(s.lap).padStart(2,'0');$('elapsed').textContent=fmt(s.elapsed);$('best').textContent=fmt(s.best);
   $('speed').textContent=String(Math.round(Math.abs(s.speed)*KM)).padStart(2,'0');
   $('gear').textContent=s.speed<-.12?'倒车':s.crash>.22?'碰撞':s.onKerb?'路肩':'前进';
   $('power').style.width=Math.min(100,Math.abs(s.speed)/28.6*100)+'%';miniUpdate(s);
   document.body.dataset.segment=s.segment;document.body.dataset.completed=s.completed;
 }
}
async function main(){
 try{
  const r=await fetch('./assets/track.json');if(!r.ok)throw Error('未读取到路线');
  track=await r.json();drive=createDrive(track);mapPrepare();
 }catch(e){
  observerButton.textContent='重试加载';observerButton.disabled=false;observerButton.addEventListener('click',()=>location.reload(),{once:true});$('welcome-note').textContent='路线文件暂时无法读取。';document.body.dataset.ready='error';return;
 }
 try{world=await make3D('./assets/route-v07.glb');document.body.dataset.render='3d';}
 catch(e){console.warn('Switching to 2D',e.message);world=makeFallback();document.body.dataset.render='2d';campus2D();$('welcome-note').textContent='当前设备用平面画面运行，驾驶和计时仍可用。'}
 observerButton.textContent='进入赛道';observerButton.disabled=false;document.body.dataset.ready='yes';requestAnimationFrame(frame);
}
main();
