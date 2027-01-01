// Offline press plate for the Jiangning cover. No canvas or drawing code ships in the page.
// Run from the project root with node source/njit41/print.cjs and playwright-core.
const {chromium}=require('playwright-core');
const fs=require('node:fs');

function southHall(){
 const W=1600,H=480,S=1.65,paper='#f7f6ef',ink='#273f40';
 const sheet=document.createElement('canvas');sheet.width=W*S;sheet.height=H*S;
 const ctx=sheet.getContext('2d',{alpha:false});
 ctx.scale(S,S);
 let seed=381;
 function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
 const r=(a,b)=>a+(b-a)*rand();
 const rect=(x,y,w,h,c)=>{ctx.fillStyle=c;ctx.fillRect(x,y,w,h);};
 const path=(xy,c,w=.74,fill=false)=>{
   ctx.beginPath();ctx.moveTo(xy[0],xy[1]);
   for(let i=2;i<xy.length;i+=2)ctx.lineTo(xy[i],xy[i+1]);
   if(fill){ctx.fillStyle=c;ctx.fill();}
   else{ctx.strokeStyle=c;ctx.lineWidth=w;ctx.stroke();}
 };
 const line=(a,b,x,y,c=ink,w=.74)=>path([a,b,x,y],c,w);
 const dot=(x,y,r,c)=>{ctx.fillStyle=c;ctx.beginPath();ctx.arc(x,y,r,0,7);ctx.fill();};
 const box=(x,y,w,h,c,o=ink,d=.7)=>{
   rect(x,y,w,h,c);ctx.lineWidth=d;ctx.strokeStyle=o;ctx.strokeRect(x,y,w,h);
 };
 const fade=(y,y2,c,c2)=>{
   const g=ctx.createLinearGradient(0,y,0,y2);g.addColorStop(0,c);g.addColorStop(1,c2);return g;
 };
 rect(0,0,W,H,paper);
 rect(0,0,W,256,fade(4,256,paper,'#e2e5dd'));
 dot(1110,85,72,fade(35,184,'#cc7957','#e6b494'));
 for(let j=0;j<40;j++){
   const x=r(0,W),y=r(32,163);
   for(let i=0;i<5;i++)rect(x+r(-60,20),y+r(-4,4),r(22,153),r(.25,1.3),'#fbf9ed90');
 }
 for(let j=0;j<3;j++){
   const pts=[0,290];let d=0;
   for(let x=0;x<W+6;x+=3){
     d=d*.93+r(-1.85,1.85);
     pts.push(x,166+36*j+41*Math.cos((x-777)*.006)+13*Math.cos(.014*x+2*j)+
       5*Math.cos(.044*x+3*j)+d);
   }
   pts.push(W,290);path(pts,['#d6ddd6','#c2cec8','#aebfba'][j],0,true);
 }
 function bird(x,y,w,ang){
   ctx.save();ctx.translate(x,y);ctx.rotate(ang);
   path([-w,-w*.39,-w*.5,-w*.4,0,0,w*.51,-w*.43,w,-w*.45,w*.48,-w*.27,0,w*.24,-w*.44,-w*.24],ink,0,true);
   ctx.restore();
 }
 for(const p of [[483,65,9,.18],[515,56,6,-.5],[541,72,5,.12],[392,87,5,-.1],[1344,92,7,-.18],[1374,74,5,.36],[1392,69,4,.07]])bird(...p);

 // Outlying teaching blocks, the shore and distant canopy.
 for(let i=0;i<25;i++){
   const x=i*70+r(-30,16),y=r(161,228),w=r(65,135);
   box(x,y,w,260-y,'#e0e1d8','#81938c');
   box(x+16,y-5,w/3,5,'#c0c6bf','#81938c');
   for(let j=y+6;j<258;j+=9){
     rect(x+1,j-1,w-2,1,'#9fada8');
     for(let k=x+3;k<x+w-4;k+=6)rect(k,j,4,5,'#90a2a0');
   }
 }
 rect(0,238,W,104,'#c4c9b7');
 for(let i=0;i<W;i+=6){
   const y=r(194,228)+12*Math.cos(.05*i);
   dot(i,y,r(15,40),'#889d8a');dot(i,y-6,r(9,28),'#93a692');
 }
 rect(0,276,W,50,'#ddd9c8');
 for(let i=0;i<480;i++)rect(r(0,W),r(273,324),r(6,116),r(.28,.96),'#49605d55');
 // A bowed facade. Its piers, two stepped parapets, shading fins and the
 // clerestory follow the same arc. Coordinates on the wings are mirrored.
 for(const side of [-1,1]){
   ctx.save();ctx.translate(800,0);ctx.scale(side,1);
   const offs=x=>.00029*(x-80)*(x-80);
   const y=(x,h)=>h+(h-186)*offs(x)/144+offs(x)*.24;
   function strip(a,b,t,u,color,edge=ink,d=.68){
     const k=[];
     for(let i=0;i<=24;i++){const x=a+(b-a)*i/24;k.push(x,y(x,t));}
     for(let i=24;i>=0;i--){const x=a+(b-a)*i/24;k.push(x,y(x,u));}
     path(k,color,0,true);if(edge)path([...k,k[0],k[1]],edge,d);
   }
   strip(74,447,105,270,'#f0ede2');
   strip(94,420,106,119,'#648081');
   strip(209,318,94,106,'#a2aaa1');
   strip(206,321,91,96,'#eae7da');
   strip(128,420,102,106,'#eeecdf');
   strip(80,420,122,132,'#334f52');
   strip(88,418,136,248,fade(118,277,'#688689','#344e4d'));
   strip(90,421,135,147,'#234349');
   for(let i=93;i<419;i+=9){
     const x=i+r(-.75,.75);
     strip(x,x+7,148,247,rand()<.47?'#eaeed937':'#233a4130',null);
     line(i,y(i,103),i,y(i,248),'#ede9d9',1);
     line(i+1,y(i,113),i+1,y(i,246),'#294343',.52);
   }
   for(let t=161;t<246;t+=22)strip(88,418,t,t+1,'#cfdbcf','#344f51',.65);
   for(let i=91;i<420;i+=36){
     strip(i,i+3,99,249,'#eeeadd');
     strip(i+3,i+4,111,247,'#475653',null);
   }
   strip(85,420,118,122,paper);
   strip(81,423,132,136,paper);
   strip(84,420,245,249,paper);
   strip(85,420,249,267,'#c9cabb');
   strip(84,420,250,252,'#748a84');
   for(let x=98;x<410;x+=17)line(x,y(x,252),x,y(x,267),'#677874',.4);
   strip(410,453,103,271,'#e5e3d8');
   for(const t of [120,151,182,213,241]){
     strip(417,443,t,t+14,'#89968e');
     strip(417,443,t,t+4,'#476161');
   }
   strip(407,416,99,271,'#f3f0e7');
   strip(443,454,100,271,'#f1efe4');
   strip(396,458,97,104,paper);
   ctx.restore();
 }
 // South hall central portico and the flight of steps to the water.
 box(704,105,192,155,'#f1ede2');
 box(728,125,144,118,'#486164');
 for(let i=737;i<872;i+=9)line(i,120,i,240,paper,.92);
 for(let j=130;j<236;j+=18)line(728,j,871,j,'#96a99f',1.25);
 box(778,151,44,90,'#b4b5a6');
 box(782,166,37,53,'#e8e4d7');rect(782,177,37,10,'#647572');
 for(let i=0;i<9;i++)rect(782,200+i*2,37,.6,ink);
 for(const x of [703,852]){
   box(x,84,45,172,'#f0ebde');
   box(x+6,57,26,27,'#edeadc');
   rect(x+29,58,3,25,'#93a49d');rect(x,92,5,159,'#c4c7b9');
   box(x+5,57,29,2,paper);
   for(let a=x+14;a<x+33;a+=6)for(let k=115;k<140;k+=7)rect(a,k,2.8,4,ink);
   for(let k=92;k<247;k+=12)line(x+5,k,x+45,k,'#7d8e7b',.24);
   for(let k=0;k<4;k++)box(x+8+k*8,174,4,4,'#3c5252');
   for(let k=0;k<15;k++)rect(x+8+k*2,181,1.3,1.6,ink);
 }
 box(700,84,200,7,paper);box(744,91,111,18,'#415c60');
 for(let i=746;i<=855;i+=7)rect(i,92,1.3,17,paper);
 for(let j=111;j<123;j+=3)line(746,j,855,j,'#657876');
 box(744,144,111,7,'#f3efde');
 for(let x of [752,767,826,841]){
   box(x,146,8,87,paper);rect(x+6,148,2,85,'#afbcab');
 }
 for(let j=0;j<16;j++){
   const x=748-j*1.4;
   box(x,230+j*2.6,1600-2*x,2.65,'#d8d5c9','#586966',.61);
 }
 for(const x of [759,841])line(x,225,x+(x-800)*.5,267,ink,1.8);
 for(let j=0;j<8;j++){
   const x=562-3*j;
   box(x,288+j*4,1600-2*x,4.1,'#d7d6c6','#405756',.92);
   rect(x,289+j*4,1600-2*x,1,'#7a887c');
 }
 for(const x of [773,820]){
   box(x,154,7,138,'#e4ded0');
   rect(x+5,155,2,137,'#606560');box(x-1,152,9,4,'#b4b5a6');
 }
 for(let i=0;i<1200;i++){
   const x=r(0,572),y=r(281,323);
   rect(rand()<.5?x:1600-x,y,r(3,28),r(.3,1.6),'#445e4b4a');
 }
 // Pen and ink trees with a sunlit crown, loose hatching and fine twigs.
 function tree(x,y,h,willow=false,light=false){
   ctx.save();ctx.translate(x,y);ctx.scale(h/100,h/100);
   const colors=light?['#607367','#899980','#aeb592','#c4c9ab']:['#344f4a','#4b6958','#738970','#97a584'];
   const branch=(a,b,ang,length,level)=>{
     const X=a+length*Math.sin(ang),Y=b-length*Math.cos(ang);
     line(a,b,X,Y,'#384941',level*.61);
     if(level>1){
       branch(X,Y,ang-r(.1,.65),length*.72,level-1);
       branch(X,Y,ang+r(.12,.52),length*.81,level-1);
     }
   };
   branch(0,0,r(-.1,.1),29,5);
   const groups=[];
   for(let j=0;j<19;j++){
     const a=j*2.4,m=Math.sqrt(j)*6.9;
     groups.push([m*Math.cos(a),-68+m*.86*Math.sin(a),r(9,19)]);
   }
   groups.sort((a,b)=>b[1]-a[1]);
   for(const [x,y,z] of groups){
     dot(x,y,z*.75,colors[0]);
     for(let j=0;j<74;j++){
       const a=r(0,6.28),m=z*Math.sqrt(rand()),X=x+m*Math.cos(a),Y=y+m*Math.sin(a);
       const tint=Math.min(3,Math.max(0,Math.floor((y-Y+(x-X)*.36)/z*1.6+rand()*1.6+.4)));
       dot(X,Y,r(.6,3.5),colors[tint]);
       line(X,Y,X+1.4,Y-r(.5,3),rand()<.55?'#263e3ea8':'#e7e8cbaa',.45);
     }
   }
   if(willow)for(let j=0;j<135;j++){
     const x=r(-39,39),y=r(-83,-53),end=r(-43,-8);
     ctx.beginPath();ctx.moveTo(x,y);ctx.quadraticCurveTo(x*1.25,-58,x*1.1+3,end);
     ctx.lineWidth=r(.35,1.48);ctx.strokeStyle=colors[j%4];ctx.stroke();
   }
   ctx.restore();
 }
 for(const s of [-1,1]){
   for(let i=0;i<18;i++)tree(800+s*r(335,830),r(266,300),r(68,146),false,true);
   for(let i=0;i<9;i++)tree(800+s*r(370,820),r(284,314),r(86,187));
   for(const [x,h] of [[249,85],[296,115],[466,134],[594,156],[741,180]])tree(800+s*x+r(-9,9),r(278,301),h*r(.92,1.11),true,true);
   for(let i=0;i<22;i++){
     const x=800+s*r(346,832),y=r(297,315);
     for(let j=0;j<65;j++)dot(x+r(-17,17),y+r(-6,4),r(.4,3.6),j%2?'#526b58':'#697f63');
   }
 }
 // Short disjoint parallel strokes mirror the waterline, fading into the paper.
 line(0,323,W,323,'#405853',2);
 for(let y=325;y<478;y+=1.25){
   const k=(y-325)/153;
   ctx.globalAlpha=.65*(1-k);
   const shift=r(-1,1)*(2+k*18);
   ctx.drawImage(sheet,0,(319-(y-325)*1.36)*S,W*S,2,shift,y,W,1.29);
   for(let j=0;j<48;j++)rect(r(0,W),y,r(2,98),r(.25,1.35),rand()<.84?paper:'#456b68');
 }
 ctx.globalAlpha=1;
 rect(0,322,W,H-322,fade(322,473,'#e6ebe41a',paper));
 for(let i=0;i<2600;i++)rect(r(0,W),r(323,459),r(2,38),r(.16,.65),rand()<.86?'#314c4c33':paper);
 for(let i=0;i<130000;i++)rect(r(0,W),r(7,129)+r(0,298),r(.28,1.15),r(.3,1.05),rand()<.5?'#233c3f19':'#fffbe530');
 rect(0,403,W,77,fade(408,478,'#f7f6ef00',paper));
 return sheet.toDataURL('image/webp',.82).split(',')[1];
}
(async()=>{
 const browser=await chromium.launch({channel:process.platform==='win32'?'msedge':undefined});
 try{
  const page=await browser.newPage();
  fs.writeFileSync('jiangning-print.webp',Buffer.from(await page.evaluate(southHall),'base64'));
 }finally{await browser.close();}
})();
