// Browser test of "Would any of this help my robot?": keyboard only, 390 px, in a frame, without 3D, all 432 settings.
// First: cd site && python3 -m http.server 8123, then: node robot_question_test.js
const {chromium}=require('playwright');const fs=require('fs'),S=require('os').tmpdir()+'/';
(async()=>{const b=await chromium.launch({args:['--disable-gpu','--disable-3d-apis']});let bad=0;const ok=(c,m)=>{if(!c){bad++;console.log('BAD',m)}};
for(const fr of [0,1]){const p=await b.newPage({viewport:{width:390,height:844}});const er=[];p.on('pageerror',e=>er.push(e.message));let f=p;
if(fr){fs.writeFileSync(S+'fa.html','<iframe sandbox="allow-scripts" src="http://localhost:8123/try.html" style="width:100%;height:95vh;border:0"></iframe>');await p.goto('file://'+S+'fa.html');await p.waitForTimeout(900);f=p.frames()[1]}else await p.goto('http://localhost:8123/try.html');await p.waitForTimeout(500);
const say=()=>f.locator('#r-say').innerText();await f.locator('#r-state-stuck').focus();
await p.keyboard.press('ArrowRight');ok(/lay out a scoop/.test(await say()),'state by arrow: '+await say());
await p.keyboard.press('Tab');for(let i=0;i<3;i++)await p.keyboard.press('ArrowRight');ok(/set a screw/.test(await say()),'ground by arrow: '+await say());
await p.keyboard.press('Tab');for(let i=0;i<14;i++)await p.keyboard.press('ArrowRight');ok(await f.locator('output[for=r-mass]').innerText()==='17 kg','mass');ok(/^No/.test(await say()),'17 ahead: '+await say());
await p.keyboard.press('Tab');await p.keyboard.press('End');ok(await f.locator('output[for=r-slope]').innerText()==='15\u00b0','slope');
await p.keyboard.press('Tab');await p.keyboard.press('ArrowRight');ok(await f.locator('#r-wheels-locked').isChecked(),'wheels');
const sz=await f.evaluate(()=>[...document.querySelectorAll('#ask .seg span')].map(e=>{const r=e.getBoundingClientRect();return [r.height,r.right]}));ok(sz.every(([h,r])=>h>=44&&r<=390),'thumb size');
/* every setting: no error, a sentence, no NaN */
const n=await f.evaluate(()=>{const c=i=>document.getElementById(i).click();let n=0,t0=performance.now(),odd=[];const M=document.getElementById('r-mass'),L=document.getElementById('r-slope');for(const st of ['stuck','ahead'])for(const g of ['sand','damp','bed','loam','lawn','hard'])for(const w of ['turn','locked'])for(const m of [1,3,5,8,12,20])for(const s of [0,7,15]){c('r-state-'+st);c('r-ground-'+g);c('r-wheels-'+w);M.value=m;L.value=s;L.dispatchEvent(new Event('input',{bubbles:true}));n++;const t=document.getElementById('ask').innerHTML;if(/NaN|undefined|Infinity|null/.test(t)||!document.getElementById('r-say').textContent)odd.push([st,g,w,m,s])}return [n,odd,Math.round(performance.now()-t0)]});ok(!n[1].length,JSON.stringify(n[1]));console.log('settings',n[0],n[2],'ms');ok(!er.length,er.join('|'));await p.close()}
console.log('bad',bad);await b.close();process.exit(bad?1:0)})()
