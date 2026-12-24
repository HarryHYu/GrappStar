// Both phone pages with no program running (like the file preview of an iPhone) and with one: node test_nojs.js [folder for pictures]
const { chromium } = require('playwright'), path = require('path'), dir = process.argv[2], bad = [];
(async () => { const b = await chromium.launch();
  for (const [name, f, words] of [['help', 'fix_it.html', /everybody out, call 000[\s\S]*pull the yellow plug/], ['morning', '../today_page/today.html', /folder 1_NOW_the_first_three_days, file 02_TODAY/]]) for (const js of [false, true]) {
    const c = await b.newContext({ viewport: { width: 360, height: 740 }, javaScriptEnabled: js }), p = await c.newPage(); await p.goto('file://' + path.join(__dirname, f));
    const note = await p.locator('#copy_note').count(), own = await p.locator('#nojs').count();
    if (js ? note || own : !(note && own && await p.locator('#copy_note').isVisible() && await p.locator('#nojs').isVisible() && words.test(await p.locator('#nojs').innerText()))) bad.push(`${name}, program ${js}: note ${note}, danger words ${own}`);
    if (dir) await p.screenshot({ path: `${dir}/nojs_${name}_${js}.png` }); await c.close(); }
  await b.close(); console.log(bad.length ? bad.join('\n') : 'no program: words visible; program: words gone: ALL PASS'); process.exit(bad.length ? 1 : 0) })();
