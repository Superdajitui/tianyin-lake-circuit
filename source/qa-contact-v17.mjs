import fs from 'node:fs';import assert from 'node:assert/strict';
import {createDrive as newDrive} from '../drive.mjs';
import {createBodyCollision} from '../body-collision-v16.mjs';
const J=f=>JSON.parse(fs.readFileSync(new URL('../'+f,import.meta.url)));
const parts=J('assets/track-v14/car-footprint.json');
const body=createBodyCollision(J('assets/track-v16/fence-faces-v16.json'),parts);
const course=J('assets/track-v16/course-v16.json');
const H=Math.atan2(course.points[1][0]-course.points[0][0],course.points[1][2]-course.points[0][2]);
const [sx,sy,sz]=course.points[0];
function run(make,sign,degrees,fps,{held=false,reverse=false,real=body,route=course,origin=[sx,sz],heading=H}={}){
 const drive=make(route,{bodyWalls:real}),p=drive.state;
 if(reverse){drive.step(.25,{brake:.7});drive.step(.10,{brake:.7});}
 const a=degrees*Math.PI/180, tangential=[Math.sin(heading),Math.cos(heading)];
 let h=heading+sign*a+(reverse?Math.PI:0);
 const normal=[Math.cos(heading)*sign,-Math.sin(heading)*sign];
 const sample={x:origin[0],z:origin[1],heading:h,steer:0};
 const sweep=real.sweep(sample,{...sample,x:sample.x+normal[0]*12,z:sample.z+normal[1]*12});
 assert(sweep,'Setup must find a wall');
 assert(normal[0]*sweep.nx+normal[1]*sweep.nz>.45,'Contact normal must face into the local wall');
 Object.assign(p,{x:sweep.x-normal[0]*.20,z:sweep.z-normal[1]*.20,heading:h,speed:reverse?-8:26});
 assert(!real.touches({x:p.x,z:p.z,heading:h,steer:0}),'Initial envelope is clear');
 let contacts=0,firstLoss=null,afterFirst=null,minSpeed=Infinity,resume=0,overlap=0;
 const [px,pz]=[p.x,p.z];
 for(let i=0;i<fps*1.25;i++){
  const last=p.crash,start=Math.abs(p.speed);
  const steer=held?(sign>0?-1:1):i/fps>.32?(sign>0?.2:-.2):0;
  drive.step(1/fps,{steer,throttle:!reverse&&i/fps>.31?.25:0,brake:reverse?.32:0});
  if(last<.01&&p.crash>.05){contacts++;firstLoss??=start-Math.abs(p.speed);afterFirst??=Math.abs(p.speed);}
  if(real.touches({x:p.x,z:p.z,heading:p.heading,steer:p.steering}))overlap++;
  minSpeed=Math.min(minSpeed,Math.abs(p.speed));
  if(i===Math.floor(fps*.6))resume=(p.x-px)*tangential[0]+(p.z-pz)*tangential[1];
 }
 return {sign,degrees,fps,held,reverse,contacts,firstLoss,afterFirst,minSpeed,resume,advance:(p.x-px)*tangential[0]+(p.z-pz)*tangential[1],overlap};
}
for(const hz of [15,60,120]){
 for(const side of [-1,1]){
  const fixed=run(newDrive,side,12,hz);
  const steer=run(newDrive,side,17,hz,{held:true});
  const reverse=run(newDrive,side,12,hz,{reverse:true});
  console.log(JSON.stringify({hz,side,fixed,steer,reverse}));
  for(const r of [fixed,steer,reverse]) assert.equal(r.overlap,0,'Car must not remain inside the fence');
  assert(fixed.advance>12,'Car travels along the wall after a scrape');
  assert(fixed.minSpeed>18,'A light scrape should retain at least 69% of speed');
  assert(fixed.afterFirst>21&&fixed.firstLoss<5,'Initial speed loss at ~12 degrees is modest');
  assert(steer.advance>5,'Input held into the wall should not pin the car');
  assert(reverse.advance>1,'Reverse grazing should continue to translate');
 }
 const head=run(newDrive,1,87,hz);
 console.log(JSON.stringify({head}));
 assert(head.afterFirst<7,'Near head-on must shed speed, unlike a side scrape');
 assert.equal(head.overlap,0);
}
