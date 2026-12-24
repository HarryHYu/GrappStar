// The page itself: three ways to practise, progress in this browser only.
'use strict';

const KEY = 'grappstar.practice.1', ROUND = 6, CLOCK = 120;
const $ = (s, r = document) => r.querySelector(s);
const view = $('#view');
const Q = Object.fromEntries(QUESTIONS.map(q => [q.id, q])), T = Object.fromEntries(TOPICS.map(t => [t.id, t])), U = Object.fromEntries(SUMS.map(s => [s.id, s]));
const TICK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.500l5 5L19.500 7"/></svg>';

// h('p.quiet', {onclick}, 'text', child): everything a person typed goes in as text, never as markup
function h(sel, ...rest) {
  const [tag, ...cls] = sel.split('.'), e = document.createElement(tag);
  if (cls.length) e.className = cls.join(' ');
  if (tag === 'button') e.type = 'button';
  for (const r of rest.flat(3)) {
    if (r === null || r === undefined || r === false) continue;
    if (typeof r === 'object' && !(r instanceof Node)) for (const [k, v] of Object.entries(r)) { if (v === undefined || v === null) continue; if (k === 'html') e.innerHTML = v; else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v); }
    else e.append(r);
  }
  return e;
}
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;

// ---------------------------------------------------------------- progress
const blank = () => ({ q: {}, s: {}, j: [] });
let S = blank(), kept = true;
const day = (n = 0) => { const d = new Date(); d.setHours(12, 0, 0, 0); d.setDate(d.getDate() + n); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
const until = d => Math.round((new Date(d + 'T12:00') - new Date(day() + 'T12:00')) / 864e5);
function clean(o) { // only what this page can have written
  const n = blank(); if (!o || typeof o !== 'object') return n;
  for (const [id, r] of Object.entries(o.q || {})) if (Q[id] && r && typeof r === 'object') n.q[id] = { lvl: ['t', '2', 'w'].includes(r.lvl) ? r.lvl : undefined, due: /^\d{4}-\d\d-\d\d$/.test(r.due) ? r.due : undefined, got: Array.isArray(r.got) ? r.got.filter(i => Q[id].pts[i]) : [], n: +r.n || 0, run: +r.run || 0, own: typeof r.own === 'string' ? r.own.slice(0, 2000) : '' };
  for (const [id, r] of Object.entries(o.s || {})) if (U[id] && r && typeof r === 'object') n.s[id] = { n: +r.n || 0, alone: +r.alone || 0, run: +r.run || 0 };
  if (Array.isArray(o.j)) n.j = o.j.filter(r => r && Array.isArray(r.a)).slice(-20);
  return n;
}
/* KEEP TWICE begin. One text, the same in every page (testkit/tests/keep_twice_test.js compares). Source: testkit/tools/keep_twice.js
   Why: when a page is opened as a file, localStorage sometimes answers "empty" for a whole visit although the numbers are there (seen in 1 of 4 to 1 of 10 fast
   reloads, Chromium). A page that then saves writes over everything. So: keep the text in localStorage AND in IndexedDB, count the saves, take the newer one,
   and write nothing before both were asked. read(): what localStorage says now. write(text): keep it. better(text): called when the other store knows more.
   both(mine, theirs): optional, joins two texts when a second open page has saved. state(ok): can this browser keep anything? */
function keepTwice(KEY, better, state, both) {
  "use strict";
  var N = KEY + "#n", n = 0, ready = false, waiting = null, line = Promise.resolve();
  function ls(f) { try { return f(window.localStorage); } catch (e) { return null; } }
  function db(f) {
    var work = new Promise(function (yes, no) {
      var q = window.indexedDB.open("keep_twice:" + KEY, 1);
      q.onupgradeneeded = function () { q.result.createObjectStore("s"); }; q.onerror = q.onblocked = function () { no(q.error); };
      q.onsuccess = function () { var d = q.result, out, t; try { t = d.transaction("s", "readwrite"); } catch (e) { d.close(); no(e); return; }
        t.oncomplete = function () { d.close(); yes(out); }; t.onerror = t.onabort = function () { d.close(); no(t.error); };
        var s = t.objectStore("s"), g = s.get("a"); g.onsuccess = function () { out = f(g.result || null, s); }; };
    });
    return Promise.race([work, new Promise(function (_, no) { setTimeout(function () { no(new Error("slow")); }, 4000); })]);
  }
  function lsWrite(t) { return !!ls(function (l) { l.setItem(KEY, t); l.setItem(N, String(n)); return l.getItem(KEY) === t; }); }
  function write(t) {
    if (!ready) { waiting = t; return; }
    var was = n; n = was + 1; var a = lsWrite(t), mine = n;
    line = line.then(function () { return db(function (o, s) { var x = t, k = mine; if (o && o.n > was && both) { x = both(t, o.t); k = o.n + 1; } else if (o && o.n >= k) k = o.n + 1; s.put({ n: k, t: x }, "a"); return { n: k, t: x }; }); })
      .then(function (r) { if (r.n > n) n = r.n; if (r.t !== t && mine + 1 >= n) { lsWrite(r.t); better(r.t); } state(true); }, function () { state(a); });
  }
  var first = db(function (o) { return o; }).then(function (o) { return { o: o, ok: true }; }, function () { return { o: null, ok: false }; }).then(function (r) {
    var m = +ls(function (l) { return l.getItem(N); }) || 0, here = ls(function (l) { return l.getItem(KEY); }), can = r.ok || !!ls(function (l) { l.setItem(KEY + "#try", "1"); var y = l.getItem(KEY + "#try") === "1"; l.removeItem(KEY + "#try"); return y; });
    n = Math.max(m, r.o ? r.o.n : 0); ready = true; state(can);
    if (r.o && (here === null || r.o.n > m)) { waiting = null; better(r.o.t); }                    /* localStorage was blind or old */
    else if (waiting !== null) { var w = waiting; waiting = null; write(w); } else if (here !== null && !r.o && r.ok) write(here);      /* numbers of the older page: make the second copy */
  });
  return { read: function () { return ls(function (l) { return l.getItem(KEY); }); }, write: write, done: function () { return first.then(function () { return line; }); } };
}
/* KEEP TWICE end */
let KEPT = null;
const take = t => { try { S = clean(JSON.parse(t)); } catch (e) { S = blank(); } };
function load() { KEPT = KEPT || keepTwice(KEY, t => { take(t); render(true); }, ok => { if (ok !== kept) { kept = ok; if (route === 'home') render(true); } }); take(KEPT.read()); }
function save() { if (KEPT) KEPT.write(JSON.stringify(S)); }
const rec = id => S.q[id] || (S.q[id] = { got: [], n: 0, run: 0, own: '' });
const seen = id => !!(S.q[id] && S.q[id].lvl);
const due = id => seen(id) && S.q[id].due <= day();
const DEEP = { t: .2, '2': .55, w: 1 };
const depth = id => seen(id) ? DEEP[S.q[id].lvl] : 0;
const inTopic = t => QUESTIONS.filter(q => q.t === t);
const share = t => { const l = inTopic(t); return l.reduce((a, q) => a + depth(q.id), 0) / l.length; };
const when = id => !seen(id) ? 'new' : due(id) ? 'today' : until(S.q[id].due) === 1 ? 'tomorrow' : `in ${until(S.q[id].due)} days`;

// ---------------------------------------------------------------- moving about
let route = 'home', ses = null, sum = null, jr = null, tick = 0;
function go(r, focus = true) {
  route = r; if (jr && r !== 'judge') jr = null;
  try { if (location.hash !== '#' + r) location.hash = r; } catch (e) { /* works without */ }
  render(focus);
}
addEventListener('hashchange', () => { const r = location.hash.slice(1) || 'home'; if (r !== route) { route = r; if (r !== 'judge') jr = null; render(true); } });
document.querySelectorAll('[data-go]').forEach(b => b.addEventListener('click', () => { if (b.dataset.go !== 'judge') jr = null; go(b.dataset.go); }));
$('#mark').addEventListener('click', () => go('home'));

function render(focus) {
  clearInterval(tick);
  const [, kind, id] = route.match(/^(topic|q|sum)-(.+)$/) || [];
  const page = kind === 'topic' && T[id] ? () => topicPage(T[id]) : kind === 'q' && Q[id] ? () => askPage(Q[id]) : kind === 'sum' && U[id] ? () => sumPage(U[id]) : route === 'sums' ? sumsPage : route === 'judge' ? judgePage : route === 'done' && ses ? donePage : homePage;
  view.replaceChildren(...page().filter(Boolean));
  const tab = kind === 'sum' || route === 'sums' ? 'sums' : route === 'judge' ? 'judge' : 'home';
  document.querySelectorAll('[data-go]').forEach(b => b.dataset.go === tab ? b.setAttribute('aria-current', 'page') : b.removeAttribute('aria-current'));
  if (focus) { scrollTo(0, 0); const t = $('h1', view); if (t) { t.tabIndex = -1; t.focus({ preventScroll: true }); } }
}
const air = (...k) => h('section.air', h('div.wrap.stack', k));
const lid = () => h('div.lid', { 'aria-hidden': 'true', html: `<svg viewBox="0 0 1600 40" preserveAspectRatio="none"><path d="${EDGE}"/></svg>` });
const earth = (...k) => h('section.earth', h('div.wrap.stack', k));
const bore = d => h('div.bore', { 'aria-hidden': 'true' }, h('i', { style: `--d:${d}` }));

// ---------------------------------------------------------------- explain: start page
function pickRound() {
  const now = QUESTIONS.filter(q => due(q.id)).sort((a, b) => depth(a.id) - depth(b.id)).map(q => q.id).slice(0, ROUND);
  const by = TOPICS.map(t => ({ s: inTopic(t.id).filter(q => seen(q.id)).length, l: inTopic(t.id).filter(q => !seen(q.id)).map(q => q.id) })).sort((a, b) => a.s - b.s);
  const fresh = []; for (let i = 0; fresh.length < ROUND && i < 8; i++) for (const t of by) if (t.l[i] && fresh.length < ROUND) fresh.push(t.l[i]);
  let list = [...now, ...fresh].slice(0, ROUND);
  if (!list.length) list = QUESTIONS.filter(q => seen(q.id)).sort((a, b) => S.q[a.id].due < S.q[b.id].due ? -1 : 1).slice(0, ROUND).map(q => q.id);
  return { list, now: list.filter(due).length, fresh: list.filter(i => !seen(i)).length };
}
const start = list => { ses = { list: [...list], i: 0, said: 0, all: 0, back: [] }; go('q-' + list[0]); };
function homePage() {
  const r = pickRound(), firm = QUESTIONS.filter(q => depth(q.id) === 1).length, any = QUESTIONS.some(q => seen(q.id));
  const back = QUESTIONS.filter(q => due(q.id)).length;
  const what = r.now && r.fresh ? `${r.now} that ${r.now === 1 ? 'comes' : 'come'} back today, ${r.fresh} new.` : r.now ? `${plural(back, 'question')} ${back === 1 ? 'comes' : 'come'} back today.` : r.fresh ? (any ? 'Nothing comes back today, so these are new.' : 'A mix from all topics.') : 'Nothing is due. These come next.';
  return [air(h('h1', 'Can you explain your own machine?'),
    h('p', 'A judge asks. You answer out loud, in your own words. Then you check which points you really said.'),
    h('div.stack', h('button.b.main.wide', { id: 'start', onclick: () => start(r.list) }, `Start with ${plural(r.list.length, 'question')}`), h('p.quiet', what)),
    kept ? null : h('p.warn', 'This browser does not let the page keep anything. You can practise, but your progress is gone when you close it.')),
  lid(),
  earth(h('div.core', { 'aria-hidden': 'true' }, TOPICS.map(t => h('div', bore(share(t.id)), h('span', t.name)))),
    h('p.quiet', `Each drill is one topic. It goes deeper when you get firm. ${firm} of ${QUESTIONS.length} questions are firm.`),
    h('ul.list.cols.full', TOPICS.map(t => { const l = inTopic(t.id), d = l.filter(q => due(q.id)).length, f = l.filter(q => depth(q.id) === 1).length, s = l.some(q => seen(q.id));
      return h('li', h('button', { onclick: () => go('topic-' + t.id) }, h('span.nm', t.name), h('span.st' + (d ? '.now' : ''), d ? `${d} today` : s ? `${f} of ${l.length} firm` : plural(l.length, 'question')))); })),
    h('h2', 'Good to know'),
    h('div.notes', h('p', 'The words in a competition have to be your own. The points here are facts to check yourself with, not sentences to learn.'),
      h('p', 'Nothing has been fired or pulled yet. Every force, speed and distance here is calculated, unless it says measured.'),
      h('p', 'The facts are from 24 December 2026. When you measure something yourself, say your measured number first.')),
    resetBox())];
}
function resetBox() {
  const box = h('div'), ask = () => box.replaceChildren(h('p', 'Delete all progress and all key words in this browser?'), h('div.row', { style: 'margin-top:10px' }, h('button.b', { onclick: () => { S = blank(); save(); ses = null; render(true); } }, 'Yes, delete'), h('button.b', { onclick: idle }, 'No, keep it'))), idle = () => box.replaceChildren(h('button.link', { onclick: ask }, 'Delete my progress'));
  idle(); return box;
}
function topicPage(t) {
  const l = inTopic(t.id), order = [...l].sort((a, b) => (due(b.id) - due(a.id)) || (seen(a.id) - seen(b.id)) || (depth(a.id) - depth(b.id)));
  return [air(h('button.link', { onclick: () => go('home') }, 'All topics'), h('h1', t.name),
    h('button.b.main.wide', { onclick: () => start(order.map(q => q.id)) }, `Practise all ${l.length}`)),
  lid(), earth(h('div.bored', bore(share(t.id)), h('ul.list', l.map(q => h('li', h('button', { onclick: () => { ses = null; go('q-' + q.id); } }, h('span.nm', q.q), h('span.st' + (due(q.id) ? '.now' : ''), when(q.id))))))))];
}

// ---------------------------------------------------------------- explain: one question
function askPage(q) {
  const r = rec(q.id), old = seen(q.id), step = ses && ses.list[ses.i] === q.id;
  if (!step) ses = null;
  const got = new Set();
  const nudge = h('p.nudge', { hidden: '' }, q.nudge);
  const own = h('div', { hidden: '' }, h('label', { for: 'own' }, 'Your key words. They stay in this browser.'), h('textarea', { id: 'own', maxlength: 2000, style: 'margin-top:6px', oninput: e => { r.own = e.target.value; clearTimeout(own.t); own.t = setTimeout(save, 300); } }));
  const before = r.own;
  const pic = drawing(q, true), side = pic && h('div', { class: 'side', style: 'margin-top:20px' }, pic);
  const open = h('button.b.main.wide', { id: 'open', onclick: () => { ground.replaceChildren(...points()); open.hidden = true; tools.hidden = true; own.hidden = true; const t = $('h2', ground); t.tabIndex = -1; t.focus({ preventScroll: true }); t.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); } }, 'I said it out loud. Check me');
  const tools = h('div.row', h('button.b', { onclick: e => { nudge.hidden = false; e.target.hidden = true; } }, 'One nudge'), h('button.b', { onclick: e => { own.hidden = false; e.target.hidden = true; $('textarea', own).focus(); } }, 'Write key words'));
  const ground = h('div.wrap.stack', h('div.bored', { style: 'min-height:120px' }, bore(0), h('p.quiet', 'The points lie down here. Say your answer first, as if the judge stood in front of you.')));

  const points = () => {
    const rod = bore(0), list = h('div', q.pts.map((p, i) => h('button.pt', { role: 'checkbox', 'aria-checked': 'false', onclick: e => { const b = e.currentTarget; got.has(i) ? got.delete(i) : got.add(i); b.setAttribute('aria-checked', got.has(i)); rod.firstChild.style.setProperty('--d', got.size / q.pts.length); advise(); } }, h('span', p), h('span.box', { html: TICK }))));
    const say = h('p', { role: 'status' }), week = r.lvl === 'w' && r.run > 0;
    const opts = [['t', 'Again today', 0], ['2', 'In 2 days', 2], ['w', week ? 'In 3 weeks' : 'In a week', week ? 21 : 7]];
    let lvl = 't', mine = false;
    const chips = h('div.chips', { role: 'radiogroup', 'aria-label': 'When should this question come back?' }, opts.map(([v, w]) => h('button', { role: 'radio', 'data-v': v, onclick: () => { mine = true; lvl = v; paint(); } }, w)));
    const paint = () => chips.querySelectorAll('button').forEach(b => b.setAttribute('aria-checked', b.dataset.v === lvl));
    const advise = () => { const s = got.size / q.pts.length; if (!mine) lvl = s === 1 ? 'w' : s >= .6 ? '2' : 't'; say.textContent = got.size === q.pts.length ? 'You had every point.' : got.size ? `${got.size} of ${q.pts.length}. Say the missing ones now, in your own words.` : 'Tap only what you really said.'; paint(); };
    const next = h('button.b.main.wide', { id: 'next', onclick: () => {
      const o = opts.find(x => x[0] === lvl); r.got = [...got]; r.n++; r.run = lvl === 'w' ? r.run + 1 : 0; r.lvl = lvl; r.due = day(o[2]); save();
      if (!ses) return go('topic-' + q.t);
      ses.said += got.size; ses.all += q.pts.length; if (lvl === 't') { if (!ses.back.includes(q.id)) { ses.back.push(q.id); ses.list.push(q.id); } }
      ses.i++; go(ses.i < ses.list.length ? 'q-' + ses.list[ses.i] : 'done');
    } }, !ses ? 'Keep it, back to the topic' : ses.i + 1 < ses.list.length ? 'Next question' : 'Finish');
    const follow = h('div.stack', { hidden: '' }, h('p.quiet', 'Your answer should touch this:'), h('p', q.f[1]));
    advise();
    return [h('div.bored', rod, h('h2', { style: 'margin-bottom:8px' }, 'Which of these points did you say?'), list), say, pic && pic.dataset.shut ? (side.remove(), pic.classList.add('pane'), $('p', pic).textContent = `Now look at the ${pic.dataset.shut}.`, pic) : null,
      r.own || before ? h('div', h('p.quiet', old && r.own === before ? 'Your key words from last time' : 'Your key words'), h('p.own', r.own || before)) : null,
      h('h2', 'Then they ask: ' + q.f[0]), h('p', 'Say your answer out loud again.'), h('button.b', { onclick: e => { follow.hidden = false; e.target.hidden = true; } }, 'Check my answer'), follow,
      h('div.trap', h('b', 'The trap. '), q.trap),
      h('p.quiet', typeof q.read === 'number' ? `To read again: part ${q.read} of the study guide.` : `To read again: ${q.read}.`),
      /university/.test(q.q + q.pts) ? h('p.quiet', 'The university team of 2025: ', h('a', { href: 'https://doi.org/10.1109/ICRA55743.2025.11128100', rel: 'noopener', style: 'display:inline-block;padding:13px 0' }, 'their paper, ICRA 2025, pages 13443 to 13449'), '.') : null,
      h('h2', 'When should it come back?'), chips, next].filter(Boolean);
  };
  const left = h('div.stack', h('p.who', q.who), h('h1', q.q), nudge, tools, own, open);
  return [h('section.air', h('div.wrap' + (pic ? '.two' : ''), h('div.crumb', h('button.link', { onclick: () => go('topic-' + q.t) }, T[q.t].name), h('span.quiet', ses ? `${ses.i + 1} of ${ses.list.length}` : when(q.id))), left, side)), lid(), h('section.earth', ground)];
}
function donePage() {
  const weak = ses.back.map(id => Q[id]), r = pickRound();
  return [air(h('h1', 'Round finished'), h('p', `You said ${ses.said} of ${ses.all} points.`), h('div.row', h('button.b.main', { onclick: () => start(r.list) }, 'Another round'), h('button.b', { onclick: () => go('home') }, 'All topics'))),
    lid(), earth(weak.length ? [h('h2', 'These were shallow today'), h('ul.list', weak.map(q => h('li', h('button', { onclick: () => { ses = null; go('q-' + q.id); } }, h('span.nm', q.q), h('span.st', when(q.id))))))] : h('p', 'Nothing was left for today. Try a judge round next, with the clock.'),
      h('p.quiet', 'Better: explain one of them to a real person tonight. Ask that person what they did not understand.'))];
}

