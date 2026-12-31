// V33's flat, opaque finishes share a shader. Sort their triangles into local
// batches once so the GPU can discard whole blocks behind the camera.
export function batchCampus(T,campus) {
 const tiles=new Map(), inputs=[];
 const bases=new Map(),plantTiles=[];
 let biggest=0,sourceCount=1;
 function bucket(x,z,solar){
   const key=(Math.floor(x/132)+64)*512+Math.floor(z/132)*2+solar;
   if(!tiles.has(key))tiles.set(key,{solar,n:0,w:0});
   return tiles.get(key);
 }
 for(const mesh of campus.children.slice()){
   const g=mesh.geometry,m=mesh.material;
   if(!mesh.isMesh||m.map||!m.flatShading||!g.index||m.transparent)continue;
   // Pack even the roadside plants into local tiles. A triangle only needs
   // one original vertex ID because the race mask contains complete plants.
   const plant=/^(?:CY_(Bay|Clinic|GateBank)_)?(bark|linden|fern|frond|olive|chalk|trunk|leaf|stalk|cypress|hedge|sprouts|cherry|pine|willow|lime)$/.test(mesh.name);
   const base=plant?sourceCount:0;
   if(plant){bases.set(mesh.name,base);sourceCount+=g.attributes.position.count;}
   const solar=Number(mesh.name.endsWith('_solar32'));
   // A single byte survives merging. With this tag walls, roofs, grass and
   // regional foliage can share a draw call without accepting the same snow.
   const name=m.name;
   const kind=mesh.userData.glazing?11:name.startsWith('Mat_Roof_')?1:name.startsWith('Mat_Grass')?2:
     name.startsWith('Mat_Leaf_Sakura')?3:name.startsWith('Mat_Leaf_Ginkgo')?4:
     name.startsWith('Mat_Leaf_Deciduous')?5:name.startsWith('Mat_Leaf_Evergreen')?6:
     name.startsWith('Mat_Lamp_')?7:name.startsWith('Mat_Road_')?8:0;
   const pos=g.attributes.position.array,idx=g.index.array;
   biggest=Math.max(biggest,pos.length/3);
   const where=new Uint16Array(idx.length/3);
   const local=[],ids=new Map();
   for(let i=0;i<idx.length;i+=3){
     const a=idx[i]*3,b=idx[i+1]*3,c=idx[i+2]*3;
     const x=(pos[a]+pos[b]+pos[c])/3,z=(pos[a+2]+pos[b+2]+pos[c+2])/3;
     const cell=bucket(x,z,solar);
     if(!ids.has(cell)){ids.set(cell,local.length);local.push(cell);}
     where[i/3]=ids.get(cell);cell.n+=3;
   }
   inputs.push({mesh,pos,idx,where,local,base,kind});
 }
 // Indexed vertices are reused within each tile. RGB bytes hold linear
 // colours, without a normal buffer for the flat-shaded architectural meshes.
 const owner=new Int32Array(biggest),mapped=new Uint32Array(biggest);
 let next=0;
 for(const {mesh,pos,idx,where,local,base,kind} of inputs){
   const color=mesh.material.color;
   const r=Math.round(color.r*255),g=Math.round(color.g*255),b=Math.round(color.b*255);
   for(const cell of local){
     if(!cell.xyz){
       cell.kind=new Uint8Array(cell.n);cell.xyz=new Float32Array(cell.n*3);cell.rgb=new Uint8Array(cell.n*3);
       cell.ix=cell.n<65536?new Uint16Array(cell.n):new Uint32Array(cell.n);
       cell.count=0;
     }
     if(base&&!cell.original)cell.original=new Uint32Array(cell.n/3);
     cell.tag=++next;
   }
   for(let i=0;i<idx.length;i++){
     const cell=local[where[~~(i/3)]],j=idx[i];
     if(owner[j]!==cell.tag){
       const u=cell.count++,p=3*u,a=j*3;
       owner[j]=cell.tag;mapped[j]=u;
       cell.xyz[p]=pos[a];cell.xyz[p+1]=pos[a+1];cell.xyz[p+2]=pos[a+2];
       cell.kind[u]=kind;cell.rgb[p]=r;cell.rgb[p+1]=g;cell.rgb[p+2]=b;
     }
     if(base&&i%3===0)cell.original[cell.w/3]=base+j;
     cell.ix[cell.w++]=mapped[j];
   }
   campus.remove(mesh);mesh.geometry.dispose();mesh.material.dispose();
 }
 const mats=[.85,.29].map((roughness,i)=>new T.MeshStandardMaterial({
   flatShading:true,vertexColors:true,side:T.DoubleSide,roughness,metalness:i?.31:0
 }));
 for(const [id,cell] of tiles){
   const g=new T.BufferGeometry(),n=3*cell.count;
   g.setAttribute('position',new T.BufferAttribute(cell.xyz.subarray(0,n),3));
   g.setAttribute('campusKind',new T.BufferAttribute(cell.kind.subarray(0,cell.count),1));
   g.setAttribute('color',new T.BufferAttribute(cell.rgb.subarray(0,n),3,true));
   g.setIndex(new T.BufferAttribute(cell.ix,1));
   g.computeBoundingSphere();
   const mesh=new T.Mesh(g,mats[cell.solar]);
   mesh.name='Block_'+id;mesh.material.name='Campus_Blocks';
   if(cell.original)plantTiles.push({geo:g,original:cell.original});
   campus.add(mesh);
 }
 campus.updateMatrixWorld(true);
 for(const obj of campus.children)if(obj.isMesh)obj.matrixAutoUpdate=false;
 // Partition faces once. A mode change then only adjusts the draw count.
 let masks;
 return (race,ranges)=>{
   if(!masks&&race){
     masks=[];
     const exclude=new Uint8Array(sourceCount);
     for(const [name,spans] of Object.entries(ranges)){
       const base=bases.get(name);
       if(!base)throw Error('找不到沿线植被 '+name);
       for(const [a,b] of spans)exclude.fill(1,base+a,base+b);
     }
     // Move hidden triangles to the end once. Avoid two large temporary
     // JavaScript arrays for the thousands of trees around the rest of campus.
     for(const {geo,original} of plantTiles){
       const index=geo.index.array;
       let end=original.length;
       for(let i=end-1;i>=0;i--){
         if(!exclude[original[i]])continue;
         end--;
         for(let k=0;k<3;k++){
           const a=i*3+k,b=end*3+k,t=index[a];
           index[a]=index[b];index[b]=t;
         }
       }
       if(end<original.length){
         geo.index.needsUpdate=true;
         masks.push({geo,count:end*3});
       }
     }
     plantTiles.length=0;bases.clear();
   }
   for(const {geo,count} of masks||[])geo.setDrawRange(0,race?count:geo.index.count);
 };
}

