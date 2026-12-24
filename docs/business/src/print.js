// prints ../AFTER_THE_FINDINGS.pdf from page.html and ../WHO_TO_ASK_FIRST.pdf from ask.html, one A4 page each. Exit code 1 if a text does not fit. Stays offline.
const {chromium}=require('playwright'),path=require('path');
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROME||undefined});
for(const [src,out] of [['page.html','AFTER_THE_FINDINGS.pdf'],['ask.html','WHO_TO_ASK_FIRST.pdf']]){const g=await b.newPage();
await g.goto('file://'+path.join(__dirname,src));
const o=await g.evaluate(()=>{const e=document.querySelector('.p');const l=e.lastElementChild.getBoundingClientRect().bottom,p=e.getBoundingClientRect().bottom;return [e.scrollHeight,e.clientHeight,Math.round((p-l)/3.7795)]});
console.log(out,'needs, has (px), free mm below:',JSON.stringify(o));
if(o[0]>o[1]||o[2]<7)process.exitCode=1;
await g.pdf({path:path.join(__dirname,'..',out),preferCSSPageSize:true,printBackground:true});await g.close();}
await b.close();})();