// ---------------------------------------------------------------- drawings you can move
// every picture, drawing and game starts folded, because most of them show a part of the answer; one tap opens it
function drawing(q, first) {
  if (!q.live && !q.pic) return null;
  const word = !q.live ? 'picture' : q.live === 'order' || q.live === 'sorter' ? 'game' : 'drawing';
  const box = h('div.draw', { 'data-shut': word }, first ? h('p.quiet', `Answer first, then look at the ${word}.`) : null, h('button.b', { style: first ? 'margin-top:8px' : null, onclick: () => { delete box.dataset.shut;
    box.replaceChildren(...(!q.live ? [h('figure', h('img', { src: PIX[q.pic], alt: PICS[q.pic] }), h('figcaption', PICS[q.pic]))] : q.live === 'order' ? orderGame() : q.live === 'sorter' ? sortGame() : moving(LIVE[q.live])));
    const f = $('input, button', box); if (f) f.focus({ preventScroll: true }); } }, `Open the ${word}`));
  return box;
}
let made = 0;
function moving(D) {
  const s = {}, pic = h('div'), say = h('p.say', { role: 'status' }), outs = {};
  const paint = () => { const [H, inner] = D.svg(s), V = D.H || H; pic.innerHTML = `<svg viewBox="0 ${H - V} 340 ${V}" aria-hidden="true">${inner}</svg>`; say.textContent = D.say(s); for (const c of D.ctl) if (outs[c.k]) outs[c.k].textContent = `${s[c.k]}${c.unit === '°' || c.unit === '%' ? '' : ' '}${c.unit}`; };
  const ctl = D.ctl.map((c, i) => { s[c.k] = c.v; const id = `c-${c.k}-${i}-${++made}`;
    if (!c.pick) { outs[c.k] = h('output', { for: id }); return h('div.ctl', h('label', { for: id }, c.label, outs[c.k]), h('input', { type: 'range', id, min: c.min, max: c.max, step: c.step, value: c.v, oninput: e => { s[c.k] = +e.target.value; paint(); } })); }
    const g = h('div.pick', { role: 'radiogroup', 'aria-label': c.label }, c.pick.map(([v, w]) => h('button', { role: 'radio', 'aria-checked': v === c.v, onclick: e => { s[c.k] = v; g.querySelectorAll('button').forEach(b => b.setAttribute('aria-checked', b === e.currentTarget)); paint(); } }, w)));
    return h('div.ctl', h('div.lb', c.label), g); });
  paint(); return [pic, ...ctl, say];
}
function orderGame() {
  let at = 0; const done = h('div'), left = h('div'), say = h('p.say', { role: 'status' }, 'Which step comes first? Tap it.');
  for (const t of shuffle(ORDER)) left.append(h('button', { onclick: e => { const b = e.currentTarget;
    if (t === ORDER[at]) { at++; b.remove(); done.append(h('p.done', { 'data-n': at }, t)); say.textContent = at === ORDER.length ? 'That is one full round. Now tell it without looking.' : 'Right. What comes next?'; left.querySelectorAll('.no').forEach(x => x.classList.remove('no')); }
    else { b.classList.remove('shake'); void b.offsetWidth; b.classList.add('shake', 'no'); say.textContent = 'Not yet. What must have happened before that?'; } } }, t));
  return [h('div.order', say, done, left)];
}
function sortGame() {
  const list = shuffle(SORT); let i = 0, good = 0; const card = h('div.stack');
  const show = () => { if (i === list.length) return card.replaceChildren(h('p.say', { role: 'status' }, `${good} of ${list.length} right. Now find one more of each kind in your own notes.`), h('button.b', { onclick: () => { i = good = 0; show(); } }, 'Again'));
    const [t, k, why] = list[i], say = h('p.say', { role: 'status' }, 'Measured, calculated or guessed?');
    const g = h('div.pick', { role: 'group', 'aria-label': 'Kind of number' }, [['m', 'Measured'], ['c', 'Calculated'], ['g', 'Guessed']].map(([v, w]) => h('button', { onclick: () => { const ok = v === k; if (ok) good++; say.textContent = (ok ? 'Right. ' : 'No. ') + why; g.replaceWith(nxt); nxt.focus({ preventScroll: true }); } }, w)));
    const nxt = h('button.b', { onclick: () => { i++; show(); } }, i + 1 < list.length ? 'Next number' : 'Done');
    card.replaceChildren(h('p.quiet', `Number ${i + 1} of ${list.length}`), h('h2', t), g, say); };
  show(); return [card];
}

