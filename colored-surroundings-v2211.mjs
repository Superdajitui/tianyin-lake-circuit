// Authentic colored surroundings from the legacy region geometry;
// no off-campus building meshes, rails or driveable colliders are restored.
const GROUP='v2211_colored_surroundings';
const PALETTE={
 context_plain:[.32,.365,.342],
 context_wood:[.237,.317,.275],
 context_water:[.247,.34,.37],
 context_lane:[.214,.249,.242],
};
let ready;
async function inflate(s){
 const gz=Uint8Array.from(atob(s),x=>x.charCodeAt(0));
 if(typeof DecompressionStream==='function'){
  try{return new Uint8Array(await new Response(new Blob([gz]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());}
  catch{}
 }
 const {gunzipSync}=await import('./vendor/addons/libs/fflate.module.js');
 return gunzipSync(gz);
}
export function prepareColoredSurroundingsV2211(){
 if(!ready){
  ready=import('./colored-surroundings-data-v2211.mjs').then(async({default:manifest})=>{
   if(manifest.format!==1||manifest.pack?.length!==4||!Number.isInteger(manifest.rawBytes)||manifest.rawBytes<30000||manifest.rawBytes>1100000)throw Error('Invalid regional scene');
   const bytes=await inflate(manifest.bytes);
   if(bytes.length!==manifest.rawBytes)throw Error('Incomplete regional scene');
   return {bytes,plan:manifest.pack};
  });
  ready.catch(()=>{ready=undefined;});
 }
 return ready;
}
export async function loadColoredSurroundingsV2211(T,request=prepareColoredSurroundingsV2211()){
 const {bytes,plan}=await request;
 const data=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength),group=new T.Group();
 group.name=GROUP;group.userData.exterior=true;group.userData.boundsXZ=[-2450,-2500,2450,2800];
 let placed=0,triangles=0;const names=new Set();
 for(const [key,P,I]of plan){
  if(!Object.prototype.hasOwnProperty.call(PALETTE,key)||names.has(key)||!Number.isInteger(P)||!Number.isInteger(I)||P<3||P>65535||I<3||I%3||placed+12*P+2*I>data.byteLength)throw Error('Invalid regional surfaces');
  const v=new Float32Array(3*P),i=new Uint16Array(I);
  for(let k=0;k<v.length;k++,placed+=4){
   const n=data.getInt32(placed,true)*.001;
   if(Math.abs(n)>3000||(k%3===1&&Math.abs(n)>25))throw Error('Invalid regional vertices');
   v[k]=n;
  }
  for(let k=0;k<I;k++,placed+=2){
   const n=data.getUint16(placed,true);if(n>=P)throw Error('Invalid regional triangle');
   i[k]=n;
  }
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.BufferAttribute(v,3));
  g.setIndex(new T.BufferAttribute(i,1));
  g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
  const m=new T.MeshLambertMaterial({side:T.FrontSide});
  m.color.setRGB(...PALETTE[key]);m.name='v2211_'+key;
  const o=new T.Mesh(g,m);
  o.name='v2211_'+key;o.userData.exterior=true;group.add(o);names.add(key);triangles+=I/3;
 }
 if(placed!==data.byteLength||names.size!==4)throw Error('Incomplete regional model');
 return {group,triangles};
}
