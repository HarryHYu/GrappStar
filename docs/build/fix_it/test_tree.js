// Walks the tree in fix_it.html, every way from the start to an end. node test_tree.js
// Checks: no dead ends, no circles, every page can be reached, three answers to every question, every picture is there, every dangerous
// page lies behind a red page, meter work only with the power off, at least 40 faults, no outside links, size.
const fs = require('fs'), path = require('path'), f = path.join(__dirname, 'fix_it.html'), H = fs.readFileSync(f, 'utf8');
const J = id => JSON.parse(H.match(new RegExp(`id="${id}">([\\s\\S]*?)</script>`))[1]), T = J('tree'), P = J('pics'), N = T.nodes, bad = []; let checks = 0;
const ok = (c, m) => { checks++; if (!c) bad.push(m) };
const out = n => n.k == 'm' ? n.items.map(x => x.go) : n.k == 'q' ? [n.yes, n.no, n.dk] : n.k == 's' ? [n.go] : n.still ? [n.still] : [];
for (const [i, n] of Object.entries(N)) {
  ok('mqse'.includes(n.k), `${i}: unknown kind`); for (const g of out(n)) ok(N[g], `${i}: leads to nothing: ${g}`);
  if (n.k == 'q') ok(n.yes && n.no && n.dk && n.q.trim().endsWith('?') || /\?/.test(n.q), `${i}: a question needs three answers`), ok(n.look?.length, `${i}: does not say what to look at`), ok(!(n.yes == n.no), `${i}: yes and no lead to the same page`);
  if (n.k == 'e' || n.k == 's') ok(n.do?.length, `${i}: says nothing to do`);
  if (n.k == 'm') ok(n.items.length > 1, `${i}: nothing to choose`);
  if (n.m) { ok(['VOLT', 'OHM', 'BEEP'].includes(n.m[0]) && n.m.length == 5 && n.m[1] && n.m[2] && n.m[3], `${i}: meter box not complete`); ok(n.pic, `${i}: meter without a picture`); if (n.m[0] != 'VOLT') ok(/_off$/.test(n.st), `${i}: beep or ohms need the power off`) }
  for (const p of [n.pic, ...(n.items || []).map(x => x.pic)]) if (p) ok(P[p] && (typeof P[p][0] == 'string' ? P[p][0].length > 500 : P[p][0].every(q => P['*'].v[q[0]] && q.length == 5)) && P[p][1] > 40, `${i}: picture missing: ${p}`);
  const t = JSON.stringify([n.q, n.t, n.look, n.do, n.m, n.note, n.items]); ok(!/[\u2013\u2014]/.test(t), `${i}: long dash`);
}
const stop = () => { if (bad.length) { console.log(bad.join('\n')); console.log(bad.length + ' WRONG'); process.exit(1) } }; stop();
// circles, reach, number of ways: every page once, after all pages it leads to
const col = {}, cnt = {}, len = {}; const visit = (i, st) => { if (col[i] == 2) return; if (col[i] == 1) { bad.push('circle: ' + st.slice(st.indexOf(i)).concat(i).join(' > ')); return } col[i] = 1; const o = [...new Set(out(N[i]))]; let c = 0, l = 0; for (const g of o) { visit(g, st.concat(i)); c += cnt[g] || 0; l = Math.max(l, (len[g] || 0) + 1) } cnt[i] = o.length ? c : 1; len[i] = l; col[i] = 2; checks++ };
visit(T.start, []); visit(T.danger, []);
for (const i in N) ok(col[i] == 2, `${i}: nobody can get here`);
// a real walk, page after page, of every way (it stops counting one by one at two million and trusts the sum above)
let ways = 0, ends = {}; const walk = (i, d) => { if (ways >= 2e6) return; if (d > 200) throw 'endless'; const o = [...new Set(out(N[i]))]; if (!o.length) { ways++; ends[i] = (ends[i] || 0) + 1; return } for (const g of o) walk(g, d + 1) };
if (!bad.length) { walk(T.start, 0); ok(ways == cnt[T.start] || ways >= 2e6, 'the two counts of the ways differ'); for (const e in ends) ok(N[e].k == 'e', `${e}: a way ends on a page that is no answer`) }
// danger: take the red pages (and the answer "no springs on") away; then no dangerous page may be reachable any more
for (const r of new Set(Object.values(N).map(n => n.risk).filter(Boolean))) {
  const seen = new Set(), q = [T.start, T.danger]; let n = 0;
  while (q.length) { const i = q.pop(); if (seen.has(i)) continue; seen.add(i); const x = N[i]; if (x.k == 's' && x.clr == r) continue; ok(x.risk != r, `${i}: danger ${r} without a red page before it`); if (x.k == 'm') x.items.forEach(y => q.push(y.go)); else for (const a of ['yes', 'no', 'dk', 'go', 'still']) if (x[a] && !(x.clr && x.clr[a] == r)) q.push(x[a]) }
  n = Object.values(N).filter(x => x.risk == r).length; console.log(`danger ${r}: ${n} pages, all behind a red page: ${!bad.some(b => b.includes('danger ' + r))}`);
}
// a loaded launcher: nobody gets to a shot, by motor or by crank, before the question whether the sled hangs on the tight rope (ATTACK_LAUNCHER_2, section 1)
{ const seen = new Set(), q = [T.start, T.danger], block = ['ld_line']; while (q.length) { const i = q.pop(); if (seen.has(i) || block.includes(i)) continue; seen.add(i); q.push(...out(N[i])) }
  for (const i of ['ld_shoot', 'ld_hand', 'ld_cut', 'ld_bar', 'ld_hang']) ok(N[i] && !seen.has(i), `${i}: a way to the shot without looking at the rope`);
  ok(N.ld_shoot.still == 'ld_again' && N.ld_again.no == 'ld_hang' && N.ld_again.dk == 'ask_s' && N.ld_bar2.no == 'ask_s', 'after a second missing shot: the rope first, then the crank'); ok(N.ld_line.no == 'ld_hang' && N.ld_line.dk == 'ask_s' && N.ld_hang.yes == 'ld_cut' && N.ld_hang.no == 'ask_s' && N.ld_hang.dk == 'ask_s', 'hard must lead to the cut only with the dart in it, not sure to asking');
  const cut = N.ld_cut.do, bar = cut.findIndex(x => /leans on the bar\? Never pull it, never cut/.test(x)), snip = cut.findIndex(x => /between drum and rail/.test(x)); ok(bar >= 0 && snip > bar, 'ld_cut: the rule for the red bar must stand before the cut') }
