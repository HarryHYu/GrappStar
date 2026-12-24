/* The small tests (S1 kitchen table, S2 drill by hand, S3 small screw, S4 winch rescue) in enter.html, on a phone 390 px wide, tapped as a thumb would.
     node testkit/tests/small_tests_test.js [folder for pictures]
   Needs playwright with Chromium, and python3 with numpy for reading the copied text back. All numbers typed here are MADE UP. */
"use strict";
const { chromium } = require("playwright"), path = require("path"), fs = require("fs"), os = require("os"), assert = require("assert"), { execFileSync } = require("child_process");
const KIT = path.resolve(__dirname, ".."), PAGE = "file://" + path.join(KIT, "enter.html"), SHOTS = process.argv[2], PY = process.env.PYTHON || "python3", KEY = "grappstar_testkit_1";
let no = 0, checks = 0; const ok = (x, w) => { checks++; assert(x, w); }, is = (a, b, w) => { checks++; assert.strictEqual(a, b, w); };

(async () => {
  const b = await chromium.launch(), errs = [];
  const phone = async () => { const c = await b.newContext({ viewport: { width: 390, height: 760 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, offline: true }), p = await c.newPage(); p.setDefaultTimeout(6000); p.on("pageerror", e => errs.push(e.stack)); await p.goto(PAGE); return [c, p]; };
  const has = async (p, q) => (await p.$(q)) !== null, txt = async (p, q) => (await p.innerText(q)).replace(/\u00a0/g, " ");
  const shot = async (p, n, full) => { if (SHOTS) await p.screenshot({ path: path.join(SHOTS, "s" + String(++no).padStart(2, "0") + "_" + n + ".png"), fullPage: !!full }); };
  const fits = async (p, w) => is(JSON.stringify(await p.evaluate(() => {
    const o = [], W = document.documentElement.clientWidth; if (document.documentElement.scrollWidth > W) o.push("wider than the screen");
    document.querySelectorAll("button,input:not([type=checkbox]),select,summary,textarea").forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.height < 44 || r.width < 44)) o.push("small: " + e.outerHTML.slice(0, 70)); if (r.right > W + 1) o.push("outside: " + e.outerHTML.slice(0, 70)); });
    document.querySelectorAll("svg text").forEach(e => { const r = e.getBoundingClientRect(); if (r.width && !e.closest(".sketch") && (r.right > W || r.left < 0)) o.push("chart: " + e.textContent); });
    const m = /.{0,30}(undefined|NaN|null|\[object|Infinity|[\u2013\u2014]).{0,30}/.exec(document.body.innerText); if (m) o.push("words: " + m[0]); return o;
  })), "[]", w);
  const number = async (p, v) => { for (const c of String(v)) await p.tap(`[data-k="${c}"]`); await p.tap("#go"); };
  const home = async p => { for (let i = 0; i < 9 && !(await has(p, "#nav_home")); i++) await p.tap("#back"); await p.tap("#nav_home"); };
  /* rows put in by hand, as if they had been typed: to look at many verdicts quickly */
  const fill = (p, id, list, same) => p.evaluate(([id, list, same]) => { data = empty(); data.rows[id] = list.map((r, i) => Object.assign({ date: "2000-01-01", place: "MADE UP", nr: String(i + 1), left_out: "no", row_id: "t" + i }, r)); Object.assign(data.same, { [id]: same }); form = null; data.draft = null; at = { s: "test", id, part: (same && same._part) || "" }; render(); }, [id, list, same]);
  const cup = (shape, g, how, extra, material) => g.map(v => ({ material: material || "salt", tin_l: "30", tin_w: "20", tin_d: "5", shape, extra: extra || "none", guess: "100", cup_g: String(v), how: ["plate", "block"].includes(shape) ? "" : how || "dug" }));
  const wrong = mm => bite("ordinary", 150, 45, mm).map(r => Object.assign(r, { turned: "wrong" }));
  const bite = (ground, push, lean, mm, part) => mm.map(d => ({ part: part || "first", dents: "two", ground, push_g: String(push), lean_deg: String(lean), guess: "2", mm10: String(Math.round(d / 3)), mm20: String(Math.round(d / 2)), mm40: String(d), going: d > 20 ? "yes" : "" }));
  const screw = (tip, kg, ended, rover) => kg.map((v, i) => ({ soil_no: "1", soil_kind: "loam_settled", rover_kg: rover || "3", tip, guess: "4", depth_cm: "9", stopped: "stood", peak_kg: String(v), ended: (ended || [])[i] || "moved" }));

  let [c, p] = await phone();
  /* ---- 1. the first page: the three small tests, and the two places */
  ok(/Test cart/.test(await txt(p, "#app")) && /Winch rescue/.test(await txt(p, "#app")), "places for cart and winch"); ok(await p.evaluate(p_ => [...document.querySelectorAll(".door")].every(a => a.href.startsWith("file:") && a.href.endsWith("/results/ENTER_PULLS.html")) && document.querySelectorAll(".door").length === 2), "no door to the garden pull test"); ok(fs.existsSync(path.join(KIT, "../docs/next_version/anchor_tests/results/ENTER_PULLS.html")) || !fs.existsSync(path.join(KIT, "../docs/next_version")), "the door leads nowhere");
  await fits(p, "home"); await shot(p, "home");
  /* the stop kilos are the first line of every test and every part */
  for (const [id, parts] of await p.evaluate(() => SCHEMA.tests.map(t => [t.id, t.parts.map(x => x[0])]))) for (const part of parts.length ? parts : [""]) {
    await p.evaluate(([id, part]) => { at = { s: "test", id, part }; render(); }, [id, part]);
    ok(await p.evaluate(() => document.getElementById("app").firstElementChild.id === "kilos"), id + part + ": stop kilos are not the first line"); ok(/^Stop|^No pull/.test(await txt(p, "#kilos")), id + part);
  }
  /* no prediction of a small test before an own guess */
  for (const id of ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "T2", "T9"]) { await p.evaluate(id => { at = { s: "test", id, part: "" }; render(); }, id); ok(!/predicted|we predict|expect/i.test(await p.evaluate(() => document.getElementById("app").textContent)), id + " shows a prediction before the guess"); await fits(p, id); }

  /* ---- 2. S1 as a thumb does it, with the phone locked half way */
  await home(p); await p.tap("#go_S1"); await shot(p, "S1_start"); await p.tap("#go");
  await p.selectOption("#f_material", "salt");
  for (const [k, v] of [["tin_l", "34"], ["tin_w", "20"]]) await p.fill("#f_" + k, v);
  await p.evaluate(() => { Object.defineProperty(document, "visibilityState", { value: "hidden", configurable: true }); document.dispatchEvent(new Event("visibilitychange")); });
  await p.evaluate(() => KEPT.done()); await p.reload(); await p.tap("#go_S1"); await p.tap("#go"); is(await p.inputValue("#f_tin_l"), "34", "half typed settings are lost"); is(await p.inputValue("#f_tin_w"), "20");
  await p.fill("#f_tin_d", "5"); await p.fill("#f_friction_g", "80"); await fits(p, "S1 setup"); await shot(p, "S1_setup", true); await p.tap("#go");
  const G = { "Scoop": 150, "Plough": 140, "Plate": 260, "Block": 30 }, seen = {};
  for (let i = 0; i < 20; i++) {
    const lab = await p.evaluate(() => data.draft.v._label);
    if (!seen[lab]) {
      ok(/Your own guess first/.test(await txt(p, "#app")), lab + " asks for no guess"); ok(!/predicted/.test(await txt(p, "#app")));
      if (i === 0) { await fits(p, "S1 guess"); await shot(p, "S1_guess");
        await p.tap("[data-k='1']"); await p.tap("[data-k='2']"); await p.evaluate(() => { document.dispatchEvent(new Event("visibilitychange")); Object.defineProperty(document, "visibilityState", { value: "hidden", configurable: true }); document.dispatchEvent(new Event("visibilitychange")); }); await p.evaluate(() => KEPT.done());
        await p.reload(); await p.tap("#resume"); is(await p.inputValue("#num"), "12", "a half typed number is lost when the phone is locked"); await p.tap("[data-k='0']"); await p.tap("#go"); }
      else await number(p, 100);
    } else ok(!/Your own guess first/.test(await txt(p, "#app")), "asks twice for a guess");
    seen[lab] = (seen[lab] || 0) + 1;
    if (i === 0) { await fits(p, "S1 do"); await shot(p, "S1_do"); } await p.tap("#go");
    if (i === 1) { await number(p, 900); ok(await has(p, "#msg:not([hidden])"), "900 g is not asked"); is(await p.evaluate(() => data.draft.v.cup_g), "900"); for (let k = 0; k < 3; k++) await p.tap("[data-k=del]"); }
    await number(p, G[lab] + i % 3);
    if (await has(p, "[data-v=dug]")) await p.tap("[data-v=dug]");
    if (i === 0) { await fits(p, "S1 check"); await shot(p, "S1_check"); } await p.tap("#save");
    if (i === 0) { ok(/too few pulls/.test(await txt(p, "#verdict"))); await fits(p, "S1 one"); await shot(p, "S1_first", true); const s = await txt(p, "#app"), others = Object.keys(G).filter(k => k !== lab); ok(!others.some(k => new RegExp(k + "[^.]{0,20}had predicted").test(s))); is((s.match(/had predicted/g) || []).length <= 2, true, "shows more than one prediction"); }
    if (i < 19) await p.tap("#go");
  }
  is(Object.values(seen).join(), "5,5,5,5"); await fits(p, "S1 end"); await shot(p, "S1_end", true);
  const ord = await p.evaluate(() => rows("S1").map(r => r.shape)); for (let i = 0; i < 20; i += 4) is(new Set(ord.slice(i, i + 4)).size, 4, "a round without every piece");
  ok(/about 5(\.\d)? kg/.test(await txt(p, "#app")), "no kg for the big one"); await p.tap("#second"); await p.tap("#go"); ok(/(Small|Flat) scoop/.test(await txt(p, "#app"))); await number(p, 60); await p.tap("#go"); await number(p, 55); await p.tap("[data-v=slid]"); await p.tap("#save"); await p.tap("#go");

  /* ---- 3. an outside number asks once, and only once */
  await p.evaluate(() => { data.draft.i = 2; data.draft.v.cup_g = ""; data.draft.warn = null; render(); }); await number(p, 1200); ok(await has(p, "#msg:not([hidden])")); await p.tap("#go"); ok(!(await has(p, "#num")), "asks twice");

  /* ---- 4. every verdict of S1 */
  const S1 = async (list, re, more, name) => { await fill(p, "S1", list, { material: list[list.length - 1].material }); ok(re.test(await txt(p, "#verdict")), name + ": " + await txt(p, "#verdict")); if (more) ok(more.test(await txt(p, "#app")), name + ": " + await txt(p, "#app")); await fits(p, name); };
  await S1(cup("scoop", [150, 160]), /too few pulls/, null, "S1 few");
  await S1(cup("scoop", [150, 160, 170]), /digs in\./, /about 5\.3 kg/, "S1 digs");
  await S1(cup("scoop", [180, 192, 204], "dug", "none", "sand"), /digs in\./, /about 5\.3 kg/, "S1 digs in sand");
  await S1(cup("scoop", [40, 45, 50]), /digs too little/, /not clearly better than the block/, "S1 weak");
  await S1(cup("scoop", [10, 12, 15]), /slides/, /too light to bite/, "S1 slides by grams");
  await S1(cup("scoop", [70, 80, 90], "slid"), /slides/, null, "S1 slides by eye");
  await S1(cup("scoop", [10, 12, 15, 11, 12], "slid"), /slides/, /Scoop with a screw/, "S1 the screw comes"); ok(!/^All/.test(await txt(p, "#left")), "says done, but the screw is still to do");
  await S1(cup("scoop", [10, 12, 15, 11, 12], "slid").concat(cup("scoop", [9, 12, 14], "slid", "screw")), /with a screw: slides/, /Do not print it/, "S1 screw slides"); await shot(p, "S1_slides", true);
  await S1(cup("scoop", [10, 12, 15, 11, 12], "slid").concat(cup("scoop", [100, 120, 140], "dug", "screw")), /with a screw: digs in/, /needs its coins/, "S1 screw digs");
  await S1(cup("scoop", [100, 100, 100]).concat(cup("plough", [140, 140, 140])), /Plough: digs in/, /rival's shape is better/, "S1 plough");
  await S1(cup("scoop", [150, 150, 150]).concat(cup("small", [60, 60, 60])), /Small scoop: digs in/, /may calculate up/, "S1 cubed"); await S1(cup("scoop", [100, 100, 100]).concat(cup("small", [60, 60, 60])), /digs in/, /may not calculate up/, "S1 not cubed");
  await S1(cup("plate", [240, 250, 260]), /middle 250 g/, null, "S1 plate");
  await fill(p, "S1", cup("scoop", [150, 160, 170]).map(r => Object.assign(r, { guess: "" })), { material: "salt" }); ok(!/90 to 220/.test(await p.evaluate(() => document.getElementById("app").textContent)) && /Type your own guess/.test(await txt(p, "#say")), "prediction without a guess");

  /* ---- 5. S2 by thumb, then every door */
  await p.evaluate(() => { data = empty(); at = { s: "home" }; render(); }); await p.tap("#go_S2"); await p.tap("#go"); await p.tap("#box_dents button >> nth=0"); await p.evaluate(() => { data.plan[planKey("S2", "first", board("S2", "first").v)] = { order: [0, 0, 0, 1, 2, 3, 1, 2, 3, 1, 2, 3, 4, 5, 6, 7, 4, 5, 6, 7, 4, 5, 6, 7], drawn: "x", names: board("S2", "first").lines.map(l => l.label) }; }); await p.tap("#go");
  await p.tap("[data-k='5']"); await p.tap("#go"); ok(/0 to 3/.test(await txt(p, "#msg")), "5 of 3"); await p.tap("[data-k=del]"); await number(p, 2); await fits(p, "S2 do"); await shot(p, "S2_do"); await p.tap("#go"); await number(p, 6); await number(p, 14); await shot(p, "S2_40"); await number(p, 25); await p.tap("[data-v=yes]"); await fits(p, "S2 check"); await p.tap("#save");
  ok(/Yes: past 2 cm/.test(await txt(p, "#say")) && /Too few tries/.test(await txt(p, "#verdict"))); await fits(p, "S2 one"); await shot(p, "S2_first", true);
  ok(await p.evaluate(() => { const l = board("S2", "first").lines.map(x => x.label); return l.length === 8 && !l.some(x => /^Ordinary ground, 300/.test(x)) && l.some(x => /WRONG WAY/.test(x)); }), "24 tries like the sheet"); await p.tap("#go"); await p.tap("#go"); await number(p, 30); ok(!(await has(p, "[data-v=yes]")), "stops asking after 2 cm"); await number(p, 32); await number(p, ""); ok(/Type the number/.test(await txt(p, "#msg")), "40 turns can be left out"); await number(p, 33); await p.tap("[data-v=no]"); await p.tap("#save"); ok(/In between/.test(await txt(p, "#say")));
  const all = (o, w) => wrong([2, 3, 4]).concat(bite("ordinary", 150, 45, o[0]), bite("ordinary", 150, 20, o[1]), bite("ordinary", 1000, 45, o[2]), bite("bed", 1000, 45, o[3]), w || []), Y = [30, 30, 30], N = [3, 4, 5];
  const S2 = async (list, re, name, part) => { await fill(p, "S2", list, { dents: "two", _part: part || "first" }); ok(re.test(await txt(p, "#verdict")), name + ": " + await txt(p, "#verdict")); await fits(p, name); };
  await S2(all([Y, [30, 30], Y, Y]), /Too few/, "S2 few"); await S2(all([[30, 30, 4], [30, 30, 4], Y, Y]), /Door YES/, "S2 yes"); await shot(p, "S2_yes", true);
  await S2(all([[30, 4, 4], Y, Y, Y]), /Door HALF/, "S2 half"); await S2(all([N, N, N, N]), /Door NO/, "S2 no"); await shot(p, "S2_no", true); await S2(all([N, N, N, [3, 3, 14]]), /Door HALF/, "S2 half, one of them 14 mm"); await S2(all([N, N, N, [3]]), /Too few/, "S2 no is not sure yet"); await S2(all([Y, Y, N, N]), /does not fit together/, "S2 check");
  await S2(all([Y, Y, Y, Y]).slice(3), /Too few/, "S2 yes without the wrong way"); await S2(wrong([25, 26, 27]).concat(all([Y, Y, Y, Y]).slice(3)), /your hand pushed it in/, "S2 the hand did it"); await shot(p, "S2_hand", true); await S2(wrong([18, 19, 20]).concat(all([Y, Y, Y, Y]).slice(3)), /Door YES/, "S2 one cm deeper");
  await S2(all([N, N, Y, Y], bite("bed", 150, 45, Y).concat(bite("bed", 150, 20, Y))), /road A/, "S2 road A"); await S2(all([N, N, Y, Y], bite("bed", 150, 45, N)), /road B/, "S2 road B");
  const ten = k => Array.from({ length: 10 }, (_, i) => i < k ? 30 : 5), again = (a, z) => bite("ordinary", 150, 45, ten(a), "repeat").concat(bite("ordinary", 150, 20, ten(z), "repeat"));
  await S2(all([Y, Y, Y, Y], again(5, 7)), /held ten times/, "S2 held", "repeat"); await S2(all([Y, Y, Y, Y], again(8, 4)), /Under 5 of 10/, "S2 fell", "repeat");

  /* ---- 6. S3 by thumb, then every verdict */
  await p.evaluate(() => { data = empty(); at = { s: "home" }; render(); }); await p.tap("#go_S3"); await p.tap("#go"); await p.tap("[data-kind=loam_settled]"); await p.tap("#go"); ok(await p.evaluate(() => at.s === "setup"), "does not ask for the rover"); await p.locator("#box_rover_kg button", { hasText: "3 kg" }).tap(); await fits(p, "S3 rover"); await shot(p, "S3_rover"); await p.tap("#go"); await number(p, 4); ok(/Press with 0.9 kg/.test(await txt(p, "#app")), "push of the rover"); await shot(p, "S3_do"); ok(/Stop at 5 kg/.test(await txt(p, "#app"))); await p.tap("#go"); await p.tap("[data-v=stood]"); await number(p, 6); await p.tap("#go"); await p.tap("[data-v=limit]"); await number(p, "5"); await p.tap("#save");
  ok(/Too few/.test(await txt(p, "#verdict")) && /0 to 1.5 kg/.test(await txt(p, "#say"))); ok(/short point, screw 2/.test(await txt(p, "#go"))); await fits(p, "S3 one"); await shot(p, "S3_first", true);
  const S3 = async (list, re, name) => { await fill(p, "S3", list, { soil_no: "1", soil_kind: "loam_settled", rover_kg: list[0].rover_kg }); ok(re.test(await txt(p, "#verdict")), name + ": " + await txt(p, "#verdict")); await fits(p, name); };
  await S3(screw("short", [3, 3, 3.9], [], "5"), /Not passed/, "S3 a 5 kg rover needs 4 kg"); await S3(screw("short", [4, 4.1, 1], [], "5"), /^Passed\. Print/, "S3 5 kg"); await S3(screw("short", [1.8, 1.9, 1], [], "2"), /^Passed\. Print/, "S3 2 kg");
  await S3(screw("short", [3, 3]), /Too few/, "S3 few"); await S3(screw("short", [2.5, 3, 1]), /^Passed\. Print/, "S3 passed"); await S3(screw("short", [2.4, 3, 1]), /three with the long point/, "S3 long next"); ok(/Next: long point, screw 1/.test(await txt(p, "#go")));
  await p.evaluate(() => { data.ready.S3 = "x"; }); await p.tap("#go"); await number(p, 2); ok(/Stop at 3 kg/.test(await txt(p, "#app")), "long point stops at 3 kg"); await S3(screw("short", [1, 1, 1]).concat(screw("long", [3, 3, 2.5], ["limit"])), /Passed with the long point/, "S3 long passed"); await S3(screw("short", [1, 1, 1]).concat(screw("long", [3, 3, 2.4])), /Stop here/, "S3 a second chance needs 3 of 3"); await S3(screw("short", [1, 1, 1]).concat(screw("long", [1, 2, 3])), /Stop here/, "S3 stop"); await shot(p, "S3_stop", true);

  /* ---- 6a. the first hour by thumb: the order of the sheet, then ten more. Drops. The wheel test in whole rounds */
  await p.evaluate(() => { data = empty(); at = { s: "home" }; render(); }); await p.tap("#go_S5"); await p.tap("#go"); await p.tap("[data-kind=loam_settled]"); const seq = [];
  for (let i = 0; i < 14; i++) { const v = await p.evaluate(() => [data.draft.v.press_kg, data.draft.v.hole, data.draft.v._guessed]); seq.push(v[0] + (v[1] === "yes" ? "h" : "")); if (!v[2]) await number(p, 5); if (!i) { await fits(p, "S5 do"); await shot(p, "S5_do"); } await p.tap("#go"); await number(p, 4); await p.tap("[data-v=loose]"); if (i === 1) { is(await txt(p, "#go"), "Not measured"); await p.tap("#go"); } else await number(p, 90); await p.tap("[data-v=off]"); await p.tap("#go"); const kg = v[0] === "0.9" && v[1] === "no" ? 3 : 1; await p.tap(kg === 3 ? "[data-v=limit]" : "[data-v=moved]"); await number(p, kg); await p.tap("#save");
    if (!i) { ok(/predicted 2.4 cm/.test(await txt(p, "#say")) && /Finish the twelve/.test(await txt(p, "#verdict"))); await fits(p, "S5 one"); await shot(p, "S5_first", true); } if (i === 11) { ok(/Ten more with 0.9 kg, 0 are done/.test(await txt(p, "#verdict")), await txt(p, "#verdict")); await fits(p, "S5 twelve"); await shot(p, "S5_twelve", true); } if (i < 13) await p.tap("#go"); }
  is(seq.join(), "0.6,0.9,1.5,0.6,0.9,1.5,0.6,0.9,1.5,0.9h,0.9h,0.9h,0.9,0.9"); ok(/2 are done/.test(await txt(p, "#verdict")));
  const hour = (k, h, l) => l.map((v, i) => ({ soil_no: "1", soil_kind: "loam_settled", press_kg: k, hole: h || "no", nr: String(i + 1), guess: "3", depth_cm: "4", line: "loose", turning_g: "210", key: "stuck", peak_kg: String(v), ended: v === 3 ? "limit" : "moved" })), S5 = async (a, b9, c9, re, name) => { await fill(p, "S5", hour("0.6", "", a).concat(hour("0.9", "", b9), hour("1.5", "", [1, 1, 1]), hour("0.9", "yes", c9)), { soil_no: "1", soil_kind: "loam_settled" }); ok(re.test(await txt(p, "#verdict")), name + ": " + await txt(p, "#verdict")); await fits(p, name); };
  const O3 = [0, 0, 0], X10 = n => Array.from({ length: 10 }, (_, i) => i < n ? 3 : 1); await S5(O3, [3, 3, 0].concat(X10(8)), O3, /8 of 10 held 2.5 kg/, "S5 go"); ok(/^All/.test(await txt(p, "#left")) || !(await has(p, "#go")) || !/Next/.test(await txt(p, "#go"))); await S5([2, 2, 0].concat(X10(7)), O3, O3, /Only 7 of 10 held 1.8 kg: a 2 kg rover cannot/, "S5 cannot"); await S5(O3, O3, [3, 3, 3], /with the hole\. Ten more/, "S5 ten with the hole"); await S5(O3, O3, O3, /Drop the small screw/, "S5 drop"); ok(/key stuck 12 times/.test(await txt(p, "#app")) && /motor is too weak/.test(await txt(p, "#app"))); await shot(p, "S5_drop", true); await S5(O3, [2, 2, 0], O3, /wheel test first/, "S5 wheel"); await S5(O3, [0, 2, 3], O3, /no rule/, "S5 mixed");
  await p.evaluate(() => { data = empty(); at = { s: "home" }; render(); }); await p.tap("#go_S6"); await p.tap("#go"); await p.locator("#box_ground button").first().tap(); await p.tap("#go"); await number(p, 6); for (let i = 0; i < 20; i++) { await p.tap("#go"); await p.tap(`[data-v=${i % 10 < 6 ? "yes" : "no"}]`); await p.tap("#save"); if (!i) { await fits(p, "S6 one"); await shot(p, "S6_first", true); } if (i === 9) ok(/6 of the first 10\. Ten more drops, and 15/.test(await txt(p, "#verdict"))); if (i < 19) await p.tap("#go"); } ok(/only 12 of 20, 15 of 20 were needed/.test(await txt(p, "#verdict")), await txt(p, "#verdict")); await fits(p, "S6 twenty");
  const drop = k => Array.from({ length: 10 }, (_, i) => ({ ground: "sand", guess: "5", nose: i < k ? "yes" : "no" })); await fill(p, "S6", drop(5), { ground: "sand" }); ok(/dead/.test(await txt(p, "#verdict"))); await fill(p, "S6", drop(7), { ground: "sand" }); ok(/Ten more/.test(await txt(p, "#verdict"))); await fill(p, "S6", drop(7).concat(drop(8)), { ground: "sand" }); ok(/Passed: nose first in 15 of 20/.test(await txt(p, "#verdict"))); await fill(p, "S6", drop(8), { ground: "sand" }); ok(/Passed/.test(await txt(p, "#verdict")));
  await p.evaluate(() => { data = empty(); at = { s: "home" }; render(); }); await p.tap("#go_S7"); await p.tap("#go"); await p.selectOption("#f_material", "salt"); await p.fill("#f_friction_g", "80"); await fits(p, "S7 setup"); await p.tap("#go"); const first = [];
  for (let i = 0; i < 18; i++) { const v = await p.evaluate(() => [data.draft.v.wheels, data.draft.v.round, data.draft.v._guessed]); first.push(v[1] + v[0][0]); if (!v[2]) await number(p, 200); if (!i) { await fits(p, "S7 do"); await shot(p, "S7_do"); } await p.tap("#go"); if (i === 5) { await p.tap("#spoilnow"); await p.locator(".pick button", { hasText: "thread came off" }).tap(); await p.tap("#go"); continue; } await number(p, v[0] === "blocked" ? 320 + i : 150 + i); await p.tap("#save"); if (!i) { await fits(p, "S7 one"); await shot(p, "S7_first", true); } if (i < 17) await p.tap("#go"); }
  is(first.join(), "1t,1b,2t,2b,3t,3b,4b,4t,5b,5t,6t,6b,7b,7t,8b,8t,9t,9b", "a spoiled pull does not bring a whole new round"); ok(/Turning wheels really help/.test(await txt(p, "#verdict")), await txt(p, "#verdict")); ok(/Wheel share, turning: 0\.\d\d/.test(await txt(p, "#app"))); await fits(p, "S7 end"); await shot(p, "S7_end", true);
  const wh = l => l.flatMap((q, i) => ["blocked", "turning"].map(w => ({ material: "salt", friction_g: "85", wheels: w, round: String(i + 1), guess: "200", cup_g: String(w === "blocked" ? Math.round(100 * q) : 100) }))), S7 = async (l, re, name) => { await fill(p, "S7", wh(l), { material: "salt", friction_g: "85" }); ok(re.test(await txt(p, "#verdict")), name + ": " + await txt(p, "#verdict")); await fits(p, name); };
  await S7([2, 2], /2 are whole/, "S7 few"); await S7(Array(8).fill(1.1), /We were wrong/, "S7 low"); await S7([1.4, 1.4, 1.4, 1.4, 1.4, .9, .9, .9], /eight more rounds/, "S7 more"); ok(/8 of 16|Next/.test(await txt(p, "#app")) && await p.evaluate(() => board("S7", "").goal === 32)); await S7([2, 2, 2, 2, 2, .9, .9, .9], /Not shown\. Either/, "S7 open"); await S7([7, 2, 2, 2, 2, 2, 2, 2], /650 g/, "S7 over");

  /* ---- 6b. S4 by thumb, then every verdict */
  await p.evaluate(() => { data = empty(); at = { s: "home" }; render(); }); await p.tap("#go_S4"); await p.tap("#go"); await p.tap("[data-kind=sand_dry]"); await number(p, 1); await fits(p, "S4 do"); await shot(p, "S4_do"); ok(/Stop at 2.5 kg/.test(await txt(p, "#app"))); await p.tap("#go"); await number(p, 3); ok(/over the stop of 2.5/.test(await txt(p, "#msg"))); await p.tap("#go"); await number(p, 4); await number(p, 0); await p.tap("[data-v=hand]"); await p.tap("#save");
  ok(/Your hand pushes/.test(await txt(p, "#verdict")) && /Next: Line tied/.test(await txt(p, "#go"))); await fits(p, "S4 cure"); await shot(p, "S4_cure", true);
  const pull = (kind, l) => l.map(([c, s]) => ({ soil_no: "1", soil_kind: "sand_dry", kind, guess: "2", peak_kg: "1.5", cart_cm: String(c), slip_cm: String(s), gave: "nothing" })), S4 = async (list, re, name, next) => { await fill(p, "S4", pull("tied", [[0, 0]]).concat(pull("floor", [[50, 0]]), pull("free", list)), { soil_no: "1", soil_kind: "sand_dry" }); ok(re.test(await txt(p, "#verdict")), name + ": " + await txt(p, "#verdict")); ok(next.test(await txt(p, "#go")), name + ": " + await txt(p, "#go")); await fits(p, name); };
  const O = [50, 2], X = [10, 2]; await S4([O, O, O, O], /Too few/, "S4 few", /Wheels free/); await S4([O, O, O, O, X], /It works: 4 of 5/, "S4 works", /./); await S4([O, O, O, X, [50, 12]], /Five more/, "S4 open", /Wheels free/); await S4([O, O, X, X, X], /does not work/, "S4 fails", /./); await S4([O, O, O, X, X, O, O, O, O, O], /It works: 8 of 10/, "S4 ten", /./); await shot(p, "S4_works", true);

  ok(!/axles|locked/.test(await p.evaluate(() => document.getElementById("app").textContent)), "old rows of the winch sheet"); ok(/front LEFT corner/.test(await p.evaluate(() => document.getElementById("app").textContent)) && /slowly back until the line is loose/.test(await p.evaluate(() => document.getElementById("app").textContent)), "the hand and the stop of the winch sheet"); ok(/^Stop at 5 kg/.test(await txt(p, "#kilos"))); await fill(p, "S4", pull("tied", [[0, 0]]).concat(pull("locked", [[0, 0]]).map(r => Object.assign(r, { peak_kg: "5" }))), { soil_no: "1", soil_kind: "sand_dry" }); ok(/Over 5 kg, did not move/.test(await txt(p, "#app")));

  /* ---- 6d. spoiled: before or after the number, and every answer with and without */
  await p.evaluate(() => { const old = data; data = empty(); data.gone = {}; Object.keys(old.drafts).forEach(k => { data.gone[k] = 1; }); data.same.T9 = { soil_no: "7", soil_kind: "bed_dug", stick_mm: "20", deep_mm: "100", limit_kg: "15" }; data.ready.T9 = "x"; at = { s: "test", id: "T9", part: "" }; render(); });
  ok(/The cord slips off/.test(await p.evaluate(() => document.getElementById("trouble").textContent)) && /Two people read two numbers/.test(await p.evaluate(() => document.getElementById("trouble").textContent)), "rules when something goes wrong");
  const here = () => p.evaluate(() => rows("T9").filter(r => r.soil_no === "7")); await p.tap("#go"); ok(!(await has(p, "#spoilnow"))); await number(p, 2); await fits(p, "spoil in the middle"); await p.tap("#spoilnow"); await p.tap("#back"); ok(await p.evaluate(() => at.s === "try"), "back from the reasons"); await p.tap("#spoilnow"); await shot(p, "spoil_before", true); await p.locator(".pick button", { hasText: "Slipped:" }).tap();
  let s9 = (await here())[0]; is([s9.left_out, s9.spoiled_when, s9.peak_kg].join(), "yes,before,"); ok(/no number/.test(await txt(p, "#list"))); await p.tap("#go"); await p.tap("#go"); await p.tap("[data-v=moved]"); await number(p, 2); ok(await has(p, "#spoilnow") || await has(p, "#savespoil")); await p.tap("#savespoil"); await p.locator(".pick button", { hasText: "Stopped, rain" }).tap(); s9 = (await here())[1]; is([s9.left_out, s9.spoiled_when, s9.peak_kg].join(), "yes,after,2");
  await p.evaluate(() => { at = { s: "sheet" }; render(); }); ok(!/cannot be used/.test(await txt(p, "#app")), "a try that was spoiled before the number counts as a broken line"); await fits(p, "sheet with spoiled");
  const T = (g, sp) => g.map(v => ({ soil_no: "1", soil_kind: "bed_dug", stick_mm: "20", deep_mm: "100", limit_kg: "15", peak_kg: String(v), stopped_by: "moved" })).concat(sp.map(v => ({ soil_no: "1", soil_kind: "bed_dug", stick_mm: "20", deep_mm: "100", limit_kg: "15", peak_kg: String(v), stopped_by: "moved", left_out: "yes", why_left_out: "x", spoiled_when: "after" }))), bed = { soil_no: "1", soil_kind: "bed_dug", stick_mm: "20", deep_mm: "100", limit_kg: "15" };
  await fill(p, "T9", T([2, 2.1, 2.2, 2.1, 2], [2.1]), bed); ok(/With them the answer stays the same/.test(await txt(p, "#both")) && /Spoiled: 1, after the number was seen/.test(await txt(p, "#both")));
  await fill(p, "T9", T([2, 2.1, 2.2, 2.1, 2], [14, 14, 14, 14, 14, 14, 14, 14]), bed); ok(/^Open: /.test(await txt(p, "#say")) && /with them "the sum is wrong"/.test(await txt(p, "#both")), await txt(p, "#both")); await fits(p, "T9 open"); await shot(p, "T9_open", true);
  const sp1 = cup("scoop", [5, 6, 7, 5, 6, 7], "slid", "none", "sugar").map(r => Object.assign(r, { left_out: "yes", why_left_out: "x", spoiled_when: "after" })); await fill(p, "S1", sp1.concat(cup("scoop", [150, 160, 170], "dug", "none", "sugar")), { material: "sugar" }); ok(/^Open/.test(await txt(p, "#verdict")) && /with them "slides"/.test(await txt(p, "#both")), await txt(p, "#both")); await p.evaluate(() => { at = { s: "sheet" }; render(); }); ok(/OPEN/.test(await txt(p, "#table")) && /OPEN|Open/.test(await p.evaluate(() => textSheet())));

  /* ---- 6c. wet fingers, one hand, screen on, no net */
  await p.evaluate(() => { data = empty(); Object.assign(same("S2"), { dents: "two" }); data.ready.S2first = "x"; at = { s: "home" }; render(); }); await p.tap("#go_S2"); await p.tap("#go"); await number(p, 2); ok(await has(p, "#back2")); const r2 = await p.$eval("#back2", e => { const r = e.getBoundingClientRect(); return [r.width, r.height, r.top / innerHeight]; }); ok(r2[0] >= 44 && r2[1] >= 44 && r2[2] > 0.8, "no way back for the thumb");
  await p.tap("#back2"); ok(/Your own guess/.test(await txt(p, "#app"))); await number(p, ""); await p.tap("#go"); await number(p, 25); await number(p, 26); await number(p, 27); await p.tap("[data-v=yes]"); await fits(p, "back below"); await shot(p, "back_below");
  const had = await p.evaluate(() => rows("S2").length); await p.evaluate(() => { tapGap = 5000; }); const at_ = await p.$eval("#save", e => { const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }); await p.touchscreen.tap(...at_); await p.touchscreen.tap(...at_); is(await p.evaluate(() => at.s), "test", "a double tap on save jumps over the result"); is(await p.evaluate(() => rows("S2").length), had + 1, "saved twice"); await p.evaluate(() => { tapGap = 0; }); await p.tap("#go"); is(await p.evaluate(() => at.s), "try");
  ok(!/https?:\/\/(?!www\.w3\.org|claude\.ai\/artifact\/)/.test(fs.readFileSync(path.join(KIT, "enter.html"), "utf8").replace(/<meta[^>]*>/g, "")), "the page wants the net");

  /* ---- 7. everything out, through a chat, and in again: on another phone and in analyse.py */
  const rowsAll = { S1: cup("scoop", [150, 160, 170]).concat(cup("flat", [10, 12, 9], "slid")), S2: all([Y, Y, Y, Y]), S3: screw("short", [2.5, 3, 1]) };
  const json = await p.evaluate(r => { data = empty(); Object.keys(r).forEach(t => { data.rows[t] = r[t].map((x, i) => Object.assign({ date: "2000-01-01", place: "MADE UP, a \"{\" in it", nr: String(i + 1), left_out: "no", row_id: t + i }, x)); }); at = { s: "sheet" }; render(); return everything(); }, rowsAll);
  await fits(p, "results"); await shot(p, "results", true); const code = await txt(p, "#code"), logbook = await p.evaluate(() => textSheet()); ok(/DIGS|digs in/.test(logbook) && /Door YES/.test(logbook) && /Print the slide/.test(logbook)); await p.tap("#photo"); await fits(p, "photo");
  const chat = "Here are my numbers {from today}:\n\n```json\n" + json + "\n```\nIs that good?";
  const [c2, q] = await phone(); await q.tap("#nav_copy"); if (!(await q.$eval("#readin", e => e.open))) await q.tap("#readin summary"); await q.fill("#paste", chat); await q.tap("#readgo"); ok(/24 tries read in/.test(await txt(q, "#told2")), await txt(q, "#told2"));
  await q.tap("#nav_sheet"); is(await txt(q, "#code"), code, "another check code after the chat"); await c2.close();
  const d = fs.mkdtempSync(path.join(os.tmpdir(), "small_")); fs.mkdirSync(d + "/in"); fs.writeFileSync(d + "/in/chat.txt", chat);
  execFileSync(PY, [path.join(KIT, "analyse.py"), "--data", d + "/in", "--out", d + "/out", "--no-figures"], { stdio: "pipe" }); const r = JSON.parse(fs.readFileSync(d + "/out/results.json", "utf8")).results; fs.rmSync(d, { recursive: true });
  is(r.S1[0].shapes.find(x => x.shape === "scoop").verdict, "digs"); is(r.S1[0].shapes.find(x => x.shape === "flat").verdict, "slides"); is(r.S2.door, "yes"); is(r.S3[0].next, "slide");
  assert.deepStrictEqual(errs, []); await b.close();
  console.log("The small tests: " + checks + " checks passed.");
})().catch(e => { console.error(e); process.exit(1); });
