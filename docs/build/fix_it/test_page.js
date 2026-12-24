// Opens fix_it.html in a phone sized browser and presses every button of every page. node test_page.js [width]   (360 if not given)
const { chromium } = require('playwright'), path = require('path'), W = +process.argv[2] || 360;
(async () => {
  const b = await chromium.launch(), c = await b.newContext({ viewport: { width: W, height: 740 }, isMobile: true, hasTouch: true, offline: true }), p = await c.newPage(), err = [], net = [];
  p.on('pageerror', e => err.push('' + e)); p.on('console', m => m.type() == 'error' && err.push(m.text())); p.on('request', r => /^(file|data):/.test(r.url()) || net.push(r.url()));
  const U = 'file://' + path.join(__dirname, 'fix_it.html'); await p.goto(U);
  const r = await p.evaluate(async () => {
    const T = JSON.parse(document.getElementById('tree').textContent), N = T.nodes, bad = [], $ = s => document.querySelector(s), at = () => $('#m').dataset.page; let press = 0, pages = 0, pics = 0;
    const want = (n, e) => n.k == 'm' ? n.items[+e].go : e == 'go' ? n.go : e == 'still' ? n.still : { y: n.yes, n: n.no, d: n.dk }[e];
    const seen = new Set(), todo = [];                                                      // walk by pressing: go down, come back with Back
    const look = async i => {
      pages++; await Promise.all([...document.querySelectorAll('#m img')].map(x => x.decode().catch(() => bad.push(i + ': picture does not open ' + x.dataset.pic)))); pics += document.querySelectorAll('#m img').length;
      if (document.documentElement.scrollWidth > innerWidth) bad.push(i + ': wider than the screen');
      document.querySelectorAll('#m [class]:not(.fig):not(.im) , #m p, #m li, #m h1').forEach(x => { if (x.getBoundingClientRect().right > innerWidth + 1) bad.push(i + ': sticks out ' + x.className) });
      document.querySelectorAll('button').forEach(x => { const q = x.getBoundingClientRect(); if (q.width && (q.height < 44 || q.width < 44)) bad.push(i + ': button too small ' + x.textContent) });
      if (N[i].k == 'q') { const t = [...document.querySelectorAll('.ans button')].map(x => x.textContent).join(); if (t != "Yes,No,I don't know") bad.push(i + ': answers ' + t) }
      if (/undefined|null|NaN|\[object/.test($('#m').innerText)) bad.push(i + ': strange word');
    };
    const go = async i => {
      seen.add(i); await look(i); const E = [...document.querySelectorAll('#m [data-e]')].map(x => x.dataset.e);
      for (const e of E) {
        if (e == 'ok' || e == 'back') continue; const x = $(`#m [data-e="${e}"]`); x.click(); press++; const w = want(N[i], e);
        if (at() != w) { bad.push(`${i}: ${e} went to ${at()}, not ${w}`) } else if (!seen.has(w)) await go(w);
        $('#back').click(); if (at() != i) { bad.push(`${i}: Back did not come back`); return }
      }
    };
    await go(T.start); $('#dang').click(); if (at() != T.danger) bad.push('danger button'); if (!seen.has('danger')) await go('danger');
    for (const i in N) if (!seen.has(i)) bad.push(i + ': never seen');
    document.getElementById('first').click(); return { bad, press, pages, pics };
  });
  // it remembers where you were: press four times, close, open again
  const e = r.bad, tap = s => p.click(s); await tap('#m [data-e="2"]'); await tap('#m [data-e="0"]'); await tap('#m [data-e="0"]'); await tap('#m [data-e="n"]'); const was = await p.getAttribute('#m', 'data-page'); const q = await c.newPage(); await q.goto(U);
  if (await q.getAttribute('#m', 'data-page') != was) e.push('does not remember the place'); await q.click('#back'); if (await q.getAttribute('#m', 'data-page') != 'dk1') e.push('does not remember the way'); 
  await q.evaluate(() => localStorage.setItem('fix_it_1', '[["home",""],["gone",""]]')); await q.goto('about:blank'); await q.goto(U); if (await q.getAttribute('#m', 'data-page') != 'home') e.push('an old place that is gone breaks the page');
  await q.click('#m [data-e="1"]'); await q.click('#m [data-e="0"]'); await q.click('.fig'); if (!(await q.isVisible('#zoom img'))) e.push('zoom'); await q.click('#zx'); if (await q.isVisible('#zoom')) e.push('zoom does not close');
  e.push(...err, ...net.map(x => 'asked the internet: ' + x)); await b.close();
  if (e.length) { console.log([...new Set(e)].slice(0, 60).join('\n')); console.log(e.length + ' WRONG'); process.exit(1) }
  console.log(`${W} px: ${r.pages} pages seen, ${r.press} buttons pressed, ${r.pics} pictures opened, place remembered, nothing from the internet: ALL PASS`);
})().catch(e => { console.error(e); process.exit(1) });
