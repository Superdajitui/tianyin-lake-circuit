// Seat two proven crown-only trees on the west park verge in the Lite model.
// The complete model's individual trees, path geometry and race are unchanged.
const Trees=[
 ['Tree_00_05',-339.130,-43.230,4.534,1.75,.315,-.085],
 ['Tree_00_11',-371.910,-35.620,5.539,3.90,.285,.071]
];
const done=new WeakSet();
export function seatWestParkTreesV2211(T,scenes,layers,lite){
 if(!lite||done.has(scenes))return 0;
 const canopyNodes=[], worldBox=new T.Box3();
 const base=layers.lite??layers.base??scenes[0];
 if(!base?.isObject3D)return 0;
 base.updateWorldMatrix(true,true);
 for(const row of Trees){
  const [name,x,z,h]=row,node=base.getObjectByName(name);
  if(!node?.isMesh||!node.visible||node.geometry?.attributes?.position?.count!==368||node.geometry?.index?.count!==528)return 0;
  worldBox.setFromObject(node);
  if(Math.abs(worldBox.min.y-h)>.018||Math.abs((worldBox.min.x+worldBox.max.x)*.5-x)>.012||Math.abs((worldBox.min.z+worldBox.max.z)*.5-z)>.012)return 0;
  canopyNodes.push(row);
 }
 const positions=[],indices=[],color=[],sides=7;
 const colors=[new T.Color(0x492f20),new T.Color(0x674932),new T.Color(0x57402d)];
 for(const [_,x,z,crown,bottom,r,lean] of canopyNodes){
  const start=positions.length/3,top=crown+.70,mid=bottom+(top-bottom)*.24;
  for(const [n,y,radius]of [[0,bottom,r*1.12],[1,mid,r*.83],[2,top,r*.63]]){
   for(let j=0;j<sides;j++){
    const a=j*2*Math.PI/sides,dy=n===0?Math.sin(a*3)*.018:0;
    positions.push(x+Math.cos(a)*radius+lean*n*.5,y+dy,z+Math.sin(a)*radius+lean*n*.18);
    const c=colors[(j*7+Math.floor(j/3))%colors.length];color.push(c.r,c.g,c.b);
   }
  }
  for(let n=0;n<2;n++)for(let j=0;j<sides;j++){
   const a=start+n*sides+j,b=start+n*sides+(j+1)%sides;
   indices.push(a,a+sides,b,b,a+sides,b+sides);
  }
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(positions,3));g.setAttribute('color',new T.Float32BufferAttribute(color,3));g.setIndex(indices);g.computeVertexNormals();g.computeBoundingSphere();
 const m=new T.Mesh(g,new T.MeshLambertMaterial({vertexColors:true}));
 m.name='v2211_lite_west_park_grounded_tree_stems';
 m.userData.visualOnly=true;scenes.push(m);done.add(scenes);
 return canopyNodes.length;
}
