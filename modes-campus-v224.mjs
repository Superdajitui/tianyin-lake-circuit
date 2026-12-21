const $=id=>document.getElementById(id);
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));

// Physical orbit range for the campus-only scene. Derive the wide stop and
// overview preset from the campus cutout, so phones and desktops keep the same
// useful view instead of zooming out to the old, much larger off-campus area.
const home={yaw:-1.23,pitch:.87,distance:1065,x:0,z:0};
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
const physicalNear=pitch=>Math.max(110,39/Math.sin(pitch));
let aspect=1,fit=wholeCampusDistance(aspect),preset=null;
const tolerance=.15;
let refreshButtons=()=>{},resetGesture=()=>{};
export const orbit={...home};
export function orbitRange(){const f=armFactor(aspect);return [physicalNear(orbit.pitch)/f, fit*1.13/f];}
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
 preset=null;orbit.yaw-=dx*.0065;orbit.pitch=clamp(orbit.pitch+dy*.0045,.18,1.49);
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
function followGesture(before,after,rect){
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
    if(e.shiftKey||e.buttons===2)campusPan(dx,dy);
    else {
     // Touch and pen remain direct manipulation; keep mouse orbit direction.
     const swipe=e.pointerType==='touch'||e.pointerType==='pen';
     orbitMove(swipe?-dx:dx,dy);
    }
   }
   pinch=next;onChange();e.preventDefault();
 });
 const cancel=e=>{wires.delete(e.pointerId);pinch=geometry()};
 for(const e of ['pointerup','pointercancel','lostpointercapture'])surface.addEventListener(e,cancel);
 surface.addEventListener('wheel',e=>{if(allowed()){updateViewport();if(orbitZoom(Math.exp(clamp(e.deltaY,-500,500)*.0012)))onChange();e.preventDefault()}},{passive:false});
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
