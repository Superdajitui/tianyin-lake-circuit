const $=id=>document.getElementById(id);
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));

export const orbit={yaw:-1.23,pitch:.87,distance:1065,x:0,z:0};
export function orbitHome(){Object.assign(orbit,{yaw:-1.23,pitch:.87,distance:1065,x:0,z:0})}
export function orbitZoom(scale){orbit.distance=clamp(orbit.distance*scale,85,4850);}
export function orbitMove(dx,dy,flat=false){
 if(flat){
  const f=orbit.distance*.0018;orbit.x=clamp(orbit.x-dx*f,-1900,1900);orbit.z=clamp(orbit.z-dy*f,-1850,2050);
 }else{orbit.yaw-=dx*.0065;orbit.pitch=clamp(orbit.pitch+dy*.0045,.18,1.49)}
}
export function campusPan(dx,dy){
 const f=orbit.distance*.0012;
 const c=Math.cos(orbit.yaw),s=Math.sin(orbit.yaw);
 orbit.x=clamp(orbit.x+(-s*dx+c*dy)*f,-1900,1900);
 orbit.z=clamp(orbit.z+(c*dx+s*dy)*f,-1850,2050);
}
// Match the actual browse camera (62° vertical FOV, a slightly longer
// camera arm in portrait). Intersect its screen ray with the ground plane
// through the orbit target; dragging preserves this world-space anchor.
const orbitHalfFov=Math.tan(31*Math.PI/180);
export function orbitPlaneOffset(state,point,rect,flat=false){
 const w=Math.max(1,rect.width),h=Math.max(1,rect.height);
 const px=point.x-(rect.left+w/2),py=point.y-(rect.top+h/2);
 if(flat){
   const metresPerPixel=1450*state.distance/(1065*Math.min(w,h));
   return [px*metresPerPixel,py*metresPerPixel];
 }
 const c=Math.cos(state.yaw),s=Math.sin(state.yaw);
 const cp=Math.cos(state.pitch),sp=Math.sin(state.pitch);
 const arm=state.distance*(w/h<.78?1.22:1);
 const u=px*2*orbitHalfFov/h;
 // At shallow pitch a finger may point above the horizon. Continue the
 // ground interaction using a bounded anchor rather than reversing or jumping.
 const v=clamp(-py*2*orbitHalfFov/h,-1.25,.80*sp/Math.max(.01,cp));
 const rayToPlane=arm*sp/Math.max(.01,sp-v*cp);
 const toward=arm*cp+rayToPlane*(-cp-v*sp),right=rayToPlane*u;
 return [c*toward+s*right,s*toward-c*right];
}
function followGesture(before,after,rect,flat=false,zoom=true){
 const anchor=orbitPlaneOffset(orbit,before,rect,flat);
 if(zoom&&before.distance>6&&after.distance>6)orbitZoom(before.distance/after.distance);
 const dest=orbitPlaneOffset(orbit,after,rect,flat);
 orbit.x=clamp(orbit.x+anchor[0]-dest[0],-1900,1900);
 orbit.z=clamp(orbit.z+anchor[1]-dest[1],-1850,2050);
}
let current=null;
export function activateOrbit(getPhase,getMode,getRender,onChange){
 if(current)return;
 const surface=$('viewport');surface.style.touchAction='none';
 const wires=new Map();
 const allowed=()=>getPhase()==='browse'||(getPhase()==='drive'&&getMode()==='map');
 const flat=()=>getRender()==='2d';
 let pinch=null;
 const geometry=()=>{const q=[...wires.values()]; return q.length===2?{distance:Math.hypot(q[0].x-q[1].x,q[0].y-q[1].y),x:(q[0].x+q[1].x)/2,y:(q[0].y+q[1].y)/2}:null};
 surface.addEventListener('pointerdown',e=>{
   if(!allowed()||wires.size>=2)return; wires.set(e.pointerId,{x:e.clientX,y:e.clientY});
   surface.setPointerCapture?.(e.pointerId);pinch=geometry();e.preventDefault();
 });
 surface.addEventListener('pointermove',e=>{
   if(!wires.has(e.pointerId)||!allowed())return;
   const p=wires.get(e.pointerId);wires.set(e.pointerId,{x:e.clientX,y:e.clientY});const next=geometry(),dx=e.clientX-p.x,dy=e.clientY-p.y;
   if(pinch&&next){
     followGesture(pinch,next,surface.getBoundingClientRect(),flat());
   }
   else if(!next){
    if(flat()&&(e.pointerType==='touch'||e.pointerType==='pen')){
      followGesture(p,{x:e.clientX,y:e.clientY},surface.getBoundingClientRect(),true,false);
    }else if(flat()||e.shiftKey||e.buttons===2){
      flat()?orbitMove(dx,dy,true):campusPan(dx,dy);
    }else {
    // Touch and pen are direct manipulation; preserve the mouse convention.
    const swipe=e.pointerType==='touch'||e.pointerType==='pen';
    orbitMove(swipe?-dx:dx,dy);
   }}
   pinch=next;onChange();e.preventDefault();
 });
 const cancel=e=>{wires.delete(e.pointerId);pinch=geometry()};
 for(const e of ['pointerup','pointercancel','lostpointercapture'])surface.addEventListener(e,cancel);
 surface.addEventListener('wheel',e=>{if(allowed()){orbitZoom(Math.exp(clamp(e.deltaY,-500,500)*.0012));onChange();e.preventDefault()}},{passive:false});
 surface.addEventListener('contextmenu',e=>{if(allowed())e.preventDefault();});
 for(const b of document.querySelectorAll('[data-orbit]'))b.addEventListener('click',()=>{
   const k=b.dataset.orbit;
   if(k==='in')orbitZoom(.8);
   else if(k==='out')orbitZoom(1.25);
   else if(k==='home')orbitHome();
   else if(k==='region'){Object.assign(orbit,{yaw:-1.23,pitch:1.04,distance:4200,x:0,z:150});}
   onChange();
 });
 addEventListener('blur',()=>{wires.clear();pinch=null});
 current=true;
}
