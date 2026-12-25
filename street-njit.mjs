// Temporary street furniture. Paint the repeatable strips once at load time.
function texture(T,w,h,paint){
 const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;
 paint(canvas.getContext('2d'),w,h);
 const map=new T.CanvasTexture(canvas);
 map.wrapS=map.wrapT=T.RepeatWrapping;map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;
 return map;
}
function asphalt(ctx,w,h){
 let seed=321;
 const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
 const t=ctx.createImageData(w,h);
 for(let y=0,i=0;y<h;y++)for(let x=0;x<w;x++){
   const f=x/w-.5,jitter=.01*Math.sin(y*Math.PI*2/h);
   const rubber=Math.exp(-(((Math.abs(f+jitter)-.108)*17)**2));
   const v=92+30*(random()-.5)+18*(random()-.5)-rubber*12
          -10*Math.exp(-((f*4)**2))-16*Math.abs(f)**5*32;
   t.data.set([v-4,v,v+4,255],i);i+=4;
 }
 ctx.putImageData(t,0,0);
 for(const edge of [0,w]){
    const sign=edge===0?1:-1;
    ctx.fillStyle='#1d2629a3';ctx.fillRect(edge,0,sign*w*.022,h);
    ctx.fillStyle='#f1ede2';ctx.fillRect(edge+sign*w*.078,0,sign*w*.016,h);
    ctx.fillStyle='#323639';ctx.fillRect(edge+sign*w*.044,0,sign*w*.002,h);
    ctx.fillStyle='#191f24';
    for(let i=0;i<17;i++)ctx.fillRect(edge+sign*.015*w,h*.72+i*3,sign*.026*w,1.5);
 }
 // A sunlit wall and the narrow, broken shadow of its uprights.
 const shade=ctx.createLinearGradient(0,0,w*.145,0);
 shade.addColorStop(0,'#121e3490');shade.addColorStop(.85,'#111e3440');shade.addColorStop(1,'#111e3400');
 ctx.fillStyle=shade;ctx.fillRect(0,0,w*.15,h);
 ctx.fillStyle='#1c253643';
 for(let i=0;i<4;i++){
   const y=h*(i+.22)/4;
   ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(w*.295,y-39);ctx.lineTo(w*.295,y-36);ctx.lineTo(0,y+5);ctx.fill();
 }
}
function concrete(ctx,w,h){
 ctx.fillStyle='#e0ddd4';ctx.fillRect(0,0,w,h);
 ctx.fillStyle='#0c4a56';ctx.fillRect(w*.248,0,w*.5,h);
 ctx.fillStyle='#ef613f';ctx.fillRect(0,h*.82,w,h*.08);
 ctx.fillStyle='#323e46';ctx.fillRect(0,h*.9,w,h*.1);
 ctx.fillStyle='#f4f5e9';ctx.font='900 62px Arial';ctx.textAlign='center';
 ctx.fillText('NJIT    /    JIANGNING',w/2,78,w*.457);
 for(let i=0;i<8;i++){
   const x=i*w/8;
   ctx.fillStyle='#10142188';ctx.fillRect(x,0,3,h);
   ctx.fillStyle='#ffffff90';ctx.fillRect(x+3,0,2,h);
   for(const u of [x+14,x+w/8-14]){
     ctx.beginPath();ctx.arc(u,18,3,0,Math.PI*2);ctx.fillStyle='#12202990';ctx.fill();
   }
 }
 for(const x of [.12,.87]){
   ctx.fillStyle='#de4d35';
   for(let i=-2;i<=2;i++){
     const p=w*x+i*25;
     ctx.beginPath();ctx.moveTo(p,23);ctx.lineTo(p+17,23);ctx.lineTo(p-10,82);ctx.lineTo(p-27,82);ctx.fill();
   }
 }
}
function grid(ctx,w,h){
 ctx.fillStyle='#eff0e7';ctx.fillRect(0,0,w,h);ctx.fillStyle='#151c25';
 for(let i=0;i<24;i++)for(let j=0;j<3;j++)if((i+j)%2)ctx.fillRect(i*w/24,j*h/3,w/24,h/3);
}
function gate(ctx,w,h){
 ctx.fillStyle='#0e343c';ctx.fillRect(0,0,w,h);
 ctx.fillStyle='#ff7349';ctx.fillRect(0,h-9,w,9);
 ctx.textBaseline='middle';ctx.textAlign='center';
 ctx.font='900 71px Arial';ctx.fillStyle='#f5ebcd';ctx.fillText('NJIT',133,61);
 ctx.font='700 49px sans-serif';ctx.fillStyle='#fafefa';ctx.fillText('天 印 湖 街 道 赛',465,61);
 for(let i=0;i<5;i++){
   const x=735+i*54;
   ctx.fillStyle='#041b20';ctx.fillRect(x-21,18,42,82);
   for(const y of [40,78]){
     ctx.fillStyle=y===40?'#693027':'#4dffab';ctx.beginPath();ctx.arc(x,y,14,0,Math.PI*2);ctx.fill();
   }
 }
}
function meshWire(ctx,w,h){
 ctx.strokeStyle='#29363d';ctx.lineWidth=1.75;
 for(let i=-h;i<w+h;i+=16){
   ctx.beginPath();ctx.moveTo(i,0);ctx.lineTo(i+h,h);ctx.moveTo(i,0);ctx.lineTo(i-h,h);ctx.stroke();
 }
}
function arrow(dir){
 return (ctx,w,h)=>{
   ctx.fillStyle='#16252b';ctx.fillRect(0,0,w,h);
   ctx.fillStyle='#ffdd67';
   if(dir<0){ctx.translate(w,0);ctx.scale(-1,1);}
   for(let i=0;i<3;i++){
     const x=17+82*i;
     ctx.beginPath();ctx.moveTo(x,11);ctx.lineTo(x+38,11);ctx.lineTo(x+70,64);
     ctx.lineTo(x+38,117);ctx.lineTo(x,117);ctx.lineTo(x+32,64);ctx.fill();
   }
 };
}
function sign(label){
 return (ctx,w,h)=>{
   ctx.fillStyle='#fcf9e9';ctx.fillRect(0,0,w,h);ctx.fillStyle='#11212b';
   ctx.font='900 89px Arial';ctx.textBaseline='middle';ctx.textAlign='center';ctx.fillText(label,w/2,h*.53,w*.91);
 };
}

