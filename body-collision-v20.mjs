import {downloadJSON} from './boot-transport-v20.mjs?v=20';
// X/Z contact test: deform just the front-wheel steering angle, then sweep the
// exported body and each tyre shape against the fence. No circular car buffer.
const cross=(x,z,u,v)=>x*v-z*u;
const turn=a=>Math.atan2(Math.sin(a),Math.cos(a));
const TILE=7, RADIUS=1.32;
const idx=a=>Math.floor(a/TILE), key=(x,z)=>x+':'+z;
export function createBodyCollision({rings},{parts}){
 if(!Array.isArray(rings)||rings.length<2||rings.length>20||parts?.length!==5)throw Error('Wrong track or vehicle outline');
 const walls=new Map();
 for(const ring of rings){
  if(ring.length<3||ring.length>18000||ring.some(p=>p.length!==2||p.some(x=>!Number.isFinite(x)||Math.abs(x)>1e4)))throw Error('Invalid barrier points');
  for(let i=0;i<ring.length;i++){
   const [x,z]=ring[i],[bx,bz]=ring[(i+1)%ring.length],dx=bx-x,dz=bz-z,len=Math.hypot(dx,dz);if(len<.001)continue;
   const edge={x,z,dx,dz,nx:dz/len,nz:-dx/len};
   for(let u=idx(Math.min(x,bx));u<=idx(Math.max(x,bx));u++)for(let v=idx(Math.min(z,bz));v<=idx(Math.max(z,bz));v++){
    const k=key(u,v),list=walls.get(k);if(list)list.push(edge);else walls.set(k,[edge]);
   }
  }
 }
 const templates=parts.map(p=>{
  if(p.origin.length!==2||p.corners.length<3||p.corners.length>64||[...p.origin,...p.corners.flat()].some(x=>!Number.isFinite(x)||Math.abs(x)>2))throw Error('Invalid vehicle outline');
  return {ox:p.origin[0],oz:p.origin[1],steer:p.steer,poly:p.corners};
 });
 function findNearby(a,b,m=RADIUS){
  const selected=new Set();
  for(let u=idx(Math.min(a.x,b.x)-m);u<=idx(Math.max(a.x,b.x)+m);u++)for(let v=idx(Math.min(a.z,b.z)-m);v<=idx(Math.max(a.z,b.z)+m);v++){
   for(const edge of walls.get(key(u,v))??[])selected.add(edge);
  }
  return selected;
 }
 // Express a fence segment in the local body coordinate system of each convex
 // piece and clip it to the piece's half-planes, including contacts at vertices.
 function intersects(piece,x,z,dx,dz){
  let a=0,b=1;const P=piece.poly;
  for(let i=0;i<P.length;i++){
   const A=P[i],B=P[(i+1)%P.length], vx=B[0]-A[0],vz=B[1]-A[1];
   const h=cross(vx,vz,x-A[0],z-A[1]), d=cross(vx,vz,dx,dz);
   if(Math.abs(d)<1e-10){if(h<0)return false;continue;}
   const q=-h/d;
   if(d>0)a=Math.max(a,q);else b=Math.min(b,q);
   if(a>b)return false;
  }
  return true;
 }
 function contact(p,near){
  const cs=Math.cos(p.heading),sn=Math.sin(p.heading),twist=-p.steer*.39;
  const ws=Math.cos(twist),wn=Math.sin(twist);
  for(const w of near){
   const qx=w.x-p.x,qz=w.z-p.z;
   const a=qx*cs-qz*sn,b=qx*sn+qz*cs,u=w.dx*cs-w.dz*sn,v=w.dx*sn+w.dz*cs;
   // Only inspect pieces if the short fence could reach the footprint.
   if(Math.min(a,a+u)>RADIUS||Math.max(a,a+u)<-RADIUS||Math.min(b,b+v)>RADIUS||Math.max(b,b+v)<-RADIUS)continue;
   for(const piece of templates){
    let x=a-piece.ox,z=b-piece.oz,dx=u,dz=v;
    if(piece.steer){[x,z]=[x*ws-z*wn,x*wn+z*ws];[dx,dz]=[dx*ws-dz*wn,dx*wn+dz*ws];}
    if(intersects(piece,x,z,dx,dz))return w;
   }
  }
  return null;
 }
 function sweep(a,b){
  const near=findNearby(a,b);if(!near.size)return null;
  const dx=b.x-a.x,dz=b.z-a.z,yaw=turn(b.heading-a.heading),steer=b.steer-a.steer;
  const pace=Math.hypot(dx,dz)+RADIUS*Math.abs(yaw)+.12*Math.abs(steer);
  if(pace<1e-8)return null;
  const split=Math.min(28,Math.max(1,Math.ceil(pace/.035)));
  const pose=t=>({x:a.x+t*dx,z:a.z+t*dz,heading:turn(a.heading+t*yaw),steer:a.steer+t*steer});
  for(let i=1;i<=split;i++){
   let hi=i/split,lo=(i-1)/split;
   let edge=contact(pose(hi),near);
   if(!edge)continue;
   for(let j=0;j<9;j++){
    const m=(lo+hi)*.5,touch=contact(pose(m),near);
    if(touch){edge=touch;hi=m;}else lo=m;
   }
   const safe=pose(Math.max(0,lo-.0006/pace));
   return {...safe,nx:edge.nx,nz:edge.nz,fraction:lo};
  }
  return null;
 }
 return {sweep,touches:p=>!!contact(p,findNearby(p,p)),rings};
}
async function get(name){
 const path=name==='car-footprint.json'?'track-v14/car-footprint.json':'track-v16/fence-faces-v16.json';
 return downloadJSON(new URL('./assets/'+path,import.meta.url));
}
export async function loadBodyCollision(){
 try{return createBodyCollision(...await Promise.all([get('fence-faces.json'),get('car-footprint.json')]));}
 catch(err){console.warn('Vehicle outline or fence unavailable:',err.message);return null;}
}
