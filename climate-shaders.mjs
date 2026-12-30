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
    float grass=1.;
    #ifdef SW_TERRAIN
      // The original terrain includes roads, the lake, running tracks and grass.
      grass=smoothstep(.014,.068,diffuseColor.g-diffuseColor.b)
           *smoothstep(-.006,.042,diffuseColor.g-diffuseColor.r)
           *smoothstep(-1.53,-1.12,swP.y);
    #endif
    diffuseColor.rgb*=mix(vec3(1.),swGrass,grass);
    frost=grass*.87;
  }else if(swK>2.5 && swK<6.5){
    vec3 tint=swK<3.5?swCherry:swK<4.5?swGold:swK<5.5?swTree:swFir;
    if(swK>4.5&&swK<5.5)tint=mix(tint,vec3(.49,.117,.057),swAutumn*(.38+.35*hue));
    #ifdef SW_GROVE
      float ao=vColor.r;
      diffuseColor.rgb=tint*ao*(1.+.083*hue);
    #else
      float ao=clamp(.74+1.24*diffuseColor.g,.72,1.19);
      diffuseColor.rgb=tint*ao*(1.+.085*hue);
    #endif
    frost=.81;
  }else if(swK>6.5 && swK<7.5){
    totalEmissiveRadiance+=vec3(1.,.455,.126)*(.05+.93*swCold);
  }else if(swK>7.5){
    float facing=1.-max(0.,dot(swN,normalize(cameraPosition-swP)));
    float puddle=.5+.27*hue+.23*sin(swP.x*1.14+sin(swP.z*.64));
    damp=swWet*upward*(.7+.3*puddle);
    diffuseColor.rgb*=1.-.42*damp;
    roughnessFactor=mix(roughnessFactor,.117+.073*(1.-puddle),damp);
    totalEmissiveRadiance+=swSky*(.034+.32*pow(clamp(facing,0.,1.),3.))*damp;
    frost=swK>9.5?.9:swK>8.5?.46:.135;
    #ifdef SW_PAVEMENT
      float seam=min(mod(swP.x+1.2*mod(floor(swP.z/1.2),2.),2.4),mod(swP.z,1.2));
      diffuseColor.rgb*=1.-.18*(1.-smoothstep(.005,.021,seam))*(1.-smoothstep(24.,118.,length(cameraPosition-swP)));
    #endif
    #ifdef SW_ASPHALT
      float grit=fract(52.982*fract(dot(floor(swP.xz*63.),vec2(.06711,.005837))));
      diffuseColor.rgb*=1.+(grit-.5)*.15*(1.-smoothstep(6.,42.,length(cameraPosition-swP)));
    #endif
  }
  float dust=swSnow*upward*frost*(.934+.066*hue);
  diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.864,.921,.977),dust);
  roughnessFactor=mix(roughnessFactor,.86,dust);
`;

function kind(n){
 if(n==='Campus_Blocks')return -1;
 if(n.startsWith('Mat_Roof_'))return 1;
 if(n.startsWith('Mat_Grass')||n==='CY_Boundary_Verge'||n==='CY_Square_Paving'||n.startsWith('CY_Paving30'))return 2;
 if(n.startsWith('Mat_Leaf_Sakura'))return 3;
 if(n.startsWith('Mat_Leaf_Ginkgo'))return 4;
 if(n.startsWith('Mat_Leaf_Deciduous'))return 5;
 if(n.startsWith('Mat_Leaf_Evergreen'))return 6;
 if(n.startsWith('Mat_Lamp_'))return 7;
 if(n.startsWith('Mat_Road_Sidewalk'))return 9;
 if(/^Mat_Road_(Curb|GardenEdge)/.test(n))return 10;
 return n.startsWith('Mat_Road_')?8:0;
}

export function bindClimate(campus,uniforms){
 const seen=new Set();
 campus.traverse(o=>{
   if(!o.isMesh)return;
   const m=o.material,k=kind(m.name),grove=o.isInstancedMesh;
   o.castShadow=grove||k===-1||(!k&&!/Terrain|Paving|Verge/.test(o.name));
   o.receiveShadow=true;
   if(!k||seen.has(m))return;
   seen.add(m);
   if(m.name==='Mat_Road_Marking'){
     m.polygonOffset=true;m.polygonOffsetFactor=-1;m.polygonOffsetUnits=-2;
   }
   const old=m.onBeforeCompile,cache=m.customProgramCacheKey();
   const defines=(grove?'#define SW_GROVE\n':'')+(k===2&&m.map?'#define SW_TERRAIN\n':'')+
     (k===9?'#define SW_PAVEMENT\n':'')+(m.name.includes('Road_Asphalt')?'#define SW_ASPHALT\n':'');
   m.customProgramCacheKey=()=>cache+'-seasons-37-'+k+defines;
   m.onBeforeCompile=(shader,renderer)=>{
     old.call(m,shader,renderer);
     Object.assign(shader.uniforms,uniforms);
     shader.vertexShader=header+(k<0?'attribute float campusKind;\n':'')+shader.vertexShader.replace(
       '#include <begin_vertex>',`#include <begin_vertex>
       swK=${k<0?'campusKind':k.toFixed(1)};
       vec4 localSite=vec4(transformed,1.);
       #ifdef USE_INSTANCING
         localSite=instanceMatrix*localSite;
         float phase=dot(instanceMatrix[3].xz,vec2(.109,.164));
         float sway=swBreeze*smoothstep(2.35,8.35,position.y)*sin(swTime*1.17+phase+.3*position.y);
         transformed.x+=.065*sway;
         transformed.z+=.026*sway;
       #endif
       swP=(modelMatrix*localSite).xyz;`);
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

