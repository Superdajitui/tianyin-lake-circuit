import assert from 'node:assert/strict';
import {longitudinalDrive as earlier} from '../vehicle-physics-v15.mjs';
import {longitudinalDrive as later} from '../vehicle-physics-v19.mjs';

function stop(factory,kmh,h,{brake=1,grade=0,lateral=0}={}){
 const car=factory();let v=kmh/3.6,seconds=0,metres=0;
 while(v>1e-6&&seconds<180){
  const r=car.step(h,v,{gas:0,brake,grade,lateral});
  assert(Number.isFinite(r.speed)&&Number.isFinite(r.travel));
  assert(r.speed>=0&&r.speed<v);
  metres+=r.travel;seconds+=h;v=r.speed;
 }
 assert.equal(v,0);
 return {seconds:+seconds.toFixed(4),metres:+metres.toFixed(4)};
}
const data=[];
for(const fps of [120,240])for(const speed of [100,160,200])for(const test of [{},{brake:.5},{grade:-.045},{lateral:14}]){
 const before=stop(earlier,speed,1/fps,test),after=stop(later,speed,1/fps,test);
 assert(after.seconds<before.seconds&&after.metres<before.metres);
 data.push({fps,speed,...test,before,after,reduction:+(100*(1-after.metres/before.metres)).toFixed(1)});
}
const tight=stop(later,100,1/120,{lateral:18}),straight=stop(later,100,1/120);
assert(tight.metres>straight.metres,'Combined lateral and longitudinal grip stays bounded');
for(const v of [0,4,12,29,50,63]){
 const one=earlier(),two=later();
 for(const gas of [0,.25,.5,1])assert.deepEqual(one.step(1/120,v,{gas}),two.step(1/120,v,{gas}),'Acceleration remains unchanged');
}
const sim=later();
const speed=22,frames=1/120;
const d=sim.step(frames,speed,{brake:0}).speed;
const soft=[.02,.25,.5,.75,1].map(brake=>d-sim.step(frames,speed,{brake}).speed);
assert(soft.every((brake,i)=>Math.abs(brake/soft.at(-1)-[.02,.25,.5,.75,1][i])<1e-10),'Brake pedal proportional');
assert.equal(sim.step(frames,0,{brake:1}).speed,0,'Full brake must not reverse before the existing hold condition');
assert(sim.step(frames,0,{brake:1,reverse:true}).speed<0,'Existing slow reverse continues to work');
console.log(JSON.stringify(data,null,2));
