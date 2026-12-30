import {downloadJSON,downloadBytes} from './boot-transport-v214.mjs?r=34';

const root=new URL('./assets/campus-v33/',import.meta.url);

export async function unpack(bytes){
 if(typeof DecompressionStream==='function'){
   try{
     const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
     return await new Response(stream).arrayBuffer();
   }catch{ /* older browsers use the bundled inflater */ }
 }
 const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');
 return gunzipSync(bytes).buffer;
}

// The browser and Blender assemble the same GLB. Keep the 75 existing
// cache keys, and edit the freshly inflated buffer before GLTFLoader sees it.
const updateRoot=new URL('./assets/campus-v34/',import.meta.url);
const deployed=root.href==='https://superdajitui.github.io/tianyin-lake-circuit/assets/campus-v33/';
const snapshot='https://raw.githubusercontent.com/Superdajitui/tianyin-lake-circuit/3a485e251ae64ab34b621d024b10f5d522066b0a/assets/';
function campusPart(url,bytes,expectedSHA256,source){
 const alternate=deployed?new URL(url.pathname.split('/assets/')[1],snapshot):undefined;
 return downloadBytes(url,{bytes,source,expectedSHA256,alternate,keep:false});
}
async function loadZhicheng(){
 const m=await downloadJSON(new URL('manifest.json',updateRoot));
 if(m?.version!==34||!Number.isInteger(m.patchBytes)||m.patchBytes<1||m.patchBytes>320000||
    !Number.isInteger(m.editBytes)||m.editBytes<1||m.editBytes>2e6||
    ![m.sha256,m.baseSHA256,m.patchSHA256].every(h=>/^[0-9a-f]{64}$/.test(h)))
   throw Error('经管楼更新清单无效');
 const data=await campusPart(new URL('zhicheng.bin',updateRoot),m.patchBytes,m.patchSHA256,'campus34');
 const edits=await unpack(data);
 if(edits.byteLength!==m.editBytes)throw Error('经管楼模型不完整');
 return {m,edits};
}
function applyUpdate(raw,base,{m,edits}){
 if(m.baseSHA256!==base.sha256||m.unpackedBytes!==raw.byteLength)throw Error('校园数据版本不符');
 const view=new DataView(edits),bytes=new Uint8Array(raw);
 let pos=0,end=0;
 while(pos<view.byteLength){
   if(pos+8>view.byteLength)throw Error('经管楼更新缺失');
   const start=view.getUint32(pos,true),n=view.getUint32(pos+4,true);
   pos+=8;
   if(start<end||!n||start+n>bytes.length||pos+n>view.byteLength)throw Error('经管楼模型范围异常');
   bytes.set(new Uint8Array(edits,pos,n),start);
   end=start+n;pos+=n;
 }
 return m.sha256;
}

export const loadCampus33=(T,loader)=>loadCampus(T,loader,false);
export const loadCampus34=(T,loader)=>loadCampus(T,loader,true);

async function baseModel(){
 const m=await downloadJSON(new URL('manifest.json',root));
 if(m?.version!==33||!Array.isArray(m.parts)||!m.parts.length||m.parts.length>80||
    m.parts.some(([name,n])=>!/^part-\d\d\.bin$/.test(name)||!Number.isInteger(n)||n<1||n>320000)||
    m.parts.reduce((a,[,n])=>a+n,0)!==m.bytes||m.unpackedBytes>70e6)throw Error('校园模型清单无效');
 const hashes=m.partSHA256;
 if(hashes!=null&&(!Array.isArray(hashes)||hashes.length!==m.parts.length||
    hashes.some(hash=>typeof hash!=='string'||!/^[0-9a-f]{64}$/.test(hash))))throw Error('校园分块校验清单无效');
 // Keep retries near the front of the queue. Copy each chunk directly into
 // its final offset, without retaining another 19 MB for the driving session.
 const payload=new Uint8Array(m.bytes);
 let next=0,offset=0,failed=false;
 async function worker(){
   while(!failed&&next<m.parts.length){
     const i=next++,[name,bytes]=m.parts[i],at=offset;
     offset+=bytes;
     try{
       const part=await campusPart(new URL(name,root),bytes,hashes?.[i],'campus33');
       payload.set(new Uint8Array(part),at);
     }catch(e){failed=true;throw e;}
   }
 }
 const parallel=globalThis.matchMedia?.('(any-pointer:coarse)').matches?3:4;
 await Promise.all(Array.from({length:parallel},worker));
 const raw=await unpack(payload);
 if(raw.byteLength!==m.unpackedBytes)throw Error('校园模型不完整');
 return {m,raw};
}

