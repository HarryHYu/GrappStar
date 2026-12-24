// Sixteen photos of the page at phone size: node shots.js -> shots/*.png
const { chromium } = require('playwright'), path = require('path');
const L = ['home', 'm_elec', 'dk3', 'dk4n', 'n1a', 'L10_s', 'ld_in', 'ld_cut', 'ld_line', 'gs2_', 'bf1', 'pg1', 'm_small', 'sp_s', 'sp_wh', 'sc_ck'];
(async () => { const b = await chromium.launch();
  for (const [k, i] of L.entries()) { const c = await b.newContext({ viewport: { width: 360, height: 740 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }), p = await c.newPage(); await p.goto('file://' + path.join(__dirname, 'fix_it.html') + '#' + i); await p.waitForTimeout(150); await p.screenshot({ path: path.join(__dirname, 'shots', String(k + 1).padStart(2, '0') + '_' + i + '.png'), fullPage: i != 'm_elec' }); await c.close() }
  await b.close() })();
