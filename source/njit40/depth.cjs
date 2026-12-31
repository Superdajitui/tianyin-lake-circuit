// Run through the loopback test server. Only the local test build exposes qa.
const {chromium}=require('playwright-core'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {serve,close}=require('./browser.cjs');
async function run(){
 assert(!process.env.WEB_ROOT);
 const root=await serve();
 const browser=await chromium.launch({channel:process.platform==='win32'?'msedge':undefined,
   args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
 try{
   const p=await browser.newPage({viewport:{width:1080,height:680}});
   const errors=[];
   p.on('pageerror',e=>{errors.push(String(e));console.error(e);});
   p.on('console',m=>{if(m.type()==='error'&&!m.text().includes('Failed to load resource'))errors.push(m.text());});
   await p.goto(root+'index.html?v=40');
   await p.waitForFunction(()=>document.body.dataset.ready==='yes',null,{timeout:180000});
   await p.click('#choose-browse');
   await p.waitForFunction(()=>document.body.dataset.phase==='browse');
   const info=await p.evaluate(()=>{
     const {T,scene,camera,renderer,environment:e}=qa;
     const campus=e.campus,box=new T.Box3().setFromObject(campus);
     const particles=scene.children.filter(o=>o.material?.name.startsWith('Weather_'));
     const counts={};let candidate,maxHeight=-Infinity,err=0;
     for(const o of particles){
       const {material:m,geometry:g}=o;
       if(o.parent!==scene||o.renderOrder!==0||!m.depthTest||m.depthWrite||o.layers.mask!==1||
          !g.isInstancedBufferGeometry||!o.matrixWorld.equals(new T.Matrix4()))throw Error('Non-world particle '+o.name);
       const a=g.attributes.landing,b=g.attributes.motion;
       counts[o.name]=(counts[o.name]||0)+a.count;
       for(let i=0;i<a.count;i++){
         const x=a.getX(i),z=a.getZ(i),y=a.getY(i),top=a.getW(i);
         if(x<box.min.x||x>box.max.x||z<box.min.z||z>box.max.z||y>=top)throw Error('Outside campus');
         maxHeight=Math.max(top,maxHeight);
         err=Math.max(err,Math.abs(y-campus.userData.heightAt(x,z)));
         // Find an actual unmodified snow trajectory directly south of the library.
         if(o.name!=='Snow'||candidate||x< -155||x> -112||z<352||z>403||b.getY(i)<.52)continue;
         const age=b.getX(i),scale=b.getY(i),seed=b.getZ(i),h=(top-y)*(1-age);
         const phase=seed*31.4;
         if(y+h<8||y+h>17)continue;
         candidate={o,i,point:new T.Vector3(x-.104*h+Math.sin(phase)*(.32+scale*.64),y+h,
           z+.036*h+Math.cos(phase*.63)*(.32+scale*.64))};
       }
     }
     if(!candidate)throw Error('No library station '+JSON.stringify({counts,box}));
     const maps=[];
     for(const name of ['Asphalt','Curb','Sidewalk']){
       const m=scene.getObjectByName('Road_'+name).material;
       for(const tex of [m.map,m.normalMap,m.roughnessMap]){
         if(tex.wrapS!==T.RepeatWrapping||tex.wrapT!==T.RepeatWrapping||
            tex.minFilter!==T.LinearMipmapLinearFilter||tex.magFilter!==T.LinearFilter||
            tex.repeat.x!==1||tex.repeat.y!==1||tex.image.width!==1024||tex.image.height!==1024||
            tex.anisotropy!==Math.min(16,renderer.capabilities.getMaxAnisotropy()))throw Error('Sampler '+name);
         maps.push(tex.anisotropy);
       }
     }
     const tested=new Set();
     campus.traverse(o=>{
       if(!o.isMesh)return;
       const m=o.material;
       if(!(m.map&&m.normalMap&&m.roughnessMap&&m.metalnessMap&&o.geometry.attributes.uv))throw Error('Missing UV or texture '+o.name);
       for(const a of [m.map,m.normalMap,m.roughnessMap,m.metalnessMap]){
         if(a.colorSpace!==(a===m.map?T.SRGBColorSpace:T.NoColorSpace)||a.minFilter!==T.LinearMipmapLinearFilter||
          a.magFilter!==T.LinearFilter||!a.generateMipmaps||a.wrapS!==T.RepeatWrapping||a.wrapT!==T.RepeatWrapping||
          a.anisotropy!==Math.min(16,renderer.capabilities.getMaxAnisotropy())||a.image.width<1024||a.image.height<1024)
          throw Error('Invalid PBR sampler '+o.name+' '+a.name);
         tested.add(a);
       }
     });
     maps.push({textures:tested.size});
     // Stop regular redraws so the position and visibility are under test control.
     e.needsFrame=()=>false;
     qa.check={particles,candidate};
     return {counts,maxHeight,err,box,position:candidate.point,samplers:maps};
   });
   console.log('World samples',JSON.stringify(info));
   assert(info.err<.001&&Math.abs(info.maxHeight-info.box.max.y-9)<.001);
   for(const name of ['Petals','Leaves','Rain','Snow'])assert(info.counts[name]>0);
   for(const [name,season,weather,eye,at,fov] of [
      ['bridge-west','summer','clear',[-16,18,320],[1,0,303],42],
      ['bridge-east','spring','rain',[94,16,317],[77,0,301],42],
      ['bridge-deck','summer','clear',[25,2.5,300],[7,1,302.8],44],
      ['bridge-side','spring','clear',[12,2.4,326],[2,.1,303],37],
      ['street','summer','clear',[-84,32,367],[-70.83,.1,385.04],41],
      ['roof','summer','clear',[-39,29,5],[-18,20,-11],38],
      ['bay','spring','clear',[33.5,98,213],[33.5,0,141],46],
      ['faculty','summer','clear',[-41,6,17],[-20,10,-5],39],
      ['trees','spring','clear',[23,4.6,151],[-5,6,126],56],
      ['drain','summer','clear',[668.6,5.58,568.9],[666.75,4.22,570.22],40],
      ['crossing','spring','clear',[22.5,2.93,-126.7],[28,1.18,-124.13],45],
      ['library-snow','winter','snow',[-116,8,376],[-132,10,316],65],
      ['library-rain','spring','rain',[-116,8,376],[-132,10,316],65],
      ['canopy','spring','clear',[-93,6,350],[-107,5,330],57],
      ['leaves','autumn','clear',[-93,6,350],[-107,5,330],57]]){
     const data=await p.evaluate(([season,weather,eye,at,fov])=>{
       const {camera,scene,renderer,environment:e}=qa;
       camera.position.set(...eye);camera.lookAt(...at);camera.near=.15;camera.fov=fov;
       camera.updateProjectionMatrix();camera.updateMatrixWorld();
       e.density=1;e.choose(season,weather);e.last=0;
       qa.renderWeather(.0011);
       let t=performance.now();
       for(let i=0;i<72;i++)e.update(t+=250,.0011);
       renderer.render(scene,camera);
       return renderer.domElement.toDataURL('image/jpeg',.95);
     },[season,weather,eye,at,fov]);
     if(process.env.SHOTS)fs.writeFileSync(path.join(process.env.SHOTS,'web-'+name+'.jpg'),Buffer.from(data.split(',')[1],'base64'));
   }
   const orbitCheck=await p.evaluate(async()=>{
     const {camera,drawCampus,orbit,renderer}=qa;
     const {orbitZoom}=await import('./orbit-njit.mjs?r=40');
     Object.assign(orbit,{x:666.75,z:570.22,yaw:-.6,pitch:.433,distance:65});
     orbitZoom(.01);
     const t=performance.now();drawCampus();
     const bake=Math.round(performance.now()-t),height=camera.position.y;
     const src=renderer.domElement.toDataURL('image/jpeg',.94);
     Object.assign(orbit,{x:-171,z:248,yaw:0,pitch:.26});
     drawCampus();
     return {distance:orbit.distance,height,roofY:camera.position.y,src,bake};
   });
   if(process.env.SHOTS)fs.writeFileSync(path.join(process.env.SHOTS,'web-orbit.jpg'),Buffer.from(orbitCheck.src.split(',')[1],'base64'));
   delete orbitCheck.src;console.log('Close zoom',orbitCheck);
   assert(orbitCheck.height>5.4&&orbitCheck.height<7&&orbitCheck.roofY>24);
   const result=await p.evaluate(()=>{
     const {scene,camera,renderer,check:{particles,candidate:{o,i,point}}}=qa;
     const g=o.geometry,gl=renderer.getContext();
     for(const other of particles)other.visible=false;
     for(const attr of [g.attributes.landing,g.attributes.motion]){
       attr.copyAt(0,attr,i);attr.needsUpdate=true;
     }
     // Isolate the chosen real instance. Keep the stock shader, scene depth and draw order.
     g.instanceCount=1;
     o.material.uniforms.clockTime.value=0;o.material.uniforms.strength.value=1;
     const side=96;
     function sample(visible){
       o.visible=visible;
       renderer.render(scene,camera);
       const pixels=new Uint8Array(side*side*4);
       gl.readPixels((gl.drawingBufferWidth-side)>>1,(gl.drawingBufferHeight-side)>>1,side,side,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
       return pixels;
     }
     function changed(d,fov,eye=null){
       camera.fov=fov;camera.near=Math.max(.65,Math.abs(d)*.018);
       camera.position.copy(point);camera.position.z+=d;
       if(eye)camera.position.copy(eye);
       camera.lookAt(point);camera.updateProjectionMatrix();camera.updateMatrixWorld();
       const a=sample(false),b=sample(true);let count=0;
       for(let k=0;k<a.length;k+=4)
         if(Math.abs(a[k]-b[k])+Math.abs(a[k+1]-b[k+1])+Math.abs(a[k+2]-b[k+2])>9)count++;
       return count;
     }
     const hidden=changed(-215,12);
     qa.environment.campus.visible=false;
     const noBuilding=changed(-215,12);
     qa.environment.campus.visible=true;
     const visible=changed(35,42),near=changed(10,42);
     // Place a real crown between the camera and the same flake.
     const {T}=qa,transform=new T.Matrix4(),centre=new T.Vector3();
     let tree=null,shortest=Infinity;
     const eye=new T.Vector3();
     qa.environment.campus.traverse(m=>{
       if(!m.isInstancedMesh||!m.material.name.startsWith('Mat_Leaf_'))return;
       for(let j=0;j<m.count;j++){
         m.getMatrixAt(j,transform);
         centre.set(0,6.51,-.15).applyMatrix4(transform).applyMatrix4(m.matrixWorld);
         const d=centre.distanceTo(point);
         if(d>=shortest||d<6||centre.y<5)continue;
         shortest=d;tree=m;
         eye.copy(centre).sub(point).setLength(d+4).add(point);
       }
     });
     const treeHidden=changed(shortest+4,36,eye);
     tree.visible=false;
     const noCrown=changed(shortest+4,36,eye);
     tree.visible=true;
     return {hidden,noBuilding,visible,near,treeHidden,noCrown,tree:tree.name};
   });
   console.log('Changed framebuffer pixels',result);
   assert.equal(result.hidden,0);assert(result.noBuilding>0);assert(result.visible>2&&result.near>result.visible*5);
   assert.equal(result.treeHidden,0);assert(result.noCrown>0);
   assert.deepEqual(errors,[]);
 }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;}).finally(close);
