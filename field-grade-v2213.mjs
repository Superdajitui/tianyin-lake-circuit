// Low grass shoulder beside the real northern track/oval footpath. V22.12
// protected cuts remain in place; this replaces only its new terrain.
import grade from './field-grade-data-v2213.mjs';
const applied=new WeakMap();
export function applyFieldGradeV2213(T,scenes,lite){
 if(applied.has(scenes))return applied.get(scenes);
 const d=grade[lite?'lite':'full'];
 const roots=scenes.flatMap(s=>[s?.getObjectByName('v2212_continuous_verge')]).filter(Boolean);
 if(roots.length!==1)throw Error('field grade source not present');
 const ob=roots[0],g=ob.geometry,p=g.attributes.position,ix=g.index;
 if(p.count!==d.size[0]||ix?.count!==d.size[1]||d.omitIndices!==180||g.groups.length)throw Error('field grade source topology mismatch');
 const C=g.clone(),P=C.attributes.position,F=ix.array.slice(0,-d.omitIndices);
 let last=-1;
 for(const [i,before,after]of d.changes){
  if(!Number.isSafeInteger(i)||i<=last||i>=P.count||Math.abs(P.getY(i)*1000-before)>.1||
    !Number.isInteger(after)||after< -3500||after>2200||Math.abs(after-before)>1501)throw Error('field grade baseline altitude mismatch');
  P.setY(i,after*.001);last=i;
 }
 C.setIndex(new T.BufferAttribute(F,1));P.needsUpdate=true;C.computeVertexNormals();C.computeBoundingSphere();C.computeBoundingBox();
 ob.geometry=C;
 const result={removedWalls:d.removedWalls,changedVertices:d.changedVertices,maxLower:d.maxLower,medianGradeNear:d.medianGradeNear};
 applied.set(scenes,result);return result;
}
