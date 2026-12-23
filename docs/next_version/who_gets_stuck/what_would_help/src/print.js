// prints START_AGAIN.pdf; run build.py first
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const f=path.join(__dirname,'pages_full.tmp.html');const b=await chromium.launch();const g=await b.newPage();
await g.setContent(fs.readFileSync(f,'utf8'));
const o=await g.evaluate(()=>[...document.querySelectorAll('.p')].map(e=>[e.scrollHeight,e.clientHeight]));console.log('fit',JSON.stringify(o));
if(o.some(x=>x[0]>x[1]))process.exitCode=1;
await g.pdf({path:path.join(__dirname,'..','START_AGAIN.pdf'),preferCSSPageSize:true,printBackground:true});await b.close();if(!process.exitCode)fs.unlinkSync(f);})();
