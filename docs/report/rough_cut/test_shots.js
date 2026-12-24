// node docs/report/rough_cut/test_shots.js [FOLDER for pictures]     needs playwright with Chromium
const {chromium}=require('playwright'),fs=require('fs'),os=require('os'),path=require('path'),assert=require('assert');
const url='file://'+path.join(__dirname,'shots.html'),pics=process.argv[2];
const opt={viewport:{width:390,height:844},hasTouch:true,isMobile:true,deviceScaleFactor:2,offline:true};
const stub=()=>{window.beeps=[];window.AudioContext=class{constructor(){this.state='running';this.currentTime=0;this.destination={}}resume(){return Promise.resolve()}createOscillator(){const o={frequency:{value:0},connect(){},start(){window.beeps.push(o.frequency.value)},stop(){}};return o}createGain(){return{gain:{setValueAtTime(){},linearRampToValueAtTime(){}},connect(){}}}}};
let n=0;const ok=(c,t)=>{assert(c,t);n++;console.log('ok  '+t)};
(async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'shots-')),errs=[],asked=[];
 const open=async(clock)=>{const x=await chromium.launchPersistentContext(dir,opt);await x.addInitScript(stub);const p=x.pages()[0]||await x.newPage();p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>m.type()==='error'&&errs.push(m.text()));p.on('request',r=>{if(!/^(data:|file:)/.test(r.url())||(/^file:/.test(r.url())&&r.url()!==url))asked.push(r.url())});if(clock)await p.clock.install();await p.goto(url);return[x,p]};
 let[x,p]=await open(true);const count=()=>p.textContent('#count');
 ok(await p.locator('.card').count()===18,'18 cards');
 ok(/film 6 of 18/.test(await count()),'only the dart printed: 6 of 18');
 ok((await p.locator('h2').allTextContents()).slice(0,3).join()==='At the table,In the garden,On the sand','table, then garden, then sand');
 ok(await p.locator('.card.off').count()===12,'12 grey cards');
 for(const c of await p.locator('.card.off').all())assert((await c.locator('.why').textContent()).length>15);ok(true,'every grey card says why');
 ok(/practice pull/.test(await p.textContent('#c_G'))&&/must NOT be in the picture/.test(await p.textContent('#c_F')),'F and G: practice pull');ok(!await p.locator('#b_F').isVisible(),'grey card has no button');
 const wide=await p.evaluate(()=>document.documentElement.scrollWidth);ok(wide<=390,'nothing wider than 390: '+wide);
 for(const f of['dry','rod','drill','plate','cart','scoop','salt','sand','parts'])await p.check('#f_'+f);ok(/film 18 of 18/.test(await count()),'everything ready: 18 of 18');
 const small=await p.evaluate(()=>[...document.querySelectorAll('button,.tick,textarea')].filter(e=>e.offsetParent).map(e=>[e.tagName,e.getBoundingClientRect()]).filter(([,r])=>r.height<48||r.width<48).map(([t,r])=>t+r.width+'x'+r.height));ok(!small.length,'everything to tap is 48 px or more '+small);
 ok(await p.evaluate(()=>[...document.images].every(i=>i.naturalWidth===860)),'all 18 drawings are there');
 if(pics){await p.screenshot({path:pics+'/top.png'});await p.locator('#c_D').scrollIntoViewIfNeeded();await p.locator('#c_D').screenshot({path:pics+'/card.png'});await p.locator('#c_O').screenshot({path:pics+'/cart.png'});await p.locator('#c_R').screenshot({path:pics+'/scoop.png'})}
 await p.click('#c_D .go');ok(await p.textContent('#big')==='3','count starts at 3');await p.clock.runFor(1100);ok(await p.textContent('#big')==='2','then 2');await p.clock.runFor(1000);ok(await p.textContent('#big')==='1','then 1');ok((await p.evaluate(()=>beeps.length))===0,'no beep before the start');
 await p.clock.runFor(1000);ok(await p.textContent('#big')==='8'&&(await p.evaluate(()=>beeps.length))===1,'8 seconds and one beep at the start');if(pics)await p.screenshot({path:pics+'/run.png'});
 await p.clock.runFor(8100);ok((await p.evaluate(()=>beeps.length))===2&&/Enough/.test(await p.textContent('#say')),'one beep at the end');await p.click('#stop');ok(await p.textContent('#t_D')==='1','the take is counted');
 await p.click('#c_D .go');await p.clock.runFor(5000);await p.click('#stop');await p.clock.runFor(20000);ok(await p.textContent('#t_D')==='1'&&(await p.evaluate(()=>beeps.length))===3,'stopped: not counted, no late beep');
 await p.uncheck('#sound');await p.click('#c_A .go');await p.clock.runFor(16000);ok((await p.evaluate(()=>beeps.length))===3,'sound off: no beep');await p.click('#stop');
 await p.click('#c_D .take button:last-child');await p.check('#d_D');await p.fill('#n_D','past 2 cm, <b>dry</b> soil');await p.uncheck('#f_plate');
 let t=await p.inputValue('#text');ok(/My shots, 1 of 18 done/.test(t)&&/Shot D, .*done, take 2\. Note: past 2 cm, <b>dry<\/b> soil/.test(t),'text has take and note');ok(/not possible yet[\s\S]*Shot F.*garden plate/.test(t)&&/can be filmed now[\s\S]*Shot A.*1 take, none good yet/.test(t),'text says what is missing and why');ok(SHOTcount(t)===18,'every shot once in the text');
 await x.close();
 [x,p]=await open(false);ok(await p.textContent('#t_D')==='2'&&await p.isChecked('#d_D')&&await p.inputValue('#n_D')==='past 2 cm, <b>dry</b> soil','closed and opened again: take, tick, note are there');ok(!await p.isChecked('#sound')&&await p.isChecked('#f_rod')&&!await p.isChecked('#f_plate')&&/film 16 of 18\. Done: 1/.test(await p.textContent('#count')),'choices are there too');
 await p.uncheck('#f_dart');ok(await p.isVisible('#n_D')&&await p.isDisabled('#c_D .go'),'a grey card keeps its take and note');
 await p.click('#copy');await p.waitForFunction(()=>document.getElementById('copied').textContent);ok(/Copied|Press long/.test(await p.textContent('#copied')),'copy button answers: '+await p.textContent('#copied'));if(pics)await p.locator('#copy').screenshot({path:pics+'/copy.png'});
 await p.click('#clear');ok(await p.isChecked('#d_D'),'one tap on delete does nothing');await p.click('#clear');ok(/film 6 of 18\. Done: 0/.test(await p.textContent('#count'))&&await p.inputValue('#n_D')==='','two taps delete all');
 for(const bad of['{','null','[]','{"shots":{"D":{"take":"x","note":5}},"flags":7}','{"shots":{"D":null}}']){await p.evaluate(b=>localStorage.setItem('own_shots_1',b),bad);await p.reload();assert(await p.locator('.card').count()===18&&await p.textContent('#t_D')==='0',bad)}ok(true,'broken memory does not stop the page');
 await x.close();
 const b=await chromium.launch(),c=await b.newContext(opt);await c.addInitScript(()=>{Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked')}})});p=await c.newPage();p.on('pageerror',e=>errs.push(e.message));await p.goto(url);ok(await p.isVisible('#warn')&&await p.locator('.card').count()===18,'no memory allowed: it says so and still works');await b.close();
 ok(!errs.length,'no errors '+errs);ok(!asked.length,'nothing asked from outside '+asked);console.log(n+' checks passed');fs.rmSync(dir,{recursive:true,force:true});
})().catch(e=>{console.error('FAILED',e.message);process.exit(1)});
function SHOTcount(t){return new Set(t.match(/^Shot [A-R]/gm)).size}
