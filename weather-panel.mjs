const icons={
 spring:'M12 8C6 1 4 7 7 10C0 10 2 17 8 15C5 22 13 22 12 17C16 23 22 17 17 14C25 11 19 5 16 9C17 2 10 1 12 8Z M13.5 12a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0',
 summer:'M12 3v2m0 14v2M3 12h2m14 0h2M5.5 5.5 7 7m10 10 1.5 1.5m0-13L17 7M7 17l-1.5 1.5 M16.5 12a4.5 4.5 0 1 1-9 0 4.5 4.5 0 1 1 9 0',
 autumn:'M4 21 16 9M8 17C3 11 9 6 20 4C21 13 17 20 8 17ZM12 13h4',
 winter:'M12 2v20M3.34 7l17.32 10M3.34 17 20.66 7M9 4l3 3 3-3M9 20l3-3 3 3M4 10l4-1-1-4M17 19l-1-4 4-1M7 19l1-4-4-1M20 10l-4-1 1-4',
 clear:'M2 16h20M6 20h12M6.5 13a5.5 5.5 0 1 1 11 0M12 2v2M2 12h1M21 12h1M4 5l1 1m14 0 1-1',
 cloudy:'M7 18a4.8 4.8 0 0 1-.65-9.55A6 6 0 0 1 18 10a4 4 0 0 1 0 8Z',
 rain:'M6 14a4 4 0 0 1 .4-8 6 6 0 0 1 11.2 1 3.5 3.5 0 1 1 .4 7M8 16l-1.2 3m6-4-2 5m6-4-1.2 3',
 snow:'M6 14a4 4 0 0 1 .4-8 6 6 0 0 1 11.2 1 3.5 3.5 0 1 1 .4 7M6 18v.4M18 18v.4M12 15v7M9 16.75l6 3.5m0-3.5-6 3.5',
 down:'m6 9 6 6 6-6'
};
function icon(name){
 return `<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><path d="${icons[name]}"/></svg>`;
}
export function weatherPanel(env,seasons,weather){
 const group=(id,label,choices)=>`<div class="sw-row sw-${id}" role="group" aria-label="${label}">
   ${Object.entries(choices).map(([value,{label}])=>`<button type="button" data-${id}="${value}">${icon(value)}${label}</button>`).join('')}
 </div>`;
 const box=document.getElementById('season-panel');
 box.innerHTML=`<button id="season-toggle" type="button" aria-controls="season-settings">
  <span class="sw-mark"></span><strong>四季与天气</strong><span class="sw-state" aria-live="polite"></span>${icon('down')}
 </button>
 <div id="season-settings">
   ${group('season','季节',seasons)}
   ${group('weather','天气',weather)}
   <div class="sw-options">
     <label>季节自动轮换<input type="checkbox" role="switch" id="season-auto" checked></label>
     <label>天气自动轮换<input type="checkbox" role="switch" id="weather-auto" checked></label>
     <label for="particle-density">粒子密度<output for="particle-density" id="density-value"></output></label>
     <input id="particle-density" type="range" min="0" max="100" step="1">
   </div>
 </div>`;
 const find=s=>box.querySelector(s),toggle=find('#season-toggle'),settings=find('#season-settings');
 const auto=find('#season-auto'),weatherAuto=find('#weather-auto');
 const density=find('#particle-density'),output=find('#density-value');
 let drive=false,expanded=matchMedia('(min-width: 980px) and (min-height: 660px)').matches;
 function open(value){
   settings.hidden=!value;toggle.setAttribute('aria-expanded',String(value));
   if(!drive)expanded=value;
   if(drive)box.hidden=!value;
 }
 function sync(){
   const {season,weather:w}=env;
   box.dataset.tone=season;
   find('.sw-mark').innerHTML=icon(season);
   find('.sw-state').textContent=seasons[season].label+' · '+weather[w].label;
   for(const key of ['season','weather'])for(const btn of box.querySelectorAll('[data-'+key+']')){
     if(key==='weather')btn.hidden=btn.disabled=!env.allowed(btn.dataset.weather);
     btn.setAttribute('aria-pressed',String(btn.dataset[key]===env[key]));
   }
   auto.checked=env.rotation.season.enabled;
   weatherAuto.checked=env.rotation.weather.enabled;
   density.value=Math.round(env.density*100);
   output.textContent=density.value+'%';
 }
 box.addEventListener('click',e=>{
   const b=e.target.closest('button');if(!b)return;
   if(b===toggle){open(settings.hidden);return;}
   if(b.dataset.season)env.select('season',b.dataset.season);
   if(b.dataset.weather)env.select('weather',b.dataset.weather);
 });
 auto.onchange=()=>env.setAuto('season',auto.checked);
 weatherAuto.onchange=()=>env.setAuto('weather',weatherAuto.checked);
 density.oninput=()=>{env.density=density.valueAsNumber/100;output.textContent=density.value+'%';env.dirty=true;env.invalidate();};
 const raceButton=document.getElementById('drive-weather');
 raceButton.onclick=()=>{
   if(!drive)return;
   document.getElementById('race-more').click();
   open(true);toggle.focus({preventScroll:true});
 };
 box.addEventListener('keydown',e=>{
   if(e.key==='Escape'){
     e.stopPropagation();open(false);(drive?document.getElementById('race-more'):toggle).focus({preventScroll:true});
   }
   if(e.target===density&&e.key.startsWith('Arrow'))e.stopPropagation();
 });
 document.addEventListener('pointerdown',e=>{
   if(drive&&!box.hidden&&!box.contains(e.target))open(false);
 });
 function mode(phase){
   drive=phase==='drive';
   box.hidden=phase!=='browse';open(!drive&&expanded);
 }
 sync();mode('loading');
 return {mode,sync};
}
