// Plays through judges.html in a real browser. Run: NODE_PATH=$(npm root -g) node docs/learn/judges/browser_test.js [folder for pictures]
const { chromium } = require('playwright'), path = require('path');
const url = 'file://' + path.join(__dirname, 'judges.html'), out = process.argv[2], KEY = 'judge-practice-1';
let n = 0, bad = 0; const ok = (c, w) => { n++; if (!c) { bad++; console.log('FAIL', w); } };
const SIZES = [['360', 360, 640, 'light'], ['390', 390, 844, 'light'], ['390dark', 390, 844, 'dark', true], ['844', 844, 390, 'light'], ['1280', 1280, 900, 'light'], ['1280dark', 1280, 900, 'dark']];

// what every screen has to keep: no sideways scroll, big targets, readable text, enough contrast, nothing cut off
const look = () => {
  const r = [], W = innerWidth, seen = e => { const b = e.getBoundingClientRect(); return b.width && b.height && !e.closest('.vh'); };
  const rgb = s => (s.match(/[\d.]+/g) || []).map(Number), lum = c => { const [a, b, d] = c.map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * a + .7152 * b + .0722 * d; };
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + .05) / (y + .05); };
  const back = e => { for (; e; e = e.parentElement) { const c = rgb(getComputedStyle(e).backgroundColor); if (c.length === 3 || c[3] === 1) return c.slice(0, 3); } return [255, 255, 255]; };
  if (document.documentElement.scrollWidth > W) r.push('sideways scroll ' + document.documentElement.scrollWidth);
  for (const e of document.querySelectorAll('button,textarea')) { if (!seen(e)) continue; const b = e.getBoundingClientRect(); if (b.height < 43.5 || b.width < 43.5) r.push(`small target ${e.textContent} ${b.width.toFixed()}x${b.height.toFixed()}`); }
  const low = document.querySelector('.fill') && rgb(getComputedStyle(document.querySelector('.fill')).backgroundColor);
  for (const e of document.querySelectorAll('#view h1,#view h2,#view p,#view span,#view small,#view strong,#view label,#view button,#view .clock')) {
    if (!seen(e) || ![...e.childNodes].some(c => c.nodeType === 3 && c.data.trim())) continue; const b = e.getBoundingClientRect(), s = getComputedStyle(e), t = e.textContent.slice(0, 30);
    if (b.right > W + 1 || b.left < -1) r.push('outside: ' + t); if (parseFloat(s.fontSize) < 13.9) r.push('small text: ' + t); if (e.scrollWidth > e.clientWidth + 1 && s.display !== 'inline') r.push('text wider than its box: ' + t);
    const c = e.classList.contains('hollow') ? rgb(s.webkitTextStrokeColor) : rgb(s.color), g = back(e); for (const k of low && !e.closest('.go') ? [g, low] : [g]) if (ratio(c, k) < 4.5) r.push(`contrast ${ratio(c, k).toFixed(1)}: ${t}`);
  }
  if (/undefined|null|NaN|\[object/.test(document.getElementById('view').innerText)) r.push('broken text');
  const f = document.querySelector('.field'); if (f) { if (document.documentElement.scrollHeight > Math.max(innerHeight, 330) + 1) r.push('field scrolls'); const m = document.querySelector('.fit') || document.querySelector('.card .mid'); if (m.scrollHeight > m.clientHeight + 1) r.push(`cut off by ${m.scrollHeight - m.clientHeight}: ${m.textContent.slice(0, 30)}`); }
  return [...new Set(r)];
};

