// Exercise the published loop with the production solver and car footprint.
// This controller exists only in the tests. No teleporting between checkpoints.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {layout} from '../../layout-njit.mjs';
import {createDrive} from '../../drive.mjs';
import {createBodyCollision} from '../../body-collision-v214.mjs';
const json=name=>JSON.parse(readFileSync(new URL('../../'+name,import.meta.url),'utf8'));
const {rows,rings,elevation,track,station}=layout(json('course-njit.json'));
const walls=createBodyCollision({rings},json('assets/track-v14/car-footprint.json'));
const at=i=>rows[(i+rows.length)%rows.length];
for(const [i,r] of rows.entries()){
 assert(Math.abs(elevation(r.x,r.z)-r.y)<1e-5);
 const pose={x:r.x,z:r.z,heading:Math.atan2(r.dx,r.dz),steer:0};
 assert(!walls.touches(pose),'Blocked centre at '+i);
 for(const s of [-1,1]){
   const [x,,z]=r.at(s*(r.w+1));
   const hit=walls.sweep(pose,{...pose,x,z});
   assert(hit&&s*(hit.nx*r.nx+hit.nz*r.nz)>.86,'Wall winding or seam at '+i);
 }
}

const width=rows.map(r=>2*r.w);
assert(Math.min(...width)>11&&Math.max(...width)<14);
let maxTurn=0,minRadius=Infinity;
for(const ring of rings){
 const n=ring.length;
 for(let i=0;i<n;i++){
   const [x,z]=ring[i],[a,b]=ring[(i+n-1)%n],[c,d]=ring[(i+1)%n];
   const u=Math.hypot(x-a,z-b),v=Math.hypot(c-x,d-z);
   const angle=Math.acos(Math.min(1,((x-a)*(c-x)+(z-b)*(d-z))/(u*v)));
   maxTurn=Math.max(maxTurn,angle);
   minRadius=Math.min(minRadius,(u+v)/(2*angle));
 }
}
console.log('Width',Math.min(...width),Math.max(...width),'max panel turn',(maxTurn*180/Math.PI).toFixed(2),'min radius',minRadius.toFixed(2));
assert(maxTurn<Math.PI/60&&minRadius>9);
for(const r of rows){
 const next=at(station(r.s)+1);
 for(const fraction of [-.75,-.5,0,.5,.75]){
   const pose=p=>{
     const [x,,z]=p.at(p.w*fraction);
     return {x,z,heading:Math.atan2(-p.nz,p.nx),steer:0};
   };
   assert(!walls.touches(pose(r))&&!walls.sweep(pose(r),pose(next)),'Unexpected hit across '+r.s);
 }
}
console.log('Continuous sweeps',rows.length*5,'wall probes',rows.length*2);
function lap(offset){
 const drive=createDrive(track,{bodyWalls:walls,elevation});
 const car=drive.state;
 let error=0,reached=0;
 for(let frame=0;frame<60*500&&!car.completed;frame++){
   const i=car.segment, start=at(i).s;
   // Steer from rest into one of three distinct lines. Use distance rather
   // than sample indices because tight corners have much shorter panels.
   let limit=32;
   for(let k=0;k<65;k+=3){
     const a=at(station(start+k-3)),b=at(station(start+k+3));
     const run=(b.s-a.s+track.length)%track.length;
     const curvature=Math.abs(a.nx*b.nz-a.nz*b.nx)/run;
     const cap=Math.sqrt(11/Math.max(curvature,.001));
     limit=Math.min(limit,Math.sqrt(cap*cap+14*Math.max(0,k-6)));
   }
   const goal=at(station(start+Math.max(5,car.speed*.45)));
   const [gx,,gz]=goal.at(offset*Math.min(1,car.distance/55));
   const dx=gx-car.x,dz=gz-car.z;
   const diff=car.heading-Math.atan2(dx,dz);
   const steer=Math.atan(3.36*Math.sin(diff)/Math.hypot(dx,dz))*(1+.018*car.speed)/.55;
   const change=(limit-car.speed)*.39;
   drive.step(1/60,{steer,throttle:Math.max(0,change),brake:Math.max(0,-change)});
   assert(!car.crash,'Impact at '+car.segment+' on '+offset+' m line');
   const r=at(car.segment);
   const lateral=(car.x-r.x)*r.nx+(car.z-r.z)*r.nz;
   if(car.distance>60){
     error=Math.max(error,Math.abs(lateral-offset));
     if(Math.abs(lateral-offset)<.55)reached++;
   }
 }
 assert.equal(car.completed,1);
 assert.equal(car.sectors.last.length,3);
 assert(car.sectors.last.every(s=>s.seconds>0));
 assert(reached>60*100&&error<1.1);
 console.log('Lap OK',track.length.toFixed(2),'m, offset',offset,'m, maximum error',error.toFixed(2),'m, sectors',car.sectors.last.map(s=>s.seconds.toFixed(3)),car.last.toFixed(3));
}
for(const offset of [0,3.15,-3.15])lap(offset);