async function loadCampus(T,loader,current){
 const [{m,raw},update]=await Promise.all([baseModel(),current?loadZhicheng():null]);
 const digest=update?applyUpdate(raw,m,update):m.sha256;
 if(globalThis.crypto?.subtle){
   const hash=await crypto.subtle.digest('SHA-256',raw);
   const actual=Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('');
   if(actual!==digest)throw Error('校园模型校验失败');
 }
 const {scene}=await loader.parseAsync(raw,root.href);
 const floor=scene.getObjectByName('Terrain');
 const landmarks=['CY_Business_roof','CY_Business_Study','CY_Library_Stacks','CY_Engineering_solar32','CY_EastLinks_walk31','CY_WestLinks_tar31',
   'CY_Bay_deck33','CY_Bay_stair33','CY_Bay_rail33','CY_Labs_Lab','CY_Skywalk_iron29','CY_Towers_oxide32','CY_SouthSteps_gymstone32','CY_Labs_labroof32','CY_NorthLabs_ochre32','CY_Paving30_Gym'];
 if(!floor?.isMesh||!floor.material.map||landmarks.some(name=>!scene.getObjectByName(name)?.isMesh)||
   m.gateCount!==5||!m.ringClosed)throw Error('校园地表或建筑缺失');
 scene.position.set(49,0,265);
 scene.name='NJIT_Hongjing_1';
 scene.userData.baseSHA256=digest;
 scene.traverse(o=>{
   if(!o.isMesh)return;
   const mat=o.material;
   if(o.name.endsWith('_solar32')){mat.roughness=.29;mat.metalness=.31;}
   if(mat.map){
     mat.map.anisotropy=(o===floor||/Paving|Road|Verge/.test(o.name))?8:4;
     mat.map.minFilter=T.LinearMipmapLinearFilter;
   }
 });
 // One opaque surface for water, streets, markings and their shadows.
 // Keep detail fixed to world coordinates and filter it before minification.
 const water={surface:{value:null},transform:{value:new T.Matrix4()},weight:{value:0}};
 floor.material.onBeforeCompile=shader=>{
   Object.assign(shader.uniforms,{lakeImage:water.surface,lakeClip:water.transform,lakeMix:water.weight});
   shader.vertexShader='varying vec3 vSite;\n'+shader.vertexShader.replace('#include <project_vertex>',
     'vSite=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
   shader.fragmentShader='uniform sampler2D lakeImage; uniform mat4 lakeClip; uniform float lakeMix; varying vec3 vSite;\n'+shader.fragmentShader
     .replace('#include <color_fragment>',`#include <color_fragment>
       vec2 p=vSite.xz;
       float footprint=max(length(dFdx(p)),length(dFdy(p)));
       float shore=smoothstep(.024,.052,diffuseColor.b-diffuseColor.r)
         *smoothstep(.02,.05,diffuseColor.g-diffuseColor.r)*(1.-smoothstep(-1.3,-.83,vSite.y));
       vec3 ray=normalize(cameraPosition-vSite);
       float fresnel=pow(1.-abs(ray.y),3.);
       float wave=.6*sin(dot(p,vec2(.19,.56)))+.4*sin(dot(p,vec2(-.31,.47)));
       float detail=(1.-smoothstep(.23,.93,footprint))*sin(.4*p.x+3.6*p.y+2.*wave);
       diffuseColor.rgb=mix(diffuseColor.rgb,
         diffuseColor.rgb*(1.+.05*wave+.043*detail)+vec3(.11,.16,.19)*fresnel,shore);
       float lawn=smoothstep(.014,.056,diffuseColor.g-diffuseColor.b);
       float fleck=sin(dot(p,vec2(2.9,.72))+3.5*wave)*sin(dot(p,vec2(.3,3.7))-1.5*wave);
       diffuseColor.rgb*=1.+lawn*(.03*fleck*(1.-smoothstep(.18,.68,footprint))+.016*wave);`)
     .replace('#include <opaque_fragment>',`if(lakeMix>0. && shore>.01){
       vec4 projected=lakeClip*vec4(vSite.x,-1.55,vSite.z,1.);
       vec2 coord=projected.xy/projected.w*.5+.5;
       float dist=length(cameraPosition-vSite);
       float shimmer=sin(7.8*p.y+2.9*wave)*sin(1.79*p.x+p.y)+.51*sin(4.2*p.x-15.9*p.y);
       coord+=vec2(.0018*detail,.003*shimmer)*mix(.45,1.,smoothstep(1.,20.,dist));
       vec3 reflection=texture2D(lakeImage,clamp(coord,.002,.998)).rgb;
       vec3 lakeColour=mix(vec3(.04,.147,.104),reflection*vec3(.72,.91,.81),
                           .56+.28*fresnel);
       outgoingLight=mix(outgoingLight,lakeColour+.006*shimmer,lakeMix*shore);
     }
     #include <opaque_fragment>`)
     .replace('#include <fog_fragment>',`#include <fog_fragment>
       // Match the presentation ground after tone mapping, with no second overlay.
       gl_FragColor.rgb=mix(gl_FragColor.rgb,vec3(.514,.573,.525),
                           1.-smoothstep(-4.97,-2.92,vSite.y));`);
 };
 floor.material.customProgramCacheKey=()=> 'njit33-floor';
 // Each grid vertex is present once, row-major. Interpolate the same two
 // triangles the renderer uses, without a raycast on every pointer move.
 const p=floor.geometry.getAttribute('position');
 const side=Math.round(Math.sqrt(p.count));
 if(side*side!==p.count)throw Error('校园高程网格无效');
 const x0=p.getX(0)+scene.position.x,z0=p.getZ(0)+scene.position.z;
 const scale=(side-1)/(p.getX(side-1)-p.getX(0));
 scene.userData.heightAt=(x,z)=>{
   const u=(x-x0)*scale,v=(z-z0)*scale,i=Math.floor(u),j=Math.floor(v);
   if(i<0||j<0||i>=side-1||j>=side-1)return 0;
   const k=i+j*side,a=u-i,b=v-j;
   return p.getY(k)*(1-Math.max(a,b))+p.getY(k+side+1)*Math.min(a,b)
     +p.getY(k+1)*Math.max(a-b,0)+p.getY(k+side)*Math.max(b-a,0);
 };
 // Use a daylight horizon at pedestrian height. Never attach the backdrop
 // to the terrain, and leave the racing sky and its lighting alone.
 const day=new T.Mesh(new T.SphereGeometry(3000,24,16),new T.ShaderMaterial({
   uniforms:{dusk:{value:0}},
   side:T.BackSide,depthTest:false,depthWrite:false,fog:false,toneMapped:false,
   vertexShader:'varying vec3 dir;void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:`uniform float dusk;varying vec3 dir;
   float hash(vec2 p){return fract(sin(dot(mod(p,113.),vec2(12.189,79.43)))*3197.193);}
   float noise2(vec2 p){
     vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
     return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
   }
   void main(){
     vec3 d=normalize(dir);float h=d.y;
     vec2 uv=d.xz/max(.08,h+.13)*vec2(1.7,2.9);
     float n=.51*noise2(uv)+.28*noise2(uv*2.75)+.14*noise2(uv*6.2)+.07*noise2(uv*15.);
     vec3 sky=mix(vec3(.92,.946,.94),vec3(.21,.553,.866),smoothstep(-.067,.46,h));
     vec3 daylight=mix(sky,vec3(.97,.98,1.),smoothstep(.475,.79,n)*smoothstep(0.,.29,h)*.74);
     vec3 twilight=mix(vec3(.75,.47,.37),vec3(.132,.196,.363),smoothstep(-.06,.31,h))+.079*n;
     gl_FragColor=vec4(mix(daylight,twilight,dusk),1.);
   }`
 }));
 day.name='CuiyuanDay';day.frustumCulled=false;day.renderOrder=-scene.children.length-1000;
 // Only the lake viewpoints need a second pass. Cache it while the camera is still.
 const reflectionCamera=new T.PerspectiveCamera();
 const reflected=new T.Matrix4(),previous=new T.Matrix4(),clip=[new T.Plane(new T.Vector3(0,1,0),1.44)];
 let target=null;
 const led=scene.getObjectByName('CY_Skywalk_edgeLED').material;
 const glass=scene.getObjectByName('CY_Towers_mist30').material;
 const glow=new T.Group();
 for(const [x,y,z,c,p,r] of [[33.5,12.35,1.9,0xffa337,43,16],[33.5,4.95,1.9,0xffdfac,29,15],
   [28,9.4,7.7,0xffab40,11,8],[39,9.4,7.7,0xffab40,11,8]]){
   const light=new T.PointLight(c,p,r,1.6);light.position.set(x,y,z);glow.add(light);
 }
 glow.visible=false;glow.name='XuehaiEvening';
 scene.userData.daylight=(on,camera,root,sun,renderer,amb,night)=>{
   if(!glow.parent)root.add(glow);
   const dusk=!!(on&&night);
   if(dusk!==glow.visible){
     glow.visible=dusk;
     day.material.uniforms.dusk.value=Number(dusk);
     led.emissive.set(dusk?0xffbf46:0);led.emissiveIntensity=dusk?3.7:0;
     glass.emissive.set(dusk?0xf6c48a:0);glass.emissiveIntensity=dusk?.44:0;
     if(scene.visible){amb.intensity=dusk?.52:1.92;sun.intensity=dusk?.27:2.63;}
   }
   if(!day.parent)root.add(day);
   const managed=!!root.getObjectByName('JiangningSky');
   if(on&&!managed){
     day.position.copy(camera.position);
     sun.position.set(445,620,510);
     root.fog.color.set(dusk?0x736674:0xe1e8ee);root.fog.density=dusk?.005:.00136;
   }else if(!managed&&day.visible&&scene.visible){
     sun.position.set(490,570,-388);
     root.fog.color.set(0x9ea89b);root.fog.density=.00025;
   }
   day.visible=!!on&&!managed;
   water.weight.value=0;
   if(!on||camera.position.y>35||Math.abs(camera.position.x-33.5)>72
      ||camera.position.z<63||camera.position.z>775)return;
   camera.updateMatrixWorld();
   reflected.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
   if(!target||!previous.equals(reflected)||Math.abs((scene.userData.reflectPower??0)-sun.intensity)>.08){
     scene.userData.reflectPower=sun.intensity;
     if(!target)target=new T.WebGLRenderTarget(960,640,{depthBuffer:true});
     previous.copy(reflected);
     const m=reflectionCamera;
     m.copy(camera);
     m.position.y=-3.1-camera.position.y;
     const direction=camera.getWorldDirection(new T.Vector3());direction.y*=-1;
     m.up.setFromMatrixColumn(camera.matrixWorld,1);m.up.y*=-1;
     m.lookAt(direction.add(m.position));m.updateMatrixWorld();
     water.transform.value.multiplyMatrices(m.projectionMatrix,m.matrixWorldInverse);
     const old=renderer.getRenderTarget(),planes=renderer.clippingPlanes;
     water.surface.value=null;
     try{
       renderer.clippingPlanes=clip;
       renderer.setRenderTarget(target);
       renderer.render(root,m);
     }finally{
       renderer.setRenderTarget(old);
       renderer.clippingPlanes=planes;
     }
   }
   water.surface.value=target.texture;
   water.weight.value=1;
 };
 return scene;
}
