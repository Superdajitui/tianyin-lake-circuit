// Screen-space filtered open wire, including the single-sample mobile renderer.
// Only the wire sheets are translucent. Concrete, posts and collision are untouched.
const screens=new Set(['Chain-link galvanized fencing','v13_lite_fence_top_v13']);
const installed=new WeakSet();
export function installMeshFence(T,root){
 let count=0;
 root.traverse(o=>{
  if(!o.isMesh)return;
  for(const m of [].concat(o.material||[])){
   if((!screens.has(m?.name)&&!/^(?:v16_turn_fence_open|v17_court_fence_open)(?:[_.-].*)?$/.test(m?.name??''))||installed.has(m))continue;
   installed.add(m);count++;m.color?.setRGB(.105,.145,.151);
   if('roughness'in m)m.roughness=.77;if('metalness'in m)m.metalness=.08;
   m.side=T.DoubleSide;m.forceSinglePass=true;m.transparent=true;m.depthWrite=false;m.alphaTest=0;m.alphaToCoverage=false;
   const prior=m.onBeforeCompile,key=m.customProgramCacheKey();
   m.onBeforeCompile=function(sh,renderer){
    prior.call(this,sh,renderer);
    sh.vertexShader='varying vec3 vTrackFencePos;\n'+sh.vertexShader.replace('#include <project_vertex>',`
vTrackFencePos=(modelMatrix*vec4(transformed,1.0)).xyz;
#include <project_vertex>`);
    sh.fragmentShader=`varying vec3 vTrackFencePos;
// Exact box average of a tiled strip; stable when one pixel spans several wires.
float wireIntegral(float q){return floor(q)*.092+clamp(fract(q)-.454,0.,.092);}
float wireCoverage(float q,float span){
 float w=clamp(span,.012,4.);
 return max(0.,wireIntegral(q+.5*w)-wireIntegral(q-.5*w))/w;
}\n`+sh.fragmentShader.replace('#include <alphatest_fragment>',`
vec3 dx=dFdx(vTrackFencePos),dy=dFdy(vTrackFencePos);
vec3 panel=cross(dx,dy);vec2 axis=vec2(-panel.z,panel.x);
vec2 aa=abs(axis);
// Choose a *fixed* axis per facet; never differentiate derivative-derived normals.
// This avoids world-coordinate phase jitter and undefined nested derivatives.
if(aa.x>2.4142*aa.y)axis=vec2(1.,0.);
else if(aa.y>2.4142*aa.x)axis=vec2(0.,1.);
else axis=vec2(.707107,axis.x*axis.y<0.?-.707107:.707107);
float advance=dot(axis,vTrackFencePos.xz),ax=dot(axis,dx.xz),ay=dot(axis,dy.xz);
vec2 q=vec2(advance+vTrackFencePos.y,advance-vTrackFencePos.y)/.32;
vec2 span=(abs(vec2(ax+dx.y,ax-dx.y))+abs(vec2(ay+dy.y,ay-dy.y)))/.32;
float a=wireCoverage(q.x,span.x),b=wireCoverage(q.y,span.y);
float farBlend=smoothstep(.35,1.55,max(span.x,span.y));
float openWire=mix(.66*(a+b-a*b),.038,farBlend);
diffuseColor.a*=openWire;
if(diffuseColor.a<.006)discard;
#include <alphatest_fragment>`);
   };
   m.customProgramCacheKey=()=>key+'/wire-filtered-v2211';m.needsUpdate=true;
  }
 });
 return count;
}
