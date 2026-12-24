/* The page itself: keeping, screens, charts, copying. The sums stand in enter_sums.js, the words in enter_words.js. */
const KEY = "grappstar_testkit_1", $ = id => document.getElementById(id), $app = $("app"), $act = $("act"), $bar = $("bar");
const empty = () => ({ rows: {}, same: {}, part: {}, plan: {}, ticks: {}, ready: {}, soils: [], jar: {}, draft: null, drafts: {}, gone: {}, half: {}, out: {}, who: "" });
let data = empty(), pdata = null, real = null, canStore = false, at = { s: "home" }, just = null;
/* touched: tries that are new or changed since the last copy. Which version of a try has left the phone stands in data.out, so it is still known after the page was loaded again */
const version = r => 1000 * fixes(r) + filled(r), touched = { get size() { return Object.values(data.rows).flat().filter(r => !(data.out[r.row_id] >= version(r))).length; }, clear() { Object.values(data.rows).flat().forEach(r => { data.out[r.row_id] = version(r); }); save(); } };

/* ---- where are we? In a frame no download, no file picker and no sharing can be trusted, so they are not offered there */
const FRAMED = (() => { try { return window.self !== window.top || (/^http/.test(location.protocol) && window.origin === "null"); } catch (e) { return true; } })();
const practice = () => real !== null;

/* ---- keeping the numbers on this phone */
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
const readStore = () => { try { return JSON.parse(KEPT.read() || "null"); } catch (e) { return null; } };
/* two states of the same numbers become one: nothing may vanish. The rules give the same answer on both open pages.
   A try that both know: the one that was put right more often. Half tries: every one that was not finished. */
const filled = r => Object.keys(r).filter(k => r[k] !== "" && r[k] !== undefined && r[k] !== null).length, fixes = r => r.changed ? r.changed.split("; ").length : 0;
function absorb(me, d) {
  if (!d || typeof d !== "object") return me;
  const E = empty(); Object.keys(E).forEach(k => { if (me[k] === undefined) me[k] = E[k]; });
  Object.keys(d.rows || {}).forEach(t => {
    const have = new Map((me.rows[t] = me.rows[t] || []).map(r => [r.row_id, r]));
    d.rows[t].forEach(r => { if (!r.row_id) r.row_id = newId(); const m = have.get(r.row_id); if (!m) { me.rows[t].push(r); have.set(r.row_id, r); } else if (fixes(r) > fixes(m) || (fixes(r) === fixes(m) && filled(r) > filled(m))) Object.assign(m, r); });
  });
  Object.assign(me.gone, d.gone); Object.entries(d.out || {}).forEach(([k, v]) => { if (!(me.out[k] >= v)) me.out[k] = v; });
  const old = d.draft && !d.draft.did ? Object.assign(d.draft, { did: "old" + (d.draft.v && d.draft.v.nr) }) : null;                  /* from the page before 24 December */
  Object.entries(Object.assign({}, d.drafts, old && { [old.did]: old })).forEach(([k, x]) => { if (!me.drafts[k] || (x.t || 0) > (me.drafts[k].t || 0)) { if (me.draft && me.draft.did === k) { if (at.s !== "try") Object.assign(me.draft, x); } else me.drafts[k] = x; } });      /* never under the finger: a question that is on the screen stays */
  Object.keys(me.gone).forEach(k => { delete me.drafts[k]; });
  Object.entries(d.half && !d.half.s ? d.half : {}).forEach(([k, x]) => { if (!me.half[k] || x.t > me.half[k].t) me.half[k] = x; });
  Object.entries(d.plan || {}).forEach(([k, x]) => { const m = me.plan[k]; if (!m || JSON.stringify([x.drawn, x.order]) < JSON.stringify([m.drawn, m.order]) && x.names.length >= m.names.length || x.names.length > m.names.length) me.plan[k] = x; });
  Object.entries(d.ticks || {}).forEach(([k, l]) => { const m = me.ticks[k] = me.ticks[k] || [], s = new Set(m.map(x => JSON.stringify(x))); l.forEach(x => { if (!s.has(JSON.stringify(x))) m.push(x); }); });
  (d.soils || []).forEach(x => { if (!me.soils.some(y => y.no === x.no && y.kind === x.kind)) me.soils.push(x); });
  const add = (m, x) => Object.keys(x || {}).forEach(k => { if (!(k in m)) m[k] = x[k]; });      /* in place: open screens hold on to these objects */
  ["ready", "part", "jar"].forEach(k => add(me[k], d[k]));
  Object.keys(d.same || {}).forEach(k => { add(me.same[k] = me.same[k] || {}, d.same[k]); });
  me.who = me.who || d.who || "";
  return me;
}
/* does the store lack something that this page knows? */
function lacks(d) {
  if (!d) return total() > 0;
  return Object.keys(data.rows).some(t => { const m = new Map(((d.rows || {})[t] || []).map(r => [r.row_id, r])); return data.rows[t].some(r => { const x = m.get(r.row_id); return !x || fixes(r) > fixes(x); }); }) || Object.keys(data.drafts).some(k => !(d.drafts || {})[k]) || Object.keys(data.gone).some(k => !(d.gone || {})[k]);
}
const newest = () => Object.values(data.drafts).sort((a, b) => (b.t || 0) - (a.t || 0))[0] || null;
/* the half try of this page is finished or thrown away */
function closeDraft(id) { const d = data.draft; if (d) { data.gone[d.did] = id || 1; delete data.drafts[d.did]; } data.draft = null; }
const PKEY = KEY + "_practice";
function load() {
  KEPT = keepTwice(KEY, t => {                                         /* the second copy knows more than this visit saw */
    let d = null; try { d = JSON.parse(t); } catch (e) { return; } const mine = practice() ? real.data : data; absorb(mine, d);
    if (!practice()) { if (!data.draft && at.s !== "try") data.draft = newest(); if (at.s === "home" || at.s === "sheet") render(true); }
  }, ok => { if (ok === canStore) return; canStore = ok; if (["home", "test", "sheet", "copy"].includes(at.s)) render(true); else strip(); }, (mine, theirs) => JSON.stringify(absorb(JSON.parse(mine), JSON.parse(theirs))));
  try { window.localStorage.setItem(KEY + "_try", "1"); window.localStorage.removeItem(KEY + "_try"); canStore = true; } catch (e) { canStore = false; }
  absorb(data, readStore()); data.draft = newest();
  try { const p = JSON.parse(window.localStorage.getItem(PKEY) || "null"); if (p && Date.now() - p.t < 108e5) { real = { data }; data = pdata = absorb(empty(), p.d); data.draft = newest(); } else window.localStorage.removeItem(PKEY); } catch (e) { /* no practice open */ }
}
function save() {
  const d = data.draft; if (d) { if (!d.did) d.did = newId(); d.t = Date.now(); data.drafts[d.did] = d; }
  const text = () => JSON.stringify(Object.assign({}, data, { draft: null }));
  if (practice()) { try { window.localStorage.setItem(PKEY, JSON.stringify({ t: Date.now(), d: JSON.parse(text()) })); } catch (e) { /* only in memory */ } return; }
  absorb(data, readStore()); KEPT.write(text());
}
/* the phone is locked or another app comes up: keep also what is typed only half */
const halfKey = () => [at.s, at.id, at.part || "", at.row || ""].join("|");
function keepHalf() {
  const v = at.s === "setup" ? at.v : at.s === "paper" && form ? form.v : null;
  if (v) data.half[halfKey()] = { t: Date.now(), v };
  if (v || (at.s === "try" && data.draft)) save();
}
function takeHalf() { const h = data.half[halfKey()]; return h && h.v || null; }
const dropHalf = k => { if (data.half[k]) data.half[k] = { t: Date.now(), v: null }; };
/* every key and every press is kept at once: a phone that throws the page away does not ask */
["input", "click"].forEach(w => document.addEventListener(w, () => { if (["try", "setup", "paper"].indexOf(at.s) >= 0) setTimeout(keepHalf, 0); }));
document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden") keepHalf(); });
window.addEventListener("pagehide", keepHalf);
/* a wet finger taps twice: the second tap must not press what the next screen shows at the same place. Test programs tap faster than any finger, for them it is off */
let tapGap = navigator.webdriver ? 0 : 400, lastTap = { t: 0, x: 0, y: 0, n: 0 }, screenNo = 0;
document.addEventListener("click", e => {
  const now_ = Date.now(), twice = e.detail > 0 && now_ - lastTap.t < tapGap && Math.abs(e.clientX - lastTap.x) < 40 && Math.abs(e.clientY - lastTap.y) < 40 && (lastTap.n !== screenNo || now_ - lastTap.t < 130);      /* on the same screen, like a number key: only the bounce of a wet finger, nobody taps on purpose so fast */
  if (twice) { e.preventDefault(); e.stopPropagation(); return; }
  if (e.detail > 0) lastTap = { t: now_, x: e.clientX, y: e.clientY, n: screenNo };
}, true);
/* during a try the hands are dirty: the screen stays on, where the phone allows it */
let awake = null;
function stayAwake() {
  const want = at.s === "try" && document.visibilityState === "visible";
  if (!want) { if (awake) { const a = awake; awake = null; a.then(l => l && l.release()).catch(() => {}); } return; }
  if (!awake) try { const a = awake = navigator.wakeLock.request("screen").then(l => { l.addEventListener("release", () => { if (awake === a) awake = null; }); return l; }, () => { if (awake === a) awake = null; return null; }); } catch (e) { awake = null; }
}
document.addEventListener("visibilitychange", stayAwake);
window.addEventListener("beforeunload", e => { if (!canStore && touched.size && !practice()) { e.preventDefault(); e.returnValue = ""; } });

let LAST = null;                                                        /* the newest sums, for the scale and the phone clock in the lists */
const ana = () => (LAST = analyseRows(data.rows));

