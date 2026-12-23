// Plays through the whole page in a real browser. Run: NODE_PATH=$(npm root -g) node docs/learn/practice/browser_test.js [folder for pictures]
const { chromium } = require('playwright'), path = require('path');
const url = 'file://' + path.join(__dirname, 'index.html'), out = process.argv[2];
let n = 0, bad = 0; const ok = (c, w) => { n++; if (!c) { bad++; console.log('FAIL', w); } };
const SIZES = [['360', 360, 740, 'light', false], ['390', 390, 844, 'light', false], ['390dark', 390, 844, 'dark', true], ['1280', 1280, 800, 'light', false], ['1280dark', 1280, 800, 'dark', true]];

// what every screen has to keep: no sideways scroll, big targets, readable text, enough contrast of field text
const look = () => { const r = [], W = innerWidth;
  if (document.documentElement.scrollWidth > W) r.push('sideways scroll ' + document.documentElement.scrollWidth);
  for (const e of document.querySelectorAll('button,input,textarea,summary,a')) { const b = e.getBoundingClientRect(); if (!b.width) continue; if (b.height < 43.5 || b.width < 43.5) r.push(`small target ${e.textContent.slice(0, 20)} ${b.width.toFixed()}x${b.height.toFixed()}`); if (b.right > W + 1 || b.left < -1) r.push('outside: ' + e.textContent.slice(0, 20));
    if (/INPUT|TEXTAREA/.test(e.tagName) && parseFloat(getComputedStyle(e).fontSize) < 16) r.push('small input text'); }
  for (const e of document.querySelectorAll('#view p,#view span,#view h1,#view h2,#view dd,#view dt,#view text,#view figcaption')) { if (!e.textContent.trim()) continue; const m = e.ownerSVGElement ? e.getCTM().a : 1, f = parseFloat(getComputedStyle(e).fontSize) * m; if (f < 12.9) r.push(`small text ${f.toFixed(1)} ${e.textContent.slice(0, 20)}`);
    const b = e.getBoundingClientRect(); if (b.width && !e.closest('.core') && (b.right > W + 1 || b.left < -1)) r.push('text outside: ' + e.textContent.slice(0, 30)); }
  for (const s of document.querySelectorAll('.draw svg')) { const B = s.getBoundingClientRect(); for (const e of s.querySelectorAll('text')) { const b = e.getBoundingClientRect(); if (e.textContent.trim() && (b.left < B.left - 1 || b.right > B.right + 1 || b.top < B.top - 1 || b.bottom > B.bottom + 1)) r.push('drawing text cut: ' + e.textContent); } }
  return [...new Set(r)]; };

