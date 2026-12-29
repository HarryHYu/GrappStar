// The phone page against hour.py: 200 made-up data sets typed into the page's memory, the page's word and numbers against the program's.
// Also: a whole hour tapped through with a reload, and no forecast before the last pull.   node testkit/hour/check.js [python with numpy]
const {chromium} = require("playwright"), fs = require("fs"), os = require("os"), path = require("path"), {execFileSync} = require("child_process");
const PY = process.argv[2] || "python3", PAGE = "http://page.test/hour.html";          // served from the file: Chromium sometimes forgets a file:// page's memory on a quick reload
const HOUR = path.join(__dirname, "../../docs/report/paper/where_it_helps/experiment/hour.py"), TMP = path.join(os.tmpdir(), "hour_check.csv");
let seed = 2912; const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647, gauss = () => Math.sqrt(-2 * Math.log(rnd())) * Math.cos(2 * Math.PI * rnd());
const need = (c, m) => { if (!c) { console.error("FAIL " + m); process.exit(1); } };
(async () => {
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 360, height: 740}}), errors = [], seen = {holds: 0, WRONG: 0, open: 0};
  p.on("pageerror", e => errors.push(e.message)); p.on("request", r => need(r.url() === PAGE, "asks the network: " + r.url()));
  await p.route(PAGE, r => r.fulfill({path: path.join(__dirname, "hour.html"), contentType: "text/html"}));
  await p.goto(PAGE);
  for (let n = 0; n < 200; n++) {
    const hl = +(2.5 + rnd()).toFixed(1), hh = +(10 + 4 * rnd()).toFixed(1), power = [1, 1, .5, 0, .75, 1.3][n % 6], spread = [.03, .1, .2, .35][n % 4 === 3 ? 3 : (n / 6 | 0) % 4];
    const order = ["low", "low", "low", "low", "low", "high", "high", "high", "high", "high"].sort(() => rnd() - .5);
    const g = order.map(k => Math.round(150 * (12 / (k === "low" ? hl : hh)) ** power * Math.exp(spread * gauss())));
    await p.evaluate(s => localStorage.setItem("hour1", JSON.stringify(s)), {step: "result", car: "300", axle: "12", hl: String(hl), hh: String(hh), order, g, fix: -1});
    await p.reload();
    if (!(await p.$("#word"))) need(false, `set ${n} no result: ` + (await p.textContent("#app")).slice(0, 300) + await p.evaluate(() => localStorage.getItem("hour1")) + errors);
    const word = await p.textContent("#word"), nums = await p.textContent("#nums");
    fs.writeFileSync(TMP, await p.inputValue("#txt"));
    const out = execFileSync(PY, ["-B", HOUR, TMP]).toString();
    const want = /HOLDS/.test(out) ? "HOLDS" : /WRONG/.test(out) ? "WRONG" : "OPEN";
    const [, d, a, c, rule] = out.match(/hole: ([\d.]+) times.*sure: ([\d.]+) to ([\d.]+)\); lever rule: ([\d.]+)/);
    need(word === want, `set ${n}: page ${word}, hour.py ${want}`);
    const got = nums.match(/stood ([\d.]+) times.*sure: ([\d.]+) to ([\d.]+)\).*says ([\d.]+)\.$/s).slice(1).map(Number);
    [d, a, c, rule].forEach((v, i) => need(Math.abs(got[i] - v) < .0101, `set ${n}: numbers differ: ${nums} / ${out}`));      // a tie like 3.125 rounds differently
    seen[word === "HOLDS" ? "holds" : word === "OPEN" ? "open" : "WRONG"]++;
  }
  // opened as a file, without any network
  const f = await b.newPage(); await f.context().setOffline(true); await f.goto("file://" + path.join(__dirname, "hour.html")); need(await f.$("#car"), "does not open as a file"); await f.close();
  // one whole hour, tapped, reloaded in the middle
  await p.evaluate(() => localStorage.clear()); await p.reload();
  for (const [id, v] of [["car", "300"], ["axle", "12"], ["hl", "3,0"], ["hh", "12"]]) await p.fill("#" + id, v);
  await p.click("#next"); await p.click("#next");
  const noForecast = async where => need(!/forecast|lever rule says|times the pull/i.test(await p.textContent("#app")) && !(await p.$("#forecast")), "forecast shown early: " + where);
  for (let i = 0; i < 10; i++) {
    await noForecast("pull " + (i + 1));
    const low = (await p.textContent(".hole")).startsWith("LOW");
    for (const c of String(low ? 610 + i : 160 + i)) await p.click(`[data-k="${c}"]`);
    await p.click("#ok");
    if (i === 2) { await p.click("#back"); await p.click("#back"); need((await p.textContent("#app")).includes("4 of 10"), "cancel of a correction"); }
    if (i === 4) { const before = await p.textContent("#app"); await p.reload(); need(before.replace(/\s+/g, "") === (await p.textContent("#app")).replace(/\s+/g, ""), "not the same after reload"); }
  }
  await noForecast("check");
  await p.click('[data-i="0"]'); await noForecast("correcting");
  const fix = (await p.textContent(".hole")).startsWith("LOW") ? "600" : "150";
  for (const c of fix) await p.click(`[data-k="${c}"]`);
  await p.click("#ok"); await p.reload(); await noForecast("check after reload"); await p.click("#next");
  need((await p.textContent("#word")) === "HOLDS", "tapped hour should hold");
  need((await p.inputValue("#txt")).split("\n")[1].split(",")[5] === fix, "correction lost");
  need(!errors.length, errors.join(" | "));
  console.log(`200 made-up sets: same word and same numbers as hour.py (holds ${seen.holds}, WRONG ${seen.WRONG}, open ${seen.open}). Tapped hour, reload, correction: ok.`);
  await b.close();
})();
