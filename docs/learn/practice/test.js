// Checks the practice page without a browser. Run: node docs/learn/practice/test.js   (from anywhere)
// 1. every sum against the numbers of the project, 2. thousands of fresh numbers, 3. the drawings, 4. the words, 5. the built page.
const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '../../..'), read = f => fs.readFileSync(path.join(root, f), 'utf8');
const here = f => fs.readFileSync(path.join(__dirname, f), 'utf8');
const S = require('./sums.js'), C = require('./content.js');
Object.assign(globalThis, S, new Function(here('shapes.js') + ';return { DART, THROWS, EDGE }')());
const D = require('./draw.js');
let n = 0, bad = 0;
const ok = (c, what) => { n++; if (!c) { bad++; console.log('FAIL', what); } };
const near = (a, b, tol, what) => ok(Math.abs(a - b) <= tol * Math.abs(b), `${what}: page ${a}, project ${b}`);
const sum = id => S.SUMS.find(s => s.id === id), at = (id, p = {}) => { const s = sum(id); return s.ans({ ...s.ref, ...p }); };

// ---- 1. against the files of the project
const P = JSON.parse(read('base/out/d51/physics/d51_physics.json')), K = JSON.parse(read('kedge/phys37/calc37.json'));
const runs = [[1, P.one_spring], [2, P.two_springs], [3, P]];
for (const [k, r] of runs) {
  const h = r.at_34.hand_check, w = `${k} springs`;
  near(at('energy', { n: k }), r.at_34.energy_j, .005, `${w}: energy`);
  near(at('speed', { e: h.spring_j, loss: h.lost_j, g: h.moving_g }), h.v_mps, .005, `${w}: speed by hand`);
  near(S.throwBy(h.v_mps).x, h.range_no_drag_m, .01, `${w}: throw without the line`);
  near(at('throw', { v: r.at_34.v_muzzle }), r.at_34.range_m, .07, `${w}: throw against the full model`);
  near(at('draw', { n: k }), r.cock.torque_nm_full, .01, `${w}: turning force in the draw`);
  near(THROWS[k - 1].range, r.at_34.range_m, .001, `${w}: drawn flight path`);
}
near(at('throw'), P.at_34.range_m, .01, 'throw, three springs');
near(3 * (4 + 114 * .265), P.launch_accel.f_carriage_full_n, .005, 'pull of three springs');
for (const F of [40, 50]) near(at('line', { t: P.reel[`tow_${F}n`].full.wheel_nm }), F, .02, `line pull ${F} N`);
near(1.98, P.motor.gain_main, .005, 'first gears'); near(.65, P.reel.drive_efficiency, .005, 'rubbing to the drum'); near(1.09, P.reel.path_gain_tow, .005, 'rubbing of the line');
near(10.16, P.cock.shear_pin_nm, .001, 'filament fuse');
const post = Object.entries(K['stresses_75N_and_landing']).find(([k]) => k.startsWith('line tie post, the range'))[1];
near(at('post'), post.sigma_pinned_MPa, .01, 'stress in the post'); near(20 / at('post'), post.SF_vs_20_interlayer_pinned, .01, 'factor of the post');
near(75 * 198 / 75, K.stop_loads.v37['75N'].stop_N, .001, 'force on the step');
const fit = read('docs/rover/ROVER_FIT.md');
for (const m of [3, 5, 10, 15]) { const row = fit.match(new RegExp(`^\\| ${m} kg \\| (\\d+) \\| (\\d+) \\| (\\d+) \\|`, 'm')); [20, 30, 40].forEach((b, i) => near(at('tipping', { m, b }), +row[i + 1], .045, `tipping ${m} kg, ${b} cm`)); }
near(at('slope'), 6 * 9.81 * (.5 + .2 * Math.sqrt(3) / 2), .001, 'slope, launcher alone'); near(at('slope', { m: 50 }), 330, .01, 'slope, 50 kg');
near(at('heaviest'), 38 / (9.81 * .6732), .001, 'heaviest'); near(at('scale'), 38, .01, 'scale'); near(at('hang'), 137, .005, 'hang test'); near(at('battery'), 1.84, .01, 'battery');
const guide = read('docs/learn/KNOW_YOUR_MACHINE.md');
ok(/38 N/.test(guide) && /20 to 60/.test(guide), 'the guide still says 38 N, 20 to 60');
const sp = [[1, 1.86], [2, 4.63], [3, 6.68]]; for (const [k, e] of sp) near(e, .5 * .2547 * runs[k - 1][1].at_34.v_muzzle ** 2, .01, `energy of the dart, ${k} springs`);

