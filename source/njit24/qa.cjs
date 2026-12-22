const {chromium}=require('playwright-core'),http=require('http'),fs=require('fs'),path=require('path');
const assert=require('node:assert/strict');
const [, ,mode='full',prefix='v24',...views]=process.argv;
if(!views.length)views.push('library','bay','courts','north','east','stadium','gym','causeway','zoom','pan');
const server=http.createServer((req,res)=>{
 const f=path.resolve('.'+req.url.split('?')[0]);
 if(!f.startsWith(process.cwd()+path.sep)||!fs.existsSync(f)||!fs.statSync(f).isFile()){console.log('missing',f);return res.writeHead(404).end();}
 res.setHeader('Content-Type',f.endsWith('js')?'text/javascript':f.endsWith('css')?'text/css':f.endsWith('html')?'text/html':'application/octet-stream');
 if(f.endsWith('app-campus-v24.mjs'))return res.end(fs.readFileSync(f,'utf8').replace('renderer.render(scene,camera);','window.__test={scene,camera,renderer,campus,racing};renderer.render(scene,camera);'));
 res.setHeader('Content-Length',fs.statSync(f).size);fs.createReadStream(f).pipe(res);
}).listen(0,'127.0.0.1');
(async()=>{
 const mobile=mode==='mobile';
 const b=await chromium.launch({channel:process.platform==='win32'?'msedge':undefined,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 const p=await b.newPage({hasTouch:mobile,isMobile:mobile,viewport:mobile?{width:412,height:860}:{width:1180,height:760}});
 const errors=[];
 p.on('pageerror',e=>{errors.push(e.message);console.log('ERR',e.message)});p.on('console',m=>{if(m.type()==='error'||m.type()==='warning'&&!m.text().includes('stall'))console.log(m.text().slice(0,220))});
 try{
 await p.goto('http://127.0.0.1:'+server.address().port+'/'+(mobile?'mobile':'index')+'.html?lite='+(mode==='full'?'0':'1')+(mobile?'&gpu=compat':''));
 await p.waitForSelector('#choose-browse',{timeout:75000});
 await p.click('#choose-browse');
 async function snap(name){
    await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))));
    const result=await p.evaluate(()=>{
     const {scene,camera,renderer,campus,racing}=window.__test;
     const gl=renderer.getContext();
     const w=gl.drawingBufferWidth,h=gl.drawingBufferHeight;
     const live=document.body.dataset.phase==='drive';
     if(campus.visible===live||racing.visible!==live)throw Error('Scene separation failed');
     if(live)return 'drive';
     const meshes=[];
     campus.traverseVisible(o=>{if(o.isMesh)meshes.push(o)});
     if(meshes.filter(m=>m.name==='Terrain').length!==1||meshes.some(m=>!m.material.depthWrite||m.material.transparent))throw Error('Unexpected overlay');
     function read(sign){
       meshes.forEach((m,i)=>m.renderOrder=sign*(i+1));
       renderer.render(scene,camera);
       const out=new Uint8Array(w*h*4);
       gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,out);
       return out;
     }
     const a=read(1),b=read(-1);
     meshes.forEach(m=>m.renderOrder=0);
     let count=0,big=0;
     for(let i=0;i<a.length;i+=4){
       const d=Math.max(...[0,1,2].map(k=>Math.abs(a[i+k]-b[i+k])));
       if(d>0)count++;
       if(d>12)big++;
     }
     return {w,h,count,big};
    });
    console.log(name,result);
    assert.equal(await p.getAttribute('body','data-phase'),name==='drive'?'drive':'browse');
    if(name!=='drive')assert(result.big<result.w*result.h*.0005);
    if(process.env.NJIT_CAPTURE)await p.screenshot({path:path.join(process.env.NJIT_CAPTURE,prefix+'-'+name+'.jpg'),quality:93,timeout:25000});
 }
 await snap('all');
 for(const name of views){
    if(name==='home')await p.click('[data-orbit=home]');
    else if(name==='zoom')await p.click('[data-orbit=in]');
    else if(name==='pan'){await p.mouse.move(310,310);await p.mouse.down();await p.mouse.move(400,345,{steps:5});await p.mouse.up();}
    else await p.selectOption('#campus-landmark',name);
    await snap(name);
 }
 await p.click('#switch-experience');await snap('drive');
 await p.keyboard.down('ArrowUp');await p.waitForTimeout(1200);await p.keyboard.up('ArrowUp');
 assert(Number(await p.locator('#speed').innerText())>0,'Acceleration is not reflected by the speedometer');
 await p.click('#race-more');await p.click('#drive-browse');await snap('back');
 if(errors.length)throw Error(errors.join(';'));
 }catch(e){console.log(await p.locator('body').innerText());throw e}finally{await b.close();server.close()}
})().catch(e=>{console.error(e);process.exit(1)})