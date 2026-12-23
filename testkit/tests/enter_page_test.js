/* Drives enter.html as a phone would (390 px wide, from disk, offline).
     NODE_PATH=$(npm root -g) node testkit/tests/enter_page_test.js [folder for pictures]
   Needs playwright with Chromium. All numbers typed here are MADE UP. */
"use strict";
const { chromium } = require("playwright"), path = require("path"), fs = require("fs"), assert = require("assert"), os = require("os");
const PAGE = "file://" + path.resolve(__dirname, "..", "enter.html"), OUT = process.argv[2] || fs.mkdtempSync(path.join(os.tmpdir(), "enter_"));

(async () => {
  const exe = ["/usr/bin/google-chrome"].find(p => fs.existsSync(p));
  let b; try { b = await chromium.launch(); } catch (e) { b = await chromium.launch({ executablePath: exe }); }
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, acceptDownloads: true, offline: true });
  const p = await ctx.newPage(), errs = [];
  p.on("pageerror", e => errs.push(e.message)); p.on("console", m => m.type() === "error" && errs.push(m.text()));
  const shot = (n, full = true) => p.screenshot({ path: path.join(OUT, n + ".png"), fullPage: full });
  const press = async (box, words) => p.locator(`#box_${box} button`, { hasText: new RegExp("^" + words + "$") }).tap();
  const fits = async n => { const w = await p.evaluate(() => [document.documentElement.scrollWidth, innerWidth]); assert(w[0] <= w[1], `${n} is wider than the screen: ${w}`); };
  const saved = async id => p.evaluate(i => JSON.parse(localStorage.getItem("grappstar_testkit_1")).rows[i] || [], id);
  await p.goto(PAGE); await shot("0_start"); await fits("start");

  /* every test and part opens, fits and has tall enough buttons */
  for (const t of await p.evaluate(() => SCHEMA.tests)) {
    await p.tap("#go_" + t.id);
    for (const part of t.parts.length ? t.parts.map(x => x[0]) : [""]) {
      if (part) await p.tap("#part_" + part);
      await fits(t.id + part);
      const low = await p.evaluate(() => [...document.querySelectorAll("button, input, select, summary")].filter(e => e.offsetParent && e.getBoundingClientRect().height < 47).map(e => e.outerHTML.slice(0, 80)));
      assert.deepStrictEqual(low, [], "too low to tap");
      await shot(`${t.id}_${part}`);
    }
    await p.tap("#back");
  }

  /* T2: wrong, strange and right numbers */
  await p.tap("#go_T2");
  await p.fill("#f_place", "MADE UP garden"); await p.fill("#f_soil_no", "1"); await p.selectOption("#f_soil_kind", "sand_dry");
  await press("anchor", "the dart, drilled in"); await press("leg", "on, folded on its back");
  await p.fill("#f_rope_height_cm", "40"); await p.fill("#f_rope_dist_cm", "300"); await p.fill("#f_limit_kg", "4");
  await p.tap("#save"); assert.match(await p.textContent("#app"), /Not saved yet/); assert.strictEqual((await saved("T2")).length, 0); await shot("T2_missing");
  await p.fill("#f_peak_kg", "abc"); await p.selectOption("#f_stopped_by", "slid"); await p.tap("#save"); assert.match(await p.textContent("#box_peak_kg"), /Only a number/);
  await p.fill("#f_peak_kg", "55"); await p.tap("#save"); assert.match(await p.textContent("#box_peak_kg"), /is possible/);
  await p.fill("#f_peak_kg", "4,9"); await p.tap("#save"); assert.match(await p.textContent("#box_peak_kg"), /over your limit/); assert.match(await p.textContent("#box_peak5_kg"), /Read it from the film/); await shot("T2_strange");
  assert.strictEqual((await saved("T2")).length, 0); await p.tap("#save");
  let r = await saved("T2"); assert.strictEqual(r.length, 1); assert.strictEqual(r[0].peak_kg, "4.9"); assert.strictEqual(r[0].odd_ok, "yes"); assert.strictEqual(r[0].nr, "1");
  /* number 1 missing: said once, then it may be saved. Number 1 over number 2, or different numbers without 5 cm of way: never */
  assert.strictEqual(r[0].peak5_kg, "");
  await p.fill("#f_peak5_kg", "1.8"); await p.fill("#f_peak_kg", "1.7"); await p.selectOption("#f_stopped_by", "slid"); await p.tap("#save"); assert.match(await p.textContent("#box_peak_kg"), /never smaller/); await p.tap("#save");
  await p.fill("#f_peak5_kg", "1.5"); await p.fill("#f_slide_mm", "30"); await p.tap("#save"); assert.match(await p.textContent("#box_peak5_kg"), /have to be the same/); assert.strictEqual((await saved("T2")).length, 1);
  await p.fill("#f_slide_mm", "");
  for (const kg of ["1.62", "1,7", "1.55"]) { await p.fill("#f_peak5_kg", "1.5"); await p.fill("#f_peak_kg", kg); await p.selectOption("#f_stopped_by", "slid"); assert.match(await p.textContent("#calc"), /Number 1: 14\.7 N\. Number 2: 1\d\.\d N/); await p.tap("#save"); }
  r = await saved("T2"); assert.deepStrictEqual(r.map(x => x.nr), ["1", "2", "3", "4"]); assert.strictEqual(r[2].peak_kg, "1.7"); assert.strictEqual(r[2].peak5_kg, "1.5"); assert.match(await p.textContent("#count"), /^4 of 10/); await shot("T2_list");
  await p.tap("#same summary"); await press("anchor", "the printed plough, same mass"); assert.match(await p.textContent("#count"), /^0 of 10/);
  await p.fill("#f_peak5_kg", "0.6"); await p.fill("#f_peak_kg", "2.0"); await p.selectOption("#f_stopped_by", "moved_60"); await p.tap("#save"); r = await saved("T2"); assert.strictEqual(r[4].leg, "none"); assert.strictEqual(r[4].nr, "1");
  /* arms not down: never over half a kilo */
  await p.fill("#f_peak_kg", "1.2"); await p.selectOption("#f_stopped_by", "arms_short"); await p.tap("#save"); assert.match(await p.textContent("#box_peak_kg"), /small gear/); await shot("T2_arms");
  await p.fill("#f_peak_kg", ""); await p.tap("#save"); r = await saved("T2"); assert.strictEqual(r.length, 6); assert.strictEqual(r[5].stopped_by, "arms_short");
  { const x = p.locator("#list li button", { hasText: /Delete|Really/ }).first(); await x.tap(); await x.tap(); assert.strictEqual((await saved("T2")).length, 5); }
  /* change, delete */
  await p.locator("#list li button", { hasText: "Change" }).first().tap(); await p.fill("#f_peak_kg", "2.1"); await p.tap("#save"); r = await saved("T2"); assert.strictEqual(r.length, 5); assert.strictEqual(r[4].peak_kg, "2.1");
  const del = p.locator("#list li button", { hasText: /Delete|Really/ }).last(); await del.tap(); await del.tap(); assert.strictEqual((await saved("T2")).length, 4);
  /* files */
  let [d] = await Promise.all([p.waitForEvent("download"), p.tap("#csv")]); assert.match(d.suggestedFilename(), /^T2_pull_out_\d{4}-\d\d-\d\d\.csv$/);
  const text = fs.readFileSync(await d.path(), "utf8"), head = fs.readFileSync(path.join(__dirname, "..", "templates", "T2_pull_out.csv"), "utf8");
  assert(text.startsWith(head)); assert.strictEqual(text.trim().split("\n").length, 5);
  await p.tap("#csvtext"); assert.strictEqual(await p.inputValue("textarea"), text);
  await p.tap("#back");

  /* T5: speed, pictures in the wrong order; T4: minus sign without a minus key */
  await p.tap("#go_T5"); await p.fill("#f_place", "MADE UP"); await press("springs", "1"); await press("line", "no"); await press("body", "dummy"); await p.fill("#f_fps", "240");
  for (const [c, f] of [[0, 100], [10, 107], [20, 113], [30, 120], [40, 119], [50, 134]]) await p.fill("#f_f" + c, String(f));
  await p.tap("#save"); assert.match(await p.textContent("#box_f40"), /after the one before/); await p.fill("#f_f40", "127"); assert.match(await p.textContent("#calc"), /Speed: 4\.\d\d m\/s/); await p.tap("#save"); assert.strictEqual((await saved("T5")).length, 1);
  await p.tap("#back"); await p.tap("#go_T4"); await p.fill("#f_place", "MADE UP"); await press("springs", "1"); await press("line", "no"); await press("body", "dummy"); await p.fill("#f_start_height_cm", "34");
  await p.fill("#f_distance_cm", "205"); await p.fill("#f_side_cm", "12"); await p.tap("#box_side_cm .sign"); await p.tap("#save"); assert.strictEqual((await saved("T4"))[0].side_cm, "-12");
  await p.tap("#back");
  /* T3 counts through the page, not for each position */
  await p.tap("#go_T3"); await p.fill("#f_place", "MADE UP"); await p.fill("#f_soil_no", "1"); await p.selectOption("#f_soil_kind", "loam_settled"); await press("how", "laid down by hand");
  for (const s of ["back", "left", "back"]) { await p.selectOption("#f_start", s); await press("upright", "yes"); await p.tap("#save"); }
  assert.deepStrictEqual((await saved("T3")).map(x => x.nr), ["1", "2", "3"]); await p.tap("#back"); await shot("9_start_after");

  /* everything stays after closing; the JSON goes out and comes in again; a broken file does no harm */
  [d] = await Promise.all([p.waitForEvent("download"), p.tap("#json")]); const js = path.join(OUT, "MADE_UP_export.json"); await d.saveAs(js);
  await p.reload(); assert.match(await p.textContent("#store"), /^9 tries are kept/);
  await p.setInputFiles("#load", js); await p.waitForFunction(() => /9 were here already/.test(document.getElementById("told").textContent));
  await p.tap("summary"); const w = p.locator("button", { hasText: /Delete everything|Really/ }); await w.tap(); await w.tap(); assert.match(await p.textContent("#store"), /^0 tries/);
  await p.setInputFiles("#load", js); await p.waitForFunction(() => /^9 tries read in/.test(document.getElementById("told").textContent));
  const broken = path.join(OUT, "broken.json"); fs.writeFileSync(broken, '{"kit": 3'); await p.setInputFiles("#load", broken); await p.waitForFunction(() => /not a file of this page/.test(document.getElementById("told").textContent));

  /* a browser that keeps nothing still works and says so */
  const c2 = await b.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }), q = await c2.newPage();
  await q.addInitScript(() => Object.defineProperty(window, "localStorage", { get() { throw new Error("no"); } }));
  await q.goto(PAGE); assert.match(await q.textContent("#store"), /does not keep the numbers/); await q.tap("#go_T0"); await q.screenshot({ path: path.join(OUT, "no_storage.png") });
  assert.deepStrictEqual(errs, []);
  await b.close(); console.log("enter.html: all good, pictures in " + OUT);
})().catch(e => { console.error(e); process.exit(1); });
