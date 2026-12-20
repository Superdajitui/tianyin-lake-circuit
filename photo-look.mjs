// A small, stable world-space finish for the interactive model.
// Detailed projected stone, glass and asphalt are rendered separately in Blender.
const surfaces=Object.freeze([
 [/^road$|^course_(?:surface|asphalt)|^track_asphalt/i,[.22,21,.12]],
 [/asphalt|road.*(?:main|local|service|tar)/i,[.105,16,.065]],
 [/barrier_armco|barrier_grey|fence_powder_steel|fence_metal/i,[.045,9,.15]],
 [/paver|paving|plaster|concrete|wall|brick|granite|sidewalk|masonry|pavement/i,[.07,10,.05]],
 [/turf|meadow|grass|park.*ground/i,[.075,3.5,.03]],
]);
export function surfaceFinish(root,{mobile=false}={}){
 const seen=new Set();
 root.traverse(o=>{
  if(!o.isMesh)return;
  for(const m of [].concat(o.material||[])){
   if(!m?.isMeshStandardMaterial||seen.has(m)||m.userData?.photoLook)continue;
   seen.add(m);
   const name=m.name||'';
   if(/mark|paint|line|rubber|leaf|water/i.test(name)&&!/^road$/i.test(name))continue;
   if(/window|glaz|glass/i.test(name)){
      m.roughness=Math.min(.45,Math.max(.24,m.roughness*.83));
      if('metalness'in m)m.metalness=Math.min(.15,m.metalness+.045);
   }else if(/roof/i.test(name)){m.roughness=Math.max(m.roughness,.72);}
   if(mobile&&!/[:_]road|^road$|asphalt|course_surface|v11road|tarmac/i.test(name))continue;
   const match=surfaces.find(([pattern])=>pattern.test(name));if(!match)continue;
   const [strength,scale,rough]=match[1];
   m.userData.photoLook=true;
   m.onBeforeCompile=shader=>{
    shader.vertexShader='varying vec3 vPhotoPos;\n'+shader.vertexShader.replace('#include <project_vertex>',`vec4 photoP=vec4(transformed,1.);
#ifdef USE_INSTANCING
 photoP=instanceMatrix*photoP;
#endif
 vPhotoPos=(modelMatrix*photoP).xyz;
 #include <project_vertex>`);
    shader.fragmentShader=`varying vec3 vPhotoPos;
 float photoRandom(vec3 p){
  p=fract(p*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);
 }
 `+shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
 vec3 pp=vPhotoPos*${scale.toFixed(2)};
 vec3 cell=floor(pp);vec3 f=fract(pp); f=f*f*(3.-2.*f);
 float grain=mix(mix(photoRandom(cell),photoRandom(cell+vec3(1,0,0)),f.x),mix(photoRandom(cell+vec3(0,0,1)),photoRandom(cell+vec3(1,0,1)),f.x),f.z);
 float surfaceMottle=.55*sin(dot(vPhotoPos,vec3(.131,.453,.098)))+.45*sin(dot(vPhotoPos,vec3(-.28,.15,.207)));
 float detailFade=1.-smoothstep(24.,90.,distance(cameraPosition,vPhotoPos));
 diffuseColor.rgb*=1.+ (grain-.5)*detailFade*${(strength*(mobile?.55:1)).toFixed(3)} + surfaceMottle*${(strength*.55).toFixed(3)};`)
    .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
 roughnessFactor=clamp(roughnessFactor+surfaceMottle*${rough.toFixed(3)},.04,1.);`);
   };
   m.customProgramCacheKey=()=>[strength,scale,rough,mobile].join('/');
  }
 });
}