/* ---- small helpers */
/* a number and its unit stay on one line */
const glue = s => String(s).replace(/(\d) (kg|mm|cm|m|g|N|J|s|%|V|A)(?![A-Za-z])/g, "$1\u00a0$2");
const test = id => SCHEMA.tests.filter(t => t.id === id)[0], rows = id => data.rows[id] || (data.rows[id] = []), total = () => SCHEMA.tests.reduce((a, t) => a + rows(t.id).length, 0);
function el(tag, at_, ...kids) {
  const e = document.createElement(tag);
  for (const k in at_ || {}) {
    const v = at_[k];
    if (k === "text") { if (v !== undefined && v !== null) e.textContent = glue(v); }
    else if (k.slice(0, 2) === "on") e.addEventListener(k.slice(2), v);
    else if (v !== null && v !== false && v !== undefined) e.setAttribute(k, v === true ? "" : v);
  }
  kids.flat(3).forEach(c => { if (c || c === 0) e.appendChild(c instanceof Node ? c : document.createTextNode(glue(c))); });
  return e;
}
const btn = (text, onclick, at_, ...kids) => el("button", Object.assign({ type: "button", text: kids.length ? undefined : text, onclick }, at_), ...(kids.length ? kids : []));
const p2 = n => (n < 10 ? "0" : "") + n;
const day = d => d.getFullYear() + "-" + p2(d.getMonth() + 1) + "-" + p2(d.getDate()), clock = d => p2(d.getHours()) + ":" + p2(d.getMinutes()), today = () => day(new Date()), now = () => { const d = new Date(); return day(d) + " " + clock(d); };
const MONTH = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const nice = s => { const m = /^(\d{4})-(\d\d)-(\d\d)/.exec(s || ""); return m ? +m[3] + " " + MONTH[m[2] - 1] + (m[1] === String(new Date().getFullYear()) ? "" : " " + m[1]) : s || ""; };
const newId = () => (practice() ? "practice-" : "") + Date.now().toString(36) + Math.floor(Math.random() * 46656).toString(36);
const col = (t, name) => t.columns.filter(c => c.name === name)[0], cols = (t, part) => t.columns.filter(c => !c.parts || c.parts.indexOf(part) >= 0);
const say = (c, v) => { const h = c.type === "pick" && c.choices.filter(x => x[0] === v)[0]; return h ? h[1] : v; };
const cfg = (id, part) => { const T = TESTS[id]; return part ? Object.assign({ gate: T.gate, soil: T.soil }, T.parts[part], { test: T }) : T; };
const partOf = id => { const p = test(id).parts; return p.length ? data.part[id] || p[0][0] : ""; };
const one = w => w.replace(/ies$/, "y").replace(/s$/, ""), plural = (n, w) => n + " " + (n === 1 ? one(w) : w);
const like = (a, b) => { const x = num(a), y = num(b); return x !== null && y !== null && !isNaN(x) && !isNaN(y) ? x === y : String(a || "") === String(b || ""); };
const ICON = { back: "M15 4 7 12l8 8", del: "M9 5h12v14H9l-7-7zM12.5 9l6 6M18.5 9l-6 6", check: "M4 12l6 6L20 6" };
function svg(tag, at_, ...kids) { const e = document.createElementNS("http://www.w3.org/2000/svg", tag); for (const k in at_) if (at_[k] !== null && at_[k] !== undefined) e.setAttribute(k, at_[k]); kids.flat(3).forEach(c => { if (c || c === 0) e.appendChild(c instanceof Node ? c : document.createTextNode(c)); }); return e; }
const icon = (n, s) => svg("svg", { width: s || 26, height: s || 26, viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", "stroke-width": 2.6, "stroke-linejoin": "round", "stroke-linecap": "round", "aria-hidden": "true" }, svg("path", { d: ICON[n] }));
const drawing = html => { const d = el("div", { "class": "sketch" }); d.innerHTML = html; return d; };       /* only for the sketches that are built into this page */
/* numbers as words */
const kgf = v => v < 9.95 ? v.toFixed(1) : v.toFixed(0), f2 = v => v < 9.95 ? v.toFixed(2) : v.toFixed(1);
const range = (a, b, f) => f(a) === f(b) ? f(a) : f(a) + " to " + f(b);
const pct = w => Math.round(100 * w[0]) + " to " + Math.round(100 * w[1]);

/* ---- series, places in the mixed order, what comes next */
function goalKeys(t, part) { return (t.series[part] || t.series[""])[0]; }
function nextNr(t, part, v) {
  const by = (t.number_by || {})[part] || goalKeys(t, part);
  const have = rows(t.id).filter(r => (r.part || "") === part && !(t.id === "S9" && r.left_out === "yes") && by.every(k => like(r[k], v[k]))).map(r => num(r.nr) || 0);
  return String(have.length ? Math.max(...have) + 1 : 1);
}
const soilKey = (no, kind) => no + "|" + kind;
function allSoils() {                                                  /* every ground that was ever used, from the tries and from the list */
  const m = new Map(), add = (no, kind, place) => { if (no && kind) { const k = soilKey(num(no), kind), o = m.get(k) || { no: String(num(no)), kind, place: "" }; if (place) o.place = o.place || place; m.set(k, o); } };
  data.soils.forEach(s => add(s.no, s.kind, s.place));
  ["T7", "T9", "T1", "T2", "T3", "S3", "S4"].forEach(id => rows(id).forEach(r => add(r.soil_no, r.soil_kind, r.place)));
  return [...m.values()].sort((a, b) => a.no - b.no);
}
const soilName = s => "Soil " + s.no + ", " + SOIL_SHORT[s.kind];
const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
function same(id) { return data.same[id] || (data.same[id] = {}); }
function context(id, part) {                                           /* the settings that the next try will have */
  const c = cfg(id, part), s = same(id), v = {}, t = test(id);
  t.columns.forEach(k => { if (k.scope === "same" || k.keep) v[k.name] = s[k.name] || k["default"] || ""; });
  Object.assign(v, c.fixed || {});
  if (c.parts && !part) return v;
  if (id === "T6" && part === "speed") v.distance_cm = s.distance_cm || "100";
  return v;
}
const contextKeys = (id, part) => cfg(id, part).soil && id !== "T3" ? ["soil_no", "soil_kind"].concat(id === "S3" ? ["rover_kg"] : []) : id === "T4" || id === "T5" ? ["springs", "line", "body"] : id === "T0" && part === "phone" ? ["fps"] : id === "S1" || id === "S7" || id === "S9" ? ["material"] : [];
function contexts(id, part) {
  const keys = contextKeys(id, part), cur = context(id, part), out = [], add = v => { if (keys.every(k => v[k]) && !out.some(o => keys.every(k => like(o[k], v[k])))) out.push(keys.reduce((o, k) => { o[k] = v[k]; return o; }, {})); };
  if (!keys.length) return [];
  rows(id).filter(r => (r.part || "") === (part || "")).forEach(add); add(cur);
  return out.sort((a, b) => keys.reduce((d, k) => d || num(a[k]) - num(b[k]) || (a[k] < b[k] ? 1 : a[k] > b[k] ? -1 : 0), 0));
}
const contextName = (id, v) => v.soil_no ? soilName({ no: v.soil_no, kind: v.soil_kind }) + (id === "S3" && v.rover_kg ? ", rover " + v.rover_kg + " kg" : "") : v.springs ? plural(+v.springs, "springs") + ", " + (v.line === "yes" ? "rope on" : "no rope") + ", " + v.body : v.fps ? v.fps + " pictures a second" : v.material ? cap(say(col(test("S1"), "material"), v.material)) : "";
const LOADS = ["0", "empty", "1", "2", "3"];
function fitsRow(id, part, set, r) {
  if (id === "T6" && part === "speed") { const a = /^load (.+)$/.exec(r.asked || ""), kg = num(r.load_kg); return (a ? a[1] : kg === 0 ? "0" : kg < 0.75 ? "empty" : String(Math.min(3, Math.max(1, Math.round(kg))))) === ("_load" in set ? set._load : "0"); }
  if (id === "T6" && part === "pull") { const a = /^tow (.+)$/.exec(r.asked || ""); return (a ? a[1] : String(Math.min(35, Math.max(10, 5 * Math.round((num(r.shown_n) || num(r.scale_kg) * G) / 5))))) === set._tow; }
  return Object.keys(set).every(k => like(r[k] || (k === "turned" ? "right" : ""), set[k]));
}
/* the board: one line of rings for each group, with the tries that are in it */
function board(id, part, ctx) {
  const c = cfg(id, part), v = ctx || context(id, part), keys = contextKeys(id, part);
  const mine = rows(id).filter(r => (r.part || "") === (part || "") && keys.every(k => like(r[k], v[k])) && !(id === "T3" && r.how !== "placed"));
  const lines = (c.rows || []).filter(q => !q[3] || q[3] === v.soil_kind || (id[0] === "S" && extraLine(q, mine))).map(([label, set, goal]) => { const all = mine.filter(r => fitsRow(id, part, set, r) && lowRope(id, r)); return { label, set, goal: typeof goal === "function" ? goal(mine) : goal, all, done: all.filter(r => r.left_out !== "yes") }; });
  if (id === "S2" && part === "first") { const w = lines.filter(l => l.set.wet)[0], k = lines.filter(l => l.set.ground === "ordinary" && l.set.push_g === "1000" && !l.set.wet)[0]; if (w && k) { const more = k.done.slice(3).filter(r => r.wet === "watered").map(r => r.row_id); w.done = k.done.filter(r => more.includes(r.row_id)); w.all = w.done; k.done = k.done.filter(r => !more.includes(r.row_id)); } }
  const goal = lines.reduce((a, l) => a + l.goal, 0), done = lines.reduce((a, l) => a + Math.min(l.goal, l.done.length), 0);
  return { lines, goal, done, left: goal - done, mine, v };
}
/* the drops of the small scoop: a line is over at 8 bitten or at 3 misses. The drops from 1 m are shown when there are some, never asked for */
function biteGoal(start) { return mine => { const g = mine.filter(r => r.start === start && r.left_out !== "yes"), l = g.length ? (doS9(clean({ S9: g }).rows.S9)[0] || { lines: [] }).lines[0] : null; return start === "air100" || l && l.over ? g.length : P.SMALL.bite_n; }; }
/* the drill by hand, page 4: the dug bed only if all three tries with 1 kg stayed under 1 cm, and nothing at 150 g said yes */
function needBed(good) { const kg = good.filter(r => (r.part || "first") === "first" && r.ground === "ordinary" && num(r.push_g) === 1000 && like(r.lean_deg, 45) && r.turned !== "wrong"), l = doS2(clean({ S2: good }).rows.S2); return kg.length >= 3 && kg.every(r => biteOf(r) === "no") && ["few", "no", "dry", "ask"].includes(l.door); }
/* too dry to say: three more with 1 kg in a watered spot. They follow the three dry ones of the same line */
const kiloLine = good => good.filter(r => (r.part || "first") === "first" && r.ground === "ordinary" && num(r.push_g) === 1000 && like(r.lean_deg, 45) && r.turned !== "wrong");
function wateredSpot(good) { const k = kiloLine(good); return k.length > 3 && k.slice(3).some(r => r.wet === "watered") || doS2(clean({ S2: good }).rows.S2).door === "dry"; }
/* the drill again: what the door of the first tries asks for, from the same sums as analyse.py */
function drillAgain() { return doS2(clean({ S2: rows("S2") }).rows.S2 || []).need; }
function againGoal(k, mine) { const n = drillAgain().filter(q => q.slice(0, 4).join() === k.join())[0]; return n ? n[4] : mine.filter(r => r.left_out !== "yes" && r.ground === k[0] && like(r.push_g, k[1]) && like(r.lean_deg, k[2]) && (r.turned || "right") === k[3]).length; }
/* line E is offered when the print is decided and line A had failed */
function lineE(good) { return doS9(clean({ S9: good }).rows.S9).some(o => o.next !== "few" && o.lines.some(l => l.start === "air30" && l.over && l.yes < P.SMALL.bite_pass)); }
const ringText = (id, l) => { const n = l.done.length, y = l.done.filter(r => r.bite === "yes").length; return id !== "S9" ? Math.min(n, 999) + " of " + l.goal : l.set.start === "air100" ? plural(n, "tries") : n < l.goal ? y + " bitten, " + (n - y) + " not" : !n ? "" : y >= P.SMALL.bite_pass ? y + " bitten, enough" : n - y + " not bitten, over"; };
/* lines of the small tests that are there only when they are needed. Tries that are already there always show */
function extraLine(q, mine) {
  const good = mine.filter(r => r.left_out !== "yes"), of = (k, w) => good.filter(r => r[k] === w && (k !== "shape" || r.extra !== "screw"));
  if (q[3] !== "dry" && mine.some(r => Object.keys(q[1]).every(k => like(r[k], q[1][k])))) return true;
  if (q[3] === "second") return same("S1")._more === "yes";
  if (q[3] === "metre") return false;
  if (q[3] === "bed") return needBed(good);
  if (q[3] === "dry") return wateredSpot(good);
  if (q[3] === "again2") return drillAgain().some(n => n[0] === q[1].ground && like(n[1], q[1].push_g) && like(n[2], q[1].lean_deg) && n[3] === q[1].turned);
  if (q[3] === "again") return same("S9")._more === "yes" && lineE(good);
  if (q[3] === "hand" || q[3] === "coins") return doS9(clean({ S9: good }).rows.S9).some(o => o.row === "coins" || o.row === q[3]);
  if (q[3] === "screw") { const g = of("shape", "scoop"); return g.length >= 5 && doS1(clean({ S1: good }).rows.S1).some(o => o.shapes.some(a => a.shape === "scoop" && a.extra === "none" && a.verdict === "slides")); }
  if (q[3] === "long") return of("tip", "short").length >= 3 && doS3(clean({ S3: good }).rows.S3, ana().R.T0).some(o => o.next === "long");
  return false;
}
const lowRope = (id, r) => id !== "T2" || Math.atan2(num(r.rope_height_cm) || 0, num(r.rope_dist_cm) || 1) * 180 / Math.PI < 13;
function dice(n) { try { const a = new Uint32Array(1), max = Math.floor(4294967296 / n) * n; do crypto.getRandomValues(a); while (a[0] >= max); return a[0] % n; } catch (e) { return Math.floor(Math.random() * n); } }
/* the order is drawn once, in small blocks with as many of each kind, and then kept: nobody can pick */
const planKey = (id, part, v) => [id, part || "", contextKeys(id, part).map(k => v[k]).join("|")].join(";");
function plan(id, part, b) {
  const k = planKey(id, part, b.v), old = data.plan[k], goal0 = b.lines[0].goal;
  if (!old || (old.names.length !== b.lines.length && !b.mine.length)) {
    const n = b.lines.length, each = id === "T6" || id === "S1" ? 1 : 2, order = [], goal = b.lines[0].goal;
    if (id === "S2") ["ordinary", "bed"].forEach(g => { for (let i = 0; i < goal; i++) { const k = b.lines.map((l, j) => j).filter(j => b.lines[j].set.ground === g); for (let q = k.length - 1; q > 0; q--) { const w = dice(q + 1); [k[q], k[w]] = [k[w], k[q]]; } order.push(...k); } });      /* ordinary ground first, the bed on another day */
    else
    for (let i = 0; i < goal / each; i++) { const block = []; b.lines.forEach((l, j) => { for (let q = 0; q < each; q++) block.push(j); }); for (let q = block.length - 1; q > 0; q--) { const w = dice(q + 1); [block[q], block[w]] = [block[w], block[q]]; } order.push(...block); }
    data.plan[k] = { order, drawn: now(), names: b.lines.map(l => l.label) }; save();
  } else if (id === "S1" || id === "S2") {                                             /* lines that came later: drawn by lot among themselves, after the others */
    const more = b.lines.map(l => l.label).filter(w => old.names.indexOf(w) < 0), at0 = old.names.length;
    if (more.length) { old.names = old.names.concat(more); for (let i = 0; i < (id === "S2" ? goal0 : 5); i++) { const k = more.map((w, j) => at0 + j); for (let q = k.length - 1; q > 0; q--) { const w = dice(q + 1); [k[q], k[w]] = [k[w], k[q]]; } old.order.push(...k); } save(); }
  } else if (old.names.length < b.lines.length) {                       /* begun before the scoop was in the plan: its pulls come at the end */
    b.lines.slice(old.names.length).forEach((l, j) => { for (let q = 0; q < l.goal; q++) old.order.push(old.names.length + j); }); old.names = b.lines.map(l => l.label); save();
  }
  return data.plan[k];
}
/* T3: the 30 lines of the paper sheet, drawn by lot once for everybody */
const T3_ORDER = P.T3_ORDER.map(s => Object.keys(POS)[+s - 1]);
function nextLine(id, part, b) {
  if (b.left <= 0) return null;
  if (id === "S7" || id === "S8") {                                                   /* whole rounds: first the partner of a pull that stands alone, then a new round */
    const last = id === "S7" ? "turning" : "ribs", first = id === "S7" ? FIRST_TURN : FIRST_RIBS, w = wheelRounds(b.mine), half = Object.keys(w.by).filter(r => !w.bad.has(+r) && Object.keys(w.by[r]).length === 1).map(Number)[0], r = half || 1 + Math.max(0, ...b.mine.map(q => +q.round || 0)), turning = half ? !w.by[half][last] : !!first[(r - 1) % first.length];
    return Object.assign({}, b.lines[turning ? 1 : 0], { round: r });
  }
  const c = cfg(id, part), order = c.order || (c.mix ? plan(id, part, b).order : id === "T3" ? T3_ORDER.map(k => b.lines.findIndex(l => l.set.start === k)) : null);
  if (!order) return b.lines.filter(l => l.done.length < l.goal)[0] || null;
  const seen = {};
  if (id === "S1" || id === "S2") {                                    /* by name: lines may come later */
    const names = data.plan[planKey(id, part, b.v)].names;
    for (const i of order) { const l = b.lines.filter(x => x.label === names[i])[0]; seen[i] = (seen[i] || 0) + 1; if (l && seen[i] > l.done.length) return l; }
    return b.lines.filter(l => l.done.length < l.goal)[0] || null;
  }
  for (const i of order) { seen[i] = (seen[i] || 0) + 1; if (seen[i] > b.lines[i].done.length) return b.lines[i]; }
  return c.order ? b.lines.filter(l => l.done.length < l.goal)[0] || null : null;
}
const spotNr = b => b.mine.length + 1;

/* ---- checks. stop: cannot be right. odd: possible, look twice */
const waterOf = r => { const w = num(r.wet_g), d = num(r.dry_g), t = num(r.tin_g); return w && d && t !== null && d > t ? (w - d) / (d - t) * 100 : null; };
const densityOf = r => { const w = num(r.wet_g), t = num(r.tin_g), v = num(r.tin_ml); return w && t !== null && v ? (w - t) / v : null; };
const trueFps = r => { const q = { start_cm: num(r.start_cm), mark_cm: num(r.mark_cm), frames: num(r.frames) }; return q.start_cm && q.mark_cm && q.frames && q.start_cm > q.mark_cm ? fallFps(q) : null; };
const speedOf = r => { const q = { rail_deg: num(r.rail_deg) }; MARKS.forEach(c => { const x = num(r["f" + c]); if (x !== null && !isNaN(x)) q["f" + c] = x; }); return Object.keys(q).length < 3 || !num(r.fps) || q.rail_deg === null || isNaN(q.rail_deg) ? null : shotSpeed(q, num(r.fps)); };
function check(t, part, r) {
  const stop = {}, odd = {}, v = {}, up = (list, words, map) => { let last = null; list.forEach(n => { if (v[n] !== null && v[n] !== undefined && !isNaN(v[n])) { if (last !== null && v[n] <= last) (map || stop)[n] = words; last = v[n]; } }); };
  cols(t, part).forEach(c => {
    if (c.type === "hidden") return;
    const s = String(r[c.name] || "").trim(), u = c.required_unless, need = c.required || (u && r.left_out !== "yes" && u.slice(1).indexOf(r[u[0]]) < 0), n = c.type === "number" || c.type === "whole";
    if (s === "") { if (need && c.may_miss) odd[c.name] = c.may_miss; else if (need) stop[c.name] = "Please fill this in."; if (n) v[c.name] = null; return; }
    if (n) {
      const x = num(s); v[c.name] = x;
      if (isNaN(x)) stop[c.name] = "Only a number, please.";
      else if (c.type === "whole" && x !== Math.round(x)) stop[c.name] = "A whole number, please.";
      else if (c.gap && x > 0 && x < c.gap) stop[c.name] = c.unit === "g" ? "In grams, please: " + s + " kg are " + +(x * 1000).toFixed(3) + " g." : "In millimetres, please: " + s + " cm are " + +(x * 10).toFixed(3) + " mm.";
      else if (("min" in c && x < c.min) || ("max" in c && x > c.max)) stop[c.name] = "Only " + c.min + " to " + c.max + " " + c.unit + " is possible.";
      else if (("usual_min" in c && x < c.usual_min) || ("usual_max" in c && x > c.usual_max)) odd[c.name] = "Unusual. We expected " + c.usual_min + " to " + c.usual_max + " " + c.unit + ".";
    }
  });
  let x;
  if (t.id === "T0" && part === "phone") {
    if (v.start_cm <= v.mark_cm) stop.mark_cm = "The mark must be lower than the start.";
    else if ((x = trueFps(r)) && v.fps && Math.abs(x / v.fps - 1) > 0.15) odd.frames = "That would be " + x.toFixed(0) + " pictures a second. Count once more.";
  }
  if (t.id === "T0" && part === "scale" && v.true_kg !== null && v.shown_kg !== null && Math.abs(v.true_kg - v.shown_kg) > 0.1 + 0.1 * v.true_kg) odd.shown_kg = "Far away from the true mass. Look again.";
  if (t.id === "T1" && part === "dart" && r.went_in === "yes" && v.depth_mm !== null && v.depth_mm < 40) odd.depth_mm = "\u201cYes\u201d means 40 mm or more.";
  if (t.id === "T1" && part === "hand" && r.went_in === "yes" && v.seconds > 40) odd.seconds = "\u201cYes\u201d means within 40 seconds.";
  if (t.id === "T2") {
    if (r.stopped_by === "not_in" && (v.peak_kg || v.peak5_kg)) odd.peak_kg = "There was no pull when the drills never went in.";
    if (r.stopped_by === "arms_short" && v.peak_kg > 0.5) odd.peak_kg = "Never over 0.5 kg when the arms are not down: the pull lands on the small gear of the arm motor.";
    else if (r.stopped_by !== "not_in" && v.peak_kg > v.limit_kg + 0.25) odd.peak_kg = "That is over your limit. Is it right?";
    if (r.stopped_by === "limit" && v.peak_kg !== null && v.peak_kg < 0.9 * v.limit_kg) odd.peak_kg = "Stopped at the limit, but this is far below it.";
    if (r.stopped_by === "moved_120" && v.slide_mm !== null && v.slide_mm < 1150) odd.slide_mm = "120 cm are 1200 mm.";
    if (v.peak5_kg !== null && v.peak_kg !== null) {
      if (v.peak5_kg > v.peak_kg) stop.peak_kg = "Number 2 is the highest of the whole film, so it is never smaller than number 1.";
      else if (v.peak5_kg < v.peak_kg && v.slide_mm !== null && v.slide_mm <= 50) stop.peak5_kg = "It never moved more than 5 cm, so both numbers have to be the same.";
    }
    if (r.anchor && r.anchor !== "dart" && r.leg !== "none") stop.leg = "Only the dart has a leg.";
    if (r.anchor === "dart" && r.leg === "none") stop.leg = "On or off?";
  }
  if (t.id === "S1") {
    if (v.friction_g > 110) odd.friction_g = "Too much friction. Take a smoother thread if you can.";
    if (v.cup_g > P.SMALL.cup_stop_g) odd.cup_g = "That is over 1 kg, the stop. Is it right?";
    if (r.shape in P.SMALL.slide && !r.how && r.cup_g) odd.how = "Did it dig in, or slide on top?";
  }
  if (t.id === "S2") {
    const many = part === "repeat" ? againGoal([r.ground, num(r.push_g), num(r.lean_deg), r.turned || "right"], []) || 10 : 3; if (v.guess > many) stop.guess = "There are " + many + " tries. So 0 to " + many + ".";
    ["mm10", "mm20", "mm40"].reduce((a, k) => { if (v[k] === null || v[k] === undefined || isNaN(v[k])) return a; if (a !== null && v[k] < a) odd[k] = "Less deep than before? Look again."; return v[k]; }, null);
    if (v.mm10 !== null && !isNaN(v.mm10) && !String(r.mm40 || "").trim()) odd.mm40 = "Go on to 40 turns, also past 2 cm.";
    if (r.going === "yes" && v.mm40 > 0 && v.mm40 < 10) odd.mm40 = "Millimetres? " + v.mm40 + " cm would be " + v.mm40 * 10 + ".";
    if (deepest(r) > P.SMALL.bite_yes_mm && !r.going) odd.going = "Was it still going deeper?";
    if (v.push_g > 1000) odd.push_g = "Never push harder than 1 kg.";
  }
  if (t.id === "S4") {
    const lim = P.SMALL.winch_stop_kg[r.kind];
    if (v.peak_kg > lim) odd.peak_kg = "That is over the stop of " + lim + " kg. Is it right?";
  }
  if (t.id === "S5") {
    if (v.peak_kg > P.SMALL.hour_stop_kg) odd.peak_kg = "That is over the stop of 3 kg. Is it right?";
    else if (r.ended === "limit" && v.peak_kg !== null && v.peak_kg < 2.7) odd.peak_kg = "Stopped at 3 kg, but this is far below it.";
    if (v.depth_cm > 10.5) odd.depth_cm = "The screw is 10 cm long.";
  }
  if (t.id === "S7" && v.cup_g > P.SMALL.wheel_stop_g) odd.cup_g = "That is over 650 g, the stop. Is it right?";
  if (t.id === "S3") {
    const lim = P.SMALL.screw_stop_kg[r.tip];
    if (v.peak_kg > lim) odd.peak_kg = "That is over the stop of " + lim + " kg. Is it right?";
    else if (r.ended === "limit" && v.peak_kg !== null && v.peak_kg < 0.9 * lim) odd.peak_kg = "Stopped at the limit of " + lim + " kg, but this is far below it.";
    if (r.stopped === "in" && v.depth_cm < 9 && v.depth_cm !== null) odd.depth_cm = "All the way in is 10 cm.";
  }
  if (t.id === "T9") {
    if (v.peak_kg > v.limit_kg + 1) odd.peak_kg = "That is over your limit. Is it right?";
    if (r.stopped_by === "limit" && v.peak_kg !== null && v.peak_kg < 0.9 * v.limit_kg) odd.peak_kg = "Stopped at the limit, but this is far below it.";
  }
  if (t.id === "T3") {
    if (r.anchored === "yes" && r.upright === "no") odd.anchored = "Drilled in, but not upright?";
    if (v.upright_s !== null && v.anchored_s !== null && v.anchored_s < v.upright_s) stop.anchored_s = "It cannot be drilled in before it is upright.";
  }
  if (t.id === "T5") {
    up(["f0", "f10", "f20", "f30", "f40", "f50"], "This picture has to come after the one before.");
    if ((x = speedOf(r)) && (x < 2 || x > 12)) odd.f50 = "That would be " + x.toFixed(1) + " m/s. Look again.";
  }
  if (t.id === "T7") {
    if (v.jar_sand_mm > v.jar_silt_mm && v.jar_silt_mm !== null) stop.jar_silt_mm = "This is sand and silt together, so not less than the sand.";
    if (v.jar_silt_mm > v.jar_total_mm && v.jar_total_mm !== null) stop.jar_total_mm = "This is everything together, so not less than sand and silt.";
    if (v.dry_g !== null && v.wet_g !== null && v.dry_g > v.wet_g) stop.dry_g = "Dry soil cannot be heavier than wet soil.";
    if (v.tin_g !== null && v.dry_g !== null && v.tin_g >= v.dry_g) stop.dry_g = "The empty tin must be the lightest.";
    if (v.tin_g !== null && v.wet_g !== null && v.tin_g >= v.wet_g) stop.wet_g = "The empty tin must be the lightest.";
    if (!stop.dry_g && (x = waterOf(r)) !== null && x > 60) odd.dry_g = "That is " + x.toFixed(0) + " % water. Look again.";
    if ((x = densityOf(r)) && (x < 0.8 || x > 2.3)) odd.wet_g = "That is " + x.toFixed(2) + " g/mL. Soil has about 1 to 2.";
  }
  if (t.id === "T8") {
    up(["kg1", "kg2", "kg3", "kg4", "kg5", "kg6"], "Loads from light to heavy, please.");
    up(["free_mm", "mm1", "mm2", "mm3", "mm4", "mm5", "mm6"], "Not longer than with the lighter load. Look again.", odd);
    for (x = 1; x < 7; x++) {
      if (v["mm" + x] && !v["kg" + x]) stop["kg" + x] = "Which load was that?";
      if (v["mm" + x] > 430) odd["mm" + x] = "Never longer than 43 cm. Take the load off.";
      if (v["kg" + x] > 3.55) odd["kg" + x] = "Never over 3.5 kg on one spring.";
    }
  }
  return { stop, odd };
}

/* ================================================================ charts. Filled in the signal colour: measured. Grey: predicted. */
const INK = "#000", MARK = "var(--mark)", BAND = "var(--band)";
function ticks(max) { const raw = max / 4, e = Math.pow(10, Math.floor(Math.log10(raw))), s = [1, 2, 2.5, 5, 10].map(k => k * e).filter(k => k >= raw * 0.95)[0]; const out = []; for (let v = 0; v <= max * 1.0001; v += s) out.push(+v.toFixed(6)); return out; }
/* one line of points for each entry: {name, pts: [{v, kind: held | zero, fresh, label}], band: [low, high], best, mid} */
function strip(list, o) {
  const W = 340, L = 8, R = 331, f = o.fmt || kgf;
  const max = o.max || 1.06 * Math.max(...list.flatMap(q => q.pts.map(z => z.v).concat(q.band ? q.band[1] : 0, (q.marks || []).map(m => m[0])))), min = o.min || 0, X = v => L + (Math.min(v, max) - min) / (max - min) * (R - L), g = [];
  let y = 0;
  const crowd = Math.max(...list.map(q => Math.max(0, ...q.pts.map(z => q.pts.filter(w => Math.abs(X(w.v) - X(z.v)) < 9).length)))), r = crowd > 7 ? 5.5 : crowd > 4 ? 7 : 8.5;
  const tw = s => s.length * 7.7, clampX = (x, s) => Math.max(tw(s) / 2 + 1, Math.min(W - tw(s) / 2 - 1, x));
  list.forEach(q => {
    if (q.name) { g.push(svg("text", { x: 1, y: y + 14, "class": "bold" }, q.name)); y += 20; }
    const band = q.band, lab = band ? o.bandText || "we had predicted " + range(band[0], band[1], f) + " " + o.unit : null;
    if (band) { const a = X(band[0]), b = X(band[1]); g.push(svg("text", { x: clampX((a + b) / 2, lab), y: y + 13, "text-anchor": "middle" }, lab)); y += 19; }
    if (q.marks) y += 20;
    /* points of nearly the same size are stacked */
    const pts = q.pts.slice().sort((a, b) => a.v - b.v), lev = [];
    pts.forEach(z => { z.x = X(z.v); if (z.fresh) return; let k = 0; while (lev[k] !== undefined && z.x - lev[k] < 2 * r + 1) k++; lev[k] = z.x; z.k = k; });
    pts.filter(z => z.fresh).forEach(z => { z.k = 1 + Math.max(-1, ...pts.filter(w => w !== z && !w.fresh && Math.abs(w.x - z.x) < 2 * r + 1).map(w => w.k)); });      /* the newest one always lies on top */
    const n = 1 + Math.max(0, ...pts.map(z => z.k)), fresh = pts.filter(z => z.fresh)[0], top = y + (fresh ? 22 : 4), h = n * (2 * r + 1) + 8, base = top + h;
    if (band) { const a = X(band[0]), b = X(band[1]); g.push(svg("rect", { x: a, y, width: Math.max(2, b - a), height: base - y, fill: BAND }), svg("path", { d: `M${a} ${y}V${base}M${b} ${y}V${base}`, stroke: INK, "stroke-width": 2 })); }
    (q.marks || []).forEach(([v, words], i) => { g.push(svg("path", { d: `M${X(v)} ${y - 3}V${base}`, stroke: INK, "stroke-width": 3, "stroke-dasharray": "5 4" }), svg("text", { x: clampX(X(v), words), y: y - 7, "text-anchor": "middle" }, words)); });
    pts.forEach(z => {
      const cy = base - 5 - r - z.k * (2 * r + 1), kid = [];
      if (z.kind === "zero") kid.push(svg("path", { d: `M${z.x - 5} ${cy - 5}l10 10m0 -10l-10 10`, stroke: MARK, "stroke-width": 3.5, "stroke-linecap": "round" }));
      else kid.push(svg("circle", { cx: z.x, cy, r, fill: MARK, stroke: "#fff", "stroke-width": 1.5 }));
      if (z.kind === "held") kid.push(svg("path", { d: `M${z.x - 2.6} ${cy - 4}L${z.x + 4} ${cy}L${z.x - 2.6} ${cy + 4}z`, fill: "#fff" }));
      if (z.fresh) kid.push(svg("circle", { cx: z.x, cy, r: r + 3.5, fill: "none", stroke: INK, "stroke-width": 2.5 }));
      g.push(svg("g", { "class": z.fresh ? "fresh" : null }, kid, svg("title", {}, z.label)));
      if (z.fresh) { const s = z.label; g.push(svg("path", { d: `M${z.x} ${y + 17}V${cy - r - 4}`, stroke: INK, "stroke-width": 1.5 }), svg("rect", { x: clampX(z.x, s) - tw(s) / 2 - 4, y: y + 1, width: tw(s) + 8, height: 18, fill: "#fff" }), svg("text", { x: clampX(z.x, s), y: y + 15, "text-anchor": "middle", "class": "bold" }, s)); }
    });
    g.push(svg("path", { d: `M${L - 6} ${base}H${W - 2}`, stroke: INK, "stroke-width": 2 }));
    y = base;
    if (q.mid !== undefined && q.mid !== null) { const x = X(q.mid), s = "middle " + (o.midf || f)(q.mid); g.push(svg("path", { d: `M${x - 7} ${y + 12}L${x} ${y + 1}L${x + 7} ${y + 12}z`, fill: INK }), svg("text", { x: clampX(x, s), y: y + 27, "text-anchor": "middle", "class": "bold" }, s)); y += 34; } else y += 6;
  });
  y += 2;
  const tk = o.ticks || ticks(max - min).map(v => v + min);
  tk.filter(v => v <= max).forEach((v, i, a) => { const s = f === kgf && Number.isInteger(v) ? String(v) : (o.tickf || (z => String(+z.toFixed(2))))(v), last = i === a.length - 1, w = last ? s + " " + o.unit : s; g.push(svg("path", { d: `M${X(v)} ${y}v5`, stroke: INK, "stroke-width": 2 }), svg("text", { x: last ? Math.min(X(v) + tw(s) / 2, W - tw(w) + tw(s)) - tw(s) / 2 : X(v), y: y + 19, "text-anchor": last ? "start" : i ? "middle" : "start", dx: last ? -tw(s) / 2 : i ? 0 : -L }, w)); });
  g.push(svg("path", { d: `M${L} ${y}H${W - 2}`, stroke: INK, "stroke-width": 2 }));
  return el("div", { "class": "chart" }, svg("svg", { viewBox: `0 0 ${W} ${y + 24}`, role: "img", "aria-label": o.aria || "" }, g));
}
/* a share: how many of n, with the range in which the true share lies */
function shares(list) {
  const W = 340, X = v => 8 + v * 320, g = [];
  let y = 0;
  list.forEach(q => {
    g.push(svg("text", { x: 1, y: y + 14, "class": "bold" }, q.name + ": " + q.c.k + " of " + q.c.n)); y += 22;
    if (q.want) g.push(svg("rect", { x: X(q.want[0]), y, width: X(q.want[1]) - X(q.want[0]), height: 26, fill: BAND }), svg("path", { d: `M${X(q.want[0])} ${y}v26M${X(q.want[1])} ${y}v26`, stroke: INK, "stroke-width": 2 }));
    g.push(svg("path", { d: `M8 ${y + 26}H332`, stroke: INK, "stroke-width": 2 }), svg("path", { d: `M${X(q.c.wilson[0])} ${y + 13}H${X(q.c.wilson[1])}`, stroke: MARK, "stroke-width": 5 }), svg("circle", { cx: X(q.c.k / q.c.n), cy: y + 13, r: 8, fill: MARK, stroke: "#fff", "stroke-width": 1.5 }));
    y += 38;
  });
  [[0, "start", "none"], [0.5, "middle", "half"], [1, "end", "all"]].forEach(([v, a, s]) => g.push(svg("text", { x: v === 1 ? 339 : v ? X(v) : 1, y: y + 10, "text-anchor": a }, s)));
  return el("div", { "class": "chart" }, svg("svg", { viewBox: `0 0 ${W} ${y + 16}`, role: "img", "aria-label": list.map(q => q.name + ": " + q.c.k + " of " + q.c.n).join(". ") }, g));
}
/* points against a predicted line */
function cross(o) {
  const W = 340, H = 220, L = 40, B = H - 34, mx = 1.05 * Math.max(...o.x), my = 1.08 * Math.max(...o.y, o.a + o.b * mx), X = v => L + v / mx * (W - L - 8), Y = v => B - v / my * (B - 12), g = [], lx = mx * 0.98;
  ticks(mx).forEach((v, i, a) => { if (v <= mx) g.push(svg("path", { d: `M${X(v)} ${B}v5`, stroke: INK, "stroke-width": 2 }), svg("text", { x: X(v), y: B + 19, "text-anchor": "middle" }, String(v))); });
  ticks(my).forEach(v => { if (v <= my && v) g.push(svg("path", { d: `M${L} ${Y(v)}h-5`, stroke: INK, "stroke-width": 2 }), svg("text", { x: L - 8, y: Y(v) + 5, "text-anchor": "end" }, String(v))); });
  g.push(svg("path", { d: `M${L} 8V${B}H${W - 4}`, stroke: INK, "stroke-width": 2, fill: "none" }));
  const y0 = Math.max(0, o.a), x0 = (y0 - o.a) / o.b;
  g.push(svg("path", { d: `M${X(x0)} ${Y(y0)}L${X(lx)} ${Y(o.a + o.b * lx)}`, stroke: "#595959", "stroke-width": 7 }));
  o.x.forEach((v, i) => g.push(svg("circle", { cx: X(v), cy: Y(o.y[i]), r: 6, fill: MARK, stroke: "#fff", "stroke-width": 1.5 })));
  return el("div", { "class": "chart" }, el("p", { "class": "sm", text: o.ylab }), svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": o.aria }, g), el("p", { "class": "sm", style: "text-align:right", text: o.xlab }), el("p", { "class": "key" }, el("span", {}, svg("svg", { viewBox: "0 0 20 20" }, svg("circle", { cx: 10, cy: 10, r: 7, fill: MARK })), "measured"), el("span", {}, svg("svg", { viewBox: "0 0 20 20" }, svg("path", { d: "M0 10h20", stroke: "#595959", "stroke-width": 7 })), "predicted")));
}

/* ---- rings: one for every try that is planned */
function kindOf(id, r) {
  if (id === "T2") return NO_PULL.includes(r.stopped_by) ? "no" : r.stopped_by === "limit" ? "limit" : !r.peak5_kg && !(num(r.slide_mm) !== null && num(r.slide_mm) <= 50) ? "half" : r.stopped_by === "broke" ? "no" : "yes";
  if (id === "T9") return r.stopped_by === "limit" ? "limit" : "yes";
  if (id === "S5") return num(r.peak_kg) < P.SMALL.screw_rover[num(r.press_kg) === 0.6 ? "2" : num(r.press_kg) === 1.5 ? "5" : "3"][1] && r.ended !== "limit" ? "no" : r.ended === "limit" ? "limit" : "yes";
  if (id === "S6") return r.nose;
  if (id === "S8") return "yes";
  if (id === "S9") return r.bite === "yes" ? "yes" : "no";
  if (id === "S1") return r.how === "slid" ? "no" : "yes";
  if (id === "S2") return { yes: "yes", no: "no", between: "half" }[biteOf(r)];
  if (id === "S4") return r.kind === "tied" ? (num(r.cart_cm) > P.SMALL.winch_tied_cm ? "no" : "yes") : r.kind === "floor" ? "yes" : num(r.cart_cm) >= P.SMALL.winch_out_cm && num(r.slip_cm) < P.SMALL.winch_slip_cm ? "yes" : "no";
  if (id === "S3") return num(r.peak_kg) < P.SMALL.screw_rover[r.rover_kg || "5"][1] ? "no" : r.ended === "limit" ? "limit" : "yes";
  const y = { T1: "went_in", T3: "upright", T6: "lifted" }[id];
  return y && r[y] === "no" ? "no" : id === "T4" && r.damage === "yes" ? "no" : "yes";
}
function ring(kind, next) {
  const c = { cx: 14, cy: 14 }, disc = svg("circle", Object.assign({ r: 12.6, fill: MARK, "class": "disc" }, c)), k = [];
  if (!kind) k.push(svg("circle", Object.assign({ r: next ? 11 : 12.2, fill: "none", stroke: INK, "stroke-width": next ? 5 : 1.6 }, c)));
  if (kind === "yes") k.push(disc);
  if (kind === "limit") k.push(disc, svg("path", { d: "M10 7.5L20.5 14L10 20.5z", fill: "#fff" }));
  if (kind === "half") k.push(svg("circle", Object.assign({ r: 11, fill: "#fff", stroke: MARK, "stroke-width": 3.2 }, c)), svg("path", { d: "M14 3a11 11 0 0 1 0 22z", fill: MARK, "class": "disc" }));
  if (kind === "no") k.push(disc, svg("path", { d: "M9 9l10 10m0 -10l-10 10", stroke: "#fff", "stroke-width": 3.6, "stroke-linecap": "round" }));
  if (kind === "out") k.push(svg("circle", Object.assign({ r: 12, fill: "none", stroke: INK, "stroke-width": 1.6, "stroke-dasharray": "3 3" }, c)), svg("path", { d: "M5.5 22.5L22.5 5.5", stroke: INK, "stroke-width": 2.6 }));
  return svg("svg", { viewBox: "0 0 28 28", "aria-hidden": "true" }, k);
}
const KINDS = { S4: { yes: "as it should be", no: "cart moved when tied, did not come out, or the anchor slipped" }, S1: { yes: "pulled", no: "slid on top" }, S2: { yes: "past 2 cm and still going", half: "in between", no: "under 1 cm after 40 turns" }, S5: { yes: "held what a rover of that push needs", limit: "held to 3 kg, the stop", no: "held less" }, S6: { yes: "nose first", no: "not" }, S7: { yes: "pulled" }, S8: { yes: "driven" }, S9: { yes: "bitten", no: "not bitten" }, S3: { yes: "held what your rover needs", limit: "held to the stop", no: "held less" }, T2: { yes: "pulled", half: "number 1 still to read from the film", limit: "held to the limit", no: "no pull, or broken. It counts" }, T9: { yes: "tipped over", limit: "held to the limit" }, T1: { yes: "went in", no: "did not go in" }, T3: { yes: "got up", no: "did not get up" }, T6: { yes: "done", no: "slipped" }, T4: { yes: "done", no: "something cracked or came loose" } };
function rings(id, part, b, o) {
  const next = o && o.next, used = new Set();
  const lines = b.lines.map(l => {
    const c = el("div", { "class": "c", role: "img", "aria-label": l.label + ": " + l.done.length + " of " + l.goal });
    l.done.forEach(r => { const k = kindOf(id, r), s = ring(k); used.add(k); const w = el("span", { "class": just && r.row_id === just ? "just" : null }, s); c.appendChild(w); });
    for (let i = l.done.length; i < l.goal; i++) c.appendChild(ring(null, next === l && i === l.done.length));
    return el("div", { "class": "r" }, o && o.hero ? el("span", { "class": "sm", text: l.label }) : el("div", { "class": "l" }, el("span", { text: l.label }), el("span", { text: ringText(id, l) })), c);
  });
  const spoiled = b.mine.filter(r => r.left_out === "yes").length, key = KINDS[id];
  return el("div", { "class": "rings" + (o && o.hero ? " hero" : "") }, lines, !(o && o.hero) && (used.size > 1 || (used.size === 1 && !used.has("yes")) || spoiled) ? el("p", { "class": "key" }, key ? Object.keys(key).filter(k => used.has(k)).map(k => el("span", {}, ring(k), key[k])) : null, spoiled ? el("span", {}, ring("out"), spoiled + " spoiled, not counted") : null) : null);
}

/* ================================================================ one plain sentence for every result. The verdict comes from the same sums as analyse.py */
const SUMMARY = {
  in: ["So far the sum is right.", "The sum is right for this ground."],
  inEdge: ["So far the sum fits. It is close to the edge, so more tries have to tell.", "The sum fits, but it is close to the edge, so nobody can be sure."],
  outEdge: ["So far it looks as if the sum is wrong. More tries will tell.", "It looks as if the sum is wrong, but the tries scatter too much to be sure."],
  out: ["So far the sum is wrong, and you found it out.", "The sum is wrong here, and you have the proof. Good find."],
  open: ["Some pulls ended at your limit, so nobody knows yet what it really holds.", "Some pulls ended at your limit, so nobody knows what it really holds."]
};
const verdictClass = v => v === "some pulls held to the limit" ? "open" : /^outside the predicted/.test(v) || v === "outside" ? "out" : /^outside,/.test(v) ? "outEdge" : /^inside,|^not clear/.test(v) ? "inEdge" : "in";
function verdictWords(v, n, full, one) { return n < 2 ? ({ in: "It lies inside. ", inEdge: "It lies inside. ", out: "It lies outside. ", outEdge: "It lies outside. ", open: "" })[verdictClass(v)] + (one || "One pull proves nothing yet.") : SUMMARY[verdictClass(v)][full ? 1 : 0]; }
const off = (own, was) => { const d = Math.round(100 * (own / was - 1)); return Math.abs(d) < 1 ? "the same" : Math.abs(d) + " % " + (d > 0 ? "more" : "less"); };
const DIR = { more: " This ground holds more than we thought.", less: " This ground holds less than we thought." };
const span = (z, held, n) => held === n ? kgf(KG(z.min)) + " kg or more" : range(KG(z.min), KG(z.max), kgf) + " kg" + (held ? " or more" : "");
const near = (own, was, sure) => { const d = Math.abs(own / was - 1); return d < 0.03 ? "So far the sum is right." : "On average it is " + off(own, was) + (sure ? ", but the tries still scatter too much to say that the sum is wrong." : "."); };
const SCALE = "The error of your scale is taken off here. The list shows the numbers as the scale showed them.";
const facts = list => el("dl", { "class": "facts", style: "--n:" + Math.max(2, list.filter(Boolean).length) }, list.filter(Boolean).map(([k, v, u]) => el("div", {}, el("dt", { text: k }), el("dd", {}, v, u ? el("small", { text: " " + u }) : null))));
const freshOf = q => !!(just && q.raw.row_id === just);

/* the small tests: the own guess beside ours. Ours is shown only when there is an own one */
const f0 = v => Math.round(v).toFixed(0), guessWords = (own, ours, unit) => own === null ? "Type your own guess, then you see ours." : "You guessed " + own + " " + unit + ". We had predicted " + ours + ".";
const DOORS = { dry: "Too dry to say. Water one spot (one can, two evenings before) and try again.", ask: "No door yet. Was the ground dry or moist? Tap a try with 1 kg in the list below and put it right.", yes: "Door YES. The drill pulls itself in with 150 g. Page 5 of the thin folder says what comes now.", half: "Door HALF. It goes in, but only sometimes or with more push. Page 5 of the thin folder says what comes now.", no: "Door NO. Not even with 1 kg. First check: turned the right way? Point not broken? Then the other drill in a second place. Page 5 of the thin folder says what comes now.", check: "Look at the list again: it went in with 150 g, but never with 1 kg. That does not fit together.", few: "Too few tries for a door.", hand: "Door HALF. Turned the wrong way it went in nearly as deep, so perhaps your hand pushed it in, not the thread. The drill again, 150 g: 5 times the right way, 5 times the wrong way. Page 5 of the thin folder says what comes now." };

/* every result has: say (the sentence), more (lines), draw (the chart), facts, stop, key (the short line of the table in the evidence sheet) */
/* before the planned number nothing shows a tendency: no middle, no share, no chart. The same sentence as in ENTER_PULLS.html and garden_analyse.py, rounds_words() */
const notYet = (n, goal, unit) => n + " of " + goal + " " + unit + "s, go on, the answer comes after " + unit + " " + goal + ".";
const JUDGE = {
  S1(A, ctx, b) {
    const S = P.SMALL, o = A.R.S1.filter(z => z.material === ctx.material)[0], g = b.mine.filter(r => r.left_out !== "yes");
    if (!o || !g.length) return null;
    const last = b.mine.filter(r => r.row_id === just && r.left_out !== "yes")[0] || g[g.length - 1], name = a => a.extra === "screw" ? "Scoop with a screw" : TESTS.S1.rows.filter(q => q[1].shape === a.shape)[0][0];
    const a = o.shapes.filter(z => z.shape === last.shape && z.extra === (last.extra || "none"))[0], by = n => o.shapes.filter(z => z.shape === n && z.extra === "none")[0], k = by("scoop"), sc = o.shapes.filter(z => z.extra === "screw")[0];
    if (!a) return null;
    const W = { few: "too few pulls", digs: "digs in", weak: "digs too little", slides: "slides", held: "done" }, few = a.verdict === "few", n = a.size.n, rng = w => f0(w[0]) + " g (" + f0(w[1]) + " to " + f0(w[2]) + ")";
    const out = { n: g.length, more: [], stop: [], verdict: "", big: name(a) + ": " + (few ? "too few pulls. " + n + " so far, 3 are needed for a verdict." : a.verdict === "held" ? "middle " + f0(a.size.median) + " g." : W[a.verdict] + "."),
      say: name(a) + ": middle " + f0(a.size.median) + " g from " + plural(n, "pulls") + ". " + (a.want ? guessWords(a.guess, rng(a.want), "g") : a.guess === null ? "" : "You guessed " + a.guess + " g. We have no number for this one.") + (a.want && a.guess !== null && !few ? " " + verdictWords(a.fits, n, n >= 5).replace(" for this ground", "") : ""),
      facts: [["Middle", f0(a.size.median), "g"], ["Lowest", f0(a.size.min), "g"], ["Highest", f0(a.size.max), "g"]],
      draw: () => strip(b.lines.map(l => o.shapes.filter(z => name(z) === l.label)[0]).filter(Boolean).map(z => ({ name: name(z), pts: b.lines.filter(l => l.label === name(z))[0].done.map(r => ({ v: num(r.cup_g), kind: r.how === "slid" ? "zero" : "", fresh: freshOf({ raw: r }), label: f0(num(r.cup_g)) })), band: z.want && z.guess !== null ? z.want.slice(1) : null, mid: z.size.median })), { unit: "g", fmt: f0, aria: "Grams of the cup for every piece" }) };
    out.row = [o.shapes.map(z => z.shape + (z.extra === "screw" ? " with screw" : "") + " " + f0(z.size.median) + (z.verdict === "digs" ? " digs" : z.verdict === "slides" ? " slides" : z.verdict === "weak" ? " weak" : z.verdict === "few" ? " (few)" : "")).join(", ") + ", in g", k && k.guess !== null ? "scoop " + f0(k.want[1]) + " to " + f0(k.want[2]) + " g" : "after your guess"];
    { const v = o.shapes.filter(z => z.verdict !== "held"); if (v.length > 1) out.more.push(out.all = "All pieces: " + v.map(z => name(z).toLowerCase() + " " + W[z.verdict]).join(", ") + "."); }
    if (k && k.verdict === "digs") out.more.push("The shape works in loose dry grains." + (o.big_kg !== null ? " By our sum the big scoop would hold about " + kgf(o.big_kg) + " kg in loose dry sand. That is no measurement: it can be half or double." : ""));
    if (k && k.verdict === "weak") out.more.push("The scoop is not clearly better than the block. It digs too little to be worth it. A bad sign. The ten drops decide.");
    if (k && k.verdict === "slides") out.more.push(sc && sc.verdict !== "few" ? (sc.verdict === "slides" ? "It slides also with the screw. The big one will most likely slide in loose sand too. The ten drops decide, not this." : "With the screw it does not slide. The big scoop needs its coins at the line end.") : "The scoop is too light to bite. Tape a small screw (0.6 g) to its line end and do 5 more. The big one has coins there.");
    if (o.plough_over !== null && k.guess !== null) out.more.push(o.plough_over > S.plough_over ? "The plough holds " + o.plough_over.toFixed(1) + " times as much as the scoop. The rival's shape is better." : "The plough is not clearly better than the scoop.");
    if (o.cubed !== null) out.more.push("Scoop against small scoop: " + o.cubed.toFixed(1) + " times. " + (o.cubed >= S.cubed[1] && o.cubed <= S.cubed[2] ? "Force grows with length cubed, so we may calculate up." : o.cubed <= S.cubed[0] ? "We may not calculate up to the big one." : "That is not clear enough to calculate up."));
    const fl = by("flat"); if (fl && k && fl.verdict !== "few" && k.verdict !== "few" && k.verdict !== "slides") out.more.push(fl.verdict === "slides" ? "The flat scoop slides: 25 degrees is too flat." : "The flat scoop digs too: the angle does not matter much.");
    if (ctx.material === "rice") out.more.push("Rice grains are too big for these small pieces. Do not calculate up from them.");
    out.more.push("This says nothing about hard, packed or damp ground.");
    return out;
  },
  S2(A, ctx, b, part) {
    const o = A.R.S2, g = b.mine.filter(r => r.left_out !== "yes");
    if (!g.length || !o.lines.length) return null;
    const last = b.mine.filter(r => r.row_id === just && r.left_out !== "yes")[0] || g[g.length - 1], q = o.lines.filter(z => z.part === part && z.ground === last.ground && like(z.push, last.push_g) && like(z.lean, last.lean_deg) && z.turned === (last.turned || "right"))[0];
    if (!q) return null;
    const line_ = b.lines.filter(l => fitsRow("S2", part, l.set, last))[0], goal = part === "repeat" ? (line_ ? line_.goal : 10) : 3, ours = w => part === "repeat" ? Math.round(goal * w[0] / 3) + " to " + Math.round(goal * w[1] / 3) + " of " + goal : w[0] + " to " + w[1] + " of 3";
    const bed = o.lines.some(z => z.ground === "bed"), road = !bed ? "" : { A: " Take road A: in the dug bed it goes in at 150 g.", B: " Take road B.", open: " Road A or B? Finish the dug bed at 150 g, also flat." }[o.road] || "", said = { yes: "Yes: past 2 cm and still going.", no: "No: under 1 cm after 40 turns.", between: "In between: " + deepest(last) + " mm." }[biteOf(last)];
    /* no door yet: say how far it is, or that the bed comes next */
    const early = () => part === "repeat" ? "These ten decide nothing without the first twelve tries." : needBed(g) ? "No door yet. Not even 1 kg went in, so now the dug bed, on another day: one spade deep, or a bucket of loose soil." : b.goal - b.left + " of " + b.goal + " tries. Too early for a door." + (l => l.length ? " Still open: " + l.join(", ") + "." : "")(b.lines.filter(l => l.set.ground === "ordinary" && !l.set.wet && l.done.length < 3).map(l => l.label.replace("Ordinary ground, ", "") + (l.done.length ? " (" + l.done.length + " of 3)" : " (empty)")));
    const out = { n: g.length, more: [], stop: [], facts: [], verdict: "", say: (line_ ? line_.label : "Other settings") + ". " + said + " So far " + q.yes + " of " + q.n + " went in. " + (q.want ? (q.guess !== null && q.want[0] === 0 && q.want[1] === 3 ? "You guessed " + q.guess + " of " + goal + ". Our sums cannot say it: anything from none to all." : guessWords(q.guess, ours(q.want), "of " + goal)) : q.guess !== null ? "You guessed " + q.guess + " of " + goal + ". We have no number for this one." : ""),
      big: o.again === "fell" && o.start === "missing" ? "The push is missing at the start: flat with 50 g it went in under 5 of 10 times. So it is door HALF. Page 5 of the thin folder says what comes now." + road : o.again === "fell" ? "Under 5 of 10. So it is door HALF. Page 5 of the thin folder says what comes now." + road : o.again === "held" && o.door === "yes" ? "Door YES, and it held ten times. Page 5 of the thin folder says what comes now." : (o.door === "few" ? early() : DOORS[o.door]) + road, row: [(o.door === "few" || o.door === "ask" ? "No door yet" : o.door === "dry" ? "Too dry to say" : o.door === "check" ? "Look again" : o.door === "hand" ? "Door HALF, perhaps the hand did it" : "Door " + o.door.toUpperCase()) + ", " + b.lines.map(l => l.done.filter(r => biteOf(r) === "yes").length).reduce((x, y) => x + y, 0) + " of " + g.length + " tries went in", ""] };
    { const z = o.lines.filter(z => z.part === part && z.want && z.guess !== null && z.ground === "ordinary" && z.push === 150 && z.lean === 45)[0]; out.row[1] = z ? "150 g: " + ours(z.want) : "see the test"; }
    if (part === "repeat" && o.more) { if (o.again !== "held" && o.start !== "missing") out.big = o.more; else out.more.unshift(o.more); }
    if (q.pull.length) out.more.push("Pulled where it stopped: " + q.pull.map(x => +x.toFixed(2)).join(", ") + " kg. That is one drill, not the dart.");
    if (o.door === "few") out.more.push("The door needs three tries each in ordinary ground: 150 g leaning, 150 g flat, 150 g the wrong way, and 1 kg. The dug bed only if every try with 1 kg stayed under 1 cm.");
    if (o.thread === "pulls") out.more.push("Turned the right way it gets at least 1 cm deeper than the wrong way. So the thread does it, not only your hand.");
    if (o.thread === "hand" && o.door !== "hand") out.more.push("Turned the wrong way it gets nearly as deep. The thread does not help yet.");
    if (o.door === "yes" && !o.again) out.more.push("Three tries are few. Ten more of each, leaning with 150 g and flat with only 50 g, when your calendar says \"The drill again\": tap it at the top.");
    out.more.push("This does not say that the motor can do it, or how much the drill holds.");
    return out;
  },
  S4(A, ctx, b) {
    const S = P.SMALL, o = A.R.S4.filter(z => like(z.soil_no, ctx.soil_no) && z.soil === ctx.soil_kind)[0], g = b.mine.filter(r => r.left_out !== "yes");
    if (!o || !g.length) return null;
    const last = b.mine.filter(r => r.row_id === just && r.left_out !== "yes")[0] || g[g.length - 1], of = k => o.kinds.filter(z => z.kind === k)[0], a = of(last.kind), f = of("free"), name = z => b.lines.filter(l => l.set.kind === z.kind)[0].label, W = w => w[0] + " kg (" + w[1] + " to " + w[2] + ")";
    if (!a) return null;
    const out = { n: g.length, more: [], stop: [], verdict: "", big: { cure: "Your hand pushes the cart. The other pulls do not count until that is cured. Then tie the line to the cart once more.", few: "Too few pulls. 5 with free wheels in the sand are needed for a verdict.", works: "It works: " + (f && f.good.k) + " of " + (f && f.good.n) + " times the cart came out.", fails: "It does not work: only " + (f && f.good.k) + " of " + (f && f.good.n) + " times the cart came out.", open: "Open: " + (f && f.good.k) + " of " + (f && f.good.n) + ". " + (f && f.good.n < 10 ? "Five more, please." : "Ten pulls do not decide it.") }[o.verdict],
      say: name(a) + ": highest pull " + range(a.size.min, a.size.max, kgf) + " kg. " + (a.want ? guessWords(a.guess, last.kind === "floor" ? "under 0.5 kg" : W(a.want), "kg") : (a.guess === null ? "" : "You guessed " + a.guess + " kg. ") + "Here only one thing counts: the cart stands still."),
      facts: [["Cart moved", last.cart_cm, "cm"], ["Anchor slipped", last.slip_cm, "cm"]], row: [(f ? "came out " + f.good.k + " of " + f.good.n : "not yet") + (o.verdict === "cure" ? ", hand pushes" : ""), f && f.guess !== null ? S.winch.free[1] + " to " + S.winch.free[2] + " kg" : "after your guess"] };
    if (!o.hand) out.more.push("The line was not yet tied to the cart itself. So nobody knows whether your hand pushes the cart.");
    if (last.kind !== "free") out.more.push("One try of this kind gives no verdict.");
    if (f) out.more.push("Came out means: moved 40 cm or more, and the anchor slipped less than 10 cm.");
    if (last.kind === "locked" && num(last.peak_kg) >= S.winch_stop_kg.locked && num(last.cart_cm) < 1) out.more.push("Over 5 kg, did not move. That is a result.");
    if (last.gave === "part") out.stop.push("A printed part gave way. Photo first. Do not wind on.");
    if (A.R.T0.luggage && A.R.T0.luggage.used) out.more.push(SCALE);
    return out;
  },
  S5(A, ctx, b) {
    const S = P.SMALL, o = A.R.S5.filter(z => like(z.soil_no, ctx.soil_no) && z.soil === ctx.soil_kind)[0], g = b.mine.filter(r => r.left_out !== "yes"); if (!o || !g.length) return null;
    const last = b.mine.filter(r => r.row_id === just && r.left_out !== "yes")[0] || g[g.length - 1], key = r => num(r.press_kg) + "|" + (r.hole || "no"), a = o.lines.filter(z => z.key === key(last))[0]; if (!a) return null;
    const push = o.more.split("|")[0] + " kg", kg = o.more === "0.6|no" ? 2 : 3, mark = S.screw_rover[String(kg)][1], ten = o.ten || { k: 0, n: 0 }, name = k => { const l = b.lines.filter(z => z.set.press_kg === k.split("|")[0] && z.set.hole === k.split("|")[1])[0]; return l ? l.label : k; }, hole = o.more === "0.9|yes";
    const big = { few: "Finish the twelve tries before you read anything out of them.", ten: "2 of 3 or more held " + mark + " kg" + (hole ? " with the hole" : ": the push of a " + kg + " kg rover") + ". Ten more with " + push + (hole ? " and the hole" : "") + ", " + ten.n + " are done.", go: ten.k + " of 10 held " + mark + " kg: a " + kg + " kg rover can set this screw here. Go on.", cannot: "Only " + ten.k + " of 10 held " + mark + " kg: a " + kg + " kg rover cannot set this screw in this soil.",
      hole: ten.k + " of 10 held 2.5 kg with the hole: \"hole first\" is worth a drawing.", nohole: "Only " + ten.k + " of 10 held 2.5 kg with the hole: not worth a drawing.", drop: "A 3 kg rover cannot set this screw here, and the hole does not help. Drop the small screw, and this machine with it.", wheel: "At 0.9 kg most pulls lie between 1.5 and 2.5 kg: do the wheel test first. The hole did not help: then drop the small screw, and this machine with it.", mixed: "The three pulls at 0.9 kg are all different, the sheet has no rule for that. The hole did not help: drop the small screw, and this machine with it." }[o.next];
    const out = { n: g.length, more: [], stop: [], verdict: "", big, say: name(a.key) + ": " + kgf(num(last.depth_cm)) + " cm deep, held " + f2(num(last.peak_kg)) + (last.ended === "limit" ? " kg or more. " : " kg. ") + (a.guess === null ? "Type your own guess, then you see ours." : a.want ? "You guessed " + a.guess + " cm. We had predicted " + a.want + " cm." : last.hole === "yes" && ctx.soil_kind === "loam_settled" ? "You guessed " + a.guess + " cm. We had predicted nearly all the way in." : "You guessed " + a.guess + " cm. We have no number for this one."),
      facts: [["Depth, middle", kgf(a.depth.median), "cm"], ["Lowest", kgf(a.size.min), "kg"], ["Highest", kgf(a.size.max) + (a.limit ? "+" : ""), "kg"]],
      row: ["held 2.5 kg: " + [["0.9|no", "at 0.9 kg"], ["0.9|yes", "with hole"]].map(([k, w]) => { const z = o.lines.filter(y => y.key === k)[0]; return z ? w + " " + z.x.filter(x => x >= S.screw_rover["3"][1]).length + " of " + z.x.length : ""; }).filter(Boolean).join(", "), a.want && a.guess !== null ? a.want + " cm deep" : "see the test"] };
    if (o.stuck > 1 || o.wound > 1) out.more.push("The key stuck " + o.stuck + " times, the line wound up " + o.wound + " times. More than once in 12: the letting go is not good enough yet.");
    if (o.hard) out.more.push("Over 200 g to turn in " + plural(o.hard, "tries") + ": the motor is too weak there, a person sets the screw.");
    if (ctx.soil_kind !== "loam_settled") out.more.push("This test is meant for settled garden soil. For this ground we have no number.");
    if (o.next !== "few") out.more.push("Three tries only show big differences.");
    if (A.R.T0.luggage && A.R.T0.luggage.used) out.more.push(SCALE);
    return out;
  },
  S6(A) {
    const o = A.R.S6; if (!o.n) return null;
    return { n: o.n, more: ["It does not show how much the scoop holds. That comes from the pulls."], stop: [], verdict: "", facts: [], big: { few: "Go on to ten drops.", dead: "Dead: nose first in only " + (o.first > P.SMALL.drop_dead ? o.k + " of " + o.n + ", 15 of 20 were needed" : o.first + " of 10") + ". It lands badly.", again: o.first + " of the first 10. Ten more drops, and 15 of all 20 must be a yes.", passed: "Passed: nose first in " + (o.first >= P.SMALL.drop_pass ? o.first + " of 10" : o.k + " of " + o.n) + ". It lands well." }[o.verdict],
      say: "Nose first in " + o.k + " of " + o.n + ". " + (o.guess === null ? "Type your own guess, then you see ours." : "You guessed " + o.guess + " of 10. We had predicted " + P.SMALL.drop_guess + " of 10."), row: ["nose first " + o.k + " of " + o.n, o.guess === null ? "after your guess" : P.SMALL.drop_guess + " of 10"] };
  },
  S8(A, ctx, b) {
    const S = P.SMALL, o = A.R.S8, g = b.mine.filter(r => r.left_out !== "yes"); if (!g.length) return null;
    const last = b.mine.filter(r => r.row_id === just && r.left_out !== "yes")[0] || g[g.length - 1], w = S.rib_cm[last.wheels], own = o[last.wheels].guess, both = o.smooth.guess !== null && o.ribs.guess !== null;
    return { n: g.length, stop: [], verdict: "", big: { few: notYet(o.n, S.rib_n, "pair"), helps: "The ribs help this cart: farther in " + o.wins + " of " + o.n + ".", wrong: "Not farther: only " + o.wins + " of " + o.n + ". We were wrong.", easy: "Both come 8 cm or more: too easy. Let the cart drag a full half litre bottle and start again.", open: "Farther in " + o.wins + " of " + o.n + ", not in all. The sheet has no rule for that: send the numbers in the chat." }[o.verdict],
      say: (last.wheels === "ribs" ? "Ribs" : "Smooth") + ": " + last.way_cm + " cm. " + guessWords(own, w[1] + " to " + w[2] + " cm", "cm"), more: ["Without any slip it would be 10 cm smooth and 11.5 with ribs."], facts: o.n && o.verdict !== "few" ? [["Smooth, middle", kgf(o.smooth.size.median), "cm"], ["Ribs, middle", kgf(o.ribs.size.median), "cm"], ["Ribs farther", o.wins + " of " + o.n, ""]] : [],
      row: [o.verdict === "few" ? o.n + " of " + S.rib_n + " pairs" : o.n ? "ribs farther in " + o.wins + " of " + o.n : "no whole pair yet", both ? "5 of 5" : "after your guess"] };
  },
  S9(A, ctx, b) {
    const S = P.SMALL, o = A.R.S9.filter(z => z.material === ctx.material)[0], g = b.mine.filter(r => r.left_out !== "yes"); if (!o || !g.length) return null;
    const last = b.mine.filter(r => r.row_id === just && r.left_out !== "yes")[0] || g[g.length - 1], at_ = k => o.lines.filter(z => z.start === k)[0], a = at_(last.start), name = k => b.lines.filter(l => l.set.start === k)[0].label, ours = /^air/.test(a.start), now_ = at_(o.row), letter = { air30: "A", hand: "B", coins: "C" }[o.row], miss = k => k + " not bitten", big = "Print the big one, middle_scoop_sharp_PLA in the folder scoop_edge, after both competitions.";
    const enough = now_ && now_.yes + " of " + (now_.yes + now_.no) + (now_.n < S.bite_n ? " so far, that is enough. " : ". "), before = at_(o.row === "coins" ? "hand" : "air30");
    return { n: g.length, stop: [], verdict: "", facts: [], big: { few: now_ ? "Line " + letter + ": " + now_.yes + " bitten, " + now_.no + " not. Go on." : before ? miss(before.no) + ": 8 of 10 cannot be reached. Next line: " + (o.row === "hand" ? "B, laid down by hand." : "C, by hand with 8 g of coins.") : "Line A is missing here. Is it on another phone? Bring its numbers back in, on the page Copy.", strong: enough + "A strong yes. " + big, lies: enough + "It bites, it only does not land well. " + big, weak: enough + "A weak yes. Print the big one only if the printer has nothing else to do.", no: "Also in line C " + (now_ && miss(now_.no)) + ". Do not print the big one. That is a result too: it saves 4.4 hours." }[o.next],
      say: name(a.start).replace(/^([A-E])\. (.*)$/, "Line $1, $2") + ": " + (a.yes + " of " + (a.yes + a.no)) + " bitten" + (a.upside ? ", " + a.upside + " on its hoop" : "") + ". " + (a.guess === null ? "Type your own guess, then you see ours." : "You guessed " + a.guess + " of 10. " + (ours ? "We had guessed " + S.bite_guess[0] + " of 10 (" + S.bite_guess[1] + " to " + S.bite_guess[2] + ")." : "We have no number for this line.")),
      more: (o.tips ? [o.tips === "yes" ? "Line E: weight stops the tipping. The big one gets 120 g of coins, flat on top of the blade, half on each side of the arm." : "Line E: weight alone does not stop the tipping."] : at_("coins30") ? ["Line E does not decide the print. It tells if weight stops the tipping."] : []).concat(["Film one try from the side: shot R.", "Does it lean to one side when it has bitten? Then write L into the note.", "It cannot show damp sand, stones or a dry crust outside."]).concat(at_("air100") ? ["The tries from 1 m decide nothing. They are only about landing."] : []), row: [o.lines.map(z => (z.start === "air100" ? "from 1 m" : name(z.start).slice(0, 1)) + " " + z.yes + " of " + (z.yes + z.no)).join(", ") + " bitten", o.lines.some(z => z.start === "air30" && z.guess !== null) ? "6 of 10 (2 to 9)" : "after your guess"] };
  },
  S7(A, ctx, b) {
    const S = P.SMALL, o = A.R.S7.filter(z => z.material === ctx.material)[0], g = b.mine.filter(r => r.left_out !== "yes"); if (!o || !g.length) return null;
    const last = b.mine.filter(r => r.row_id === just && r.left_out !== "yes")[0] || g[g.length - 1], a = o[last.wheels], w = S.wheel[last.wheels].map(f0), both = o.blocked.guess !== null && o.turning.guess !== null, sh = S.wheel_share;
    const out = { n: g.length, more: [], stop: [], verdict: "", big: { few: notYet(o.rounds, S.wheel_n, "round"), over: "Rounds with 650 g are not in the sum, so eight are not there. Send the numbers in the chat.", low: "Turning does not help much. We were wrong.", two: "Turning wheels really help, as much as an anchor twice as strong: the first rule of every rescue.", helps: "Turning wheels really help.", more: "Not shown. Do eight more rounds on another day.", open: "Not shown. Either it helps little, or the pulls scatter too much." }[o.verdict],
      say: cap(last.wheels) + ": " + last.cup_g + " g. " + guessWords(a.guess, w[0] + " g (" + w[1] + " to " + w[2] + ")", "g"), facts: o.ratio.length && o.verdict !== "few" ? [["Blocked", f0(o.blocked.size.median), "g"], ["Turning", f0(o.turning.size.median), "g"], ["Blocked / turning", o.middle.toFixed(1), "times"]] : [],
      row: [o.verdict === "few" ? o.rounds + " of " + S.wheel_n + " rounds" : o.ratio.length ? "blocked higher in " + o.wins + " of " + o.used + ", " + o.middle.toFixed(1) + " times" : "no whole round yet", both ? "2.0 (1.2 to 3.5)" : "after your guess"] };
    if (both && o.ratio.length) out.more.push("Blocked divided by turning: we had predicted 2.0 (1.2 to 3.5). Material salt.");
    if (o.used >= S.wheel_n) out.more.push("Wheel share, turning: " + o.share.toFixed(2) + ". " + (o.share < sh[0] ? "The light launcher as drawn is enough, in our sums, for rovers of 2, 3 and 5 kg on level sand." : o.share <= sh[1] ? "The light launcher is enough, in our sums, for 2 and 3 kg." : o.share <= sh[2] ? "The light launcher is enough, in our sums, only for 2 kg." : "Nothing drawn so far is enough. First test wheels that a motor turns."));
    if (o.over) out.more.push(plural(o.over, "rounds") + " reached 650 g and " + (o.over === 1 ? "is" : "are") + " not in the sum.");
    out.more.push("It can not show wheels turned by a motor.");
    return out;
  },
  S3(A, ctx, b) {
    const o = A.R.S3.filter(z => like(z.soil_no, ctx.soil_no) && z.soil === ctx.soil_kind && z.rover === (ctx.rover_kg || "5"))[0], g = b.mine.filter(r => r.left_out !== "yes");
    if (!o || !g.length) return null;
    const last = b.mine.filter(r => r.row_id === just && r.left_out !== "yes")[0] || g[g.length - 1], a = o.tips.filter(z => z.tip === last.tip)[0]; if (!a) return null;
    const name = z => z.tip === "short" ? "Short point" : "Long point", next = { few: "Too few screws. 3 are needed for a verdict.", slide: "Passed. Print the slide for part 2.", slide_long: "Passed with the long point. Print the slide, and use the long point.", long: "Not passed with the short point. Now three with the long point. All 3 must hold, it is a second chance.", stop: o.rover === "5" ? "Not passed. Stop here: the long point may only be pulled to 3 kg, so it cannot show 4 kg." : "Both points failed. Stop here." }[o.next], mark = kgf(o.mark);
    const out = { n: g.length, more: [], stop: [], verdict: "", big: next, say: name(a) + ": " + a.held.k + " of " + a.held.n + " held " + mark + " kg, what a rover of " + o.rover + " kg needs. " + (a.want ? guessWords(a.guess, a.want[0] + " to " + a.want[1] + " kg", "kg") : a.guess === null ? "" : "You guessed " + a.guess + " kg. We have no number for this one."),
      facts: [["Lowest", kgf(a.size.min), "kg"], ["Highest", kgf(a.size.max) + (a.limit ? "+" : ""), "kg"], ["Middle depth", kgf(a.depth.median), "cm"]],
      draw: () => strip(o.tips.slice().sort((x, y) => x.tip < y.tip ? 1 : -1).map(z => ({ name: name(z), pts: b.lines.filter(l => l.set.tip === z.tip)[0].done.map((r, i) => ({ v: z.x[i], kind: r.ended === "limit" ? "held" : "", fresh: freshOf({ raw: r }), label: f2(z.x[i]) })), band: z.want && z.guess !== null ? z.want : null, mid: z.size.median, marks: [[o.mark, mark + " kg"]] })), { unit: "kg", aria: "Pull of every screw" }),
      row: [o.tips.map(z => z.tip + " " + z.held.k + " of " + z.held.n).join(", ") + " held " + mark + " kg", a.want && a.guess !== null ? a.want[0] + " to " + a.want[1] + " kg" : "none"] };
    if (a.limit) out.more.push(a.limit + " held to the stop. What they hold above it is not known.");
    if (a.snapped) out.more.push(a.snapped + " snapped. Write into the note where it broke. That is a result too.");
    if (ctx.soil_kind !== "loam_settled") out.more.push("This test is meant for settled garden soil. For this ground we have no number.");
    if (A.R.T0.luggage && A.R.T0.luggage.used) out.more.push(SCALE);
    return out;
  },
  T9(A, ctx, b) {
    const o = A.R.T9.filter(z => like(z.soil_no, ctx.soil_no) && z.soil === ctx.soil_kind)[0];
    if (!o) return null;
    const n = o.x.length, one = o.fac.every(f => Math.abs(f - o.fac[0]) < 1e-9), k = one ? 1 / o.fac[0] : 1, z = one ? o.raw : o.size, vals = (one ? o.raw_n : o.x).map(KG), held = o.held.filter(Boolean).length, full = b.left <= 0;
    const w = o.want && o.want.slice(1).map(v => KG(v) * k), rng = span(z, held, n);
    const out = { n, more: [], stop: [], say: (n === 1 ? "Your first pull holds " : "Your " + n + " pulls hold ") + rng + ". " + (w ? "We had predicted " + range(w[0], w[1], kgf) + " kg. " + verdictWords(o.verdict, n, full) + (n > 1 && verdictClass(o.verdict) === "out" ? DIR[o.size.mean > o.want[2] ? "more" : "less"] : "") : o.usable ? "There is no prediction for this ground. Yours is the only number." : "The stick is too thin, thick, short or long to compare it with the prediction."),
      facts: [["Middle", kgf(KG(one ? o.raw.median : o.size.median)), "kg"], ["Lowest", kgf(KG(z.min)), "kg"], ["Highest", kgf(KG(z.max)), "kg"]],
      draw: () => strip([{ pts: vals.map((v, i) => ({ v, kind: o.held[i] ? "held" : "", fresh: freshOf(o.g[i]), label: f2(v) })), band: w, mid: KG(one ? o.raw.median : o.size.median) }], { unit: "kg", aria: "Your pulls and the predicted range" }), verdict: o.verdict || "" };
    out.row = [rng, w ? range(w[0], w[1], kgf) + " kg" : "none"];
    if (w && Math.abs(k - 1) > 0.02) out.more.push("The sheet says " + range(KG(o.want[1]), KG(o.want[2]), kgf) + " kg for a stick 20 mm thick. Yours is " + o.g[0].stick_mm + " mm, so its range is " + range(w[0], w[1], kgf) + " kg.");
    if (!one) out.more.push("You used different sticks. All pulls are turned into a stick 20 mm thick, 100 mm deep.");
    { const g = b.mine.filter(r => r.guess)[0]; if (g) out.more.unshift("Your own guess was " + g.guess + " kg."); }
    if (o.soil_wrong) out.more.push("The soil here is not what the sums took. Do not trust their pull for the dart in this ground, trust T2.");
    const d = groups(o.g, "date").filter(q => q[0][0]);
    if (d.length > 1) out.more.push("Middle pull by day: " + d.map(q => nice(q[0][0]) + " " + kgf(median(q[1].map(r => rightKg(A.R.T0, r.peak_kg)))) + " kg").join(", ") + ".");
    if (A.R.T0.luggage && A.R.T0.luggage.used) out.more.push(SCALE);
    if (n >= 5 && o.dart) out.more.push("The stick compares soils and days. It cannot tell what the dart will hold.");
    return out;
  },
  T2(A, ctx, b) {
    const here = g => like(g.soil_no, ctx.soil_no) && (g.soil || g.kind) === ctx.soil_kind && g.rope === "low rope", d = A.R.T2.groups.filter(g => here(g) && g.anchor === "dart" && g.leg === "on")[0], q = A.R.T2.groups.filter(g => here(g) && g.anchor === "plough")[0];
    if (!d && !q) return null;
    const out = { more: [], stop: [], n: (d ? d.n : 0) + (q ? q.n : 0), facts: [], verdict: "" }, dl = b.lines[0], full = dl.done.length >= dl.goal, nm = g => g.number === 1 ? "before 5 cm" : "in the whole pull";
    const text = g => span(g.size, g.held.filter(Boolean).length, g.x.length);
    if (d && d.x.length) {
      const w = d.want, n = d.x.length, h = d.held.filter(Boolean).length;
      out.verdict = w ? w.verdict : "";
      out.say = (n === 1 ? "Your first pull with the dart holds " : "Your " + n + " pulls with the dart hold ") + text(d) + ". " + (w ? "We had predicted " + range(KG(w.low), KG(w.high), kgf) + " kg. " + (h && verdictClass(w.verdict) === "in" ? "As far as this dart may be pulled, the sum is right." : verdictWords(w.verdict, n, full) + (n > 1 && verdictClass(w.verdict) === "out" ? DIR[d.size.mean > w.high ? "more" : "less"] : "")) : "There is no prediction for this ground.");
      out.row = [text(d), w ? range(KG(w.low), KG(w.high), kgf) + " kg" : "none"];
      if (h) out.more.push(h + " of " + n + " ended at the limit. What the ground holds above it is not known.");
      if (w && w.wrong) out.more.push("We had written down before the first pull that this result would prove the sum wrong. Do not change the prediction.");
      if (d.nose.n >= 3) out.more.push("The nose came up first in " + d.nose.k + " of " + d.nose.n + " pulls. The sums expect that nearly always" + (d.nose.wilson[1] < 0.5 ? ", so their picture of how it lets go is wrong." : "."));
    } else if (d) { out.say = "The dart has not held anything yet: " + plural(d.n, "tries") + " without a pull. They count as 0."; out.row = ["no pull yet", ""]; }
    else { out.say = "The plough holds " + text(q) + ". There is no pull with the dart yet."; out.row = ["plough only", ""]; }
    { const g = ["dart", "plough", "scoop"].map(a => [a, b.mine.filter(r => r.guess && r.anchor === a)[0]]).filter(x => x[1]); if (g.length) out.more.unshift("Your own guess: " + g.map(x => x[0] + " " + x[1].guess + " kg").join(", ") + "."); }
    const miss = b.mine.filter(r => r.left_out !== "yes" && kindOf("T2", r) === "half").length;
    out.miss = miss;
    if (miss) out.more.push("Number 1 is still missing for " + plural(miss, "pulls") + ". Until it is read from the film, the sum uses number 2 for that anchor.");
    if (A.R.T0.luggage && A.R.T0.luggage.used) out.more.push(SCALE);
    const c = A.R.T2.compare.filter(z => here(z) && z.other === "plough")[0];
    if (c) {
      const all = b.left <= 0, same1 = d && q && d.number === 1 && q.number === 1, t = c.numbers[1], z = t.test, luck = z && (z.p < 0.001 ? "less than once in 1000 times" : z.p < 0.0015 ? "about once in 1000 times" : z.p < 0.1 ? "about " + (1000 * z.p).toFixed(0) + " times in 1000" : "about " + (100 * z.p).toFixed(0) + " times in 100");
      out.against = t; const span = "In the whole pull";
      out.versus = !all ? "Dart against plough: " + notYet(b.goal - b.left, b.goal, "pull") : !z ? "Dart against plough: too few pulls of one of the two."
        : t.winner === "dart" ? span + " the dart holds more than the plough. If both were equally good, luck alone would give this " + luck + "." : t.winner === "other" ? span + " the plough holds more than the dart. If both were equally good, luck alone would give this " + luck + ". A result is a result." : t.winner === "none" ? span + " there is no clear difference between dart and plough. That does not mean both are equally good." : "Dart and plough: too few different pulls to tell.";
      if (z && all) out.more.push(ctx.soil_kind === "loam_settled" ? "Dart against plough in this soil is main question 1, chosen before the first pull." : ctx.soil_kind === "sand_dry" ? "Dart against plough and against scoop in dry sand is main question 2, chosen before the first pull." : "Dart against plough is a side result here. The two main questions, chosen before the first pull, are settled moist soil and loose dry sand.");
      if (z && all) out.pair = [kgf(KG(median(t.number === 1 ? d.x : d.whole.x))) + " against " + kgf(KG(median(t.number === 1 ? q.x : q.whole.x))) + " kg", { dart: "The dart holds more", other: "The plough holds more", none: "No clear difference" }[t.winner] || "Too few pulls to tell"];
      if (all && same1 && c.numbers[0].test) { const u = c.numbers[0]; out.more.push("Before 5 cm: " + ({ dart: "the dart holds more.", other: "the plough holds more.", none: "no clear difference." }[u.winner] || "too few pulls to tell.")); }
      if (all && c.mass[0] && c.mass[1] && Math.abs(c.mass[0] - c.mass[1]) > 5) out.stop.push("The dart weighs " + c.mass[0].toFixed(0) + " g and the plough " + c.mass[1].toFixed(0) + " g. They may differ by 5 g at most, so the comparison is not fair.");
      if (!c.same_days && all) out.more.push("Dart and plough were not pulled on the same days. Then the weather may make the difference.");
    }
    const sc = A.R.T2.groups.filter(g => here(g) && g.anchor === "scoop")[0], cs = A.R.T2.compare.filter(z => here(z) && z.other === "scoop")[0], ts = cs && cs.numbers[1];
    if (sc) { out.n += sc.n; if (sc.whole.x.length) out.more.push("The scoop holds " + span(sc.whole.size, sc.whole.held.filter(Boolean).length, sc.whole.x.length) + " in the whole pull."); }
    if (ts && ts.test) out.more.push(b.left > 0 ? "Dart against scoop counts only when all " + b.goal + " pulls are done." : ({ dart: "The dart holds more than the scoop.", other: "The scoop holds more than the dart.", none: "Dart against scoop: no clear difference." }[ts.winner] || "Dart and scoop: too few pulls to tell.") + " The scoop is pulled as it is, lighter than the dart.");
    const w2 = q && d && d.number === 2 ? 2 : q && q.number, qq = q && (w2 === 2 ? q.whole : q);                 /* like against like */
    const pts = (g, z) => g.pulled.map((r, i) => ({ v: KG(z.x[i]), kind: z.held[i] ? "held" : "", fresh: freshOf(r), label: f2(KG(z.x[i])) })).concat(g.g.filter(r => NO_PULL.includes(r.stopped_by)).map(r => ({ v: 0, kind: "zero", fresh: freshOf(r), label: "no pull" })));
    if (!q || b.left <= 0) out.draw = () => strip([d && { name: "Dart, " + nm(d), pts: pts(d, d), band: d.want ? [KG(d.want.low), KG(d.want.high)] : null, mid: d.x.length ? KG(d.size.median) : null }, q && { name: "Plough, " + nm({ number: w2 }), pts: pts(q, qq), mid: KG(qq.size.median) }, sc && sc.whole.x.length && { name: "Scoop, in the whole pull", pts: pts(sc, sc.whole), mid: KG(sc.whole.size.median) }].filter(Boolean), { unit: "kg", aria: "Pulls of the anchors" });
    const w = A.R.T2.winch.filter(z => like(z.soil_no, ctx.soil_no) && z.soil === ctx.soil_kind)[0];
    if (w && full) out.more.push("For the winch: at most " + w.n.toFixed(0) + " N here. That is 80 % of the lowest pull, never over 40 N.");
    if (b.mine.some(r => r.left_out !== "yes" && r.stopped_by === "broke")) out.stop.push("Something broke or slipped. Photo, repair, then start the count again.");
    return out;
  },
  T1(A, ctx, b, part) {
    const list = part === "hand" ? A.R.T1.hand.filter(z => like(z.soil_no, ctx.soil_no) && z.soil === ctx.soil_kind) : A.R.T1.dart.filter(z => z.soil === ctx.soil_kind && z.how !== "other pull");
    if (!list.length) return null;
    const name = z => part === "hand" ? z.lean + " degrees, " + z.push + " g" : z.how === "slack" ? "Slack rope" : "Gentle pull", last = just && b.mine.filter(r => r.row_id === just)[0];
    const z = (last && list.filter(q => part === "hand" ? like(q.lean, last.lean_deg) && like(q.push, last.push_g) : q.how === (num(last.pull_g) < 50 ? "slack" : "gentle"))[0]) || list[list.length - 1];
    const W = w => w[1] <= 0.1 ? "hardly ever, 0 to 10 of 100" : w[0] >= 0.8 ? "nearly always, 80 to 100 of 100" : Math.round(100 * w[0]) + " to " + Math.round(100 * w[1]) + " of 100", goal = part === "hand" ? 5 : 15, fit = z.want ? shareFits(z.went, z.want) : "";
    const out = { n: list.reduce((a, q) => a + q.went.n, 0), more: [], stop: [], verdict: fit, say: name(z) + ": " + z.went.k + " of " + z.went.n + " went in. " + (z.want ? "We had predicted " + W(z.want) + ". " + verdictWords(fit, z.went.n, z.went.n >= goal, "One try proves nothing yet.") : "There is no prediction for this ground."),
      draw: () => shares(list.map(q => ({ name: name(q), c: q.went, want: q.want }))), facts: [["Went in", z.went.k + " of " + z.went.n], z.s && ["Middle time", kgf(z.s.median), "s"], z.depth && ["Middle depth", z.depth.median.toFixed(0), "mm"]] };
    out.row = [list.map(q => (part === "hand" ? q.lean + "\u00b0 " + q.push + " g " : q.how + " ") + q.went.k + "/" + q.went.n).join(", "), list.some(q => q.want) ? list.filter(q => q.want).map(q => pct(q.want) + " %").join(", ") : "none"];
    out.more.push("The coloured line shows where the true share may lie: " + pct(z.went.wilson) + " of 100 for " + z.went.n + " tries." + (list.some(q => q.want) ? " Grey is what we had predicted." : ""));
    const p = part === "dart" && A.R.T1.slack_or_gentle && A.R.T1.slack_or_gentle[ctx.soil_kind];
    if (p !== undefined && p !== false && b.left <= 0) out.more.push(p < 0.05 ? "The gentle pull makes a real difference." : "Slack or gentle: not enough to say that they differ.");
    if (part === "hand" && ctx.soil_kind === "bed_dug") { const h = b.mine.filter(r => r.left_out !== "yes" && num(r.push_g) === 300 && num(r.lean_deg) === 45); if (h.length >= 5 && h.slice(-5).every(r => r.went_in === "no")) out.stop.push("5 misses in a row at 300 g in a dug bed. Keep the film. The tip of the drill has to change, then the count starts at 1 again."); }
    return out;
  },
  T3(A, ctx, b) {
    const o = A.R.T3.filter(z => z.how === "placed")[0];
    if (!o) return null;
    const c = o.upright, out = { n: c.n, more: [], stop: [], verdict: "", say: c.k + " of " + c.n + " got up. " + (c.n < 5 ? "Five from each side will tell more." : "So the true share lies between " + pct(c.wilson).replace(" to ", " and ") + " of 100.") + " In our computer simulation it was 1409 of 1410, on smooth ground up to 15 degrees.",
      facts: [["Got up", c.k + " of " + c.n], o.s && ["Middle time", kgf(o.s.median), "s"], o.anchored.n ? ["Drilled in", o.anchored.k + " of " + o.anchored.n] : null], row: [c.k + " of " + c.n, "1409 of 1410"] };
    if (o.s) out.draw = () => strip([{ name: "Seconds until upright", pts: A.rows.T3.filter(q => q.left_out !== "yes" && q.how === "placed" && q.upright === "yes" && "upright_s" in q).map(q => ({ v: q.upright_s, fresh: freshOf(q), label: kgf(q.upright_s) + " s" })), mid: o.s.median, marks: [[P.MODEL.right_s[0], "program, middle"], [P.MODEL.right_s[1], "longest"]] }], { unit: "s", aria: "Seconds until upright" });
    if (b.left > 0 && b.mine.length % 6 === 0) out.more.push("6 more are done. Plug out and move the leg gently by hand. Loose on its motor? Two new small couplers, and start at line 1 again.");
    out.more.push("These were laid down by hand. They do not replace real landings.");
    return out;
  },
  T4(A, ctx, b) {
    const o = A.R.T4.filter(z => String(z.springs) === ctx.springs && z.rope === ctx.line && z.body === ctx.body)[0];
    if (!o) return null;
    const s = o.size, m = v => v.toFixed(2), sure = s.ci && s.ci[0] <= o.model && o.model <= s.ci[1], out = { n: s.n, more: [], stop: [], verdict: "", facts: [["Middle", m(s.median), "m"], ["Lowest", m(s.min), "m"], ["Highest", m(s.max), "m"]],
      say: (s.n === 1 ? "Your first shot lands " : "Your " + s.n + " shots land ") + range(s.min, s.max, m) + " m away. We had predicted " + o.model.toFixed(1) + " m. " + (s.n < 2 ? "One shot proves nothing yet." : near(s.mean, o.model, sure)),
      draw: () => strip([{ pts: o.x.map((v, i) => ({ v, fresh: freshOf(o.g[i]), label: m(v) })), mid: s.median, marks: [[o.model, "we had predicted " + o.model.toFixed(1) + " m"]] }], { unit: "m", midf: m, aria: "Distance of every shot" }), row: [range(s.min, s.max, m) + " m", o.model.toFixed(1) + " m"] };
    out.more.push("Counted from the main shaft, as the sum does: " + Math.round(100 * P.MODEL.deck_edge_m) + " cm are added to your number.");
    if (s.n > 2) out.more.push("Half of the shots land within " + Math.round(100 * o.half_in_m) + " cm of the middle.");
    if ("lost" in o) out.more.push("Air" + (o.rope === "yes" ? " and rope take " : " takes ") + (100 * o.lost).toFixed(0) + " % of the distance.");
    if (o.damage.k) out.stop.push("Something cracked or came loose. Photo. No more shots until it is repaired.");
    const l = o.springs === 1 ? (o.rope === "yes" ? [1.1, 2.3] : [1.3, 2.6]) : null, d = o.g.map(q => q.distance_cm / 100);
    if (l && d.some(v => v < l[0] || v > l[1])) out.stop.push("A shot landed under " + l[0] + " m or over " + l[1] + " m. Something is not as planned. No more shots until you know what.");
    return out;
  },
  T5(A, ctx) {
    const o = A.R.T5.groups.filter(z => String(z.springs) === ctx.springs && z.rope === ctx.line && z.body === ctx.body)[0];
    if (!o) return null;
    const s = o.size, m = v => v.toFixed(2), sure = s.ci && s.ci[0] <= o.model && o.model <= s.ci[1], out = { n: s.n, more: [], stop: [], verdict: "", facts: [["Middle", m(s.median), "m/s"], ["Lowest", m(s.min)], ["Highest", m(s.max)]],
      say: (s.n === 1 ? "Your first film shows " : "Your " + s.n + " films show ") + range(s.min, s.max, m) + " metres a second. We had predicted " + m(o.model) + ". " + (s.n < 2 ? "One film proves nothing yet." : near(s.mean, o.model, sure)),
      draw: () => strip([{ pts: o.x.map((v, i) => ({ v, fresh: freshOf(o.g[i]), label: m(v) })), mid: s.median, marks: [[o.model, "we had predicted " + m(o.model)]] }], { unit: "m/s", midf: m, aria: "Speed of every shot" }), row: [range(s.min, s.max, m) + " m/s", m(o.model) + " m/s"] };
    out.more.push("The energy in the flying " + o.body + ": " + m(o.energy_j) + " J." + (o.rope === "no" ? " The sum has the rope on. Without it a little more speed is right." : ""));
    { const z = (A.R.T0.phone || {})[num(o.g[0].fps)]; if (z && z.use !== num(o.g[0].fps)) out.more.push("Your falling ball showed that the phone really takes " + z.use.toFixed(0) + " pictures a second. That is used here."); }
    if (o.springs === 1 && s.max > 6) out.stop.push("Over 6 m a second with one spring. Something is not as planned. Stop and work it out first.");
    return out;
  },
  T8(A) {
    const o = A.R.T8, m = P.MODEL;
    if (!o.springs) return null;
    const j = v => v.toFixed(1), out = { n: A.rows.T8.filter(q => q.left_out !== "yes").length, more: [], stop: [], verdict: "", say: "Two springs like yours give a shot " + j(o.two.mean) + " J. We had predicted " + j(o.model_two) + " J. That is " + off(o.two.mean, o.model_two) + ".",
      facts: [["Stiffness", o.k.toFixed(3), "N/mm"], ["Opens at", o.f0.toFixed(1), "N"]], row: [j(o.two.mean) + " J, " + o.k.toFixed(3) + " N/mm", j(o.model_two) + " J, " + m.k_n_mm + " N/mm"],
      draw: () => cross({ x: o.springs.flatMap(s => s.x), y: o.springs.flatMap(s => s.y), a: m.f0_n, b: m.k_n_mm, ylab: "Pull in newtons", xlab: "Longer by, in mm", aria: "Pull of the springs against how far they are drawn" }) };
    out.more.push("We had taken " + m.k_n_mm + " N/mm and " + m.f0_n + " N from the maker's list." + (o.one_only ? " Only one spring is measured, so it was counted twice." : ""));
    out.more.push("With these springs the hand sum gives " + [1, 2, 3].map(n => o.speeds[n].toFixed(1) + " m/s with " + n).join(", ") + ".");
    o.springs.forEach(s => { if (s.grown_mm > 2) out.stop.push("Spring " + s.spring + " got longer by " + j(s.grown_mm) + " mm. It is worn. Do not use it."); if (s.full_n > 41) out.stop.push("Spring " + s.spring + " pulls with " + s.full_n.toFixed(s.full_n < 41.1 ? 2 : 1) + " N at full draw, over the 41 N of our strength sum. Draw it less."); });
    return out;
  },
  T6(A, ctx, b, part) {
    const o = A.R.T6;
    if (part === "lift") return !o.lift ? null : { n: b.mine.length, more: [], stop: [], verdict: "", facts: [], say: "By hand crank it lifted " + o.lift.map(z => z.kg + " kg " + z.ok.k + " of " + z.ok.n + " times").join(", ") + ".", row: [o.lift.map(z => z.kg + " kg " + z.ok.k + "/" + z.ok.n).join(", "), "none"] };
    if (part === "speed") {
      if (!o.speed) return null;
      const s = o.speed, v = s.size, w = P.MODEL.winch_cm_s;
      return { n: v.n, more: ["The prediction is for a rope without a load." + (s.fit ? " Each kg more makes it " + Math.abs(s.fit.b).toFixed(2) + " cm/s " + (s.fit.b < 0 ? "slower." : "faster.") : "")], stop: [], verdict: "", facts: [["Middle", v.median.toFixed(1), "cm/s"], ["Slowest", v.min.toFixed(1)], ["Fastest", v.max.toFixed(1)]], say: "The rope comes in at " + range(v.min, v.max, z => z.toFixed(1)) + " cm a second. We had predicted " + w[0] + " to " + w[1] + " without a load.",
        draw: () => strip([{ pts: s.cm_s.map((z, i) => ({ v: z, fresh: freshOf(s.g[i]), label: z.toFixed(1) })), band: w, mid: v.median }], { unit: "cm/s", aria: "Speed of the rope" }), row: [range(v.min, v.max, z => z.toFixed(1)) + " cm/s", w[0] + " to " + w[1] + " cm/s"] };
    }
    if (!o.pull) return b.mine.length ? { n: b.mine.length, more: [], stop: [], facts: [], verdict: "", say: "5 pulls are needed before a line can be drawn.", row: [b.mine.length + " pulls", ""] } : null;
    const q = o.pull, m = P.MODEL, out = { n: q.n, more: ["The points lie " + q.sd.toFixed(1) + " N round the line, " + q.worst.toFixed(1) + " N at worst."], stop: [], verdict: "", facts: [["Each ampere", q.k.toFixed(1), "N"], q.screen && ["Screen shows", (q.screen.mean > 0 ? "+" : "") + q.screen.mean.toFixed(1), "N"]], say: "Each ampere pulls " + q.k.toFixed(1) + " N with a full drum. We had guessed " + m.winch_n_a + ". That is " + off(q.k, m.winch_n_a) + ".",
      draw: () => cross({ x: q.x, y: q.y, a: m.winch_off_n, b: m.winch_n_a, ylab: "Pull on the scale in newtons", xlab: "Current over the loose rope, in amperes", aria: "Pull against current" }), row: [q.k.toFixed(1) + " N/A", m.winch_n_a + " N/A"] };
    if (q.g.some(r => r.scale_kg > 4)) out.stop.push("Over 4 kg on the scale. Never more than 4.");
    if (q.g.some(r => "shown_n" in r && r.scale_kg * G > 2 * r.shown_n && r.shown_n > 0)) out.stop.push("The scale showed twice what the screen says. Stop and look at the launcher first.");
    return out;
  },
  T0(A, ctx, b, part) {
    const z = A.R.T0;
    if (part === "scale") {
      const l = z.luggage, k = z.kitchen;
      if (!l && !k) return null;
      const w = s => s.fit ? Math.round(1000 * (s.fit.b - 1)) / 10 : null, out = { n: b.mine.length, more: [], stop: [], verdict: "", facts: [l && ["Luggage, worst", (1000 * l.worst_kg).toFixed(0), "g off"], k && ["Kitchen, worst", (1000 * k.worst_kg).toFixed(0), "g off"]] };
      out.say = !l ? "The kitchen scale is wrong by " + (1000 * k.worst_kg).toFixed(0) + " g at most." : !l.fit ? "The luggage scale is wrong by " + (1000 * l.worst_kg).toFixed(0) + " g at most so far. From 4 loads on the page can take its error off." : l.used ? "Your luggage scale shows " + (Math.abs(w(l)) < 0.1 ? "the right number" : Math.abs(w(l)) + " % too " + (w(l) > 0 ? "much" : "little")) + (Math.abs(l.fit.a) >= 0.005 ? ", and " + Math.abs(1000 * l.fit.a).toFixed(0) + " g too " + (l.fit.a > 0 ? "much" : "little") + " at every load" : "") + ". From now on this page takes that off every pull." : "The luggage scale is so far off that its error cannot be taken off. Another scale, please.";
      out.row = [(l ? "luggage " + (1000 * l.worst_kg).toFixed(0) + " g" : "") + (l && k ? ", " : "") + (k ? "kitchen " + (1000 * k.worst_kg).toFixed(0) + " g" : "") + " off at worst", "none"];
      if (l && l.fit) { const g = A.rows.T0.filter(q => q.part === "scale" && q.which_scale === "luggage" && q.left_out !== "yes"); out.draw = () => cross({ x: g.map(q => q.true_kg), y: g.map(q => q.shown_kg), a: 0, b: 1, ylab: "The scale shows (kg)", xlab: "True mass (kg)", aria: "Shown against true mass" }); }
      if (l && A.rows.T0.some(q => q.which_scale === "luggage" && q.left_out !== "yes" && Math.abs(q.true_kg - 2) < 0.6 && Math.abs(q.shown_kg - q.true_kg) > 0.1)) out.stop.push("Wrong by more than 0.1 kg at 2 kg. New battery, then again. Still wrong? Use it, but do this whole test before and after the pulls.");
      return out;
    }
    if (part === "phone") {
      const g = A.rows.T0.filter(q => q.part === "phone" && q.left_out !== "yes" && like(q.fps, ctx.fps) && q.start_cm > q.mark_cm), s = z.phone && z.phone[num(ctx.fps)];
      if (!g.length) return null;
      const f = v => v.toFixed(0), x = g.map(fallFps), fps = num(ctx.fps);
      return { n: g.length, more: [], stop: [], verdict: "", facts: [["Middle", f(median(x))], ["Lowest", f(Math.min(...x))], ["Highest", f(Math.max(...x))]], say: "Your phone says " + fps + " pictures a second. The ball says " + range(Math.min(...x), Math.max(...x), f) + ". " + (!s ? "One drop proves nothing yet." : s.use === fps ? (g.length < 5 ? "So far that fits." : "That fits.") : "The page now uses " + f(s.use) + " for every speed."),
        draw: () => strip([{ pts: x.map((v, i) => ({ v, fresh: freshOf(g[i]), label: f(v) })), mid: median(x), marks: [[fps, "the phone says " + fps]] }], { unit: "", fmt: f, min: 0.8 * fps, max: 1.2 * fps, aria: "Pictures a second" }), row: [range(Math.min(...x), Math.max(...x), f) + " pictures/s", fps + ", as set"] };
    }
    if (!z.mass) return null;
    const N = { dart: "dart", plough: "plough", scoop: "scoop", dummy: "dummy", plain: "plain anchor" }, M = z.mass, k = Object.keys(M), out = { n: b.mine.length, more: [], stop: [], verdict: "", facts: k.slice(0, 3).map(i => [cap(N[i]), M[i].mean.toFixed(0), "g"]), say: k.map(i => "The " + N[i] + " weighs " + M[i].mean.toFixed(0) + " g.").join(" ") + (M.dart ? " The drawing says " + P.MODEL.dart_g + " g for the dart." : ""), row: [k.map(i => N[i] + " " + M[i].mean.toFixed(0) + " g").join(", "), "dart " + P.MODEL.dart_g + " g"] };
    if (M.dart && M.plough) { const d = Math.abs(M.dart.mean - M.plough.mean); if (d > 5) out.stop.push("Dart and plough differ by " + d.toFixed(0) + " g. 5 g at most, else T2 is not fair. Change the coins in the plough."); else out.more.push("Dart and plough differ by " + d.toFixed(0) + " g. That is good enough for T2."); }
    return out;
  },
  T7(A) {
    const o = A.R.T7;
    if (!o.length) return null;
    const line1 = z => { const w = ["texture" in z ? z.texture + " by the jar" : "", "water" in z ? z.water.toFixed(1) + " % water" : "", "density" in z ? z.density.toFixed(2) + " g/mL wet" : "", z.rod ? "rod " + z.rod.mean.toFixed(0) + " mm deep" : "", z.thumb && !("texture" in z) ? say(col(test("T7"), "thumb"), z.thumb) : ""].filter(Boolean); return "Soil " + z.soil_no + ", " + SOIL_SHORT[z.soil] + ": " + (w.length ? w.join(", ") : "nothing measured yet") + "."; };
    const z = o[o.length - 1];
    return { n: o.length, more: o.slice(0, -1).map(line1), stop: [], verdict: "", facts: [], say: line1(z), line1,
      each: o.map(q => ({ name: soilName({ no: q.soil_no, kind: q.soil }), part: "", j: { say: line1(q), more: [], stop: [], verdict: "", row: [line1(q).replace(/^[^:]+: |\.$/g, "").replace("nothing measured yet", "begun"), "none"] } })) };
  }
};
const spoiledIn = b => b.mine.filter(r => r.left_out === "yes");
/* every answer is worked out twice: without the spoiled tries, and as if nobody had spoiled one. Do they disagree, the answer is open */
let ENDS = { key: "", without: {}, with: {} };
function endsNow(A) { const k = checkCode(data.rows); if (ENDS.key !== k) ENDS = { key: k, without: conclude(A.R), with: conclude(analyseRows(allCounted(data.rows)).R) }; return ENDS; }
function judge(id, part, A, ctx, b) {
  b = b || board(id, part, ctx); const j = JUDGE[id](A, ctx, b, part), s = spoiledIn(b); if (!j || !s.length) return j;
  const E = endsNow(A), start = (id === "S1" ? ["S1", ctx.material] : id === "S2" ? ["S2"] : id === "T1" ? part === "dart" ? ["T1|dart", ctx.soil_kind] : ["T1|hand", num(ctx.soil_no), ctx.soil_kind] : id === "S6" || id === "S8" ? [id] : id === "S7" || id === "S9" ? [id, ctx.material] : [id, num(ctx.soil_no), ctx.soil_kind].concat(id === "S3" ? [ctx.rover_kg || "5"] : [])).join("|") + "|", none = v => !v || v === "few";
  const turned = Object.keys(E.without).filter(k => k.indexOf(start) === 0 && !none(E.without[k]) && !none(E.with[k]) && E.without[k] !== E.with[k]), late = s.filter(r => r.spoiled_when !== "before").length, W = v => id === "S9" && { weak: "a weak yes", no: "no" }[v] || END_WORDS[v] || v;
  const piece = k => id === "S1" ? cap(k.split("|")[2]) + (k.split("|")[3] === "screw" ? " with a screw" : "") + ": " : id === "T1" || id === "T2" ? k.split("|").pop() + ": " : "";
  const judged = Object.keys(E.without).some(k => k.indexOf(start) === 0);
  j.both = "Spoiled: " + s.length + ", " + (!late ? "before there was a number" : late === s.length ? "after the number was seen" : late + " of them after the number was seen") + ". " + (turned.length ? "With them the answer is another one: " + turned.map(k => piece(k) + "without them \"" + W(E.without[k]) + "\", with them \"" + W(E.with[k]) + "\"").join("; ") + "." : judged ? "With them the answer stays the same." : "They are in the list below.");
  if (turned.length) { j.open = true; if (j.big) j.big = "Open. The answer hangs on the spoiled tries."; else j.say = "Open: the answer hangs on the spoiled tries. " + j.say; j.verdict = ""; j.row = [j.row[0] + ". OPEN, hangs on the spoiled tries", j.row[1]]; if (j.versus) j.versus = "Open. " + j.versus; }
  return j;
}
/* did the newest try end with something that has to be looked at before anybody goes on? */
function halted(id, part, b) {
  const good = b.mine.filter(r => r.left_out !== "yes"), r = good[good.length - 1];
  if (!r || (data.ticks[id + part + " stop"] || []).some(k => k.row === r.row_id)) return null;
  const m = num(r.distance_cm) / 100, l = r.springs === "1" ? (r.line === "yes" ? [1.1, 2.3] : [1.3, 2.6]) : [0, 99];
  const why = id === "T4" ? (r.damage === "yes" ? "Something cracked or came loose. Photo first." : m < l[0] || m > l[1] ? "The shot landed under " + l[0] + " m or over " + l[1] + " m. Find out why before the next one." : "")
    : id === "T5" ? (r.springs === "1" && speedOf(r) > 6 ? "Over 6 m a second with one spring. Work out why before the next shot." : "") : id === "T2" ? (r.stopped_by === "broke" ? "Something broke or slipped. Photo first." : "")
    : id === "T6" && part === "pull" ? (num(r.scale_kg) > 4 ? "Over 4 kg on the scale. Never more than 4." : num(r.shown_n) > 0 && num(r.scale_kg) * G > 2 * num(r.shown_n) ? "The scale showed twice what the screen says. Look at the launcher first." : "")
    : id === "T1" && part === "hand" && r.soil_kind === "bed_dug" ? (() => { const h = good.filter(q => like(q.push_g, 300) && like(q.lean_deg, 45)); return h.length >= 5 && h[h.length - 1] === r && h.slice(-5).every(q => q.went_in === "no") ? "5 misses in a row at 300 g in a dug bed. Keep the film. The tip of the drill has to change." : ""; })() : "";
  return why ? { why, r } : null;
}

/* ================================================================ screens */
const PARENT = { test: "home", sheet: "home", copy: "home", words: "test", paper: "test", soil: "test", setup: "test", halt: "test", photo: "sheet", gate: "test", try: "test", row: "test", spoil: "row" };
function go(s, more, silent) {
  at = Object.assign({ s }, more || {});
  if (!FRAMED && !silent && s !== "home") try { history.pushState({ k: 1 }, ""); } catch (e) { /* no history here */ }
  render();
}
function up() {
  stopWatch();
  const to = at.from || PARENT[at.s] || "home";
  at = to === "home" ? { s: "home" } : { s: to, id: at.id, part: at.part, row: at.row };
  render();
}
window.addEventListener("popstate", () => { if (at.s === "home") return; if (at.s === "try" && stepBack()) { try { history.pushState({ k: 1 }, ""); } catch (e) { /* nothing */ } return; } up(); if (at.s !== "home") try { history.pushState({ k: 1 }, ""); } catch (e) { /* nothing */ } });
function render(keep) {
  stopWatch();
  document.body.classList.toggle("practice", practice());
  $app.textContent = ""; $act.textContent = ""; $bar.textContent = "";
  const y = window.scrollY;
  SCREENS[at.s](); strip(); screenNo++; stayAwake();
  if (at.s === "try" && data.draft && !data.draft.cards && data.draft.i < flowOf(data.draft).length && !(flowOf(data.draft)[data.draft.i].num === "guess")) $app.append(btn("This try is spoiled", () => { at = { s: "spoil", id: at.id, part: at.part, half: true, from: "try" }; render(); }, { "class": "link", id: "spoilnow" }));
  if (at.s === "try" && data.draft && data.draft.i > 0 && $act.querySelector("#go,#save")) $act.firstChild.prepend(btn("", () => $("back").click(), { "class": "side", id: "back2", "aria-label": "Back" }, icon("back")));      /* for the thumb */
  if (!keep) window.scrollTo(0, 0); else window.scrollTo(0, y);
  const h = $app.querySelector("h1"), f = $app.querySelector("[data-focus]");
  if (f) f.focus({ preventScroll: true }); else if (h && !keep && at.s !== "home") { h.tabIndex = -1; h.focus({ preventScroll: true }); }
  just = null;
}
const put = (...kids) => kids.flat(3).forEach(k => { if (k) $app.appendChild(k); });
function bar(title, o) {
  $bar.appendChild(el("div", { "class": "in" }, o && o.top ? null : btn("", o && o.back || up, { id: "back", "aria-label": "Back" }, icon("back")), el("div", { "class": "t", text: title }), o && o.right));
}
function act(...kids) { $act.appendChild(el("div", { "class": "in" }, kids.flat().filter(Boolean))); }
const mainBtn = (text, f, more) => btn(text, f, Object.assign({ "class": "main", id: "go" }, more));
function nav(here) {
  act(el("nav", { id: "nav", "aria-label": "Pages" }, [["home", "Tests"], ["sheet", "Results"], ["copy", "Copy"]].map(([s, w]) => btn(w, () => go(s), { id: "nav_" + s, "aria-current": here === s ? "page" : null }))));
}
const stops = (list, look) => list.map(s => el("p", { "class": "stop" + (look ? " look" : ""), role: "alert", text: s }));
const kilos = c => c.kilos || (c.test && c.test.kilos) ? el("p", { "class": "kilos", id: "kilos" }, el("b", { text: c.kilos || c.test.kilos })) : null;      /* always the first line of a test */
const safe = list => list && list.length ? el("ul", { "class": "safe", "aria-label": "Safety" }, list.map(s => el("li", { text: s }))) : null;
const more = (title, open, ...kids) => el("details", { open }, el("summary", { text: title }), el("div", { "class": "d" }, ...kids));
const tell = s => { $("live").textContent = ""; setTimeout(() => { $("live").textContent = s; }, 60); };

function notKept() {
  if (canStore || practice()) return null;
  return el("p", { "class": "stop look", id: "notkept", text: "THIS PLACE CANNOT KEEP YOUR NUMBERS. When you close the page, they are gone. Copy them before you close it" + (touched.size ? ": " + plural(touched.size, "tries") + " not copied yet." : ".") });
}
/* on the screens of one try there is only room for one line */
function strip() { const s = $("strip"); if (s) s.remove(); if (!canStore && !practice() && !$("notkept")) $bar.append(el("p", { id: "strip", role: "alert", text: "NOT KEPT. Copy before you close." })); }
const FIRST = "Write every number on the paper form first. This page is only the second copy.";
/* a page inside another page (the Claude app, a chat): Safari and every browser on an iPhone throw its numbers away when the app is closed. Tried on 24 December with WebKitGTK: 0 of 1 left, opened directly 1 of 1 */
const WHERE = () => FRAMED ? "This place may forget all numbers as soon as the app or the browser is closed. Copy everything after every round." : "They live only in this browser on this phone. A private window forgets them when you close it, and some phones empty the browser after a week without a visit. The Claude app and the browser do not know each other's numbers: always open the page in the same place.";
/* everything as text, in sight: the text stays on the screen, so that it can also be marked by hand */
function copyBlock() {
  if (practice() || !touched.size) return null;
  const told = el("p", { id: "alltold", role: "status", style: "font-weight:700" }), b = btn("Copy everything as text: " + plural(touched.size, "tries") + " not copied yet", () => {
    let a = $("alltext"); if (!a) { a = el("textarea", { id: "alltext", readonly: true, "aria-label": "Everything as text", style: "height:140px" }); told.after(a); } a.value = allText();
    copyText(a, ok => { if (ok) touched.clear(); told.textContent = ok ? "Copied. Paste it into a chat or a mail to yourself, now." : "Copying is not allowed here. Press long on the text below and choose Copy."; if (ok) b.textContent = "Copy everything as text once more"; });
  }, { id: "copyall", style: "text-align:center;font-weight:700" });
  return el("div", { "class": "grp" }, b, told);
}
const SCREENS = {
  home() {
    bar("Garden tests", { top: true });
    const n = total(), A = ana(), T2 = board2(), done2 = T2.reduce((a, s) => a + s.b.done, 0), goal2 = T2.reduce((a, s) => a + s.b.goal, 0);
    put(el("p", { id: "paperfirst", style: "font-weight:700", text: FIRST }), notKept());
    if (canStore && !practice() && n) put(el("p", { "class": "look", id: "tonight", text: (touched.size ? plural(touched.size, "tries") + " not copied yet. " : "All copied. ") + WHERE() + (FRAMED ? "" : " Copy them tonight.") }));
    if (/^http/.test(location.protocol) && !FRAMED) put(el("p", { "class": "sm", id: "nonet", text: "No net in the garden? Open this page at home and leave it open. Loading it again needs the net." }));
    if (n && !practice()) { const told = el("p", { id: "outtold", role: "status", style: "font-weight:700" }); put(btn(OUT[howOut()], () => allOut(told), { id: "allout", style: "text-align:center;font-weight:700" }), told); }
    put(el("h1", { text: n ? plural(n, "tries") + " measured." : practice() ? "Practice as much as you like." : "Nothing is measured yet. Your number is what is missing." }));
    { const all = Object.keys(TESTS).flatMap(k => rows(k).map(r => [r.entered || "", k, r])), z = all.sort((a, b) => a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0).pop(); if (z && z[0] && z[1] !== "T7" && !practice()) put(el("p", { "class": "sm", id: "lastsaved", text: "Last one saved: " + TESTS[z[1]].name + ", " + titleOf(z[1], z[2].part || "", z[2]) + ", " + z[0].slice(11) + "." })); }
    if (!n && !practice()) put(el("p", { "class": "sm", id: "gone", text: "Did you have numbers here before? Then this browser has forgotten them, or you opened another place: the Claude app and the browser do not know each other's numbers. Nothing is lost if you copied them or have the paper." }), btn("Bring my numbers back", () => { at = { s: "copy", bring: true }; render(); const e = $("readin"); if (e) e.scrollIntoView(); }, { id: "bring", style: "text-align:center;font-weight:700" }));
    const d = data.draft;
    if (d && TESTS[d.id]) put(btn("Go on with your " + one(cfg(d.id, d.part).unit) + ": " + TESTS[d.id].name, () => go("try", { id: d.id, part: d.part }), { "class": "main", id: "resume", style: "flex:none" }));
    else if (!n && !practice()) put(el("p", { text: "The sums say what should happen. Nobody has pulled yet. A stick, a luggage scale and half an hour are enough for the first result." }), btn("Begin with the stick test", () => open("T9"), { "class": "main", id: "first", style: "flex:none" }));
    Object.values(data.drafts).filter(x => (!d || x.did !== d.did) && TESTS[x.id]).forEach(x => put(btn("Another half " + one(cfg(x.id, x.part).unit) + ": " + TESTS[x.id].name, () => { data.draft = x; go("try", { id: x.id, part: x.part }); }, { "data-draft": x.did, style: "text-align:center;font-weight:700" })));
    HOME.forEach(([title, ids], h) => put(el("section", { "class": "grp" }, el("h2", { text: title }), ids.indexOf("T2") >= 0 ? el("div", { "class": "grp", style: "margin:4px 0 8px" }, el("p", { "class": "big", text: done2 >= goal2 ? "All " + goal2 + " pulls with dart and plough are done." : done2 ? done2 + " of " + goal2 + " pulls are done. Does the dart hold more than a plough of the same weight?" : goal2 + " pulls decide: does the dart hold more than a plough of the same weight?" }), T2.map(s => el("div", { "class": "rings hero" }, el("h3", { text: s.name }), [...rings("T2", "", s.b, { hero: true }).childNodes], s.b.goal && s.b.left <= 0 ? el("p", { text: { dart: "The dart holds more.", other: "The plough holds more.", none: "No clear difference." }[winnerOf(A, s.b.v)] || "Too few pulls to tell." }) : null))) : null,
      el("ul", { "class": "list" }, ids.map(id => el("li", {}, btn("", () => open(id), { id: "go_" + id }, el("b", { text: TESTS[id].name }), el("span", { "class": "n", text: progress(id) }), el("span", { "class": "s", text: homeLine(id, A) })))), h ? null : SOON.map(([w, s, a]) => el("li", { "class": "soon" }, el("b", { text: w }), el("span", { "class": "s", text: s }), a ? el("a", { "class": "door", href: a[location.protocol === "file:" ? 0 : 1], target: "_blank", rel: "noopener", text: "Open that page" }) : null))))));
    put(more("What this page does with your numbers", false,
      el("p", { text: "The predictions were worked out and written down before the first pull. Nobody can change them here." }),
      el("p", { text: "Every try stays. A spoiled one gets a reason and is not counted, but it stays in the list. A typing mistake can be put right, and the old number stays beside the new one." }),
      el("p", { text: "Nothing is sent anywhere. " + (canStore ? WHERE() + " " + FIRST : "This page cannot keep them, so copy them.") }),
      practice() ? null : btn("Practice first, with invented numbers", startPractice, { id: "practice", style: "text-align:center;font-weight:700" })));
    nav("home");
  },
  test() {
    const { id } = at, T = TESTS[id], part = at.part = T.parts ? at.part || partOf(id) : "", c = cfg(id, part), t = test(id), A = ana();
    bar(T.name);
    put(kilos(c));
    if (T.parts) { data.part[id] = part; put(el("div", { "class": "row", role: "group", "aria-label": "Part of the test" }, t.parts.map(([k]) => btn(T.parts[k].name, () => { at = { s: "test", id, part: k }; render(); }, { id: "part_" + k, "class": k === part ? "on" : null, "aria-pressed": k === part ? "true" : "false", style: "flex:1 1 28%;min-width:0;padding:6px;line-height:1.2" })))); }
    if (id === "T7") return soilSheets(A);
    const list = contexts(id, part), keys = contextKeys(id, part);
    if (list.length && !keys.every(k => same(id)[k])) Object.assign(same(id), list[0]);                    /* numbers read in from elsewhere: show the ones that are there */
    const ctx = context(id, part), known = !keys.length || keys.every(k => ctx[k]), b = board(id, part), j = known && b.mine.length ? judge(id, part, A, ctx, b) : null, next = known && (b.mine.length || !c.mix) ? nextLine(id, part, b) : null;
    if (list.length === 1 && keys.length && b.mine.length) put(el("p", { "class": "sm", id: "where", text: contextName(id, list[0]) }));
    if (list.length > 1) put(el("div", { "class": "row", role: "group", "aria-label": "Which one" }, list.map(v => { const on = keys.every(k => like(v[k], ctx[k])); return btn(contextName(id, v), () => { Object.assign(same(id), v); save(); render(); }, { "class": on ? "on" : null, "aria-pressed": on ? "true" : "false", style: "font-size:16px;line-height:1.2;flex:1 1 40%" }); })));
    put(notKept());
    if (j) {
      const wasJust = just && b.mine.filter(r => r.row_id === just)[0];
      put(el("div", { "class": "grp", id: "result" }, wasJust ? el("p", { "class": "sm", id: "saved" }, "Saved. ", el("b", { text: titleOf(id, part, wasJust) })) : null, j.big ? el("h1", { "class": "big", id: "verdict", text: j.big }) : null, el(j.big ? "p" : "h1", { "class": j.big ? null : "big", id: "say", text: j.say }), j.both ? el("p", { id: "both", text: j.both }) : null));
      put(copyBlock());
      put(stops(j.stop, !halted(id, part, b)));
      const few = b.lines.length < 3; if (few) put(rings(id, part, b, { next }));
      if (j.draw) put(j.draw());
      if (j.versus) put(el("p", { "class": "big", id: "versus", text: j.versus }));
      if (!few) put(rings(id, part, b, { next }));
      if (j.facts.filter(Boolean).length) put(facts(j.facts));
      if (j.miss) put(btn("Type in number 1 from the film", () => openMissing(b.mine.filter(r => r.left_out !== "yes" && kindOf("T2", r) === "half")[0]), { id: "missing", style: "text-align:center;font-weight:700" }));
      j.more.forEach(s => put(el("p", { text: s })));
      if (id === "S9") put(el("p", { id: "left" }, el("b", { text: b.left > 0 ? "8 bitten in a line: enough. 3 not bitten: the line is over." : "Enough. You can stop." }), b.left > 0 ? " The page tells you when. Every try counts that is not spoiled." : " One more try could not change the answer. Now press Copy on the first page, so that the numbers are safe."));
      else if (b.left > 0) put(el("p", { id: "left" }, el("b", { text: (b.left === 1 ? "1 more " : b.left + " more ") + (b.left === 1 ? one(c.unit) : c.unit) + " to go." }), " All of them count, also the bad ones. Do not stop early because it looks good."));
      else put(el("p", { id: "left" }, el("b", { text: "All " + b.goal + " " + c.unit + " are done." }), " Do not add more until it looks nicer. A new round on a new day is a new test."));
    } else {
      put(el("div", { "class": "grp" }, el("h1", { text: T.q }), el("p", { text: (c.now || T.now) + (T.time ? " About " + T.time.replace(/^about /, "") + "." : "") })));
      const w = id === "T2" || id === "T9" ? el("p", { text: "First you type your own guess. Then you see ours." }) : null;
      if (known && b.mine.length) put(el("p", { text: "Not enough yet for a result." }));
      put(rings(id, part, b, { next }), w);
    }
    if (TROUBLE_AT[id]) put(more("When something goes wrong", false, el("ul", { "class": "do", id: "trouble", style: "font-size:18px" }, TROUBLE_AT[id].map(k => { const m = /^\*\*(.+?)\*\* ?(.*)$/.exec(TROUBLE[k]); return el("li", {}, el("b", { text: m[1] }), " " + m[2]); }))));
    if (practice() && (id === "T9" || id === "T2") && known && b.left > 0) put(btn("Invent the rest, to see how it looks", () => { inventRest(id, part); render(); }, { id: "invent", style: "text-align:center;font-weight:700" }));
    if (id === "S2" && part === "repeat" && !b.lines.length) { put(el("p", { "class": "big", id: "nodoor", text: "First the twelve tries. Their door says which ones to do again." })); return act(mainBtn("To the first tries", () => { data.part[id] = "first"; at = { s: "test", id, part: "first" }; render(); })); }
    if (id === "S9" && known && same(id)._more !== "yes" && b.left <= 0 && !b.lines.some(l => l.set.start === "coins30") && lineE(b.mine.filter(r => r.left_out !== "yes"))) put(btn("Line E too, if you have half an hour: does weight stop it from tipping over?", () => { same(id)._more = "yes"; save(); render(); }, { id: "line_e", style: "text-align:center;font-weight:700" }));
    if (id === "S1" && known && same(id)._more !== "yes" && b.lines.slice(0, 4).every(l => l.done.length >= 5) && b.lines.every(l => l.set.shape !== "small")) put(btn("I have a second hour: small scoop and flat scoop too", () => { same(id)._more = "yes"; save(); render(); }, { id: "second", style: "text-align:center;font-weight:700" }));
    if (b.mine.length) put(tries(id, part, b));
    put(el("div", {}, more("How it is done", !b.mine.length, SKETCH[id] ? drawing(SKETCH[id]) : null, el("ol", { "class": "steps" }, c.steps.map(s => el("li", { text: s }))), safe(c.safe)),
      known && (c.setup || T.setup) && b.mine.length ? more("Your settings", false, el("p", { text: settingsText(id, part, ctx) }), btn("Change the settings", () => go("setup", { id, part }), { id: "chset" })) : null,
      more("Whole sheet, paper, other settings", false, SHEET[id] ? btn("Read the whole sheet", () => go("words", { id, part }), { id: "whole" }) : el("p", { text: "The paper sheet: " + t.sheet.split("/").pop() }), btn("Type in from paper, or with other settings", () => { form = null; go("paper", { id, part }); }, { id: "paper" }), c.soil ? btn("Another soil", () => go("soil", { id, part }), { id: "othersoil" }) : null, (id === "T4" || id === "T5") && b.mine.length ? btn("Other springs, rope or dummy", () => go("setup", { id, part }), {}) : null)));
    if (known && halted(id, part, b)) return act(mainBtn("Stop first. What now?", () => go("halt", { id, part })));
    const half = data.draft && data.draft.id === id && data.draft.part === part ? data.draft : null;
    if (half) { put(btn("Throw the half " + one(c.unit) + " away", () => { closeDraft(); save(); render(); }, { id: "throwaway", "class": "link" })); return act(mainBtn("Go on with your half " + one(c.unit), () => go("try", { id, part }), { id: "go" })); }
    const label = !known || !b.mine.length ? "Start" : b.left > 0 ? "Next: " + nextName(id, part, b, next) : null;
    if (label) act(mainBtn(label, () => begin(id, part))); else act(mainBtn("Back to all tests", () => { at = { s: "home" }; render(); }));
  },
  soil() {
    const { id, part } = at, list = allSoils(), pickSoil = s => { Object.assign(same(id), { soil_no: s.no, soil_kind: s.kind, place: s.place || same(id).place || "" }); save(); if (id === "T7") newSheet(s); else begin(id, part); };
    bar(TESTS[id].name);
    put(el("h1", { text: "Which soil are you standing on?" }));
    if (list.length && !at.fresh) put(el("div", { "class": "pick" }, list.map(s => btn("", () => pickSoil(s), { "data-soil": s.no }, el("div", { text: soilName(s) }), s.place ? el("div", { style: "font-weight:400;font-size:16px", text: s.place }) : null))), btn("A new soil", () => { at.fresh = true; render(); }, { id: "newsoil", style: "text-align:center;font-weight:700" }));
    else {
      const c = col(test("T9"), "soil_kind"), no = String(1 + list.reduce((a, s) => Math.max(a, +s.no), 0)), place = el("input", { id: "place", type: "text", autocomplete: "off", maxlength: 60 });
      put(el("p", { text: "This will be soil " + no + ". Every new ground gets its own number." }),
        el("div", { "class": "f" }, el("label", { "for": "place" }, "Where? ", el("span", { "class": "opt", text: "if you like" })), el("p", { "class": "help", text: "For example: back garden, bed by the fence. No street, no names." }), el("div", { "class": "in" }, place)),
        el("div", { "class": "pick" }, c.choices.map(([k, w]) => btn("", () => { const s = { no, kind: k, place: place.value.trim() }; data.soils.push(s); pickSoil(s); }, { "data-kind": k }, el("div", { text: cap(w.split(":")[0]) }), w.split(":")[1] ? el("div", { style: "font-weight:400;font-size:16px", text: w.split(":")[1].trim() }) : null))));
    }
  },
  setup() {
    const { id, part } = at, c = cfg(id, part), t = test(id), T = TESTS[id], s = same(id), v = context(id, part), res = at.res;
    bar(c.name || T.name);
    put(el("h1", { text: "The same for every try" }), c.setupHelp || T.setupHelp ? el("p", { text: c.setupHelp || T.setupHelp }) : null);
    const draft = Object.assign({}, v, at.v || takeHalf());
    at.v = draft;
    (c.setup || []).forEach(n => {
      if (id === "T2" && n === "limit_kg") return put(el("div", { "class": "f", id: "box_limit_kg" }, el("div", { "class": "lab", text: "The limit, for every anchor. Tap it." }), el("div", { "class": "pick" }, [["4", "4 kg, never more. The strong black dart too"]].map(([k, w]) => btn(w, () => { draft.limit_kg = k; draft._limit = true; render(true); }, { "class": like(draft.limit_kg, k) && (draft._limit || data.ready[id]) ? "on" : null, "aria-pressed": like(draft.limit_kg, k) && (draft._limit || data.ready[id]) ? "true" : "false" })))));
      put(field(t, part, Object.assign({}, col(t, n), n === "distance_cm" ? { scope: "same" } : {}), draft, res, () => { at.res = null; }));
    });
    act(mainBtn("Yes, that is right", () => {
      const r = check(t, part, draft), bad = {}, odd = {};
      (c.setup || []).forEach(n => { if (r.stop[n]) bad[n] = r.stop[n]; if (r.odd[n]) odd[n] = r.odd[n]; });
      if (id === "S3" && !draft.rover_kg) { bad.rover_kg = "Please choose. Push and mark hang on it."; delete odd.rover_kg; }
      if (id === "T2" && !draft._limit && !data.ready[id]) bad.limit_kg = "x";
      if (Object.keys(bad).length || (Object.keys(odd).length && !at.res)) { at.res = { stop: bad, odd }; render(); const f = $app.querySelector(".bad") || $("box_limit_kg"); if (f) f.scrollIntoView({ block: "center" }); tell(bad.limit_kg === "x" ? "Tap the limit first." : "Look at the marked fields."); return; }
      (c.setup || []).forEach(n => { const k = col(t, n); s[n] = (k.type === "number" || k.type === "whole") && draft[n] ? String(num(draft[n])) : draft[n] || ""; });
      data.ready[id + part] = now(); dropHalf(halfKey()); save(); begin(id, part);
    }));
  },
  halt() {
    const { id, part } = at, b = board(id, part), h = halted(id, part, b); if (!h) { at = { s: "test", id, part }; return render(); }
    const note = w => { (data.ticks[id + part + " stop"] = data.ticks[id + part + " stop"] || []).push({ when: now(), row: h.r.row_id, ticks: [h.why, w] }); save(); };
    bar(TESTS[id].name);
    put(el("h1", { text: "Stop first" }), stops([h.why]), el("p", { text: "After a repair the count starts again, because the thing you test is not the same any more. The tries so far stay in the list." }),
      el("div", { "class": "pick low" }, btn("Repaired. Start a new count", () => { const w = "Before the repair on " + nice(today()) + ". The count started again"; b.mine.filter(r => r.left_out !== "yes" && (id !== "T2" || r.anchor === h.r.anchor)).forEach(r => { log(r, "left_out", "yes"); r.why_left_out = w; r.spoiled_when = "after"; }); note("Repaired, new count."); at = { s: "test", id, part }; render(); }, { id: "newcount" }),
        btn("Nothing had to be repaired. Go on", () => { note("Nothing had to be repaired."); begin(id, part); }, { id: "goon" }), btn("Stop for today", () => { at = { s: "home" }; render(); }, { id: "enough" })));
  },
  gate() {
    const { id, part } = at, g = cfg(id, part).gate, got = at.got || (at.got = g.ticks.map(() => false));
    bar(TESTS[id].name);
    put(el("h1", { text: g.title }), g.why ? el("p", { text: g.why }) : null, el("div", { "class": "ticks" }, g.ticks.map((w, i) => { const box = el("input", { type: "checkbox" }); box.checked = got[i]; box.addEventListener("change", () => { got[i] = box.checked; const m = $("go"), ok = got.every(Boolean); m.setAttribute("aria-disabled", ok ? "false" : "true"); m.textContent = ok ? "All true, go on" : "Tick what is true"; }); return el("label", {}, box, el("span", { text: w })); })), g.no ? el("p", { text: g.no }) : null);
    act(mainBtn("Tick what is true", () => { if (!got.every(Boolean)) { tell("Not all of them are true yet."); return; } (data.ticks[id + part] = data.ticks[id + part] || []).push({ when: now(), ticks: g.ticks }); save(); begin(id, part); }, { "aria-disabled": "true" }));
  },
  try: tryScreen,
  row() {
    const { id } = at, t = test(id), r = rows(id).filter(q => q.row_id === at.row)[0], part = r.part || "";
    bar(TESTS[id].name);
    const cells = cols(t, part).filter(c => ["left_out", "odd_ok", "row_id", "changed", "entered", "asked", "spoiled_when"].indexOf(c.name) < 0 && r[c.name]);
    put(el("h1", { text: titleOf(id, part, r) }), r.left_out === "yes" ? el("p", { "class": "stop look", text: "Spoiled, not counted: " + (r.why_left_out || "no reason given") + (r.spoiled_when === "before" ? ". Marked before there was a number" : ". Marked after the number was seen") + "." }) : null,
      el("div", { "class": "sheet" }, el("table", {}, cells.map(c => el("tr", {}, el("th", { scope: "row", style: "width:52%;font-weight:400", text: c.label.split(":")[0].split("(")[0] }), el("td", {}, el("b", { text: say(c, r[c.name]) + (c.unit ? " " + c.unit : "") })))))),
      el("p", { "class": "sm", text: (r.entered ? "Typed in " + nice(r.entered) + " at " + r.entered.slice(11) + "." : "Typed in with the older page.") + (r.asked ? " The page had asked for: " + r.asked + "." : "") }));
    if (r.changed) put(el("div", {}, el("b", { text: "Put right later" }), el("ul", { style: "padding-left:22px" }, changes(id, r).map(s => el("li", { text: s })))));
    put(btn("Put a typing mistake right, or add film or note", () => { form = null; go("paper", { id, part, row: r.row_id, from: "row" }); }, { id: "fix" }), r.left_out === "yes" && r.spoiled_when === "before" ? null : r.left_out === "yes" ? btn("It was not spoiled after all", () => { log(r, "left_out", "no"); r.why_left_out = ""; r.spoiled_when = ""; keep(r); render(); }, { id: "unspoil" }) : btn("This one was spoiled", () => go("spoil", { id, part, row: r.row_id }), { id: "spoil" }), el("p", { "class": "sm", text: "There is no way to delete a try. That is on purpose: a list without gaps is what makes it believable." }));
    act(mainBtn("Back", up));
  },
  spoil() {
    const { id, part } = at, half = at.half ? data.draft : null; if (at.half && !half) { at = { s: "test", id, part }; return render(); }
    const r = half ? null : rows(id).filter(q => q.row_id === at.row)[0], own = el("input", { id: "why", type: "text", autocomplete: "off", maxlength: 120 });
    const done = why => { if (half) { const q = finished(half); Object.assign(q, { left_out: "yes", why_left_out: why, spoiled_when: resultSeen(half) ? "after" : "before" }); commit(half, q); } else { log(r, "left_out", "yes"); r.why_left_out = why; r.spoiled_when = "after"; keep(r); } at = { s: "test", id, part }; render(); tell("Marked as spoiled. It stays in the list."); };
    bar(TESTS[id].name);
    put(el("h1", { text: "What went wrong with the test?" }), el("p", {}, el("b", { text: "Only for a mistake in the test itself, never because the number looks bad." }), " The try stays in the list with its reason, and you do one more in its place. The page keeps if the number was seen already, and shows the result with and without the spoiled tries."),
      el("div", { "class": "pick" }, (cfg(id, part).spoils || []).concat(id === "S2" || id === "S9" ? SPOILS.slice(1) : SPOILS).map(w => btn(w, () => done(w), {}))),
      el("div", { "class": "f" }, el("label", { "for": "why", text: "Something else" }), el("div", { "class": "in" }, own), btn("Mark it with this reason", () => { if (own.value.trim().length > 2) done(own.value.trim()); else { own.focus(); tell("Write the reason first."); } }, { id: "whygo", style: "text-align:center;font-weight:700" })));
  },
  paper: paperScreen,
  words() { bar(TESTS[at.id].name); if (at.id === "T2") put(el("p", { "class": "sm", text: "This is the paper sheet. With this page you need no coin: it draws the order." })); put(wordsOf(SHEET[at.id], at.id)); act(mainBtn("Back", up)); },
  sheet: sheetScreen, photo: photoScreen,
  copy: copyScreen
};
function winnerOf(A, v) { const c = A.R.T2.compare.filter(z => like(z.soil_no, v.soil_no) && z.soil === v.soil_kind && z.other === "plough" && z.rope === "low rope")[0]; return c && c.numbers[c.d.number === 1 && c.p.number === 1 ? 0 : 1].winner; }
function board2() {                                                    /* the 40 rings: two soils, more if there are more */
  const list = contexts("T2", "").map(v => ({ name: contextName("T2", v), b: board("T2", "", v) }));
  while (list.length < 2) list.push({ name: list.length ? "Second soil" : "First soil", b: board("T2", "", { soil_no: "none" + list.length, soil_kind: "none" }) });
  return list;
}
function progress(id) {
  const T = TESTS[id];
  if (id === "T7") return rows(id).length ? plural(rows(id).length, "sheets") : "";
  let d = 0, g = 0;
  (T.parts ? Object.keys(T.parts) : [""]).filter(p => !(id === "S2" && p === "repeat" && !rows(id).some(r => r.part === "repeat"))).forEach(p => { const l = contexts(id, p); (l.length ? l.map(v => board(id, p, v)) : [board(id, p)]).forEach(b => { d += b.done; g += b.goal; }); });
  if (id === "T2") g = Math.max(g, 40);
  return d ? d + " of " + g : "";
}
function homeLine(id, A) {
  const T = TESTS[id], parts = T.parts ? Object.keys(T.parts) : [""], part = partOf(id), n = rows(id).length;
  if (!n) return T.now || T.parts[parts[0]].now;
  if (id === "T7") return JUDGE.T7(A) ? JUDGE.T7(A).say : "";
  const p = rows(id).some(r => (r.part || "") === part) ? part : parts.filter(k => rows(id).some(r => (r.part || "") === k))[0] || "", own = context(id, p), last = board(id, p).mine.length ? null : contexts(id, p)[0], ctx = Object.assign(own, last), j = judge(id, p, A, ctx, board(id, p, ctx));
  return j ? (contextKeys(id, p)[0] === "soil_no" ? soilName({ no: ctx.soil_no, kind: ctx.soil_kind }) + ". " : "") + j.say : T.q;
}
function open(id) { const T = TESTS[id]; at = { s: "home" }; go("test", { id, part: T.parts ? partOf(id) : "" }); }
const nextName = (id, part, b, l) => id === "S8" ? "pair " + l.round + ", " + l.label.toLowerCase() : id === "S7" ? "round " + l.round + ", " + l.label.toLowerCase() : id === "S9" ? l.label + ", try " + nextNr(test(id), "", Object.assign({}, b.v, l.set)) : id === "S3" ? l.label.toLowerCase() + ", screw " + nextNr(test(id), "", Object.assign({}, b.v, l.set)) : id === "T2" ? "spot " + spotNr(b) + ", " + l.label.toLowerCase() : id === "T9" ? "pull " + nextNr(test(id), "", b.v) : id === "T3" ? POS[l.set.start] : b.lines.length === 1 ? one(cfg(id, part).unit) + " " + nextNr(test(id), part, b.v) : l.label;
function titleOf(id, part, r) {
  const c = cfg(id, part), l = (c.rows || []).filter(q => fitsRow(id, part, q[1], r))[0], main = id === "T2" ? (r.anchor === "dart" ? "Dart " : r.anchor === "plough" ? "Plough " : r.anchor === "scoop" ? "Scoop " : "Plain anchor ") + r.nr + (r.leg === "off" ? ", leg off" : "") + (lowRope(id, r) ? "" : ", steep rope") : id === "T9" ? "Pull " + r.nr : id === "T4" ? "Shot " + r.nr : id === "T5" ? "Film " + r.nr : id === "S1" && !l ? cap(say(col(test(id), "shape"), r.shape)) + " " + r.nr : r.nr + ". " + (l ? l[0].replace(/^\d (?=on|lean)/, "") : one(c.unit));
  return main + valueOf(id, part, r);
}
function valueOf(id, part, r) {
  if (r.left_out === "yes" && r.spoiled_when === "before") return ": no number";
  const v = { T0: { scale: r.true_kg + " kg shows " + r.shown_kg, phone: r.frames + " pictures", mass: r.mass_g + " g" }[part], T1: (r.went_in === "yes" ? "yes" : "no") + (r.seconds ? ", " + r.seconds + " s" : ""), T2: NO_PULL.includes(r.stopped_by) ? "no pull" : (r.peak5_kg ? (like(r.peak5_kg, r.peak_kg) ? "" : r.peak5_kg + " and ") : num(r.slide_mm) !== null && num(r.slide_mm) <= 50 ? "" : "? and ") + r.peak_kg + " kg", T3: (r.upright === "yes" ? "up" : "not up") + (r.upright_s ? ", " + r.upright_s + " s" : ""), T4: num(r.distance_cm) / 100 + " m", T5: (() => { const z = LAST && (LAST.R.T0.phone || {})[num(r.fps)]; return (speedOf(z ? Object.assign({}, r, { fps: String(z.use) }) : r) || 0).toFixed(2) + " m/s"; })(), T6: { lift: r.lifted === "yes" ? "lifted" : "slipped", speed: r.seconds + " s", pull: r.amps + " A, " + r.scale_kg + " kg" }[part], T8: r.way, T9: r.peak_kg + " kg", S4: r.peak_kg + " kg, moved " + r.cart_cm + " cm", S5: r.depth_cm + " cm, " + r.peak_kg + " kg" + (r.ended === "limit" ? " or more" : ""), S6: r.nose === "yes" ? "nose first" : "not", S7: r.cup_g + " g", S8: r.way_cm + " cm", S9: { yes: "bitten", upside: "upside down", slid: "slid" }[r.bite], S1: r.cup_g + " g" + (r.how === "slid" ? ", slid" : ""), S2: deepest(r) + " mm, " + { yes: "yes", no: "no", between: "in between" }[biteOf(r)], S3: r.peak_kg + " kg" + (r.ended === "limit" ? " or more" : r.ended === "snapped" ? ", snapped" : "") }[id];
  return v ? ": " + v : "";
}
function tries(id, part, b) {
  const t = test(id);
  return el("section", { "class": "grp" }, el("h2", { text: "Every single one" }), el("p", { "class": "sm", text: "Tapped or typed it wrong? Tap the line." }), el("ul", { "class": "list tries", id: "list" }, b.mine.slice().reverse().map(r => {
    const out = r.left_out === "yes", s = [out ? "Spoiled: " + (r.why_left_out || "no reason") : "", ["T2", "T9"].includes(id) && r.stopped_by ? say(col(t, "stopped_by"), r.stopped_by) : "", id === "T2" && kindOf(id, r) === "half" && !out ? "number 1 still missing" : "", r.changed ? "put right later" : "", r.film ? "film " + r.film : "", r.note || ""].filter(Boolean).join(", ");
    return el("li", {}, btn("", () => go("row", { id, part, row: r.row_id }), { "class": out ? "out" : null, "data-row": r.row_id }, el("b", { text: titleOf(id, part, r) }), el("span", {}), el("span", { "class": "nr", text: (r.date && r.date !== today() ? nice(r.date) : (r.entered || "").slice(11)) }), s ? el("span", { "class": "s", style: "grid-column:1/-1", text: s }) : null));
  })));
}
function settingsText(id, part, v) { const t = test(id); return (cfg(id, part).setup || []).map(n => col(t, n)).filter(c => v[c.name]).map(c => c.label.split(":")[0].split(",")[0] + (/:/.test(c.label) && c.name !== "limit_kg" ? ", " + c.label.split(":")[1].trim() : "") + ": " + say(c, v[c.name]) + (c.unit ? " " + c.unit : "")).join(". ") + "."; }

/* ---- begin: soil, settings, the ticks of the day, then the try */
function begin(id, part) {
  const c = cfg(id, part), v = context(id, part), t = test(id);
  if (c.soil && !(v.soil_no && v.soil_kind)) return go("soil", { id, part });
  if (c.setup && (!data.ready[id + part] || c.setup.some(n => col(t, n).required && !v[n]))) return go("setup", { id, part });
  if (c.gate && !(data.ticks[id + part] || []).some(k => k.when.slice(0, 10) === today())) return go("gate", { id, part });
  if (data.draft && data.draft.id === id && data.draft.part === part && !data.draft.cards && contextKeys(id, part).every(k => like(data.draft.v[k], v[k]))) return go("try", { id, part });      /* a half try is finished first */
  const b = board(id, part), l = nextLine(id, part, b);
  if (halted(id, part, b)) return go("halt", { id, part });
  if (!l) { at = { s: "test", id, part }; return render(); }
  const d = { id, part, i: 0, set: Object.keys(l.set), v: Object.assign({}, v, l.set) };
  d.v._label = l.label;
  if (id === "T8") d.v.way = l.done.length === 1 ? "down" : "up";
  if (id === "T6" && part === "speed" && l.set._load === undefined) d.v._load = undefined;
  c.flow.forEach(s => { const n = s.num; if (typeof n === "string" && !(n in l.set)) d.v[n] = ""; });      /* every number is read anew */
  if (id === "S2") {                                                    /* dry or moist: asked once a day for each ground, the bed is dug on another day */
    const z = rows("S2").filter(r => r.ground === l.set.ground && r.date === today() && r.wet)[0]; d.v.wet = l.set.wet || (z ? z.wet : ""); d.v._wet = !!d.v.wet; if (d.v._wet && !l.set.wet) d.set.push("wet");
  }
  d.v.nr = nextNr(t, part, d.v);
  if (id === "S7" || id === "S8") d.v.round = String(l.round);
  if (id[0] === "S" || id === "T2" || id === "T9") { const g = l.all.filter(r => r.guess)[0]; if (g) { d.v.guess = g.guess; d.v._guessed = true; d.set.push("guess"); } }      /* one own guess for each kind of try, typed before its first one */
  d.asked = id === "S1" ? "pull " + spotNr(b) : id === "T2" || (id === "T1" && part === "dart") ? "spot " + spotNr(b) : id === "T6" && part !== "lift" ? (part === "speed" ? "load " + (l.set._load || "0") : "tow " + l.set._tow) : id === "T3" ? "line " + (b.lines.reduce((a, q) => a + q.done.length, 0) + 1) : "";
  d.i = -1; data.draft = d; step(1, true);
}
const flowOf = d => d.cards ? cardFlow(d) : cfg(d.id, d.part).flow;
function step(dir, first) {
  const d = data.draft, f = flowOf(d);
  let i = d.i + dir;
  while (i >= 0 && i < f.length && f[i].when && !f[i].when(d.v)) i += dir;
  if (i < 0) return false;
  d.i = i; d.far = Math.max(d.far || 0, i); d.warn = null; d.clock = null; save();
  if (first) go("try", { id: d.id, part: d.part }); else render();
  return true;
}
function stepBack() { stopWatch(); return data.draft && data.draft.i > 0 && step(-1); }

/* ---- the try: one question a screen */
let W = null;                                                          /* the running watch */
function stopWatch() { if (W) { clearInterval(W.t); if (W.lock) try { W.lock.release(); } catch (e) { /* gone */ } W = null; } }
function startClock(tick, t0) {
  stopWatch(); W = { t0: t0 || Date.now(), t: setInterval(() => { if (W) tick((Date.now() - W.t0) / 1000); }, 50) };
  try { navigator.wakeLock.request("screen").then(l => { if (W) W.lock = l; else l.release(); }).catch(() => {}); } catch (e) { /* the screen may go dark */ }
}
/* the moment of the press itself: a slow phone may be busy for a second before it gets to the button, and its clock on the screen may not have moved yet */
const pressed = e => Date.now() - (e && e.timeStamp > 0 ? Math.min(60000, Math.max(0, performance.now() - e.timeStamp)) : 0);
let sound = true, audio = null;
function beep(hz, ms) { if (!sound) return; try { audio = audio || new (window.AudioContext || window.webkitAudioContext)(); audio.resume(); const o = audio.createOscillator(), g = audio.createGain(), t = audio.currentTime; o.frequency.value = hz; g.gain.setValueAtTime(0.25, t); g.gain.exponentialRampToValueAtTime(0.001, t + ms / 1000); o.connect(g); g.connect(audio.destination); o.start(t); o.stop(t + ms / 1000); } catch (e) { /* silent */ } }
const buzz = p => { try { navigator.vibrate(p); } catch (e) { /* still */ } };
function tryScreen() {
  const d = data.draft;
  if (!d) { at = { s: "home" }; return render(); }
  const f = flowOf(d), v = d.v, t = test(d.id), c = cfg(d.id, d.part), live = f.map((s, i) => i).filter(i => !f[i].when || f[i].when(v)), S = f[d.i];
  const dots = el("div", { id: "steps", role: "img", "aria-label": "Step " + (live.indexOf(d.i) + 1 || live.length + 1) + " of " + (live.length + 1) }, live.length < 9 ? live.map(i => el("i", { "class": i < d.i ? "on" : null })).concat(el("i")) : null);
  bar(d.title ? d.title : d.cards ? "Soil " + v.soil_no : d.asked && /^spot/.test(d.asked) ? "Spot " + d.asked.slice(5) + (d.id === "T2" ? ", " + v.anchor : "") : S && !S.do && S.num !== "guess" && d.id[0] === "S" && v._label ? v._label.replace("Ordinary ground, ", "") : TESTS[d.id].name, { right: dots, back: () => { if (!stepBack()) { if (!d.far) closeDraft(); save(); up(); } } });
  if (!S) return checkScreen(d);
  if (S.do) return doScreen(d, S.do(v), S);
  if (S.gate) {
    put(el("h1", { text: S.q }), el("p", { text: S.help }), el("div", { "class": "pick low" }, S.options.map(([w, set], i) => btn(w, () => { delete v.stopped_by; Object.assign(v, set); step(1); }, { "data-opt": i }))));
    return;
  }
  if (S.pick) {
    const k = col(t, S.pick), only = S.only && S.only(v), words = S.words ? S.words(v) : {};
    put(el("h1", { text: (typeof S.q === "function" ? S.q(v) : S.q) || k.label }), S.help ? el("p", { text: S.help }) : null, el("div", { "class": "pick low" }, (only || k.choices.map(x => x[0])).map(x => btn(words[x] || cap(say(k, x)), () => { v[S.pick] = x; if (S.pick === "stopped_by" && x === "moved_120" && !v.slide_mm) v.slide_mm = "1200"; else if (S.pick === "stopped_by" && x !== "moved_120" && v.slide_mm === "1200") v.slide_mm = ""; step(1); }, { "class": v[S.pick] === x ? "on" : null, "data-v": x }))));
    if (S.skip) act(btn("Skip", () => { v[S.pick] = ""; step(1); }, { "class": "main", id: "skip" }));
    return;
  }
  numScreen(d, S);
}
function doScreen(d, o, S) {
  const v = d.v;
  put(o.spot ? el("p", { "class": "big", style: "margin-bottom:-12px", text: "Spot " + d.asked.slice(5) }) : null, el("h1", { text: o.title }), o.sketch ? [o.stop ? safe([o.stop]) : null, drawing(SKETCH[d.id])] : null, el("ul", { "class": "do" }, o.lines.map(s => el("li", { text: s }))), o.stop && !o.sketch ? safe([o.stop]) : null);
  if (o.watch) return watchBox(d, o.watch);
  if (o.pace) put(paceBox(d, o));
  act(mainBtn(o.done || "Done", () => { stopWatch(); if (o.go) o.go(); step(1); }));
}
/* the pace: how hard to pull right now, up to the limit, then how far after it moves */
function paceBox(d, o) {
  const v = d.v, rate = goSand(v) ? 0.1 : 0.5, lim = num(v.limit_kg) || 4, box = el("div", { "class": "grp" }), big = el("div", { "class": "watch", "aria-hidden": "true" }), words = el("p", { style: "font-weight:700" }), fill = el("i"), b2 = el("div", { "class": "row" });
  const idle = () => { box.textContent = ""; box.append(btn("Give me the pace, with ticks", () => run(), { id: "pace", style: "text-align:center;font-weight:700" }), el("p", { "class": "sm", text: "The number says how hard to pull right now: " + rate + " kg more each second. Is this phone filming? Then count in your head." })); };
  const show = (s, u) => { big.textContent = s; big.append(el("small", { text: u })); };
  const run = () => {
    let last = -9, sixty = 0;
    box.textContent = ""; box.append(big, el("div", { "class": "bar" }, fill), words, b2); b2.textContent = "";
    if (o.sixty) b2.append(btn("It moves", e => { sixty = (pressed(e) - W.t0) / 1000; b2.firstChild.remove(); }, { id: "moves" }));
    b2.append(btn("Again", () => { stopWatch(); idle(); }));
    show("3", ""); words.textContent = "Hold the scale ready.";
    startClock(s => {
      const k = Math.floor(s), tick = k !== last; last = k;
      if (s < 3) { if (tick) { show(String(3 - k), ""); beep(500, 70); } return; }
      if (sixty) { const m = s - sixty, cm = Math.min(120, 2 * m); show(cm.toFixed(0), "cm"); fill.style.width = cm / 1.2 + "%"; words.textContent = m < 60 ? "So far it should have come. Slowly on." : "120 cm. That is enough, stop."; if (tick) beep(m < 60 ? 660 : 330, 60); if (m > 61) clearInterval(W.t); return; }
      const kg = Math.min(lim, (s - 3) * rate);
      show(kg.toFixed(1), "kg"); fill.style.width = 100 * kg / lim + "%";
      if (kg >= lim) { words.textContent = "Stop. That is your limit of " + lim + " kg."; beep(330, 600); buzz([200, 100, 200]); clearInterval(W.t); } else { words.textContent = "Pull this hard now."; if (tick) beep(880, 50); }
    });
  };
  idle(); return box;
}
function watchBox(d, w) {
  const v = d.v, big = el("div", { "class": "watch", "aria-hidden": "true" }), words = el("p", { style: "font-weight:700" }), zero = () => { big.textContent = "0.0"; big.append(el("small", { text: "s" })); };
  let sec = 0;
  const box = el("div", { "class": "grp" }, big, words); zero(); put(box);
  const stage = (ends, first) => {
    $act.textContent = "";
    act(el("div", { "class": "pick", style: "flex:1" }, ends.map(([text, set, f, on], i) => btn(text, e => {
      if (d.clock) sec = Math.max(0, (pressed(e) - d.clock.t0) / 1000);
      const s = String(Math.round(10 * sec) / 10); Object.keys(set).forEach(k => { v[k] = set[k]; }); if (f) v[f] = s;
      if (w.late && first && sec > w.late && d.id === "T1" && v.went_in === "yes") v.went_in = "no";
      beep(660, 80); if (on === "on" && w.then) { d.clock.then = true; save(); words.textContent = "Upright after " + s + " s. Now let it drill in."; stage(w.then, false); } else { stopWatch(); if (first) (w.then || []).forEach(e => Object.keys(e[1]).concat(e[2] || []).forEach(k => { v[k] = ""; })); step(1); }
    }, { "data-end": i, style: "text-align:center" }))));
  };
  /* the clock counts from the time of the press, so it goes on while the screen is off, and also when the phone had thrown the page away */
  const run = (t0, then) => { d.clock = { t0, then: !!then }; save(); startClock(s => { sec = s; big.firstChild.textContent = s.toFixed(1); if (w.late && s > w.late && !v._late && !v.upright) { v._late = 1; words.textContent = w.lateText; beep(330, 400); buzz(300); } }, t0); if (then) { words.textContent = "Upright after " + v.upright_s + " s. Now let it drill in."; stage(w.then, false); } else { delete v._late; stage(w.ends, true); } };
  if (d.clock && Date.now() - d.clock.t0 < 216e5) run(d.clock.t0, d.clock.then); else act(mainBtn(w.start, e => run(pressed(e))));
  put(btn("No watch? Type it in", () => { stopWatch(); d.clock = null; typeWatch(d, w); }, { "class": "link", id: "nowatch" }));
}
function typeWatch(d, w) {                                             /* the same questions without the watch */
  const t = test(d.id), names = [...new Set(w.ends.concat(w.then || []).flatMap(e => Object.keys(e[1]).concat(e[2] || [])))];
  $app.textContent = ""; $act.textContent = "";
  put(el("h1", { text: "Without the watch" }), names.map(n => field(t, d.part, col(t, n), d.v, null, () => {}, () => typeWatch(d, w))));
  act(mainBtn("Go on", () => { const miss = names.filter(n => col(t, n).type === "pick" && col(t, n).required && !d.v[n])[0], bad = names.filter(n => d.v[n] && check(t, d.part, d.v).stop[n])[0]; if (miss || bad) { tell("Please fill this in."); const b = $("box_" + (miss || bad)); if (!b.querySelector(".msg")) b.appendChild(el("p", { "class": "msg", text: miss ? "Please fill this in." : check(t, d.part, d.v).stop[bad] })); return; } step(1); }));
}
function numScreen(d, S) {
  const v = d.v, t = test(d.id), name = typeof S.num === "function" ? S.num(v) : S.num, c = col(t, name), q = (typeof S.q === "function" ? S.q(v) : S.q) || Q[name] || [c.label, c.help || ""], msg = el("p", { "class": "msg", id: "msg", hidden: true, role: "alert" });
  const inp = el("input", { id: "num", type: "text", inputmode: "none", autocomplete: "off", "aria-label": q[0] + " " + c.unit, "data-focus": true, enterkeyhint: "next", maxlength: 8 });
  inp.value = v[name] || "";
  const size_ = () => { const n = inp.value.length; inp.style.fontSize = n > 6 ? "52px" : n > 4 ? "64px" : ""; }, typed = () => { d.warn = null; msg.hidden = true; v[name] = inp.value.trim(); size_(); word(); };
  const press = k => { if (k === "del") inp.value = inp.value.slice(0, -1); else if (k === "sign") inp.value = inp.value.charAt(0) === "-" ? inp.value.slice(1) : "-" + inp.value; else if (inp.value.length < 8) { if (k === "." && /[.,]/.test(inp.value)) return; inp.value = (inp.value === "0" && k !== "." ? "" : inp.value) + (k === "." && !inp.value ? "0." : k); } typed(); inp.focus({ preventScroll: true }); };
  const warn = s => { msg.textContent = s; msg.hidden = false; const k = document.querySelector(".keys"); if (k) k.scrollIntoView({ block: "end" }); };      /* the message must not push the keys under the black button */
  const neg = "min" in c && c.min < 0, dot = c.type === "number";
  const next = () => {
    const raw = inp.value.trim();
    if (!raw) { if (S.skip) { v[name] = ""; return step(1); } warn("Type the number first."); return; }
    const r = check(t, d.part, v), others = Object.keys(r.stop).filter(k => k !== name && v[k] && /^(peak|jar|f\d|dry|wet|tin)/.test(k) && r.stop[k])[0], bad = r.stop[name] || (others && r.stop[others]);
    if (bad) { warn(bad); return; }
    const odd = Object.keys(r.odd).filter(k => v[k] && col(t, k).scope === "try" && !col(t, k).keep && !((d.odd || {})[k] === v[k]))[0];
    if (odd && d.warn !== raw) { d.warn = raw; warn(r.odd[odd] + " If it really is so, press again."); word(); return; }
    if (odd) (d.odd = d.odd || {})[odd] = v[odd] === raw ? String(num(raw)) : v[odd];
    v[name] = String(num(raw)); step(1);
  };
  const go_ = mainBtn("Next", next), word = () => { go_.textContent = d.warn ? "It is right, go on" : inp.value.trim() || !S.skip ? "Next" : typeof S.skip === "string" ? S.skip : "Skip"; };
  inp.addEventListener("input", typed); inp.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); next(); } });
  put(el("div", { "class": "grp" }, el("h1", { style: "font-size:25px", text: q[0] }), q[1] ? el("p", { text: q[1] }) : null), el("div", { "class": "numwrap", onclick: () => inp.focus() }, neg ? btn("+ / \u2212", () => press("sign"), { "data-k": "sign", "aria-label": "plus or minus", style: "flex:none;align-self:center;font-weight:800;font-size:20px" }) : null, inp, el("span", { text: c.unit })), msg,
    el("div", { "class": "keys", role: "group", "aria-label": "Keys" }, ["1", "2", "3", "4", "5", "6", "7", "8", "9", dot ? "." : "", "0", "del"].map(k => k ? btn("", () => press(k), { "data-k": k, "aria-label": k === "del" ? "Delete the last one" : k === "." ? "point" : null }, k === "del" ? icon("del", 32) : k) : el("span"))));
  size_(); word(); act(go_);
}
function finished(d) {                                                 /* the draft as a row, without what does not belong to it */
  const t = test(d.id), v = d.v, r = {}, f = flowOf(d), seen = new Set(), all = new Set();
  f.forEach(s => { let n = s.num ? (typeof s.num === "function" ? s.num(v) : s.num) : s.pick; const on = !s.when || s.when(v); if (n) { all.add(n); if (on || (d.set || []).indexOf(n) >= 0) seen.add(n); } if (s.do) { const w = s.do(v).watch; if (w) w.ends.concat(w.then || []).forEach(e => Object.keys(e[1]).concat(e[2] || []).forEach(k => { all.add(k); seen.add(k); })); } });
  if (t.parts.length) r.part = d.part;
  const auto = {};
  if (d.id === "T2" && !NO_PULL.includes(v.stopped_by)) { if (v.stopped_by === "moved_120") auto.slide_mm = v.slide_mm || "1200"; if (num(v.slide_mm) !== null && num(v.slide_mm) <= 50) auto.peak5_kg = v.peak_kg; }
  if (d.id === "T2") auto.stopped_by = v.stopped_by;
  cols(t, d.part).forEach(c => { const s = c.name in auto ? auto[c.name] : all.has(c.name) && !seen.has(c.name) ? "" : v[c.name]; const x = String(s === undefined || s === null ? "" : s).trim(); r[c.name] = (c.type === "number" || c.type === "whole") && x && !isNaN(num(x)) ? String(num(x)) : x; });
  r.date = today(); r.left_out = "no"; r.asked = d.asked || ""; r.film = v.film || ""; r.note = v.note || ""; r.who = v.who === undefined ? data.who : v.who;
  const o = check(t, d.part, r).odd; r.odd_ok = Object.keys(o).some(k => r[k]) ? "yes" : "";
  return r;
}
function checkScreen(d) {
  const t = test(d.id), v = d.v, r = finished(d), res = check(t, d.part, r), stopKeys = Object.keys(res.stop), names = d.cards ? d.cards : cols(t, d.part).filter(c => c.scope === "try" && ["nr", "film", "note", "left_out", "why_left_out", "who"].indexOf(c.name) < 0 && c.type !== "hidden").map(c => c.name).concat(d.id === "T3" ? [] : []);
  put(el("h1", { text: "Is that right?" }), el("div", { "class": "sheet" }, el("table", {}, names.filter(n => r[n]).map(n => { const c = col(t, n); return el("tr", {}, el("th", { scope: "row", style: "width:50%;font-weight:400;font-size:17px", text: SHORTL[d.id + n] || SHORTL[n] || c.label.split(":")[0].split("(")[0] }), el("td", {}, el("b", { style: "font-size:22px", text: say(c, r[n]) + (c.unit ? " " + c.unit : "") }))); }))));
  if (d.id === "T2" && !NO_PULL.includes(r.stopped_by)) put(el("p", { text: r.peak5_kg ? num(r.slide_mm) !== null && num(r.slide_mm) <= 50 ? "It never moved more than 5 cm, so number 1 is the same as number 2." : "" : "Number 1 comes later, from the film. Its ring stays half filled until then." }));
  if (stopKeys.length) put(el("p", { "class": "msg", role: "alert", text: (col(t, stopKeys[0]).label.split(":")[0]) + ": " + res.stop[stopKeys[0]] }), el("p", { text: "Go back and put it right." }));
  if (!d.cards) put(more("Add film, photo, note or your initials", false, ["film", "note", "who"].map(n => { if (n === "who" && v.who === undefined) v.who = data.who || ""; return field(t, d.part, col(t, n), v, null, () => {}); })));
  if (stopKeys.length) act(mainBtn("Go back", () => stepBack()));
  else {
    if (!d.cards) put(btn("It was spoiled. Save it with a reason", () => { const id = commit(d, r); at = { s: "spoil", id: d.id, part: d.part, row: id }; render(); }, { "class": "link", id: "savespoil" }));
    act(mainBtn("Yes, save it", () => { const id = commit(d, r); just = id; at = { s: "test", id: d.id, part: d.part }; render(); buzz(40); }, { id: "save" }));
  }
}
const SHORTL = { S4peak_kg: "Highest pull", cart_cm: "The cart moved", slip_cm: "The anchor slipped", gave: "What gave way", S3peak_kg: "Highest pull", S3depth_cm: "Depth", S3stopped: "Why it stopped", S3ended: "The pull ended", guess: "Your guess", cup_g: "Full cup", how: "What it did", mm10: "After 10 turns", mm20: "After 20 turns", mm40: "After 40 turns", going: "Still going", T6distance_cm: "Rope wound in", peak_kg: "Highest number", peak5_kg: "Number 1, before 5 cm", stopped_by: "How it ended", slide_mm: "Moved at the end", went_in: "Went in", seconds: "Time", depth_mm: "Depth", tip_side_mm: "Stick's tip sideways", came_free: "Came out by itself", true_kg: "True mass", shown_kg: "The scale shows", upright: "Upright", upright_s: "Time until upright", anchored: "Drilled in", anchored_s: "Time until drilled in", distance_cm: "First touch", side_cm: "Beside the string", amps: "Current", shown_n: "On the screen", scale_kg: "On the scale", load_kg: "Load", creep_mm: "Crept back", tip: "The tip" };
/* is there a result in this half try already? A depth before the pull, or the own guess, is none */
const RESULTS = { S1: ["cup_g", "how"], S2: ["mm10", "mm20", "mm40", "going", "pull_kg"], S3: ["stopped", "depth_cm", "ended", "peak_kg"], S4: ["peak_kg", "cart_cm", "slip_cm", "gave"], S5: ["depth_cm", "line", "turning_g", "key", "ended", "peak_kg"], S6: ["nose"], S7: ["cup_g"], S8: ["way_cm"], S9: ["bite"], T1: ["went_in", "seconds"], T2: ["stopped_by", "peak_kg", "peak5_kg", "slide_mm"], T3: ["upright"], T9: ["stopped_by", "peak_kg"] };
const resultSeen = d => (RESULTS[d.id] || cols(test(d.id), d.part).filter(c => c.scope === "try" && ["nr", "guess"].indexOf(c.name) < 0 && c.type !== "text" && c.type !== "hidden").map(c => c.name)).some(k => String(d.v[k] || "") !== "");
function commit(d, r) {
  let id; absorb(data, practice() ? null : readStore());
  if (data.gone[d.did]) { id = data.gone[d.did]; data.draft = null; tell("This try was already saved on the other open page."); return id; }
  if (d.rowId) { const q = rows(d.id).filter(x => x.row_id === d.rowId)[0]; d.cards.forEach(n => log(q, n, r[n])); if (r.odd_ok) q.odd_ok = "yes"; id = d.rowId; }
  else { r.row_id = id = newId(); r.entered = now(); r.changed = ""; if (!d.cards) data.who = r.who || ""; rows(d.id).push(r); }
  closeDraft(id); save(); tell("Saved."); return id;
}
const keep = r => { save(); };
/* the log of a try in plain words */
const changes = (id, r) => r.changed.split("; ").map(s => { const m = /^(\S+ \S+) (\w+) was (.*)$/.exec(s), c = m && col(test(id), m[2]); return !c ? s : nice(m[1]) + ", " + m[1].slice(11) + ": " + (m[2] === "left_out" ? (m[3] === "no" ? "marked as spoiled" : "counted again. It had been spoiled" + m[3].slice(3)) : (SHORTL[id + m[2]] || SHORTL[m[2]] || c.label.split(":")[0]) + " was " + say(c, m[3]) + (c.unit ? " " + c.unit : "")); });
/* a number is put right: the old one stays beside it. Filling an empty field is no change */
function log(r, name, to) {
  const was = String(r[name] || ""); to = String(to === undefined || to === null ? "" : to);
  if (was === to) return;
  if (was !== "" && !(name === "left_out" && was === "no" && to === "yes" && !r.changed)) r.changed = (r.changed ? r.changed + "; " : "") + now() + " " + name + " was " + was.replace(/;/g, ",") + (name === "left_out" && r.why_left_out ? " (" + r.why_left_out.replace(/;/g, ",") + ")" : "");
  r[name] = to;
}

