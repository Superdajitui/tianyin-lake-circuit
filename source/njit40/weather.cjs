const {chromium}=require('playwright-core'),assert=require('node:assert/strict');
const {serve,close}=require('./browser.cjs');
const path=require('node:path'), mobile=process.argv.includes('mobile'), live=!!process.env.WEB_ROOT;
async function run(){
 const root=await serve();
 const browser=await chromium.launch({channel:process.platform==='win32'?'msedge':undefined,
  args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 try{
  const p=await browser.newPage({viewport:mobile?{width:390,height:844}:{width:1344,height:800},hasTouch:mobile,isMobile:mobile});
  const errors=[],assets=new Set();
  p.on('pageerror',e=>{errors.push(e.message);console.error(e);});
  p.on('console',m=>{if(m.type()==='error'&&!m.text().includes('Failed to load resource')){errors.push(m.text());console.error(m.text().slice(0,660));}});
  p.on('response',r=>{if(r.ok()&&r.url().includes('campus-v40/part-'))assets.add(new URL(r.url()).pathname.split('/').pop());});
  const click=sel=>mobile?p.tap(sel):p.click(sel);
  const shot=async name=>{if(process.env.SHOTS)await p.screenshot({path:path.join(process.env.SHOTS,(mobile?'phone-':'desk-')+name+'.jpg'),quality:93});};
  const phase=state=>p.waitForFunction(s=>document.body.dataset.phase===s,state,{timeout:100000});
  await p.goto(root+(mobile?'mobile.html':live?'':'index.html')+'?v=41',{waitUntil:'domcontentloaded',timeout:90000});
  await p.waitForFunction(()=>document.body.dataset.ready!=='loading',null,{timeout:950000});
  assert.equal(await p.getAttribute('body','data-campus'),'v40',await p.innerText('#load-status'));
  console.log('Ready, new assets',assets.size);
  assert.equal(assets.size,require('../../assets/campus-v40/manifest.json').parts.length);
  await click('#choose-browse');await phase('browse');
  if(mobile)await click('#season-toggle');
  for(const key of ['season','weather'])assert(await p.isChecked('#'+key+'-auto'));
  await p.selectOption('#campus-landmark','library');
  await shot('spring');
  if(!live){
   // Probe mid-transition and settling with a monotonically advancing animation clock.
   const rows=await p.evaluate(()=>{
    const {environment:e,camera,renderer,scene}=qa;
    const rows=[],base=.0011;
    let now=performance.now();
    const advance=n=>{for(let i=0;i<n;i++)e.update(now+=250,base);};
    e.setAuto('season',false);e.setAuto('weather',false);
    e.choose('summer','clear');advance(14);
    for(const season of ['spring','summer','autumn','winter']){
     for(const weather of ['clear','cloudy',season==='winter'?'snow':'rain']){
      e.choose(season,weather);advance(5);
      const mid=e.t;
      advance(8);
      const first=e.snow;
      advance(120);
      rows.push([season,weather,mid,e.t,e.current.power,e.wet,first,e.snow,
       scene.getObjectByName('Rain').visible,scene.getObjectByName('Snow').visible,
       scene.getObjectByName('Petals').visible,scene.getObjectByName('Leaves').visible]);
     }
    }
    e.setAuto('season',true);e.rotation.season.elapsed=e.rotation.season.period-.08;
    e.rotationAt=now;advance(1);e.setAuto('season',false);
    const rotated=e.season;
    advance(34);
    const autoExit=[e.weather,e.snow,e.current.snow,e.uniforms.swSnow.value];
    const manual=[];
    for(const s of ['summer','autumn','spring']){
      e.choose('winter','snow');advance(120);
      e.choose(s,'snow');advance(5);
      const mid=e.snow;advance(8);
      manual.push([e.weather,e.snow,e.current.snow,e.uniforms.swSnow.value,mid>0&&mid<1]);
    }
    e.choose('winter','snow');advance(60);e.choose('spring','snow');advance(2);
    e.choose('autumn','rain');advance(14);
    const interrupted=[e.snow,e.current.snow,e.uniforms.swSnow.value];
    e.choose('spring','clear');advance(125);e.last=0;
    e.setAuto('season',true);e.setAuto('weather',true);e.rotationAt=performance.now();
    return {rows,rotated,manual,autoExit,interrupted};
   });
   assert.equal(rows.rotated,'spring');
   assert.deepEqual(rows.autoExit,['clear',0,0,0]);
   assert.deepEqual(rows.interrupted,[0,0,0]);
   for(const exit of rows.manual)assert.deepEqual(exit,['clear',0,0,0,true]);
   for(const [s,w,mid,t,power,wet,first,snow,rain,flakes,petals,leaves] of rows.rows){
    assert(mid>0&&mid<1&&t===1&&power>0);
    assert.equal(rain,w==='rain');assert.equal(flakes,w==='snow');
    assert.equal(petals,s==='spring');assert.equal(leaves,s==='autumn');
    if(w==='snow')assert(snow>first&&snow>.96);
    if(w==='rain')assert(wet>.98);
   }
   console.log('12 valid combinations, manual, interrupted and automatic snow exit passed');
  }
  for(const [s,w] of [['summer','clear'],['autumn','cloudy'],['autumn','clear'],['spring','rain'],['winter','snow']]){
   await click('[data-season='+s+']');
   assert(!await p.isChecked('#season-auto'));
   assert.equal(await p.isVisible('[data-weather=snow]'),s==='winter');
   assert.equal(await p.isDisabled('[data-weather=snow]'),s!=='winter');
   assert.equal(await p.isVisible('[data-weather=rain]'),s!=='winter');
   assert.equal(await p.locator('[data-weather]:visible').count(),3);
   await click('[data-weather='+w+']');
   assert(!await p.isChecked('#weather-auto'));
   if(!live)await p.waitForFunction(()=>qa.environment.t===1);
   else await p.waitForTimeout(3700);
   if(w==='snow')await p.waitForTimeout(6800);
   assert.equal(await p.getAttribute('[data-season='+s+']','aria-pressed'),'true');
   assert.equal(await p.getAttribute('[data-weather='+w+']','aria-pressed'),'true');
   await shot(s+'-'+w);
   if(!live)console.log(s,w,await p.evaluate(()=>({wet:qa.environment.wet,snow:qa.environment.snow,stats:qa.renderer.info.render})));
  }
  await click('#season-auto');assert(await p.locator('#season-auto').isChecked());await click('#season-auto');
  await p.locator('#particle-density').fill('0');
  await p.waitForFunction(()=>document.getElementById('density-value').textContent==='0%');
  if(!live)await p.waitForFunction(()=>!qa.scene.getObjectByName('Snow').visible);
  await p.locator('#particle-density').fill('88');await click('#season-toggle');
  assert(!await p.isVisible('#season-settings'));
  await p.selectOption('#campus-landmark','bay');await shot('lake-snow');
  await click('#switch-experience');await phase('brief');
  await p.waitForFunction(()=>!document.getElementById('enter-drive').disabled,null,{timeout:160000});
  await click('#enter-drive');await phase('drive');
  await click('#race-more');await click('#drive-weather');
  await shot('race-weather');
  await click('[data-season=spring]');
  assert.equal(await p.getAttribute('[data-weather=clear]','aria-pressed'),'true');
  assert(!await p.isVisible('[data-weather=snow]'));
  assert.equal(await p.textContent('.sw-state'),'春 · 晴');
  assert(await p.isVisible('#season-settings'));await click('[data-weather=rain]');
  await click('#season-toggle');
  await p.waitForTimeout(3850);
  await shot('race-rain');
  await click('#race-more');await click('#drive-browse');await phase('browse');
  if(mobile)await click('#season-toggle');
  assert.equal(await p.getAttribute('[data-weather=rain]','aria-pressed'),'true');
  if(mobile){
    for(const [width,height] of [[320,580],[844,390],[568,320]]){
     await p.setViewportSize({width,height});
     const rect=await p.locator('#season-panel').boundingBox();
     assert(rect.x>=0&&rect.y>=0&&rect.x+rect.width<=width+1&&rect.y+rect.height<=height+1);
     await shot('weather-'+width);
    }
  }
  assert.deepEqual(errors,[]);
  console.log('Season UI, density, driving, return passed');
 }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;}).finally(close);
