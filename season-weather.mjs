import {createWeatherField} from './weather-field.mjs?r=40';
import {bindClimate,bindCircuit} from './climate-shaders.mjs?r=40';
import {weatherPanel} from './weather-panel.mjs?r=41';

// Light azimuth and elevation are in degrees. Fog is relative to the useful
// viewing distance (whole campus, landmark, or cockpit). Colours are sRGB.
export const SEASONS={
 spring:{label:'春',name:'春日',sun:0xffe4c9,alt:39,az:44,power:2.41,ambient:0xe6eeff,fill:1.92,
   fog:0xecedf1,mist:1.08,high:0x88c0e2,low:0xf6f6f5,sky:0xffdbb0,
   leaves:[0xecd0c7,0xa5b47b,0x819869,0x4d6956],grass:0xebe8da,shadow:.62,pink:1,breeze:.32},
 summer:{label:'夏',name:'盛夏',sun:0xfff4df,alt:66,az:64,power:3.02,ambient:0xddeeff,fill:1.76,
   fog:0xd3e7f1,mist:.74,high:0x578fbc,low:0xe0f1f9,sky:0xffefc9,
   leaves:[0x55764e,0x789359,0x4c7051,0x37574a],grass:0xd7e5d8,shadow:.69,breeze:1},
 autumn:{label:'秋',name:'金秋',sun:0xffc998,alt:26,az:138,power:2.95,ambient:0xffecd9,fill:1.84,
   fog:0xf1d2a7,mist:1.02,high:0x739bc0,low:0xffe8c6,sky:0xffbb71,
   leaves:[0xad6a50,0xe0b760,0xc18a54,0x455f50],grass:0xffe2ae,shadow:.6,amber:1,breeze:.45},
 winter:{label:'冬',name:'冬日',sun:0xfff4eb,alt:30,az:42,power:2.01,ambient:0xcce2ff,fill:2.12,
   fog:0xdde7f2,mist:1.22,high:0x88add1,low:0xf4f8fc,sky:0xffead7,
   leaves:[0x968788,0x98967f,0x818378,0x3f655d],grass:0xd5d4ca,shadow:.32,cold:1,frost:.39,breeze:.12}
};
export const WEATHER={
 clear:{label:'晴',light:1,fill:1,tint:0xffffff,blend:0,fog:0xffffff,mist:1,cloud:.05,shadow:1},
 cloudy:{label:'阴',light:.46,fill:1.14,tint:0xc2cdd9,blend:.69,fog:0xc9d3db,mist:1.31,cloud:.75,shadow:.42},
 rain:{label:'雨',light:.26,fill:.93,tint:0x91a4b5,blend:.87,fog:0x98aab7,mist:1.95,cloud:1,shadow:.23,wet:1},
 snow:{label:'雪',light:.43,fill:1.21,tint:0xd6e2ef,blend:.84,fog:0xe1e9f1,mist:1.78,cloud:.9,shadow:.29,snow:1}
};
const mild=['clear','cloudy','rain'];
export const ALLOWED={spring:mild,summer:mild,autumn:mild,winter:['clear','cloudy','snow']};
export const SEASON_SECONDS=120,WEATHER_SECONDS=40;
const AUTO_FADE=8,MANUAL_FADE=2.6;
const timer=period=>({period,enabled:true,elapsed:0});
function due(clock,dt){return clock.enabled&&clock.elapsed+dt>=clock.period;}
function advance(clock,dt){
 if(!clock.enabled)return false;
 clock.elapsed+=dt;
 if(clock.elapsed<clock.period)return false;
 clock.elapsed%=clock.period;
 return true;
}
const order=Object.keys(SEASONS),mix=(a,b,t)=>a+(b-a)*t;
const clamp=x=>Math.max(0,Math.min(1,x));
const COLORS=['sun','ambient','fog','high','low','sky','cherry','gold','tree','fir','grass'];
const NUMBERS=['alt','az','power','fill','mist','cloud','shadow','wet','snow','frost','pink','amber','cold','breeze'];
function preset(T,season,weather){
 const s=SEASONS[season],w=WEATHER[weather],tint=new T.Color(w.tint);
 const rgb=(c,strength=0)=>new T.Color(c).lerp(tint,w.blend*strength);
 const [cherry,gold,tree,fir]=s.leaves.map(x=>rgb(x));
 return {sun:rgb(s.sun,.8),ambient:rgb(s.ambient,.57),fog:rgb(s.fog).lerp(new T.Color(w.fog),w.blend),
   high:rgb(s.high,1),low:rgb(s.low,.85),sky:rgb(s.sky,.6),cherry,gold,tree,fir,grass:rgb(s.grass),
   alt:s.alt,az:s.az,power:s.power*w.light,fill:s.fill*w.fill,mist:s.mist*w.mist,cloud:w.cloud,
   shadow:s.shadow*w.shadow,wet:w.wet||0,snow:w.snow||0,frost:(s.frost||0)*(w.wet ? .24 : 1),
   pink:s.pink||0,amber:s.amber||0,cold:s.cold||0,breeze:s.breeze};
}

