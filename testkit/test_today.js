// today.html on a phone (390 x 844), walked through as four people; and no test folder of testkit is lost.   node testkit/test_today.js
const {chromium} = require("playwright"), fs = require("fs"), path = require("path");
const URL = "http://page.test/today.html", FILE = path.join(__dirname, "today.html"), page = fs.readFileSync(FILE, "utf8");
const need = (c, m) => { if (!c) { console.error("FAIL " + m); process.exit(1); } };
// folders that are no test: paper tables, real numbers, checks of the programs, helper programs
const NOT_A_TEST = ["data", "templates", "tests", "tools"];
for (const d of fs.readdirSync(__dirname, {withFileTypes: true})) if (d.isDirectory() && !NOT_A_TEST.includes(d.name) && !d.name.startsWith("_"))
  need(page.includes(`"${d.name}/`) || (d.name === "beach_hour" && page.includes("beach_hour/")), `folder ${d.name} is not on today.html`);
(async () => {
  const b = await chromium.launch(), seen = [], errors = [];
  async function walk(who, taps, more) {
    const c = await b.newContext({viewport: {width: 390, height: 844}, hasTouch: true}), p = await c.newPage();
    p.on("pageerror", e => errors.push(e.message)); await p.route(URL, r => r.fulfill({path: FILE, contentType: "text/html"})); await p.goto(URL);
    for (const [row, v] of taps) await p.click(`#${row} button[data-v="${v}"]`);
    need(await p.evaluate(() => document.documentElement.scrollWidth <= 390), who + ": wider than the phone");
    const name = (await p.textContent("#card h2")).trim(), start = await p.$("#card a.go");
    need(start, who + ": nothing to open");
    const size = await p.$eval("#card h2", e => parseFloat(getComputedStyle(e).fontSize)); need(size >= 30, who + ": name is small");
    if (await p.isVisible("#jump")) { await p.click("#jump"); need((await start.boundingBox()).y < 800, who + ": the jump button does not show the test"); }
    seen.push(`${who}: ${taps.length} taps + 1 to open "${name}"`);
    if (more) await more(p);
    await c.close();
  }
  await walk("evening, indoors, kitchen scale and toy car", [["where", "i"], ["mins", "15"], ["have", "kitchen"], ["have", "car"]], async p => {
    need((await p.textContent("#card h2")).includes("Tow test"), "indoors should give the tow test");
    await p.fill("#res", "92 %"); await p.click("#tick");
    await p.click('#mins button[data-v="60"]'); need(!(await p.textContent("#card h2")).includes("Tow"), "a done test comes again");
    const first = await p.textContent("#card h2"); await p.click("#next"); need(await p.textContent("#card h2") !== first, "another one does nothing");
    const second = await p.textContent("#card h2"); await p.reload(); need(await p.textContent("#card h2") === second, "after coming back, another test is shown");
    await p.fill("#res", "<b>x</b> $& @"); await p.click("#tick");
    const t = await p.inputValue("#text"); need(t.includes("92 %") && t.includes("<b>x</b> $& @") && t.split("\n").filter(l => l.includes(" | ")).length === 2, "text for the chat: " + t);
    need(!(await p.$("#done li b b")), "typed markup became markup");
    await p.click("summary"); await p.selectOption("#which", "back"); await p.fill("#other", "7"); await p.click("#add");
    need((await p.inputValue("#text")).includes("7 of 10"), "a result of another test");
    await p.click('#done button[data-undo="back"]'); need(!(await p.inputValue("#text")).includes("7 of 10"), "undo");
  });
  await walk("garden, 30 minutes, no scale, nothing else", [["where", "g"], ["mins", "30"]], async p => {
    need((await p.textContent("#card")).includes("No test fits yet"), "should say honestly that no test fits");
  });
  await walk("garden, 30 minutes, radio toy car, no scale", [["where", "g"], ["mins", "30"], ["have", "rc"]], async p => need((await p.textContent("#card h2")).includes("drive back"), "drive back expected"));
  await walk("beach with an adult and a toy car", [["where", "b"], ["mins", "60"], ["have", "adult"], ["have", "car"], ["have", "kitchen"]]);
  await walk("beach with an adult, nothing else", [["where", "b"], ["mins", "60"], ["have", "adult"]], async p => need((await p.textContent("#card")).includes("Stop at 3 kg"), "beach stop"));
  await walk("never heard of it: indoors, 15 minutes, nothing", [["where", "i"], ["mins", "15"]]);
  // every answer: never a test whose needs are missing, never outdoors-deep without plans
  const p = await b.newPage(); await p.route(URL, r => r.fulfill({path: FILE, contentType: "text/html"})); await p.goto(URL);
  const bad = await p.evaluate(() => { const out = [], all = HAVE.concat(MORE).map(x => x[0]);
    for (const [w] of WHERE) for (const [m] of MINS) for (let k = 0; k < 400; k++) {
      S = {where: w, min: m, have: all.filter((_, i) => (k * 2654435761 >>> i) & 1), done: {}, when: {}, pick: ""}; render();
      const t = T.find(x => x.name === document.querySelector("#card h2").textContent);
      if (t && (missing(t).length || !t.where.includes(w) || t.min > m || (w === "b" && !S.have.includes("adult")))) out.push(t.id + " " + w + " " + m + " " + S.have);
    } return out.slice(0, 3); });
  need(!bad.length, "offered without what it needs: " + bad);
  need(!errors.length, errors.join());
  console.log(seen.join("\n") + "\nall test folders are on the page. ok");
  await b.close();
})();
