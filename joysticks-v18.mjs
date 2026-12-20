// Unit pointer travel: steer is [-1,1]; pedal is [-1,1] (up=gas).
// Physical grip and acceleration remain part of the simulation.
export function linearAxis(displacement,travel){
 if(!Number.isFinite(displacement)||!Number.isFinite(travel)||travel<=0)return 0;
 return Math.max(-1,Math.min(1,displacement/travel));
}
export function driveInput(steer,pedal,has=()=>false){
 const left=has('left'),right=has('right'),gas=has('gas'),brake=has('brake');
 return {steer:left||right?Number(right)-Number(left):steer,
   throttle:gas||brake?Number(gas):Math.max(0,pedal),
   brake:gas||brake?Number(brake):Math.max(0,-pedal)};
}
export function touchDrive(root,isLive){
 const axes=[...root.querySelectorAll('[data-joy-axis]')].map(element=>{
  const kind=element.dataset.joyAxis, vertical=kind==='pedal', knob=element.querySelector('.joy-knob');
  return {element,kind,vertical,knob,pointer:null,key:null,value:0,offset:0,geometry:null};
 });
 function layout(axis){
  const box=axis.element.getBoundingClientRect(),dot=axis.knob.getBoundingClientRect();
  return axis.vertical?{center:box.top+box.height/2,travel:Math.max(1,(box.height-dot.height)/2-4)}
    :{center:box.left+box.width/2,travel:Math.max(1,(box.width-dot.width)/2-4)};
 }
 const px=(axis,e)=>axis.vertical?e.clientY:e.clientX;
 function paint(axis,value){
  axis.value=value;
  const v=Math.round(value*100),{element,vertical}=axis,travel=(axis.geometry??layout(axis)).travel;
  element.style.setProperty('--joy-shift',((vertical?-value:value)*travel).toFixed(3)+'px');
  element.dataset.direction=value===0?'center':value>0?'positive':'negative';
  element.setAttribute('aria-valuenow',String(v));
  element.setAttribute('aria-valuetext',v===0?'归中':(vertical?(v>0?'油门 ':'刹车 '):(v>0?'右转 ':'左转 '))+Math.abs(v)+'%');
 }
 const apply=(axis,e)=>{
  const frame=axis.geometry??layout(axis);
  const displacement=px(axis,e)-frame.center-axis.offset;
  paint(axis,linearAxis(axis.vertical?-displacement:displacement,frame.travel));
 };
 function clearAxis(axis){
  const id=axis.pointer;axis.pointer=null;axis.key=null;axis.offset=0;axis.geometry=null;
  delete axis.element.dataset.active;paint(axis,0);
  if(id!==null&&axis.element.hasPointerCapture?.(id)){
   try{axis.element.releasePointerCapture(id);}catch{}
  }
 }
 const release=e=>{for(const axis of axes){if(axis.pointer===e.pointerId)clearAxis(axis);}};
 // Window fallback for browsers that release or omit capture.
 addEventListener('pointerup',release);addEventListener('pointercancel',release);
 for(const axis of axes){
  const el=axis.element;
  for(const event of ['selectstart','contextmenu','dragstart'])el.addEventListener(event,e=>e.preventDefault());
  el.addEventListener('pointerdown',e=>{
   if(!isLive()||axis.pointer!==null||axes.some(k=>k.pointer===e.pointerId)||(e.pointerType==='mouse'&&e.button!==0))return;
   e.preventDefault();axis.geometry=layout(axis);axis.pointer=e.pointerId;axis.key=null;
   const r=axis.knob.getBoundingClientRect();
   const knobGrab=e.clientX>=r.left-4&&e.clientX<=r.right+4&&e.clientY>=r.top-4&&e.clientY<=r.bottom+4;
   // A thumb grab keeps the neutral position until actually moved. Touching
   // the rail outside the knob sets the corresponding travel immediately.
   axis.offset=knobGrab?px(axis,e)-axis.geometry.center:0;
   el.dataset.active='true';
   try{el.setPointerCapture?.(e.pointerId);}catch{}
   apply(axis,e);
  });
  el.addEventListener('pointermove',e=>{
   if(isLive()&&axis.pointer===e.pointerId){if(e.cancelable)e.preventDefault();apply(axis,e);}
  });
  el.addEventListener('lostpointercapture',e=>{if(axis.pointer===e.pointerId)clearAxis(axis);});
  el.addEventListener('keydown',e=>{
   if(!isLive()||axis.pointer!==null||e.ctrlKey||e.metaKey||e.altKey)return;
   const direction=axis.vertical?{ArrowUp:1,ArrowDown:-1}:{ArrowRight:1,ArrowLeft:-1};
   if(!Object.hasOwn(direction,e.key)&&e.key!=='Home'&&e.key!=='End'&&e.key!=='Escape')return;
   e.preventDefault();e.stopPropagation();axis.key=e.key;
   if(e.key==='Escape'){clearAxis(axis);return;}
   paint(axis,e.key==='Home'?-1:e.key==='End'?1:linearAxis(axis.value+.12*direction[e.key],1));
  });
  el.addEventListener('keyup',e=>{
   if(axis.key!==e.key)return;e.preventDefault();e.stopPropagation();clearAxis(axis);
  });
  el.addEventListener('blur',()=>{if(axis.key!==null)clearAxis(axis);});
 }
 function reset(){axes.forEach(clearAxis);}
 addEventListener('resize',reset);
 return {reset,values:()=>({steer:axes.find(x=>x.kind==='steer')?.value??0,pedal:axes.find(x=>x.kind==='pedal')?.value??0})};
}
