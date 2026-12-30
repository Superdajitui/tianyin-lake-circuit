import {bindClimate,bindCircuit} from './climate-shaders.mjs?r=37';
import {weatherPanel} from './weather-panel.mjs?r=37';

// Light azimuth and elevation are in degrees. Fog is relative to the useful
// viewing distance (whole campus, landmark, or cockpit). Colours are sRGB.
export const SEASONS={
 spring:{label:'春',name:'春日',sun:0xffe4c9,alt:39,az:44,power:2.41,ambient:0xe6eeff,fill:1.92,
   fog:0xecedf1,mist:1.08,high:0x88c0e2,low:0xf6f6f5,sky:0xffdbb0,
   leaves:[0xffcfce,0xa6c26e,0x89b468,0x486e52],grass:0xf5ffe3,shadow:.42,pink:1,breeze:.32},
 summer:{label:'夏',name:'盛夏',sun:0xfff4df,alt:66,az:64,power:3.02,ambient:0xddeeff,fill:1.76,
   fog:0xd3e7f1,mist:.74,high:0x3584ca,low:0xe0f1f9,sky:0xffefc9,
   leaves:[0x498555,0x68a247,0x41784c,0x2d6049],grass:0xc8f8cb,shadow:.61,breeze:1},
 autumn:{label:'秋',name:'金秋',sun:0xffc998,alt:26,az:138,power:2.95,ambient:0xffecd9,fill:1.84,
   fog:0xf1d2a7,mist:1.02,high:0x739bc0,low:0xffe8c6,sky:0xffbb71,
   leaves:[0xb55f42,0xf2c053,0xd08b49,0x355e48],grass:0xffe2ae,shadow:.5,amber:1,breeze:.45},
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
export const SEASON_SECONDS=75;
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

// Seed buffers are allocated once. The foreground volume follows the camera,
// with depth testing against buildings and perspective-scaled flakes.
function particleField(T,scene,mobile,time){
 let seed=93;
 const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
 const batches=[];
 for(const [mode,amount] of [[0,134],[1,1560],[2,924]]){
   const n=Math.round(amount*(mobile?.53:1)),points=new Float32Array(n*3);
   for(let i=0;i<points.length;i++)points[i]=rand();
   const geo=new T.BufferGeometry();
   geo.setAttribute('position',new T.BufferAttribute(points,3));
   const u={clockTime:time,pixel:{value:1},front:{value:1},strength:{value:0},autumn:{value:0}};
   const material=new T.ShaderMaterial({
     transparent:true,depthWrite:false,fog:false,toneMapped:false,uniforms:u,defines:{MODE:mode},
     vertexShader:`
       uniform float clockTime, pixel, front;
       varying vec3 seed;
       varying float turn;
       void main(){
         seed=position;
         float r=position.z,t=clockTime;
         float d=front+1.3+23.*r*r;
         float speed=.042+.035*r;
         #if MODE==1
           speed=.72+.74*(1.-r);
         #elif MODE==2
           speed=.084+.063*(1.-r);
         #endif
         float y=fract(position.y-t*speed);
         float x=position.x+.036*t*(1.2-r);
         #if MODE==1
           x=position.x+.134*t*speed;
         #else
           x+=.033*sin(t*.82+position.y*80.)+.019*sin(t*1.22+r*17.);
         #endif
         turn=position.x*143.+t*(.54+1.14*r);
         vec2 uv=(vec2(fract(x),y)-.5)*2.15;
         vec4 clip=projectionMatrix*vec4(0.,0.,-d,1.);
         clip.xy=uv*clip.w;
         gl_Position=clip;
         #if MODE==0
           gl_PointSize=pixel*mix(12.5,3.2,r);
         #elif MODE==1
           gl_PointSize=pixel*mix(19.,6.,r);
         #else
           gl_PointSize=pixel*mix(6.4,1.45,r);
         #endif
       }`,
     fragmentShader:`
       varying vec3 seed;
       varying float turn;
       uniform float strength,autumn;
       void main(){
         vec2 p=gl_PointCoord*2.-1.;
         float alpha=strength;
         vec3 col=vec3(1.);
         #if MODE==0
           float c=cos(turn),s=sin(turn);
           p=mat2(c,s,-s,c)*p;
           p.x*=1.26+.8*abs(sin(turn*1.97));
           p.x+=.18*p.y*p.y;
           float k=length(p*vec2(1.+.28*p.y,1.1));
           alpha*=1.-smoothstep(.72,1.,k);
           col=mix(vec3(1.,.83,.86),mix(vec3(.90,.44,.16),vec3(1.,.78,.28),seed.x),autumn);
           col+=.07*(1.-abs(p.x));
         #elif MODE==1
           float streak=abs(p.x-.21*p.y);
           alpha*=(1.-smoothstep(.016,.104,streak))*(1.-p.y*p.y)*.53;
           col=vec3(.78,.87,.94);
         #else
           alpha*=(1.-smoothstep(.28,1.,length(p)))*(.74+.24*sin(turn));
           col=vec3(.97,.99,1.);
         #endif
         gl_FragColor=vec4(col,alpha*(1.-.44*seed.z));
       }`
   });
   const obj=new T.Points(geo,material);
   obj.layers.enable(2);
   obj.frustumCulled=false;obj.renderOrder=1101;obj.visible=false;
   obj.name=['Petals','Rain','Snow'][mode];
   scene.add(obj);batches.push({obj,u,n});
 }
 return (camera,ratio,c,density)=>{
   for(let i=0;i<batches.length;i++){
     const {obj,u,n}=batches[i];
     const amount=i===0?(c.pink+c.amber)*(1-.84*Math.max(c.wet,c.snow)):i===1?c.wet:c.snow;
     const count=Math.floor(n*density);
     obj.visible=amount>.004&&count>0;
     if(!obj.visible)continue;
     obj.geometry.setDrawRange(0,count);
     u.pixel.value=ratio;u.strength.value=amount;u.front.value=camera.near;
     u.autumn.value=c.amber;
   }
 };
}

export class SeasonWeatherManager{
 constructor({T,scene,camera,renderer,sun,amb,sky,campus,mobile,invalidate}){
   Object.assign(this,{T,scene,camera,renderer,sun,amb,sky,campus,mobile,invalidate});
   this.reduced=matchMedia('(prefers-reduced-motion: reduce)');
   this.season='spring';this.weather='clear';this.auto=false;
   this.density=this.reduced.matches?0:.65;
   this.presets={};
   for(const s of order)for(const w of Object.keys(WEATHER))this.presets[s+w]=preset(T,s,w);
   this.current=preset(T,this.season,this.weather);
   this.start=preset(T,this.season,this.weather);
   this.goal=this.presets.springclear;
   this.snow=0;this.wet=0;this.t=1;this.elapsed=0;this.clock=0;this.last=0;this.dirty=true;
   const u=this.uniforms={};
   for(const k of ['Time','Snow','Wet','Cold','Autumn','Breeze'])u['sw'+k]={value:0};
   for(const k of ['Cherry','Gold','Tree','Fir','Grass','Sky'])u['sw'+k]={value:new T.Color()};
   bindClimate(campus,u);
   this.particles=particleField(T,scene,mobile,u.swTime);
   this.panel=weatherPanel(this,SEASONS,WEATHER);
   this.backdrop=new StillView(T,scene,renderer);
   this.shadowTime=-1;this.mapAz=-100;this.mapAlt=-100;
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
   document.addEventListener('visibilitychange',()=>{this.last=0;this.changed();});
 }
 attachRace(street){bindCircuit(street,this.uniforms);}
 phase(next){
   this.backdrop.reset();
   this.driving=next==='drive';
   this.last=0;this.shadowTime=-1;
   this.panel.mode(next);this.changed();
 }
 changed(){this.dirty=true;this.panel.sync();this.invalidate();}
 choose(season,weather){
   if(!SEASONS[season]||!WEATHER[weather])return;
   for(const k of COLORS)this.start[k].copy(this.current[k]);
   for(const k of NUMBERS)this.start[k]=this.current[k];
   if(this.season!==season)this.elapsed=0;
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
   return (moving||settling||this.auto)&&(now-this.last>=(moving||this.t<1?(this.mobile?66:42):settling?120:500));
 }
 update(now,baseFog){
   const dt=this.last?Math.max(0,Math.min(.7,(now-this.last)*.001)):0;
   this.last=now;this.dirty=false;
   if(this.auto&&(this.elapsed+=dt)>=SEASON_SECONDS)this.choose(order[(order.indexOf(this.season)+1)%4],this.weather);
   this.clock+=dt;
   const c=this.current,u=this.uniforms;
   const previous=this.t;
   this.t=Math.min(1,this.t+dt/(this.reduced.matches?.62:2.6));
   const f=this.t*this.t*(3-2*this.t);
   for(const k of NUMBERS)c[k]=mix(this.start[k],this.goal[k],f);
   for(const k of COLORS)c[k].lerpColors(this.start[k],this.goal[k],f);
   this.snowTarget=c.frost+(1-c.frost)*c.snow;
   this.snow=mix(this.snow,this.snowTarget,1-Math.exp(-dt/(c.wet>.1?3:c.snow>.1?8:4)));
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
   sun.position.copy(g.sunDir.value).multiplyScalar(1830);
   g.skyHaze.value.copy(c.fog).convertLinearToSRGB();
   g.skyHigh.value.set(c.high.r,c.high.g,c.high.b);
   g.skyLow.value.set(c.low.r,c.low.g,c.low.b);
   g.skyLight.value.set(c.sky.r,c.sky.g,c.sky.b);
   g.sunVisibility.value=1-.96*c.cloud;g.cloudCover.value=c.cloud;
   sun.shadow.intensity=c.shadow;
   sun.shadow.radius=1+2.25*c.cloud+1.15*c.cold;
   // Freeze the map for static sun angles. Weather only changes shadow contrast.
   if(this.shadowTime<0||((Math.abs(c.az-this.mapAz)+Math.abs(c.alt-this.mapAlt)>1.7)&&
     now-this.shadowTime>(this.mobile?410:215))||(this.t===1&&previous<1)){
     renderer.shadowMap.needsUpdate=true;
     this.shadowTime=now;this.mapAz=c.az;this.mapAlt=c.alt;
   }
   this.particles(camera,Math.min(1.75,renderer.domElement.width/Math.max(1,renderer.domElement.clientWidth)),c,this.density);
 }
}


const smoothSummer=b=>clamp((b-.55)/.45);

// At a fixed overhead viewpoint particles are entirely in front of the campus.
// Keep its antialiased colour in GPU memory. Near buildings or in the car, draw
// the normal depth-tested scene. No extra render target during camera movement.
class StillView{
 constructor(T,scene,renderer){
   this.T=T;this.scene=scene;this.renderer=renderer;
   this.view=new T.Matrix4();this.projection=new T.Matrix4();
   this.drops=['Petals','Rain','Snow'].map(name=>scene.getObjectByName(name));
   this.image={value:null};
   const quad=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
     uniforms:{saved:this.image},depthTest:false,depthWrite:false,toneMapped:false,
     vertexShader:`varying vec2 vScreen;void main(){vScreen=uv;gl_Position=vec4(position.xy,0.,1.);}`,
     fragmentShader:`varying vec2 vScreen;uniform sampler2D saved;void main(){gl_FragColor=texture2D(saved,vScreen);}`
   }));
   quad.layers.set(2);quad.frustumCulled=false;quad.renderOrder=-10;quad.name='StillCampus';
   scene.add(quad);this.reset();
 }
 reset(){this.valid=false;this.rest=0;}
 draw(env){
   const {scene,renderer,drops}=this,{camera}=env,canvas=renderer.domElement;
   const changed=!this.view.equals(camera.matrixWorld)||!this.projection.equals(camera.projectionMatrix);
   if(changed){
     this.view.copy(camera.matrixWorld);this.projection.copy(camera.projectionMatrix);
     this.reset();
   }
   if(changed||camera.position.y<68||env.t<1||env.uniforms.swBreeze.value>.002||
      !(drops[0].visible||drops[1].visible||drops[2].visible)||++this.rest<2){
     this.valid=false;
     renderer.render(scene,camera);return;
   }
   const w=canvas.width,h=canvas.height,img=this.image.value;
   if(!img||img.image.width!==w||img.image.height!==h){
     img?.dispose();
     this.image.value=new this.T.FramebufferTexture(w,h);this.valid=false;
   }
   if(!this.valid||Math.abs(env.snow-this.snow)>.015||Math.abs(env.wet-this.wet)>.021||renderer.shadowMap.needsUpdate){
     for(const p of drops)p.layers.disable(0);
     renderer.render(scene,camera);
     renderer.copyFramebufferToTexture(this.image.value);
     for(const p of drops)p.layers.enable(0);
     this.wet=env.wet;this.snow=env.snow;this.valid=true;
   }
   const mask=camera.layers.mask;
   camera.layers.set(2);
   renderer.render(scene,camera);
   camera.layers.mask=mask;
 }
}
