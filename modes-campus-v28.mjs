const $=id=>document.getElementById(id);
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));

// Physical orbit range for the campus-only scene. Derive the wide stop and
// overview preset from the campus cutout, so phones and desktops keep the same
// useful view instead of zooming out to the old, much larger off-campus area.
const home={street:false,yaw:1.26,pitch:.73,distance:810,x:-21,z:169};
const overview={street:false,yaw:Math.PI/2,pitch:1.28,x:-44.77,z:174.44};
const hull=[
 [-780.344,377.958],[-421.704,-280.73],[-216.489,-654.764],[-184.704,-711.885],
 [-160.1,-742.336],[-6.045,-624.836],[542.134,-170.029],[562.552,-134.345],
 [603.833,9.554],[668.647,247.881],[682.953,335.019],[690.805,417.606],
 [688.506,491.992],[680.654,559.067],[667.253,619.748],[647.448,684.141],
 [618.461,748.59],[579.336,806.675],[529.131,854.727],[471.576,901.906],
 [171.57,1090.133],[144.949,1091.214],[62.104,1056.831],[-139.497,971.759],
 [-216.845,935.506],[-278.579,900.076],[-328.445,853.555],[-378.328,804.279],
 [-764.477,420.097],[-780.209,399.993]
];
const orbitHalfFov=Math.tan(31*Math.PI/180);
const overviewPitchSin=Math.sin(overview.pitch),overviewPitchCos=Math.cos(overview.pitch);
const armFactor=ratio=>ratio<.78?1.22:1;
// Campus vertices projected into the preset camera coordinates. Include the
// thin boundary base and the tallest modeled rooftop (currently 31.4m).
export function wholeCampusDistance(ratio){
 const a=clamp(ratio,.22,5);
 let required=0;
 for(const [u,v] of hull){
   const x=u-overview.x,z=v-overview.z;
   for(const y of [-20,38]){
     const toward=z*overviewPitchCos+y*overviewPitchSin;
     const up=y*overviewPitchCos-z*overviewPitchSin;
     required=Math.max(required,toward+Math.abs(x)/(orbitHalfFov*a*.86),toward+Math.abs(up)/(orbitHalfFov*.85));
   }
 }
 return required;
}
const physicalNear=pitch=>Math.max(52,34/Math.sin(pitch));
let aspect=1,fit=wholeCampusDistance(aspect),preset=null;
const tolerance=.15;
let refreshButtons=()=>{},resetGesture=()=>{};
export const orbit={...home};
export function orbitRange(){const f=armFactor(aspect);
 if(orbit.street)return [orbit.stop*.65/f,orbit.stop*1.15/f];
 return [physicalNear(orbit.pitch)/f, fit*1.13/f];}
