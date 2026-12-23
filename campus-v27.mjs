import {downloadJSON,downloadBytes} from './boot-transport-v214.mjs';

const root=new URL('./assets/campus-v27/',import.meta.url);

async function unpack(bytes){
 if(typeof DecompressionStream==='function'){
   try{
     const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
     return await new Response(stream).arrayBuffer();
   }catch{ /* older browsers use the bundled inflater */ }
 }
 const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');
 return gunzipSync(bytes).buffer;
}

export async function loadCampus27(T,loader){
 const m=await downloadJSON(new URL('manifest.json',root));
 if(m?.version!==27||!Array.isArray(m.parts)||!m.parts.length||m.parts.length>80||
    m.parts.some(([name,n])=>!/^part-\d\d\.bin$/.test(name)||!Number.isInteger(n)||n<1||n>320000)||
    m.parts.reduce((a,[,n])=>a+n,0)!==m.bytes||m.unpackedBytes>70e6)throw Error('校园模型清单无效');
 const chunks=await Promise.all(m.parts.map(([name,bytes])=>
    downloadBytes(new URL(name,root),{bytes,source:'campus27'})));
 const payload=new Uint8Array(m.bytes);
 let at=0;
 for(const part of chunks){payload.set(new Uint8Array(part),at);at+=part.byteLength;}
 const raw=await unpack(payload);
 if(raw.byteLength!==m.unpackedBytes)throw Error('校园模型不完整');
 if(globalThis.crypto?.subtle){
   const hash=await crypto.subtle.digest('SHA-256',raw);
   const actual=Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('');
   if(actual!==m.sha256)throw Error('校园模型校验失败');
 }
 const {scene}=await loader.parseAsync(raw,root.href);
 const floor=scene.getObjectByName('Terrain');
 if(!floor?.isMesh||!floor.material.map||!scene.getObjectByName('CY_Library_Stacks')||m.gateCount!==5||!m.ringClosed)throw Error('校园地表或建筑缺失');
 scene.position.set(49,0,265);
 scene.name='NJIT_Hongjing_1';
 scene.traverse(o=>{
   if(!o.isMesh)return;
   const mat=o.material;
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
 floor.material.customProgramCacheKey=()=> 'njit27-floor';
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
   side:T.BackSide,depthTest:false,depthWrite:false,fog:false,toneMapped:false,
   vertexShader:'varying vec3 dir;void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:`varying vec3 dir;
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
     gl_FragColor=vec4(mix(sky,vec3(.97,.98,1.),smoothstep(.475,.79,n)*smoothstep(0.,.29,h)*.74),1.);
   }`
 }));
 day.name='CuiyuanDay';day.frustumCulled=false;day.renderOrder=-999;
 // Only the lake viewpoints need a second pass. Cache it while the camera is still.
 const reflectionCamera=new T.PerspectiveCamera();
 const reflected=new T.Matrix4(),previous=new T.Matrix4(),clip=[new T.Plane(new T.Vector3(0,1,0),1.44)];
 let target=null;
 scene.userData.daylight=(on,camera,root,sun,renderer)=>{
   if(!day.parent)root.add(day);
   if(on){
     day.position.copy(camera.position);
     sun.position.set(445,620,510);
     root.fog.color.set(0xe1e8ee);root.fog.density=.00136;
   }else if(day.visible&&scene.visible){
     sun.position.set(490,570,-388);
     root.fog.color.set(0x9ea89b);root.fog.density=.00025;
   }
   day.visible=!!on;
   water.weight.value=0;
   if(!on||camera.position.y>35||Math.abs(camera.position.x-33.5)>72
      ||camera.position.z<63||camera.position.z>775)return;
   camera.updateMatrixWorld();
   reflected.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
   if(!target||!previous.equals(reflected)){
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
