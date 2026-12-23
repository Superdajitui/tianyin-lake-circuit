(function(){
 'use strict';
 var button=document.getElementById('check'), copy=document.getElementById('copy');
 var out=document.getElementById('result'), message=document.getElementById('copy-status');
 var panel=document.getElementById('check-progress'), status=document.getElementById('check-status');
 var hint=document.getElementById('check-hint'), meter=document.getElementById('check-meter');
 function gpu(){
  try{
   var c=document.createElement('canvas');c.width=c.height=8;
   var gl=c.getContext('webgl2',{antialias:true,alpha:false,powerPreference:'default',failIfMajorPerformanceCaveat:false});
   if(!gl)return {ok:false,text:'不可用（浏览器没有提供 WebGL 2）'};
   var v=gl.createShader(gl.VERTEX_SHADER),f=gl.createShader(gl.FRAGMENT_SHADER);
   gl.shaderSource(v,'#version 300 es\nvoid main(){gl_Position=vec4(0.0,0.0,0.0,1.0);}');
   gl.shaderSource(f,'#version 300 es\nprecision mediump float;out vec4 c;void main(){c=vec4(1.0);}');
   gl.compileShader(v);gl.compileShader(f);
   var p=gl.createProgram();gl.attachShader(p,v);gl.attachShader(p,f);gl.linkProgram(p);
   var ok=gl.getProgramParameter(p,gl.LINK_STATUS);
   var end=gl.getExtension('WEBGL_lose_context');if(end)end.loseContext();
   return {ok:ok,text:ok?'可用，基础着色器通过':'已提供，但基础着色器未通过'};
  }catch(e){return {ok:false,text:'无法建立上下文'};}
 }
 function nativeWasm(){
  try{return typeof WebAssembly==='object'&&WebAssembly.validate(new Uint8Array([0,97,115,109,1,0,0,0]))?'可用':'未启用，V26 可用 JS 解码';}catch(e){return '未启用，V26 可用 JS 解码';}
 }
 function resource(path,expected){
  return new Promise(function(resolve){
   var xhr=new XMLHttpRequest(),start=Date.now();
   function result(ok,text){resolve({ok:ok,text:text+' · '+(Date.now()-start)+' ms'});}
   try{
    xhr.open('GET',path,true);xhr.responseType='arraybuffer';xhr.timeout=16000;
    xhr.onload=function(){
     var n=xhr.response?xhr.response.byteLength:0;
     if(xhr.status!==200){result(false,'HTTP '+xhr.status);return;}
     if(!n||(expected&&n!==expected)){result(false,'长度异常'+(expected?'（应为 '+expected+' B，收到 '+n+' B）':'（响应为空）'));return;}
     result(true,'可下载（'+n+' B）');
    };
    xhr.ontimeout=function(){result(false,'超过 16 秒未收到完整响应');};
    xhr.onerror=function(){result(false,'下载连接中断');};
    xhr.onabort=function(){result(false,'下载被中止');};
    xhr.send(null);
   }catch(e){result(false,'浏览器阻止了请求');}
  });
 }
 function nextStep(graphics,checks){
  if(!graphics.ok)return '当前浏览器未通过 3D 检查。若在应用内打开，请用系统浏览器再试，仍失败时，复制结果发来。';
  if(!checks[0].ok||!checks[3].ok||(!checks[1].ok&&!checks[2].ok))
   return '关键资源有下载异常。可切换 Wi-Fi 或移动数据，再点「重新检查」，仍失败时，复制结果发来。';
  if(!checks[1].ok&&checks[2].ok)
   return '新分块没下载成功，备用分块可用。可以返回赛道，加载器会自动尝试备用资源。';
  if(!checks[2].ok)
   return '新分块可用，但备用分块下载异常。可返回赛道，遇到加载错误时，请复制结果发来。';
  return '这四项资源均可下载，基础 3D 也通过。可返回赛道，若仍进不去，复制结果并附上加载页的提示。';
 }
 button.onclick=function(){
  if(button.disabled)return;
  button.disabled=true;button.textContent='检查中…';copy.disabled=true;message.textContent='';
  panel.hidden=false;status.textContent='正在检查浏览器的 3D 能力…';hint.textContent='检查结果只留在当前页面。';
  meter.hidden=true;meter.value=0;out.value='准备检测…';
  setTimeout(function(){
   var graphics=gpu();
   var rows=['天印湖 V26 设备检测','WebGL 2：'+graphics.text,'WebAssembly：'+nativeWasm(),
    '旧浏览器接口：'+(typeof Object.hasOwn==='function'&&typeof Array.prototype.at==='function'?'原生支持':'部分缺失，V26 已兼容'),
    '原生 gzip：'+(typeof DecompressionStream==='function'?'可用':'未启用，V26 可用 JS 解包')];
   var checks=[['赛道路线','./assets/track-v16/course-v16.json',null],['新路面分块','./assets/boot-packs-v20/course-details-00.bin',360000],['备用路面分块','./assets/track-v14/scene-03.bin',75000],['校园模型分块','./assets/campus-v26/part-00.bin',320000]];
   var answers=[],done=0;
   function render(){
    out.value=rows.concat(checks.map(function(c,i){return c[0]+'：'+(answers[i]?answers[i].text:'检查中…');})).join('\n');
   }
   meter.hidden=false;status.textContent='正在检查本站资源 · 0/4';hint.textContent='每项完成后会显示结果。';render();
   var slow=setTimeout(function(){
    if(done<4)hint.textContent='还有资源在等待响应。单项最多等待 16 秒，请先不要关闭这一页。';
   },5000);
   checks.forEach(function(row,i){
    resource(row[1],row[2]).then(function(result){
     answers[i]=result;done++;meter.value=done;render();
     if(done<4){status.textContent='正在检查本站资源 · '+done+'/4';return;}
     clearTimeout(slow);
     var good=answers.filter(function(answer){return answer.ok;}).length;
     status.textContent=graphics.ok&&good===4?'检查完成 · 3D 和 4 项资源均通过':'检查完成 · 请查看下方建议';
     hint.textContent=nextStep(graphics,answers);
     out.value+='\n建议：'+hint.textContent;
     button.textContent='重新检查';button.disabled=false;copy.disabled=false;
    });
   });
  },40);
 };
 copy.onclick=function(){
  if(copy.disabled)return;
  if(navigator.clipboard&&navigator.clipboard.writeText){
   navigator.clipboard.writeText(out.value).then(function(){message.textContent='结果已复制，可粘贴到聊天。';},select);
  }else select();
 };
 function select(){out.focus();out.select();out.setSelectionRange(0,out.value.length);message.textContent='已选中结果，可长按复制。';}
})();
