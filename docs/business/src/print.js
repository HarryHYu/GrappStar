// prints ../AFTER_THE_FINDINGS.pdf from page.html, one A4 page. Stops if the text does not fit. Stays offline.
const {chromium}=require('playwright'),path=require('path');
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROME||undefined});const g=await b.newPage();
await g.goto('file://'+path.join(__dirname,'page.html'));
const o=await g.evaluate(()=>{const e=document.querySelector('.p');const l=e.lastElementChild.getBoundingClientRect().bottom,p=e.getBoundingClientRect().bottom;return [e.scrollHeight,e.clientHeight,Math.round((p-l)/3.7795)]});
console.log('needs, has (px), free mm below:',JSON.stringify(o));
if(o[0]>o[1]||o[2]<7)process.exitCode=1;
await g.pdf({path:path.join(__dirname,'..','AFTER_THE_FINDINGS.pdf'),preferCSSPageSize:true,printBackground:true});await b.close();})();
