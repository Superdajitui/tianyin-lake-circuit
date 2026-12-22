import {downloadJSON,downloadBytes} from './boot-transport-v214.mjs';

const root=new URL('./assets/campus-v24/',import.meta.url);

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

export async function loadCampus24(T,loader){
 const m=await downloadJSON(new URL('manifest.json',root));
 if(m?.version!==24||!Array.isArray(m.parts)||!m.parts.length||m.parts.length>40||
    m.parts.some(([name,n])=>!/^part-\d\d\.bin$/.test(name)||!Number.isInteger(n)||n<1||n>320000)||
    m.parts.reduce((a,[,n])=>a+n,0)!==m.bytes||m.unpackedBytes>70e6)throw Error('校园模型清单无效');
 const chunks=await Promise.all(m.parts.map(([name,bytes])=>
    downloadBytes(new URL(name,root),{bytes,source:'campus24'})));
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
 if(!floor?.isMesh||!floor.material.map||!scene.getObjectByName('Stacks'))throw Error('校园地表或建筑缺失');
 scene.position.set(49,0,265);
 scene.name='NJIT_Hongjing_1';
 scene.traverse(o=>{
   if(!o.isMesh)return;
   const mat=o.material;
   if(mat.map){
     mat.map.anisotropy=o===floor?8:4;
     mat.map.minFilter=T.LinearMipmapLinearFilter;
   }
 });
 // One opaque surface for water, streets, markings and their shadows.
 // Keep detail fixed to world coordinates and filter it before minification.
 floor.material.onBeforeCompile=shader=>{
   shader.vertexShader='varying vec3 vSite;\n'+shader.vertexShader.replace('#include <project_vertex>',
     'vSite=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
   shader.fragmentShader='varying vec3 vSite;\n'+shader.fragmentShader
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
     .replace('#include <fog_fragment>',`#include <fog_fragment>
       // Match the presentation ground after tone mapping, with no second overlay.
       gl_FragColor.rgb=mix(gl_FragColor.rgb,vec3(.514,.573,.525),
                           1.-smoothstep(-4.97,-2.92,vSite.y));`);
 };
 floor.material.customProgramCacheKey=()=> 'njit24-floor';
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
 return scene;
}
