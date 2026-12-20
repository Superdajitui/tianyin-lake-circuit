import assert from 'node:assert/strict';
import {createGamepad,mergeDrivingInputs,standardGamepadInput} from '../gamepad-v19.mjs';
const make=(index=0, mapping='standard')=>({connected:true,index,mapping,axes:[0,0,0,0],buttons:Array.from({length:17},()=>({value:0,pressed:false}))});
const neutral={steer:0,throttle:0,brake:0};
let p=make(),q=make(1),list=[null,p],status=[];
const c=createGamepad({getPads:()=>list,onStatus:s=>status.push(s)});
assert.deepEqual(c.poll(false),neutral);assert.equal(status.at(-1),'connected');
p.buttons[7].value=1;
assert.deepEqual(c.poll(true),neutral);assert.equal(status.at(-1),'center');
p.buttons[7].value=0;
assert.deepEqual(c.poll(true),neutral);assert.equal(status.at(-1),'connected');
for(const sign of [-1,1])for(const amount of [.24,.5,.8,1]){
 p.axes[0]=sign*amount;
 p.buttons[7].value=amount;
 const next=c.poll(true);
 assert(Math.abs(next.steer-sign*amount)<1e-12&&Math.abs(next.throttle-amount)<1e-12&&next.brake===0);
}
p.axes[0]=.04;p.buttons[7].value=0;p.buttons[6].value=.50;
assert.deepEqual(c.poll(true),{steer:0,throttle:0,brake:.5});
p.buttons[14].value=1;assert.equal(c.poll(true).steer,-1);
p.buttons[14].value=0;p.buttons[15].value=1;assert.equal(c.poll(true).steer,1);
c.suspend();assert.deepEqual(c.poll(true),neutral);
p.buttons[15].value=0;p.buttons[6].value=0;
assert.deepEqual(c.poll(true),neutral);
q.buttons[7].value=1;list=[p,q];
assert.deepEqual(c.poll(true),neutral,'Switching pads waits for a neutral control');
q.buttons[7].value=0;assert.deepEqual(c.poll(true),neutral);
q.buttons[7].value=1;assert.equal(c.poll(true).throttle,1);
list=[p,null];assert.deepEqual(c.poll(true),neutral,'Unplugging returns zero in the same tick');
list=[make(2,'')];assert.deepEqual(c.poll(true),neutral);assert.equal(status.at(-1),'unmapped');
list=[];assert.deepEqual(c.poll(true),neutral);assert.equal(status.at(-1),'offline');
assert.equal(standardGamepadInput(null),null);
for(let n=-100;n<=100;n++){
 p.axes[0]=n/100;p.buttons[7].value=Math.abs(n)/100;p.buttons[6].value=0;
 const r=standardGamepadInput(p);
 assert.equal(r.steer,Math.abs(n)<=8?0:n/100);
 assert.equal(r.throttle,Math.abs(n)<=2?0:Math.abs(n)/100);
}
assert.deepEqual(mergeDrivingInputs({steer:.5,throttle:0,brake:.4},{steer:-1,throttle:1,brake:0},{steering:true,pedals:true}),{steer:.5,throttle:0,brake:.4});
console.log('Standard axes, triggers, activation, dpad, neutral and conflict/connection checks passed.');