(async () => {
  const browser = await chromium.launch();
  for (const [name, width, height, colorScheme, calm] of SIZES) {
    const ctx = await browser.newContext({ viewport: { width, height }, colorScheme, reducedMotion: calm ? 'reduce' : 'no-preference', hasTouch: width < 500, isMobile: width < 500 });
    const p = await ctx.newPage(); p.on('pageerror', e => ok(false, `${name} error ${e.message}`)); p.on('console', m => m.type() === 'error' && ok(false, `${name} console ${m.text()}`)); p.on('request', r => ok(/^(file|data|blob):/.test(r.url()), 'request ' + r.url())); p.on('dialog', () => ok(false, 'dialog'));
    const check = async w => { for (const r of await p.evaluate(look)) ok(false, `${name} ${w}: ${r}`); n++; };
    const snap = async w => { if (out) await p.screenshot({ path: `${out}/t_${name}_${w}.png` }); };
    await p.goto(url); await check('home'); await snap('home');
    // a round of explaining
    await p.click('#start'); let i = 0;
    while (await p.locator('#open').count()) {
      await check(`round ${i}`); if (i === 0) { await p.click('text=One nudge'); await p.click('text=Write key words'); await p.fill('#own', '<b>wheels</b> dig, line pulls'); await check('key words'); }
      ok(!(await p.locator('.pt').count()), 'points are hidden before'); if (i === 1) await snap('ask');
      await p.click('#open'); const c = await p.locator('.pt').count(); ok(c >= 3 && c <= 5, 'points'); const take = i === 0 ? c : i === 1 ? 1 : c - 1;
      for (let k = 0; k < take; k++) await p.locator('.pt').nth(k).click();
      const lvl = await p.locator('.chips [aria-checked=true]').getAttribute('data-v'); ok(lvl === (take === c ? 'w' : take / c >= .6 ? '2' : 't'), `suggested ${lvl} for ${take} of ${c}`);
      await p.click('text=Check my answer'); await check(`points ${i}`); if (i === 0) { ok((await p.locator('.own').textContent()) === '<b>wheels</b> dig, line pulls', 'own words come back as text'); } if (i === 1) { await p.waitForTimeout(600); await snap('points'); }
      await p.click('#next'); if (++i > 14) break;
    }
    ok(i === 7, `round had ${i} questions, one of them twice`); ok((await p.locator('h1').textContent()) === 'Round finished', 'end of round'); await check('done'); await snap('done');
    // kept over a reload, and due again
    await p.goto('about:blank'); await p.goto(url); const kept = await p.evaluate(() => JSON.parse(localStorage.getItem('grappstar.practice.1'))); ok(Object.values(kept.q).filter(q => q.lvl).length === 6, 'six questions kept');
    await p.evaluate(() => { const k = 'grappstar.practice.1', s = JSON.parse(localStorage.getItem(k)); for (const q of Object.values(s.q)) q.due = '2020-01-01'; localStorage.setItem(k, JSON.stringify(s)); }); await p.goto('about:blank'); await p.goto(url); ok(/6 questions come back today/.test(await p.locator('#view').textContent()), 'six come back'); await check('home later'); await snap('home2');
    // every topic, every question, every drawing in all its positions
    const ids = await p.evaluate(() => ({ t: TOPICS.map(t => t.id), q: QUESTIONS.map(q => q.id), s: SUMS.map(s => s.id) }));
    for (const t of ids.t) { await p.evaluate(t => go('topic-' + t), t); await check('topic ' + t); }
    for (const q of ids.q) { await p.evaluate(q => go('q-' + q), q); const fold = p.locator('.draw[data-shut] > button'), has = await p.evaluate(q => !!(Q[q].live || Q[q].pic), q);
      if (has) { // folded on every visit; one tap opens it, below the ground after the answer, or above it before
        const shut = async w => ok(await fold.count() === 1 && !(await p.locator('.draw svg, .draw img, .draw input, .draw .say').count()), `${name} ${q} drawing is folded ${w}`);
        await shut('at first'); ok(/Answer first, then look at the/.test(await p.locator('.draw').textContent()), q + ' says answer first'); await check('folded ' + q);
        await p.click('#open'); await shut('after the points'); ok(await p.locator('.earth .pane').count() === 1, q + ' drawing goes to the points'); await fold.click(); ok(await p.locator('.earth .pane').locator('svg, img, .order, .pick').count() > 0, q + ' opens below'); await check('below ' + q); if (q === 'soil-1' || q === 'dart-1') { await p.locator('.pane').scrollIntoViewIfNeeded(); await snap('pane_' + q); }
        await p.evaluate(q => { go('home'); go('q-' + q); }, q); await shut('again'); if (q === 'soil-1') await snap('folded'); await fold.click(); ok(!(await fold.count()), q + ' one tap opens it');
      } else ok(!(await p.locator('.draw').count()), q + ' has no drawing');
      await check('q ' + q);
      for (const s of await p.locator('.draw input[type=range]').all()) for (const e of ['Home', 'PageUp', 'End']) { await s.focus(); await p.keyboard.press(e); await check(`${q} slider ${e}`); }
      for (const s of await p.locator('.draw [role=radio]').all()) { await s.click(); await check(`${q} choice`); }
      await p.click('#open'); await check('q open ' + q); }
    await p.evaluate(() => go('q-works-3')); await p.click('text=Open the game'); const order = await p.evaluate(() => ORDER); await p.locator('.order button', { hasText: order[3] }).click(); ok(/Not yet/.test(await p.locator('.order .say').textContent()), 'wrong step is refused'); for (const o of order) await p.locator('.order button', { hasText: o }).click(); ok(/one full round/.test(await p.locator('.order').textContent()), 'order game ends'); await check('order done');
    await p.evaluate(() => go('q-proof-2')); await p.click('text=Open the game'); for (let k = 0; k < 8; k++) { await p.locator('.draw .pick button').nth(k % 3).click(); await check('sorter'); await p.locator('.draw .b').click(); } ok(/of 8 right/.test(await p.locator('.draw').textContent()), 'sorter ends');
    // sums: nothing typed, wrong, usual mistake, with help, then alone
    await p.evaluate(() => go('sums')); await check('sums'); await snap('sums');
    for (const s of ids.s) {
      await p.evaluate(s => go('sum-' + s), s); await check('sum ' + s); await p.click('#check'); ok(/number first/.test(await p.locator('.verdict').textContent()), 'asks for a number');
      const [a, tr, say] = await p.evaluate(() => { const u = U[sum.id], t = u.traps(sum.p).find(([v]) => v > 0 && Math.abs(v - u.ans(sum.p)) > .15 * u.ans(sum.p)); return [nice(u.ans(sum.p)), t ? String(t[0]) : '99999', t ? t[1] : '']; });
      await p.fill('#answer', tr); await p.click('#check'); ok((await p.locator('.verdict').textContent()).length > 15, `${s} names the mistake`); if (s === 'energy') await snap('sum_wrong');
      while (await p.locator('#help:visible').count()) await p.click('#help'); await check('help ' + s); if (s === 'tipping') await snap('sum_help');
      await p.fill('#answer', a.replace('.', ',')); await p.keyboard.press('Enter'); ok(/^Right.*with help/.test(await p.locator('.verdict').textContent()), `${s} right with help`); await check('solved ' + s); if (s === 'slope') { await p.locator('#again').scrollIntoViewIfNeeded(); await snap('sum_done'); }
      const before = await p.evaluate(() => JSON.stringify(sum.p)); await p.click('#again'); ok(before !== await p.evaluate(() => JSON.stringify(sum.p)), 'new numbers'); await p.fill('#answer', await p.evaluate(() => nice(U[sum.id].ans(sum.p)))); await p.click('#check'); ok(/without help/.test(await p.locator('.verdict').textContent()), `${s} right alone`);
    }
    await p.evaluate(() => go('sums')); ok(/12 of 12 solved/.test(await p.locator('#view').textContent()), 'all sums solved'); await check('sums later');
    // judge round, with the clock put forward
    await p.click('[data-go=judge]'); await check('judge'); await snap('judge0'); await p.click('#begin'); await p.waitForTimeout(1100); ok(/^1:5\d$/.test(await p.locator('.clock').textContent()), 'clock runs'); ok(!(await p.locator('.draw').count()), 'no drawing under the clock'); await check('judge run'); await snap('judge');
    const seen = new Set(); for (const r of ['g', 'h', 's', 'g', 's']) { seen.add(await p.locator('h1').textContent()); await p.waitForTimeout(400); if (seen.size === 5) { await p.evaluate(() => { jr.end = Date.now() + 200; }); await p.waitForTimeout(600); ok(/Time/.test(await p.locator('#view [role=status]').first().textContent()), 'time is up'); await check('time up'); await snap('judge_up'); } await p.click(`[data-r=${r}]`); }
    ok(seen.size === 5, 'five different questions'); ok(/2 of 5 good/.test(await p.locator('#view').textContent()), 'result'); ok(!(await p.locator('.draw svg, .draw img').count()), 'drawings of the judge round are folded'); for (const s of await p.locator('summary').all()) await s.click(); await check('judge end folded'); while (await p.locator('.draw[data-shut] > button').count()) await p.locator('.draw[data-shut] > button').first().click(); await check('judge end'); await snap('judge_end');
    await p.click('#weak'); ok(/1 of 3/.test(await p.locator('.crumb').textContent()), 'weak ones to practise'); await p.click('[data-go=home]');
    // two steps to delete
    await p.click('text=Delete my progress'); await check('delete'); await p.click('text=Yes, delete'); ok((await p.evaluate(() => Object.keys(JSON.parse(localStorage.getItem('grappstar.practice.1')).q).length)) === 0, 'deleted');
    // back button of the browser
    await p.click('[data-go=sums]'); await p.click('[data-go=judge]'); await p.goBack(); await p.waitForTimeout(100); ok(/Sums with/.test(await p.locator('h1').textContent()), 'back button');
    await ctx.close(); console.log(`${name}: done, ${n} checks, ${bad} failed`);
  }
  { // a browser that keeps nothing, and broken old data
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } }); await ctx.addInitScript(() => ['localStorage', 'indexedDB'].forEach(k => Object.defineProperty(window, k, { get() { throw new Error('blocked'); } })));
    const p = await ctx.newPage(); p.on('pageerror', e => ok(false, 'blocked: ' + e.message)); await p.goto(url); await p.waitForTimeout(250); ok(/does not let the page keep/.test(await p.locator('#view').textContent()), 'says that nothing is kept'); await p.click('#start'); await p.click('#open'); await p.locator('.pt').first().click(); await p.click('#next'); ok(await p.locator('#open').count(), 'works without storage'); await ctx.close();
    const c2 = await browser.newContext(); await c2.addInitScript(() => { try { localStorage.setItem('grappstar.practice.1', '{"q":{"works-1":{"lvl":"x","got":"no"},"gone":{}},"s":7,"j":[1]}'); } catch (e) { /* */ } window.claude = { hot: { data: null, snapshot(f) { window.snap = f; }, ready(f) { setTimeout(() => f({}), 50); } } }; });
    const q = await c2.newPage(); q.on('pageerror', e => ok(false, 'broken data: ' + e.message)); await q.goto(url); await q.waitForTimeout(150); ok(await q.locator('#start').count(), 'starts with broken data and with the host'); ok(await q.evaluate(() => JSON.stringify(snap()).length > 20), 'gives its state to the host'); await c2.close();
  }
  await browser.close(); console.log(bad ? `${bad} of ${n} checks FAILED` : `all ${n} checks passed`); process.exit(bad ? 1 : 0);
})().catch(e => { console.log('CRASH', e.message.slice(0, 600)); process.exit(2); });
