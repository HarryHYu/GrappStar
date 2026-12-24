// Three made-up gardens, typed into the real phone page and saved with its own button. node make_pretend.js   -> pretend/PRETEND_garden_*.csv   (every number is dice)
const {chromium, devices} = require('playwright'), fs = require('fs'), path = require('path'), A = require('assert'), O = path.join(__dirname, 'pretend');
let q = 1; const die = () => (q = q * 16807 % 2147483647) / 2147483647, bell = s => s * Math.sqrt(-2 * Math.log(die())) * Math.cos(2 * Math.PI * die());
const T = 'thick stick', L = 'long screw', M = 'middle stick';
// middle kilos of the three pieces, scatter of a round, scatter of one pull, factor on day two, what goes wrong
const G = {
  clear_yes: {seed: 11, kg: {[T]: 6.0, [L]: 6.2, [M]: 4.1}, round: .12, pull: .13, two: 1.05, bad: {'5 thick stick': 'stone'}},
  clear_no: {seed: 23, kg: {[T]: 6.4, [L]: 4.2, [M]: 4.3}, round: .12, pull: .13, two: .95, bad: {'9 middle stick': 'stone'}},
  muddle: {seed: 5, kg: {[T]: 5.4, [L]: 5.0, [M]: 4.7}, round: .2, pull: .36, two: .6, rain: true, bad: {'3 long screw': 'stone', '10 middle stick': 'broke'}},
};
(async () => {
  const b = await chromium.launch(); fs.mkdirSync(O, {recursive: true});
  for (const [name, g] of Object.entries(G)) {
    q = g.seed; for (let i = 0; i < 9; i++) die(); const c = await b.newContext({...devices['Pixel 7'], acceptDownloads: true}), p = await c.newPage(); p.on('dialog', d => d.accept()); await p.clock.install({time: new Date('2026-12-28T18:00:00')}); await p.goto('file://' + path.join(__dirname, '../results/ENTER_PULLS.html')); await p.waitForSelector('body[data-ready]');
    const spare = Object.keys(g.bad).length, last = 12 + spare;
    for (let r = 1; r <= last; r++) {
      if (r === 7) await p.clock.setFixedTime(new Date('2026-12-29T18:00:00'));
      const f = Math.exp(bell(g.round)) * (r > 6 ? g.two : 1);
      for (const x of [T, L, M]) {
        const bad = g.bad[`${r} ${x}`], kg = Math.min(15, g.kg[x] * f * Math.exp(bell(g.pull))), note = 'PRETEND' + (g.rain && r > 6 ? ', rain' : '') + (bad === 'broke' ? ', cracked under the ring' : '');
        await p.fill('#round', String(r)); await p.selectOption('#piece', x); await p.click(`#end button:has-text("${bad || (kg >= 15 ? 'limit' : 'out')}")`); await p.fill('#kg', bad ? '' : kg.toFixed(2)); await p.fill('#note', note); await p.click('#save');
        if (/Press save again/.test(await p.textContent('#msg'))) await p.click('#save'); A.doesNotMatch(await p.getAttribute('#msg', 'class'), /bad/, await p.textContent('#msg')); A.doesNotMatch(await p.textContent('#msg'), /Press save again/);
      }
    }
    const [d] = await Promise.all([p.waitForEvent('download'), p.click('#csv')]); await d.saveAs(path.join(O, `PRETEND_garden_${name}.csv`)); console.log(name, d.suggestedFilename(), (last * 3) + ' lines'); await c.close();
  }
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
