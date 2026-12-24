/* Every page that keeps something a student typed: does it survive fast reloads, a visit in which localStorage is blind, and a blocked store?
   node testkit/tests/keep_twice_test.js      about half a minute, needs playwright. All numbers in here are MADE UP and stay in the test browser. */
const { chromium } = require("playwright"), fs = require("fs"), path = require("path"), assert = require("assert"), ROOT = path.join(__dirname, "..", "..");
const K = fs.readFileSync(path.join(ROOT, "testkit/tools/keep_twice.js"), "utf8").trim();
const wire = { type: async (p, i) => { if (!i) for (let k = 0; k < 40 && !(await p.$("[data-t]")); k++) await p.keyboard.press("ArrowRight"); const b = p.locator("[data-t]"); await b.first().waitFor({ timeout: 4000 }); await b.nth(i).check({ force: true }); }, key: null, count: t => Object.values(t.t || {}).filter(Boolean).length, n: 2 };
const PAGES = [
  { file: "testkit/enter.html", key: "grappstar_testkit_1", n: 3, ready: () => typeof total === "function", type: p => p.evaluate(() => { rows("T9").push({ row_id: newId(), date: "2027-01-01", place: "MADE UP", soil_no: "1", soil_kind: "loam_settled", stick_mm: "20", deep_mm: "100", limit_kg: "20", nr: String(rows("T9").length + 1), peak_kg: "8.4", stopped_by: "tip", left_out: "no", note: "MADE UP" }); save(); }), count: t => ((t.rows || {}).T9 || []).length, seen: p => p.evaluate(() => total()) },
  { file: "docs/next_version/anchor_tests/results/ENTER_PULLS.html", key: "garden_pulls_v1", n: 3, type: p => p.evaluate(() => { const w = document.querySelector("#which button"); if (!$("whichBox").hidden && w) w.click(); $("kg").value = "5"; $("f").requestSubmit(); }), count: t => (t.rows || []).length, seen: p => p.evaluate(() => S.rows.length) },
  { file: "docs/learn/judges/judges.html", key: "judge-practice-1", n: 3, type: p => p.evaluate(() => { const o = Object.keys(B.own)[0]; S.own[o] = (S.own[o] || "") + "x"; save(); }), count: t => Math.max(0, ...Object.values(t.own || {}).map(x => x.length)), seen: p => p.evaluate(() => Math.max(0, ...Object.values(S.own).map(x => x.length))) },
  { file: "docs/learn/practice/index.html", key: "grappstar.practice.1", n: 3, type: p => p.evaluate(() => { const q = QUESTIONS[0].id; rec(q).own += "x"; save(); }), count: t => Math.max(0, ...Object.values(t.q || {}).map(x => (x.own || "").length)), seen: p => p.evaluate(() => (S.q[QUESTIONS[0].id] || { own: "" }).own.length) },
  ...["docs/build/wire_guide_launcher.html", "docs/student/4_LATER_motor_side/7_Wire_the_launcher.html", "kedge/pack_v37/wire_guide.html", "kedge/pack_v38/wire_guide.html"].map(f => Object.assign({ file: f }, wire)),
  { file: "base/print_sets/BUILD_IN_3D.html", key: "b3d", n: 2, text: true },
];
const slow = p => p.waitForTimeout(120);
(async () => {
  const b = await chromium.launch({ args: ["--use-gl=swiftshader"] }), only = process.argv[2]; let bad = 0;
  for (const P of PAGES.filter(x => !only || x.file.includes(only))) {
    const html = fs.readFileSync(path.join(ROOT, P.file), "utf8"); assert(html.includes(K), P.file + ": has not the newest keep_twice.js"); assert(!/localStorage\.(getItem\((KEY|'b3d')\)|setItem\((KEY|'b3d'),)/.test(html.replace(K, "")), P.file + ": still writes past it");
    if (P.text) { console.log("text only  " + P.file); continue; }
    const key = P.key || /"key":"([^"]+)"/.exec(html)[1], U = "file://" + path.join(ROOT, P.file), res = [];
    const visit = async (tries, blind) => {                                    /* type n things, reload (blind = localStorage answers nothing in that visit), save once more, reload: nothing may be missing */
      const c = await b.newContext({ viewport: { width: 390, height: 800 } }), p = await c.newPage(), errs = []; p.on("pageerror", e => errs.push(String(e))); await p.goto(U); await slow(p); for (let i = 0; i < P.n; i++) await P.type(p, i); await slow(p);
      const db = () => p.evaluate(k => new Promise(y => { const q = indexedDB.open("keep_twice:" + k, 1); q.onsuccess = () => { const g = q.result.transaction("s").objectStore("s").get("a"); g.onsuccess = () => { q.result.close(); y(g.result ? JSON.parse(g.result.t) : {}); }; }; }), key);
      for (let r = 0; r < tries; r++) { if (blind && r === 0) await p.addInitScript(() => { const g = Storage.prototype.getItem; Storage.prototype.getItem = function (k) { return /_try|#try/.test(k) ? g.call(this, k) : null; }; }); await p.reload(); await slow(p); const got = P.count(await db()); if (got < P.n) bad++; if (P.seen) { const s = await P.seen(p); if (s < P.n) { bad++; res.push("page shows " + s); } } res.push(got); }
      if (P.seen) { await P.type(p, P.n); await slow(p); await p.reload(); await slow(p); const g = P.count(await db()); if (g !== P.n + 1) { bad++; res.push("after one more: " + g); } }
      assert.deepStrictEqual(errs, [], P.file); await c.close();
    };
    await Promise.all([visit(8), visit(8), visit(8), visit(2, true)]); console.log((bad ? "LOST       " : "kept       ") + P.file + "   " + res.join(" ")); 
  }
  await b.close(); assert.strictEqual(bad, 0, bad + " times something was missing"); console.log("nothing lost");
})().catch(e => { console.error(String(e.stack).slice(0, 900)); process.exit(1); });
