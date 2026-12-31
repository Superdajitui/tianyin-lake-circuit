// Use the existing MeshStandardMaterial passes, including the lake's reflection.
// No replacement material or shader recompile on a change of season.
const header=`
uniform float swTime, swSnow, swWet, swCold, swBreeze, swAutumn;
uniform vec3 swCherry, swGold, swTree, swFir, swGrass, swSky;
varying vec3 swP;
varying float swK;
`;
const shade=`
  vec3 swN=inverseTransformDirection(normal,viewMatrix);
  float upward=smoothstep(.22,.91,swN.y);
  float hue=sin(dot(swP.xz,vec2(.18,.074))+.56*sin(swP.z*.238));
  float frost=0.;
  float damp=0.;
  if(swK>.5 && swK<1.5){
    frost=.88;
  }else if(swK>1.5 && swK<2.5){
    #ifdef SW_LAWN
      // A second rotated sample breaks up recurring tufts in the turf.
      vec2 shifted=mat2(.58,.43,-.43,.58)*vMapUv+vec2(.32,.67);
      float turfMix=.37+.14*sin(.24*swP.x+.071*swP.z);
      diffuseColor.rgb=mix(diffuseColor.rgb,texture2D(map,shifted).rgb*vColor.rgb,turfMix);
    #endif
    float luma=dot(diffuseColor.rgb,vec3(.213,.715,.072));
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(luma),.30)*swGrass*(1.+.064*hue);
    frost=.87;
  }else if(swK>2.5 && swK<6.5){
    vec3 tint=swK<3.5?swCherry:swK<4.5?swGold:swK<5.5?swTree:swFir;
    if(swK>4.5&&swK<5.5)tint=mix(tint,vec3(.397,.124,.072),swAutumn*(.38+.35*hue));
    #ifdef SW_GROVE
      float ao=vColor.r;
      // The GLB cutout supplies the leaf veins and transparencies.
      diffuseColor.rgb=tint*ao*texture2D(map,vMapUv).rgb*(1.37+.14*hue);
    #else
      float ao=clamp(.74+1.24*diffuseColor.g,.72,1.19);
      diffuseColor.rgb=tint*ao*(1.+.085*hue);
    #endif
    #ifdef SW_GROVE
      // Light transmitted through the crown softens the back of each shoot.
      totalEmissiveRadiance+=diffuseColor.rgb*(.085+.08*max(-swN.y,0.));
    #endif
    frost=.81;
  }else if(swK>6.5 && swK<7.5){
    totalEmissiveRadiance+=vec3(1.,.455,.126)*(.05+.93*swCold);
  }else if(swK>10.5){
    float facing=1.-abs(dot(swN,normalize(cameraPosition-swP)));
    roughnessFactor=clamp(roughnessFactor,.16,.35);
    metalnessFactor=.44;
    totalEmissiveRadiance+=swSky*(.015+.12*facing*facing);
  }else if(swK>7.5){
    float facing=1.-max(0.,dot(swN,normalize(cameraPosition-swP)));
    float puddle=.5+.27*hue+.23*sin(swP.x*1.14+sin(swP.z*.64));
    damp=swWet*upward*(.7+.3*puddle);
    diffuseColor.rgb*=1.-.42*damp;
    roughnessFactor=mix(roughnessFactor,.117+.073*(1.-puddle),damp);
    totalEmissiveRadiance+=swSky*(.034+.32*pow(clamp(facing,0.,1.),3.))*damp;
    frost=swK>9.5?.9:swK>8.5?.46:.135;
  }
  float dust=swSnow*upward*frost*(.934+.066*hue);
  diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.864,.921,.977),dust);
  roughnessFactor=mix(roughnessFactor,.86,dust);
`;

