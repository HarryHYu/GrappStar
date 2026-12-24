/* Can the student lose a morning's numbers? Both phone pages, every way we could think of that can be played here. All numbers MADE UP.   node testkit/tests/lose_test.js [folder for pictures]
   Not played here, because it needs a real iPhone: a page inside another page (the Claude app) forgets everything when the app is closed; seen once by hand with WebKitGTK, and webkit.org/tracking-prevention says so. */
"use strict";
const { chromium } = require("playwright"), fs = require("fs"), path = require("path"), http = require("http"), assert = require("assert");
const R = path.resolve(__dirname, "..", ".."), FILES = { kit: path.join(R, "testkit", "enter.html"), pulls: path.join(R, "docs", "next_version", "anchor_tests", "results", "ENTER_PULLS.html") }, SHOTS = process.argv[2];
let checks = 0, port = 0; const is = (a, b, w) => { checks++; assert.deepStrictEqual(a, b, w); }, ok = (a, w) => { checks++; assert(a, w); };
const srv = http.createServer((q, a) => { const k = q.url.slice(1), f = /^frame_/.test(k); if (!FILES[f ? k.slice(6) : k]) { a.statusCode = 404; return a.end(); } a.setHeader("content-type", "text/html; charset=utf-8"); a.end(f ? `<body style="margin:0"><iframe sandbox="allow-scripts allow-same-origin" style="width:320px;height:560px;border:0" src="http://127.0.0.1:${port}/${k.slice(6)}"></iframe>` : fs.readFileSync(FILES[k])); });
const PAGE = {
  kit: { key: "grappstar_testkit_1", one: 1, n: p => p.evaluate(() => total()), text: p => p.evaluate(() => allText()), read: (p, t) => p.evaluate(t => { readIn(t); render(); }, t),
    add: (p, a, b) => p.evaluate(([a, b]) => { Object.assign(same("T9"), { soil_no: "1", soil_kind: "bed_dug", stick_mm: "20", deep_mm: "100", limit_kg: "15" }); for (let i = a; i <= b; i++) rows("T9").push({ date: "2026-12-28", place: "MADE UP", soil_no: "1", soil_kind: "bed_dug", stick_mm: "20", deep_mm: "100", limit_kg: "15", nr: String(i), guess: "2", peak_kg: String(2 + i / 10), stopped_by: "moved", left_out: "no", row_id: newId() }); save(); at = { s: "test", id: "T9", part: "" }; render(); }, [a, b]) },
  pulls: { key: "garden_pulls_v1", one: 3, n: p => p.evaluate(() => S.rows.length), text: p => p.evaluate(() => allText()), read: (p, t) => p.evaluate(t => readText(t), t),
    add: (p, a, b) => p.evaluate(([a, b]) => { for (let i = a; i <= b; i++) for (const x of T3) S.rows.push({ id: newId(), v: 0, t: Date.now(), typed: "2026-12-28", way: "level", soil: "settled soil", round: String(i), piece: x, kg_first_5cm: String(4 + i / 10), kg_60_to_120cm: "0", end: "out", note: "MADE UP" }); fresh(); keep(); }, [a, b]) } };
