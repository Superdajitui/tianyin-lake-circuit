// Swept vehicle-centre collision using the inner edge of the Blender fence
// minus a safety margin for the car. Coordinates are [x,z] in world metres.
export function createFenceCollision(data){
 const rings=data?.rings;
 if(!Array.isArray(rings)||rings.length!==2)throw Error('Expected the inner and outer track rings');
 const cells=new Map(), SIZE=8;let count=0;
 const index=x=>Math.floor(x/SIZE);
 const key=(x,z)=>x+':'+z;
 const cross=(ax,az,bx,bz)=>ax*bz-az*bx;
 for(const points of rings){
  if(!Array.isArray(points)||points.length<3||points.length>13000||points.some(p=>!Array.isArray(p)||p.length!==2||p.some(a=>!Number.isFinite(a)||Math.abs(a)>10000)))throw Error('Invalid fence coordinates');
  for(let i=0;i<points.length;i++){
   const [x,z]=points[i], [bx,bz]=points[(i+1)%points.length];
   const dx=bx-x,dz=bz-z,len=Math.hypot(dx,dz);if(len<.001)continue;
   const edge={x,z,dx,dz,nx:dz/len,nz:-dx/len,len2:len*len};count++;
   for(let a=index(Math.min(x,bx));a<=index(Math.max(x,bx));a++)for(let b=index(Math.min(z,bz));b<=index(Math.max(z,bz));b++){
    const k=key(a,b);const list=cells.get(k);if(list)list.push(edge);else cells.set(k,[edge]);
   }
  }
 }
 const clip=(px,pz,x,z)=>{
  const dx=x-px,dz=z-pz,dist=Math.hypot(dx,dz);if(dist<1e-8)return null;
  let first=Infinity,hit=null;
  for(let a=index(Math.min(px,x));a<=index(Math.max(px,x));a++)for(let b=index(Math.min(pz,z));b<=index(Math.max(pz,z));b++){
   for(const e of cells.get(key(a,b))??[]){
    if(dx*e.nx+dz*e.nz<=1e-8)continue;
    const det=cross(dx,dz,e.dx,e.dz), rx=e.x-px,rz=e.z-pz;
    if(Math.abs(det)<1e-9)continue;
    const t=cross(rx,rz,e.dx,e.dz)/det,u=cross(rx,rz,dx,dz)/det;
    if(t>=-1e-7&&t<=1&&t<first&&u>=-1e-7&&u<=1+1e-7){first=t;hit=e;}
   }
  }
  if(!hit)return null;
  const ts=Math.max(0,first-.002/dist);
  return {x:px+dx*ts,z:pz+dz*ts,nx:hit.nx,nz:hit.nz};
 };
 return {clip,count};
}
export async function loadFenceCollision(){
 try{
  const r=await fetch(new URL('./assets/track-v13/fence-collision.json',import.meta.url));
  if(!r.ok)throw Error('Fence file unavailable');
  return createFenceCollision(await r.json());
 }catch(err){
  console.warn('Fence collision unavailable; using original road limit:',err.message);
  return null;
 }
}
