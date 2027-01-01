// From the project root: node source/njit41/entry.cjs [mobile]
// Set WEB_ROOT to a Pages URL ending in / for a real deployment smoke test.
const {chromium}=require('playwright-core'),assert=require('node:assert/strict');
const {serve,close}=require('../njit40/browser.cjs');
const path=require('node:path'),mobile=process.argv.includes('mobile'),live=!!process.env.WEB_ROOT;
async function run(){
 const base=await serve(),url=base+(mobile?'mobile.html':live?'':'index.html')+'?v=41.1';
 const browser=await chromium.launch({channel:process.platform==='win32'?'msedge':undefined,
   args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 try{
   const screen=mobile?{width:390,height:844}:{width:1440,height:900};
   const p=await browser.newPage({viewport:screen,hasTouch:mobile,isMobile:mobile});
   p.setDefaultTimeout(75000);
   const errors=[],requests=new Set();
   p.on('pageerror',e=>{errors.push(e.message);console.error(e.message);});
   p.on('response',r=>{if(r.ok()&&/campus-v40\/part-/.test(r.url()))requests.add(new URL(r.url()).pathname);});
   const click=s=>mobile?p.tap(s):p.click(s);
   const phase=s=>p.waitForFunction(s=>document.body.dataset.phase===s,s);
   const shot=async name=>{
     if(process.env.SHOTS)await p.screenshot({path:path.join(process.env.SHOTS,(mobile?'phone-':'desk-')+name+'.png')});
   };
   const ready=async()=>{
     await p.waitForFunction(()=>document.body.dataset.ready!=='loading',null,{timeout:live?950000:180000});
     assert.equal(await p.getAttribute('body','data-ready'),'yes',await p.innerText('#load-status'));
     await phase('choice');
     await p.waitForFunction(()=>+getComputedStyle(document.getElementById('experience-choice')).opacity>.995);
   };
   const toggles=async(s,w)=>{
     assert.equal(await p.isChecked('#season-auto'),s);
     assert.equal(await p.isChecked('#weather-auto'),w);
   };
   await p.addInitScript(()=>{
     window.progressLog=[];window.stages=new Set();
     const watch=new MutationObserver(()=>{
       const bar=document.getElementById('load-progress'),status=document.getElementById('load-status');
       if(!bar||!status)return;
       window.stages.add(status.textContent);
       const list=window.progressLog;
       if(!list.length||list.at(-1).value!==bar.value)
         list.push({value:bar.value,time:performance.now(),campus:document.body.dataset.campus});
       if(document.body.dataset.phase==='choice'&&!window.chosenAt)window.chosenAt=performance.now();
     });
     watch.observe(document,{subtree:true,attributes:true,attributeFilter:['value','data-phase'],childList:true});
   });
   let release;
   if(!live){
     const gate=new Promise(resolve=>release=resolve);
     await p.route('**/campus-v40/part-035.bin',async r=>{await gate;await r.continue();},{times:1});
   }
   const watch=setInterval(()=>console.log('Verified files received',requests.size),30000);
   watch.unref();
   const start=Date.now();
   await p.goto(url,{waitUntil:'domcontentloaded',timeout:90000});
   if(!live){
     await p.waitForFunction(()=>document.getElementById('load-progress').value>26);
     await shot('progress');
     await p.waitForFunction(()=>document.getElementById('load-progress').value>79);
     await p.waitForTimeout(750);
     assert.equal(await p.getAttribute('body','data-ready'),'loading');
     assert(!await p.isVisible('#choose-browse'));
     assert(await p.evaluate(()=>document.getElementById('load-progress').value<81));
     release();
   }
   await ready();clearInterval(watch);
   console.log('Real model ready',requests.size,'blocks',(Date.now()-start)/1000,'seconds');
   const log=await p.evaluate(()=>({history:progressLog,stages:[...window.stages],chosenAt}));
   assert(log.history.length>6);
   assert(log.history.every(({value},i,L)=>i===0||L[i-1].value<=value));
   assert.equal(log.history.at(-1).value,100);
   assert.equal(log.history.at(-1).campus,'v40');
   assert(log.chosenAt-log.history.at(-1).time>=290);
   assert(log.stages.some(s=>s.includes('材质')));
   assert(log.stages.some(s=>s.includes('四季')));
   console.log('Monotonic progress',log.history.length,'samples, completion to choice',Math.round(log.chosenAt-log.history.at(-1).time),'ms');
   await toggles(true,true);
   await shot('cover');
   assert.equal(await p.getByRole('button',{name:'驶上赛道'}).count(),1);
   if(!live){
     const sizes=mobile?[[320,568],[375,667],[430,932],[568,320],[844,390],[390,844]]:
       [[2560,1080],[1920,1080],[1280,720],[1024,768],[768,1024],[820,645],[1366,768],[1440,900]];
     for(const [width,height] of sizes){
       await p.setViewportSize({width,height});
       const inside=await p.evaluate(()=>{
         const rect=id=>document.getElementById(id).getBoundingClientRect();
         const a=rect('choose-browse'),b=rect('choose-drive');
         const overlay=document.getElementById('entrance');
         return overlay.scrollHeight<=innerHeight+1&&overlay.scrollWidth<=innerWidth+1&&a.top>0&&
           b.right<=innerWidth&&b.bottom<=innerHeight&&
           (innerWidth<=680&&innerHeight>innerWidth?b.top>a.bottom:b.left>a.right);
       });
       assert(inside,'Unexpected layout '+width+'x'+height);
     }
   }
   if(mobile)await click('#choose-browse');
   else{
     await p.keyboard.press('Tab');
     assert.equal(await p.evaluate(()=>document.activeElement.id),'choose-browse');
     await p.keyboard.press('Enter');
   }
   await phase('browse');
   assert(await p.evaluate(()=>document.getElementById('entrance').inert));
   await p.waitForSelector('#entrance',{state:'hidden'});
   if(mobile)await click('#season-toggle');
   await toggles(true,true);
   await shot('defaults');
   await click('[data-season=spring]');await toggles(false,true);
   await click('#season-auto');await toggles(true,true);
   await click('[data-weather=clear]');await toggles(true,false);
   await click('#weather-auto');await toggles(true,true);
   if(!live){
     const result=await p.evaluate(()=>{
       const e=qa.environment,{season,weather}=e.rotation;
       const base=.001;
       // Step real manager time at 4 Hz. No changes to production periods.
       const now=performance.now();let t=now;
       const advance=seconds=>{for(let i=0;i<seconds*4;i++)e.update(t+=250,base);};
       e.last=t;e.rotationAt=t;
       season.elapsed=weather.elapsed=0;
       const states=[];
       for(let i=0;i<12;i++){
         states.push(e.season+'/'+e.weather);
         advance(40);
       }
       const before=e.snow;
       advance(4);const mid=e.snow;
       advance(5);
       const after=[e.season,e.weather,e.current.snow,e.snow,e.uniforms.swSnow.value,qa.scene.getObjectByName('Snow').visible];
       e.density=0;e.wet=0;e.dirty=false;
       const idle=[e.needsFrame(t+1000),e.needsFrame(t+32000)];
       e.rotationAt=null;e.last=0;e.phase('brief');
       advance(180);const frozen=[e.season,e.weather,season.elapsed,weather.elapsed];
       e.phase('browse');e.rotationAt=performance.now();e.last=0;
       return {states,before,mid,after,idle,frozen};
     });
     const expected=['spring','summer','autumn','winter'].flatMap(s=>[s+'/clear',s+'/cloudy',s+(s==='winter'?'/snow':'/rain')]);
     assert.deepEqual(result.states,expected);
     assert(result.before>.9&&result.mid>0&&result.mid<result.before);
     assert.deepEqual(result.after,['spring','clear',0,0,0,false]);
     assert.deepEqual(result.idle,[false,true]);
     assert.deepEqual(result.frozen,['spring','clear',9,9]);
     console.log('Full automatic year, snow melt, idle clock and suspended briefing verified');
   }
   await click('[data-season=winter]');await toggles(false,true);
   await click('[data-weather=snow]');await toggles(false,false);
   await click('[data-season=spring]');
   assert(!await p.isVisible('[data-weather=snow]'));
   assert.equal(await p.getAttribute('[data-weather=clear]','aria-pressed'),'true');
   await click('#back-home');await phase('choice');
   await p.emulateMedia({reducedMotion:'reduce'});
   if(mobile)await click('#choose-drive');
   else{
     await p.focus('#choose-browse');
     await p.keyboard.press('Tab');
     assert.equal(await p.evaluate(()=>document.activeElement.id),'choose-drive');
     await p.keyboard.press('Enter');
   }
   await phase('brief');
   assert(await p.isHidden('#entrance'));
   await click('#cancel-race');await phase('choice');
   await click('#choose-drive');await phase('brief');
   await p.waitForFunction(()=>!document.getElementById('enter-drive').disabled,null,{timeout:180000});
   await click('#enter-drive');await phase('drive');
   await click('#race-more');await click('#drive-weather');
   await toggles(false,false);
   await click('#weather-auto');await toggles(false,true);
   await click('#season-toggle');
   await click('#race-more');await click('#drive-browse');await phase('browse');
   await toggles(false,true);
   requests.clear();const warm=Date.now();
   await p.reload({waitUntil:'domcontentloaded'});await ready();
   await toggles(true,true);
   console.log('Warm reload',(Date.now()-warm)/1000,'seconds',requests.size,'blocks transferred');
   assert.deepEqual(errors,[]);
   console.log(mobile?'Touch':'Keyboard','choice, manual overrides, both modes, return, reduced motion, reload OK');
 }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;}).finally(close);
