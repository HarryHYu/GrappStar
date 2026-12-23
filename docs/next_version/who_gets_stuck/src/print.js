// prints the one page PDF; run build.py first
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const f=path.join(__dirname,'judges_full.tmp.html');const b=await chromium.launch();const g=await b.newPage();
await g.setContent(fs.readFileSync(f,'utf8'));
const o=await g.evaluate(()=>{const e=document.querySelector('.p');return [e.scrollHeight,e.clientHeight]});console.log('fit',o);
if(o[0]>o[1])process.exit(1);
await g.pdf({path:path.join(__dirname,'..','WHO_GETS_STUCK.pdf'),preferCSSPageSize:true,printBackground:true});await b.close();fs.unlinkSync(f);})();
