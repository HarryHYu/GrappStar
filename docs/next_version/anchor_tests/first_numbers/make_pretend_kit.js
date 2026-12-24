// The one text file of all other tests, as the test kit's page really writes it: typed by machine, saved with its own button. node make_pretend_kit.js [file name]   (every number is made up)
const {chromium} = require('playwright'), path = require('path'), A = require('assert'), PAGE = 'file://' + path.resolve(__dirname, '../../../../testkit/enter.html');
(async () => {
  const b = await chromium.launch(), c = await b.newContext({viewport: {width: 390, height: 760}, isMobile: true, hasTouch: true, acceptDownloads: true}), p = await c.newPage(); p.setDefaultTimeout(6000);
  await p.clock.setFixedTime(new Date('2026-12-28T18:00:00')); await p.goto(PAGE); await p.evaluate(() => KEPT.done());
  await p.tap('#go_T9'); await p.locator('summary', {hasText: 'Whole sheet'}).tap(); await p.tap('#paper');                              // ten stick pulls from the paper form
  for (const [k, v] of [['soil_no', '1'], ['stick_mm', '20'], ['deep_mm', '100']]) await p.fill('#f_' + k, v); await p.selectOption('#f_soil_kind', 'bed_dug');
  for (let i = 0; i < 10; i++) { await p.fill('#f_peak_kg', (2.4 + (i * 7 % 10) / 10).toFixed(1)); await p.locator('#box_stopped_by button').first().tap(); await p.fill('#f_note', 'PRETEND, MADE UP'); await p.tap('#save'); if (await p.$('#unusual')) await p.tap('#save'); await p.waitForTimeout(40); }
  A.equal(await p.evaluate(() => rows('T9').length), 10); await p.goto(PAGE); await p.evaluate(() => KEPT.done());
  const button = p.locator('button', {hasText: /^(Send all results|Save all results as a file)$/}).first(); console.log(await button.innerText()); const [d] = await Promise.all([p.waitForEvent('download'), button.tap()]);
  const name = d.suggestedFilename(); await d.saveAs(path.join(process.argv[2] || path.join(__dirname, 'pretend'), 'PRETEND_' + name)); console.log(name); await b.close();
})().catch(e => { console.error(e); process.exit(1); });
