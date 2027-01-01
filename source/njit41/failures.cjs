// Local only. Exercise real loader failures. The idle deadline alone is accelerated.
const {chromium}=require('playwright-core'),assert=require('node:assert/strict');
const {serve,close}=require('../njit40/browser.cjs');
const path=require('node:path');
async function run(){
 if(process.env.WEB_ROOT)throw Error('Use the local test server for fault injection');
 const base=await serve();
 const b=await chromium.launch({channel:process.platform==='win32'?'msedge':undefined,
   args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 try{
   const p=await b.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
   const root=base+'mobile.html';
   const go=()=>p.goto(root,{waitUntil:'domcontentloaded',timeout:60000});
   const result=async expected=>{
     await p.waitForFunction(()=>document.body.dataset.ready!=='loading',null,{timeout:140000});
     const label=await p.textContent('#load-status');
     assert.equal(await p.getAttribute('body','data-ready'),'error',label);
     assert(label.includes(expected),label);
     assert(await p.isHidden('#experience-choice'));
     assert(await p.isVisible('#start'));
     assert.equal(await p.textContent('#start'),'重新加载');
     assert(await p.isHidden('#load-progress'));
     console.log(label);
   };
   await p.route('**/app-njit.mjs*',r=>r.abort(),{times:1});
   await go();await result('未能启动');
   await p.route('**/campus-v40/manifest.json*',r=>r.fulfill({json:{version:0}}),{times:1});
   await go();await result('校园模型');
   await p.route('**/campus-v40/probe.jpg',r=>r.fulfill({status:200,body:'not a jpeg'}),{times:1});
   await go();await result('贴图');
   assert((await p.inputValue('#boot-report')).length>20);
   if(process.env.SHOTS)await p.screenshot({path:path.join(process.env.SHOTS,'phone-error.png')});
   // Stall the manifest before the first verified byte.
   await p.route('**/boot-stages-v214.mjs*',async r=>{
     const data=await r.fetch();
     const text=(await data.text()).replace('const {idleMs,hardMs}=deadlineMs;','const idleMs=380,hardMs=8000;');
     await r.fulfill({response:data,body:text});
   },{times:1});
   let release;
   const hold=new Promise(resolve=>release=resolve);
   await p.route('**/campus-v40/manifest.json*',async r=>{await hold;await r.continue().catch(()=>{});},{times:1});
   await go();await result('超时');release();
   await p.waitForTimeout(680);await result('超时');
   await p.addInitScript(()=>{
     if(sessionStorage.getItem('broken')!=='1')return;
     sessionStorage.removeItem('broken');
     const decode=window.createImageBitmap;
     window.createImageBitmap=function(...args){
       window.createImageBitmap=decode;
       return Promise.reject(new Error('Failed embedded texture'));
     };
   });
   await p.evaluate(()=>sessionStorage.setItem('broken','1'));
   await go();await result('贴图');
   await p.tap('#start');
   await p.waitForFunction(()=>document.body.dataset.ready==='yes',null,{timeout:140000});
   assert(await p.isVisible('#choose-browse')&&await p.isVisible('#choose-drive'));
   console.log('Retry to real campus OK');
 }finally{await b.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;}).finally(close);
