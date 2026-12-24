/* Uses testkit/enter.html like somebody in the garden: a whole dart against plough (two soils, 40 pulls) and a whole stick test, on a phone
   390 px wide, as a file without internet, and once more inside a frame that forbids nearly everything. All numbers typed here are MADE UP and
   stay in a temporary folder. What the page says is held against analyse.py.
     node testkit/tests/enter_app_test.js [folder for pictures]        (needs node with playwright, and python3 with numpy) */
"use strict";
const { chromium } = require("playwright"), path = require("path"), fs = require("fs"), os = require("os"), assert = require("assert"), { execFileSync } = require("child_process");
const KIT = path.resolve(__dirname, ".."), PAGE = path.join(KIT, "enter.html"), SHOTS = process.argv[2], PY = process.env.PYTHON || "python3", TMP = fs.mkdtempSync(path.join(os.tmpdir(), "enter_app_"));
const text = async (f, q) => (await f.innerText(q)).replace(/\u00a0/g, " ").replace(/\s+/g, " ").trim(), has = async (f, q) => (await f.$(q)) !== null;
let no = 0;
async function shot(p, name, full) { if (SHOTS) { await p.waitForTimeout(650); await p.screenshot({ path: path.join(SHOTS, String(++no).padStart(2, "0") + "_" + name + ".png"), fullPage: !!full }); } }
/* no screen may be wider than the phone, and nothing to press may be smaller than 44 px */
async function fits(f, name) {
  const bad = await f.evaluate(() => {
    const o = [], w = document.documentElement.clientWidth;
    if (document.documentElement.scrollWidth > w) o.push("wider than the screen: " + document.documentElement.scrollWidth);
    document.querySelectorAll("button,input:not([type=checkbox]),select,summary,textarea").forEach(e => { const b = e.getBoundingClientRect(); if (!b.width) return; if (b.height < 44 || b.width < 44) o.push("too small: " + (e.id || e.textContent.slice(0, 20)) + " " + b.width.toFixed(0) + "x" + b.height.toFixed(0)); if (b.right > w + 1 || b.left < -1) o.push("outside: " + (e.id || e.textContent.slice(0, 20))); });
    document.querySelectorAll("button,p,h1,h2,b,td,th").forEach(e => { if (e.id !== "live" && e.scrollWidth > e.clientWidth + 1 && e.clientWidth && getComputedStyle(e).display !== "inline") o.push("text cut off: " + e.textContent.slice(0, 30)); });
    if (/[\u2013\u2014]/.test(document.body.innerText)) o.push("a long dash");
    if (/undefined|NaN|null|\[object|Infinity/.test(document.body.innerText)) o.push("broken words: " + /.{0,30}(undefined|NaN|null|\[object|Infinity).{0,30}/.exec(document.body.innerText)[0]);
    return o;
  });
  assert.deepStrictEqual(bad, [], name);
}
const keys = async (f, s) => { for (const c of String(s)) await f.tap(`[data-k="${c}"]`); };
async function number(f, s) { await keys(f, s); await f.tap("#go"); if (await has(f, "#msg:not([hidden])")) await f.tap("#go"); }

/* before the first try of a kind the page asks for the own guess, and shows no prediction yet */
async function guess(f) { if (await has(f, "#num")) { const t = await text(f, "#app"); assert(/Your own guess first/.test(t) && !/predict/i.test(t), t); await number(f, "2"); } }

/* one pull with dart or plough; p: {end, slide, n2, n1} */
async function pull(f, p) {
  await guess(f); await f.tap("#go");                                  /* it is drilled in, or it lies there */
  if (p.anchor === "dart") { await f.tap(`[data-opt="${p.end === "arms_short" ? 1 : p.end === "not_in" ? 2 : 0}"]`); }
  if (p.end === "arms_short") { await f.tap("#skip"); return; }
  if (p.end === "not_in") return;
  if (p.anchor === "dart") await number(f, "120");
  await f.tap("#go");                                                  /* the pull is over */
  await f.tap(`[data-v=${p.end}]`);
  if (p.anchor === "dart") await number(f, "3");                      /* the stick's tip */
  if (p.end !== "moved_120") await number(f, p.slide);
  await number(f, p.n2);
  if (p.slide > 50) { if (p.n1) await number(f, p.n1); else await f.tap("#go"); }
  if (p.anchor === "dart") await f.tap("[data-v=yes]");
}
let seed = 11; const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
function madeUpPull(anchor, soil) {
  const mid = soil === 1 ? { dart: 1.7, plough: 1.1 } : { dart: 3.6, plough: 2.2 }, kg = Math.round(20 * mid[anchor] * (0.75 + 0.5 * rnd())) / 20;
  if (anchor === "dart" && rnd() < 0.1) return { anchor, end: rnd() < 0.5 ? "not_in" : "arms_short" };
  if (kg >= 4) return { anchor, end: "limit", slide: 20, n2: "4" };
  return anchor === "dart" ? { anchor, end: "nose_up", slide: rnd() < 0.5 ? 40 : 90, n2: String(kg), n1: String(Math.round(18 * kg) / 20) } : { anchor, end: "moved_120", slide: 1200, n2: String(kg), n1: String(Math.round(10 * kg) / 20) };
}
function python(json, name) {
  const d = path.join(TMP, name); fs.mkdirSync(path.join(d, "in"), { recursive: true }); fs.writeFileSync(path.join(d, "in", "page.json"), json);
  execFileSync(PY, [path.join(KIT, "analyse.py"), "--data", path.join(d, "in"), "--out", path.join(d, "out"), "--no-figures"], { stdio: "pipe" });
  return JSON.parse(fs.readFileSync(path.join(d, "out", "results.json"), "utf8"));
}
const close = (a, b, w) => assert(Math.abs(a - b) <= 0.0051 || Math.abs(a - b) < 1e-7 * Math.abs(b), `${w}: page ${a}, analyse.py ${b}`);
async function home(f) { for (let i = 0; i < 6 && !(await has(f, "#nav_home")); i++) await f.tap("#back"); await f.tap("#nav_home"); }
async function copyOut(f) { await home(f); await f.tap("#nav_copy"); if (await f.isHidden("#out")) await f.tap("#show"); return f.inputValue("#out"); }

/* the whole stick test: 10 pulls, one of them spoiled and done again */
async function stick(f, p, tag) {
  await f.tap("#go_T9"); await fits(f, "T9 empty"); await f.tap("#go"); await fits(f, "soil");
  if (await has(f, "[data-soil='1']")) await f.tap("[data-soil='1']"); else { await f.fill("#place", "MADE UP garden"); await f.tap("[data-kind=bed_dug]"); }
  await fits(f, "setup"); await f.tap("#go"); assert(await has(f, "#box_stick_mm.bad"), "goes on without the thickness of the stick"); await f.fill("#f_stick_mm", "20"); await f.tap("#go");
  const kg = ["1.4", "1.9", "2.1", "1.75", "1.6", "2.05", "1.5", "3.2", "1.85", "1.7"], typed = [];
  for (let i = 0; i < 10; i++) {
    if (i) await f.tap("#go"); else await guess(f);                    /* the settings lead straight to the first pull */
    if (i === 3) {                                                     /* this one goes wrong */
      await f.tap("#go"); await f.tap("[data-v=moved]"); await number(f, "0.4"); await f.tap("#savespoil"); await fits(f, "spoil"); if (tag) await shot(p, tag + "_spoil"); await f.tap(".pick button");
      assert(/spoiled/i.test(await text(f, "#list li")), "the spoiled try is gone"); assert(/7 more pulls/.test(await text(f, "#left"))); await f.tap("#go");
    }
    if (i === 1) await fits(f, "T9 do"); await f.tap("#go"); if (i === 1) await fits(f, "T9 pick"); await f.tap("[data-v=moved]"); if (i === 1) await fits(f, "T9 number"); await number(f, kg[i]); if (i === 1) await fits(f, "T9 check"); await f.tap("#save"); typed.push(+kg[i]);
    const say = await text(f, "#say"); await fits(f, "T9 result " + i);
    if (i === 0) assert.strictEqual(say, "Your first pull holds 1.4 kg. We had predicted 0.9 to 5.6 kg. It lies inside. One pull proves nothing yet.");
    if (i === 4) { assert.strictEqual(say, "Your 5 pulls hold 1.4 to 2.1 kg. We had predicted 0.9 to 5.6 kg. So far the sum is right."); if (tag) await shot(p, tag + "_after5"); }
  }
  assert.strictEqual(await text(f, "#say"), "Your 10 pulls hold 1.4 to 3.2 kg. We had predicted 0.9 to 5.6 kg. The sum is right for this ground.");
  assert(/All 10 pulls are done/.test(await text(f, "#left"))); if (tag) await shot(p, tag + "_after10", true);
  return typed;
}
/* the whole T2 on two soils */
async function against(f, p, tag) {
  const order = {};
  await home(f); await f.tap("#go_T2"); await fits(f, "T2 empty"); if (tag) await shot(p, tag + "_T2_empty", true);
  for (const soil of [1, 2]) {
    if (soil === 1) await f.tap("#go"); else { await f.tap("details:last-child summary"); await f.tap("#othersoil"); }
    if (soil === 1 && await has(f, "[data-soil='1']")) await f.tap("[data-soil='1']"); else { if (await has(f, "#newsoil")) await f.tap("#newsoil"); await f.tap(soil === 1 ? "[data-kind=bed_dug]" : "[data-kind=loam_settled]"); }
    if (soil === 1) { await fits(f, "T2 setup"); await f.tap("#go"); assert(await has(f, "#box_limit_kg"), "goes on without the limit"); if (tag) await shot(p, tag + "_T2_setup"); await f.tap("#box_limit_kg button"); await f.tap("#go");
      await fits(f, "T2 gate"); await f.tap("#go", { force: true }); assert(await has(f, ".ticks"), "goes on without the ticks"); if (tag) await shot(p, tag + "_T2_gate"); for (const b of await f.$$(".ticks input")) await b.tap(); await f.tap("#go"); }
    order[soil] = [];
    for (let i = 0; i < 20; i++) {
      if (i) await f.tap("#go");
      const bar = await text(f, "#bar .t"), m = /^Spot (\d+), (dart|plough)$/.exec(bar); assert(m && +m[1] === i + 1, "the page asks for " + bar + " at pull " + (i + 1)); order[soil].push(m[2]);
      const q = madeUpPull(m[2], soil); if (i === 2 && soil === 1) { q.n1 = null; if (q.end === "not_in" || q.end === "arms_short" || q.slide <= 50) Object.assign(q, { end: q.anchor === "dart" ? "slid" : "moved_120", slide: q.anchor === "dart" ? 90 : 1200, n2: "1.5" }); }
      if (i === 0) { await fits(f, "T2 do"); if (tag) await shot(p, tag + "_T2_do" + soil); }
      await pull(f, q); await fits(f, "T2 check"); if (i === 1 && tag) await shot(p, tag + "_T2_check" + soil);
      await f.tap("#save"); await fits(f, "T2 result " + soil + "/" + i);
      if (tag && (i === 0 || i === 6 || i === 19)) await shot(p, tag + "_T2_soil" + soil + "_after" + (i + 1), i === 19);
      if (i === 12) assert(/^Dart against plough: 13 of 20 pulls, go on, the answer comes after pull 20\.$/.test(await text(f, "#versus")) && !(await has(f, "svg[aria-label^='Pulls of']")), "names a winner before all pulls are done");
    }
    for (let b = 0; b < 20; b += 4) assert.strictEqual(order[soil].slice(b, b + 4).filter(a => a === "dart").length, 2, "a block of four is not two and two");
    assert(/number 1 is still missing for 1 pull|number 1 still/i.test(await text(f, "#app")) || soil === 2, "the missing number 1 is not shown");
    if (soil === 1) {                                                  /* number 1 comes from the film later: no change, only filled in */
      await f.tap("#missing"); await fits(f, "number 1 later"); if (tag) await shot(p, tag + "_number1"); await number(f, "0.9"); await f.tap("#save"); assert(!(await has(f, "#missing"))); assert(!/put right later/i.test(await text(f, "#app")), "filling in an empty number counts as a change");
      await f.tap("#list li button"); await f.tap("#fix"); const old = await f.inputValue("#f_note"); assert.strictEqual(old, ""); await f.fill("#f_film", "IMG_0001"); await f.fill("#f_rope_dist_cm", "410"); await fits(f, "putting right"); await f.tap("#save"); if (await has(f, "#save")) await f.tap("#save");
      assert(/was 400 cm/.test(await text(f, "#app")), "the old number is not kept beside the new one"); if (tag) await shot(p, tag + "_changed"); await f.tap("#go");
    }
  }
  assert.notStrictEqual(order[1].join(), order[2].join(), "the same order twice");
  return order;
}
/* dry sand: the scoop is pulled too, 30 pulls in blocks of two of each, and the result names both comparisons */
async function sand(f, p) {
  await home(f); await f.tap("#go_T2"); await f.tap("#go"); await f.tap("[data-kind=sand_dry]"); await f.tap("#box_limit_kg button"); await f.tap("#go"); for (const b of await f.$$(".ticks input")) await b.tap(); await f.tap("#go");
  const order = [];
  for (let i = 0; i < 30; i++) {
    if (i) await f.tap("#go");
    const m = /^Spot (\d+), (dart|plough|scoop)$/.exec(await text(f, "#bar .t")); assert(m && +m[1] === i + 1, "dry sand, pull " + (i + 1)); order.push(m[2]);
    if (m[2] === "scoop" && order.filter(a => a === "scoop").length === 1) { await fits(f, "scoop"); assert(/The scoop/.test(await text(f, "#app"))); await shot(p, "sand_scoop"); }
    const kg = { dart: 0.6, plough: 1.5, scoop: 3 }[m[2]] + Math.round(4 * rnd()) / 20;
    await pull(f, m[2] === "dart" ? { anchor: "dart", end: "nose_up", slide: 40, n2: String(kg) } : { anchor: m[2], end: "moved_120", slide: 1200, n2: String(kg), n1: "0.5" }); await f.tap("#save");
  }
  for (let b = 0; b < 30; b += 6) for (const a of ["dart", "plough", "scoop"]) assert.strictEqual(order.slice(b, b + 6).filter(x => x === a).length, 2, "a block of six is not two of each");
  await fits(f, "dry sand done"); await shot(p, "sand_done", true); const t = await text(f, "#app"); assert(/All 30 pulls are done/.test(t) && /The scoop holds more than the dart/.test(t) && /main question 2/.test(t), t);
  const py = python(await copyOut(f), "sand"), js = await f.evaluate(() => analyseRows(data.rows).R.T2.compare.map(c => [c.other, c.numbers[1].winner]));
  assert.deepStrictEqual(js, py.results.T2.compare.map(c => [c.other, c.numbers[1].winner])); assert.strictEqual(js.length, 2);
  assert.deepStrictEqual(await f.evaluate(() => [...new Set(data.rows.T2.filter(r => r.stopped_by === "moved_120").map(r => String(r.slide_mm)))]), ["1200"], "a pull over 120 cm is not written down as 1200 mm");
  /* begun before the scoop was in the plan: the drawn order stays, the scoop comes at the end */
  const late = await f.evaluate(() => { KEPT = { read: () => null, write: () => {} };      /* the store of an older page: it does not know the newer plan */
    const k = Object.keys(data.plan)[0]; data.plan[k] = { order: Array.from({ length: 20 }, (_, i) => i % 2), names: ["Dart", "Plough"] }; return plan("T2", "", board("T2", "")).order; });
  assert(late.length === 30 && late.slice(20).every(i => i === 2) && late[1] === 1, "an old order is lost");
}
/* what the page shows against what analyse.py says about the text that was copied out */
async function compare(f, json, name) {
  const py = python(json, name), js = await f.evaluate(() => analyseRows(data.rows));
  assert(!py.notes.some(n => /check code|NOT USED/.test(n)), py.notes.join("\n"));
  const p9 = py.results.T9[0], j9 = js.R.T9[0]; assert.strictEqual(j9.verdict, p9.verdict); close(j9.size.median, p9.size.median, "stick, middle"); close(j9.size.sd, p9.size.sd, "stick, spread"); assert.strictEqual(j9.x.length, 10);
  assert.strictEqual(js.R.T2.groups.length, py.results.T2.groups.length);
  py.results.T2.groups.forEach((g, i) => { const h = js.R.T2.groups[i]; assert.strictEqual(h.anchor, g.anchor); assert.strictEqual(h.n, 10); assert.strictEqual(g.n, 10); assert.strictEqual(h.number, g.number); g.x.forEach((v, k) => close(h.x[k], v, g.anchor + " pull " + k)); close(h.size.median, g.size.median, g.anchor + ", middle"); if (g.want) { assert.strictEqual(h.want.verdict, g.want.verdict); assert.strictEqual(h.want.wrong, g.want.wrong); } });
  py.results.T2.compare.forEach((c, i) => c.numbers.forEach((q, k) => { const h = js.R.T2.compare[i].numbers[k]; assert.strictEqual(h.winner, q.winner); close(h.test.p, q.test.p, "chance"); close(h.test.more, q.test.more, "pairs"); }));
  return py;
}

(async () => {
  const browser = await chromium.launch(), errors = [];
  const open = async (o, w) => { const c = await browser.newContext(Object.assign({ viewport: { width: w || 390, height: 760 }, deviceScaleFactor: 1.5, isMobile: true, hasTouch: true, offline: true, acceptDownloads: true }, o)), p = await c.newPage(); p.setDefaultTimeout(6000); p.on("pageerror", e => errors.push(e.stack)); p.on("request", r => { if (!/^(file|blob|data|about):/.test(r.url())) errors.push("asks the internet for " + r.url()); }); return [c, p]; };
  let last = "";
  try {
    /* 1. as a file on the phone, no internet */
    const [c1, p1] = await open({ permissions: ["clipboard-read", "clipboard-write"] });
    await p1.goto("file://" + PAGE); await fits(p1, "home"); await shot(p1, "home_empty", true);
    await stick(p1, p1, "stick"); const order = await against(p1, p1, "phone");
    await home(p1); await fits(p1, "home full"); await shot(p1, "home_full", true);
    await p1.reload(); assert.strictEqual(await p1.evaluate(() => total()), 51, "tries are lost after closing the page");
    await p1.tap("#nav_sheet"); await fits(p1, "sheet"); await shot(p1, "sheet"); await shot(p1, "sheet_full", true);
    const code = await text(p1, "#code"), json = await copyOut(p1); await fits(p1, "copy"); await shot(p1, "copy");
    const py = await compare(p1, json, "file"); assert.strictEqual(JSON.parse(json).check, code);
    const T2 = JSON.parse(json).rows.T2; assert.deepStrictEqual(T2.slice(0, 20).map(r => r.anchor), order[1]); T2.forEach((r, i) => { assert.strictEqual(r.asked, "spot " + (i % 20 + 1)); assert(/^\d{4}-\d\d-\d\d \d\d:\d\d$/.test(r.entered)); });
    await p1.tap("#copy"); await p1.waitForFunction(() => /^Copied/.test(document.querySelector("#told").textContent)); assert.strictEqual(JSON.parse(await p1.evaluate(() => navigator.clipboard.readText())).check, code);
    const [d] = await Promise.all([p1.waitForEvent("download"), p1.tap("#file")]); assert.strictEqual(JSON.parse(fs.readFileSync(await d.path(), "utf8")).check, code);
    await p1.selectOption("#whatsel", "text"); const words = (await p1.inputValue("#out")); assert(words.includes(code) && words.includes("Order drawn by the page") && /spoiled: /.test(words) && /was 400 cm/.test(words)); if (SHOTS) fs.writeFileSync(path.join(SHOTS, "logbook.txt"), words);
    await p1.selectOption("#whatsel", "T9"); assert.strictEqual((await p1.inputValue("#out")).trim().split("\n").length, 12);
    /* a changed number gives another check code, and analyse.py says so */
    const forged = JSON.parse(json); forged.rows.T2[4].peak_kg = "3.9"; assert(python(JSON.stringify(forged), "forged").notes.some(n => /check code/.test(n)), "a changed file is not noticed");
    /* reading in twice adds nothing, practice cannot come in */
    assert.deepStrictEqual(await p1.evaluate(s => readIn(s), json), { n: 0, old: 51, fixed: 0 });
    assert.deepStrictEqual(await p1.evaluate(s => { const d = JSON.parse(s); d.rows = { T9: [Object.assign({}, d.rows.T9[0], { row_id: "practice-1" })] }; return readIn(JSON.stringify(d)); }, json), { n: 0, old: 0, fixed: 0 });
    /* 2. practice never touches the real numbers */
    await p1.tap("#nav_home"); await p1.tap("details summary"); await p1.tap("#practice"); await fits(p1, "practice"); await shot(p1, "practice_home");
    const before = await p1.evaluate(() => localStorage.getItem("grappstar_testkit_1"));
    await p1.tap("#go_T2"); await p1.tap("#go"); await p1.tap("[data-kind=sand_damp]"); await p1.tap("#box_limit_kg button"); await p1.tap("#go"); for (const b of await p1.$$(".ticks input")) await b.tap(); await p1.tap("#go"); await p1.tap("#back"); await p1.tap("#invent"); await fits(p1, "practice T2"); await shot(p1, "practice_T2");
    await home(p1); await p1.tap("#nav_copy"); assert(!(await has(p1, "#out")) && !(await has(p1, "#copy")), "practice numbers can be copied"); await p1.tap("#endpractice");
    assert.strictEqual(await p1.evaluate(() => localStorage.getItem("grappstar_testkit_1")), before); assert.strictEqual(await p1.evaluate(() => total()), 51);
    await c1.close();

    /* 3. numbers of the older page are still readable, on 360 px */
    const [c2, p2] = await open({}, 360);
    await p2.addInitScript(() => { if (!localStorage.getItem("grappstar_testkit_1")) localStorage.setItem("grappstar_testkit_1", JSON.stringify({ rows: { T9: [1, 2, 3].map(i => ({ date: "2026-12-26", place: "MADE UP", soil_no: "1", soil_kind: "loam_settled", stick_mm: "25", deep_mm: "100", limit_kg: "20", nr: String(i), peak_kg: String(7 + i), stopped_by: "moved", left_out: "no", odd_ok: "", row_id: "old" + i })) }, same: { T9: { soil_no: "1", soil_kind: "loam_settled", stick_mm: "25", deep_mm: "100", limit_kg: "20" } }, part: {} })); });
    await p2.goto("file://" + PAGE); assert.strictEqual(await p2.evaluate(() => total()), 3); await fits(p2, "360 home"); await p2.tap("#go_T9"); await fits(p2, "360 T9"); assert(/^Your 3 pulls hold 8.0 to 10 kg/.test(await text(p2, "#say"))); assert(/MADE UP/.test(await (async () => { await home(p2); await p2.tap("#nav_sheet"); await fits(p2, "360 sheet"); return text(p2, "#madeup"); })()));
    await c2.close();

    /* 3b. the second main question */
    const [c4, p4] = await open({}, 360); await p4.goto("file://" + PAGE); const kept = seed; await sand(p4, p4); seed = kept; await c4.close();   /* the later parts keep their own numbers */

    /* 4. inside a frame that allows scripts and nothing else */
    const [c3, p3] = await open({}), frame = path.join(TMP, "frame.html");
    fs.writeFileSync(frame, `<!doctype html><meta name=viewport content="width=device-width"><style>body{margin:0}iframe{border:0;width:100vw;height:100vh;display:block}</style><iframe sandbox="allow-scripts" allow="clipboard-write" srcdoc="${fs.readFileSync(PAGE, "utf8").replace(/&/g, "&amp;").replace(/"/g, "&quot;")}"></iframe>`);
    await p3.goto("file://" + frame); const f = p3.frames()[1]; await f.waitForSelector("#nav_home");
    assert.strictEqual(await f.evaluate(() => canStore), false); assert(/CANNOT KEEP YOUR NUMBERS/.test(await text(f, "#notkept"))); await shot(p3, "frame_home");
    await stick(f, p3); await against(f, p3); await home(f);
    assert(/51 tries not copied yet/.test(await text(f, "#notkept")));
    await f.tap("#nav_sheet"); await fits(f, "frame sheet"); const j3 = await copyOut(f); await compare(f, j3, "frame");
    for (const q of ["#file", "#send", "#choose"]) assert(!(await has(f, q)), q + " is offered in a frame where it cannot work");
    await f.tap("#copy"); await f.waitForFunction(() => document.querySelector("#told").textContent !== ""); last = await text(f, "#told"); assert(/^Copied: 51 tries|Copying is not allowed here/.test(last)); await shot(p3, "frame_copy", true);
    /* a new day: the page starts empty, the copied text goes back in */
    await p3.reload(); const g = p3.frames()[1]; await g.waitForSelector("#nav_copy"); await g.tap("#nav_copy"); await g.fill("#paste", j3); await g.tap("#readgo"); assert(/^51 tries read in/.test(await text(g, "#told2"))); assert.strictEqual(await g.evaluate(() => checkCode(data.rows)), JSON.parse(j3).check);
   
    await c3.close();
    assert.deepStrictEqual(errors, []);
    console.log("enter.html as an app: all good. Two whole stick tests and two whole dart against plough, the same results as analyse.py. In the frame: " + last);
  } catch (e) { console.error(e); if (SHOTS) for (const c of browser.contexts()) for (const p of c.pages()) await p.screenshot({ path: path.join(SHOTS, "fail.png") }).catch(() => {}); console.error(errors.slice(0, 5)); process.exitCode = 1; } finally { await browser.close(); fs.rmSync(TMP, { recursive: true, force: true }); }
})();