/* ---- T7: one sheet that grows over two days */
function cardFlow(d) { return (d.jar ? [{ do: () => ({ title: "The jar", lines: ["A third soil, water to three quarters, a teaspoon of washing-up liquid.", "Shake it for 3 minutes.", "Put it down where nobody moves it for 2 days."], done: "I have put it down now", go: () => { data.jar[d.rowId] = Date.now(); save(); } }) }] : []).concat(d.cards.map(n => col(test(d.id), n).type === "pick" ? { pick: n, skip: true, q: col(test(d.id), n).label } : { num: n, skip: d.id === "T7", q: d.hint ? [Q[n][0], d.hint] : undefined })); }
function openMissing(r) {
  const l = titleOf("T2", "", r).split(":")[0];
  data.draft = { id: "T2", part: "", i: -1, cards: ["peak5_kg"], rowId: r.row_id, v: Object.assign({}, r), title: l, hint: l + (r.asked ? ", " + r.asked : "") + (r.film ? ", film " + r.film : "") + ", " + r.peak_kg + " kg in the whole pull. Stop the film when the flag is at 5 cm." }; step(1, true);
}
function newSheet(s) {
  const t = test("T7"), r = {}; t.columns.forEach(c => { r[c.name] = ""; });
  Object.assign(r, { soil_no: s.no, soil_kind: s.kind, place: s.place || "", date: today(), nr: String(rows("T7").length + 1), left_out: "no", row_id: newId(), entered: now(), who: data.who || "" });
  const old = rows("T7").slice(-1)[0]; if (old) ["rod_mm", "rod_g", "drop_cm"].forEach(k => { r[k] = old[k] || ""; });
  rows("T7").push(r); keep(r); at = { s: "test", id: "T7", part: "" }; render();
}
function openCard(r, card) { const v = Object.assign({}, r); data.draft = { id: "T7", part: "", i: -1, cards: card[1], rowId: r.row_id, v, jar: card[0] === "Jar" && !data.jar[r.row_id] && !r.jar_sand_mm }; step(1, true); }
const when = d => (day(d) === today() ? "today" : nice(day(d))) + " at " + clock(d);
function soilSheets(A) {
  const T = TESTS.T7, list = rows("T7").slice().reverse(), j = JUDGE.T7(A);
  put(notKept());
  if (!list.length) put(el("div", { "class": "grp" }, el("h1", { text: T.q }), el("p", { text: T.now + " A pull without a soil sheet cannot be repeated by anybody." })));
  else put(el("h1", { "class": "big", id: "say", text: j ? j.say : "" }));
  let next = null;
  list.forEach(r => {
    const put_ = data.jar[r.row_id], has = card => card[1].filter(n => r[n]).length;
    if (r.left_out !== "yes") T.cards.forEach(card => { if (!next && has(card) < card[1].length && !(card[0] === "Jar" && put_)) next = [r, card]; });
    put(el("section", { "class": "grp", "data-sheet": r.row_id }, el("h2", { text: "Soil " + r.soil_no + ", " + SOIL_SHORT[r.soil_kind] + ", " + nice(r.date) }), el("ul", { "class": "list" }, T.cards.map(card => el("li", {}, btn("", () => openCard(r, card), { "data-card": card[0] }, el("b", { text: card[0] }), el("span", { "class": "n", text: has(card) === card[1].length ? "done" : has(card) + " of " + card[1].length }), el("span", { "class": "s", text: card[0] === "Jar" && put_ && has(card) < 3 ? "Put down " + when(new Date(put_)) + ". Sand after 1 minute, " + clock(new Date(put_ + 6e4)) + ". Sand and silt " + when(new Date(put_ + 72e5)) + ". All of it " + when(new Date(put_ + 1728e5)) + "." : card[2] }))))), btn("Look at this sheet, put something right", () => go("row", { id: "T7", part: "", row: r.row_id }), { "class": "link" })));
  });
  put(el("div", {}, more("How it is done", !list.length, drawing(SKETCH.T7), el("ol", { "class": "steps" }, T.steps.map(s => el("li", { text: s }))), safe(T.safe)), more("Whole sheet, paper", false, btn("Read the whole sheet", () => go("words", { id: "T7" })), btn("Type in from paper", () => { form = null; go("paper", { id: "T7", part: "" }); }, { id: "paper" }))));
  const fresh = () => go("soil", { id: "T7", part: "" });
  act(next ? [btn("New sheet", fresh, { "class": "side", id: "newsheet" }), mainBtn("Next: " + next[1][0].toLowerCase(), () => openCard(...next))] : mainBtn(list.length ? "New soil sheet" : "Start with a soil", fresh));
}