(async () => {
  await new Promise(r => srv.listen(0, r)); port = srv.address().port; const b = await chromium.launch(), errs = [];
  const phone = () => b.newContext({ viewport: { width: 320, height: 568 }, isMobile: true, hasTouch: true });
  const done = p => p.evaluate(() => KEPT.done()).then(() => p.waitForTimeout(60)), words = p => p.evaluate(() => document.body.innerText.replace(/\s+/g, " "));
  const seen = (p, q) => p.evaluate(q => { const e = document.querySelector(q); return !!e && e.getClientRects().length > 0; }, q), fits = async (p, w) => ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), w + ": wider than the phone");
  for (const k of ["kit", "pulls"]) {
    const X = PAGE[k], U = "http://localhost:" + port + "/" + k, six = 6 * X.one, open = async c => { const p = await c.newPage(); p.on("pageerror", e => errs.push(String(e))); await p.goto(U); await done(p); return p; };
    const wipe = async p => { const s = await p.context().newCDPSession(p); await s.send("Storage.clearDataForOrigin", { origin: "http://localhost:" + port, storageTypes: "all" }); }, shot = async (p, n) => { if (SHOTS) await p.screenshot({ path: path.join(SHOTS, k + "_" + n + ".png") }); };

    /* the tab is closed, the page is loaded without net, the net comes back. The paper is named as the first record */
    const c = await phone(); let p = await open(c); ok(/paper form first\. This page is only the second copy/.test(await words(p)), k + ": the paper is not named as the first record"); await fits(p, k + " empty"); await shot(p, "empty"); await X.add(p, 1, 6); await done(p); await p.close(); p = await open(c); is(await X.n(p), six, k + ": tab closed");
    await c.setOffline(true); await p.reload().then(() => ok(false, "came without net"), () => {}); await c.setOffline(false); await p.close(); p = await open(c); is(await X.n(p), six, k + ": loaded without net");

    /* what has not left the phone is still known after loading again, and the text stays in sight after the copy */
    if (k === "kit") await p.evaluate(() => { at = { s: "test", id: "T9", part: "" }; render(); }); ok(await seen(p, "#copyall"), k + ": no copy after a round"); ok(new RegExp(": " + six + " (tries|pulls) not copied yet").test(await p.textContent("#copyall")), await p.textContent("#copyall")); await fits(p, k + " copy"); await p.locator("#copyall").scrollIntoViewIfNeeded(); await shot(p, "copy");
    await c.grantPermissions(["clipboard-read", "clipboard-write"]); await p.tap("#copyall"); await p.waitForFunction(() => /Copied/.test(document.getElementById("alltold").textContent)); ok(await seen(p, "#alltext"), k + ": the text hides itself"); const text = await p.inputValue("#alltext"); ok(text.length > 500); is(await p.evaluate(() => navigator.clipboard.readText()), text); await shot(p, "copied"); await done(p); await p.close(); p = await open(c);
    if (k === "kit") await p.evaluate(() => { at = { s: "test", id: "T9", part: "" }; render(); }); is(await seen(p, "#copyall"), false, k + ": asks again for what was copied");

    /* the browser has thrown the site's data away: the page says what to do, and the text brings all back, once */
    await wipe(p); await p.reload(); await done(p); is(await X.n(p), 0); ok(/Did you have (numbers|some) here before\? Then this browser has forgotten them/.test(await words(p)), k + ": an empty page after a week says nothing"); await p.tap("#bring"); await p.waitForTimeout(80); ok(await seen(p, "#paste"), k + ": no place to paste"); await shot(p, "bring");
    await p.fill("#paste", "Hello, my numbers:\n" + text + "\nbye"); await p.tap("#readgo"); is(await X.n(p), six, k + ": the text does not bring them back"); await X.read(p, text); is(await X.n(p), six, k + ": pasted twice, there twice"); await done(p); await c.close();

    /* the data goes while the page is open: the next save puts everything back */
    { const c = await phone(), p = await open(c); await X.add(p, 1, 3); await done(p); await wipe(p); await X.add(p, 4, 4); await done(p); is(await X.n(await open(c)), 4 * X.one, k + ": cleared while open"); await c.close(); }

    /* the store is full in the middle of the morning: said at once, where the student is, also in the middle of a try */
    { const c = await phone(), p = await open(c); await X.add(p, 1, 3); await done(p); await p.evaluate(() => { const full = () => { throw new DOMException("full", "QuotaExceededError"); }; Storage.prototype.setItem = full; IDBObjectStore.prototype.put = function () { this.transaction.abort(); }; }); await X.add(p, 4, 4); await done(p);
      ok(/CANNOT KEEP YOUR NUMBERS/.test(await words(p)), k + ": full, and nothing is said"); ok(await p.evaluate(() => parseFloat(getComputedStyle(document.querySelector("#notkept,.loud")).fontSize)) >= 22, "the warning is small"); ok(await seen(p, "#copyall")); await fits(p, k + " full"); await shot(p, "full"); await p.locator("#copyall").scrollIntoViewIfNeeded(); await p.evaluate(() => { document.execCommand = () => false; navigator.clipboard.writeText = () => Promise.reject(new Error("no")); }); await p.tap("#copyall"); await p.waitForFunction(() => /Press long/.test(document.getElementById("alltold").textContent)); ok(await seen(p, "#alltext"));
      if (k === "kit") { await p.evaluate(() => go("home")); await p.tap("#go_T9"); await p.tap("#go"); if (await seen(p, "#go")) await p.tap("#go"); ok(await seen(p, "#strip"), "in the middle of a try nothing is said"); await fits(p, "strip"); await shot(p, "strip"); ok(await p.evaluate(() => { const e = document.querySelector(".keys"); return !e || e.getBoundingClientRect().bottom <= document.getElementById("act").getBoundingClientRect().top + 1; }), "the line pushes the keys under the button"); }
      await c.close(); }

    /* refused from the start: said before the first number */
    { const c = await phone(); await c.addInitScript(() => ["localStorage", "indexedDB"].forEach(x => Object.defineProperty(window, x, { get() { throw new Error("no"); } }))); const p = await open(c); ok(/CANNOT KEEP YOUR NUMBERS/.test(await words(p)), k + ": refused, and nothing is said"); await shot(p, "refused"); await c.close(); }

    /* the same phone, inside another page: another store. It says that it may forget, and after each round to copy */
    { const c = await phone(), p = await open(c); await X.add(p, 1, 3); await done(p); const f = await c.newPage(); await f.goto("http://localhost:" + port + "/frame_" + k); await f.waitForTimeout(500); const g = f.frames()[1]; is(await X.n(g), 0, "one store for both, then the words are wrong"); ok(/the Claude app and the browser do not know each other's numbers/.test(await words(g)));
      await X.read(g, await X.text(p)); is(await X.n(g), 3 * X.one); if (k === "kit") await g.evaluate(() => { at = { s: "home" }; render(); }); ok(/may forget all numbers as soon as the app or the browser is closed\. Copy everything after every round/.test(await words(g)), k + ": in a frame it promises too much"); await shot(f, "frame"); await c.close(); }

    /* a new page online between two mornings: numbers of the oldest format, only in localStorage, no counts, no marks */
    { const c = await phone(); let p = await open(c); await X.add(p, 1, 6); await done(p); const old = await p.evaluate(key => { const d = JSON.parse(localStorage.getItem(key)); ["out", "halt", "drafts", "gone", "half", "del"].forEach(x => delete d[x]); return JSON.stringify(d); }, X.key); await wipe(p); await p.goto("http://localhost:" + port + "/nothing"); await p.evaluate(([key, t]) => localStorage.setItem(key, t), [X.key, old]); await p.close(); p = await open(c); is(await X.n(p), six, k + ": the new page does not know the old numbers"); await X.add(p, 7, 7); await done(p); is(await X.n(await open(c)), six + X.one); await c.close(); }

    /* two phones: each has its half, both texts read in on both. A correction made on one comes along */
    { const c1 = await phone(), c2 = await phone(), p = await open(c1), q = await open(c2); await X.add(p, 1, 6); await X.add(q, 7, 12); await X.read(q, await X.text(p)); await X.read(p, await X.text(q)); is([await X.n(p), await X.n(q)], [2 * six, 2 * six], k + ": two phones");
      if (k === "kit") { await p.evaluate(() => { const r = rows("T9")[0]; r.changed = "peak_kg 2.1 > 2.4"; r.peak_kg = "2.4"; save(); }); await X.read(q, await X.text(p)); is(await q.evaluate(id => rows("T9").filter(r => r.row_id === id)[0].peak_kg, await p.evaluate(() => rows("T9")[0].row_id)), "2.4", "a correction gets lost between two phones"); is(await X.n(q), 2 * six); }
      else { const c3 = await phone(), r = await open(c3); await X.add(r, 1, 6); await X.read(r, await X.text(p)); is(await X.n(r), 2 * six, "the same paper typed on both phones: there twice"); await r.evaluate(() => readText(table("level").replace(/,4\.1,/g, ",4.9,"))); ok(/pulls are here, 36 are in the text/.test(await r.textContent("#msg"))); await r.locator("#msg button", { hasText: "Add them" }).tap(); is(await X.n(r), 2 * six + 3); ok(/There twice: round 1/.test(await r.textContent("#twice")), "two different numbers for one pull and nothing is said"); await c3.close(); }
      await c1.close(); await c2.close(); }
  }
  is(errs, []); await b.close(); srv.close(); console.log("Lose a morning, both pages: tab, no net, site data gone, store full or refused, frame, new version, two phones: " + checks + " checks passed.");
})().catch(e => { console.error(String(e.stack || e).slice(0, 1500)); process.exit(1); });