export function surfaceKind(n){
 if(n==='Campus_Blocks')return -1;
 if(n.startsWith('Mat_Roof_'))return 1;
 if(n.startsWith('Mat_Grass')||n==='CY_Boundary_Verge'||n==='CY_Square_Paving'||n.startsWith('CY_Paving30'))return 2;
 if(n.startsWith('Mat_Leaf_Sakura'))return 3;
 if(n.startsWith('Mat_Leaf_Ginkgo'))return 4;
 if(n.startsWith('Mat_Leaf_Deciduous'))return 5;
 if(n.startsWith('Mat_Leaf_Evergreen'))return 6;
 if(n.startsWith('Mat_Lamp_'))return 7;
 if(n.startsWith('Mat_Road_Plaza')||n.startsWith('Mat_Road_Sidewalk'))return 9;
 if(/^Mat_Road_(Curb|GardenEdge)/.test(n))return 10;
 return n.startsWith('Mat_Road_')?8:0;
}

export function bindClimate(campus,uniforms){
 const seen=new Set();
 campus.traverse(o=>{
   if(!o.isMesh)return;
   const m=o.material,k=m.name==='Mat_ArchitecturalGlass'||(m.name!=='Campus_Blocks'&&m.userData.bake==='Glaze')?11:surfaceKind(m.name),grove=o.isInstancedMesh&&k>=3&&k<=6;
   o.castShadow=grove||k===-1||k===1||(!k&&!/Terrain|Paving|Verge/.test(o.name));
   o.receiveShadow=true;
   if(!k||seen.has(m))return;
   seen.add(m);
   const old=m.onBeforeCompile,cache=m.customProgramCacheKey();
   const defines=grove?'#define SW_GROVE\n':k===2&&m.map&&m.vertexColors?'#define SW_LAWN\n':'';
   m.customProgramCacheKey=()=>cache+'-seasons-40-'+k+defines;
   m.onBeforeCompile=(shader,renderer)=>{
     old.call(m,shader,renderer);
     Object.assign(shader.uniforms,uniforms);
     shader.vertexShader=defines+header+(k<0?'attribute float campusKind;\n':'')+shader.vertexShader.replace(
       '#include <begin_vertex>',`#include <begin_vertex>
       swK=${k<0?'campusKind':k.toFixed(1)};
       vec4 localSite=vec4(transformed,1.);
       #ifdef USE_INSTANCING
         localSite=instanceMatrix*localSite;
       #endif
       #ifdef SW_GROVE
         float phase=dot(instanceMatrix[3].xz,vec2(.109,.164));
         float sway=swBreeze*smoothstep(2.35,8.35,position.y)*sin(swTime*1.17+phase+.3*position.y);
         transformed.x+=.065*sway;
         transformed.z+=.026*sway;
       #endif
       swP=(modelMatrix*localSite).xyz;`);
     // Batched flat masonry has no vertex normals. Its lighting normals
     // are reconstructed per fragment. Supply a safe direction for PCF bias.
     if(k===-1)shader.vertexShader=shader.vertexShader.replace(
       '#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nobjectNormal=vec3(0.,1.,0.);');
     if(grove)shader.vertexShader=shader.vertexShader.replace(
       '#include <beginnormal_vertex>',`#include <beginnormal_vertex>
         vec3 canopy=normalize((position-vec3(0.,4.9,0.))*vec3(1.,.64,1.));
         objectNormal=normalize(.37*objectNormal+.82*canopy);
       `);
     shader.fragmentShader=defines+header+shader.fragmentShader.replace(
       '#include <emissivemap_fragment>','#include <emissivemap_fragment>\n'+shade);
   };
 });
}

// The racing ribbon is unlit and shares its original texture and UVs with the
// grid markings. Keep the vehicle physics independent of the visual weather.
export function bindCircuit(street,uniforms){
 const road=street.getObjectByName('asphalt');
 if(!road)return;
 const m=road.material;
 m.name='Mat_Road_Circuit';
 m.onBeforeCompile=shader=>{
   Object.assign(shader.uniforms,uniforms);
   shader.fragmentShader='uniform float swWet,swSnow,swCold;uniform vec3 swSky;\n'+shader.fragmentShader.replace(
     '#include <opaque_fragment>',`
       float bank=smoothstep(.31,.495,abs(vMapUv.x-.5));
       outgoingLight*=1.-.43*swWet;
       outgoingLight+=swWet*swSky*(.047+.026*sin(36.*vMapUv.x));
       outgoingLight=mix(outgoingLight,vec3(.79,.86,.94),swSnow*(.06+.63*bank));
       #include <opaque_fragment>`);
 };
 m.needsUpdate=true;
}