// ---------------------------------------------------------------- sums
const freshSum = u => { let p; for (let i = 0; i < 9; i++) { p = u.gen(Math.random); if (!sum || sum.id !== u.id || JSON.stringify(p) !== JSON.stringify(sum.p)) break; } sum = { id: u.id, p, shown: 0, tries: 0, typed: '', done: false }; };
const sumState = id => { const r = S.s[id]; return !r || !r.n ? 'new' : r.run >= 2 ? 'firm' : r.alone ? 'solved alone' : 'with help'; };
function sumsPage() {
  const ok = SUMS.filter(u => S.s[u.id] && S.s[u.id].alone).length;
  const next = [...SUMS].sort((a, b) => ((S.s[a.id] || {}).run || 0) - ((S.s[b.id] || {}).run || 0) || ((S.s[a.id] || {}).n || 0) - ((S.s[b.id] || {}).n || 0))[0];
  return [air(h('h1', 'Sums with fresh numbers'), h('p', 'Paper, pencil and a calculator. If a judge changes one number, you can still do it.'),
    h('button.b.main.wide', { onclick: () => { sum = null; go('sum-' + next.id); } }, 'Start: ' + next.name), h('p.quiet', `${ok} of ${SUMS.length} solved without help so far.`)),
  lid(), earth(h('div.bored.full', bore(ok / SUMS.length), h('ul.list.cols', SUMS.map(u => h('li', h('button', { onclick: () => { sum = null; go('sum-' + u.id); } }, h('span.nm', u.name), h('span.st', sumState(u.id)), h('span.sub', u.short)))))))];
}
function sumPage(u) {
  if (!sum || sum.id !== u.id) freshSum(u);
  const p = sum.p, st = u.steps(p), [H, inner] = FIG[u.fig](p);
  const verdict = h('p.verdict', { role: 'status' }), help = h('ol.help'), after = h('div.stack', { hidden: '' });
  const field = h('input', { id: 'answer', inputmode: 'decimal', autocomplete: 'off', enterkeyhint: 'done', 'aria-label': `Your answer in ${u.unit}`, onkeydown: e => { if (e.key === 'Enter') { e.preventDefault(); check(); } }, oninput: e => { sum.typed = e.target.value; } });
  field.value = sum.typed;
  const more = h('button.b', { id: 'help', onclick: () => { sum.shown++; steps(); } });
  const steps = () => { help.replaceChildren(...st.slice(0, Math.ceil(sum.shown / 2)).map(([idea, calc], i) => h('li', h('p', idea), sum.shown >= 2 * i + 2 ? h('p.calc', calc) : null))); more.hidden = sum.done || sum.shown >= st.length * 2; more.textContent = !sum.shown ? 'Help with the first step' : sum.shown % 2 ? 'Show the numbers' : 'Next step'; };
  const finish = () => { const a = u.ans(p); sum.done = true; steps(); go1.hidden = true; verdict.className = 'verdict yes'; verdict.textContent = `Right: ${nice(a)} ${u.unit}${sum.shown ? ', with help.' : ', without help.'}`;
    after.hidden = false; after.replaceChildren(h('h2', 'What it means'), h('p', u.mean(p, a)), h('h2', 'The real machine'), h('p', u.real), h('p.quiet', 'Now say out loud why each step is there. That is what a judge asks.'),
      h('div.row', h('button.b.main', { id: 'again', onclick: () => { freshSum(u); render(true); } }, 'New numbers'), h('button.b', { onclick: () => go('sums') }, 'Other sums'))); };
  const check = () => { if (sum.done) return; const x = readNumber(field.value); verdict.className = 'verdict no';
    if (!isFinite(x)) { verdict.textContent = 'Type a number first, for example 12.5'; return field.focus(); }
    const c = checkSum(u, p, x); sum.tries++;
    if (!c.ok) { verdict.textContent = c.say + (sum.tries > 2 && !sum.shown ? ' Take the first step from the help.' : ''); return; }
    const r = S.s[u.id] || (S.s[u.id] = { n: 0, alone: 0, run: 0 }); r.n++; if (sum.shown) r.run = 0; else { r.alone++; r.run++; } save(); field.blur(); finish(); };
  const go1 = h('button.b.main', { id: 'check', onclick: check }, 'Check');
  steps(); if (sum.done) finish();
  return [h('section.air', h('div.wrap.two', h('div.crumb', h('button.link', { onclick: () => go('sums') }, 'All sums')),
    h('div.stack', h('h1', u.name), h('p', u.story(p)), h('dl.given', u.given(p).map(([a, b]) => [h('dt', a), h('dd', b)]))),
    h('div.draw', { style: 'margin-top:18px', html: `<svg viewBox="0 0 340 ${H}" aria-hidden="true">${inner}</svg>` }))),
  lid(), earth(h('div', h('label', { for: 'answer' }, 'Your answer'), h('div.ask', { style: 'margin-top:6px' }, field, h('span.u', u.unit), go1)), verdict, help, more, after)];
}

