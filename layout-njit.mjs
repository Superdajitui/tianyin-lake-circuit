// The collision rings and rendered wall faces use the very same stations.
// World X is east, Z is south. The positive normal points to the driver's left.
export function layout({points,sectors,clearTrees}) {
 const n=points?.length;
 if(!n||n<200||n>8000||sectors?.length!==3||sectors[0]!==0||
    !(0<sectors[1]&&sectors[1]<sectors[2]&&sectors[2]<n)||
    points.some(p=>p.length!==4||!p.every(Number.isFinite)||p[3]<5||p[3]>7.5))
   throw Error('赛道数据不完整');
 const grid=new Map(), key=(x,z)=>Math.floor(x/12)*512+Math.floor(z/12);
 let length=0;
 const rows=points.map(([x,y,z,w],i)=>{
   const [ax,,az]=points[(i+n-1)%n],[bx,by,bz]=points[(i+1)%n];
   // Unequal spacing in bends needs the unit tangent bisector. A chord
   // through the neighbours would pull the wall toward the longer panel.
   const dx=bx-x,dz=bz-z,len=Math.hypot(dx,dz),back=Math.hypot(x-ax,z-az);
   if(back<.3||len<.3||len>3)throw Error('赛道接缝异常');
   const tx=dx/len+(x-ax)/back,tz=dz/len+(z-az)/back,l=Math.hypot(tx,tz);
   if(l<1.99)throw Error('赛道转角异常');
   const nx=tz/l,nz=-tx/l;
   const s=length;length+=len;
   const at=(offset,h=0)=>[x+nx*offset,y+h,z+nz*offset];
   const row={x,y,z,w,nx,nz,s,at,dx,dz,dy:by-y,len};
   const id=key(x,z);
   if(!grid.has(id))grid.set(id,[]);
   grid.get(id).push(row);
   return row;
 });
 // The right-hand wall needs reversed winding for the swept tyre normals.
 const rings=[1,-1].map(side=>{
   const ring=rows.map(r=>{const [x,,z]=r.at(side*r.w);return [x,z];});
   return side===1?ring:ring.reverse();
 });
 function elevation(x,z){
   const cell=key(x,z);
   let best=Infinity,h=0;
   for(let u=-1;u<=1;u++)for(let v=-1;v<=1;v++){
     const near=grid.get(cell+512*u+v);
     if(!near)continue;
     for(const r of near){
       const a=x-r.x,b=z-r.z,t=Math.max(0,Math.min(1,(a*r.dx+b*r.dz)/(r.len*r.len)));
       const d=(a-t*r.dx)**2+(b-t*r.dz)**2;
       if(d<best){best=d;h=r.y+t*r.dy;}
     }
   }
   return h;
 }
 function station(metres){
   const s=(metres%length+length)%length;
   let lo=0,hi=n;
   while(lo<hi){
     const m=(lo+hi)>>>1;
     if(rows[m].s<s)lo=m+1;else hi=m;
   }
   if(lo===0)return 0;
   return s-rows[lo-1].s<(lo===n?length:rows[lo].s)-s?lo-1:lo%n;
 }
 const track={points:rows.map(r=>[r.x,0,r.z]),halfWidth:rows[0].w,sectors,length};
 return {rows,rings,track,elevation,clearTrees,station};
}

export function planView(canvas,course,highlight=-1) {
 const {rows,track}=course,n=rows.length;
 const ctx=canvas.getContext('2d'),W=canvas.width,H=canvas.height;
 const xs=rows.map(r=>r.x),zs=rows.map(r=>r.z);
 const x0=Math.min(...xs),x1=Math.max(...xs),z0=Math.min(...zs),z1=Math.max(...zs);
 const k=Math.min((W-96)/(x1-x0),(H-118)/(z1-z0));
 const xy=(x,z)=>[W/2+(x-(x0+x1)/2)*k,H/2+(z-(z0+z1)/2)*k+12];
 const colors=['#ff9079','#ffd884','#67e4eb'];
 ctx.clearRect(0,0,W,H);ctx.lineCap='round';ctx.lineJoin='round';
 ctx.textAlign='center';ctx.font='600 25px system-ui, sans-serif';
 for(const [label,x,z] of [['萃园',-211,-230],['体育中心',353,-250],['田径场',498,-105],
   ['图书馆',-134,255],['学海苑',35,6],['天印湖',177,360]]){
    const [cx,cy]=xy(x,z);
    ctx.fillStyle='#a5c2c5';ctx.fillText(label,cx,cy);
 }
 for(let i=0;i<3;i++){
   const a=track.sectors[i],b=track.sectors[i+1]??n;
   ctx.strokeStyle=colors[i];ctx.fillStyle=colors[i];
   ctx.globalAlpha=highlight<0||highlight===i?1:.23;
   ctx.beginPath();ctx.lineWidth=highlight===i?13:9;
   for(let j=a;j<=b;j++){
     const {x,z}=rows[j%n];ctx.lineTo(...xy(x,z));
   }
   ctx.stroke();
   for(let s=rows[a].s+88;s<(rows[b]?.s??track.length)-25;s+=225){
     const j=course.station(s);
     const {x,z,dx,dz}=rows[j];
     ctx.save();ctx.translate(...xy(x,z));ctx.rotate(Math.atan2(dz,dx));
     ctx.beginPath();ctx.moveTo(14,0);ctx.lineTo(-10,-12);ctx.lineTo(-10,12);
     ctx.closePath();ctx.fill();ctx.restore();
   }
 }
 ctx.globalAlpha=1;
 const [x,z]=xy(rows[0].x,rows[0].z);
 ctx.fillStyle='white';ctx.fillRect(x-4,z-39,6,52);ctx.fillRect(x,z-43,35,24);
 ctx.fillText('起终点',x+4,z-60);
 ctx.fillStyle='#102027';
 for(let i=0;i<4;i++)for(let j=0;j<3;j++)if((i+j)%2)ctx.fillRect(x+i*8.75,z-43+8*j,8.75,8);
}