export class SeasonWeatherManager{
 constructor({T,scene,camera,renderer,sun,amb,sky,campus,mobile,invalidate}){
   Object.assign(this,{T,scene,camera,renderer,sun,amb,sky,campus,mobile,invalidate});
   this.reduced=matchMedia('(prefers-reduced-motion: reduce)');
   this.season='spring';this.weather='clear';
   this.rotation={season:timer(SEASON_SECONDS),weather:timer(WEATHER_SECONDS)};
   this.active=false;this.rotationAt=null;this.duration=MANUAL_FADE;
   this.density=this.reduced.matches?0:.65;
   this.presets={};
   for(const s of order)for(const w of ALLOWED[s])this.presets[s+w]=preset(T,s,w);
   this.current=preset(T,this.season,this.weather);
   this.start=preset(T,this.season,this.weather);
   this.goal=this.presets.springclear;
   this.snow=0;this.startSnow=0;this.wet=0;this.t=1;this.clock=0;this.last=0;this.dirty=true;
   const u=this.uniforms={};
   for(const k of ['Time','Snow','Wet','Cold','Autumn','Breeze'])u['sw'+k]={value:0};
   for(const k of ['Cherry','Gold','Tree','Fir','Grass','Sky'])u['sw'+k]={value:new T.Color()};
   bindClimate(campus,u);
   this.particles=createWeatherField(T,scene,campus,mobile,u.swTime);
   this.panel=weatherPanel(this,SEASONS,WEATHER);
   this.shadowTime=-1;this.mapAz=-100;this.mapAlt=-100;
   this.direction=new T.Vector3();this.shadowSpan=0;
   renderer.shadowMap.enabled=true;
   renderer.shadowMap.type=T.PCFShadowMap;
   renderer.shadowMap.autoUpdate=false;
   sun.castShadow=true;
   sun.shadow.mapSize.setScalar(mobile?1024:2048);
   Object.assign(sun.shadow.camera,{left:-880,right:880,bottom:-880,top:880,near:50,far:3900});
   sun.shadow.camera.updateProjectionMatrix();
   sun.shadow.bias=-.00013;sun.shadow.normalBias=.24;
   scene.add(sun.target);
   this.reduced.addEventListener?.('change',()=>{if(this.reduced.matches)this.density=0;this.changed();});
   document.addEventListener('visibilitychange',()=>{
     this.pauseClock();
     this.last=0;this.changed();
   });
 }
 attachRace(street){bindCircuit(street,this.uniforms);}
 phase(next){
   this.pauseClock();
   this.driving=next==='drive';
   this.active=this.driving||next==='browse';
   this.last=0;this.shadowTime=-1;
   this.panel.mode(next);this.changed();
 }
 changed(){this.dirty=true;this.panel.sync();this.invalidate();}
 allowed(weather){return ALLOWED[this.season].includes(weather);}
 // Timers use visible scene time. An idle map needs no redraw until a deadline.
 pauseClock(){
   this.accountTime(performance.now());
   this.rotationAt=null;
 }
 accountTime(now){
   if(this.rotationAt===null)return;
   const dt=Math.max(0,(now-this.rotationAt)/1000);
   const {season,weather}=this.rotation;
   if(season.enabled)season.elapsed+=dt;
   if(weather.enabled)weather.elapsed+=dt;
   this.rotationAt=now;
 }
 setAuto(key,enabled){
   this.accountTime(performance.now());
   const timer=this.rotation[key];
   timer.enabled=enabled;timer.elapsed=0;
   this.changed();
 }
 select(key,value){
   if(key==='season'?!order.includes(value):!this.allowed(value))return;
   this.setAuto(key,false);
   this.choose(key==='season'?value:this.season,key==='weather'?value:this.weather);
 }
 rotate(now){
   if(!this.active||document.hidden)return;
   const dt=this.rotationAt===null?0:Math.max(0,(now-this.rotationAt)/1000);
   this.rotationAt=now;
   const changeSeason=advance(this.rotation.season,dt);
   const changeWeather=advance(this.rotation.weather,dt);
   if(!changeSeason&&!changeWeather)return;
   const season=changeSeason?order[(order.indexOf(this.season)+1)%order.length]:this.season;
   const list=ALLOWED[season];
   // Resolve both clocks in one change. An invalid outgoing weather always
   // uses the new season's first option at a simultaneous change.
   const weather=changeWeather?list[(list.indexOf(this.weather)+1)%list.length]:this.weather;
   this.choose(season,weather,AUTO_FADE);
 }
 choose(season,weather,duration=MANUAL_FADE){
   if(!order.includes(season))return;
   if(!ALLOWED[season].includes(weather))weather=weather==='rain'?'cloudy':'clear';
   if(season===this.season&&weather===this.weather)return;
   this.startSnow=this.snow;
   for(const k of COLORS)this.start[k].copy(this.current[k]);
   for(const k of NUMBERS)this.start[k]=this.current[k];
   this.duration=duration;
   this.season=season;this.weather=weather;
   this.goal=this.presets[season+weather];this.t=0;this.last=0;
   this.changed();
 }
 needsFrame(now){
   if(this.dirty)return true;
   const c=this.current;
   const moving=this.density>.001&&(c.pink+c.amber+c.snow+c.wet>.005||
     (!this.reduced.matches&&c.breeze>.55));
   const settling=this.t<1||Math.abs(this.snow-this.snowTarget)>.002||Math.abs(this.wet-c.wet)>.002;
   const dt=this.rotationAt===null?0:(now-this.rotationAt)/1000;
   if(this.active&&!document.hidden&&(due(this.rotation.season,dt)||due(this.rotation.weather,dt)))return true;
   return (moving||settling)&&(now-this.last>=(moving||this.t<1?(this.mobile?66:42):120));
 }
 update(now,baseFog){
   this.rotate(now);
   const dt=this.last?Math.max(0,Math.min(.7,(now-this.last)*.001)):0;
   this.last=now;this.dirty=false;
   this.clock+=dt;
   const c=this.current,u=this.uniforms;
   const previous=this.t;
   this.t=Math.min(1,this.t+dt/(this.reduced.matches?.62:this.duration));
   const f=this.t*this.t*(3-2*this.t);
   for(const k of NUMBERS)c[k]=mix(this.start[k],this.goal[k],f);
   for(const k of COLORS)c[k].lerpColors(this.start[k],this.goal[k],f);
   if(this.season==='winter'){
     this.snowTarget=c.frost+(1-c.frost)*c.snow;
     this.snow=mix(this.snow,this.snowTarget,1-Math.exp(-dt/(c.snow>.1?8:4)));
   }else{
     // Finite melt shared by manual, interrupted and automatic transitions.
     this.snowTarget=0;
     this.snow=this.startSnow*(1-f);
     c.snow=this.start.snow*(1-f)*(1-f);
   }
   this.wet=mix(this.wet,c.wet,1-Math.exp(-dt/(c.wet>this.wet?.68:2.8)));
   u.swWet.value=this.wet;u.swSnow.value=this.snow;u.swCold.value=c.cold+.23*c.snow;
   u.swTime.value=this.clock;u.swBreeze.value=this.reduced.matches?0:c.breeze*this.density*smoothSummer(c.breeze);
   u.swAutumn.value=c.amber;
   u.swCherry.value.copy(c.cherry);u.swGold.value.copy(c.gold);u.swTree.value.copy(c.tree);
   u.swFir.value.copy(c.fir);u.swGrass.value.copy(c.grass);u.swSky.value.copy(c.low);
   const {scene,sun,amb,sky,camera,renderer}=this;
   scene.fog.color.copy(c.fog);scene.fog.density=baseFog*c.mist;
   sun.color.copy(c.sun);sun.intensity=c.power;amb.color.copy(c.ambient);amb.intensity=c.fill;
   const g=sky.material.uniforms;
   const el=c.alt*Math.PI/180,az=c.az*Math.PI/180;
   g.sunDir.value.set(Math.cos(el)*Math.sin(az),Math.sin(el),Math.cos(el)*Math.cos(az));
   // Snap the light volume to a small set of zones. Reuse the depth
   // map while orbiting inside a zone, without blurring nearby shadows.
   const eye=camera.position,dir=camera.getWorldDirection(this.direction);
   const span=eye.y>295?1000:eye.y>105?465:eye.y>39?230:134;
   const lead=Math.min(span*.46,Math.max(35,eye.y/Math.max(.27,-dir.y)));
   const x=span===1000?0:eye.x+lead*dir.x,z=span===1000?88:eye.z+lead*dir.z;
   const target=sun.target.position;
   const shift=this.shadowSpan!==span||Math.abs(target.x-x)>span*.39||Math.abs(target.z-z)>span*.39;
   if(shift){
     this.shadowSpan=span;
     target.set(x,0,z);
     const cam=sun.shadow.camera;
     Object.assign(cam,{left:-span,right:span,bottom:-span,top:span,near:Math.max(50,1720-1.7*span),far:1940+1.7*span});
     cam.updateProjectionMatrix();
     sun.shadow.bias=-.000085;sun.shadow.normalBias=Math.min(.22,span*.00046);
   }
   sun.position.copy(g.sunDir.value).multiplyScalar(1830).add(target);
   g.skyHaze.value.copy(c.fog).convertLinearToSRGB();
   g.skyHigh.value.set(c.high.r,c.high.g,c.high.b);
   g.skyLow.value.set(c.low.r,c.low.g,c.low.b);
   g.skyLight.value.set(c.sky.r,c.sky.g,c.sky.b);
   g.sunVisibility.value=1-.96*c.cloud;g.cloudCover.value=c.cloud;
   sun.shadow.intensity=c.shadow;
   sun.shadow.radius=1+2.25*c.cloud+1.15*c.cold;
   // Freeze the map for static sun angles. Weather only changes shadow contrast.
   if(shift||this.shadowTime<0||((Math.abs(c.az-this.mapAz)+Math.abs(c.alt-this.mapAlt)>1.7)&&
     now-this.shadowTime>(this.mobile?410:215))||(this.t===1&&previous<1)){
     renderer.shadowMap.needsUpdate=true;
     this.shadowTime=now;this.mapAz=c.az;this.mapAlt=c.alt;
   }
   this.particles(c,this.density,this.driving);
 }
}


const smoothSummer=b=>clamp((b-.55)/.45);
