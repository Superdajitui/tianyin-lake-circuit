// Fixed, metre-scale instance data. Each object lives directly in the campus scene.
// The camera only participates in projection and in orienting drops and snow.
const vertexShader=`
  attribute vec4 landing;  // world X,Y,Z at touchdown and launch elevation
  attribute vec4 motion;   // initial phase, scale, variation, retained in race mode
  uniform float clockTime, strength, racing;
  varying vec2 local;
  varying float fade, tint;
  mat2 spin(float a){
    float s=sin(a),c=cos(a);
    return mat2(c,s,-s,c);
  }
  void main(){
    local=position.xy;
    float scale=motion.y, seed=motion.z;
    float span=max(.1,landing.w-landing.y);
    #if RAIN == 1
      float speed=14.+8.*seed;
    #elif SNOW == 1
      float speed=.82+1.17*seed;
    #else
      float speed=.59+.72*seed;
    #endif
    float age=fract(motion.x+clockTime*speed/span);
    float remaining=1.-age;
    float height=span*remaining;
    vec3 centre=landing.xyz;
    centre.y+=height;
    float phase=seed*31.4+clockTime*(.75+.63*scale);
    vec3 offset;
    tint=seed;
    #if RAIN == 1
      vec3 slope=vec3(-.158-.036*seed,1.,.055);
      centre.xz+=height*slope.xz;
      vec3 side=cross(normalize(cameraPosition-centre),slope);
      side/=max(.001,length(side));
      offset=slope*local.y*(.39+.53*scale)+side*local.x*(.014+.019*scale);
    #elif SNOW == 1
      vec2 wind=vec2(-.104*height,.036*height);
      wind+=vec2(sin(phase),cos(phase*.63))*(.32+scale*.64)*smoothstep(0.,3.,height);
      centre.xz+=wind;
      // Camera-facing flakes have a fixed radius in metres, including on zoom.
      offset=vec3(local*(.037+.112*scale*scale),0.)*mat3(viewMatrix);
    #else
      centre.xz+=vec2(-1.55,.49)*remaining;
      centre.xz+=vec2(sin(phase),cos(phase*.82))*(.31+.6*seed)*sin(3.14159*age);
      offset=vec3(local.x*.69,local.y,.13*local.y);
      offset.yz=spin(phase*1.14)*offset.yz;
      offset.xy=spin(phase*.47)*offset.xy;
      offset.xz=spin(phase*.73+landing.x)*offset.xz;
      #if LEAF == 1
        offset*=.092+scale*.131;
      #else
        offset*=.061+scale*.085;
      #endif
    #endif
    vec4 eye=modelViewMatrix*vec4(centre+offset,1.);
    gl_Position=projectionMatrix*eye;
    fade=strength*smoothstep(0.,.07,age)*smoothstep(.04,1.38,height)
      *(1.-smoothstep(295.,684.,-eye.z))*mix(1.,motion.w,racing);
  }`;
const fragmentShader=`
  varying vec2 local;
  varying float fade,tint;
  void main(){
    float alpha=fade;
    vec3 colour;
    #if RAIN == 1
      alpha*=.59*(1.-local.x*local.x)*(1.-local.y*local.y);
      colour=vec3(.68,.81,.93);
    #elif SNOW == 1
      alpha*=(1.-smoothstep(.24,1.,length(local)))*(.72+.26*tint);
      colour=vec3(.95,.98,1.);
    #elif LEAF == 1
      float edge=abs(local.x)+.68*local.y*local.y+.27*abs(local.y);
      alpha*=1.-smoothstep(.83,1.,edge);
      colour=mix(vec3(.54,.093,.026),vec3(1.,.61,.064),tint);
      colour+=.115*(1.-smoothstep(0.,.06,abs(local.x)));
    #else
      float edge=length(local*vec2(1.02-.25*local.y,1.02));
      edge+=.23*smoothstep(.53,.9,local.y)*(1.-smoothstep(.0,.31,abs(local.x)));
      alpha*=1.-smoothstep(.81,1.,edge);
      colour=mix(vec3(.98,.48,.55),vec3(1.,.87,.85),.5+.5*local.y);
    #endif
    if(alpha<.003)discard;
    gl_FragColor=vec4(colour,alpha);
    #include <colorspace_fragment>
  }`;

