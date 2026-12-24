// Browser test of the open data page and of "Try it" without JavaScript.   node data_page_test.js   Pictures go to the folder for temporary files.
const {chromium}=require('playwright'),S=require('os').tmpdir()+'/',D='file://'+require('path').resolve(__dirname,'../../../site')+'/';
(async()=>{const b=await chromium.launch();let bad=0;const ok=(c,m)=>{if(!c){bad++;console.log('BAD',m)}};
await Promise.all([[360,'light',1],[1280,'light',1],[390,'dark',1],[1280,'dark',1],[860,'light',1],[1010,'light',1],[390,'light',0],[1280,'light',0]].map(async([w,c,js])=>{const x=await b.newContext({viewport:{width:w,height:900},colorScheme:c,javaScriptEnabled:!!js,acceptDownloads:true}),p=await x.newPage(),n=`${w}_${c}_${js}`;p.on('pageerror',e=>ok(0,n+e.message));
await p.goto(D+'data.html');await p.waitForTimeout(500);await p.screenshot({path:S+`data_${n}.png`,fullPage:true});
const seen=s=>p.locator(s).evaluateAll(e=>e.filter(q=>q.offsetParent!==null).length);
if(!js){ok(await seen('table.open tbody')===72,'lines without JS');ok(await seen('tr.more')===72,'details without JS '+await seen('tr.more'));ok(!await p.locator('.tools').first().isVisible(),'dead tools');
 await p.goto(D+'try.html');await p.screenshot({path:S+`try_${n}.png`});ok(await p.locator('#plain').isVisible(),'plain answers');return x.close()}
ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'overflow '+n);
ok(await seen('tr.more')===0,'details closed');
const first=t=>p.locator(t+' tbody:not([hidden]) th button').first().innerText();
await p.locator('#t-stuck thead button').nth(1).click();ok(/Canadian/.test(await first('#t-stuck')),'heaviest first '+await first('#t-stuck'));await p.locator('#t-stuck thead button').nth(1).click();ok(/orchard/.test(await first('#t-stuck')),'lightest first');
await p.locator('#p-ground').selectOption('loose soil');ok(await seen('#t-stuck tbody')===3,'loose');ok(/^3 of 25/.test(await p.locator('#robots .count').innerText()),'count');ok(await p.locator('#f-ground [aria-pressed=true]').count()===1,'bar');
await p.locator('#f-ground button').first().focus();await p.keyboard.press('Enter');ok(await seen('#t-stuck tbody')===9,'bar filters');await p.keyboard.press('Enter');ok(await seen('#t-stuck tbody')===25,'bar again');
await p.locator('#q-stuck').fill('fukushima cable');ok(await seen('#t-stuck tbody')>=1&&await seen('#t-stuck tbody')<4,'search');await p.locator('#q-stuck').fill('zzz');ok(/Nothing/.test(await p.locator('#robots .count').innerText()),'nothing');await p.locator('#q-stuck').fill('');
await p.locator('#t-stuck tbody button').first().click();ok(await seen('#t-stuck .more')===1,'open');
await p.locator('#t-anchors thead button').nth(2).click();ok(/FX-125/.test(await first('#t-anchors')),'strongest');ok(await p.evaluate(()=>{const r=[...document.querySelectorAll('#t-anchors tbody')].map(b=>b.className);return r.lastIndexOf('real')<r.indexOf('ours')}),'ours apart');
await p.locator('#p-state').selectOption('measured');ok(await seen('#t-anchors tbody')===24,'measured');
ok(await p.locator('#f-force .dot').count()===30&&await p.locator('#f-force .ours').count()===6,'marks');await p.locator('#f-force').focus();await p.keyboard.press('ArrowRight');ok(/tent stake, loam/i.test(await p.locator('#f-told').innerText()),'arrow');
const hit=await p.evaluate(()=>{const t=[...document.querySelectorAll('#f-force .n')].map(e=>e.getBoundingClientRect()),o=[];const s=document.querySelector('#f-force').getBoundingClientRect();t.forEach((a,i)=>{if(a.left<s.left||a.right>s.right)o.push('out'+i);t.slice(i+1).forEach((b,j)=>{if(a.left<b.right&&b.left<a.right&&a.top<b.bottom-3&&b.top<a.bottom-3)o.push(i+'x'+(i+1+j))})});return o});ok(!hit.length,n+' labels '+hit);
const [d]=await Promise.all([p.waitForEvent('download'),p.locator('.get a').first().click()]);ok(d.suggestedFilename()==='stuck_robots.csv','download');
const h=await p.evaluate(()=>[...document.querySelectorAll('.p-data main button,.p-data main select,.p-data main input,table.open a')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<38).length);ok(!h,'small targets '+h);
await p.locator('#anchors').screenshot({path:S+`dataA_${n}.png`});await x.close()}));console.log('bad',bad);await b.close();process.exit(bad?1:0)})()
