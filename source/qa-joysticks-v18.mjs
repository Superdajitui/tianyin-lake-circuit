import assert from 'node:assert/strict';
import {linearAxis,driveInput} from '../joysticks-v18.mjs';
let samples=0;
for(const radius of [19,26.5,39,45.5,50,70.5])for(let n=-125;n<=125;n++){
 const value=linearAxis(radius*n/100,radius), target=Math.max(-1,Math.min(1,n/100));
 assert(Math.abs(value-target)<=1e-12);
 assert.equal(driveInput(value,.5).steer,value);
 assert.equal(driveInput(-.5,value).throttle,Math.max(0,value));
 assert.equal(driveInput(-.5,value).brake,Math.max(0,-value));
 samples++;
}
assert.deepEqual(driveInput(.3,-.7,a=>a==='right'||a==='gas'),{steer:1,throttle:1,brake:0});
assert.deepEqual(driveInput(.3,-.7,a=>a==='right'||a==='left'),{steer:0,throttle:0,brake:.7});
assert.equal(linearAxis(1,0),0);
console.log('Verified '+samples+' linear samples, axis separation and keyboard priority.');