export function buildStreet(T,course){
 const {rows,track}=course,n=rows.length,root=new T.Group();
 root.name='StreetCircuit';
 const mats={};
 function surface(tag,w,h,paint,opts={}){
   mats[tag]=new T.MeshBasicMaterial({side:T.DoubleSide,toneMapped:false,
     map:texture(T,w,h,paint),...opts});
 }
 surface('asphalt',512,1024,asphalt);surface('concrete',2048,128,concrete);
 surface('fence',256,256,meshWire,{transparent:true,opacity:.79,depthWrite:false,forceSinglePass:true});
 surface('start',768,96,grid);surface('gantry',1024,128,gate);
 surface('left',256,128,arrow(-1));surface('right',256,128,arrow(1));
 for(const label of ['50','100','150'])surface(label,192,112,sign(label));
 for(const [tag,color] of Object.entries({steel:0x414c53,cap:0xb4babb,plinth:0x747d82,
      scarlet:0xd74736,ivory:0xe9e9da,black:0x202b2d,teal:0x128383})){
   mats[tag]=new T.MeshBasicMaterial({side:T.DoubleSide,color,toneMapped:false});
 }
 // Share one set of opaque vertex colours per block instead of issuing
 // separate draw calls for every kerb, support, grid line and wire.
 mats.solid=new T.MeshBasicMaterial({side:T.DoubleSide,vertexColors:true,toneMapped:false});
 let buffers=new Map();
 function quad(tag,a,b,c,d,u=0,v=1){
   const color=mats[tag].color;
   if(!mats[tag].map)tag='solid';
   if(!buffers.has(tag))buffers.set(tag,{xyz:[],uv:[],index:[],rgb:[]});
   const {xyz,uv,index,rgb}=buffers.get(tag),k=xyz.length/3;
   xyz.push(...a,...b,...c,...d);
   index.push(k,k+1,k+2,k,k+2,k+3);
   if(tag!=='solid')uv.push(u,0,v,0,v,1,u,1);
   else for(let i=0;i<4;i++)rgb.push(color.r,color.g,color.b);
 }
 function flush(){
   for(const [tag,{xyz,uv,index,rgb}] of buffers){
     const g=new T.BufferGeometry();
     g.setAttribute('position',new T.Float32BufferAttribute(xyz,3));
     if(uv.length)g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
     if(rgb.length)g.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
     g.setIndex(index);g.computeBoundingSphere();
     const obj=new T.Mesh(g,mats[tag]);obj.name=tag;obj.matrixAutoUpdate=false;
     root.add(obj);
   }
   buffers.clear();
 }
 const row=i=>rows[(i+n)%n];
 // Distances are measured along the track. A tightly sampled corner must
 // have the same kerb length, board spacing and post pitch as a broad turn.
 const station=s=>rows[course.station(s)];
 const bends=rows.map(r=>{
   const a=station(r.s-8),b=station(r.s+8),span=(b.s-a.s+track.length)%track.length;
   return (a.nx*b.nz-b.nx*a.nz)*16/span;
 });
 const bend=i=>bends[(i+n)%n];
 function board(r,tag,x1,x2,y1,y2,d=0){
   function p(x,y){const a=r.at(x,y);a[0]-=r.nz*d;a[2]+=r.nx*d;return a;}
   quad(tag,p(x1,y1),p(x2,y1),p(x2,y2),p(x1,y2));
 }
 // Mark the outside of tight corners. Distance boards are on the approach,
 // with a clear gap above the concrete and the driver collision envelope.
 const corners=[];
 for(let i=0;i<n;i++){
   const k=Math.abs(bend(i));
   if(k<.49||k<Math.abs(bend(i-1))||k<=Math.abs(bend(i+1)))continue;
   const prev=corners[corners.length-1];
   if(prev!==undefined&&row(i).s-row(prev).s<39){
     if(k>Math.abs(bend(prev)))corners[corners.length-1]=i;
     continue;
   }
   corners.push(i);
 }
 let prev=row(corners[corners.length-1]).s-track.length;
 for(const i of corners){
   const outside=bend(i)>0?1:-1;
   let entry=i;
   while(Math.abs(bend(entry))>.16&&row(i).s-row(entry).s<36)entry--;
   for(const m of [50,100,150]){
     if(row(entry).s-prev<m+24)continue;
     const r=station(row(entry).s-m),x=outside*(r.w-.18);
     board(r,''+m,x+.65,x-.65,2.32,3.08);
   }
   prev=row(i).s;
 }
 const repeats=Math.round(track.length/17.4);
 let nextPost=0,nextArrow=0,nextBlock=166;
 for(let i=0;i<n;i++){
   const a=row(i),b=row(i+1),end=i===n-1?track.length:b.s;
   const u=a.s*repeats/track.length,v=end*repeats/track.length;
   const curb=bend(i),post=a.s>=nextPost;
   if(post)nextPost+=4.2;
   const edge=(r,s,d=0,h=0)=>r.at(s*(r.w+d),h);
   quad('asphalt',edge(a,1),edge(a,-1),edge(b,-1),edge(b,1));
   const uv=buffers.get('asphalt').uv;
   const j=uv.length-8;
   uv[j]=0;uv[j+1]=u;uv[j+2]=1;uv[j+3]=u;uv[j+4]=1;uv[j+5]=v;uv[j+6]=0;uv[j+7]=v;
   for(const s of [1,-1]){
     const p=(d,h)=>edge(a,s,d,h),q=(d,h)=>edge(b,s,d,h);
     function strip(tag,d,h,d2,h2,scale=1){
       quad(tag,p(d,h),q(d,h),q(d2,h2),p(d2,h2),u*s*scale,v*s*scale);
     }
     strip('concrete',0,0,0,1.03);
     strip('cap',0,1.03,.36,1.03);strip('plinth',.36,-1.82,.36,1.03);
     strip('fence',.22,1.03,.22,3.29,6);
     strip('steel',.215,3.24,.215,3.30);
     strip('steel',.215,1.1,.215,1.15);
     strip('fence',.22,3.29,-.19,3.67,6);
     strip('steel',-.19,3.63,-.19,3.7);
     if(post){
       const dx=-a.nz*.078,dz=a.nx*.078;
       const front=(d,h)=>{const [x,y,z]=p(d,h);return [x+dx,y,z+dz];};
       quad('steel',p(.17,1.03),front(.17,1.03),front(.17,3.31),p(.17,3.31));
       quad('cap',p(.17,1.03),p(.25,1.03),p(.25,3.31),p(.17,3.31));
       quad('steel',p(.17,3.26),front(.17,3.26),front(-.22,3.68),p(-.22,3.68));
     }
     if(Math.abs(curb)>.12){
       const width=s*curb<0?1.02:.81;
       strip(Math.floor((a.s+b.s)/3.6)%2?'scarlet':'ivory',-width,.012,-.13,.052);
       strip('black',-.13,.052,0,.052);
     }else strip('teal',-.70,.012,-.14,.012);
     if(s*curb>.44&&a.s>=nextArrow){
       const c=station(a.s+2.85);
       nextArrow=c.s+1.75;
       quad(s>0?'right':'left',p(-.016,1.32),edge(c,s,-.016,1.32),edge(c,s,-.016,2.26),p(-.016,2.26),s>0?0:1,s>0?1:0);
     }
   }
   if(end>=nextBlock){flush();nextBlock+=166;}
 }
 const start=row(0),w=start.w;
 // Use a real station pair for the chequered stripe and starting boxes.
 quad('start',row(-1).at(w,.018),row(-1).at(-w,.018),start.at(-w,.018),start.at(w,.018));
 for(let i=0;i<10;i++){
   const a=row(-4-4*i),b=row(-5-4*i),x=(i%2?1:-1)*2.48;
   for(const k of [-1,1]){
     const d=x+k*1.09;
     quad('ivory',a.at(d,.012),a.at(d+.085,.012),b.at(d+.085,.012),b.at(d,.012));
   }
   quad('ivory',a.at(x-1.09,.013),a.at(x+1.17,.013),
        [a.x+a.nx*(x+1.17)+.105*a.nz,a.y+.013,a.z+a.nz*(x+1.17)-.105*a.nx],
        [a.x+a.nx*(x-1.09)+.105*a.nz,a.y+.013,a.z+a.nz*(x-1.09)-.105*a.nx]);
 }
 const r=row(12);
 for(const s of [-1,1]){
   const d=s*(r.w+.07);
   board(r,'steel',d+.19,d-.19,0,5.85);
   quad('plinth',r.at(d,0),row(13).at(d,0),row(13).at(d,5.85),r.at(d,5.85));
 }
 const span=Math.min(r.w+.4,5.05);
 board(r,'gantry',span,-span,4.72,5.95);
 for(const s of [-1,1])board(r,'black',s*span,s*(r.w+.4),4.72,5.95);
 quad('black',r.at(r.w+.4,4.72),r.at(-r.w-.4,4.72),row(13).at(-r.w-.4,4.72),row(13).at(r.w+.4,4.72));
 flush();
 return root;
}