(async () => {
  const browser = await chromium.launch();
  for (const [name, width, height, colorScheme, calm] of SIZES) {
    const ctx = await browser.newContext({ viewport: { width, height }, colorScheme, reducedMotion: calm ? 'reduce' : 'no-preference', hasTouch: width < 900, isMobile: width < 900 });
    const p = await ctx.newPage(); p.on('pageerror', e => ok(false, `${name} error ${e.message}`)); p.on('dialog', () => ok(false, 'dialog')); p.on('request', r => ok(/^file:|^https:\/\/fonts\.(googleapis|gstatic)\.com\//.test(r.url()), 'request ' + r.url()));
    await p.clock.install({ time: new Date('2026-12-23T10:00:00') });
    const check = async w => { n++; for (const r of await p.evaluate(look)) ok(false, `${name} ${w}: ${r}`); };
    const snap = async w => { if (out) await p.screenshot({ path: `${out}/${name}_${w}.png` }); };
    const kept = () => p.evaluate(k => JSON.parse(localStorage.getItem(k)), KEY), text = s => p.locator(s).first().textContent();
    await p.goto(url); await p.evaluate(() => document.fonts.ready); await p.clock.runFor(100); await check('home'); await snap('home'); ok(await p.locator('#weak').isDisabled(), 'no weak ones yet');

    // five quick questions: nothing is given away before the answer
    const five = [];
    await p.click('#quick');
    for (let i = 0; i < 5; i++) {
      await check('card'); if (i === 0) await snap('card'); await p.click('#start'); five.push(await p.evaluate(() => last)); await check('question'); ok(await p.locator('.fact,.trap').count() === 0, 'no facts before the answer');
      await p.clock.runFor(i === 1 ? 50000 : 12000); ok(await text('.clock') === (i === 1 ? '+5' : '33'), `clock says ${await text('.clock')}`); await check('question later'); if (i < 2) await snap(i ? 'over' : 'question');
      await p.click('#done'); const f = await p.locator('.fact').count(); ok(f >= 2 && f <= 4 && await p.locator('.trap').count() === 1, `${f} facts and a trap`); await check('facts'); if (i === 0) { await snap('facts'); await p.evaluate(() => scrollTo(0, 1e5)); await snap('facts2'); }
      await p.click(`[data-m=${['missed', 'had', 'half', 'missed', 'had'][i]}]`);
    }
    ok(new Set(five).size === 5, 'five different questions'); ok(await text('h1') === '2 of 5', 'result'); await check('result'); await snap('result');
    await p.click('#again'); const again = await p.evaluate(() => R.list.map(q => q.id)); ok(again.includes(five[0]) && again.includes(five[3]), 'the missed ones come back in the next round'); ok(!again.includes(five[1]), 'the good one does not'); ok(!again.includes(five[2]), 'the half one waits');
    await p.reload(); ok(Object.keys((await kept()).q).length === 5, 'kept over a reload'); ok(/^3 half or missed/.test(await text('#weak small')), 'three weak ones');
    await p.click('#weak'); ok(await p.evaluate(() => R.list.length) === 3, 'weak round has three'); await p.click('.x');

    // full panel: ten questions, the clock moves it on, facts only at the end
    await p.click('#panel'); await check('panel card'); await snap('panel'); await p.click('#start'); const ten = [], who = new Set();
    for (let i = 0; i < 10; i++) { ten.push(await p.evaluate(() => last)); who.add(await p.getAttribute('.field', 'data-j')); ok(await p.locator('.fact').count() === 0, 'panel shows no facts'); await check('panel question'); if (i % 3 === 0) await p.clock.runFor(45300); else { await p.clock.runFor(1000); await p.click('#done'); } }
    ok(new Set(ten).size === 10 && who.size === 4, 'ten questions from four kinds of judges'); ok(await text('h1') === 'Now the facts', 'panel ends'); await check('panel end'); await p.click('#start');
    for (let i = 0; i < 10; i++) { ok(await p.evaluate(() => R.list[R.i].id) === ten[i], 'facts in the same order'); await check('panel facts'); await p.click(`[data-m=${i % 2 ? 'had' : 'half'}]`); } ok(await text('h1') === '5 of 10', 'panel result'); await check('panel result'); await p.click('#home'); await check('home later'); await snap('home2');

    // every question, every fact page
    for (const id of await p.evaluate(() => B.q.map(q => q.id))) { await p.evaluate(id => { begin('quick', [Q[id]]); }, id); await p.click('#start'); await check('question ' + id); if (/plough|cost|ten|danger|works|words/.test(id)) await snap('q_' + id); await p.clock.runFor(1000); await p.click('#done'); await check('facts ' + id); if (/plough|cost|own|danger|works/.test(id)) await snap('f_' + id); }

    // the pitch: to title 7 when the minute is over, then all ten
    await p.evaluate(() => home()); await p.click('#pitch'); await check('pitch card'); await p.click('#start'); for (let i = 0; i < 6; i++) { await check('pitch ' + i); await p.clock.runFor(4000); await p.click('#done'); } await snap('pitch'); await p.clock.runFor(40000); ok(await text('h1') === '7 of 10', 'pitch stops at the minute'); await check('pitch end'); await snap('pitch_end');
    await p.click('#again'); await p.click('#start'); for (let i = 0; i < 10; i++) { await check('pitch ' + i); await p.clock.runFor(3000); await p.click('#done'); } ok(await text('h1') === 'All ten', 'all ten titles'); await p.click('#home'); ok(/title 10 of 10/.test(await text('#pitch small')), 'last pitch is remembered');

    // own numbers: kept, shown again with the question, still there after the progress is deleted
    await p.click('#own'); await check('own'); await snap('own'); await p.fill('#own-soil', '<b>21 N</b>, 5 pulls'); await p.reload(); await p.evaluate(() => begin('quick', [Q['t-own']])); await p.click('#start'); await p.clock.runFor(1000); await p.click('#done'); ok(await p.inputValue('#own-soil') === '<b>21 N</b>, 5 pulls', 'own number comes back'); ok(await text('.fact') === 'Your dart, pulled in garden soil<b>21 N</b>, 5 pulls', 'own number leads the facts'); await check('own number'); await snap('mine'); await p.click('.x');
    await p.click('#wipe'); await check('wipe'); await p.click('#wipe2'); const s = await kept(); ok(!Object.keys(s.q).length && /21 N/.test(s.own.soil), 'progress gone, own numbers kept');
    // the theme can be forced against the setting of the phone
    const [a, b] = await p.evaluate(() => ['light', 'dark'].map(t => { document.documentElement.dataset.theme = t; return getComputedStyle(document.body).backgroundColor; })); ok(a === 'rgb(232, 235, 230)' && b === 'rgb(23, 16, 11)', `forced themes ${a} ${b}`);
    await ctx.close(); console.log(`${name}: ${n} checks, ${bad} failed`);
  }
  { // a browser that keeps nothing, and broken old data
    const c1 = await browser.newContext({ viewport: { width: 390, height: 844 } }); await c1.addInitScript(() => ['localStorage', 'indexedDB'].forEach(k => Object.defineProperty(window, k, { get() { throw new Error('blocked'); } })));
    const p = await c1.newPage(); p.on('pageerror', e => ok(false, 'blocked: ' + e.message)); await p.goto(url); await p.waitForTimeout(200); ok(/does not let the page save/.test(await p.locator('.foot').textContent()), 'says that nothing is kept'); await p.click('#quick'); await p.click('#start'); await p.waitForTimeout(500); await p.click('#done'); await p.click('[data-m=had]'); ok(await p.locator('#start').count(), 'works without storage'); await c1.close();
    const c2 = await browser.newContext(); await c2.addInitScript(k => { try { localStorage.setItem(k, '{"n":"x","q":{"e-49":{"m":"no"},"gone":{},"e-far":null,"e-how":{"m":"half"}},"own":[1],"pitch":{}}'); } catch (e) { /* */ } }, KEY);
    const q = await c2.newPage(); q.on('pageerror', e => ok(false, 'broken data: ' + e.message)); await q.goto(url); ok(/^1 half/.test(await q.locator('#weak small').textContent()), 'takes the good part of broken data'); await c2.close();
  }
  await browser.close(); console.log(bad ? `${bad} of ${n} checks FAILED` : `all ${n} checks passed`); process.exit(bad ? 1 : 0);
})().catch(e => { console.log('CRASH', e.message.slice(0, 900)); process.exit(2); });
