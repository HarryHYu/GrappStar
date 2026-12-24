// Browser test of "How late is too late?" on the page What comes next: four sizes and looks, keyboard, all settings, the spin button.   node sinking_wheel_test.js
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),S=require('os').tmpdir()+'/';let bad=0;const ok=(c,m)=>{if(!c){bad++;console.log('BAD',m)}};
await Promise.all([[390,'reduce','light'],[1280,'reduce','light'],[360,'reduce','light'],[1280,'reduce','dark'],[390,'no-preference','light']].map(async([w,m,c])=>{const p=await b.newPage({viewport:{width:w,height:900},reducedMotion:m,colorScheme:c});p.on('pageerror',e=>ok(0,w+e.message));
await p.goto('file://'+require('path').resolve(__dirname,'../../../site/next.html')+'#late');await p.waitForTimeout(700);
ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'overflow '+w);
ok(await p.locator('#l-spin').isVisible()===(m!='reduce'),'button '+m);
const st=()=>p.evaluate(()=>[document.querySelector('output[for=l-turn]').textContent,...[...document.querySelectorAll('.spin figcaption')].map(f=>f.innerText.replace(/\n+/g,' | ')),document.querySelector('#l-say').textContent]);
if(m!='reduce'){await p.locator('#l-spin').scrollIntoViewIfNeeded();await p.click('#l-spin');await p.waitForTimeout(4000);const a=(await st())[0];await p.waitForTimeout(9000);console.log('run',a,'->',(await st())[0],await p.locator('#l-spin').innerText());return}
await p.locator('#late').screenshot({path:S+`late_${w}_${c}.png`});
if(w==390){await p.locator('#l-turn').focus();for(const k of ['Home','End'])  {await p.keyboard.press(k);console.log((await st()).slice(0,3))}
for(const wh of ['ribbed','smooth'])for(const g of ['fast','mid','slow']){await p.locator('#l-'+wh).check({force:true});await p.locator('#l-'+g).check({force:true});const s=await st();ok(!/NaN|undefined/.test(s.join()+await p.locator('.when').innerHTML()),'nan');console.log(wh,g,s[3])}}
if(w==1280&&c=='light'){await p.locator('#l-smooth').check({force:true});await p.locator('#l-slow').check({force:true});await p.locator('#l-turn').evaluate(e=>{e.value=2;e.dispatchEvent(new Event('input',{bubbles:true}))});await p.locator('#late').screenshot({path:S+'late_b.png'});await p.locator('#turn + section').screenshot({path:S+'ways.png'})}
}));console.log('bad',bad);await b.close();process.exit(bad?1:0)})()
