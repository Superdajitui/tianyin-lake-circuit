let chosen;
export function getModelDecoder(){
 if(!chosen)chosen=(async()=>{
  try{
   const {MeshoptDecoder}=await import('./vendor/addons/libs/meshopt_decoder.module.js');
   if(!MeshoptDecoder.supported)throw Error('WASM mesh decoder unavailable');
   await MeshoptDecoder.ready;
   return MeshoptDecoder;
  }catch(err){
   const {MeshoptDecoder}=await import('./vendor/addons/libs/meshopt-reference-v1.0.mjs');
   document.body.dataset.meshDecoder='js-compat';
   return MeshoptDecoder;
  }
 })();
 return chosen;
}
