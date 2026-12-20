/** Silent, deterministic track-intro graphics. No runtime network assets. */
export const INTRO_MS=22000;
const SVG='http://www.w3.org/2000/svg';
const C=['#ff6458','#ffc56f','#4ddbc9'];
const N=['北区','海贝湖','体育场'];
const E=['NORTH CAMPUS','HAIBEI LAKE','STADIUM'];
const W=800,H=550;
const mix=(a,b,q)=>a+(b-a)*q;
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const sm=v=>{v=clamp(v);return v*v*(3-2*v)};
const range=(v,a,b)=>clamp((v-a)/(b-a));
const wrap=(i,n)=>(i%n+n)%n;
const sdist=(a,b)=>Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2]);
function svg(doc,tag,attrs,parent){
 const el=doc.createElementNS(SVG,tag);
 for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v);
 if(parent)parent.appendChild(el);
 return el;
}
function line(arr,close=false){
 return arr.map(([x,z],i)=>(i?'L':'M')+x.toFixed(1)+','+z.toFixed(1)).join(' ')+(close?' Z':'');
}
function km(n,digits=2){return (n/1000).toFixed(digits)}
function normalize(v){
 const n=Math.hypot(...v)||1;return v.map(x=>x/n);
}
function routeData(track){
 if(!Array.isArray(track?.points)||track.points.length<5||
    track.points.some(p=>!Array.isArray(p)||p.length<3||p.slice(0,3).some(x=>!Number.isFinite(x))))
  throw new TypeError('Broadcast needs track.points as finite [x,y,z] vectors.');
 const pt=track.points,n=pt.length;
 const idx=Array.isArray(track.sectors)?[...track.sectors]:[];
 const s=idx.length===3&&idx[0]===0&&idx.every((a,i)=>Number.isInteger(a)&&a>=0&&a<n&&(i===0||a>idx[i-1]))
   ? idx:[0,Math.floor(n/3),Math.floor(n*2/3)];
 const ti=Number.isInteger(track.t10)&&track.t10>=0&&track.t10<n?track.t10:Math.floor(n*.65);
 const distance=[0];
 for(let i=0;i<n;i++)distance.push(distance[i]+sdist(pt[i],pt[(i+1)%n]));
 const computed=distance[n];
 if(computed<.01)throw new TypeError('Broadcast track needs nonzero route length.');
 const total=Number.isFinite(track.length)&&track.length>0?track.length:computed;
 const pmin=[Infinity,Infinity,Infinity],pmax=[-Infinity,-Infinity,-Infinity];
 for(const p of pt)for(let k=0;k<3;k++){pmin[k]=Math.min(pmin[k],p[k]);pmax[k]=Math.max(pmax[k],p[k]);}
 const center=pmin.map((v,i)=>(v+pmax[i])/2);
 const span=Math.max(pmax[0]-pmin[0],pmax[2]-pmin[2],1);
 const scale=Math.min((W-202)/Math.max(1,pmax[0]-pmin[0]),(H-130)/Math.max(1,pmax[2]-pmin[2]));
 const map=p=>[W/2+(p[0]-center[0])*scale,H/2+(p[2]-center[2])*scale];
 const seg=s.map((first,i)=>{
  const last=s[i+1]??n;
  const d=distance[last]-distance[first];
  return {first,last,start:distance[first]/computed,end:distance[last]/computed,meters:d/computed*total};
 });
 const width=Number.isFinite(track.halfWidth)&&track.halfWidth>0?track.halfWidth*2:null;
 return {pt,n,ti,center,span,map,seg,distance,computed,total,width};
}
function milestones(d){
 const {pt,n,ti,center,span,seg}=d; const T=pt[ti];
 const F=pt[0]; const dx=normalize([pt[wrap(ti+10,n)][0]-pt[wrap(ti-10,n)][0],0,pt[wrap(ti+10,n)][2]-pt[wrap(ti-10,n)][2]]);
 const S=seg[1];const M=pt[Math.floor((S.first+S.last)*.5)];
 const overview=(px,py,pz)=>({eye:[center[0]+px*span,center[1]+py*span,center[2]+pz*span],target:[...center]});
 const angle=(p,x,y,z)=>({eye:[p[0]+x,p[1]+y,p[2]+z],target:[p[0],p[1]+2,p[2]]});
 return [
  {t:0,...overview(1.02,.96,1.18)},
  {t:3.4,...overview(.79,1.21,1.02)},
  {t:7.8,...overview(.08,1.48,.69)},
  {t:9.1,...angle(M,-span*.32,span*.52,span*.39)},
  {t:12.3,...angle(M,-span*.24,span*.4,span*.25)},
  {t:13.4,...angle(T,-dx[0]*64+95,163,-dx[2]*64+80)},
  {t:16.95,...angle(T,dx[2]*71-15,98,-dx[0]*71+28)},
  {t:18.3,...overview(-.55,1.2,.88)},
  {t:20.1,...angle(F,89,125,-83)},
  {t:22,...angle(F,46,72,-56)},
 ];
}
export function createBroadcast(track,{host,onEnd=()=>{},onSkip}={}){
 if(!host?.ownerDocument)throw new TypeError('Broadcast needs an overlay host.');
 const doc=host.ownerDocument;
 const d=routeData(track),{pt,n,ti,map,seg,distance,computed,total,width}=d;
 const camera=milestones(d);
 const userMotion=doc.defaultView?.matchMedia?.('(prefers-reduced-motion: reduce)');
 let started=0,running=false,pose=null,phase=-1,pausedAt=0;
 host.classList.add('njbc');
 host.hidden=true;
 host.setAttribute('aria-label','天印湖街道赛，赛道导览');
 host.innerHTML=`
  <section class="njbc-shell" aria-label="赛道转播介绍">
   <div class="njbc-id"><span class="njbc-signal" aria-hidden="true"></span><span>TIAN YIN LAKE</span><span class="njbc-id-divider"></span><span>CIRCUIT BRIEF</span></div>
   <button class="njbc-skip" type="button">跳过 <span aria-hidden="true">↗</span></button>
   <div class="njbc-board">
    <div class="njbc-map" aria-label="从起终点依次呈现三个赛段和 T10 回头弯">
      <div class="njbc-map-top"><span>TRACK MAP / 01</span><span aria-hidden="true">N ↑</span></div>
      <div class="njbc-map-anchor" aria-hidden="true"></div>
      <div class="njbc-map-bottom"><span>START / FINISH</span><span>JIANGNING · NANJING</span></div>
    </div>
    <div class="njbc-data">
     <div class="njbc-over"><span class="njbc-slash"></span><span class="njbc-chapter">01 · 赛道巡览</span></div>
     <h2 class="njbc-title">天印湖<br>街道赛</h2>
     <p class="njbc-description">南京工程学院江宁校区 · 驾驶模拟</p>
     <dl class="njbc-metrics"><div><dt>全长 <span>DISTANCE</span></dt><dd class="njbc-distance"></dd></div><div><dt>赛段 <span>SECTORS</span></dt><dd>03</dd></div></dl>
     <ol class="njbc-sector-list" aria-label="赛段信息"></ol>
    </div>
   </div>
   <footer class="njbc-footer"><span class="njbc-footer-msg">赛道导览</span><div class="njbc-progress" role="progressbar" aria-label="介绍进度" aria-valuemin="0" aria-valuemax="22" aria-valuenow="0"><span></span></div><span class="njbc-clock">00 / 22</span></footer>
  </section>`;
 const $=s=>host.querySelector('.njbc-'+s);
 const title=$('title'),description=$('description'),chapter=$('chapter'),status=$('footer-msg');
 const footer=$('progress'),elapsedBar=footer.firstElementChild,clock=$('clock'),skipButton=$('skip');
 $('distance').textContent=km(total)+' KM';
 const sectorItems=seg.map((s,i)=>{
  const div=doc.createElement('li');
  div.style.setProperty('--sector',C[i]);
  div.innerHTML=`<b>S${i+1}</b><span>${N[i]} <small>${E[i]}</small></span><strong>${km(s.meters)} KM</strong>`;
  $('sector-list').appendChild(div);return div;
 });
 const art=svg(doc,'svg',{viewBox:`0 0 ${W} ${H}`,role:'img','aria-label':'天印湖赛道轮廓，按颜色标记三个赛段'},$('map-anchor'));
 const pad=32;
 for(let i=0;i<=W;i+=32)svg(doc,'path',{d:`M${i},${pad}V${H-pad}`,class:'njbc-grid'},art);
 for(let i=32;i<H;i+=32)svg(doc,'path',{d:`M${pad},${i}H${W-pad}`,class:'njbc-grid'},art);
 svg(doc,'path',{d:'M50,84V48H88M712,48H750V84M50,464V502H88M712,502H750V464',class:'njbc-angles'},art);
 const pathBase=line(pt.map(map),true);
 svg(doc,'path',{d:pathBase,class:'njbc-base-back'},art);
 svg(doc,'path',{d:pathBase,class:'njbc-base'},art);
 const paths=seg.map((s,i)=>svg(doc,'path',{d:line(Array.from({length:s.last-s.first+1},(_,j)=>map(pt[(s.first+j)%n]))),stroke:C[i],pathLength:1,'stroke-dasharray':'1 1','stroke-dashoffset':1,class:'njbc-segment'},art));
 const pT=map(pt[ti]);const pF=map(pt[0]);
 const t10G=svg(doc,'g',{class:'njbc-t10','data-feature':'t10'},art);
 const ring=svg(doc,'circle',{cx:pT[0],cy:pT[1],r:22,class:'njbc-focus'},t10G);
 svg(doc,'circle',{cx:pT[0],cy:pT[1],r:6,class:'njbc-apex'},t10G);
 const flip=pT[0]>W*.62?-1:1;
 const lx=pT[0]+flip*54,ly=clamp(pT[1]-46,56,H-54);
 svg(doc,'path',{d:`M${pT[0]},${pT[1]}L${pT[0]+flip*21},${ly}H${lx}`,class:'njbc-leader'},t10G);
 const lt=svg(doc,'text',{x:lx+flip*4,y:ly+5,'text-anchor':flip<0?'end':'start',class:'njbc-maplabel'},t10G);
 lt.textContent='T10';
 const s=svg(doc,'g',{transform:`translate(${pF[0]},${pF[1]}) rotate(-12)`},art);
 svg(doc,'rect',{x:-10,y:-9,width:20,height:18,fill:'#04111a',class:'njbc-start-box'},s);
 for(let j=0;j<3;j++)for(let i=0;i<4;i++)if((i+j)%2===0)svg(doc,'rect',{x:-8+4*i,y:-7+4*j,width:4,height:4,fill:'#fff'},s);
 const marker=svg(doc,'circle',{cx:pF[0],cy:pF[1],r:5,class:'njbc-marker'},art);
 const chapters=[
  {title:'天印湖|街道赛',chapter:'01 · 赛道巡览',detail:'南京工程学院江宁校区 · 驾驶模拟',flag:'赛道导览',sect:-1},
  {title:'全圈|走线',chapter:'02 · 完整走线',detail:'从起终点出发，按顺序经过三个赛段。',flag:'正在描绘路线',sect:-1},
  {title:'三个|赛段',chapter:'03 · 赛段分布',detail:'北区、海贝湖、体育场，依次连成一圈。',flag:'赛段标记',sect:1},
  {title:'T10|回头弯',chapter:'04 · 重点弯角',detail:'沿湖边进入三角环岛，回转后从东侧出弯。',flag:'弯角特写',sect:2},
  {title:'回到|起终点',chapter:'05 · 发车准备',detail:width?`全长 ${km(total)} 公里 · 模拟路面宽 ${Number(width.toFixed(1))} 米`:`全长 ${km(total)} 公里 · 三个赛段`,flag:'准备就绪',sect:-1}
 ];
 const paint=(time)=>{
  const reduced=!!userMotion?.matches;
  const t=time/1000;
  const f=t<2.4?0:t<8?1:t<13?2:t<17.85?3:4;
  if(f!==phase){
   phase=f;host.dataset.bcPhase=String(f);const a=chapters[f];
   const rows=a.title.split('|'),breakEl=doc.createElement('br');
   title.replaceChildren(rows[0],breakEl,rows[1]);chapter.textContent=a.chapter;description.textContent=a.detail;status.textContent=a.flag;
   for(let i=0;i<3;i++)sectorItems[i].classList.toggle('njbc-sector-on',a.sect===i);
  }
  elapsedBar.style.transform=`scaleX(${time/INTRO_MS})`;
  const sec=Math.min(22,Math.floor(t));clock.textContent=String(sec).padStart(2,'0')+' / 22';footer.setAttribute('aria-valuenow',sec);
  const trace=reduced?1:range(t,1.30,12.15);
  for(let i=0;i<3;i++)paths[i].setAttribute('stroke-dashoffset',(1-range(trace,seg[i].start,seg[i].end)).toFixed(4));
  const find=trace*computed;
  let i=1;while(i<n&&distance[i]<find)i++;
  const m=map(pt[i%n]);marker.setAttribute('cx',m[0]);marker.setAttribute('cy',m[1]);
  marker.style.opacity=t>=1.29&&t<12.25&&!reduced?'1':'0';
  t10G.style.opacity=f===3||reduced?'1':f===4?'.74':'.23';
  ring.setAttribute('r',reduced?'22':f===3?String(20+sm(range(t,13,15))*14):'19');
  if(reduced){pose={eye:[...camera[2].eye],target:[...camera[2].target],progress:time/INTRO_MS};return;}
  let j=1;while(j<camera.length-1&&t>camera[j].t)j++;
  const a=camera[j-1],b=camera[j],p=sm(range(t,a.t,b.t));
  pose={eye:a.eye.map((v,i)=>mix(v,b.eye[i],p)),target:a.target.map((v,i)=>mix(v,b.target[i],p)),progress:time/INTRO_MS};
 };
 const finish=(skipped)=>{
  if(!running)return;
  const data={skipped,elapsedMS:skipped?pausedAt:INTRO_MS};
  running=false;host.hidden=true;delete host.dataset.bcPlaying;
  if(skipped){try{onSkip?.(data);} finally {onEnd(data);}}
  else onEnd(data);
 };
 function tick(now=performance.now()){
  if(!running)return;
  if(!Number.isFinite(now))return;
  const played=clamp(now-started,0,INTRO_MS);
  pausedAt=played;paint(played);
  if(played===INTRO_MS)finish(false);
  return pose;
 }
 function start(now=performance.now()){
  started=Number.isFinite(now)?now:performance.now();pausedAt=0;running=true;phase=-1;
  host.hidden=false;host.dataset.bcPlaying='true';paint(0);
  // Defer keyboard focus only if the launcher currently owns focus.
  if(doc.activeElement?.matches?.('button'))skipButton.focus({preventScroll:true});
  return pose;
 }
 function skip(){finish(true);}
 skipButton.addEventListener('click',skip);
 host.addEventListener('keydown',e=>{if(e.key==='Escape'&&running){e.stopPropagation();e.preventDefault();skip();}});
 return {start,tick,skip,get pose(){return pose},get active(){return running}};
}
