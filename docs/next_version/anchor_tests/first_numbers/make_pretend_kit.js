// The one text file of all other tests, as the test kit's page really writes it: typed by machine, saved with its own button. node make_pretend_kit.js [file name]   (every number is made up)
const {chromium} = require('playwright'), path = require('path'), A = require('assert'), PAGE = 'file://' + path.resolve(__dirname, '../../../../testkit/enter.html');
(async () => {
  const b = await chromium.launch(), c = await b.newContext({viewport: {width: 390, height: 760}, isMobile: true, hasTouch: true, acceptDownloads: true}), p = await c.newPage(); p.setDefaultTimeout(6000);
  await p.clock.setFixedTime(new Date('2026-12-28T18:00:00')); await p.goto(PAGE); await p.evaluate(() => KEPT.done());
  await p.tap('#go_T9'); await p.locator('summary', {hasText: 'Whole sheet'}).tap(); await p.tap('#paper');                              // ten stick pulls from the paper form
  for (const [k, v] of [['soil_no', '1'], ['stick_mm', '20'], ['deep_mm', '100']]) await p.fill('#f_' + k, v); await p.selectOption('#f_soil_kind', 'bed_dug');
  for (let i = 0; i < 10; i++) { await p.fill('#f_peak_kg', (2.4 + (i * 7 % 10) / 10).toFixed(1)); await p.locator('#box_stopped_by button').first().tap(); await p.fill('#f_note', 'PRETEND, MADE UP'); await p.tap('#save'); if (await p.$('#unusual')) await p.tap('#save'); await p.waitForTimeout(40); }
  A.equal(await p.evaluate(() => rows('T9').length), 10); await p.goto(PAGE); await p.evaluate(() => KEPT.done());
  // the small tests, typed from paper: every field by its own kind (words, list or buttons)
  const put = async v => { for (const [k, x] of Object.entries(v)) { const e = p.locator('#f_' + k); if (await e.count()) { if (await e.evaluate(n => n.tagName) === 'SELECT') await e.selectOption(x); else await e.fill(String(x)); } else await p.locator(`#box_${k} button`, {hasText: x}).first().tap(); } };
  const type = async (id, L, part) => { await p.goto(PAGE); await p.evaluate(() => KEPT.done()); await p.tap('#go_' + id); await p.locator('summary', {hasText: 'Whole sheet'}).first().tap(); await p.locator('#paper').first().tap();
    for (const v of L) { await put({...v, note: 'PRETEND, MADE UP'}); await p.tap('#save'); if (await p.$('#unusual')) await p.tap('#save'); await p.waitForTimeout(40); } A.equal(await p.evaluate(i => rows(i).length, id), L.length, id + ': ' + await p.innerText('#app')); };
  const five = f => [0, 1, 2, 3, 4].map(f), three = f => [0, 1, 2].map(f);
  await type('S1', [['scoop', 150], ['plough', 140], ['plate', 230], ['block', 30]].flatMap(([shape, g]) => five(i => ({material: 'salt', tin_l: 34, tin_w: 20, tin_d: 5, shape, extra: 'nothing', nr: i + 1, cup_g: g + 3 * (i * 2 % 5), ...(shape === 'scoop' || shape === 'plough' ? {how: 'it dug in'} : {})}))));
  await type('S2', [['ordinary', 150, 45, 28], ['ordinary', 150, 20, 24], ['ordinary', 1000, 45, 50], ['bed', 150, 45, 40], ['bed', 1000, 45, 60], ['bed', 150, 20, 35]].flatMap(([g, w, l, d]) => three(i => ({wet: 'moist', dents: 'two: turn right', ground: g === 'bed' ? 'bed, just dug' : 'ordinary ground', push_g: w, lean_deg: l, nr: i + 1, mm10: 10 + i, mm20: 18 + i, mm40: d + i, going: 'yes, or it is'}))));
  await type('S3', three(i => ({soil_no: 1, soil_kind: 'loam_settled', tip: 'short point', nr: i + 1, depth_cm: 5 + i, stopped: 'it did not go deeper', peak_kg: [2.6, 1.4, 3.1][i], ended: 'it came out or moved'})));
  await type('S4', [['tied', 2.5, 0, 0], ...five(i => ['free', 1 + i / 10, i === 3 ? 12 : 45, 2]), ['locked', 2.9, 41, 4]].map(([kind, kg, cart, slip], i) => ({soil_no: 2, soil_kind: 'sand_dry', kind, nr: kind === 'free' ? i : 1, peak_kg: kg, cart_cm: cart, slip_cm: slip, gave: 'nothing'})));
  await p.goto(PAGE); await p.evaluate(() => KEPT.done());
  const button = p.locator('button', {hasText: /^(Send all results|Save all results as a file)$/}).first(); console.log(await button.innerText()); const [d] = await Promise.all([p.waitForEvent('download'), button.tap()]);
  const name = d.suggestedFilename(); await d.saveAs(path.join(process.argv[2] || path.join(__dirname, 'pretend'), 'PRETEND_' + name)); console.log(name); await b.close();
})().catch(e => { console.error(e); process.exit(1); });
