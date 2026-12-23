// Plays the student on a phone, without internet: types 12 rounds, makes slips, reloads, saves table and pictures. node browser_test.js OUT_FOLDER   (all numbers INVENTED)
const {chromium, devices} = require('playwright'), fs = require('fs'), path = require('path'), A = require('assert'), out = process.argv[2];
(async () => {
  const b = await chromium.launch(), c = await b.newContext({...devices['Pixel 7'], acceptDownloads: true}), errs = [], asked = []; await c.route(/^https?:/, r => { asked.push(r.request().url()); r.abort(); }); const p = await c.newPage(); p.on('pageerror', e => errs.push(String(e))); p.on('dialog', d => d.accept());
  await p.goto('file://' + path.join(__dirname, 'ENTER_PULLS.html')); await c.setOffline(true); const save = async (kg, note = '') => { await p.fill('#kg', String(kg)); if (note) await p.fill('#note', note); await p.press('#kg', 'Enter'); }, msg = () => p.textContent('#msg'), n = () => p.locator('#list tr').count();
  const K = JSON.parse(fs.readFileSync(path.join(out, 'typed.json'))), t0 = Date.now();
  await save(''); A.match(await msg(), /first 5 cm is missing/); await save('4,x'); A.match(await msg(), /not a number/); await save('200'); A.match(await msg(), /between 0 and 20/); A.equal(await n(), 0);
  for (let i = 0; i < 12; i++) for (let j = 0; j < 2; j++) { A.match(await p.textContent('#next'), new RegExp(`round ${i + 1}, ${['thick stick', 'long screw'][j]}`)); await save(String(K[i][j]).replace('.', i % 2 ? ',' : '.'), 'INVENTED'); if (i === 3 && j === 1) { A.match(await p.textContent('#say'), /too few/); A.doesNotMatch(await p.innerHTML('#chart'), /middle \d/); } }
  A.equal(await n(), 24); const ms = Date.now() - t0;
  await save(String(K[0][0] * 10 > 20 ? 19 : K[0][0] * 10)); A.match(await msg(), /Press save again/); A.equal(await n(), 24);                       // a lost decimal point is asked for
  await p.fill('#round', '3'); await save(K[0][0]); A.match(await msg(), /there twice in round 3/); A.equal(await n(), 24);
  await p.reload(); A.equal(await n(), 24);                                                                                    // everything is still there
  const get = async (id, f) => { const [d] = await Promise.all([p.waitForEvent('download'), p.click(id)]); await d.saveAs(path.join(out, f)); return d.suggestedFilename(); };
  A.equal(await get('#csv', 'INVENTED_page.csv'), 'INVENTED_my_pulls.csv'); for (const z of ['slide', 'A4', 'phone']) await get('#p_' + z, `INVENTED_page_${z}.png`);
  const S = await p.locator('#say li').allTextContents(); fs.writeFileSync(path.join(out, 'page.json'), JSON.stringify({sentences: S, report: await p.textContent('#rep'), chart: (await p.locator('#chart svg').getAttribute('aria-label'))}));
  await p.click('#way button:has-text("straight up")'); A.match(await p.textContent('#next'), /round 13, thick stick, straight up/); for (const k of [1, 3, 1.1, 2.9, 1.2, 3.3]) await save(k, 'INVENTED'); A.match(await p.textContent('#up'), /in 3 of 3 rounds/); A.deepEqual(await p.locator('#say li').allTextContents(), S); await get('#csvup', 'INVENTED_page_up.csv');
  await p.locator('#list button:has-text("Change")').first().click(); await p.fill('#kg', '0.5'); await p.click('#save'); A.match(await p.textContent('#up'), /in 2 of 3 rounds/);                      // change a line
  await p.click('#way button:has-text("level")'); await p.click('#end button:has-text("stone")'); await p.click('#save'); A.match(await p.textContent('#next'), /round 14, thick stick/);                     // a stone: whole round again
  await p.locator('#list button:has-text("Remove")').first().click(); A.equal(await n(), 30);
  await p.setInputFiles('#file', path.join(out, 'INVENTED_page.csv')); await p.waitForTimeout(150); A.deepEqual(await p.locator('#say li').allTextContents(), S);                                           // read its own table back
  await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({path: path.join(out, 'shot_top.png')}); await p.locator('#res').screenshot({path: path.join(out, 'shot_res.png')});
  await p.click('#practice'); A.ok(await p.isVisible('#inv')); A.match(await p.innerHTML('#chart'), /INVENTED DATA/); await p.click('#practice'); A.equal(await n(), 30); await p.reload(); A.equal(await n(), 30);
  const w = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth); A.ok(w <= 0, 'wider than the screen by ' + w);
  const o = await b.newContext({...devices['iPhone SE']}), q = await o.newPage(); await q.addInitScript(() => Object.defineProperty(window, 'localStorage', {get() { throw new Error('no'); }})); await q.goto('file://' + path.join(__dirname, 'ENTER_PULLS.html')); A.match(await q.textContent('#store'), /CANNOT KEEP/); A.ok(await q.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  A.deepEqual(errs, []); A.deepEqual(asked, []); await b.close(); console.log(`page: fine. 24 pulls typed by the machine in ${(ms / 1000).toFixed(1)} s`);
})().catch(e => { console.error(e); process.exit(1); });
