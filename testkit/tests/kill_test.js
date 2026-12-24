/* A real garden: the phone locks, the browser throws the page away, two pages are open. Nothing that was typed may be missing.
     node testkit/tests/kill_test.js [seed]          needs playwright with Chromium. All numbers are MADE UP.
   A page is killed without a word (the tab's process dies: no "pagehide", nothing) and opened again, at 20 random presses in each of three ways of writing:
   by thumb, by a second person who only writes (the form for paper), and in practice. */
"use strict";
const { chromium } = require("playwright"), path = require("path"), assert = require("assert"), KIT = path.resolve(__dirname, ".."), PAGE = "file://" + path.join(KIT, "enter.html");
let seed = +(process.argv[2] || 5); const rnd = n => { seed = (seed * 1103515245 + 12345) % 2147483648; return Math.floor(seed / 2147483648 * n); };
let checks = 0; const is = (a, b, w) => { checks++; assert.deepStrictEqual(a, b, w); }, ok = (a, w) => { checks++; assert(a, w); };

(async () => {
  const b = await chromium.launch(), errs = [];
  const watch = p => { p.setDefaultTimeout(6000); p.on("pageerror", e => errs.push(e.stack)); return p; };
  const ctx = () => b.newContext({ viewport: { width: 390, height: 760 }, isMobile: true, hasTouch: true, acceptDownloads: true });
  const open = async c => { const p = watch(await c.newPage()); await p.goto(PAGE); await p.evaluate(() => KEPT.done()); return p; };
  /* the process of the page dies. What it had not yet given to the browser is lost, as on a phone */
  const kill = async (c, p) => { const s = await c.newCDPSession(p); const gone = new Promise(r => p.once("crash", r)); s.send("Page.crash").catch(() => {}); await gone; await p.close().catch(() => {}); return open(c); };
  const has = async (p, q) => (await p.$(q)) !== null, txt = async (p, q) => (await p.innerText(q)).replace(/\u00a0/g, " ");
  const state = p => p.evaluate(() => { const d = data.draft; return JSON.stringify({ rows: data.rows, i: d && d.i, v: d && d.v, did: d && d.did }); });
  const settle = p => p.waitForTimeout(25);                             /* no finger is faster */

  /* ---- 1. by thumb: a kitchen table test, killed at 20 random presses. In practice the same */
  for (const practice of [false, true]) {
    const c = await ctx(); let p = await open(c), presses = 0, kills = 0; const typed = [], at = new Set(); while (at.size < 20) at.add(3 + rnd(110));
    if (practice) { await p.tap("details summary"); await p.tap("#practice"); }
    const press = async q => {
      await p.tap(q); await settle(p); presses++;
      if (!at.has(presses)) return;
      const was = await state(p), trying = await p.evaluate(() => at.s === "try"); p = await kill(c, p); kills++;
      is(JSON.parse(await state(p)), JSON.parse(was), (practice ? "practice" : "thumb") + ": something is missing after press " + presses); is(await p.evaluate(() => practice()), practice);
      if (trying) await p.tap("#resume"); else if (await has(p, "#go_S1")) await p.tap("#go_S1");
    };
    await p.tap("#go_S1"); await p.tap("#go"); await p.selectOption("#f_material", "salt"); for (const [k, v] of [["tin_l", 34], ["tin_w", 20], ["tin_d", 5]]) await p.fill("#f_" + k, String(v));
    if (!practice) { await settle(p); p = await kill(c, p); await p.tap("#go_S1"); await p.tap("#go"); is(await p.inputValue("#f_tin_w"), "20", "half typed settings"); }
    await p.tap("#go");
    for (let i = 0; i < 20; i++) {
      if (/own guess/i.test(await txt(p, "#app"))) { await press("[data-k='9']"); await press("[data-k='0']"); await press("#go"); }
      await press("#go"); const g = String(40 + rnd(59)); for (const k of g) await press(`[data-k='${k}']`); await press("#go"); typed.push(g);
      if (await has(p, "[data-v=dug]")) await press("[data-v=dug]");
      await press("#save"); if (i < 19) await press("#go");
    }
    is(kills, 20, "killed " + kills + " times"); is(await p.evaluate(() => rows("S1").map(r => r.cup_g)), typed, "the numbers that were typed"); is(await p.evaluate(() => new Set(rows("S1").map(r => r.row_id)).size), 20, "a try is there twice");
    if (practice) { await p.tap("#endpractice"); is(await p.evaluate(() => total()), 0, "practice came into the real numbers"); p = await kill(c, p); is(await p.evaluate(() => practice()), false); }
    await c.close();
  }

  /* ---- 2. the second person only writes: pulls from paper, form after form, killed at 20 random keys */
  { const c = await ctx(); let p = await open(c), kills = 0, n = 0; const at = new Set(); while (at.size < 20) at.add(1 + rnd(86)); const typed = [];
    const form = async () => { await p.tap("#go_T9"); await p.locator("summary", { hasText: "Whole sheet" }).tap(); await p.tap("#paper"); }, read = () => p.evaluate(() => Object.fromEntries(Object.entries(form.v).filter(x => x[1])));
    await form();
    const after = async () => { n++; if (!at.has(n)) return; await settle(p); const was = await read(), rows_ = await p.evaluate(() => rows("T9").length); p = await kill(c, p); kills++; await form(); const now = await read(); is(await p.evaluate(() => rows("T9").length), rows_); Object.keys(was).forEach(k => is(now[k], was[k], "writer: " + k + " is missing after key " + n)); };
    for (let i = 0; i < 12; i++) {
      if (!i) for (const [k, v] of [["soil_no", "1"], ["stick_mm", "20"], ["deep_mm", "100"]]) { await p.fill("#f_" + k, v); await after(); }
      if (!i) { await p.selectOption("#f_soil_kind", "bed_dug"); await after(); }
      const kg = "1." + (10 + rnd(89)); await p.fill("#f_peak_kg", ""); for (const k of kg) { await p.locator("#f_peak_kg").press("End"); await p.locator("#f_peak_kg").pressSequentially(k); await after(); }
      await p.locator("#box_stopped_by button").first().tap(); await after(); for (const k of "ok") { await p.locator("#f_note").pressSequentially(k); await after(); }
      await p.tap("#save"); if (await has(p, "#unusual")) await p.tap("#save"); await settle(p); typed.push(String(+kg)); 
    }
    is(await p.evaluate(() => rows("T9").map(r => r.peak_kg)), typed, "writer: the numbers that were typed"); is(kills, 20, "writer: kills"); await c.close(); }

  /* ---- 3. two pages are open */
  { const c = await ctx(), p = await open(c), q = await open(c), T9 = (i, kg) => [i, kg];
    const add = (x, i, kg) => x.evaluate(([i, kg]) => { rows("T9").push({ row_id: "r" + i, date: "2000-01-01", place: "MADE UP", soil_no: "1", soil_kind: "bed_dug", stick_mm: "20", deep_mm: "100", limit_kg: "15", nr: String(i), peak_kg: String(kg), stopped_by: "moved", left_out: "no" }); save(); }, T9(i, kg));
    for (let i = 0; i < 20; i++) { await add(i % 2 ? p : q, i, 1 + i / 100); if (rnd(2)) await settle(p); }
    await settle(p); for (const x of [p, q]) is(await x.evaluate(() => rows("T9").length), 20, "a try is missing on one of two pages");
    await p.evaluate(() => { const r = rows("T9").filter(r => r.row_id === "r3")[0]; log(r, "peak_kg", "2.5"); keep(r); }); await add(q, 20, 3); await settle(q);      /* put right on one page, written on the other */
    const both = await p.evaluate(() => KEPT.done().then(() => { const r = readStore().rows.T9; return [r.length, r.filter(x => x.row_id === "r3")[0].peak_kg, /was 1.03/.test(r.filter(x => x.row_id === "r3")[0].changed)]; })); is(both, [21, "2.5", true], "the other page wrote over a corrected number");
    /* at the same moment, before either has heard of the other */
    await Promise.all([add(p, 30, 1), add(q, 31, 1)]); await p.waitForTimeout(150); await p.evaluate(() => KEPT.done()); await q.evaluate(() => KEPT.done()); const z = await open(c); is(await z.evaluate(() => rows("T9").length), 23, "two saves at the same moment"); await z.close();
    /* a half try on each page: both are there afterwards, and the same one is never saved twice */
    for (const [x, id] of [[p, "T9"], [q, "T0"]]) { await x.evaluate(id => { data.same.T9 = { soil_no: "2", soil_kind: "bed_dug", stick_mm: "20", deep_mm: "100", limit_kg: "15" }; data.ready.T9 = data.ready.T0 = "x"; at = { s: "test", id, part: id === "T0" ? "scale" : "" }; render(); }, id); await x.tap("#go"); await settle(x); if (id === "T0") { await x.tap("[data-k='1']"); await settle(x); } }
    let r = await kill(c, p); await q.close(); is(await r.evaluate(() => Object.values(data.drafts).map(d => d.id).sort()), ["T0", "T9"], "a half try is lost"); ok(await has(r, "#resume") && await has(r, "[data-draft]"));
    await r.locator("[data-draft],#resume", { hasText: "Check scale" }).tap(); is(await r.inputValue("#num"), "1"); const s = await open(c); await s.locator("[data-draft],#resume", { hasText: "Check scale" }).tap();
    for (const x of [r, s]) { await x.tap("#go"); await x.tap("[data-k='1']"); await x.tap("#go"); if (await has(x, "#msg:not([hidden])")) await x.tap("#go"); } await r.tap("#save"); await settle(r); await s.tap("#save"); await settle(s); is(await s.evaluate(() => readStore().rows.T0.length), 1, "one try saved twice by two pages"); await c.close(); }

  /* ---- 4. the clock goes on while the screen is off, and when the page was thrown away */
  { const c = await ctx(); let p = await open(c);
    await p.evaluate(() => { data.same.T3 = { soil_no: "1", soil_kind: "bed_dug" }; at = { s: "test", id: "T3", part: "" }; render(); }); await p.tap("#go"); await p.tap("#go"); await settle(p);
    const t0 = await p.evaluate(() => data.draft.clock.t0); await p.evaluate(() => { data.draft.clock.t0 -= 30000; save(); }); p = await kill(c, p); await p.tap("#resume"); await p.waitForTimeout(200); let [s, true_] = await p.evaluate(t => new Promise(y => { const w = document.querySelector(".watch"), old = w.textContent; const i = setInterval(() => { if (w.textContent !== old) { clearInterval(i); y([parseFloat(w.textContent), (Date.now() - t) / 1000 + 30]); } }, 1); }), t0); ok(Math.abs(s - true_) < 0.5, "the clock shows " + s + ", right is " + true_);
    await p.tap("[data-end='0']"); await settle(p); p = await kill(c, p); await p.tap("#resume"); ok(/Now let it drill in/.test(await txt(p, "#app")), "the second half of the clock is lost"); await p.tap("[data-end='0']"); ok(await p.evaluate(() => +data.draft.v.upright_s >= 30 && +data.draft.v.anchored_s > +data.draft.v.upright_s), await p.evaluate(() => JSON.stringify(data.draft.v)));
    /* a finger is faster than the first tick of the clock, or the phone is busy: the time of the press counts, not what the screen says */
    await p.addInitScript(() => { const f = window.setInterval; window.setInterval = (g, ms) => ms === 50 ? 0 : f(g, ms); }); await p.reload(); await p.evaluate(() => KEPT.done()); await p.evaluate(() => { data.gone[data.draft.did] = 1; data.drafts = {}; data.draft = null; at = { s: "test", id: "T3", part: "" }; render(); }); await p.tap("#go"); await p.tap("#go"); await p.evaluate(() => { data.draft.clock.t0 -= 20000; save(); }); await p.tap("[data-end='0']"); await p.tap("[data-end='0']"); s = await p.evaluate(() => [data.draft.v.upright_s, data.draft.v.anchored_s].map(Number)); ok(s[0] >= 20 && s[1] >= s[0], "a press before the first tick is written as " + s); await c.close(); }

  /* ---- 5. back from the first step loses nothing; a half try is thrown away only on purpose */
  { const c = await ctx(), p = await open(c);
    await p.evaluate(() => { data.same.S1 = { material: "salt", tin_l: "30", tin_w: "20", tin_d: "5" }; data.ready.S1 = "x"; at = { s: "test", id: "S1", part: "" }; render(); }); await p.tap("#go"); await p.tap("[data-k='7']"); await p.tap("#go"); await p.tap("#go"); await p.tap("[data-k='8']"); for (let i = 0; i < 3; i++) await p.tap("#back"); ok(/half pull/.test(await txt(p, "#go"))); await p.tap("#go"); is(await p.evaluate(() => [data.draft.v.guess, data.draft.v.cup_g]), ["7", "8"], "Back threw a number away"); await p.tap("#back"); await p.tap("#throwaway"); is(await p.evaluate(() => Object.keys(data.drafts).length), 0); await c.close(); }

  /* ---- 6. one tap gives one file, and the file can be read back. In a frame without rights: a text */
  { const c = await ctx(); await c.addInitScript(() => { navigator.canShare = o => o.files[0].type === "text/plain" && /\.txt$/.test(o.files[0].name); navigator.share = async o => { window.sent = await o.files[0].text(); }; }); const p = await open(c);
    await p.evaluate(() => { rows("T9").push({ row_id: "a", date: "2000-01-01", place: "MADE UP {", soil_no: "1", soil_kind: "bed_dug", stick_mm: "20", deep_mm: "100", limit_kg: "15", nr: "1", peak_kg: "1.5", stopped_by: "moved", left_out: "no" }); save(); at = { s: "home" }; render(); });
    is(await txt(p, "#allout"), "Send all results"); await p.tap("#allout"); await settle(p); const file = await p.evaluate(() => window.sent); ok(/STICK TEST/.test(file) && /We had predicted/.test(file)); is(await p.evaluate(s => { data = empty(); data.gone = {}; const k = findKit(s); return k.rows.T9.length; }, file), 1);
    const f = await c.newPage(); await f.setContent(`<iframe sandbox="allow-scripts" style="width:380px;height:700px"></iframe>`); const html = require("fs").readFileSync(path.join(KIT, "enter.html"), "utf8"); await f.$eval("iframe", (e, h) => { e.srcdoc = h; }, html); await f.waitForTimeout(700); const g = f.frames()[1];
    await g.evaluate(() => { rows("T9").push({ row_id: "a", date: "2000-01-01", place: "MADE UP", soil_no: "1", soil_kind: "bed_dug", stick_mm: "20", deep_mm: "100", limit_kg: "15", nr: "1", peak_kg: "1.5", stopped_by: "moved", left_out: "no" }); save(); at = { s: "home" }; render(); }); is((await g.innerText("#allout")), "Copy all results"); ok(await g.$("#notkept"), "a frame that keeps nothing does not say so");
    await g.evaluate(() => { SAVER = { save: async o => { window.saved = o; } }; render(); }); is(await g.innerText("#allout"), "Save all results as a file"); await g.click("#allout"); ok(await g.evaluate(() => /\.txt$/.test(window.saved.filename) && window.saved.data.length > 500)); await c.close(); }

  /* ---- 7. bright sun: every word 7 to 1, every button 48 px, on all screens. A corrected number stays visible */
  { const c = await ctx(), p = await open(c); const look = w => p.evaluate(w => {
      const L = s => { const m = s.match(/[\d.]+/g).map(Number), f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return { a: m[3] === undefined ? 1 : m[3], l: 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]) }; }, o = [];
      const ground = e => { for (; e; e = e.parentElement) { const x = L(getComputedStyle(e).backgroundColor); if (x.a > 0.5) return x.l; } return 1; };
      document.querySelectorAll("body *").forEach(e => { if (!e.getClientRects().length || ![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) return; const s = getComputedStyle(e), t = L(e.closest("svg") ? s.fill : s.color).l, g = e.closest("svg") ? Math.min(ground(e.closest("svg").parentElement), L("rgb(217,217,217)").l) : ground(e), r = (Math.max(t, g) + 0.05) / (Math.min(t, g) + 0.05); if (r < 7) o.push(w + ": " + r.toFixed(1) + " " + e.textContent.slice(0, 40)); });
      const mark = getComputedStyle(document.documentElement).getPropertyValue("--mark").trim().match(/\w\w/g).map(x => parseInt(x, 16)); const r = 1.05 / (L(`rgb(${mark})`).l + 0.05); if (r < 7) o.push("dots " + r.toFixed(1));
      document.querySelectorAll("button,summary,select,input:not([type=checkbox]):not([hidden]),.ticks label").forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.height < 47.9 || r.width < 47.9)) o.push(w + ": small " + r.width.toFixed(0) + "x" + r.height.toFixed(0) + " " + e.outerHTML.slice(0, 60)); }); return o; }, w);
    const bad = []; const go_ = async (w, f, a) => { await p.evaluate(f, a); bad.push(...await look(w)); };
    bad.push(...await look("home"));
    for (const t of await p.evaluate(() => SCHEMA.tests.map(t => t.id))) await go_(t, t => { at = { s: "test", id: t, part: "" }; render(); }, t);
    await go_("setup", () => { at = { s: "setup", id: "S1", part: "" }; render(); }); await go_("paper", () => { form = null; at = { s: "paper", id: "T2", part: "" }; render(); }); await go_("gate", () => { at = { s: "gate", id: "T2", part: "" }; render(); }); await go_("copy", () => { at = { s: "copy" }; render(); });
    await go_("tries", () => { data.same.S1 = { material: "salt" }; rows("S1").push({ row_id: "a", date: "2000-01-01", place: "MADE UP", material: "salt", tin_l: "30", tin_w: "20", tin_d: "5", shape: "scoop", extra: "none", nr: "1", guess: "9", cup_g: "150", how: "dug", left_out: "no" }); at = { s: "test", id: "S1", part: "" }; render(); });
    await p.evaluate(() => { data.ready.S1 = "x"; data.same.S1 = { material: "salt", tin_l: "30", tin_w: "20", tin_d: "5" }; }); await p.tap("#go"); for (let i = 0; i < 4; i++) { bad.push(...await look("try " + i)); if (await has(p, "[data-k='5']")) await p.tap("[data-k='5']"); if (await has(p, "#go")) await p.tap("#go"); }
    await go_("wrong entry", () => { at = { s: "row", id: "S1", part: "", row: "a" }; render(); }); await p.tap("#fix"); await p.fill("#f_cup_g", "151"); await p.tap("#save"); bad.push(...await look("corrected")); ok(/was 150 g/.test(await txt(p, "#app")), "the old number is gone"); await p.evaluate(() => { at = { s: "sheet" }; render(); }); ok(/151\*/.test(await txt(p, "#app")), "the results do not show that a number was corrected"); bad.push(...await look("results"));
    await p.evaluate(() => { startPractice(); }); bad.push(...await look("practice")); is([...new Set(bad)], [], "hard to read or to hit in the garden"); await c.close(); }

  assert.deepStrictEqual(errs, []); await b.close(); console.log("Killed 60 times, two pages, clock, one tap, sun: " + checks + " checks passed.");
})().catch(e => { console.error(String(e.stack || e).slice(0, 1500)); process.exit(1); });
