// Opens car_film.html at phone size, reads each film given, writes FILM.page.csv. CPU=4 slows the processor four times.
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
(async () => {
  const b = await chromium.launch(), c = await b.newContext({ viewport: { width: 390, height: 844 } }), p = await c.newPage();
  const errors = []; p.on("pageerror", e => errors.push(String(e)));
  if (process.env.CPU) await (await c.newCDPSession(p)).send("Emulation.setCPUThrottlingRate", { rate: +process.env.CPU });
  await p.goto("file://" + path.join(__dirname, "car_film.html"));
  for (const f of process.argv.slice(2)) {
    const t0 = Date.now();
    await p.setInputFiles("#file", f);
    await p.waitForSelector("#check:not(.hide)", { timeout: 60000 });
    if (process.env.SHOTS) await p.screenshot({ path: process.env.SHOTS + "/check.png" });
    await p.click("#go");
    await p.waitForSelector("#result:not(.hide)", { timeout: 900000 });
    const secs = (Date.now() - t0) / 1000;
    fs.writeFileSync(f + ".page.csv", await p.inputValue("#csv"));
    console.log(path.basename(f), secs.toFixed(1) + " s", await p.textContent("#said"));
    if (process.env.SHOTS) { await p.waitForTimeout(6500); await p.screenshot({ path: process.env.SHOTS + "/result.png", fullPage: true }) }
    await p.click("#next");
  }
  if (errors.length) { console.log("ERRORS", errors); process.exit(1) }
  await b.close();
})();
