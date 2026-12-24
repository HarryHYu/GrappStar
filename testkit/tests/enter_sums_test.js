/* Holds every sum of enter.html against analyse.py, on the MADE UP files and on many small random series of its own.
     node testkit/tests/enter_sums_test.js            (needs node, and python3 with numpy; no browser) */
"use strict";
const fs = require("fs"), path = require("path"), vm = require("vm"), os = require("os"), assert = require("assert"), { execFileSync } = require("child_process");
const KIT = path.resolve(__dirname, ".."), page = fs.readFileSync(path.join(KIT, "enter.html"), "utf8"), PY = process.env.PYTHON || "python3";
const take = (a, b) => page.slice(page.indexOf(a), page.indexOf(b));
const box = vm.createContext({ TextEncoder, console });
vm.runInContext(take("const SCHEMA = ", "const SKETCH = ") + take("const G = P.G;", "/* What the page says and asks") + "\nthis.api = { SCHEMA, analyseRows, checkCode, conclude, allCounted };", box);
const { SCHEMA, analyseRows, checkCode, conclude, allCounted } = box.api;

function csvRows(text) {
  const [h, ...l] = text.trim().split("\n").map(x => x.split(","));
  return l.map(v => Object.fromEntries(h.map((k, i) => [k, v[i] || ""])));
}
/* a and b have to be the same, wherever analyse.py has a number. Keys that only one side has are named in SKIP */
const SKIP = new Set(["weibull", "tolerance", "points", "xy", "rod_text", "stick", "bad"]);
let compared = 0;
function sameAs(py, js, where) {
  if (py === null || py === undefined) { assert(js === null || js === undefined || js === false, `${where}: analyse.py has nothing, the page has ${JSON.stringify(js)}`); return; }
  if (typeof py === "number") { compared++; const tol = /T2.*(\.x\.\d+|winch\.\d+\.n)$/.test(where) ? 0.0051 : Math.max(1e-7, 1e-7 * Math.abs(py)); assert(typeof js === "number" && Math.abs(js - py) <= tol, `${where}: analyse.py ${py}, page ${js}`); return; }
  if (Array.isArray(py)) { assert(Array.isArray(js) && js.length === py.length, `${where}: ${py.length} against ${js && js.length}`); py.forEach((v, i) => sameAs(v, js[i], `${where}.${i}`)); return; }
  if (typeof py === "object") { Object.keys(py).forEach(k => { if (SKIP.has(k)) return; const j = k in js ? js[k] : js[String(parseFloat(k))]; sameAs(py[k], j, `${where}.${k}`); }); return; }
  compared++; assert.strictEqual(js === undefined ? null : js, py, where);
}
function analysePy(rows, name) {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), "sums_"));
  fs.mkdirSync(path.join(d, "in")); fs.writeFileSync(path.join(d, "in", "all.json"), JSON.stringify({ kit: "grappstar_testkit", check: checkCode(rows), rows }));
  execFileSync(PY, [path.join(KIT, "analyse.py"), "--data", path.join(d, "in"), "--out", path.join(d, "out"), "--no-figures"], { stdio: "pipe" });
  const r = JSON.parse(fs.readFileSync(path.join(d, "out", "results.json"), "utf8"));
  fs.rmSync(d, { recursive: true });
  assert(!r.notes.some(n => /check code/.test(n)), name + ": the check codes differ: " + r.notes);
  return r;
}
function hold(rows, name) {
  const py = analysePy(rows, name), js = JSON.parse(JSON.stringify(analyseRows(JSON.parse(JSON.stringify(rows)))));
  assert.strictEqual(js.madeUp, py.made_up);
  assert.strictEqual(js.bad.length, py.notes.filter(n => /NOT USED/.test(n)).length, name + ": not the same lines left out");
  assert.deepStrictEqual(JSON.parse(JSON.stringify({ without: conclude(analyseRows(rows).R), with: conclude(analyseRows(allCounted(rows)).R) })), py.results.ends, name + ": other answers with or without the spoiled tries"); delete py.results.ends;
  Object.keys(py.results).forEach(t => { const j = js.R[t]; sameAs(py.results[t], j, name + " " + t); });
  return py;
}
/* the values of places in T2 come as pairs */
const made = {};
for (const t of SCHEMA.tests) made[t.id] = csvRows(fs.readFileSync(path.join(__dirname, "made_up", "MADE_UP_" + t.file + ".csv"), "utf8"));
hold(made, "made_up");
for (const t of SCHEMA.tests) hold({ [t.id]: made[t.id] }, "only " + t.id);

