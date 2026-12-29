// Drives by_eye.html in Chromium on a phone-sized screen with films of by_eye_films.py. A PERFECT EYE types the true number
// of every picture shown (no person was timed). Run: node by_eye_trial.js FOLDER [screenshots folder]
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
(async () => {
  const dir = process.argv[2], shots = process.argv[3], truth = JSON.parse(fs.readFileSync(path.join(dir, "truth.json")));
  const b = await chromium.launch();
  const out = [];
  for (const f of truth) {
    const c = await b.newContext({ viewport: { width: 390, height: 844 }, acceptDownloads: true });
    const p = await c.newPage(), errors = [], net = [];
    p.on("pageerror", e => errors.push(String(e)));
    p.on("request", r => { if (!/^(file|blob|data):/.test(r.url())) net.push(r.url()) });
    await p.goto("file://" + path.join(__dirname, "by_eye.html"));
    const t0 = Date.now();
    await p.setInputFiles("#file", path.join(dir, f.file));
    await p.waitForSelector("#read:not(.hide), #nofilm:not(.hide)", { timeout: 180000 });
    const scan = (Date.now() - t0) / 1000;
    if (await p.isVisible("#nofilm")) { out.push({ file: f.file, opened: false, errors }); await c.close(); continue }
    const size = await p.evaluate(() => [v.videoWidth, v.videoHeight]);
    let n = 0, first = null, shot = false;
    while (await p.isVisible("#read")) {
      await p.waitForFunction(() => S && Math.abs(v.currentTime - S.t) < 0.02 && !v.seeking);
      const t = await p.evaluate(() => S.t), round = await p.evaluate(() => S.round);
      if (round === 2 && first === null) first = Math.max(...await p.evaluate(() => S.reads.map(r => r.kg)));
      if (shots && !shot && n === 4) { await p.screenshot({ path: path.join(shots, f.kind + ".png") }); shot = true }
      const val = f.values[Math.min(f.values.length - 1, Math.floor(t * 10 + 1e-6))];
      const before = await p.textContent("#count");
      await p.fill("#kg", val.toFixed(2)); await p.click("#next"); n++;
      await p.waitForFunction(b => !document.querySelector("#slide:not(.hide)") ? document.getElementById("count").textContent !== b : true, before);
    }
    await p.click("#done");
    const csv = await p.inputValue("#csv"), lines = csv.trim().split("\n"), head = lines[0].split(",");
    const peak = parseFloat(lines[1].split(",")[head.indexOf("peak_kg")]), top = Math.max(...f.values);
    if (shots) await p.screenshot({ path: path.join(shots, f.kind + "_end.png") });
    out.push({ file: f.file, opened: true, size, scan: +scan.toFixed(1), pictures: n, first_round: first, found: peak, top, short_pct: +(100 * (top - peak) / top).toFixed(1), errors, net });
    await c.close();
  }
  await b.close();
  console.log(JSON.stringify(out));
  for (const r of out) console.log(JSON.stringify(r));
  fs.writeFileSync(path.join(dir, "trial.json"), JSON.stringify(out));
})();
