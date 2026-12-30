const $=id=>document.getElementById(id);
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));

// Physical orbit range for the campus-only scene. Derive the wide stop and
// overview preset from the campus cutout, so phones and desktops keep the same
// useful view instead of zooming out to the old, much larger off-campus area.
const home={yaw:1.38,pitch:.37,distance:615,x:0,z:138};
const overview={yaw:Math.PI/2,pitch:1.28,x:-44.77,z:174.44};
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
// thin boundary base and the tallest modeled rooftop (including the Wenli blade).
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
// Allow a street-level orbit. The camera enforces local building clearance.
const physicalNear=pitch=>Math.max(4,1.55/Math.sin(pitch));
let aspect=1,fit=wholeCampusDistance(aspect),preset=null;
const tolerance=.15;
let refreshButtons=()=>{},resetGesture=()=>{};
export const orbit={...home};
export function orbitRange(){const f=armFactor(aspect);
 return [physicalNear(orbit.pitch)/f, fit*1.13/f];}
const limitDistance=x=>clamp(x,...orbitRange());
function presetDistance(fallback){
 if(preset==='region')return fit;
 if(!preset)return fallback;
 return preset.distance*Math.max(1,preset.minAspect/aspect);
}
export function setOrbitViewport(w,h){
 if(!(w>0&&h>0))return;
 const next=w/h;if(next===aspect)return;
 const distance=orbit.distance*armFactor(aspect);
 aspect=next;fit=wholeCampusDistance(aspect);
 orbit.distance=limitDistance(presetDistance(distance)/armFactor(aspect));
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
 const a=orbitPlaneOffset(orbit,before,rect),b=orbitPlaneOffset(orbit,after,rect);
 preset=null;[orbit.x,orbit.z]=campusPoint(orbit.x+a[0]-b[0],orbit.z+a[1]-b[1]);
}
function followGesture(before,after,rect){

 const anchor=orbitPlaneOffset(orbit,before,rect);
 if(before.distance>6&&after.distance>6)orbitZoom(before.distance/after.distance);
 const dest=orbitPlaneOffset(orbit,after,rect);
 if(before.x!==after.x||before.y!==after.y)preset=null;
 [orbit.x,orbit.z]=campusPoint(orbit.x+anchor[0]-dest[0],orbit.z+anchor[1]-dest[1]);
}
let current=null;
export function activateOrbit(getPhase,onChange){
 if(current)return;
 const surface=$('viewport');surface.style.touchAction='none';
 const hint=$('browse-hints'),normalHint=hint?.textContent;
 const fine=typeof matchMedia==='function'?matchMedia('(hover: hover) and (pointer: fine)'):null;
 const showHint=()=>{if(hint)hint.textContent=fine?.matches?'左键旋转 · 右键拖动平移 · 滚轮朝光标缩放':normalHint;};
 showHint();fine?.addEventListener?.('change',showHint);
 // One pivot per landmark in local metres. The last value lets wide buildings
 // fit in portrait without adding a second camera or changing a manual zoom.
 const spots={
   teaching:[-15,268,1.50,.57,212,.96],
   library:[-182,0,2.41,.41,158,.96],
   art:[166,65,1.91,.56,195,1.04],
   westlabs:[-577,-77,.44,.64,292,1.34],
   training:[-216,234,.47,.53,174],
   business:[-368,-170,.87,.69,124,1.36],
   info:[-258,-245,1.12,.52,144,1.18],
   admin:[-310,-418,1.22,.44,154],
   plaza:[-14,463,1.24,.59,169,1.04],
   north:[-184,578,2.26,.62,395,1.07],
   east:[505,-86,1.13,.57,310,1.09],
   gym:[300,478,2.22,.42,192],
   stadium:[151,598,.41,.55,210],
   eastfield:[453,358,1.23,.59,204],
   bay:[-15,164,1.57,.187,137],
   lake:[18,-330,1.45,.405,538]
 };
 const select=$('campus-landmark');
 select.addEventListener('change',()=>{
   if(getPhase()!=='browse'||!Object.hasOwn(spots,select.value))return;
   updateViewport();resetGesture();
   const [east,north,yaw,pitch,distance,minAspect=.87]=spots[select.value];
   preset={distance,minAspect};
   Object.assign(orbit,{x:east+49,z:265-north,yaw,pitch});
   orbit.distance=limitDistance(presetDistance(distance)/armFactor(aspect));
   select.blur();refreshButtons();onChange();
 });
 const buttons=[...document.querySelectorAll('[data-orbit]')];
 const updateViewport=()=>setOrbitViewport(surface.clientWidth,surface.clientHeight);
 refreshButtons=()=>{const [near,far]=orbitRange();for(const b of buttons){
   if(b.dataset.orbit==='in')b.disabled=orbit.distance<=near+tolerance;
   if(b.dataset.orbit==='out')b.disabled=orbit.distance>=far-tolerance;
 }};
 const wires=new Map();
 const allowed=()=>getPhase()==='browse';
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
   select.value='';
   const p=wires.get(e.pointerId);wires.set(e.pointerId,{x:e.clientX,y:e.clientY});const next=geometry(),dx=e.clientX-p.x,dy=e.clientY-p.y;
   if(pinch&&next){
     followGesture(pinch,next,surface.getBoundingClientRect());
   }
   else if(!next){
    if(e.pointerType==='mouse'&&(e.shiftKey||(e.buttons&6)))desktopGrab(p,{x:e.clientX,y:e.clientY},surface.getBoundingClientRect());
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
  const changed=desktopWheelZoom(scale,{x:e.clientX,y:e.clientY},rect);
  if(changed){select.value='';onChange();}
  e.preventDefault();
 },{passive:false});
 surface.addEventListener('contextmenu',e=>{if(allowed())e.preventDefault();});
 for(const b of buttons)b.addEventListener('click',()=>{
   if(getPhase()!=='browse')return;updateViewport();
   select.value='';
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
