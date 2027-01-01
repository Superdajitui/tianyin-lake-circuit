// Edit the cover in entrance.css and markup in index.html. Publish both entry URLs
// as standalone documents so the first paint has no blocking CSS request.
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'../..');
const read=name=>fs.readFileSync(path.join(root,name),'utf8').replace(/\r\n/g,'\n');
const index=read('index.html'),css=read('entrance.css').trimEnd();
const block=/<style id="cover-styles">[\s\S]*?<\/style>/;
if(!block.test(index)||/<\/style/i.test(css))throw Error('Invalid cover style block');
const page=index.replace(block,()=>'<style id="cover-styles">\n'+css+'\n</style>');
for(const target of ['index.html','mobile.html']){
 if(read(target)===page)continue;
 if(process.argv.includes('--check'))throw Error('Run node source/njit41/sync.cjs to update '+target);
 fs.writeFileSync(path.join(root,target),page);
 console.log('Updated',target);
}
