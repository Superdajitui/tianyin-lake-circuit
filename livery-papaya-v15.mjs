// Papaya + exposed carbon, applied by material to the existing Formula mesh.
// Its shape and the collision dimensions therefore stay byte-for-byte intact.
const paint=new Map([
 ['Jade lacquer',['#ff820d',.27,.13]],
 ['Satin carbon laminate',['#232326',.53,.08]],
 ['Graphite composite',['#19191d',.49,.07]],
 ['Mint graphic',['#ffbd75',.29,.08]],
 ['Slate tire marks',['#f1dda1',.68,0]],
 ['Center lock anodized',['#d19a5c',.40,.37]]
]);
export function paintPapaya(scene){
 const done=new Set();
 scene.traverse(o=>{
  if(!o.isMesh)return;
  for(const m of [].concat(o.material||[])){
   const newCoat=paint.get(m?.name);
   if(!newCoat||done.has(m))continue;
   done.add(m);
   const [col,r,metal]=newCoat;m.color.set(col);m.roughness=r;m.metalness=metal;
  }
 });
 if(done.size<5)throw Error('Car surface materials incomplete');
 return done.size;
}
