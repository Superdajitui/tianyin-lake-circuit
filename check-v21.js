(function(){
 'use strict';
 var button=document.getElementById('check'), out=document.getElementById('result'), message=document.getElementById('copy-status');
 function gpu(){
  try{
   var c=document.createElement('canvas');c.width=c.height=8;
   var gl=c.getContext('webgl2',{antialias:false,alpha:false,powerPreference:'low-power',failIfMajorPerformanceCaveat:false});
   if(!gl)return '不可用（浏览器没有提供 WebGL 2）';
   var v=gl.createShader(gl.VERTEX_SHADER),f=gl.createShader(gl.FRAGMENT_SHADER);
   gl.shaderSource(v,'#version 300 es\nvoid main(){gl_Position=vec4(0.0,0.0,0.0,1.0);}');
   gl.shaderSource(f,'#version 300 es\nprecision mediump float;out vec4 c;void main(){c=vec4(1.0);}');
   gl.compileShader(v);gl.compileShader(f);
   var p=gl.createProgram();gl.attachShader(p,v);gl.attachShader(p,f);gl.linkProgram(p);
   var ok=gl.getProgramParameter(p,gl.LINK_STATUS);
   var end=gl.getExtension('WEBGL_lose_context');if(end)end.loseContext();
   return ok?'可用，基础着色器通过':'已提供，但基础着色器未通过';
  }catch(e){return '无法建立上下文';}
 }
 function nativeWasm(){
  try{return typeof WebAssembly==='object'&&WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0]))?'可用':'未启用，V21 可用 JS 解码';}catch(e){return '未启用，V21 可用 JS 解码';}
 }
 function resource(path,expected){
  return new Promise(function(resolve){
   var xhr=new XMLHttpRequest(),t=Date.now();
   try{
    xhr.open('GET',path,true);xhr.responseType='arraybuffer';xhr.timeout=16000;
    xhr.onload=function(){
     var n=xhr.response?xhr.response.byteLength:0,c=Date.now()-t;
     if(xhr.status!==200)return resolve('HTTP '+xhr.status+' · '+c+' ms');
     return resolve((expected&&n!==expected?'长度异常（应为 '+expected+' B，收到 '+n+' B）':'可下载（'+n+' B）')+' · '+c+' ms');
    };
    xhr.ontimeout=function(){resolve('超过 16 秒未收到完整响应');};
    xhr.onerror=function(){resolve('下载连接中断');};
    xhr.send(null);
   }catch(e){resolve('浏览器阻止了请求');}
  });
 }
 button.onclick=function(){
  button.disabled=true;message.textContent='';
  var rows=['天印湖 V21 设备检测','WebGL 2：'+gpu(),'WebAssembly：'+nativeWasm(),
   '旧浏览器接口：'+(typeof Object.hasOwn==='function'&&typeof Array.prototype.at==='function'?'原生支持':'部分缺失，V21 已兼容'),
   '原生 gzip：'+(typeof DecompressionStream==='function'?'可用':'未启用，V21 可用 JS 解包')];
  out.value=rows.join('\n')+'\n正在发送测试请求…';
  var checks=[['赛道路线','./assets/track-v16/course-v16.json',null],['新路面分块','./assets/boot-packs-v20/course-details-00.bin',360000],['备用路面分块','./assets/track-v14/scene-03.bin',75000]];
  Promise.all(checks.map(function(row){return resource(row[1],row[2]).then(function(r){return row[0]+'：'+r;});})).then(function(r){out.value=rows.concat(r).join('\n');button.disabled=false;});
 };
 document.getElementById('copy').onclick=function(){
  if(navigator.clipboard&&navigator.clipboard.writeText){
   navigator.clipboard.writeText(out.value).then(function(){message.textContent='结果已复制，可粘贴到聊天。';},select);
  }else select();
 };
 function select(){out.focus();out.select();out.setSelectionRange(0,out.value.length);message.textContent='已选中结果，可长按复制。';}
})();