/* ---- the plain form: from paper, other settings, putting right */
let form = null;
function field(t, part, c, v, res, changed, redraw) {
  const id = "f_" + c.name, bad = res && (res.stop[c.name] || res.odd[c.name]), box = el("div", { "class": "f" + (bad ? " bad" : ""), id: "box_" + c.name }), lab = [c.label, c.required || c.required_unless ? null : el("span", { "class": "opt", text: " if you like" })], set = x => { v[c.name] = x; changed(c.name); };
  if (c.type === "pick" && (c.choices.length <= 3 || c.name === "anchor")) {
    box.append(el("div", { "class": "lab", id: id + "_l" }, lab)); if (c.help) box.append(el("p", { "class": "help", text: c.help }));
    const all = c.choices.map(([k, w]) => btn(w, () => { set(v[c.name] === k && !c.required ? "" : k); all.forEach((e, i) => { const on = c.choices[i][0] === v[c.name]; e.className = on ? "on" : ""; e.setAttribute("aria-pressed", on ? "true" : "false"); }); if (redraw) redraw(); }, { "class": v[c.name] === k ? "on" : null, "aria-pressed": v[c.name] === k ? "true" : "false" }));
    box.append(el("div", { "class": "row", role: "group", "aria-labelledby": id + "_l" }, all));
  } else {
    box.append(el("label", { "for": id }, lab)); if (c.help) box.append(el("p", { "class": "help", text: c.help }));
    let inp;
    if (c.type === "pick") { inp = el("select", { id }, el("option", { value: "", text: "choose" }), c.choices.map(([k, w]) => el("option", { value: k, text: w }))); inp.value = v[c.name] || ""; inp.addEventListener("change", () => { set(inp.value); if (redraw) redraw(); }); }
    else { inp = el("input", { id, type: c.type === "date" ? "date" : "text", inputmode: c.type === "number" ? "decimal" : c.type === "whole" ? "numeric" : null, autocomplete: "off", maxlength: c.name === "who" ? 4 : 200, "aria-describedby": bad ? id + "_m" : null }); inp.value = v[c.name] || ""; inp.addEventListener("input", () => set(inp.value)); }
    box.append(el("div", { "class": "in" }, inp, "min" in c && c.min < 0 ? btn("+ / \u2212", () => { const s = String(v[c.name] || "").trim().replace(/^\u2212/, "-"); set(s.charAt(0) === "-" ? s.slice(1) : s ? "-" + s : ""); inp.value = v[c.name]; }, { "class": "sign", "aria-label": "change the sign" }) : null, c.unit ? el("span", { "class": "u", text: c.unit }) : null));
  }
  if (bad) box.append(el("p", { "class": "msg", id: id + "_m", text: bad }));
  return box;
}
function paperScreen() {
  const { id, part } = at, t = test(id), r = at.row ? rows(id).filter(q => q.row_id === at.row)[0] : null;
  if (!form) { const v = {}; if (r) t.columns.forEach(c => { v[c.name] = r[c.name] || ""; }); else { Object.assign(v, context(id, part)); v.date = today(); v.left_out = "no"; v.place = same(id).place || ""; v.nr = nextNr(t, part, v); } Object.assign(v, takeHalf()); form = { v, nr: !!r }; }
  const v = form.v, res = form.res, cs = cols(t, part).filter(c => c.type !== "hidden" && c.name !== "left_out" && c.name !== "why_left_out"), changed = n => { form.sure = false; if (id === "T2" && n === "anchor") v.leg = v.anchor && v.anchor !== "dart" ? "none" : v.leg === "none" ? "" : v.leg; if (n === "nr") form.nr = true; else if (!form.nr) { v.nr = nextNr(t, part, v); const f = $("f_nr"); if (f) f.value = v.nr; } if (n === "anchor" || n === "stopped_by") render(true); };
  bar(TESTS[id].name);
  put(el("h1", { text: r ? "Put it right" : "Type in from paper" }), el("p", { text: r ? "The old number stays beside the new one, with day and time. Filling an empty field is not a change." : "For tries that are on a paper sheet, or with other settings. Take the day from the paper. The page keeps the time of typing as well." }), el("p", { role: "status", id: "note", text: form.note || "" }));
  cs.filter(c => c.scope === "same").forEach(c => put(field(t, part, c, v, res, changed)));
  put(el("h2", { text: "This try" })); cs.filter(c => c.scope !== "same").forEach(c => put(field(t, part, c, v, res, changed)));
  if (res && Object.keys(res.stop).length) put(el("p", { "class": "stop look", role: "alert", id: "notyet", text: "Not saved yet. Look at the marked fields." }));
  if (res && form.sure) put(el("p", { "class": "stop look", role: "alert", id: "unusual", text: "Something is unusual. If it really is so, press again. A strange true number is worth more than a nice wrong one." }));
  act(mainBtn(form.sure ? "It is right, save it" : r ? "Save the change" : "Save this try", () => {
    const x = check(t, part, v), nStop = Object.keys(x.stop).length, nOdd = Object.keys(x.odd).filter(k => !(r && String(r[k] || "") === String(v[k] || ""))).length;
    if (nStop || (nOdd && !form.sure)) { form.res = x; form.sure = !nStop; form.note = ""; render(true); const f = $app.querySelector(".bad"); if (f) f.scrollIntoView({ block: "center" }); return; }
    const q = {}; if (t.parts.length) q.part = part;
    cols(t, part).forEach(c => { const s = String(v[c.name] || "").trim(); q[c.name] = (c.type === "number" || c.type === "whole") && s ? String(num(s)) : s; });
    if (r) { cs.forEach(c => log(r, c.name, q[c.name])); if (nOdd) r.odd_ok = "yes"; dropHalf(halfKey()); keep(r); form = null; up(); return; }
    dropHalf(halfKey()); Object.assign(q, { odd_ok: nOdd ? "yes" : "", row_id: newId(), entered: now(), asked: "", changed: "" }); rows(id).push(q); const s = same(id);
    t.columns.forEach(c => { if ((c.scope === "same" || c.keep) && c.name !== "date" && !(id === "T2" && (c.name === "anchor" || c.name === "leg"))) s[c.name] = q[c.name] || ""; }); keep(q);
    const nv = Object.assign({}, v); t.columns.forEach(c => { if (c.scope === "try" && !c.keep) nv[c.name] = c["default"] || ""; }); nv.nr = nextNr(t, part, nv); form = { v: nv, nr: false, note: "Saved: " + titleOf(id, part, q) + ". The next one, or back with the arrow." }; render();
  }, { id: "save" }));
}