export function createWeatherField(T,scene,campus,mobile,clockTime){
 campus.updateWorldMatrix(true,true);
 // The bounds are computed after the glTF world transform and before tree LOD.
 // The sky dome, lake reflection camera and racing props are outside this subtree.
 const box=new T.Box3().setFromObject(campus);
 if(box.isEmpty()||!Number.isFinite(box.max.y))throw Error('校园空间范围无效');
 const {min,max}=box, top=max.y+9, ground=campus.userData.heightAt;
 let seed=380137;
 function random(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
 const kinds=['Rain','Snow','Petals','Leaves'];
 const materials=kinds.map((name,k)=>new T.ShaderMaterial({
   name:'Weather_'+name,vertexShader,fragmentShader,side:T.DoubleSide,
   depthTest:true,depthWrite:false,transparent:true,toneMapped:false,forceSinglePass:true,
   defines:{RAIN:+(k===0),SNOW:+(k===1),LEAF:+(k===3)},
   uniforms:{clockTime,strength:{value:0},racing:{value:0}}
 }));
 const batches=[],quad=new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3);
 const index=new T.Uint16BufferAttribute([0,1,2,0,2,3],1);
 function streams(sites,params){
   return [new T.InstancedBufferAttribute(new Float32Array(sites),4),
     new T.InstancedBufferAttribute(new Float32Array(params),4)];
 }
 function add(k,attributes,bounds){
   const [sites,params]=attributes;
   if(!sites.count)return;
   const g=new T.InstancedBufferGeometry();
   g.setAttribute('position',quad);g.setIndex(index);
   g.setAttribute('landing',sites);g.setAttribute('motion',params);
   g.boundingBox=bounds;g.boundingSphere=bounds.getBoundingSphere(new T.Sphere());
   const mesh=new T.Mesh(g,materials[k]);
   mesh.name=kinds[k];mesh.visible=false;
   mesh.matrixAutoUpdate=false;
   scene.add(mesh);
   batches.push({k,mesh,n:sites.count});
 }
 // The same fixed cells are shared by snow and rain. No camera recentering,
 // particle teleportation on an orbit, or per-frame allocation of seed buffers.
 const cell=360,margin=Math.max(14,.2*(top-min.y)+1);
 for(let z=min.z+margin;z<max.z-margin;z+=cell)for(let x=min.x+margin;x<max.x-margin;x+=cell){
   const endX=Math.min(x+cell,max.x-margin),endZ=Math.min(z+cell,max.z-margin);
   const count=Math.round((endX-x)*(endZ-z)*(mobile?.049:.096));
   const sites=[],params=[];
   for(let i=0;i<count;i++){
     const px=x+random()*(endX-x),pz=z+random()*(endZ-z),y=ground(px,pz);
     if(y< -3.55||!Number.isFinite(y))continue; // unmodelled skirt outside the map
     sites.push(px,y,pz,top);
     params.push(random(),random(),random(),1);
   }
   const bounds=new T.Box3(new T.Vector3(x-margin,min.y-1,z-margin),new T.Vector3(endX+margin,top+1,endZ+margin));
   const data=streams(sites,params);
   add(0,data,bounds);add(1,data,bounds);
 }
 // Blossom and leaf trajectories start in real crown clusters. The two LODs
 // share a source matrix, so sample the original class only, once at load.
 const matrix=new T.Matrix4(),point=new T.Vector3();
 const clusters=[[],[]];
 campus.traverse(obj=>{
   if(!obj.isInstancedMesh||obj.name.endsWith('_Far'))return;
   const species=obj.material.name;
   if(!/^Mat_Leaf_(Sakura|Ginkgo|Deciduous)$/.test(species))return;
   const keep=obj.parent.userData.raceInstances;
   for(let i=0;i<obj.count;i++){
     obj.getMatrixAt(i,matrix);
     matrix.premultiply(obj.matrixWorld);
     const n=mobile?7:13;
     for(let j=0;j<n;j++){
       const theta=random()*Math.PI*2,r=1.68+random()*1.5;
       point.set(r*Math.cos(theta),4.6+random()*2.88,r*Math.sin(theta)).applyMatrix4(matrix);
       const px=point.x+1.55,pz=point.z-.49,y=ground(px,pz);
       if(y< -3.55||point.y<y+1.6||px<min.x+4||pz<min.z+4||px>max.x-4||pz>max.z-4)continue;
       const entry=[px,y,pz,point.y,random(),random(),random(),Number(i<keep)];
       if(species==='Mat_Leaf_Sakura')clusters[0].push(entry);
       if(j<n*.56)clusters[1].push(entry);
     }
   }
 });
 clusters.forEach((entries,i)=>{
   const sites=[],params=[];
   // A density change must thin every grove, not remove a whole street.
   for(let j=entries.length-1;j>=0;j--){
     const n=Math.floor(random()*(j+1)),r=entries[n];entries[n]=entries[j];
     sites.push(r[0],r[1],r[2],r[3]);params.push(r[4],r[5],r[6],r[7]);
   }
   add(2+i,streams(sites,params),box.clone().expandByScalar(2));
 });
 return function update(c,density,driving){
   materials[0].uniforms.strength.value=c.wet;
   materials[1].uniforms.strength.value=c.snow;
   materials[2].uniforms.strength.value=c.pink*(1-.85*c.wet);
   materials[3].uniforms.strength.value=c.amber*(1-.85*c.wet);
   for(let i=0;i<materials.length;i++)materials[i].uniforms.racing.value=driving?1:0;
   for(let i=0;i<batches.length;i++){
     const {k,mesh,n}=batches[i];
     const count=Math.floor(n*density*(k===1?.72:1));
     mesh.geometry.instanceCount=count;
     mesh.visible=count>0&&materials[k].uniforms.strength.value>.003;
   }
 };
}