// Camera-centred sky. Writing at the far plane permits early depth rejection
// behind buildings. There is no panorama download or per-frame cloud animation.
export function skyDome(T) {
 const dome=new T.Mesh(new T.SphereGeometry(1,40,24),new T.ShaderMaterial({
   side:T.BackSide,depthWrite:false,toneMapped:false,fog:false,
   uniforms:{skyHigh:{value:new T.Vector3()},skyLow:{value:new T.Vector3()},skyHaze:{value:new T.Color()},sunDir:{value:new T.Vector3()},
     skyLight:{value:new T.Vector3()},cloudCover:{value:0},sunVisibility:{value:1}},
   vertexShader:`varying vec3 dir;
    void main(){
      dir=position;
      vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);
      gl_Position=p.xyww;
    }`,
   fragmentShader:`varying vec3 dir;
    uniform vec3 skyHigh,skyLow,sunDir,skyLight,skyHaze;
    uniform float cloudCover,sunVisibility;
    float hash(vec2 p){
      vec3 q=fract(p.xyx*vec3(.1031,.103,.0973));
      q+=dot(q,q.yzx+33.33);
      return fract((q.x+q.y)*q.z);
    }
    float noise(vec2 p){
      vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
      return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
                 mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
    }
    float clouds(vec2 p){
      mat2 turn=mat2(1.71,1.21,-1.21,1.71);
      float f=0.,a=.51;
      for(int i=0;i<6;i++){f+=a*noise(p);p=turn*p;a*=.5;}
      return f;
    }
    void main(){
      vec3 d=normalize(dir);float h=d.y;
      vec3 sky=mix(skyLow,skyHigh,pow(smoothstep(-.045,.69,h),.39));
      float s=max(0.,dot(d,sunDir));
      sky+=skyLight*sunVisibility*(.21*pow(s,9.)+.47*pow(s,135.)+.74*smoothstep(.99973,.99991,s));
      if(h>0.){
        vec2 p=d.xz*vec2(1.21,1.84)/(.086+h)+vec2(1.25,8.41);
        float n=clouds(p);
        vec3 white=mix(vec3(.81,.868,.917),vec3(1.,.99,.961),smoothstep(.51,.72,n));
        white=mix(white,skyLow*(.81+.22*n),cloudCover);
        sky=mix(sky,white,smoothstep(.53-.36*cloudCover,.76-.28*cloudCover,n)*smoothstep(.0,.14,h)*.91);
      }else{
        sky=mix(sky,skyHaze,smoothstep(.00,.32,-h));
      }
      sky=mix(sky,skyHaze,(.40+.49*cloudCover)*(1.-smoothstep(.0,.24,abs(h))));
      gl_FragColor=vec4(sky,1.);
    }`
 }));
 dome.name='JiangningSky';dome.frustumCulled=false;dome.renderOrder=1000;
 return dome;
}