/* ---- the evidence sheet */
function evidence(A) {                                                 /* [{id, name, items: [{ctx, j, b, part}]}] for every test with numbers */
  return ORDER.map(id => {
    const T = TESTS[id], items = [];
    if (!rows(id).length) return null;
    if (id === "T7") { const j = JUDGE.T7(A); if (j) items.push(...j.each); }
    else (T.parts ? Object.keys(T.parts) : [""]).forEach(part => { const l = contexts(id, part).filter(v => rows(id).some(r => (r.part || "") === part && contextKeys(id, part).every(k => like(r[k], v[k])))); (l.length ? l : contextKeys(id, part).length ? [] : [{}]).forEach(v => { const b = board(id, part, contextKeys(id, part).length ? v : undefined); if (!b.mine.length) return; const j = judge(id, part, A, v, b); items.push({ ctx: v, b, part, j, name: [T.parts ? T.parts[part].name : "", contextName(id, v)].filter(Boolean).join(", ") }); }); });
    return { id, name: T.name, items };
  }).filter(Boolean);
}
const ORDER = ["S2", "S5", "S3", "S1", "S9", "S7", "S6", "S8", "S4", "T0", "T8", "T7", "T9", "T1", "T2", "T3", "T6", "T4", "T5"];
function rawLines(id, part, b) {                                       /* the raw numbers as they were typed, spoiled ones too */
  const val = r => r.left_out === "yes" && r.spoiled_when === "before" ? "no number" : ({ S5: r.depth_cm + " cm " + (r.turning_g || "?") + " g " + r.line + "/" + r.key + " " + r.peak_kg + (r.ended === "limit" ? "+" : ""), S6: r.nose, S7: r.round + ": " + r.cup_g, S8: r.round + ": " + r.way_cm, S9: { yes: "1", upside: "U", slid: "S" }[r.bite], S4: r.peak_kg + " kg " + r.cart_cm + "/" + r.slip_cm, S1: r.cup_g + (r.how === "slid" ? "S" : ""), S2: [r.mm10, r.mm20, r.mm40].map(x => x || "").join("/").replace(/\/+$/, "") + (r.going === "yes" ? "+" : "") + (r.pull_kg ? " " + r.pull_kg + " kg" : ""), S3: r.depth_cm + " cm " + r.peak_kg + (r.ended === "limit" ? "+" : r.ended === "snapped" ? " snapped" : ""), T9: r.peak_kg + (r.stopped_by === "limit" ? "+" : ""), T2: NO_PULL.includes(r.stopped_by) ? "0 (" + (r.stopped_by === "not_in" ? "never went in" : "arms not down") + ")" : (r.peak5_kg || (num(r.slide_mm) !== null && num(r.slide_mm) <= 50 ? r.peak_kg : "?")) + "/" + r.peak_kg + (r.stopped_by === "limit" ? "+" : ""), T1: (r.went_in === "yes" ? "yes" : "no") + (r.seconds ? " " + r.seconds + " s" : "") + (r.depth_mm ? " " + r.depth_mm + " mm" : ""), T3: (r.upright === "yes" ? "up" : "not up") + (r.upright_s ? " " + r.upright_s + " s" : ""), T4: r.distance_cm + "/" + r.side_cm, T5: MARKS.map(c => r["f" + c] || "?").join("-"), T0: { scale: r.true_kg + ">" + r.shown_kg, phone: r.frames, mass: r.mass_g }[part], T6: { lift: r.lifted, speed: r.load_kg + " kg " + r.seconds + " s", pull: r.amps + " A " + r.scale_kg + " kg" }[part], T8: r.way + " " + [r.free_mm, 1, 2, 3, 4, 5, 6].map((k, i) => i ? r["mm" + k] : k).filter(Boolean).join("-") })[id];
  const lines = id === "T4" || id === "T5" || id === "T9" ? [{ label: "", all: b.mine }] : b.lines.map(l => ({ label: l.label, all: l.all })), known = new Set(lines.flatMap(l => l.all));
  const rest = b.mine.filter(r => !known.has(r)); if (rest.length) lines.push({ label: "Other settings", all: rest });
  return lines.filter(l => l.all.length).map(l => ({ label: l.label, cells: l.all.map(r => ({ text: val(r), out: r.left_out === "yes", why: r.why_left_out, changed: r.changed, date: r.date })) }));
}
const RAW_WORDS = { S5: "Depth, grams to turn, line, key, highest pull in kg. + means held to 3 kg.", S6: "Did the nose come down first?", S7: "Round, then grams of the full cup.", S8: "Pair, then cm.", S9: "1 bitten, U upside down, S slid.", S4: "Highest pull, then how far the cart moved / the anchor slipped, in cm.", S1: "Grams of the full cup. S means it slid on top.", S2: "Depth in mm after 10/20/40 turns. + means still going. Kg: pulled where it stopped.", S3: "Depth, then the highest pull in kg as the scale showed it. + means held to the stop.", T9: "Highest pull in kg as the scale showed it. + means it held to the limit.", T2: "Number 1 / number 2 in kg as the scale showed them. + means held to the limit, ? means not read from the film yet.", T4: "From the edge of the deck / beside the string, in cm.", T5: "Number of the first picture past 0, 10, 20, 30, 40, 50 cm.", T0: "", T8: "Lengths in mm with nothing on it and with each load.", T1: "", T3: "", T6: "" };
function counts() { let spoiled = 0, fixed = 0; SCHEMA.tests.forEach(t => rows(t.id).forEach(r => { if (r.left_out === "yes") spoiled++; if (r.changed) fixed++; })); return { n: total(), spoiled, fixed }; }
const T_PART = id => !!TESTS[id].parts;
const sumTable = (ev, tight) => el("div", { "class": "sheet" }, el("table", { id: "table" }, el("tr", {}, ["Test", "Measured", "Predicted"].map(w => el("th", { scope: "col", style: "border-top-width:0", text: w }))), ev.flatMap(e => e.items.filter(i => i.j).map(i => [el("tr", {}, el("th", { scope: "row" }, e.id === "T2" ? "Pull of the dart" : tight && T_PART(e.id) ? "" : e.name, i.name ? el(tight ? "span" : "div", { style: "font-weight:400", text: (tight && !(T_PART(e.id) && e.id !== "T2") ? ", " : "") + i.name + (i.b && i.b.goal && !(tight && i.b.left <= 0) ? ", " + (e.id === "T2" ? i.b.lines[0].done.length + " of " + i.b.lines[0].goal : Math.min(i.b.done, i.b.goal) + " of " + i.b.goal) : "") }) : null), el("td", {}, el("b", { text: i.j.row[0] }), i.j.verdict ? el(tight ? "span" : "div", { text: (tight ? ". " : "") + { in: i.j.n < 2 ? "It lies inside" : "The sum fits", inEdge: "Fits, not sure yet", outEdge: "Does not fit, not sure yet", out: "The sum is wrong", open: "Held to the limit" }[verdictClass(i.j.verdict)] }) : null), el("td", { text: i.j.row[1] })), i.j.pair ? el("tr", {}, el("th", { scope: "row" }, "Dart or plough?", el(tight ? "span" : "div", { style: "font-weight:400", text: (tight ? " " : "") + i.name + (tight && i.b.left <= 0 ? "" : ", " + Math.min(i.b.done, i.b.goal) + " of " + i.b.goal) })), el("td", {}, el("b", { text: i.j.pair[0] }), el(tight ? "span" : "div", { text: (tight ? ". " : "") + i.j.pair[1] })), el("td", { text: "open question" })) : null]))));
/* everything on one screen: the letters shrink until it fits */
function photoScreen() {
  const A = ana(), ev = evidence(A), c = counts(), of = at.of || 1, part = Math.min(at.part_ || 0, of - 1), show = ev.slice(Math.ceil(ev.length / of) * part, Math.ceil(ev.length / of) * (part + 1)), box = el("div", { id: "poster" }, el("h1", { text: practice() ? "Practice. Not measured." : (A.madeUp ? "MADE UP DATA. NOT MEASURED. " : "Garden tests, ") + nice(today()) + " " + today().slice(0, 4) + ", " + clock(new Date()) }), el("p", {}, plural(c.n, "tries") + ", " + c.spoiled + " spoiled, " + c.fixed + " put right later. Predictions fixed on 23 and 24 December 2026, before the first pull.", practice() ? null : [" Check code ", el("b", { "class": "code", text: checkCode(data.rows) })]), sumTable(show, true));
  bar("For a photo" + (of > 1 ? ", " + (part + 1) + " of " + of : "")); put(box);
  if (of > 1) act(mainBtn(part + 1 < of ? "Next photo" : "Back to the first", () => { at.part_ = (part + 1) % of; render(); }));
  let f = 16; box.style.fontSize = f + "px";
  while (f > 8 && document.documentElement.scrollHeight > window.innerHeight + 1) { f -= 0.5; box.style.fontSize = f + "px"; }
  if (document.documentElement.scrollHeight > window.innerHeight + 1 && of < ev.length) { at.of = of + 1; at.part_ = 0; render(); }      /* letters under 8 px nobody can read: then more photos */
}
function sheetScreen() {
  bar("Results", { top: true });
  const A = ana(), ev = evidence(A), c = counts(), none = ORDER.filter(id => !rows(id).length);
  put(notKept(), practice() ? el("p", { "class": "stop look", text: "Practice. These numbers are invented or tried out. Nothing was measured." }) : null, A.madeUp ? el("p", { "class": "stop look", id: "madeup", text: "MADE UP DATA. NOT MEASURED." }) : null);
  put(el("div", { "class": "grp" }, el("h1", { text: practice() ? "Practice sheet" : c.n ? "What is measured so far" : "Nothing is measured yet" }), el("p", { id: "stamp" }, nice(today()) + " " + today().slice(0, 4) + ", " + clock(new Date()) + ". " + plural(c.n, "tries") + ", " + c.spoiled + " spoiled, " + c.fixed + " put right later.", c.n && !practice() ? el("span", {}, " Check code ", el("b", { "class": "code", id: "code", text: checkCode(data.rows) })) : null)));
  if (ev.length) put(sumTable(ev));
  if (none.length) put(el("p", {}, el("b", { text: ev.length ? "Not measured yet: " : "Still open: " }), none.map(id => TESTS[id].name.toLowerCase()).join(", ") + "."));
  if (!ev.length) put(el("p", { text: "This sheet fills up by itself. Every test you do puts one line here: what you measured, and what we had predicted before." }));
  if (ev.length) put(el("div", { "class": "row" }, btn("One screen, for a photo", () => go("photo"), { id: "photo" }),btn("Copy as text for the logbook", () => { at = { s: "copy", what: "text", now: true }; render(); doCopy(); }, { id: "copysheet" })));
  const draw = [];
  ev.forEach(e => e.items.forEach(i => { if (!i.j) return; const s = el("section", {}, el("h2", { text: e.name + (i.name ? ": " + i.name : "") }), i.j.big ? el("p", { "class": "big", text: i.j.big }) : null, i.j.all ? el("p", { text: i.j.all }) : null, i.j.both ? el("p", { text: i.j.both }) : null, el("p", { style: "font-weight:700", text: i.j.say }), i.j.versus ? el("p", { style: "font-weight:700", text: i.j.versus }) : null, i.j.draw ? i.j.draw() : null);
    if (i.b) { const d = daysOf(i.b.mine); s.append(el("p", { "class": "sm", text: "Raw numbers, " + d.map(nice).join(", ") + ". " + RAW_WORDS[e.id] })); rawLines(e.id, i.part, i.b).forEach(l => s.append(el("p", { "class": "raw" }, l.label ? el("b", { text: l.label + ": " }) : null, l.cells.map((x, k) => [k ? ", " : "", x.out ? el("s", { text: x.text }) : x.text, x.changed ? "*" : ""])))); const o = i.b.mine.filter(r => r.left_out === "yes"); if (o.length) s.append(el("p", { "class": "sm", text: "Crossed out, not counted: " + o.map(r => r.why_left_out || "no reason given").join("; ") + "." })); if (i.b.mine.some(r => r.changed)) s.append(el("p", { "class": "sm", text: "* put right later. The old number is in the list." })); }
    else i.j.more.forEach(m => s.append(el("p", { text: m })));
    draw.push(s); }));
  if (draw.length) put(el("div", { "class": "sheet" }, draw));
  if (A.bad.length) put(el("div", {}, el("b", { text: "These lines cannot be used:" }), el("ul", { style: "padding-left:22px" }, A.bad.map(x => el("li", { text: x.id + ", number " + (x.row.nr || "?") + ": " + x.why.join("; ") })))));
  if (c.n) put(el("p", { "class": "sm", text: "All sums are worked out from the numbers on this sheet. The predictions were fixed on 23 and 24 December 2026, before the first pull. The check code belongs to exactly these numbers: write it into the logbook, and everybody can see later that nothing was changed." }));
  nav("sheet");
}
function textSheet() {
  const A = ana(), ev = evidence(A), c = counts(), o = ["GrappStar garden tests, " + now(), plural(c.n, "tries") + ", " + c.spoiled + " spoiled, " + c.fixed + " put right later", "Check code of these numbers: " + checkCode(data.rows)];
  if (A.madeUp) o.push("MADE UP DATA. NOT MEASURED.");
  o.push("Predictions fixed on 23 and 24 December 2026, before the first pull.", "");
  ev.forEach(e => e.items.forEach(i => {
    if (!i.j) return;
    o.push((e.id + " " + e.name + (i.name ? ", " + i.name : "")).toUpperCase(), i.j.say); if (i.j.big) o.push(i.j.big); if (i.j.both) o.push(i.j.both); if (i.j.versus) o.push(i.j.versus); o.push(...i.j.stop, ...i.j.more);
    if (i.b) {
      o.push(i.b.done + " of " + i.b.goal + " planned. Days: " + daysOf(i.b.mine).join(", ")); if (RAW_WORDS[e.id]) o.push(RAW_WORDS[e.id]);
      const set = cfg(e.id, i.part).setup; if (set) { const m = new Map(); i.b.mine.forEach(r => { const k = settingsText(e.id, i.part, r); m.set(k, (m.get(k) || 0) + 1); }); m.forEach((n, k) => o.push("Settings" + (m.size > 1 ? " of " + plural(n, "tries") : "") + ": " + k)); }
      rawLines(e.id, i.part, i.b).forEach(l => o.push((l.label ? l.label + ": " : "") + l.cells.map(x => x.text + (x.changed ? "*" : "") + (x.out ? " [spoiled: " + (x.why || "no reason given") + "]" : "")).join(", ")));
      const pl = data.plan[planKey(e.id, i.part, i.b.v)]; const own = i.b.mine.filter(r => r.asked).length; if (pl && own) o.push("Order drawn by the page on " + pl.drawn + (own < i.b.mine.length ? ", for the " + own + " tries that it asked for" : "") + ": " + pl.order.map(k => pl.names[k].split(",")[0].replace(" rope", "").replace(" pull", "")).join(" "));
      i.b.mine.filter(r => r.changed).forEach(r => o.push("* " + titleOf(e.id, i.part, r) + ". " + changes(e.id, r).join(". ")));
    }
    o.push("");
  }));
  const none = ORDER.filter(id => !rows(id).length); if (none.length) o.push("Not measured yet: " + none.map(id => TESTS[id].name.toLowerCase()).join(", "));
  Object.keys(data.ticks).forEach(k => data.ticks[k].forEach(x => o.push("Ticked before " + k + " on " + x.when + ": " + x.ticks.join(" "))));
  return o.join("\n") + "\n";
}