/* random series: few pulls, limits, misses, ties, bad cells, other sticks. A fixed seed, so a failure comes again */
let seed = 7; const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; }, pick = l => l[Math.floor(rnd() * l.length)];
for (let k = 0; k < 40; k++) {
  const T2 = [], T9 = [], T0 = made.T0.slice(0, pick([0, 3, 9, 16])), kind = pick(["bed_dug", "loam_settled", "sand_dry", "sand_damp", "lawn_hard", "other"]), lim = 4, mid = pick([0.6, 1.5, 3.5, 6]);
  for (const a of k % 4 ? ["dart", "plough"] : ["dart", "plough", "scoop"]) for (let i = 0, n = pick([1, 2, 4, 5, 10, 27]); i < n; i++) {
    const kg = Math.max(0.05, mid * (0.5 + rnd())), end = kg >= lim ? "limit" : pick(["nose_up", "slid", "moved_120", "broke", a === "dart" ? "not_in" : "slid", a === "dart" ? "arms_short" : "slid"]), none = end === "not_in" || end === "arms_short", slide = end === "moved_120" ? 600 : pick([10, 40, 50, 51, 120, ""]), p = Math.min(kg, lim).toFixed(1);
    T2.push({ date: "2000-01-0" + pick([1, 2]), soil_no: "1", soil_kind: kind, anchor: a, leg: a === "dart" ? "on" : "none", rope_height_cm: "40", rope_dist_cm: "300", limit_kg: String(lim), nr: String(i + 1), peak5_kg: none || rnd() < 0.05 ? "" : slide !== "" && slide <= 50 ? p : (p * pick([0.5, 0.9, 1])).toFixed(2), peak_kg: none ? "" : p, stopped_by: end, slide_mm: none ? "" : String(slide), came_free: pick(["yes", "no", ""]), left_out: rnd() < 0.08 ? "yes" : "no", why_left_out: "MADE UP", row_id: k + a + i });
  }
  for (let i = 0, n = pick([1, 3, 10, 12]); i < n; i++) T9.push({ date: "2000-01-01", soil_no: String(pick([1, 1, 2])), soil_kind: kind, stick_mm: pick(["20", "25", "40"]), deep_mm: pick(["100", "90"]), limit_kg: "20", nr: String(i + 1), peak_kg: rnd() < 0.05 ? "MADE UP" : (mid * 2 * (0.5 + rnd())).toFixed(2), stopped_by: pick(["moved", "moved", "moved", "limit"]), left_out: "no", row_id: "s" + k + i });
  const S3 = [], S5 = [], S6 = [], S7 = [], out = () => rnd() < 0.08 ? "yes" : "no", base = i => ({ date: "2000-01-01", soil_no: "1", soil_kind: kind, row_id: "q" + k + i, left_out: out(), why_left_out: "MADE UP" }); let id = 0;
  for (const tip of ["short", "long"]) for (let i = 0, n = pick([0, 2, 3, 5]); i < n; i++) S3.push(Object.assign(base(id++), { rover_kg: pick(["2", "3", "5", ""]), tip, nr: String(i + 1), guess: "2", depth_cm: "5", stopped: "stood", peak_kg: pick([1, 1.8, 2.5, 3, 4, 4.2]), ended: "moved" }));
  const good = rnd(); for (const [p, h] of [["0.6", "no"], ["0.9", "no"], ["1.5", "no"], ["0.9", "yes"]]) for (let i = 0, n = pick([3, 3, 7, 13, 14]) - (k % 9 === 0); i < n; i++) S5.push(Object.assign(base(id++), { press_kg: p, hole: h, nr: String(i + 1), guess: rnd() < 0.2 ? "" : "3", depth_cm: String(pick([2, 3.5, 10])), line: pick(["loose", "loose", "wound"]), turning_g: pick(["", "90", "210"]), key: pick(["off", "stuck"]), peak_kg: rnd() < good ? "3" : pick(["0.4", "1.5", "1.9"]), ended: "moved" }));
  for (let i = 0, n = pick([0, 5, 10, 12, 20]); i < n; i++) S6.push(Object.assign(base(id++), { ground: "sand", nr: String(i + 1), guess: "5", nose: rnd() < 0.62 ? "yes" : "no" }));
  const help = pick([1, 1.3, 1.5, 2.2]); for (let r = 1, n = pick([3, 8, 9, 16]); r <= n; r++) for (const w of ["blocked", "turning"]) if (rnd() > 0.04) S7.push(Object.assign(base(id++), { material: pick(["salt", "salt", "salt", "salt", "salt", "sand"]), friction_g: k % 3 ? "80" : "", wheels: w, round: String(r), nr: String(r), guess: "200", cup_g: String(Math.round((w === "blocked" ? help : 1) * (150 + 60 * rnd()) * pick([1, 1, 1, 1, 1, 1, 1, 1, 1, 4]))) }));
  const S8 = [], S9 = []; for (let r = 1, n = pick([2, 3, 5, 7]); r <= n; r++) for (const w of ["smooth", "ribs"]) if (rnd() > 0.05) S8.push(Object.assign(base(id++), { wheels: w, round: String(r), nr: String(r), guess: "3", way_cm: String(pick(w === "ribs" ? [6, 7.5, 9, 2] : k % 5 ? [0, 2, 4, 7] : [9, 10])) }));
  const b9 = pick([0.5, 0.8, 0.95]); for (const s of ["air30", "hand", "coins", "coins30", "air100"].slice(0, pick([1, 2, 3, 4, 5]))) for (let i = 0, n = pick([2, 3, 4, 6, 8, 9, 10, 12]); i < n; i++) S9.push(Object.assign(base(id++), { material: "salt", start: s, nr: String(i + 1), guess: "5", bite: rnd() < b9 ? "yes" : pick(["upside", "slid"]) }));
  /* the drill: every ground has its own hardness, so that all doors come up, then the lines of the second visit, whole and half */
  const S2 = [], soft = pick([0.1, 0.25, 0.6, 1, 1.6]), hand = pick([0.2, 0.3, 1]); for (const [part, L, c] of [["first", [["ordinary", 150, 45], ["ordinary", 150, 45, "wrong"], ["ordinary", 150, 20], ["ordinary", 1000, 45], ["bed", 150, 45], ["bed", 150, 20], ["bed", 1000, 45]], [3, 3, 3, 3, 2, 0]], ["repeat", [["ordinary", 150, 45], ["ordinary", 150, 45, "wrong"], ["ordinary", 50, 20], ["ordinary", 90, 20], ["ordinary", 1000, 45], ["bed", 1000, 45], ["bed", 150, 45], ["ordinary", 70, 20]], [0, 0, 5, 10, 10, 4]]]) for (const [g, p, l, w] of L) for (let i = 0, n = pick(c), damp = pick(["dry", "dry", "moist", "watered", "soaked", ""]); i < n; i++) { const d = Math.round(26 * soft * (p === 1000 ? 1.8 : p < 100 ? 0.8 : 1) * (g === "bed" ? 1.5 : 1) * (w ? hand : 1) * (0.5 + rnd())); S2.push(Object.assign(base(id++), { part, dents: "two", wet: i > 2 ? "watered" : damp, ground: g, push_g: String(p), lean_deg: String(l), turned: w || pick(["right", ""]), nr: String(i + 1), guess: "2", mm10: String(Math.round(d / 3)), mm20: String(Math.round(d / 2)), mm40: String(d), pull_kg: pick(["", "", "0", "0.4", "2.75", "3"]), going: d > 20 ? pick(["yes", "yes", "no"]) : "" })); }
  hold({ T0, T2, T9, S2, S3, S5, S6, S7, S8, S9 }, "random " + k);
}
console.log("The sums of enter.html are the same as in analyse.py: " + compared + " values compared.");
