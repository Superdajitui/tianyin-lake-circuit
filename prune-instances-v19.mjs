import {Color,Matrix4} from './vendor/three.module.min.js';

// The V14 complete campus stores tree crowns in ordered instanced batches.
// Preflight every supplied batch before mutating any; never prune by a
// tolerant world-space approximation at runtime.
const done=new WeakMap();
function readConstraints(raw){
 if(!raw||typeof raw!=='object'||!Array.isArray(raw.groups)||raw.groups.length<1||raw.groups.length>100)throw Error('Invalid vegetation constraints');
 const seen=new Set();
 let total=0;
 const groups=raw.groups.map(g=>{
   if(!g||!/^v14_foliage_batch_(base|scenery)_\d{1,3}$/.test(g.node)||seen.has(g.node)
      || !Number.isInteger(g.expectedCount)||g.expectedCount<1||g.expectedCount>20000
      || !Array.isArray(g.drop)||g.drop.length<1||g.drop.length>=g.expectedCount)throw Error('Invalid vegetation batch');
   seen.add(g.node);
   const lookup=new Set();
   for(const id of g.drop){
    if(!Number.isInteger(id)||id<0||id>=g.expectedCount||lookup.has(id))throw Error('Invalid vegetation index');
    lookup.add(id);
   }
   total+=lookup.size;
   return {node:g.node,expectedCount:g.expectedCount,lookup};
 });
 if(raw.removedInstances!==total)throw Error('Vegetation count mismatch');
 return {groups,total,key:JSON.stringify(groups.map(g=>[g.node,g.expectedCount,...g.lookup]))};
}
export function applyInstancePruning(v14Root,constraints,lite=false){
 const p=readConstraints(constraints);
 if(lite)return {removed:0,groups:0,skipped:true};
 if(!v14Root||typeof v14Root.getObjectByName!=='function')throw Error('Missing vegetation root');
 const previous=done.get(v14Root);
 if(previous){
  if(previous.key!==p.key)throw Error('Vegetation constraints changed after adoption');
  return previous.result;
 }
 const jobs=p.groups.map(rule=>{
   const mesh=v14Root.getObjectByName(rule.node);
   if(!mesh?.isInstancedMesh||mesh.count!==rule.expectedCount
      ||mesh.instanceMatrix?.count<rule.expectedCount||typeof mesh.getMatrixAt!=='function'
      ||(mesh.instanceColor&&mesh.instanceColor.count<rule.expectedCount))throw Error('Vegetation asset mismatch: '+rule.node);
   return {mesh,lookup:rule.lookup};
 });
 const mat=new Matrix4(),rgb=new Color();
 for(const {mesh,lookup} of jobs){
   let n=0;
   for(let i=0;i<mesh.count;i++){
    if(lookup.has(i))continue;
    if(i!==n){
     mesh.getMatrixAt(i,mat);mesh.setMatrixAt(n,mat);
     if(mesh.instanceColor){mesh.getColorAt(i,rgb);mesh.setColorAt(n,rgb);}
    }
    n++;
   }
   mesh.count=n;mesh.instanceMatrix.clearUpdateRanges?.();
   mesh.instanceMatrix.addUpdateRange?.(0,n*mesh.instanceMatrix.itemSize);
   mesh.instanceMatrix.needsUpdate=true;
   if(mesh.instanceColor){
    mesh.instanceColor.clearUpdateRanges?.();
    mesh.instanceColor.addUpdateRange?.(0,n*mesh.instanceColor.itemSize);
    mesh.instanceColor.needsUpdate=true;
   }
   mesh.boundingBox=null;mesh.boundingSphere=null;
   mesh.computeBoundingBox?.();mesh.computeBoundingSphere?.();
 }
 const result={removed:p.total,groups:jobs.length,skipped:false};
 done.set(v14Root,{key:p.key,result});
 return result;
}
