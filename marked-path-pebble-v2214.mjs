// This old V9 gravel chunk floated about 16cm above the actual V227 footpath.
// Delete its connected 140 faces only; keep both other gravel chunks and the two
// verified rooted shrubs. Lite never loads the original scenery batch.
const plan={"name":"static_8_2_-1","first":140,"end":280,"vertices":489,"indices":1260,"anchors":[139,140,159,218,279,280],"signature":[159,161,162,163,164,165,175,177,178,252,253,254,322,324,325,326,327,328]};
export function clearMarkedPathPebbleV2214(T,layers,lite){
 if(lite){document.body.dataset.markedProps='lite-native';return 0;}
 const m=layers.scenery?.getObjectByName(plan.name),g=m?.geometry;
 if(!m?.isMesh||!m.visible||m.material?.name!=='v9_gravel'||g?.attributes?.position?.count!==plan.vertices||
    g.index?.count!==plan.indices||g.groups.length!==0)throw Error('Marked pebble scenery layout mismatch');
 for(let j=0;j<plan.anchors.length;j++)for(let k=0;k<3;k++){
  if(g.index.getX(plan.anchors[j]*3+k)!==plan.signature[j*3+k])throw Error('Marked pebble triangle layout mismatch');
 }
 const out=[];
 for(let j=0;j<g.index.count;j+=3){
  const face=j/3;
  if(face<plan.first||face>=plan.end)out.push(g.index.getX(j),g.index.getX(j+1),g.index.getX(j+2));
 }
 const next=g.clone().setIndex(out);
 const box=new T.Box3(),p=new T.Vector3();
 for(const i of out)box.expandByPoint(p.fromBufferAttribute(next.attributes.position,i));
 next.boundingBox=box;next.boundingSphere=box.getBoundingSphere(new T.Sphere());
 m.geometry=next;document.body.dataset.markedProps='v2214';
 return plan.end-plan.first;
}
