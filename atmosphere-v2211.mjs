// Cheap, asset-free atmosphere and edge blending for the Tianyin Lake scene.
const MAP_TONE='#839286', RACE_GROUND='#817465', MAP_HAZE='#9ea89b', RACE_HAZE='#c39e82';
const MAP_VERGE='#617e6d',RACE_VERGE='#706552';
// West to west-northwest at 9° elevation; visible near the start without a screen-space flare.
const SUN=Object.freeze([-.945,.162,.282]);
export function useSunset(phase,mode){return phase==='drive'&&(mode==='chase'||mode==='hood');}
const cloudCode=`
float hashField(vec2 p){
 vec3 q=fract(vec3(p.xyx)*.1031);
 q+=dot(q,q.yzx+33.33);
 return fract((q.x+q.y)*q.z);
}
float cloudNoise(vec2 p){
 vec2 i=floor(p), f=fract(p);f=f*f*(3.0-2.0*f);
 return mix(mix(hashField(i),hashField(i+vec2(1.,0.)),f.x),
            mix(hashField(i+vec2(0.,1.)),hashField(i+vec2(1.,1.)),f.x),f.y);
}`;
function sunsetSky(T,direction){
 const material=new T.ShaderMaterial({
  name:'v2211_sunset_sky_material',side:T.BackSide,depthTest:false,depthWrite:false,fog:false,toneMapped:false,
  uniforms:{sunDirection:{value:direction}},
  vertexShader:`varying vec3 vDirection;
   void main(){vDirection=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  // Palette assembled in display space; no film curve on this distant emission.
  // Angular gradation, sparse anisotropic cirrus and a small low sun, no camera-attached artwork.
  fragmentShader:`varying vec3 vDirection;
   uniform vec3 sunDirection;
   ${cloudCode}
   void main(){
    vec3 d=normalize(vDirection);
    float elevation=clamp(d.y,0.,1.),angle=max(0.,dot(d,sunDirection));
    float sunward=pow(max(.0,dot(normalize(d.xz+vec2(.00001,0.)),normalize(sunDirection.xz))),2.15);
    vec3 horizon=mix(vec3(.76,.60,.55),vec3(.98,.67,.40),sunward);
    vec3 base=mix(horizon,vec3(.48,.51,.63),smoothstep(0.,.28,elevation));
    base=mix(base,vec3(.235,.348,.485),smoothstep(.13,.89,elevation));
    float halo=pow(angle,20.)*.28+pow(angle,70.)*.24;
    base=mix(base,vec3(1.0,.717,.412),clamp(halo,0.,.48)*(1.-smoothstep(.15,.52,elevation)));
    vec2 cloudUV=d.xz/(max(.045,d.y)+.20);
    cloudUV=mat2(.94,.34,-.34,.94)*cloudUV;
    cloudUV*=vec2(1.4,5.3);
    float clouds=.57*cloudNoise(cloudUV*2.)+.28*cloudNoise(cloudUV*4.3+21.4)+.15*cloudNoise(cloudUV*9.4-7.3);
    float wisps=smoothstep(.50,.74,clouds)*smoothstep(.035,.13,elevation)*(1.-smoothstep(.30,.62,elevation));
    vec3 lit=mix(vec3(.666,.564,.635),vec3(.99,.760,.575),.24+sunward*.68);
    base=mix(base,lit,wisps*(.30+sunward*.17));
    float disk=smoothstep(.999896,.999934,angle);
    base=mix(base,vec3(1.,.941,.746),disk);
    base=mix(vec3(.565,.487,.436),base,smoothstep(-.28,.014,d.y));
    gl_FragColor=vec4(base,1.);
   }`
 });
 const mesh=new T.Mesh(new T.SphereGeometry(2800,32,22),material);
 mesh.name='v2211_race_sunset_sky';mesh.renderOrder=-1000;mesh.frustumCulled=false;mesh.visible=false;
 return mesh;
}
function seamlessGround(T,tone){
 const material=new T.ShaderMaterial({
  name:'v2211_unbounded_matte_ground',fog:false,toneMapped:false,
  uniforms:{matte:{value:tone}},
  vertexShader:`varying vec2 vLand;
   #include <common>
   #include <logdepthbuf_pars_vertex>
   void main(){
    vLand=(modelMatrix*vec4(position,1.)).xz;
    gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
    #include <logdepthbuf_vertex>
   }`,
  fragmentShader:`uniform vec3 matte;varying vec2 vLand;
   #include <common>
   #include <logdepthbuf_pars_fragment>
   ${cloudCode}
   void main(){
    #include <logdepthbuf_fragment>
    float fade=1.-smoothstep(980.,2250.,length(vLand-vec2(0.,140.)));
    float tex=(cloudNoise(vLand*.008)+.4*cloudNoise(vLand*.026)-.70)*.12*fade;
    gl_FragColor=vec4(matte*(1.+tex),1.);
    #include <colorspace_fragment>
   }`
 });
 const mesh=new T.Mesh(new T.PlaneGeometry(42000,42000),material);
 mesh.name='v2211_seamless_neutral_presentation_ground';
 mesh.rotation.x=-Math.PI/2;mesh.position.set(0,-24,140);mesh.frustumCulled=false;
 return mesh;
}
// The old cutout mesh contains alternating real edge/top and bottom vertices.
// Build a tiny distance field from that real outline, without modifying it.
// The surrounding lawn eases to the campus' greens instead of a pale halo.
function boundaryPoints(p){
 const pairs=[];
 for(let i=0;i+1<(p?.count??0);i+=2){
  const x=p.getX(i),z=p.getZ(i);
  if(Math.abs(x-p.getX(i+1))>1e-4||Math.abs(z-p.getZ(i+1))>1e-4||p.getY(i)-p.getY(i+1)<.1)break;
  pairs.push([x,z]);
 }
 return pairs.length>=12?pairs:[];
}
function vergeField(T,ring){
 if(ring.length<12)return null;
 const padding=475, radius=345,size=128,ph=radius*radius,bytes=new Uint8Array(size*size);
 const lowX=Math.min(...ring.map(p=>p[0]))-padding, lowZ=Math.min(...ring.map(p=>p[1]))-padding;
 const highX=Math.max(...ring.map(p=>p[0]))+padding, highZ=Math.max(...ring.map(p=>p[1]))+padding;
 const w=highX-lowX,h=highZ-lowZ,sx=w/size,sz=h/size;
 const step=Math.ceil(ring.length/160),r=ring.filter((_,i)=>i%step===0);
 const dist2=new Float32Array(size*size).fill(ph);
 for(let k=0;k<r.length;k++){
  const [x,z]=r[k],[ex,ez]=r[(k+1)%r.length],dx=ex-x,dz=ez-z,den=1/Math.max(.001,dx*dx+dz*dz);
  const i0=Math.max(0,Math.floor((Math.min(x,ex)-radius-lowX)/sx)), i1=Math.min(size-1,Math.ceil((Math.max(x,ex)+radius-lowX)/sx));
  const j0=Math.max(0,Math.floor((Math.min(z,ez)-radius-lowZ)/sz)), j1=Math.min(size-1,Math.ceil((Math.max(z,ez)+radius-lowZ)/sz));
  for(let j=j0;j<=j1;j++){
   const b=lowZ+(j+.5)*sz-z;
   for(let i=i0,p=j*size+i0;i<=i1;i++,p++){
    const a=lowX+(i+.5)*sx-x,t=Math.min(1,Math.max(0,(a*dx+b*dz)*den));
    const u=a-t*dx,v=b-t*dz,d=u*u+v*v;if(d<dist2[p])dist2[p]=d;
   }
  }
 }
 for(let i=0;i<dist2.length;i++){
  const q=Math.max(0,Math.min(1,(Math.sqrt(dist2[i])-45)/300));
  bytes[i]=Math.round(255*(1-q*q*(3-2*q)));
 }
 const tex=new T.DataTexture(bytes,size,size,T.RedFormat,T.UnsignedByteType);
 tex.name='v2211_campus_verge_distance';tex.magFilter=tex.minFilter=T.LinearFilter;
 tex.generateMipmaps=false;tex.unpackAlignment=1;tex.needsUpdate=true;
 return {tex,bounds:new T.Vector4(lowX,lowZ,1/w,1/h)};
}
/**
 * Pass only the recovered colored context group to styleContext. The campus,
 * track, physical bounds, built assets, and orbit controls are not modified.
 */
export function createAtmosphereV2211(T,scene){
 const matte=new T.Color(MAP_TONE);
 const verge=new T.Color(MAP_VERGE);
 const direction=new T.Vector3(...SUN).normalize(),sky=sunsetSky(T,direction),ground=seamlessGround(T,matte);
 const fog=new T.FogExp2(MAP_HAZE,.00025);
 scene.background=matte;scene.fog=fog;
 scene.add(sky,ground);
 let wasRace=null,hemi=null,sun=null,campusEdge=[],perimeterField=null;
 const styled=new WeakSet();
 function styleContext(group){
  if(!group?.isObject3D)return false;
  group.updateWorldMatrix(true,true);
  const extent=new T.Box3().setFromObject(group);
  if(extent.isEmpty())return false;
  const w=extent.max.x-extent.min.x,h=extent.max.z-extent.min.z;
  if(w<80||h<80)return false;
  const border=new T.Vector4(extent.min.x,extent.min.z,extent.max.x,extent.max.z);
  const feather=Math.min(620,Math.max(80,Math.min(w,h)*.116));
  const blendColor={value:matte};
  if(!perimeterField)perimeterField=vergeField(T,campusEdge);
  let materials=0;
  group.traverse(obj=>{
   if(!obj.isMesh)return;
   for(const m of [].concat(obj.material??[])){
    if(!m?.isMaterial||styled.has(m))continue;
    styled.add(m);materials++;
    const nearCampus=perimeterField&&(/(?:^|_)context_plain$/.test(m.name)||obj.name==='v2211_context_plain');
    const prior=m.onBeforeCompile, key=m.customProgramCacheKey();
    m.onBeforeCompile=function(shader,renderer){
     prior.call(this,shader,renderer);
     shader.uniforms.outsideBounds={value:border};
     shader.uniforms.outsideFeather={value:feather};
     shader.uniforms.outsideMatte=blendColor;
     if(nearCampus){
      shader.uniforms.campusEdgeTint={value:verge};
      shader.uniforms.campusMask={value:perimeterField.tex};
      shader.uniforms.campusMaskCoords={value:perimeterField.bounds};
     }
     shader.vertexShader='varying vec2 mapOutsidePoint;\n'+shader.vertexShader.replace('#include <project_vertex>',`
      vec4 mapOutsideLocal=vec4(transformed,1.);
      #ifdef USE_INSTANCING
        mapOutsideLocal=instanceMatrix*mapOutsideLocal;
      #endif
      mapOutsidePoint=(modelMatrix*mapOutsideLocal).xz;
      #include <project_vertex>`);
     // Blend at the end, after material lighting and fog fades, using the renderer's
     // own linear -> sRGB transform to precisely match the featureless ground.
     const tintUniforms=nearCampus?'uniform vec3 campusEdgeTint;\nuniform sampler2D campusMask;\nuniform vec4 campusMaskCoords;\n':'';
     const tintLand=nearCampus?`
      vec2 fieldUV=(mapOutsidePoint-campusMaskCoords.xy)*campusMaskCoords.zw;
      float nearGround=texture2D(campusMask,fieldUV).r;
      float restShade=dot(gl_FragColor.rgb,vec3(.2126,.7152,.0722))-.67;
      vec3 seamTone=linearToOutputTexel(vec4(campusEdgeTint,1.)).rgb+vec3(restShade*.20);
      // This is an actual ground pigment, not a screen-space drop shadow.
      // Give the added tint the same accumulated haze as the surrounding field.
      #ifdef USE_FOG
        #ifdef FOG_EXP2
          float seamHaze=1.-exp(-fogDensity*fogDensity*vFogDepth*vFogDepth);
        #else
          float seamHaze=smoothstep(fogNear,fogFar,vFogDepth);
        #endif
        seamTone=mix(seamTone,fogColor,seamHaze);
      #endif
      vec3 quietField=mix(gl_FragColor.rgb,vec3(.57,.628,.583),.14);
      gl_FragColor.rgb=mix(quietField,seamTone,nearGround*.86);`:'';
     shader.fragmentShader='varying vec2 mapOutsidePoint;\nuniform vec4 outsideBounds;\nuniform float outsideFeather;\nuniform vec3 outsideMatte;\n'+tintUniforms+shader.fragmentShader.replace('#include <fog_fragment>',`
      #include <fog_fragment>
      ${tintLand}
      vec2 margin=min(mapOutsidePoint-outsideBounds.xy,outsideBounds.zw-mapOutsidePoint);
      float clear=smoothstep(0.,outsideFeather,min(margin.x,margin.y));
      gl_FragColor.rgb=mix(linearToOutputTexel(vec4(outsideMatte,1.)).rgb,gl_FragColor.rgb,clear);`);
    };
    m.customProgramCacheKey=()=>key+(nearCampus?'/v2211-verge-color':'/v2211-neutral-edge');
    m.needsUpdate=true;
   }
  });
  if(materials&&typeof document!=='undefined'){
   document.body.dataset.exteriorFeather='v2211';
   if(perimeterField)document.body.dataset.campusVergeBlend='v2211';
  }
  return !!materials;
 }
 function hideModelSlice(mesh){
  if(mesh?.name==='v22_campus_boundary_side_and_underside'){
   campusEdge=boundaryPoints(mesh.geometry?.attributes?.position);mesh.visible=false;return true;
  }
  return false;
 }
 function setLighting(a,b){hemi=a;sun=b;wasRace=null;}
 function apply(camera,phase,mode){
  const race=useSunset(phase,mode);
  if(race)sky.position.copy(camera.position);
  if(race===wasRace)return;
  wasRace=race;sky.visible=race;
  matte.set(race?RACE_GROUND:MAP_TONE);
  verge.set(race?RACE_VERGE:MAP_VERGE);
  fog.color.set(race?RACE_HAZE:MAP_HAZE);fog.density=race?.00031:.00025;
  if(hemi&&sun){
   hemi.color.set(race?0xffdac5:0xd9e7f0);hemi.groundColor.set(race?0x5b545a:0x555948);
   hemi.intensity=race?2.14:1.92;sun.color.set(race?0xffc193:0xffeee0);sun.intensity=race?3.12:2.63;
   if(race)sun.position.copy(direction).multiplyScalar(1050);else sun.position.set(490,570,-388);
  }
  if(typeof document!=='undefined'){
   document.body.dataset.atmosphere=race?'race-sunset':'map-neutral';
   document.body.dataset.mapBackdrop='seamless-v2211';
  }
 }
 async function warmup(compile){
  const visible=sky.visible;
  try{sky.visible=true;return await compile();}
  finally{sky.visible=visible;}
 }
 return {apply,warmup,styleContext,hideModelSlice,setLighting,sky,ground};
}
