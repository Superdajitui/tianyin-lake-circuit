export function makeHeightOffset({origin,step,width,height,offsets}){
 if(!Array.isArray(origin)||origin.length!==2||origin.some(x=>!Number.isFinite(x))||
  !Number.isFinite(step)||step<.05||!Number.isInteger(width)||!Number.isInteger(height)||width<2||height<2||
  offsets?.length!==width*height||width*height>500000||offsets.some(v=>!Number.isFinite(v)||Math.abs(v)>120))throw Error('Invalid terrain height grid');
 return (x,z)=>{
  const r=(x-origin[0])/step,s=(z-origin[1])/step;
  if(r<0||s<0||r>width-1||s>height-1)return 0;
  const i=Math.min(width-2,Math.floor(r)),j=Math.min(height-2,Math.floor(s));
  const f=r-i,g=s-j,k=j*width+i,q=1-f;
  return (offsets[k]*q+offsets[k+1]*f)*(1-g)+(offsets[k+width]*q+offsets[k+width+1]*f)*g;
 };
}
export function subtractHeightGrids(current,previous){
 const a=current?.grid,b=previous?.grid;
 if(!a||!b||a.step!==b.step||a.width!==b.width||a.height!==b.height||a.origin.some((x,i)=>x!==b.origin[i]))throw Error('Terrain grids do not align');
 const grid={...a,offsets:a.offsets.map((x,i)=>x-b.offsets[i])};
 const fn=makeHeightOffset(grid);fn.grid=grid;return fn;
}
export async function loadTerrainHeight(file='track-v14/terrain-v14.json'){
 try{
  const response=await fetch(new URL('./assets/'+file,import.meta.url));
  if(!response.ok)throw Error('Terrain file unavailable');
  const grid=await response.json();const elevation=makeHeightOffset(grid);elevation.grid=grid;return elevation;
 }catch(err){console.warn('Terrain base elevation unavailable:',err.message);return null;}
}

// Lift once during stage loading. Mutate the existing Float32 position storage,
// including interleaved glTF buffers, to avoid a GPU texture fetch for millions
// of vertices on every mobile frame. Baked V14 objects skip this pass.
export function makeTerrainRenderer(T,elevation){
 if(!elevation?.grid)return async()=>{};
 const {origin,step,width,height,offsets}=elevation.grid;
 const [ox,oz]=origin, invStep=1/step,maxX=ox+step*(width-1),maxZ=oz+step*(height-1);
 const bound=new T.Box3(),inv=new T.Matrix4(),physical=new T.Matrix4(),anchor=new T.Vector3(),seen=new WeakSet();
 return async root=>{
  root.updateMatrixWorld(true);const jobs=[],seenGeometry=new WeakSet();
  root.traverseVisible(o=>{
   if(!o.isMesh||!o.geometry?.attributes?.position||seen.has(o))return;
   if(o.isInstancedMesh){jobs.push(o);seen.add(o);return;}
   if(seenGeometry.has(o.geometry.attributes.position))o.geometry=o.geometry.clone();
   seenGeometry.add(o.geometry.attributes.position);jobs.push(o);seen.add(o);
  });
  let budget=performance.now();
  for(const o of jobs){
   if(o.isInstancedMesh){
    const m=o.matrixWorld;inv.copy(m).invert();const v=inv.elements;
    for(let k=0;k<o.count;k++){
     o.getMatrixAt(k,physical);
     const e=physical.elements;anchor.set(e[12],e[13],e[14]).applyMatrix4(m);
     const h=elevation(anchor.x,anchor.z);
     if(Math.abs(h)>.00001){e[12]+=h*v[4];e[13]+=h*v[5];e[14]+=h*v[6];o.setMatrixAt(k,physical);}
    }
    o.instanceMatrix.needsUpdate=true;o.computeBoundingSphere();continue;
   }
   const g=o.geometry,p=g.attributes.position;
   if(!g.boundingBox)g.computeBoundingBox();
   bound.copy(g.boundingBox).applyMatrix4(o.matrixWorld);
   if(bound.min.x>maxX||bound.max.x<ox||bound.min.z>maxZ||bound.max.z<oz)continue;
   const e=o.matrixWorld.elements;
   inv.copy(o.matrixWorld).invert();const i=inv.elements;
   const dx=i[4],dy=i[5],dz=i[6];
   const storage=p.isInterleavedBufferAttribute?p.data.array:p.array;
   if(!(storage instanceof Float32Array))continue;
   const stride=p.isInterleavedBufferAttribute?p.data.stride:p.itemSize, start=p.isInterleavedBufferAttribute?p.offset:0;
   for(let j=0,k=start;j<p.count;j++,k+=stride){
    const a=storage[k],b=storage[k+1],c=storage[k+2];
    const r=((e[0]*a+e[4]*b+e[8]*c+e[12])-ox)*invStep;
    const s=((e[2]*a+e[6]*b+e[10]*c+e[14])-oz)*invStep;
    if(r<0||s<0||r>width-1||s>height-1)continue;
    const x=Math.min(width-2,Math.floor(r)),z=Math.min(height-2,Math.floor(s));
    const lx=r-x,lz=s-z,n=z*width+x,u=1-lx;
    const h=(offsets[n]*u+offsets[n+1]*lx)*(1-lz)+(offsets[n+width]*u+offsets[n+width+1]*lx)*lz;
    storage[k]=a+dx*h;storage[k+1]=b+dy*h;storage[k+2]=c+dz*h;
   }
   p.needsUpdate=true;
   // Use reliable culling from the warped data for the meshes we moved.
   g.computeBoundingBox();g.computeBoundingSphere();
   if(performance.now()-budget>18){
    await new Promise(resolve=>setTimeout(resolve,0));budget=performance.now();
   }
  }
 };
}