const limitDistance=x=>clamp(x,...orbitRange());
export function setOrbitViewport(w,h){
 if(!(w>0&&h>0))return;
 const next=w/h;if(next===aspect)return;
 const distance=orbit.distance*armFactor(aspect);
 aspect=next;fit=wholeCampusDistance(aspect);
 orbit.distance=limitDistance((preset==='region'?fit:distance)/armFactor(aspect));
 resetGesture();refreshButtons();
}
export function browseCameraDistance(){return orbit.distance*armFactor(aspect);}
export function orbitHome(){
 preset=null;Object.assign(orbit,home);orbit.distance=limitDistance(home.distance);refreshButtons();
}
export function orbitRegion(){
 preset='region';Object.assign(orbit,overview);orbit.distance=limitDistance(fit/armFactor(aspect));refreshButtons();
}
export function orbitZoom(scale){
 if(!Number.isFinite(scale)||scale<=0)return false;
 const d=limitDistance(orbit.distance*scale);
 if(d===orbit.distance)return false;
 preset=null;orbit.distance=d;refreshButtons();return true;
}
export function orbitMove(dx,dy){
 if(!dx&&!dy)return;
 preset=null;
 if(orbit.street){
   orbit.yaw-=dx*.004;orbit.pitch=clamp(orbit.pitch+dy*.003,-.32,1.1);refreshButtons();return;
 }
 orbit.yaw-=dx*.0065;orbit.pitch=clamp(orbit.pitch+dy*.0045,.18,1.49);
 orbit.distance=limitDistance(orbit.distance);refreshButtons();
}
export function campusPan(dx,dy){
 if(!dx&&!dy)return;
 preset=null;
 const f=orbit.distance*.0012;
 const c=Math.cos(orbit.yaw),s=Math.sin(orbit.yaw);
 orbit.x=clamp(orbit.x+(-s*dx+c*dy)*f,-1900,1900);
 orbit.z=clamp(orbit.z+(c*dx+s*dy)*f,-1850,2050);
}
// Match the actual browse camera (62° vertical FOV, a slightly longer
// camera arm in portrait). Intersect its screen ray with the ground plane
// through the orbit target; dragging preserves this world-space anchor.
export function orbitPlaneOffset(state,point,rect){
 const w=Math.max(1,rect.width),h=Math.max(1,rect.height);
 const px=point.x-(rect.left+w/2),py=point.y-(rect.top+h/2);
 const c=Math.cos(state.yaw),s=Math.sin(state.yaw);
 const cp=Math.cos(state.pitch),sp=Math.sin(state.pitch);
 const arm=state.distance*armFactor(w/h);
 const u=px*2*orbitHalfFov/h;
 // At shallow pitch a finger may point above the horizon. Continue the
 // ground interaction using a bounded anchor rather than reversing or jumping.
 const v=clamp(-py*2*orbitHalfFov/h,-1.25,.80*sp/Math.max(.01,cp));
 const rayToPlane=arm*sp/Math.max(.01,sp-v*cp);
 const toward=arm*cp+rayToPlane*(-cp-v*sp),right=rayToPlane*u;
 return [c*toward+s*right,s*toward-c*right];
}
// Keep a desktop browse pivot on the convex school footprint. Camera movement
// remains continuous along its boundary; we never clip the actual orbit arm.
export function campusPoint(x,z){
 let inside=true,best=Infinity,bx=x,bz=z;
 for(let i=0;i<hull.length;i++){
  const a=hull[i],b=hull[(i+1)%hull.length],dx=b[0]-a[0],dz=b[1]-a[1];
  if(dx*(z-a[1])-dz*(x-a[0])< -1e-6)inside=false;
  const t=clamp(((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz),0,1);
  const cx=a[0]+t*dx,cz=a[1]+t*dz,d=(x-cx)**2+(z-cz)**2;
  if(d<best){best=d;bx=cx;bz=cz;}
 }
 return inside?[x,z]:[bx,bz];
}
// A physical wheel or a trackpad wheel acts on the ground point under the
// cursor. Use the distance actually admitted by the zoom stops, not its
// requested factor. Off-campus/horizon clicks approach the nearest border.
function desktopGroundOffset(state,point,rect){
 const h=Math.max(1,rect.height),w=Math.max(1,rect.width),c=Math.cos(state.yaw),s=Math.sin(state.yaw);
 const cp=Math.cos(state.pitch),sp=Math.sin(state.pitch),arm=state.distance*armFactor(w/h);
 const u=(point.x-rect.left-w/2)*2*orbitHalfFov/h,v=(rect.top+h/2-point.y)*2*orbitHalfFov/h;
 // No ground under sky rays. Project to a bounded distant point for an
 // off-campus anchor; valid in-campus intersections use the unmodified ray.
 const d=sp-v*cp,ray=d>1e-7?Math.min(arm*sp/d,arm+5500):arm+5500;
 const depth=arm*cp+ray*(-cp-v*sp),right=ray*u;
 return [c*depth+s*right,s*depth-c*right];
}
export function desktopWheelZoom(scale,point,rect){
 if(orbit.street)return orbitZoom(scale);
 const start=orbit.distance,x=orbit.x,z=orbit.z;
 const offset=desktopGroundOffset(orbit,point,rect);
 const anchor=campusPoint(x+offset[0],z+offset[1]);
 if(!orbitZoom(scale))return false;
 const f=1-orbit.distance/start;
 [orbit.x,orbit.z]=campusPoint(x+(anchor[0]-x)*f,z+(anchor[1]-z)*f);
 return true;
}
// Pan by grabbing the ground, rather than using an angle/viewport-dependent
// pixel multiplier. Roof heights are purposely not consulted so dragging
// across different buildings stays smooth at any zoom level.
export function desktopGrab(before,after,rect){
 if(before.x===after.x&&before.y===after.y)return;
 if(orbit.street)return campusPan(after.x-before.x,after.y-before.y);
 const a=orbitPlaneOffset(orbit,before,rect),b=orbitPlaneOffset(orbit,after,rect);
 preset=null;[orbit.x,orbit.z]=campusPoint(orbit.x+a[0]-b[0],orbit.z+a[1]-b[1]);
}
function followGesture(before,after,rect){
 if(orbit.street){
   if(before.distance>6&&after.distance>6)orbitZoom(before.distance/after.distance);
   campusPan(after.x-before.x,after.y-before.y);return;
 }
 const anchor=orbitPlaneOffset(orbit,before,rect);
 if(before.distance>6&&after.distance>6)orbitZoom(before.distance/after.distance);
 const dest=orbitPlaneOffset(orbit,after,rect);
 if(before.x!==after.x||before.y!==after.y)preset=null;
 orbit.x=clamp(orbit.x+anchor[0]-dest[0],-1900,1900);
 orbit.z=clamp(orbit.z+anchor[1]-dest[1],-1850,2050);
}
let current=null;
export function activateOrbit(getPhase,getMode,onChange){
 if(current)return;
 const surface=$('viewport');surface.style.touchAction='none';
 const hint=$('browse-hints'),normalHint=hint?.textContent;
 const fine=typeof matchMedia==='function'?matchMedia('(hover: hover) and (pointer: fine)'):null;
 const showHint=()=>{if(hint)hint.textContent=fine?.matches?'左键旋转 · 右键拖动平移 · 滚轮朝光标缩放':normalHint;};
 showHint();fine?.addEventListener?.('change',showHint);
 // Coordinates use the standalone model's east/north datum.
 const spots={
   libne:[-153,49,-0.843,0.049,49,10.64],
   libnw:[-230,36,-2.4,0.116,70,9.23],
   libse:[-129,-24,0.87,-0.108,57,9.16],
   underbridge:[-11,-29,1.15,0.038,38,1.87],
   monitor:[108,637,-1.704,0.038,40,6.09],
   eastroads:[540,-244,1.87,1.105,177],
   eastbend:[521,-239,0.71,0.08,45,2.41],
   // An optional sixth value is the target height for a street-level view.
   north12:[-166,905,0.664,0.201,61,7.25],
   nstreet:[-18,534,-.82,-.101,24,6.92],
   cuidining:[-189,424,2.653,-0.098,30,6.62],
   runone:[372,-33,-2.93,-0.09,44,7.53],
   runtwo:[325,65,2.41,-0.178,34,7.82],
   shops:[505,-10,-1.04,0.29,66,5.1],
   clinic:[333,164,-2.895,-0.096,32,4.73],
   bridge:[-10,-30,1.05,0.27,73,3.1],
   business:[-339,-172,.31,.01,56,9.11],
   info:[-211,-225,0.5,0.05,56,8.92],
   wenli:[218,158,-1.697,-0.057,39,6.02],
   westlabs:[-570,-120,0.53,0.53,148],
   baselab:[-221,195,1.15,0.42,110,6.9],
   skywalk:[-15.5,251,1.32,-0.144,20,7.31],
   admin:[-310,-418,1.22,0.459,131],
   annex:[333,480,0.68,0.023,48,7.78],
   plaza:[-14,460,1.27,.78,170],
   crossing:[-16,506,Math.PI/2,-.045,127,8.2],
   zhixin:[-16,506,1.59,-.168,38,8.9],
   dining:[-58,431,1.04,0.169,35,6.02],
   gallery:[-63,499,.12,-.15,29,6.5],
   parcel:[49,435,1.92,-.10,26,4.65],
   library:[-181,4,2.45,.40,163], stacks:[-211,-42,2.03,-0.132,54,10.21],
   bay:[-15.5,162,Math.PI/2,-.003,168,3.46], terrace:[-15.5,157,1.4,.21,103,8.2], courts:[-15,307,-1.48,.38,142],
   teaching:[-15.5,352,-Math.PI/2,-.11,55,10.1],
   design:[180,21,1.554,-.043,73,7.23], art:[176,59,1.29,.61,169],
   sportsplan:[226,542,Math.PI/2,1.488,326],
   gym:[292,469,1.585,.57,154], arena:[259,437,2.286,-.084,55,10.19],
   trackside:[299,490,-2.16,-.055,157,10.76],
   stadium:[132,603,-.014,.36,139], stands:[124,606,-.47,-.081,74,8.79],
   ribs:[113,581,1.809,-.164,46,10.52],
   backstand:[119,600,2.585,.447,129],
   pavilion:[110,699,2.243,.075,31,2.79],
   north:[-155,576,1.9,.42,142], east:[539,-169,1.18,.43,143],
   lakeplan:[-10,-361,Math.PI/2,1.488,514],
   causeway:[11,-409,Math.PI/2,1.094,225], promenade:[-5.57,-356.32,1.123,.003,107,3.61],
   gate1:[271.93,-691.54,1.16,.09,50,2.91],
   gate2:[-456.92,-393.07,2.20,.078,63,3.25],
   gate3:[-.36,870.93,-1.12,.07,36,2.81],
   gate4:[423.25,515.36,-.81,.067,49,2.87],
   gate5:[648,-314.25,.265,.06,48,2.88],
   ring:[-486,-437,2.28,.72,392]
 };
 const select=$('campus-landmark');
 select.addEventListener('change',()=>{
   if(getPhase()!=='browse'||!spots[select.value])return;
   updateViewport();resetGesture();preset=null;
   const [east,north,yaw,pitch,d,eye]=spots[select.value];
   const street=eye!==undefined;
   const span=/^gate/.test(select.value)?Math.min(1.21,Math.max(1,.59/aspect)):1;
   Object.assign(orbit,{x:east+49,z:265-north,yaw,pitch,eye,street,stop:d*span});
   // Street viewpoints stay near the landmark on portrait screens.
   orbit.distance=limitDistance(d*(street?span:Math.max(1,.96/aspect))/armFactor(aspect));
   select.value='';select.blur();refreshButtons();onChange();
 });
 const buttons=[...document.querySelectorAll('[data-orbit]')];
 const updateViewport=()=>setOrbitViewport(surface.clientWidth,surface.clientHeight);
 refreshButtons=()=>{const [near,far]=orbitRange();for(const b of buttons){
   if(b.dataset.orbit==='in')b.disabled=orbit.distance<=near+tolerance;
   if(b.dataset.orbit==='out')b.disabled=orbit.distance>=far-tolerance;
 }};
 const wires=new Map();
 const allowed=()=>getPhase()==='browse'||(getPhase()==='drive'&&getMode()==='map');
 let pinch=null;
 resetGesture=()=>{wires.clear();pinch=null;};
 updateViewport();refreshButtons();
 const geometry=()=>{const q=[...wires.values()]; return q.length===2?{distance:Math.hypot(q[0].x-q[1].x,q[0].y-q[1].y),x:(q[0].x+q[1].x)/2,y:(q[0].y+q[1].y)/2}:null};
 surface.addEventListener('pointerdown',e=>{
   if(!allowed())return;updateViewport();if(wires.size>=2)return;wires.set(e.pointerId,{x:e.clientX,y:e.clientY});
   surface.setPointerCapture?.(e.pointerId);pinch=geometry();e.preventDefault();
 });
 surface.addEventListener('pointermove',e=>{
   if(!wires.has(e.pointerId)||!allowed())return;
   const p=wires.get(e.pointerId);wires.set(e.pointerId,{x:e.clientX,y:e.clientY});const next=geometry(),dx=e.clientX-p.x,dy=e.clientY-p.y;
   if(pinch&&next){
     followGesture(pinch,next,surface.getBoundingClientRect());
   }
   else if(!next){
    if(e.pointerType==='mouse'&&getPhase()==='browse'&&(e.shiftKey||(e.buttons&6)))desktopGrab(p,{x:e.clientX,y:e.clientY},surface.getBoundingClientRect());
    else if(e.shiftKey||e.buttons===2)campusPan(dx,dy);
    else {
     // Orbit follows the drag for mouse, touch and pen alike.
     orbitMove(-dx,dy);
    }
   }
   pinch=next;onChange();e.preventDefault();
 });
 const cancel=e=>{wires.delete(e.pointerId);pinch=geometry()};
 for(const e of ['pointerup','pointercancel','lostpointercapture'])surface.addEventListener(e,cancel);
 surface.addEventListener('wheel',e=>{
  if(!allowed())return;
  updateViewport();
  const rect=surface.getBoundingClientRect(),units=e.deltaMode===1?16:e.deltaMode===2?rect.height:1;
  const scale=Math.exp(clamp(e.deltaY*units,-500,500)*.0012);
  const changed=getPhase()==='browse'?desktopWheelZoom(scale,{x:e.clientX,y:e.clientY},rect):orbitZoom(scale);
  if(changed)onChange();
  e.preventDefault();
 },{passive:false});
 surface.addEventListener('contextmenu',e=>{if(allowed())e.preventDefault();});
 for(const b of buttons)b.addEventListener('click',()=>{
   if(getPhase()!=='browse')return;updateViewport();
   const k=b.dataset.orbit;
   if(k==='in')orbitZoom(.8);
   else if(k==='out')orbitZoom(1.25);
   else if(k==='home')orbitHome();
   else if(k==='region')orbitRegion();
   onChange();
 });
 addEventListener('blur',resetGesture);
 current=true;
}