/* ---- copy, save, read in */
function csv(t) {
  const names = (t.parts.length ? ["part"] : []).concat(t.columns.map(c => c.name)), q = s => { s = String(s === undefined ? "" : s); return /[",\r\n;]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
  return names.join(",") + "\n" + rows(t.id).map(r => names.map(n => q(r[n])).join(",") + "\n").join("");
}
function everything() {                                                 /* one line for each try: thousands of lines are slow to paste on a phone */
  const top = { kit: "grappstar_testkit", version: SCHEMA.version, saved: new Date().toISOString(), check: checkCode(data.rows), plan: data.plan, ticks: data.ticks, soils: data.soils }, js = JSON.stringify;
  return "{\n" + Object.keys(top).map(k => js(k) + ": " + js(top[k])).join(",\n") + ',\n"rows": {\n' + Object.keys(data.rows).filter(k => rows(k).length).map(k => js(k) + ": [\n" + rows(k).map(r => js(r)).join(",\n") + "\n]").join(",\n") + "\n}\n}\n";
}
const WHAT = { json: ["Everything", () => everything(), () => "GrappStar_tests_" + today() + ".json", "application/json"], text: ["Logbook text", () => textSheet(), () => "GrappStar_logbook_" + today() + ".txt", "text/plain"] };
const what = k => WHAT[k] || [k + " as a table", () => csv(test(k)), () => test(k).file + "_" + today() + ".csv", "text/csv"];
/* tried in both ways, because in a frame only one of them may work, and only from a press */
function copyText(area, done) {
  let ok = false;
  area.focus({ preventScroll: true }); area.setSelectionRange(0, area.value.length);
  try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
  const end = good => done(good || ok);
  try { navigator.clipboard.writeText(area.value).then(() => end(true), () => end(false)); } catch (e) { end(false); }
}
function doCopy() {
  const a = $("out"), told = $("told"), k = at.what || "json";
  if (!a) return;
  a.hidden = false; const b = $("show"); if (b) b.setAttribute("aria-expanded", "true");
  copyText(a, ok => { if (ok) { if (k === "json") touched.clear(); told.textContent = k === "json" ? "Copied: " + plural(total(), "tries") + ". Paste it into the chat, into a mail to yourself, or into a file that ends with .json." : k === "text" ? "Copied. Paste it into the logbook." : "Copied. Paste it into a file called " + what(k)[2]() + "."; const n = $("notkept"); if (n && k === "json") n.replaceWith(notKept()); } else { told.textContent = "Copying is not allowed here. The text is marked: press on it for a moment and choose Copy."; } });
}
function copyScreen() {
  bar("Copy", { top: true });
  if (practice()) { put(el("h1", { text: "Practice numbers stay here" }), el("p", { text: "They cannot be copied or saved, so they can never get between the real ones. End the practice with the button at the top." })); return nav("copy"); }
  const k = at.what || "json", w = what(k), n = total(), used = SCHEMA.tests.filter(t => rows(t.id).length), area = el("textarea", { id: "out", readonly: true, hidden: !at.shown, "aria-label": w[0], spellcheck: "false" }), told = el("p", { id: "told", role: "status", style: "font-weight:700" });
  area.value = w[1]();
  put(notKept(), el("div", { "class": "grp" }, el("h1", { text: n ? "Copy it every evening" : "Nothing to copy yet" }), el("p", { text: n ? plural(n, "tries") + (canStore ? " are kept in this browser. A phone can get lost, so take them out as well." : " are only on this open page.") : "First a try, then a copy." })));
  if (n) {
    const names = { json: "Everything", text: "Logbook text" };
    put(el("div", { "class": "f" }, el("label", { "for": "whatsel", text: "What" }), el("div", { "class": "in" }, (() => { const s = el("select", { id: "whatsel" }, el("option", { value: "json", text: "Everything, for the sums on the laptop (JSON)" }), el("option", { value: "text", text: "The results as text for the logbook" }), used.map(t => el("option", { value: t.id, text: TESTS[t.id].name + " as a table (CSV)" }))); s.value = k; s.addEventListener("change", () => { at = { s: "copy", what: s.value }; render(true); }); return s; })())),
      el("div", { "class": "row" }, btn("Copy", doCopy, { id: "copy", "class": "main", style: "flex:2 1 0" }), btn("Show as text", () => { area.hidden = !area.hidden; $("show").setAttribute("aria-expanded", String(!area.hidden)); if (!area.hidden) { area.focus(); area.setSelectionRange(0, area.value.length); } }, { id: "show", "aria-expanded": "false" })), told, area);
    if (!FRAMED) put(el("div", { "class": "row" }, btn("Save as a file", () => { give(w[2](), area.value, w[3]); told.textContent = "Look in your downloads for " + w[2]() + "."; if (k === "json") touched.clear(); }, { id: "file" }), canShare() ? btn("Send everything", () => send(), { id: "send" }) : null));
    put(el("p", { "class": "sm", text: "On the laptop put it into the folder testkit/data and run analyse.py. It works out the same sums again. Check code " }, el("b", { "class": "code", text: checkCode(data.rows) })));
  }
  const paste = el("textarea", { id: "paste", "aria-label": "Saved text", style: "height:120px", placeholder: "", spellcheck: "false" }), told2 = el("p", { id: "told2", role: "status", style: "font-weight:700" }), pick = el("input", { type: "file", accept: ".json,application/json,text/plain", id: "load", hidden: true });
  const done = s => { const x = readIn(s); told2.textContent = x === null ? (/^soil,round,piece/m.test(s) ? "These are the numbers of the other page, the Garden pull test. Read them in there: Paste numbers back in." : "This is not a text of this page.") : plural(x.n, "tries") + " read in" + (x.old ? ", " + x.old + " were here already" : "") + (x.fixed ? ", " + x.fixed + " put right" : "") + "."; paste.value = ""; if (x && (x.n || x.fixed)) { const t = told2.textContent; render(true); $("told2").textContent = t; $("readin").open = true; } };
  paste.addEventListener("paste", e => { const s = e.clipboardData && e.clipboardData.getData("text"); if (s && readable(s)) { e.preventDefault(); done(s); } });
  pick.addEventListener("change", () => { if (!pick.files[0]) return; const r = new FileReader(); r.onload = () => done(r.result); r.readAsText(pick.files[0]); });
  put(el("details", { id: "readin", open: !n && !canStore || !!at.bring }, el("summary", { text: "Bring numbers back in" }), el("div", { "class": "d" }, el("p", { text: "Paste the text of \"Everything\" from another day or another phone. Nothing that is here gets lost." }), paste, btn("Read this text in", () => done(paste.value), { id: "readgo", style: "text-align:center;font-weight:700" }), FRAMED ? null : [pick, btn("Choose a file", () => pick.click(), { id: "choose", style: "text-align:center;font-weight:700" })], told2)));
  nav("copy");
}
function canShare() { try { return !!(navigator.canShare && navigator.canShare({ files: [new File(["x"], "x.txt", { type: "text/plain" })] })); } catch (e) { return false; } }
function give(name, text, type) { const a = el("a", { href: URL.createObjectURL(new Blob([text], { type })), download: name }); document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 20000); }
/* one file with everything: first the results to read, below them the numbers for the program. As .txt, because phones do not pass .json on */
const allName = () => "GrappStar_tests_" + today() + ".txt", allText = () => textSheet() + "\nFor the program, please do not change:\n\n" + everything();
function send() { return navigator.share({ files: [new File([allText()], allName(), { type: "text/plain" })], title: allName() }).then(() => { touched.clear(); return "sent"; }, () => ""); }
let SAVER = null;                                                      /* an artifact page may be allowed to hand out files */
if (FRAMED) try { window.claude.use("downloads").then(x => { SAVER = x; if (x && at.s === "home") render(true); }, () => {}); } catch (e) { /* no such frame */ }
const howOut = () => canShare() && !FRAMED ? "send" : !FRAMED || SAVER ? "file" : "copy", OUT = { send: "Send all results", file: "Save all results as a file", copy: "Copy all results" };
function allOut(told) {
  const how = howOut(), n = plural(total(), "tries"), done = s => { touched.clear(); told.textContent = s; };
  if (how === "send") return send().then(x => { told.textContent = x ? "Handed over: " + n + ". Look if it has arrived." : "Not sent. Press again, or use Copy."; });
  if (how === "file" && !FRAMED) { give(allName(), allText(), "text/plain"); return done("Look in your downloads for " + allName() + "."); }
  if (how === "file") return SAVER.save({ filename: allName(), data: allText() }).then(() => done("Saved: " + allName() + "."), () => { told.textContent = "Not saved. Use Copy at the bottom."; });
  const a = el("textarea", { readonly: true, "aria-label": "Everything" }); a.value = allText(); told.after(a); copyText(a, ok => { if (ok) { a.remove(); done("Copied: " + n + ". Paste it into the chat or a mail."); } else told.textContent = "Copying is not allowed here. Press on the text for a moment and choose Copy."; });
}
/* the text of "Everything", also when it comes back from a chat or a mail with words or a box of ``` round it */
function findKit(s) {
  s = String(s); const ok = x => { try { const d = JSON.parse(x); return d && d.kit === "grappstar_testkit" && d.rows && typeof d.rows === "object" ? d : null; } catch (e) { return null; } };
  const a = s.search(/\{\s*"kit"\s*:\s*"grappstar_testkit"/); if (a < 0) return ok(s.replace(/^\uFEFF/, ""));
  let deep = 0, inside = false;
  for (let i = a; i < s.length; i++) { const c = s[i]; if (inside) { if (c === "\\") i++; else if (c === '"') inside = false; } else if (c === '"') inside = true; else if (c === "{") deep++; else if (c === "}" && !--deep) return ok(s.slice(a, i + 1)); }
  return null;
}
const readable = s => !!findKit(s);
function readIn(s) {
  const d = findKit(s); if (!d) return null;
  let n = 0, old = 0, fixed = 0;
  SCHEMA.tests.forEach(t => {
    const have = new Map(rows(t.id).map(r => [r.row_id, r])), ok = (t.parts.length ? ["part"] : []).concat(t.columns.map(c => c.name)), sig = r => ok.map(k => r[k] || "").join("|"), sigs = new Set(rows(t.id).map(sig));
    (Array.isArray((d.rows || {})[t.id]) ? d.rows[t.id] : []).forEach(q => {
      if (!q || typeof q !== "object") return;
      if (/^practice/.test(q.row_id || "")) return;                    /* never */
      const c = {}; ok.forEach(k => { if (q[k] !== undefined && q[k] !== null) c[k] = String(q[k]); });
      const m = c.row_id && have.get(c.row_id); if (m && fixes(c) > fixes(m)) { Object.assign(m, c); fixed++; return; }      /* put right on the other phone */
      if (m || (!c.row_id && sigs.has(sig(c)))) { old++; return; }
      if (!c.row_id) c.row_id = newId();
      rows(t.id).push(c); n++;
    });
  });
  ["plan", "ticks"].forEach(k => { if (d[k] && typeof d[k] === "object") Object.keys(d[k]).forEach(x => { if (!data[k][x] && Array.isArray(k === "plan" ? d[k][x].order : d[k][x])) data[k][x] = d[k][x]; }); });
  (Array.isArray(d.soils) ? d.soils : []).forEach(x => { if (x && SOIL_SHORT[x.kind] && !data.soils.some(y => y.no === String(x.no) && y.kind === x.kind)) data.soils.push({ no: String(x.no), kind: x.kind, place: String(x.place || "") }); });
  save(); return { n, old, fixed };
}

/* ---- the whole sheet, from protocols/*.md */
function wordsOf(md, id) {
  const box = el("div", { "class": "words" }), inline = s => s.split(/(\*\*[^*]+\*\*)/).map(x => /^\*\*/.test(x) ? el("b", { text: x.slice(2, -2) }) : x.replace(/`/g, "")).filter(x => x !== "");
  let l = null;
  md.split("\n").forEach(s => {
    let m;
    if (/^!\[/.test(s)) { box.append(drawing(SKETCH[id])); l = null; }
    else if ((m = /^# (.+)/.exec(s))) box.append(el("h1", { text: m[1] }));
    else if ((m = /^## (.+)/.exec(s))) { box.append(el("h3", { style: "font-size:21px", text: m[1] })); l = null; }
    else if ((m = /^(\d+)\. (.+)/.exec(s))) { if (!l || l.tagName !== "OL") { l = el("ol"); box.append(l); } l.append(el("li", {}, inline(m[2]))); }
    else if ((m = /^- (.+)/.exec(s))) { if (!l || l.tagName !== "UL") { l = el("ul"); box.append(l); } l.append(el("li", {}, inline(m[1]))); }
    else if (s.trim()) { box.append(el("p", {}, inline(s))); l = null; }
  });
  return box;
}

/* ---- practice: its own numbers, only in memory, no way out */
function startPractice() { real = { data }; data = pdata = empty(); save(); at = { s: "home" }; render(); }
function endPractice() { if (!real) return; ({ data } = real); real = null; try { window.localStorage.removeItem(PKEY); } catch (e) { /* nothing there */ } absorb(data, readStore()); if (!data.draft) data.draft = newest(); at = { s: "home" }; render(); }
$("endpractice").addEventListener("click", endPractice);
function inventRest(id, part) {
  if (!practice()) return;
  const t = test(id), bell = () => (Math.random() + Math.random() + Math.random() - 1.5) / 0.5, m = id === "T2" ? P.MODEL.pull_n : P.MODEL.stick_n;
  for (let i = 0; i < 60; i++) {
    const b = board(id, part), l = nextLine(id, part, b); if (!l) break;
    const v = Object.assign({}, context(id, part), l.set), w = m[v.soil_kind] || [null, 10, 60], mid = KG(w[0] || (w[1] + w[2]) / 2), lim = num(v.limit_kg), kg = Math.max(0.1, mid * (l.set.anchor === "plough" ? 0.75 : 1) * (1 + 0.2 * bell())), held = kg >= lim, r = {};
    t.columns.forEach(c => { r[c.name] = c.scope === "same" ? v[c.name] || "" : ""; }); Object.assign(r, l.set);
    Object.assign(r, { nr: nextNr(t, part, r), date: today(), place: "PRACTICE", note: "PRACTICE, invented", left_out: "no", entered: now(), asked: id === "T2" ? "spot " + spotNr(b) : "", row_id: newId(), peak_kg: Math.min(kg, lim).toFixed(2), stopped_by: held ? "limit" : id === "T2" ? (l.set.anchor === "dart" ? "nose_up" : "moved_120") : "moved" });
    if (id === "T2") { const dart = l.set.anchor === "dart"; if (dart && Math.random() < 0.08) Object.assign(r, { stopped_by: "not_in", peak_kg: "", slide_mm: "" }); else { r.slide_mm = held ? "20" : dart ? "90" : "1200"; r.peak5_kg = held ? r.peak_kg : (r.peak_kg * (dart ? 0.95 : 0.5)).toFixed(2); } }
    rows(id).push(r);
  }
}
window.addEventListener("storage", e => { if (e.key === KEY && !practice()) { const d = readStore(); absorb(data, d); if (lacks(d)) save(); if (at.s === "home" || at.s === "sheet") render(true); } });
load(); render();
