import {longitudinalDrive} from './vehicle-physics-v15.mjs?v=15';
import {createSectorTiming} from './sector-timing-v14.mjs?v=14';
// Campus kart, metres and seconds. No external runtime. Forward=(sin h,0,cos h).
// Controls: [0..1] throttle/brake, [-1..1] steer (positive turns RIGHT).
// speed is signed m/s; elapsed is current lap seconds; best=null until first lap.
export function createDrive(track,{fences=null,bodyWalls=null,sectorRecords=[],onSectorRecords=()=>{},elevation=null}={}) {
  if (!track || !Array.isArray(track.points)) throw new TypeError('Expected track.points');
  const P=[], seg=[], widths=Number(track.halfWidth);
  const half=Number.isFinite(widths)&&widths>0 ? widths : 4.5;
  const bound=Math.max(half*.4,half-.82); // stop kart envelope at the barrier
  for (const v of track.points) {
    if (!v || ![v[0],v[1],v[2]].every(Number.isFinite)) throw new TypeError('Nonfinite XYZ');
    if (!P.length || Math.hypot(v[0]-P.at(-1)[0],v[2]-P.at(-1)[2])>.001) P.push(v);
  }
  if(P.length>1 && Math.hypot(P[0][0]-P.at(-1)[0],P[0][2]-P.at(-1)[2])<.001) P.pop();
  if(P.length<3) throw new RangeError('At least three noncoincident vertices');
  let length=0;
  for(let i=0;i<P.length;i++){
    const a=P[i],b=P[(i+1)%P.length],dx=b[0]-a[0],dz=b[2]-a[2],len=Math.hypot(dx,dz);
    seg.push({x:a[0],z:a[2],y:a[1],dy:b[1]-a[1],ux:dx/len,uz:dz/len,len,start:length});
    length+=len;
  }
  const indices=track.sectors?.slice(1,3)??[];
  const marks=indices.length===2&&indices[0]>0&&indices[1]>indices[0]&&indices[1]<P.length&&P.length===track.points.length?indices.map(i=>seg[i].start):[length/3,length*2/3];
  const sectorTiming=createSectorTiming(length,marks,sectorRecords,onSectorRecords);
  const height=(x,z,fallback)=>fallback+(elevation?.(x,z)??0);
  const roadGrade=(x,z,heading)=>{
    if(!elevation)return 0;
    const dx=Math.sin(heading)*1.08,dz=Math.cos(heading)*1.08;
    return (elevation(x+dx,z+dz)-elevation(x-dx,z-dz))/2.16;
  };
  const clamp=(x,l,h)=>Math.min(h,Math.max(l,x));
  const num=(x)=>Number.isFinite(+x)?+x:0;
  const angle=x=>Math.atan2(Math.sin(x),Math.cos(x));
  const powertrain=longitudinalDrive();
  const state={}; let ix,s,wheel,stopDelay,started,wallTimer,lateralAccel,contactSteer;
  const n=seg.length, wrap=i=>(i+n)%n;
  function reset() {
    const a=seg[0]; ix=0;s=0;sectorTiming.reset();wheel=0;stopDelay=0;started=false;wallTimer=0;lateralAccel=0;contactSteer=0;
    Object.assign(state,{x:a.x,y:height(a.x,a.z,a.y),z:a.z,heading:Math.atan2(a.ux,a.uz),speed:0,lap:1,elapsed:0,best:null,last:null,crash:0,progress:0,distance:0,trackLength:length,segment:0,steering:0,grade:roadGrade(a.x,a.z,Math.atan2(a.ux,a.uz)),onKerb:false,session:0,completed:0,sectors:sectorTiming.state});
    return state;
  }
  function project(x,z) {
    // Stay in the current branch of a compound hairpin. Search by metres, not
    // sample count, so a finely sampled loop costs no more continuity in corners.
    const reach=Math.min(length*.4,Math.max(2.3*half,5));
    let best=Infinity, out;
    function test(i) {
      const a=seg[i];
      const u=clamp((x-a.x)*a.ux+(z-a.z)*a.uz,0,a.len);
      const px=a.x+a.ux*u,pz=a.z+a.uz*u;
      const ds=delta(a.start+u,s);
      const d2=(x-px)**2+(z-pz)**2;
      const rank=d2+0.00001*ds*ds;
      if(rank<best){best=rank;out={i,px,pz,py:a.y+a.dy*(u/a.len),arc:(a.start+u)%length,d:Math.sqrt(d2)};}
    }
    test(ix);
    let next=ix,walk=Math.max(0,seg[ix].start+seg[ix].len-s);
    if(walk>length*.5)walk=0;
    for(let j=1;j<n&&walk<=reach;j++){next=wrap(next+1);test(next);walk+=seg[next].len;}
    next=ix;walk=Math.max(0,s-seg[ix].start);
    if(walk>length*.5)walk=0;
    for(let j=1;j<n&&walk<=reach;j++){next=wrap(next-1);test(next);walk+=seg[next].len;}
    return out;
  }
  function delta(a,b){const d=a-b;return d>length/2?d-length:d<-length/2?d+length:d;}
  function tick(h,input) {
    const gas=clamp(num(input.throttle),0,1),br=clamp(num(input.brake),0,1);
    const requested=clamp(num(input.steer),-1,1);
    wheel+=(requested-wheel)*(1-Math.exp(-10*h));state.steering=wheel;
    let v=state.speed, av=Math.abs(v);
    if(gas>.04||av>.10)started=true;
    const timeBefore=state.session;
    if(started)state.session+=h;
    state.crash=Math.max(0,state.crash-h*2.0);
    wallTimer=Math.max(0,wallTimer-h);
    // Hold brake after coming to a full stop to engage slow reverse.
    if(br>.04&&!gas&&v<=.035)stopDelay+=h;else stopDelay=0;
    const powered=powertrain.step(h,v,{gas,brake:br,reverse:stopDelay>.28,grade:state.grade,lateral:lateralAccel});
    v=powered.speed;
    av=Math.abs(v);
    const maxSteer=.55/(1+.018*av), yawDemand=v/1.68*Math.tan(wheel*maxSteer);
    // Lateral grip limits the actual turning radius at speed. Braking straight
    // before the tight entry is faster than asking the tyres to brake and turn.
    const lateral=24.0*(1-.27*br*br);
    const yaw=Math.sign(yawDemand)*Math.min(Math.abs(yawDemand),2.1,lateral/Math.max(2,av));
    lateralAccel=Math.abs(yaw*v);
    const oldPose={x:state.x,z:state.z,heading:state.heading,steer:contactSteer};
    state.heading=angle(state.heading-yaw*h);
    const edgeGrip=state.onKerb?Math.exp(-.22*h):1;
    v*=edgeGrip;
    let fx=Math.sin(state.heading),fz=Math.cos(state.heading);
    let x=state.x+fx*powered.travel*edgeGrip,z=state.z+fz*powered.travel*edgeGrip;
    let out=project(x,z);
    const advanced={x,z,heading:state.heading,steer:wheel};
    let hit=bodyWalls?bodyWalls.sweep(oldPose,advanced):fences?.clip(state.x,state.z,x,z);
    if(!fences&&!bodyWalls&&out.d>bound){
      const nx=(x-out.px)/out.d,nz=(z-out.pz)/out.d;
      hit={x:out.px+nx*bound,z:out.pz+nz*bound,nx,nz};
    }
    if(hit&&bodyWalls){
      // Move to the first clear swept pose, then use the unspent motion
      // tangentially. A little separation prevents the next wheel rotation
      // from repeatedly starting in contact at the same fence seam.
      const {nx,nz}=hit;
      const sign=Math.sign(powered.travel)||Math.sign(v)||1;
      const into=clamp(sign*(fx*nx+fz*nz),0,1);
      const normalSpeed=Math.abs(v)*into;
      const tangentSpeed=Math.abs(v)*Math.sqrt(Math.max(0,1-into*into));
      let pose={x:hit.x,z:hit.z,heading:hit.heading,steer:hit.steer};
      const clearPose=(from,to)=>bodyWalls.sweep(from,to)??to;
      pose=clearPose(pose,{...pose,x:pose.x-nx*.007,z:pose.z-nz*.007});
      const along=1-clamp(hit.fraction,0,1);
      let dx=fx*powered.travel*edgeGrip*along,dz=fz*powered.travel*edgeGrip*along;
      let normal=Math.max(0,dx*nx+dz*nz);
      dx-=normal*nx;dz-=normal*nz;
      // At a panel junction account for both normals, without passing through
      // the second wall or throwing away a valid tangential translation.
      for(let pass=0;pass<2&&Math.hypot(dx,dz)>1e-5;pass++){
        const end={...pose,x:pose.x+dx,z:pose.z+dz}, next=bodyWalls.sweep(pose,end);
        if(!next){pose=end;break;}
        const remaining=1-clamp(next.fraction,0,1);
        dx*=remaining;dz*=remaining;
        normal=Math.max(0,dx*next.nx+dz*next.nz);
        dx-=normal*next.nx;dz-=normal*next.nz;
        pose={x:next.x,z:next.z,heading:next.heading,steer:next.steer};
      }
      if(into>1e-4){
        // Loss scales with the component into the wall; continued side rub
        // adds only time-based drag, even if each 120 Hz substep touches.
        if(wallTimer<=0&&normalSpeed>.55){
          v=sign*tangentSpeed*(1-.045-.06*into);
          state.crash=clamp(normalSpeed/8,.13,1);wallTimer=.16;
        }else if(into>.72&&normalSpeed>.55){
          v=sign*tangentSpeed;
        }
        v*=Math.exp(-h*(.30+1.45*into*into));
      }
      // Rotate toward the direction of travel along the wall, without forcing
      // a locked wheel input back toward the fence on every substep.
      const tx=fx-sign*into*nx,tz=fz-sign*into*nz;
      const path=Math.hypot(tx,tz);
      const heading=into>1e-4&&path>.28
        ?angle(pose.heading+angle(Math.atan2(tx,tz)-pose.heading)*(1-Math.exp(-h*10)))
        :pose.heading;
      pose=clearPose(pose,{...pose,heading,steer:wheel});
      ({x,z}=pose);state.heading=pose.heading;contactSteer=pose.steer;out=project(x,z);
    }else{
      if(hit){
        const {nx,nz}=hit;
        const remX=x-hit.x,remZ=z-hit.z;x=hit.x;z=hit.z;
        if(fences){
          const normal=remX*nx+remZ*nz;
          const tx=x+remX-normal*nx,tz=z+remZ-normal*nz;
          const next=fences.clip(x,z,tx,tz);x=next?.x??tx;z=next?.z??tz;
        }
        out=project(x,z);
        const dot=fx*nx+fz*nz,impact=v*dot;
        if(impact>.01){
          if(wallTimer<=0&&impact>.65){v*=Math.max(.18,1-dot*dot*.72);state.crash=clamp(impact/7,.14,1);wallTimer=.3;}
          v*=Math.exp(-h*(.9+3.5*dot*dot));
          const tx=fx-dot*nx,tz=fz-dot*nz;
          if(Math.hypot(tx,tz)>.13)state.heading=angle(state.heading+angle(Math.atan2(tx,tz)-state.heading)*(1-Math.exp(-h*5)));
        }
      }
      contactSteer=wheel;
    }
    state.steering=contactSteer;
    state.onKerb=!fences&&!bodyWalls&&out.d>bound*.79;
    state.speed=v;state.x=x;state.z=z;state.y=height(x,z,out.py);
    state.grade+=(roadGrade(x,z,state.heading)-state.grade)*(1-Math.exp(-h*19));
    const newp=out.arc/length,ds=delta(out.arc,s);
    if(started&&Math.abs(ds)<Math.min(length*.19,2.6*half)){
      sectorTiming.advance(s,out.arc,ds,timeBefore,h);
      const timings=sectorTiming.state;
      state.elapsed=sectorTiming.clock(state.session);
      state.completed=timings.completed;state.lap=timings.completed+1;
      state.last=timings.lastLap;state.best=timings.best;
    }
    s=out.arc;ix=out.i;
    state.segment=ix;state.progress=newp;state.distance=s;
  }
  function step(dt,input={}) {
    let remain=clamp(num(dt),0,.25); // hidden-tab resumes must never fast-forward
    while(remain>1e-9){let h=Math.min(1/120,remain);tick(h,input||{});remain-=h;}
    return state;
  }
  reset();
  return {state,step,reset};
}