// ---- 2. fresh numbers
for (const s of S.SUMS) {
  ok(s.name && s.short && s.unit && s.real, s.id + ' complete');
  for (let i = 0; i < 1500; i++) {
    const p = s.gen(Math.random), a = s.ans(p), st = s.steps(p), last = st[st.length - 1][1], shown = parseFloat(last.split('=').pop().trim());
    const w = `${s.id} ${JSON.stringify(p)}`;
    ok(isFinite(a) && a > 0 && a < 2000, w + ' sane'); ok(Math.abs(shown - a) <= .012 * a, `${w}: last step says ${shown}, answer ${a}`);
    ok(st.length >= 2 && st.every(x => x.length === 2 && !/NaN|undefined|Infinity/.test(x.join())), w + ' steps');
    ok(!/NaN|undefined|Infinity/.test(s.mean(p, a) + s.story(p) + s.given(p)), w + ' words');
    ok(S.checkSum(s, p, a).ok && S.checkSum(s, p, +a.toPrecision(3)).ok, w + ' right answer is right');
    ok(S.checkSum(s, p, S.readNumber(S.nice(a))).ok, w + ' rounded answer is right');
    for (const [v, say] of s.traps(p)) if (Math.abs(v - a) > s.tol * a && isFinite(v) && v > 0) { const c = S.checkSum(s, p, v); ok(!c.ok && c.say, `${w} trap ${say}`); }
    const [H, svg] = D.FIG[s.fig](p); if (i < 200) ok(H > 50 && H < 320 && !/NaN|undefined/.test(svg), w + ' drawing');
  }
  const [v, say] = s.traps(s.ref)[0]; ok(S.checkSum(s, s.ref, v).say === say, `${s.id}: the first usual mistake is named`);
}
for (const [t, v] of [['4,8', 4.8], ['4.8 m', 4.8], [' 12.14 N/mm²', 12.14], ['1 200', 1200], ['.5', .5], ['38 N', 38], ['1.2.3', NaN], ['abc', NaN], ['', NaN]]) ok(Object.is(S.readNumber(t), v), `reads "${t}"`);

// ---- 3. drawings that move
for (const [k, d] of Object.entries(D.LIVE)) {
  const vals = d.ctl.map(c => c.pick ? c.pick.map(x => x[0]) : [c.min, (c.min + c.max) / 2, c.max, c.v]);
  const all = vals.reduce((a, v) => a.flatMap(x => v.map(y => [...x, y])), [[]]);
  for (const v of all) { const s = Object.fromEntries(d.ctl.map((c, i) => [c.k, v[i]])), [H, svg] = d.svg(s); ok(H > 80 && (!d.H || H <= d.H) && !/NaN|undefined/.test(svg) && d.say(s), `${k} ${JSON.stringify(s)} ${H}`); }
}

// ---- 4. the words
const ids = C.QUESTIONS.map(q => q.id); ok(new Set(ids).size === ids.length, 'no id twice'); ok(C.TOPICS.length === 10, 'ten topics');
for (const t of C.TOPICS) { const l = C.QUESTIONS.filter(q => q.t === t.id).length; ok(l >= 4 && l <= 8, `${t.id} has ${l} questions`); }
for (const q of C.QUESTIONS) {
  ok(q.pts.length >= 3 && q.pts.length <= 5, q.id + ' points'); ok(q.q && q.who && q.nudge && q.trap && q.f.length === 2 && q.read, q.id + ' complete');
  if (q.pic) ok(C.PICS[q.pic], q.id + ' picture'); if (q.live) ok(D.LIVE[q.live] || ['order', 'sorter'].includes(q.live), q.id + ' drawing'); ok(!(q.pic && q.live), q.id + ' one picture');
  for (const s of [q.q, q.nudge, q.trap, ...q.pts, ...q.f]) for (const part of s.split(/(?<=[.?!:]) /)) ok(part.split(' ').length <= 26, `${q.id} long sentence: ${part}`);
}
const words = ['content.js', 'sums.js', 'draw.js', 'app.js', 'page.html'].map(here).join('\n');
ok(!/[\u2013\u2014]/.test(words.replace(/\[−–\]/g, '')), 'no long dashes');
for (const [re, what] of [[/\bD\d\d\b/, 'part code D..'], [/\bv3\d\b/, 'version code'], [/\bM[2-5] ?x/, 'screw code'], [/\bN20\b|\bESP32\b|\bPLA\b|\bTPU\b|\bPPA\b/, 'code of a motor or plastic'], [/\b(alert|confirm|prompt)\(/, 'browser dialog'], [/https?:\/\/(?!www\.w3\.org|doi\.org)/, 'address on the net'], [/\bfetch\(|XMLHttpRequest|WebSocket|sendBeacon/, 'network call'], [/40 ?% less|stuck every week/, 'a claim that was dropped'], [/@[a-z]+\.[a-z]/i, 'mail address']])
  { const m = (words.replace(/['"]http:\/\/www\.w3\.org[^'"]*/g, '')).match(re); ok(!m, `${what}: ${m}`); }

// ---- 5. the built page
const page = here('index.html');
ok(page.startsWith('<!DOCTYPE html>'), 'doctype'); ok(/<title>GrappStar practice<\/title>\s*<meta name="claude:search" content="([^"]{80,599})">/.test(page), 'title, then the search line'); ok(page.indexOf('<meta charset') < 1024, 'charset early');
ok(Buffer.byteLength(page) < 3e6, 'under 3 MB'); ok(!/\{\{/.test(page), 'all parts are in');
ok(!/(src|href)="(?!data:|#)[^"$]+"/.test(page), 'nothing from outside'); ok(!/url\((?!["']?data:)/.test(page), 'no outside url() in the style');
for (const f of ['content.js', 'sums.js', 'draw.js', 'app.js', 'style.css', 'shapes.js']) ok(page.includes(here(f)), `index.html is built from the present ${f}`);
ok(/own/.test(page.match(/The words in a competition have to be your own/) || ''), 'the line about your own words'); ok(page.includes('Nothing has been fired or pulled yet'), 'the line about nothing tested');

console.log(`${C.QUESTIONS.length} questions, ${C.QUESTIONS.filter(q => q.hard).length} of them in the judge round, ${S.SUMS.length} sums, ${Object.keys(D.LIVE).length + 2} drawings to move`);
console.log(bad ? `${bad} of ${n} checks FAILED` : `all ${n} checks passed`);
process.exit(bad ? 1 : 0);
