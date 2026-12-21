// Trims the 20 open vertical sides left after the older V13 grass
// cap was cut. Underlying original road/grass and all remaining caps
// stay intact. The current lite scene never loaded this old extrusion.
const plan={"v":3759,"i":5757,"f":[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19],"expected":[2,4,7,2,7,11,5,14,16,5,16,8,13,18,21,13,21,15,19,25,27,19,27,22,24,29,32,24,32,26,30,35,38,30,38,33,36,42,45,36,45,39,41,48,51,41,51,44,47,54,60,47,60,50,53,1,10,53,10,59]};
export function applyOrphanShelfSidesV2213(T,layers,lite){
 if(lite){document.body.dataset.orphanShelfSides='lite-native';return 0;}
 const m=layers.v13?.getObjectByName('v13_trim_finish_v12_verge_repair'),g=m?.geometry;
 if(!m?.isMesh||!m.visible||g?.attributes?.position?.count!==plan.v||g.index?.count!==plan.i||g.groups.length||
    m.material?.name!=='grass3_v13')throw Error('Old terrain shelf mesh mismatch');
 if(!plan.expected.every((value,j)=>g.index.getX(j)===value))throw Error('Old terrain shelf wall layout mismatch');
 const cut=new Set(plan.f),out=[];
 for(let i=0;i<g.index.count;i+=3){
  if(!cut.has(i/3))out.push(g.index.getX(i),g.index.getX(i+1),g.index.getX(i+2));
 }
 const replacement=g.clone().setIndex(out);
 m.geometry=replacement;
 document.body.dataset.orphanShelfSides='v2213';return plan.f.length;
}
