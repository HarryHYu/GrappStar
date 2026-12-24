// A slow phone on a slow line: how long until the buttons work? node test_slow.js        Simulated: processor 4 times slower, from a small web server on this machine;
// slow: 1.6 Mbit/s, 150 ms. bad: 0.4 Mbit/s, 400 ms (a garden with one bar)
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), B = fs.readFileSync(path.join(__dirname, 'fix_it.html'));
(async () => {
  const s = http.createServer((q, r) => { r.setHeader('content-type', 'text/html'); r.end(B) }).listen(0), b = await chromium.launch(), bad = [];
  for (const [name, speed, lat] of [['slow', 2e5, 150], ['bad', 5e4, 400]]) {
    const x = await b.newContext({ viewport: { width: 390, height: 844 } }), p = await x.newPage(), c = await x.newCDPSession(p); p.on('pageerror', e => bad.push(e.message));
    await c.send('Network.enable'); await c.send('Network.emulateNetworkConditions', { offline: false, latency: lat, downloadThroughput: speed, uploadThroughput: 2e4 }); await c.send('Emulation.setCPUThrottlingRate', { rate: 4 });
    const t0 = Date.now(), t = () => ((Date.now() - t0) / 1e3).toFixed(1), at = i => p.waitForFunction(i => document.querySelector('#m').dataset.page == i && !document.querySelector('#m').dataset.wait, i, { polling: 50, timeout: 120000 }); p.goto(`http://localhost:${s.address().port}/`, { timeout: 200000 }).catch(() => 0);
    await p.waitForFunction(() => document.querySelector('#m button'), null, { timeout: 60000, polling: 50 }); await p.click('#dang'); await at('danger'); const a = t(); await p.click('#m button >> nth=0'); await at('x_fire'); const f = t();
    await p.click('#first'); await at('home'); await p.click('#m .menu button >> nth=0'); await at('m_small'); const m = t();
    console.log(`${name}: Danger now after ${a} s, what to do in a fire after ${f} s, the small tests after ${m} s`); if (f > 3.5) bad.push(name + ': danger too slow');
    if (name == 'slow') { await p.waitForFunction(() => [...document.querySelectorAll('#m img')].every(i => i.complete && i.naturalWidth > 20), null, { timeout: 120000, polling: 100 }); console.log(`${name}: all pictures after ${t()} s`); if (await p.getAttribute('#m', 'data-page') != 'm_small') bad.push('the page jumped when the pictures came') }
    await x.close() }
  console.log(bad.length ? bad.join('\n') + '\nWRONG' : 'ALL PASS'); await b.close(); s.close(); process.exit(bad.length ? 1 : 0) })();
