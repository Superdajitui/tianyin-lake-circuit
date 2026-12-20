import {World,Body,Vec3,Box} from './vendor/cannon-es-0.20.0.mjs';
import {SPEEDOMETER_MAX} from './drive-timing-v15.mjs?v=15';

// A small, high-downforce simulation model, not a quoted factory specification.
// Cannon solves the longitudinal rigid-body forces. The track solver handles
// yaw and sweeps the actual rendered footprint against the fence and kerbs.
const MASS=735, G=9.81, AIR=1.225, POWER=235000, CDA=1.14, CLA=2.65;
const maxReverse=4.6, muDrive=1.86, muBrake=1.51, rear=.60, rolling=.016;
const limit=(a,l,h)=>Math.min(h,Math.max(l,a));
export function longitudinalDrive(){
 const engine=new World({gravity:new Vec3(0,0,0),allowSleep:false});
 const car=new Body({mass:MASS,allowSleep:false,linearDamping:0,angularDamping:0,
  linearFactor:new Vec3(0,0,1),angularFactor:new Vec3(0,0,0)});
 car.addShape(new Box(new Vec3(.715,.30,1.085)));
 engine.addBody(car);
 const push=new Vec3(0,0,0),axle=new Vec3(0,0,0);
 const result={speed:0,travel:0};
 function step(h,v,{gas=0,brake=0,reverse=false,grade=0,lateral=0}={}){
  const speed=Math.abs(v), sign=Math.sign(v);
  const dynamicPressure=.5*AIR*speed*speed;
  const normal=MASS*G+CLA*dynamicPressure;
  const available=Math.sqrt(1-.82*Math.min(.96,Math.abs(lateral)/(24+speed*.08))**2);
  const resisting=speed>.006?rolling*MASS*G+CDA*dynamicPressure:0;
  const hill=speed>.12||gas>.025?-MASS*G*grade:0;
  let f=hill-sign*resisting;
  if(brake>.04){
   if(v>.035)f-=muBrake*normal*available*brake;
   else if(!gas&&reverse)f-=MASS*3.65*brake;
   else{result.speed=0;result.travel=0;return result;}
  }else if(gas>.01){
   const taper=1-.70*limit((speed-63)/(SPEEDOMETER_MAX-63),0,1);
   const motor=Math.min(REAR_GRIP(normal,available),POWER/Math.max(9,speed)*taper);
   f+=gas*motor;
  }
  car.position.setZero();car.velocity.set(0,0,v);
  push.set(0,0,f);car.applyForce(push,axle);
  engine.step(h);
  const k=car.velocity.z;
  // A slip controller holds a stopped braked car and avoids numerical
  // sign changes from rolling drag around zero speed.
  if(v>0&&k<0||v<0&&k>0){result.speed=0;result.travel=0;return result;}
  result.speed=limit(k,-maxReverse,SPEEDOMETER_MAX);
  result.travel=result.speed===k?car.position.z:result.speed*h;
  return result;
 }
 return {step};
}
const REAR_GRIP=(normal,available)=>rear*muDrive*normal*available;
