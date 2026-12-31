// Run from the repository root with playwright-core and a Chromium browser.
// WEB_ROOT accepts a deployed site, e.g. a Pages URL with a trailing slash.
const {chromium}=require('playwright-core'),http=require('node:http');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const mobile=process.argv.includes('mobile');
const local=!process.env.WEB_ROOT;
let server;
async function serve(){
 if(!local)return process.env.WEB_ROOT;
 server=http.createServer((req,res)=>{
   const f=path.resolve('.'+req.url.split('?')[0]);
   if(!f.startsWith(process.cwd()+path.sep)||!fs.existsSync(f)||!fs.statSync(f).isFile())
     return res.writeHead(404).end();
   if(f.endsWith('.mp4')){
     const size=fs.statSync(f).size;
     const range=/^bytes=(\d+)-(\d*)$/.exec(req.headers.range||'');
     const start=range?Number(range[1]):0,end=range?.[2]?Math.min(Number(range[2]),size-1):size-1;
     if(start>end)return res.writeHead(416).end();
     if(range)res.setHeader('Content-Range',`bytes ${start}-${end}/${size}`);
     res.writeHead(range?206:200,{'Content-Type':'video/mp4','Accept-Ranges':'bytes','Content-Length':end-start+1});
     return fs.createReadStream(f,{start,end}).pipe(res);
   }
   res.setHeader('Content-Type',f.endsWith('js')?'text/javascript':f.endsWith('.webp')?'image/webp':
     f.endsWith('css')?'text/css':f.endsWith('html')?'text/html':'application/octet-stream');
   // Instrument only the test server. Nothing is exposed by the deployed app.
   if(!mobile&&f.endsWith('campus-v40.mjs'))return res.end(fs.readFileSync(f,'utf8').replace(
     /const deployed=.*?;/,'const deployed=true;'));
   if(f.endsWith('app-njit.mjs'))return res.end(fs.readFileSync(f,'utf8').replace(
     'world=await createCampus();','world=await createCampus();window.qa={...world,orbit};'));
   res.setHeader('Content-Length',fs.statSync(f).size);
   fs.createReadStream(f).pipe(res);
 });
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 return 'http://127.0.0.1:'+server.address().port+'/';
}
async function run(){
 const root=await serve();
 const browser=await chromium.launch({channel:process.platform==='win32'?'msedge':undefined,
   args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 try{
   const screen=mobile?{width:390,height:844}:{width:1280,height:760};
   const p=await browser.newPage({hasTouch:mobile,isMobile:mobile,viewport:screen});
   const errors=[],requests=[];
   p.on('pageerror',e=>{console.error(e);errors.push(e.message);});
   p.on('request',r=>requests.push(r.url()));
   p.on('console',m=>{if(m.type()==='error'&&!m.text().startsWith('Failed to load resource')){console.error(m.text());errors.push(m.text());}});
   const snap=async name=>{
     if(process.env.SHOTS)await p.screenshot({path:path.join(process.env.SHOTS,(mobile?'phone-':'desk-')+name+'.jpg'),quality:89});
   };
   const click=selector=>mobile?p.tap(selector):p.click(selector);
   const state=name=>p.waitForFunction(name=>document.body.dataset.phase===name,name,{timeout:120000});
   const tick=()=>p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))));
   const frames=()=>p.evaluate(()=>qa.renderer.info.render.frame);
   const ready=async()=>{
     await p.waitForFunction(()=>document.body.dataset.ready!=='loading',null,{timeout:local?180000:960000});
     assert.equal(await p.getAttribute('body','data-ready'),'yes',await p.innerText('#load-status'));
     await state('choice');
     assert.equal(await p.getAttribute('body','data-campus'),'v40');
   };
   if(local&&!mobile){
     // Two interrupted transfers. One alternate is correct. The other must be
     // rejected on its checksum and fetched once more from the primary.
     for(const id of ['006','007'])
       await p.route(root+'assets/campus-v40/part-'+id+'.bin',r=>r.abort(),{times:1});
     await p.route('https://raw.githubusercontent.com/**',r=>{
       const name=new URL(r.request().url()).pathname.split('/').pop();
       const body=name==='part-006.bin'?fs.readFileSync('assets/campus-v40/'+name):Buffer.alloc(320000);
       return r.fulfill({body,headers:{'access-control-allow-origin':'*'}});
     });
   }
   const page=new URL((mobile?'mobile.html':local?'index.html':'')+'?v=40'+(local?'&lite=1&spot=southdown':''),root).href;
   await p.goto(page,{waitUntil:'domcontentloaded',timeout:60000});
   await snap('load');await ready();await snap('choice');
   if(local&&!mobile){
     const mirrors=requests.filter(u=>u.startsWith('https://raw.githubusercontent.com/'));
     assert.deepEqual(mirrors.map(u=>u.split('/').pop()).sort(),['part-006.bin','part-007.bin']);
     assert(requests.some(u=>u.includes('part-007.bin?_retry=')));
     assert(!requests.some(u=>u.includes('part-006.bin?_retry=')));
     console.log('Recovered on alternate, rejected bad checksum and repaired on primary');
   }
   assert(!(await p.innerText('#entrance')).includes('V33'));
   assert.equal(await p.innerText('h1'),'南京工程学院');
   assert(await p.isVisible('#choose-browse')&&await p.isVisible('#choose-drive'));
   await click('#choose-browse');await state('browse');await tick();await snap('campus');
   const options=await p.locator('#campus-landmark option:not(:disabled)').evaluateAll(nodes=>nodes.map(n=>n.value));
   assert.equal(options.length,16);
   if(local){
     await p.locator('#particle-density').evaluate(n=>{n.value=0;n.dispatchEvent(new Event('input'));});await tick();const before=await frames();await p.waitForTimeout(380);assert.equal(await frames(),before);
     assert(await p.evaluate(()=>!!qa.scene.getObjectByName('JiangningSky')&&!qa.scene.getObjectByName('StreetCircuit')));
   }
   assert.equal(await p.innerText('#campus-landmark option[value=business]'),'至诚苑经管楼');
   assert(requests.some(s=>s.includes('campus-v40/part-014.bin')));
   const labels=local?options:['library','gym','bay','business'];
   for(const name of labels){
     const last=local?await frames():null;
     await p.selectOption('#campus-landmark',name);await tick();
     if(local)assert((await frames())>last,'Missing view '+name);
     if(local&&name==='business'){
       const fits=()=>p.evaluate(()=>{
         const {T,scene,camera}=qa;
         const building=scene.getObjectByName('CY_Business_Study');
         const v=new T.Vector3(),positions=building.geometry.attributes.position;
         let max=0;
         for(let i=0;i<positions.count;i++){
           v.fromBufferAttribute(positions,i).applyMatrix4(building.matrixWorld).project(camera);
           max=Math.max(max,Math.abs(v.x),Math.abs(v.y));
         }
         return max;
       });
       assert(await fits()<.96,'Building cropped');
       if(mobile){
         await p.setViewportSize({width:844,height:390});await tick();
         assert(await fits()<.96,'Building cropped in landscape');
         await p.setViewportSize(screen);await tick();
         assert(await fits()<.96,'Building cropped after rotation');
       }
     }
     if(process.env.ALL_VIEWS||['library','bay','stadium','eastfield','business'].includes(name))await snap(name);
   }
   await click('[data-orbit=region]');await tick();await snap('all');
   await click('[data-orbit=in]');await click('[data-orbit=out]');await click('[data-orbit=home]');
   if(local&&!mobile){
     await p.mouse.move(355,322);await p.mouse.down();await p.mouse.move(485,298);await p.mouse.up();
     await p.mouse.wheel(0,-200);await tick();
     assert(await p.evaluate(()=>qa.orbit.distance<615&&qa.orbit.yaw!==1.38));
   }
   assert(!requests.some(s=>/course-njit|assets\/(guide-|track-|vehicle-|boot-packs|scenery-|roads-)|race-njit|street-njit|cannon-es/.test(s)));
   console.log('Campus ready, '+labels.length+' views, no race downloads',local?await p.evaluate(()=>qa.renderer.info.render):'');
   if(local&&!mobile){
     // A failure in the optional request must not strand the visitor.
     await p.route('**/course-njit.json*',r=>r.fulfill({status:404,body:'offline'}));
     await p.route('**/tianyin.mp4',r=>r.abort());
     await click('#switch-experience');await state('brief');
     await p.waitForSelector('#film-note:visible');
     assert(await p.isVisible('#plan'));
     await p.waitForFunction(()=>document.querySelector('#enter-drive').textContent==='重试加载');
     await click('#cancel-race');await state('browse');
     await p.unroute('**/course-njit.json*');
     await p.unroute('**/tianyin.mp4');
   }
   await click('#back-home');await state('choice');
   if(mobile)await click('#choose-browse');
   await click(mobile?'#switch-experience':'#choose-drive');await state('brief');
   await p.waitForFunction(()=>!document.querySelector('#enter-drive').disabled,null,{timeout:90000});
   assert((await p.innerText('#enter-drive')).includes('驶上赛道'),await p.innerText('#race-status'));
   const film=p.locator('#guide-film');
   await p.waitForFunction(()=>document.querySelector('video').currentTime>1.9,null,{timeout:90000});
   assert(await film.evaluate(v=>!v.paused&&v.videoWidth===1280&&Math.abs(v.duration-37.52)<.1));
   await snap('guide');await click('#film-play');
   assert(await film.evaluate(v=>v.paused));
   await click('#film-sound');assert(await film.evaluate(v=>v.muted));await click('#film-sound');
   await click('#show-plan');assert(await p.isVisible('#plan'));
   await click('.sector-guide button:nth-child(2)');await snap('plan');
   assert.equal(await p.getAttribute('.sector-guide button:nth-child(2)','aria-pressed'),'true');
   await click('#show-film');
   for(const [i,start] of [6.4,15.28,24.72].entries()){
     await click('.sector-guide button:nth-child('+(i+1)+')');
     await p.waitForFunction(start=>{
       const v=document.querySelector('#guide-film');
       return !v.paused&&!v.seeking&&v.currentTime>start+.42&&v.currentTime<start+5;
     },start,{timeout:150000});
     await snap('s'+(i+1));
   }
   console.log('Guide playback, map, mute and three chapter jumps OK');
   assert.equal(await p.getAttribute('.sector-guide button:last-child','aria-pressed'),'true');
   await click('#enter-drive');await state('drive');await tick();
   assert(await film.evaluate(v=>v.paused));
   assert.equal(await p.getAttribute('body','data-course-length-m'),'3684.67');
   if(local)assert(await p.evaluate(()=>{
     const campus=qa.scene.getObjectByName('NJIT_Hongjing_1');
     const street=qa.scene.getObjectByName('StreetCircuit');
     return street.visible&&street.children.filter(o=>o.name==='signs').length===1&&
       street.children.filter(o=>o.name==='solid').every(o=>o.geometry.attributes.color.normalized)&&
       campus.getObjectByName('Campus_Dynamic').children.some(
       o=>o.name.startsWith('Road_')&&o.geometry.drawRange.count<o.geometry.index.count);
   }));
   await p.waitForTimeout(1800);await snap('drive');
   // Observe actual travel on software WebGL, even while shader compilation
   // stalls the first few frames. Pausing must still freeze the same distance.
   const moved=()=>p.waitForFunction(()=>Number(document.body.dataset.distanceM)>.5,null,{timeout:55000});
   if(mobile){
     const box=await p.locator('.joy-pedal').boundingBox();
     const cdp=await p.context().newCDPSession(p);
     const touch=(type,y)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:y?[{x:box.x+box.width/2,y:box.y+box.height*y}]:[]});
     await touch('touchStart',.5);await touch('touchMove',.08);
     await moved();await touch('touchEnd',0);
   }else{
     await p.keyboard.down('w');await moved();await p.keyboard.up('w');
   }
   await click('#race-pause');await tick();
   const distance=()=>p.getAttribute('body','data-distance-m');
   const at=await distance();assert(+at>0,'Vehicle did not move');
   await p.waitForTimeout(300);assert.equal(await distance(),at);
   await click('#race-pause');await click('#reset');
   await p.waitForFunction(()=>document.body.dataset.distanceM==='0.0');
   if(mobile)await p.setViewportSize({width:844,height:390});
   await click('#race-more');await click('[data-mode=hood].mode');await tick();await snap('hood');
   assert.equal(await p.getAttribute('body','data-mode'),'hood');
   await click('#race-more');await click('#drive-browse');await state('browse');await tick();await snap('return');
   if(local)assert(await p.evaluate(()=>{
     const campus=qa.scene.getObjectByName('NJIT_Hongjing_1');
     return !qa.scene.getObjectByName('StreetCircuit').visible&&campus.getObjectByName('Campus_Dynamic').children.every(
       o=>!o.name.startsWith('Road_')||o.geometry.drawRange.count>=o.geometry.index.count);
   }));
   await click('#switch-experience');await state('brief');await snap('again');
   assert(await film.evaluate(v=>v.currentTime<4));
   await click('#enter-drive');await state('drive');await tick();
   if(local)assert.equal(await p.evaluate(()=>qa.scene.children.filter(o=>o.name==='StreetCircuit').length),1);
   await click('#race-more');await click('#drive-browse');await state('browse');
   if(mobile)await p.setViewportSize(screen);
   await click('#back-home');await state('choice');
   if(local&&!mobile){
     const part='assets/campus-v40/part-004.bin';
     await p.evaluate(async url=>{
       const cache=await caches.open('tianyin-verified-blocks-v214');
       await cache.put(url,new Response(new Uint8Array(320000)));
       const patch=new URL('assets/campus-v40/part-014.bin',location.href);
       const bytes=new Uint8Array(await (await cache.match(patch)).arrayBuffer());
       bytes[bytes.length-1]^=1;
       await cache.put(patch,new Response(bytes));
       const grove=new URL('assets/campus-v40/part-003.bin',location.href);
       const layer=new Uint8Array(await (await cache.match(grove)).arrayBuffer());
       layer[840]^=1;
       await cache.put(grove,new Response(layer));
     },root+part);
     requests.length=0;
     await p.reload({waitUntil:'domcontentloaded'});await ready();
     const blocks=requests.filter(url=>/campus-v40\/part-/.test(url));
     assert(blocks.some(url=>url.includes(part))&&blocks.length<5,'Unexpected repair downloads '+blocks.length);
     assert.equal(requests.filter(url=>url.includes('campus-v40/part-014.bin')).length,1);
     assert.equal(requests.filter(url=>url.includes('campus-v40/part-')).length,3);
     console.log('Damaged cache repaired, base parts downloaded',blocks.length);
   }
   if(local){
     await p.goto(root+'check-v21.html');await click('#check');
     await p.waitForFunction(()=>!document.querySelector('#check').disabled);
     assert((await p.inputValue('#result')).includes('五项资源和基础 3D 检查都已通过'));
   }
   assert.deepEqual(errors,[]);
   console.log(mobile?'Mobile':'Desktop','OK, travelled',at,'m');
 }finally{await browser.close();}
}
module.exports={serve,close:()=>server?.close()};
if(require.main===module)run().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>server?.close());

