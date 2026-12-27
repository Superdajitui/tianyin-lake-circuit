// The film is optional. Only the course and the car gate entry to the race.
export function circuitGuide($){
 const film=$('guide-film'),player=$('guide-player'),plan=$('guide-map');
 const play=$('film-play'),sound=$('film-sound'),seek=$('film-seek'),full=$('film-full');
 const chapters=[...$('sector-guide').querySelectorAll('button')];
 const starts=chapters.map(b=>Number(b.dataset.start));
 const clock=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0');
 const asset=name=>new URL('./assets/guide-v36/'+name,import.meta.url).href;
 let drawMap,selected=-1,active=false,failed=false;
 function label(button,s){
   button.title=s;
   button.setAttribute('aria-label',s);
 }
 function select(i){
   selected=i;
   chapters.forEach((btn,j)=>btn.setAttribute('aria-pressed',String(i===j)));
   if(!plan.hidden)drawMap?.(i);
 }
 function progress(){
   const t=film.currentTime,d=film.duration||Number(seek.max);
   player.dataset.started=String(t>0&&!film.ended);
   seek.value=t;
   seek.style.setProperty('--played',(100*t/d)+'%');
   seek.setAttribute('aria-valuetext',clock(t)+' / '+clock(Math.ceil(d)));
   $('film-clock').textContent=clock(film.ended?Math.ceil(d):t);
   if(plan.hidden){
     const i=film.ended?-1:starts.reduce((last,start,j)=>t>=start?j:last,-1);
     if(selected!==i)select(i);
   }
 }
 function controls(){
   player.dataset.paused=String(film.paused);
   const action=film.ended?'重播讲解':film.paused?'播放讲解':'暂停讲解';
   label(play,action);
   label($('film-overlay'),action);
   $('film-loading').hidden=true;
   progress();
 }
 function view(map){
   if(map)film.pause();
   plan.hidden=!map;
   player.hidden=map;
   $('show-plan').setAttribute('aria-pressed',String(map));
   $('show-film').setAttribute('aria-pressed',String(!map));
   $('sector-guide').setAttribute('aria-label',map?'选择赛段高亮路线，再点一次查看全图':'跳转到赛段讲解');
   $('film-note').hidden=!failed;
   select(-1);
   if(!map)controls();
 }
 function leaveFull(){
   if(document.fullscreenElement===player)document.exitFullscreen().catch(()=>{});
 }
 function unavailable(){
   if(!active)return;
   failed=true;
   leaveFull();
   $('film-note').textContent='视频未能加载，已切到赛道图。点「赛道讲解」重试。';
   view(true);
 }
 function start(){
   if(!active||player.hidden)return;
   if(film.ended)film.currentTime=0;
   if(film.readyState<3)$('film-loading').hidden=false;
   film.play().catch(error=>{
     if(!active||player.hidden||error.name==='AbortError')return;
     if(film.error||error.name==='NotSupportedError')unavailable();
     else controls(); // The browser may require a tap on the video itself.
   });
 }
 function showFilm(autoplay){
   const reset=failed||!film.hasAttribute('src')||film.error;
   failed=false;
   view(false);
   if(reset){
     film.poster=asset('circuit.webp');
     film.src=asset('tianyin.mp4');
   }
   if(autoplay)start();
 }
 film.addEventListener('loadedmetadata',()=>{
   seek.max=film.duration;
   $('film-total').textContent=clock(Math.ceil(film.duration));
   progress();
 });
 film.addEventListener('timeupdate',progress);
 film.addEventListener('error',unavailable);
 film.addEventListener('waiting',()=>{$('film-loading').hidden=film.paused;});
 for(const event of ['playing','pause','ended','canplay','seeked'])film.addEventListener(event,controls);
 film.addEventListener('play',()=>{
   if(!active||player.hidden)film.pause();
   else controls();
 });
 play.onclick=$('film-overlay').onclick=()=>film.paused?start():film.pause();
 seek.oninput=()=>{film.currentTime=Number(seek.value);progress();};
 sound.onclick=()=>{film.muted=!film.muted;};
 film.onvolumechange=()=>{
   label(sound,film.muted?'开启解说声音':'静音');
   sound.setAttribute('aria-pressed',String(film.muted));
 };
 full.hidden=!document.fullscreenEnabled&&!film.webkitEnterFullscreen;
 full.onclick=async()=>{
   if(document.fullscreenElement===player){leaveFull();return;}
   try{
     if(document.fullscreenEnabled)await player.requestFullscreen();
     else film.webkitEnterFullscreen();
   }catch{full.hidden=true;}
 };
 document.addEventListener('fullscreenchange',()=>label(full,document.fullscreenElement===player?'退出全屏':'全屏播放'));
 document.addEventListener('visibilitychange',()=>{if(document.hidden)film.pause();});
 $('show-film').onclick=()=>{if(player.hidden)showFilm(true);};
 $('show-plan').onclick=()=>view(true);
 chapters.forEach((button,i)=>button.onclick=()=>{
   if(!plan.hidden){select(selected===i?-1:i);return;}
   film.currentTime=starts[i];
   select(i);
   start();
 });
 return {
   open(){
     active=true;
     if(film.readyState)film.currentTime=0;
     showFilm(!matchMedia('(prefers-reduced-motion: reduce)').matches);
   },
   close(){
     active=false;
     film.pause();
     leaveFull();
   },
   setMap(render){
     drawMap=render;
     if(!plan.hidden)drawMap(selected);
   }
 };
}
