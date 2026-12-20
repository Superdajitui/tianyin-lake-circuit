/* Early compatibility only; no data is sent from this script. */
(function () {
 'use strict';
 if(window.NjitBootV21)return;
 var boot = window.NjitBootV21 = {started:false,stage:'页面',notes:[],mark:function(label){
  this.started=true;this.stage=label;this.notes.push(label);
 }};
 if (!Object.hasOwn) {
  Object.defineProperty(Object,'hasOwn',{configurable:true,writable:true,
   value:function(o,k){return Object.prototype.hasOwnProperty.call(o,k);}});
 }
 if (!Array.prototype.at) {
  Object.defineProperty(Array.prototype,'at',{configurable:true,writable:true,
   value:function(i){
    if(this==null)throw new TypeError('Invalid array');
    var o=Object(this),n=Math.min(Math.max(0,Math.floor(Number(o.length)||0)),9007199254740991);
    var x=Number(i)||0;
    x=x<0?Math.ceil(x):Math.floor(x);
    if(x<0)x+=n;
    return x>=0&&x<n?o[x]:undefined;
   }});
 }
 if (!Promise.allSettled) {
  Promise.allSettled=function(all){return Promise.all(Array.from(all,function(p){return Promise.resolve(p).then(function(v){return {status:'fulfilled',value:v};},function(e){return {status:'rejected',reason:e};});}));};
 }
 function startupHint(){
  if(boot.started)return;
  var note=document.getElementById('welcome-note');
  if(note)note.textContent='页面脚本还没就绪。可打开设备检测，查看浏览器或网络停在哪一步。';
 }
 window.addEventListener('error',function(event){
  var element=event.target;
  if(!boot.started&&element&&element.tagName==='SCRIPT')startupHint();
 },true);
 setTimeout(startupHint,8500);
})();
