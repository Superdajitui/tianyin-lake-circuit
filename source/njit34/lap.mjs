// Exercise the published loop with the production solver and car footprint.
// This controller exists only in the tests. No teleporting between checkpoints.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {layout} from '../../layout-njit.mjs';
import {createDrive} from '../../drive.mjs';
import {createBodyCollision} from '../../body-collision-v214.mjs';
const json=name=>JSON.parse(readFileSync(new URL('../../'+name,import.meta.url),'utf8'));
const {rows,rings,elevation,track}=layout(json('course-njit.json'));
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
const drive=createDrive(track,{bodyWalls:walls,elevation});
const car=drive.state;
let error=0;
for(let frame=0;frame<60*500&&!car.completed;frame++){
 const i=car.segment;
 // Look ahead to slow down for the tight bends.
 let limit=31;
 for(let k=0;k<44;k+=2){
   const a=at(i+k-2),b=at(i+k+2);
   const curvature=Math.abs(a.nx*b.nz-a.nz*b.nx)/5.28;
   const cap=Math.sqrt(11/Math.max(curvature,.001));
   limit=Math.min(limit,Math.sqrt(cap*cap+14*Math.max(0,k-4)*1.32));
 }
 const goal=at(i+Math.max(3,Math.round(car.speed*.34)));
 const dx=goal.x-car.x,dz=goal.z-car.z;
 const diff=car.heading-Math.atan2(dx,dz);
 const steer=Math.atan(3.36*Math.sin(diff)/Math.hypot(dx,dz))*(1+.018*car.speed)/.55;
 const change=(limit-car.speed)*.39;
 drive.step(1/60,{steer,throttle:Math.max(0,change),brake:Math.max(0,-change)});
 assert(!car.crash,'Impact at '+car.segment);
 const r=at(car.segment);
 error=Math.max(error,Math.abs((car.x-r.x)*r.nx+(car.z-r.z)*r.nz));
}
assert.equal(car.completed,1);
assert.equal(car.sectors.last.length,3);
assert(car.sectors.last.every(s=>s.seconds>0));
console.log('Lap OK',track.length.toFixed(2),'m,',rows.length*2,'wall probes, maximum lateral error',error.toFixed(2),'m');
console.log('Sectors',car.sectors.last.map(s=>s.seconds.toFixed(3)),'lap',car.last.toFixed(3));
drive.reset();
assert.equal(car.completed,0);
assert.equal(car.speed,0);
