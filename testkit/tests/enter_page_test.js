/* The rest of enter.html on a narrow phone (360 px): the steps of every test, wrong and strange numbers, typing in from paper, putting right,
   files out and in, all result screens with the MADE UP files, and a browser that keeps nothing.
     node testkit/tests/enter_page_test.js [folder for pictures]
   Needs playwright with Chromium. All numbers typed here are MADE UP. */
"use strict";
const { chromium } = require("playwright"), path = require("path"), fs = require("fs"), assert = require("assert"), os = require("os");
const KIT = path.resolve(__dirname, ".."), PAGE = "file://" + path.join(KIT, "enter.html"), SHOTS = process.argv[2], TMP = fs.mkdtempSync(path.join(os.tmpdir(), "enter_"));
const csvRows = f => { const [h, ...l] = fs.readFileSync(f, "utf8").trim().split("\n").map(x => x.split(",")); return l.map(v => Object.fromEntries(h.map((k, i) => [k, v[i] || ""]))); };

(async () => {
  const b = await chromium.launch(), errs = [];
  const phone = async () => { const c = await b.newContext({ viewport: { width: 360, height: 700 }, deviceScaleFactor: 1.5, isMobile: true, hasTouch: true, acceptDownloads: true, offline: true }), p = await c.newPage(); p.setDefaultTimeout(6000); p.on("pageerror", e => errs.push(e.stack)); p.on("console", m => m.type() === "error" && errs.push(m.text())); return [c, p]; };
  let [ctx, p] = await phone(), no = 0;
  const shot = async (n, full) => { if (SHOTS) { await p.waitForTimeout(600); await p.screenshot({ path: path.join(SHOTS, "p" + String(++no).padStart(2, "0") + "_" + n + ".png"), fullPage: !!full }); } };
  const has = async q => (await p.$(q)) !== null, txt = async q => (await p.innerText(q)).replace(/\u00a0/g, " ");
  const press = async (box, words) => p.locator(`#box_${box} button`, { hasText: new RegExp("^" + words + "$") }).tap();
  const fits = async n => {
    const bad = await p.evaluate(() => {
      const o = [], w = document.documentElement.clientWidth; if (document.documentElement.scrollWidth > w) o.push("wider than the screen");
      document.querySelectorAll("button,input:not([type=checkbox]),select,summary,textarea").forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.height < 44 || r.width < 44)) o.push("too small: " + e.outerHTML.slice(0, 80)); if (r.right > w + 1) o.push("outside: " + e.outerHTML.slice(0, 80)); });
      document.querySelectorAll("svg text").forEach(e => { const r = e.getBoundingClientRect(); if (r.width && !e.closest(".sketch") && (r.right > w || r.left < 0)) o.push("text of a chart outside: " + e.textContent); });
      const m = /.{0,30}(undefined|NaN|null|\[object|Infinity|[\u2013\u2014]).{0,30}/.exec(document.body.innerText); if (m) o.push("broken words: " + m[0]);
      return o;
    });
    assert.deepStrictEqual(bad, [], n);
  };
  const saved = id => p.evaluate(i => (JSON.parse(localStorage.getItem("grappstar_testkit_1")) || { rows: {} }).rows[i] || [], id);
  const home = async () => { for (let i = 0; i < 8 && !(await has("#nav_home")); i++) await p.tap("#back"); await p.tap("#nav_home"); };
  const more = async () => { const q = p.locator("summary", { hasText: "Whole sheet" }); await q.tap(); };
  const paper = async id => { await home(); await p.tap("#go_" + id); await more(); await p.tap("#paper"); };
  const okay = async () => { await p.tap("#save"); if (await has("#unusual")) await p.tap("#save"); };

  /* 1. the steps of every test and part, two tries each, with the numbers of the MADE UP files */
  await p.goto(PAGE); await fits("start");
  const schema = await p.evaluate(() => SCHEMA), made = {};
  for (const t of schema.tests) made[t.id] = csvRows(path.join(__dirname, "made_up", "MADE_UP_" + t.file + ".csv"));
  if (!process.env.QUICK) for (const t of schema.tests) {              /* QUICK=1 leaves this part out */
    if (t.id === "T7") continue;
    for (const part of t.parts.length ? t.parts.map(x => x[0]) : [""]) {
      if (t.id === "S2" && part === "repeat") await p.evaluate(() => { [[150, 45, "right", 30], [150, 20, "right", 30], [1000, 45, "right", 40], [150, 45, "wrong", 5]].forEach(([g, l, w, d], i) => { for (let k = 0; k < 3; k++) data.rows.S2.push({ row_id: "made" + i + k, part: "first", dents: "two", ground: "ordinary", push_g: String(g), lean_deg: String(l), turned: w, nr: String(k + 1), guess: "2", mm10: "3", mm20: "4", mm40: String(d), going: d > 20 ? "yes" : "", date: "2000-01-01", left_out: "no" }); }); save(); });      /* the drill again: only behind a door */
      await home(); await p.tap("#go_" + t.id); if (part) await p.tap("#part_" + part);
      await fits(t.id + part); await p.tap("#go");
      let saves = 0;
      for (let i = 0; saves < 2; i++) {
        assert(i < 90, t.id + part + " never comes to an end: " + (await txt("#app")).slice(0, 200));
        await fits(t.id + part + " step " + i);
        const at = await p.evaluate(() => ({ s: at.s, draft: data.draft, id: at.id, part: at.part, i: data.draft && data.draft.i }));
        const like = made[t.id].filter(r => (r.part || "") === part && r.left_out !== "yes" && (!at.draft || Object.keys(at.draft.v).every(k => !["anchor", "way", "which_scale", "item", "how"].includes(k) || !at.draft.v[k] || at.draft.v[k] === r[k])))[saves] || made[t.id].filter(r => (r.part || "") === part)[0];
        if (at.s === "soil") { const k = await p.$("[data-soil]"); if (k) await k.tap(); else await p.tap("[data-kind=loam_settled]"); }
        else if (at.s === "setup") { if (saves === 0) await shot(t.id + part + "_setup"); for (const e of await p.$$("main input")) { const n = (await e.getAttribute("id")).slice(2); if (!(await e.inputValue())) await e.fill(like[n] || "1"); } for (const g of await p.$$("main .row, main .pick")) if (!(await g.$(".on"))) await (await g.$("button")).tap(); for (const s of await p.$$("main select")) if (!(await s.inputValue())) await s.selectOption({ index: 1 }); await p.tap("#go"); if (await p.evaluate(() => at.s === "setup")) await p.tap("#go"); }
        else if (at.s === "gate") { await shot(t.id + part + "_gate", true); for (const e of await p.$$(".ticks input")) await e.tap(); await p.tap("#go"); }
        else if (await has("#num")) { const n = await p.evaluate(() => { const S = flowOf(data.draft)[data.draft.i]; return typeof S.num === "function" ? S.num(data.draft.v) : S.num; }); const v = like[n] || (await p.evaluate(() => flowOf(data.draft)[data.draft.i].skip) ? "" : "1"); for (const c of v.replace("-", "")) await p.tap(`[data-k="${c}"]`); if (v[0] === "-") await p.tap("[data-k=sign]"); if (saves === 0) await shot(t.id + part + "_" + n); await p.tap("#go"); if (await has("#msg:not([hidden])")) { assert(/press again/.test(await txt("#msg")), t.id + " " + n + ": " + await txt("#msg")); await p.tap("#go"); } }
        else if (await has("#save")) { if (saves === 0) await shot(t.id + part + "_check"); await p.tap("#save"); saves++; await fits(t.id + part + " result"); if (saves < 2) await p.tap("#go"); }
        else if (await has("[data-end]")) { await p.waitForTimeout(t.id === "T6" ? 900 : 250); await p.tap("[data-end='0']"); }
        else if (await has(".pick")) await p.tap(".pick button");
        else { if (saves === 0) await shot(t.id + part + "_do" + i); await p.tap("#go"); }
      }
      assert.strictEqual((await saved(t.id)).filter(r => (r.part || "") === part).length, 2, t.id + part);
      await shot(t.id + part + "_result");
    }
  }
  /* the soil sheet grows card by card */
  await home(); await p.tap("#go_T7"); await fits("T7"); await p.tap("#go"); await p.tap((await has("[data-soil]")) ? "[data-soil]" : "[data-kind=loam_settled]"); await fits("T7 sheet"); assert.strictEqual((await saved("T7")).length, 1);
  await p.tap("[data-card=Jar]"); await p.tap("#go"); await p.tap("#back"); await p.tap("#back").catch(() => {}); await home(); await p.tap("#go_T7"); assert(/Sand after 1 minute/.test(await txt("#app"))); await shot("T7_jar");
  await p.tap("[data-card='Tin and oven']"); for (const v of ["400", "50", "700", "600"]) { for (const c of v) await p.tap(`[data-k="${c}"]`); await p.tap("#go"); if (await has("#msg:not([hidden])")) await p.tap("#go"); } await p.tap("#save"); await fits("T7 tin"); assert(/18\.2 % water, 1\.63 g\/mL/.test(await txt("#say")), await txt("#say")); assert.strictEqual((await saved("T7"))[0].changed, "");
  /* the minus sign, pictures in the wrong order, a second for a no */
  await p.evaluate(() => { data.draft = null; });

  /* 2. from paper: wrong, strange and right numbers */
  await ctx.close(); [ctx, p] = await phone(); await p.goto(PAGE);
  await paper("T2"); await fits("T2 paper");
  await p.fill("#f_date", "2026-12-20"); await p.fill("#f_place", "MADE UP garden"); await p.fill("#f_soil_no", "1"); await p.selectOption("#f_soil_kind", "sand_dry"); await press("anchor", "the dart, drilled in"); await press("leg", "on, folded on its back");
  await p.tap("#save"); assert.match(await txt("#app"), /Not saved yet/); assert.strictEqual((await saved("T2")).length, 0); await shot("T2_paper_missing"); await fits("T2 paper, missing");
  await p.fill("#f_peak_kg", "abc"); await p.selectOption("#f_stopped_by", "slid"); await p.tap("#save"); assert.match(await txt("#box_peak_kg"), /Only a number/);
  await p.fill("#f_peak_kg", "55"); await p.tap("#save"); assert.match(await txt("#box_peak_kg"), /is possible/);
  await p.fill("#f_peak_kg", "4,9"); await p.tap("#save"); assert.match(await txt("#box_peak_kg"), /over your limit/); assert.match(await txt("#box_peak5_kg"), /Read it from the film/); assert.strictEqual((await saved("T2")).length, 0); await p.tap("#save");
  let r = await saved("T2"); assert.strictEqual(r.length, 1); assert.strictEqual(r[0].peak_kg, "4.9"); assert.strictEqual(r[0].odd_ok, "yes"); assert.strictEqual(r[0].nr, "1"); assert.strictEqual(r[0].peak5_kg, ""); assert.strictEqual(r[0].date, "2026-12-20"); assert.notStrictEqual(r[0].entered.slice(0, 10), "2026-12-20");
  await p.fill("#f_peak5_kg", "1.8"); await p.fill("#f_peak_kg", "1.7"); await p.selectOption("#f_stopped_by", "slid"); await p.tap("#save"); assert.match(await txt("#box_peak_kg"), /never smaller/); await p.tap("#save"); assert.strictEqual((await saved("T2")).length, 1);
  await p.fill("#f_peak5_kg", "1.5"); await p.fill("#f_slide_mm", "30"); await p.tap("#save"); assert.match(await txt("#box_peak5_kg"), /have to be the same/); assert.strictEqual((await saved("T2")).length, 1);
  await p.fill("#f_slide_mm", "120"); await okay(); r = await saved("T2"); assert.strictEqual(r.length, 2); assert.strictEqual(r[1].nr, "2");
  await press("anchor", "the printed plough, same mass"); await p.fill("#f_peak5_kg", "0.6"); await p.fill("#f_peak_kg", "2.0"); await p.selectOption("#f_stopped_by", "moved_120"); await p.fill("#f_slide_mm", "1200"); await okay(); r = await saved("T2"); assert.strictEqual(r[2].leg, "none"); assert.strictEqual(r[2].nr, "1");
  await press("anchor", "the dart, drilled in"); await press("leg", "on, folded on its back"); await p.fill("#f_peak_kg", "1.2"); await p.selectOption("#f_stopped_by", "arms_short"); await p.tap("#save"); assert.match(await txt("#box_peak_kg"), /small gear/); await p.fill("#f_peak_kg", ""); await okay(); r = await saved("T2"); assert.strictEqual(r.length, 4);
  /* nothing can be deleted; a change keeps the old number; spoiled and back again leaves its trace */
  await p.tap("#back"); await p.tap("#list li button"); assert.strictEqual(await p.locator("button", { hasText: /delete/i }).count(), 0); await p.tap("#fix"); await p.fill("#f_peak_kg", "0.3"); await okay(); r = await saved("T2"); assert.strictEqual(r[3].changed, "", "an empty field that gets filled is no change");
  await p.tap("#fix"); await p.fill("#f_peak_kg", "0.4"); await okay(); r = await saved("T2"); assert.match(r[3].changed, /^\d{4}-\d\d-\d\d \d\d:\d\d peak_kg was 0\.3$/);
  await p.tap("#spoil"); await p.fill("#why", "The rope was caught"); await p.tap("#whygo"); r = await saved("T2"); assert.strictEqual(r[3].left_out, "yes"); assert.strictEqual(r[3].why_left_out, "The rope was caught"); await fits("T2 list");
  await p.tap("#list li button.out"); await shot("row_spoiled", true); await p.tap("#unspoil"); r = await saved("T2"); assert.strictEqual(r[3].left_out, "no"); assert.match(r[3].changed, /left_out was yes \(The rope was caught\)$/);
  /* T5: speed, pictures in the wrong order; T4: minus sign without a minus key */
  await paper("T5"); await p.fill("#f_place", "MADE UP"); await press("springs", "1"); await press("line", "no"); await press("body", "dummy"); await p.fill("#f_fps", "240");
  for (const [c, f] of [[0, 100], [10, 107], [20, 113], [30, 120], [40, 119], [50, 134]]) await p.fill("#f_f" + c, String(f));
  await p.tap("#save"); assert.match(await txt("#box_f40"), /after the one before/); await p.fill("#f_f40", "127"); await okay(); assert.strictEqual((await saved("T5")).length, 1); await p.tap("#back"); assert.match(await txt("#say"), /^Your first film shows 4\.\d\d metres a second/);
  await paper("T4"); await p.fill("#f_place", "MADE UP"); await press("springs", "1"); await press("line", "no"); await press("body", "dummy"); await p.fill("#f_start_height_cm", "34"); await p.fill("#f_distance_cm", "205"); await p.fill("#f_side_cm", "12"); await p.tap("#box_side_cm .sign"); await press("damage", "yes"); await okay(); assert.strictEqual((await saved("T4"))[0].side_cm, "-12");
  await p.tap("#back"); assert.match(await txt("#app"), /No more shots until it is repaired/); await shot("T4_damage");
  await p.tap("#go"); await fits("stop first"); await shot("T4_stop"); await p.tap("#newcount"); r = await saved("T4"); assert.strictEqual(r.length, 1); assert.strictEqual(r[0].left_out, "yes"); assert.match(r[0].why_left_out, /count started again/); assert.match(await txt("#app"), /0 of 10/);

  /* 3. files */
  await home(); await p.tap("#nav_copy"); await p.selectOption("#whatsel", "T2");
  let [d] = await Promise.all([p.waitForEvent("download"), p.tap("#file")]); assert.match(d.suggestedFilename(), /^T2_pull_out_\d{4}-\d\d-\d\d\.csv$/);
  const text = fs.readFileSync(await d.path(), "utf8"), head = fs.readFileSync(path.join(KIT, "templates", "T2_pull_out.csv"), "utf8"); assert(text.startsWith(head)); assert.strictEqual(text.trim().split("\n").length, 5);
  await p.selectOption("#whatsel", "json"); [d] = await Promise.all([p.waitForEvent("download"), p.tap("#file")]); const js = path.join(TMP, "MADE_UP_export.json"); await d.saveAs(js);
  await p.reload(); assert.match(await txt("h1"), /^6 tries measured/); await p.tap("#nav_copy"); await p.tap("#readin summary"); await p.setInputFiles("#load", js); await p.waitForFunction(() => /6 were here already/.test(document.getElementById("told2").textContent));
  const broken = path.join(TMP, "broken.json"); fs.writeFileSync(broken, '{"kit": 3'); await p.setInputFiles("#load", broken); await p.waitForFunction(() => /not a text of this page/.test(document.getElementById("told2").textContent));
  /* two open tabs: none of them wipes the tries of the other */
  const q2 = await ctx.newPage(); await q2.goto(PAGE); await q2.evaluate(() => { rows("T9").push({ row_id: "other", date: "2026-12-20", note: "MADE UP" }); save(); }); await p.evaluate(() => { rows("T9").push({ row_id: "here", date: "2026-12-20", note: "MADE UP" }); save(); }); assert.deepStrictEqual((await saved("T9")).map(x => x.row_id).sort(), ["here", "other"]); await q2.close();
  /* the back key of the phone goes one step back, not out of the page */
  await home(); await p.tap("#go_T9"); await p.goBack(); assert(await has("#nav_home"), "the back key leaves the page"); await ctx.close();

  /* 4. all result screens, with a lot of numbers */
  [ctx, p] = await phone(); await p.goto(PAGE); await p.evaluate(m => readIn(JSON.stringify({ kit: "grappstar_testkit", rows: m })), made); await p.reload(); await fits("home, everything"); await shot("all_home", true);
  for (const t of schema.tests) for (const part of t.parts.length ? t.parts.map(x => x[0]) : [""]) {
    await home(); await p.tap("#go_" + t.id); if (part) await p.tap("#part_" + part);
    const n = await p.locator("[aria-label='Which one'] button").count(); if (n) await p.locator("[aria-label='Which one'] button").first().tap();
    await fits("result " + t.id + part); await shot("all_" + t.id + part, true);
  }
  await home(); await p.tap("#nav_sheet"); await fits("sheet, everything"); await shot("all_sheet"); await shot("all_sheet", true); assert(/MADE UP/.test(await txt("#madeup"))); await p.tap("#photo"); await shot("all_photo"); assert(await p.evaluate(() => document.documentElement.scrollHeight <= innerHeight + 1), "the photo sheet does not fit on one screen"); await p.tap("#back");
  await p.tap("#nav_copy"); await p.selectOption("#whatsel", "text"); const words = await p.inputValue("#out"); assert(!/undefined|NaN|\[object|null/.test(words)); if (SHOTS) fs.writeFileSync(path.join(SHOTS, "logbook_all.txt"), words); await ctx.close();

  /* 5. a browser that keeps nothing still works and says so */
  [ctx, p] = await phone(); await p.addInitScript(() => ["localStorage", "indexedDB"].forEach(k => Object.defineProperty(window, k, { get() { throw new Error("no"); } })));
  await p.goto(PAGE); assert.match(await txt("#notkept"), /cannot keep anything here/); await fits("no storage"); await shot("no_storage");
  assert.deepStrictEqual(errs, []);
  await b.close(); fs.rmSync(TMP, { recursive: true, force: true }); console.log("enter.html, all tests on a narrow phone: all good.");
})().catch(e => { console.error(e); process.exit(1); });
