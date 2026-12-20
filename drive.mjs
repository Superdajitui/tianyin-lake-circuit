import {SPEEDOMETER_MAX} from './drive-timing.mjs?v=11';
// Campus kart, metres and seconds. No external runtime. Forward=(sin h,0,cos h).
// Controls: [0..1] throttle/brake, [-1..1] steer (positive turns RIGHT).
// speed is signed m/s; elapsed is current lap seconds; best=null until first lap.
export function createDrive(track,{fences=null}={}) {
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
  const clamp=(x,l,h)=>Math.min(h,Math.max(l,x));
  const num=(x)=>Number.isFinite(+x)?+x:0;
  const angle=x=>Math.atan2(Math.sin(x),Math.cos(x));
  const approach=(x,y,v)=>x<y?Math.min(y,x+v):Math.max(y,x-v);
  const state={}; let ix,s,lastGate,wheel,stopDelay,started,wallTimer;
  const n=seg.length, wrap=i=>(i+n)%n;
  function reset() {
    const a=seg[0]; ix=0;s=0;lastGate=0;wheel=0;stopDelay=0;started=false;wallTimer=0;
    Object.assign(state,{x:a.x,y:a.y,z:a.z,heading:Math.atan2(a.ux,a.uz),speed:0,lap:1,elapsed:0,best:null,last:null,crash:0,progress:0,distance:0,trackLength:length,segment:0,steering:0,onKerb:false,session:0,completed:0});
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
    if(started){state.elapsed+=h;state.session+=h;}
    state.crash=Math.max(0,state.crash-h*2.0);
    wallTimer=Math.max(0,wallTimer-h);
    // Dual pedal braking; brake doubles as reverse only after settling to rest.
    const drag=av>0.005?.34+.0018*av*av:0;
    if(br>.04){
      if(v>.035){v=Math.max(0,v-(13.35*br+drag)*h);stopDelay=0;}
      else if(!gas){stopDelay+=h;if(stopDelay>.28) v=Math.max(-4.6,v-(3.6*br+Math.min(0,v)*.38)*h);}
      else {v=approach(v,0,10*h);stopDelay=0;}
    }else if(gas>.01){
      stopDelay=0;
      if(v<-.02) v=Math.min(0,v+10.0*gas*h);
      else v=clamp(v+(gas*10.4*(1-Math.max(v,0)/40.5)-drag)*h,0,SPEEDOMETER_MAX);
    }else{v=approach(v,0,(drag+.18)*h);stopDelay=0;}
    av=Math.abs(v);
    const maxSteer=.53/(1+.026*av), yawDemand=v/1.68*Math.tan(wheel*maxSteer);
    const yaw=Math.sign(yawDemand)*Math.min(Math.abs(yawDemand),1.95,17.8/Math.max(2,av));
    state.heading=angle(state.heading-yaw*h);
    if(state.onKerb)v*=Math.exp(-.22*h);
    let fx=Math.sin(state.heading),fz=Math.cos(state.heading);
    let x=state.x+fx*v*h,z=state.z+fz*v*h;
    let out=project(x,z);
    let hit=fences?.clip(state.x,state.z,x,z);
    if(!fences&&out.d>bound){
      const nx=(x-out.px)/out.d,nz=(z-out.pz)/out.d;
      hit={x:out.px+nx*bound,z:out.pz+nz*bound,nx,nz};
    }
    if(hit){
      const {nx,nz}=hit;
      const remX=x-hit.x,remZ=z-hit.z;x=hit.x;z=hit.z;
      if(fences){
        const normal=remX*nx+remZ*nz;
        const tx=x+remX-normal*nx,tz=z+remZ-normal*nz;
        const next=fences.clip(x,z,tx,tz);
        x=next?.x??tx;z=next?.z??tz;
        out=project(x,z);
      }
      const dot=fx*nx+fz*nz,impact=v*dot;
      if(impact>0.01){
        if(wallTimer<=0 && impact>.65){
          v*=Math.max(.18,1-dot*dot*.72);
          state.crash=clamp(impact/7,.14,1);wallTimer=.3;
        }
        v*=Math.exp(-h*(.9+3.5*dot*dot));
        const tx=fx-dot*nx,tz=fz-dot*nz;
        if(Math.hypot(tx,tz)>.13)
          state.heading=angle(state.heading+angle(Math.atan2(tx,tz)-state.heading)*(1-Math.exp(-h*5)));
      }
    }
    state.onKerb=!fences&&out.d>bound*.79;
    state.speed=v;state.x=x;state.z=z;state.y=out.py;
    const prev=s/length,newp=out.arc/length,ds=delta(out.arc,s);
    if(ds>0 && ds<Math.min(length*.19,2.6*half)){
      const forwardSeam=prev>.8&&newp<.2;
      if(forwardSeam&&lastGate===3 && started){
        state.last=state.elapsed;state.best=state.best===null?state.last:Math.min(state.last,state.best);
        state.completed++;state.lap=state.completed+1;state.elapsed=0;lastGate=0;
      }else if(lastGate<3 && !forwardSeam){
        const gate=(lastGate+1)/4;
        if(prev<gate&&newp>=gate)lastGate++;
      }
    }
    // Passing backwards over the last gate that was credited cancels it.
    if(ds<0 && prev<.2 && newp>.8){lastGate=0;}
    else if(ds<0 && lastGate && prev>=lastGate/4 && newp<lastGate/4){lastGate--;}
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
