// A presentation layer only. The caller owns model progress and the active mode.
export function createEntrance($,mark){
 const panel=$('entrance'), loading=$('welcome'), choices=$('experience-choice');
 const status=$('load-status'), bar=$('load-progress'), text=$('percent');
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 let target=0,displayed=0,frame=0,last=0,finishTimer,hideTimer,complete,failed=false;
 function paint(now){
   frame=0;
   const dt=last?Math.max(0,now-last):16;
   last=now;
   displayed+=(target-displayed)*(1-Math.exp(-dt/115));
   if(reduced.matches||target-displayed<.08)displayed=target;
   bar.value=displayed;
   const label=(displayed===100?100:Math.min(99,Math.round(displayed)))+'%';
   if(text.textContent!==label)text.textContent=label;
   if(displayed<target)frame=requestAnimationFrame(paint);
   else{
     last=0;
     if(displayed===100&&complete){
       finishTimer=setTimeout(()=>{
         loading.classList.add('completed');
         finishTimer=setTimeout(()=>{complete(true);complete=null;},reduced.matches?0:270);
       },300);
     }
   }
 }
 function progress(value,label){
   if(failed)return;
   if(label&&status.textContent!==label){status.textContent=label;mark(label);}
   target=Math.max(target,Math.min(100,value));
   if(!frame&&displayed<target)frame=requestAnimationFrame(paint);
 }
 function finish(){
   if(failed)return Promise.resolve(false);
   $('welcome-note').textContent='';
   return new Promise(resolve=>{
     complete=resolve;
     progress(100,'校园已就绪');
   });
 }
 function fail(){
   failed=true;
   cancelAnimationFrame(frame);clearTimeout(finishTimer);
   complete?.(false);complete=null;
   loading.classList.remove('completed');
 }
 function mode(next){
   const visible=next==='loading'||next==='choice';
   if(visible){
     clearTimeout(hideTimer);
     panel.hidden=panel.inert=false;
     panel.classList.remove('dismissed');
     loading.hidden=next!=='loading';
     choices.hidden=next!=='choice';
     choices.classList.toggle('reveal',!choices.hidden);
     panel.scrollTop=0;
     return;
   }
   if(panel.hidden||panel.inert)return;
   // Release interactions immediately, including Tab, while the new mode paints.
   panel.inert=true;
   panel.classList.add('dismissed');
   const hide=()=>{panel.hidden=true;choices.hidden=true;choices.classList.remove('reveal');};
   if(reduced.matches)hide();
   else hideTimer=setTimeout(hide,750);
 }
 return {progress,finish,fail,mode};
}

// Screen styles for the map and the race are fetched without blocking the cover.
// The actual WebGL viewport must have its final dimensions before first paint.
export function screenStyles(){
 return Promise.all(Array.from(document.querySelectorAll('link[rel=stylesheet]'),link=>{
   if(link.sheet)return true;
   if(link.dataset.failed)throw Error('样式加载失败');
   return new Promise((resolve,reject)=>{
     link.addEventListener('load',()=>resolve(true),{once:true});
     link.addEventListener('error',reject,{once:true});
   });
 }));
}
