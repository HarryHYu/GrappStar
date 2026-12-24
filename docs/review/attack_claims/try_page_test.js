// Browser test of the Try page. First: cd site && python3 -m http.server 8123
// Then one run per size: node try_page_test.js '["phone",360,740,0,0]'   (name, width, height, in a frame, pictures)
const {chromium}=require('playwright');const fs=require('fs');const S=require('os').tmpdir()+'/';
const U='http://localhost:8123/try.html';
(async()=>{const b=await chromium.launch();let bad=0;const ok=(c,m)=>{if(!c){bad++;console.log('BAD',m)}};
const run=async(name,w,h,frame,shots)=>{const p=await b.newPage({viewport:{width:w,height:h}});const er=[];p.on('pageerror',e=>er.push(e.message));p.on('console',m=>m.type()=='error'&&er.push(m.text()));
 let f=p;if(frame){fs.writeFileSync(S+'frame.html',`<iframe sandbox="allow-scripts" src="http://localhost:8123/try.html" style="width:100%;height:95vh;border:0"></iframe>`);await p.goto('file://'+S+'frame.html');await p.waitForTimeout(800);f=p.frames()[1]}else await p.goto(U);
 await p.waitForTimeout(600);const vis=s=>f.locator(s).isVisible(),txt=s=>f.locator(s).innerText();
 const shot=async n=>shots&&p.screenshot({path:`${S}t_${name}_${n}.png`});
 ok(!await vis('#bite')&&!await vis('#gauge')&&!await vis('.haul'),name+' start hidden');
 await f.locator('.throw').click();await p.waitForTimeout(1700);await shot('a');await f.locator('.haul').waitFor({state:'visible',timeout:15000});await p.waitForTimeout(700);await shot('b');ok(await f.evaluate(()=>document.querySelector('#bite .has').getBoundingClientRect().bottom<innerHeight),name+' meter in view');
 ok(await vis('#bite')&&!await vis('#gauge'),name+' landed');const t=await txt('.verdict');ok(/probably stays out/.test(t)&&/9 to 21 of 100/.test(t)&&!/hold|get out/.test(t),t);
 for(const [s,pull] of [['loam','out'],['loam','back'],['bed','out'],['bed','back'],['damp','out'],['damp','back'],['sand','out'],['hard','back']]){await f.locator('#g-'+s).evaluate(e=>e.click());await f.locator('#leg-'+pull).evaluate(e=>e.click());if(shots)console.log(name,s,pull,'|',await txt('.verdict'),'|',(await txt('#bite')).replace(/\s+/g,' '));
  const o=await f.evaluate(()=>document.documentElement.scrollWidth-innerWidth);ok(o<=0,name+' overflow '+o)}
 await shot('c');await f.locator('#g-loam').evaluate(e=>e.click());await f.locator('.haul').click();await f.locator('#gauge').waitFor({state:'visible',timeout:15000});await shot('d');ok(/If the drills are in/.test(await txt('.verdict')),'prefix');if(shots)console.log(await txt('.verdict'));
 await f.locator('#g-hard').evaluate(e=>e.click());if(shots)console.log(await txt('.verdict'));
 await f.locator('.throw').click();await p.waitForTimeout(300);ok(!await vis('#gauge'),'gauge hides again');await f.locator('#k-slope').evaluate(e=>{e.value=0;e.dispatchEvent(new Event('input',{bubbles:true}))});ok(await vis('.haul'),'change in flight');
 ok(!er.length,name+' '+er.join('|'));await p.close()};
await run(...JSON.parse(process.argv[2]));console.log('bad',bad);await b.close();process.exit(bad?1:0)})()