// the brake: the 10 minute test only after the pull test, and nobody is told to let go of the crank
ok(N.lb1.yes == 'lbp' && N.lbp.yes == 'lbp1' && ['no', 'dk'].every(a => N.lbp[a] != 'lbp1') && /5 kg.*10 kg.*15 kg/.test(N.lbp.look.join(' ')), 'the pull test must come before the 10 minute test');
for (const [i, n] of Object.entries(N)) ok(!/(^|[(:.] ?)let go of the crank/i.test((n.do || []).join(' ')), `${i}: tells somebody to let go of the crank`);
// the start asks for the day, four doors, and every small test hangs behind the first one
ok(N.home.t == 'What are you doing today?' && N.home.items.length == 4 && N.home.items[0].go == 'm_small', 'start: four doors, small tests first');
for (const m of ['m_sdrill', 'm_spull', 'm_ssand', 'm_stab', 'm_sprt', 'm_scam', 'm_eve', 'm_ee','m_winch','m_om','m_r11','m_hc','m_fb','m_wd']) ok(N[m] && T.faults.filter(x => N[m].items.some(y => y.go == x.go && y.t == x.t)).length >= 4, `${m}: fewer than four faults`);
for (const x of T.faults) ok(N[x.go], 'fault without a page: ' + x.t); ok(new Set(T.faults.map(x => x.t)).size >= 40, 'fewer than 40 faults');
ok(fs.statSync(f).size < 8e6, 'over 8 MB'); const bare = H.replace(/id="(tree|pics)">[\s\S]*?<\/script>/g, ''); ok(!/<(link|iframe|img[^>]+src="http|script[^>]+src)/i.test(bare) && !/(src|href)=["']?(https?:)?\/\//i.test(H), 'outside link'); ok(!/fetch\(|XMLHttp|import\(/.test(bare), 'loads something');
stop();
console.log(`${Object.keys(N).length} pages, ${new Set(T.faults.map(x => x.t)).size} different faults, ${cnt[T.start].toLocaleString('en')} ways from start to end (${ways.toLocaleString('en')} walked one by one), longest ${len[T.start]} steps, ${Object.keys(P).length - 1} pictures, ${checks} checks: ALL PASS`);
