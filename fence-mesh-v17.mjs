// Change just the upper wire screen. Its posts, concrete wall and armco are
// separate physical objects and deliberately stay solid; collision is untouched.
const SCREENS=new Set(['Chain-link galvanized fencing','v13_lite_fence_top_v13']);
export function installMeshFence(T,root){
 let count=0;const used=new WeakSet();
 root.traverse(o=>{
  if(!o.isMesh)return;
  for(const m of [].concat(o.material||[])){
   if((!SCREENS.has(m?.name)&&!/^(?:v16_turn_fence_open|v17_court_fence_open)(?:[_.-].*)?$/.test(m?.name??''))||used.has(m))continue;
   used.add(m);count++;
   m.color?.setRGB(.105,.145,.151);
   if('roughness'in m)m.roughness=.77;
   if('metalness'in m)m.metalness=.08;
   m.side=T.DoubleSide;m.transparent=false;m.alphaTest=.45;m.alphaToCoverage=true;
   const prior=m.onBeforeCompile,key=m.customProgramCacheKey();
   m.onBeforeCompile=function(sh,renderer){
    prior.call(this,sh,renderer);
    sh.vertexShader='varying vec3 vTrackFencePos;\n'+sh.vertexShader.replace('#include <project_vertex>',`
vTrackFencePos=(modelMatrix*vec4(transformed,1.0)).xyz;
#include <project_vertex>`);
    sh.fragmentShader=`varying vec3 vTrackFencePos;
float wireMask(float q){
 float d=abs(fract(q)-.5);
 float aa=clamp(.52*fwidth(q),.004,.080);
 return 1.-smoothstep(.041-aa,.041+aa,d);
}
`+sh.fragmentShader.replace('#include <alphatest_fragment>',`
vec3 barrierSurfaceNormal=normalize(cross(dFdx(vTrackFencePos),dFdy(vTrackFencePos)));
vec2 fenceAxis=normalize(vec2(-barrierSurfaceNormal.z,barrierSurfaceNormal.x)+vec2(.00001,.00002));
float fenceAcross=dot(fenceAxis,vTrackFencePos.xz);
vec2 diamond=vec2(fenceAcross+vTrackFencePos.y,fenceAcross-vTrackFencePos.y)/.32;
float meshFade=1.-smoothstep(.27,.59,max(fwidth(diamond.x),fwidth(diamond.y)));
diffuseColor.a*=meshFade*max(wireMask(diamond.x),wireMask(diamond.y));
#include <alphatest_fragment>`);
   };
   m.customProgramCacheKey=()=>key+'/diamond-fence-v17';
   m.needsUpdate=true;
  }
 });
 return count;
}
