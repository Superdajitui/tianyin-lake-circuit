const {chromium}=require('playwright-core'),http=require('http'),fs=require('fs'),path=require('path');
const assert=require('node:assert/strict');
const [, ,mode='full',prefix='v33',...views]=process.argv;
if(!views.length)views.push('plaza','crossing','zhixin','dining','gallery','parcel','teaching','courts','bay','terrace','library','stacks','design','art','causeway','lakeplan','promenade','sportsplan','gym','arena','trackside','stadium','stands','ribs','backstand','pavilion','gate1','gate2','gate3','gate4','gate5','ring','north','east','north12','nstreet','cuidining','runone','runtwo','shops','clinic','bridge','business','info','wenli','westlabs','baselab','skywalk','admin','annex','libne','libnw','libse','underbridge','monitor','eastroads','eastbend','skyplan','skynight','standfront','artstep','artdrive','artsite','lakecourt','lakeroofs','runpair','runangle','southhall','bellsteps','bell','classwest','classeast','portico','labhill','trackbank','trackfork','civil','artfront','bellside','linkeast','linkwest','arenanorth','arenasouth','solar','eng6','wenlisouth','wenliwest','gymfront','gymturn','classaxis','classtower','classwalk','bellopen','training','northstair','energy','northcourt','eastcourt','southstair','southwalk','bayfront','southcourt','trainingback','southdown','southside','southlink','hallaxis','bellrails','trainingplan','hallplan','zoom','pan');
const server=http.createServer((req,res)=>{
 const f=path.resolve('.'+req.url.split('?')[0]);
 if(!f.startsWith(process.cwd()+path.sep)||!fs.existsSync(f)||!fs.statSync(f).isFile()){console.log('missing',f);return res.writeHead(404).end();}
 res.setHeader('Content-Type',f.endsWith('js')?'text/javascript':f.endsWith('css')?'text/css':f.endsWith('html')?'text/html':'application/octet-stream');
 if(f.endsWith('app-campus-v33.mjs'))return res.end(fs.readFileSync(f,'utf8').replace('renderer.render(scene,camera);','window.__test={scene,camera,renderer,campus,racing};renderer.render(scene,camera);'));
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
 assert(!/[?&](lite|gpu)=/.test(p.url()));
 assert.equal(await p.locator('#campus-landmark option[value^=gate]').count(),5);
 assert.equal(await p.locator('#campus-landmark option:not([disabled])').count(),110);
 assert(!(await p.locator('body').textContent()).match(/轻量3D|兼容3D|查看旧版赛道近景/));
 await p.click('#choose-browse');
 assert.equal(await p.getAttribute('body','data-campus'),'v33');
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
     const ranges=[];
     if(big>w*h*.0005){
       const indices=[];
       for(let i=0;i<a.length;i+=4)if(Math.abs(a[i]-b[i])>12||Math.abs(a[i+1]-b[i+1])>12)indices.push(i>>2);
       for(const j of [.03,.45,.9]){
         const i=indices[Math.floor(j*indices.length)];
         ranges.push([i%w,h-Math.floor(i/w),a[4*i],a[4*i+1],a[4*i+2],b[4*i],b[4*i+1],b[4*i+2]]);
       }
     }
     return {w,h,count,big,...(ranges.length?{ranges}:{})};
    });
    console.log(name,result);
    assert.equal(await p.getAttribute('body','data-phase'),name==='drive'?'drive':'browse');
    if(name!=='drive')assert(result.big<result.w*result.h*.0005);
    if(name==='gymfront'||name==='classaxis'){
      const edges=await p.evaluate(key=>{
        const {camera}=window.__test;
        function locate(u,v,h){return [290+(u-v)/Math.SQRT2,468-(u+v)/Math.SQRT2,h];}
        const ends=key==='gymfront'?[locate(-31,40,21),locate(35.88,57.176,1.6)]:
          [[-46.01,355.3,21.1],[15.01,355.3,21.1]];
        return ends.map(([x,y,h])=>camera.position.clone().set(x+49,h,265-y).project(camera).x);
      },name);
      assert(edges.every(x=>Math.abs(x)<.994),'Facade outside the frame at '+name+' ('+edges.join(', ')+')');
    }
    if(name==='bellside'){
      const eye=await p.evaluate(()=>window.__test.camera.position.x-49);
      assert(eye<5.8 && eye>2.6,'The pavilion camera must stay outside the east stair core');
    }
    if(['arena','ribs','backstand','stands','trackside','lakeplan','causeway','sportsplan'].includes(name)){
      const view=await p.evaluate(()=>{
        const {camera}=window.__test;
        const {x,y,z}=camera.position;
        return [x-49,265-z,y];
      });
      const [east,north]=view;
      if(name==='arena')assert(east<225&&east>200&&north<415&&north>380,'Expected a view from the south');
      if(name==='ribs')assert(east>100&&east<110&&north>530&&north<571,'Expected the ascent from the south');
      if(name==='backstand'){
        // Portrait framing backs away from the terrace, so test the projected endpoints.
        assert(east<100,'Expected a view from west of the stand');
        const inside=await p.evaluate(()=>{
          const {camera}=window.__test;
          return [[105,531,-.91],[105,675,-.91],[107,603,4],[137,603,17]].every(([east,north,h])=>{
            const pos=camera.position.clone().set(east+49,h,265-north).project(camera);
            return Math.max(Math.abs(pos.x),Math.abs(pos.y))<.98&&Math.abs(pos.z)<1;
          });
        });
        assert(inside,'Both approaches and the canopy must be in frame');
      }
      if(name==='stands')assert(east>145&&north>595,'View must face the west stand from the field');
      if(name==='trackside')assert(east>160&&east<230&&north>585,'Expected a viewpoint on the field');
      if(name==='causeway')assert(north<-450);
      if(name==='lakeplan')assert(Math.abs(east+10)<1&&north<-361);
      if(name==='sportsplan')assert(Math.abs(east-226)<1&&north<542);
    }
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
 await p.keyboard.down('ArrowUp');
 await p.waitForFunction(()=>Number(document.getElementById('speed').innerText)>4,null,{timeout:20000});
 await p.keyboard.up('ArrowUp');
 assert(Number(await p.locator('#speed').innerText())>0,'Acceleration is not reflected by the speedometer');
 await p.click('#race-more');await p.click('#drive-browse');await snap('back');
 const host='http://127.0.0.1:'+server.address().port;
 await p.goto(host+'/check-v21.html?v=33');
 await p.click('#check');
 await p.waitForFunction(()=>document.querySelector('#check-status').textContent.includes('检查完成'));
 assert((await p.locator('#check-status').innerText()).includes('4 项资源均通过'),await p.inputValue('#result'));
 console.log('4 resources OK');
 // Exercise an interrupted reload with one corrupt part in this test context.
 const expected=await p.evaluate(async()=>{
   const root=new URL('./assets/campus-v33/',location.href);
   const {parts}=await (await fetch(new URL('manifest.json',root))).json();
   const store=await caches.open('tianyin-verified-blocks-v214');
   const urls=parts.map(([name])=>new URL(name,root).href);
   const saved=new Set((await store.keys()).map(r=>r.url));
   if(!urls.every(u=>saved.has(u)))throw Error('Not all verified campus parts were cached');
   await store.put(urls[0],new Response(new Uint8Array(parts[0][1])));
   await store.delete(urls[1]);
   return urls.slice(0,2);
 });
 const reloaded=[];
 p.on('request',r=>{if(r.url().includes('/campus-v33/part-'))reloaded.push(r.url())});
 await p.goto(host+'/index.html?v=33&spot=southstair&lite=1&gpu=compat');
 await p.waitForSelector('body[data-phase=browse]',{timeout:75000});
 assert(p.url().endsWith('?v=33&spot=southstair'));
 await snap('link');
 assert.deepEqual(reloaded.sort(),expected.sort(),'Only missing or damaged parts should be fetched');
 console.log('Verified part reuse and repair OK');
 if(errors.length)throw Error(errors.join(';'));
 }catch(e){console.log(await p.locator('body').innerText());throw e}finally{await b.close();server.close()}
})().catch(e=>{console.error(e);process.exit(1)})