// ---------------------------------------------------------------- judge round
const clockText = s => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
function judgePage() { return !jr ? judgeStart() : jr.over ? judgeEnd() : judgeAsk(); }
function judgeStart() {
  const last = S.j[S.j.length - 1];
  return [air(h('h1', 'Two minutes with a judge'), h('p', 'Hard questions come one after the other. You answer out loud. Then you rate yourself, honestly, and the next one comes.'),
    h('button.b.main.wide', { id: 'begin', onclick: judgeGo }, 'Start the clock')),
  lid(), earth(h('h2', 'How a good answer sounds'), h('div.notes', h('p', 'Begin with yes, no, or we do not know yet.'), h('p', 'Then one number or one reason. Say if it is measured or calculated.'), h('p', 'Then stop. Let them ask again.')),
    h('p.quiet', 'You can also give the phone to somebody else and let that person read the questions.'),
    last ? h('p.quiet', `Last round: ${last.a.filter(x => x[1] === 'g').length} good of ${last.a.length}.`) : null)];
}
function judgeGo() {
  const last = new Set((S.j[S.j.length - 1] || { a: [] }).a.map(x => x[0]));
  const pool = shuffle(QUESTIONS.filter(q => q.hard)).sort((a, b) => last.has(a.id) - last.has(b.id)), list = []; // no topic twice in a row
  while (pool.length) { const k = Math.max(0, pool.findIndex(q => !list.length || q.t !== list[list.length - 1].t)); list.push(pool.splice(k, 1)[0]); }
  jr = { list: list.map(q => q.id), i: 0, a: [], end: Date.now() + CLOCK * 1000, t: 0, over: false }; go('judge');
}
function judgeAsk() {
  const q = Q[jr.list[jr.i]], clock = h('div.clock', { role: 'timer', 'aria-label': 'Time left' }), rope = h('i'), who = h('p.who', q.who), ask = h('h1', q.q), late = h('p', { role: 'status' }), rem = h('p.quiet', 'Yes, no, or we do not know. Then one number. Then stop.');
  const run = () => { const s = Math.max(0, Math.ceil((jr.end - Date.now()) / 1000)); clock.textContent = clockText(s); rope.style.transform = `scaleX(${Math.min(1, s / CLOCK)})`; if (!s) { late.textContent = 'Time. Finish your sentence, then rate it.'; clearInterval(tick); } };
  const rate = v => { if (Date.now() - jr.t < 350) return; jr.t = Date.now(); jr.a.push([q.id, v]); jr.i++; if (Date.now() >= jr.end || jr.i >= jr.list.length) judgeStop(); else render(true); };
  run(); tick = setInterval(run, 200);
  return [air(clock, h('div.tape', { 'aria-hidden': 'true' }, rope), who, ask, late), lid(),
    earth(rem, h('div.rate', [['g', 'Good answer'], ['h', 'Half of it'], ['s', 'I got stuck']].map(([v, w]) => h('button.b', { 'data-r': v, onclick: () => rate(v) }, w))), h('button.link', { onclick: judgeStop }, 'Stop the round'))];
}
function judgeStop() {
  if (!jr.a.length) { jr = null; return go('judge'); }
  for (const [id, v] of jr.a) if (v !== 'g') { const r = rec(id); r.lvl = 't'; r.run = 0; r.due = day(); }
  S.j.push({ d: day(), a: jr.a }); S.j = S.j.slice(-20); save(); jr.over = true; render(true);
}
const pane = q => { const d = drawing(q, false); if (d) { d.classList.add('pane'); d.style.marginTop = '14px'; } return d; };
function judgeEnd() {
  const n = v => jr.a.filter(x => x[1] === v).length, weak = jr.a.filter(x => x[1] !== 'g').map(x => x[0]), topics = [...new Set(weak.map(id => Q[id].t))].map(t => T[t].name), W = { g: 'good', h: 'half', s: 'stuck' };
  return [air(h('h1', 'Your round'), h('p.res', `${n('g')} of ${jr.a.length} good`), h('p', weak.length ? `Weak today: ${topics.join(', ')}. These questions come back today.` : 'No weak answer. Now let somebody else ask you, and see if they understood.'),
    h('div.row', weak.length ? h('button.b.main', { id: 'weak', onclick: () => start(weak) }, `Practise the ${weak.length === 1 ? 'weak one' : weak.length + ' weak ones'}`) : null, h('button.b' + (weak.length ? '' : '.main'), { id: 'begin', onclick: judgeGo }, 'Another round'))),
  lid(), earth(h('h2', 'What a full answer touches'), h('div', jr.a.map(([id, v]) => { const q = Q[id]; return h('details', h('summary', h('span', q.q), h('span.st' + (v === 'g' ? '' : '.weak'), W[v])), h('ul.notes', q.pts.map(p => h('li', p))), h('div.trap', { style: 'margin-top:14px' }, h('b', 'The trap. '), q.trap), pane(q)); })))];
}

// ---------------------------------------------------------------- start
function boot(d) {
  load();
  if (d && d.S) { S = clean(d.S); ses = d.ses || null; sum = d.sum && U[d.sum.id] ? d.sum : null; jr = d.jr || null; }
  let r = d && d.route; try { r = r || location.hash.slice(1); } catch (e) { /* works without */ }
  route = r || 'home'; render(false);
}
const hot = window.claude && window.claude.hot;
if (hot && hot.snapshot) hot.snapshot(() => ({ S, ses, sum, jr, route }));
if (hot && hot.ready) hot.ready(boot); else boot(hot && hot.data);
