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
  const T2 = [], T9 = [], T0 = made.T0.slice(0, pick([0, 3, 9, 16])), kind = pick(["bed_dug", "loam_settled", "sand_dry", "sand_damp", "lawn_hard", "other"]), lim = pick([4, 8]), mid = pick([0.6, 1.5, 3.5, 6]);
  for (const a of k % 4 ? ["dart", "plough"] : ["dart", "plough", "scoop"]) for (let i = 0, n = pick([1, 2, 4, 5, 10, 27]); i < n; i++) {
    const kg = Math.max(0.05, mid * (0.5 + rnd())), end = kg >= lim ? "limit" : pick(["nose_up", "slid", "moved_120", "broke", a === "dart" ? "not_in" : "slid", a === "dart" ? "arms_short" : "slid"]), none = end === "not_in" || end === "arms_short", slide = end === "moved_120" ? 600 : pick([10, 40, 50, 51, 120, ""]), p = Math.min(kg, lim).toFixed(1);
    T2.push({ date: "2000-01-0" + pick([1, 2]), soil_no: "1", soil_kind: kind, anchor: a, leg: a === "dart" ? "on" : "none", rope_height_cm: "40", rope_dist_cm: "300", limit_kg: String(lim), nr: String(i + 1), peak5_kg: none || rnd() < 0.05 ? "" : slide !== "" && slide <= 50 ? p : (p * pick([0.5, 0.9, 1])).toFixed(2), peak_kg: none ? "" : p, stopped_by: end, slide_mm: none ? "" : String(slide), came_free: pick(["yes", "no", ""]), left_out: rnd() < 0.08 ? "yes" : "no", why_left_out: "MADE UP", row_id: k + a + i });
  }
  for (let i = 0, n = pick([1, 3, 10, 12]); i < n; i++) T9.push({ date: "2000-01-01", soil_no: String(pick([1, 1, 2])), soil_kind: kind, stick_mm: pick(["20", "25", "40"]), deep_mm: pick(["100", "90"]), limit_kg: "20", nr: String(i + 1), peak_kg: rnd() < 0.05 ? "MADE UP" : (mid * 2 * (0.5 + rnd())).toFixed(2), stopped_by: pick(["moved", "moved", "moved", "limit"]), left_out: "no", row_id: "s" + k + i });
  hold({ T0, T2, T9 }, "random " + k);
}
console.log("The sums of enter.html are the same as in analyse.py: " + compared + " values compared.");
