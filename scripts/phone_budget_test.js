// How long until the first button works on a slow phone with a slow line? Red above the limit.
//   node scripts/phone_budget_test.js            needs playwright with Chromium. Simulated: processor 4 times slower, 1.6 Mbit/s, 150 ms, packed like a web host does.
// A new phone page? Add a line: name, file, what is true when its first button works, and a limit only when it has a reason.
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), zlib = require('zlib');
const ROOT = path.resolve(__dirname, '..'), LIMIT = 5, has = s => `!!document.querySelector(${JSON.stringify(s)})`, site = `!document.documentElement.classList.contains('nojs')`;
const PAGES = [
  ['Help page', 'docs/build/fix_it/fix_it.html', has('.menu button'), 20, 'its owner is making it faster'],
  ['Measuring page', 'testkit/enter.html', has('#go_T9')], ['Pull form', 'docs/next_version/anchor_tests/results/ENTER_PULLS.html', has('body[data-ready]')],
  ['Wiring guide', 'docs/build/wire_guide_launcher.html', has('#gob')], ['Practice', 'docs/learn/practice/index.html', has('#start')], ['Judges', 'docs/learn/judges/judges.html', has('#quick')],
  ['Film shots', 'docs/report/rough_cut/shots.html', has('#f_dart')], ['Morning page', 'docs/build/today_page/today.html', `document.querySelectorAll('button').length>2`], ['Build it in 3D', 'base/print_sets/BUILD_IN_3D.html', has('#chs button')],
  ['Dart viewer', 'kedge/pub39/index.html', `!!document.querySelector('#toggle').onclick`],
  ...['index', 'dart', 'launcher', 'films', 'proof', 'why', 'build', 'next', 'try', 'data', 'story'].map(n => ['Website, ' + n, `site/${n}.html`, site]),
];
// the 3D program library comes from outside; here from the copy in the project, on the same slow line
const LIB = { 'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js': '/base/tools/web/vendor/three.min.js', 'https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js': '/base/tools/web/vendor/OrbitControls.js' };
const TYPE = { html: 'text/html', js: 'text/javascript', css: 'text/css', svg: 'image/svg+xml', json: 'application/json', webp: 'image/webp', jpg: 'image/jpeg', png: 'image/png', mp4: 'video/mp4' };
const server = http.createServer((q, r) => {
  const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])), e = f.split('.').pop();
  if (!f.startsWith(ROOT + path.sep) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  let b = fs.readFileSync(f); const h = { 'content-type': TYPE[e] || 'application/octet-stream' };
  if (e === 'html') { let t = b.toString(); for (const [a, c] of Object.entries(LIB)) t = t.split(a).join(c); b = Buffer.from(t); }
  if (['html', 'js', 'css', 'svg', 'json'].includes(e)) { b = zlib.gzipSync(b); h['content-encoding'] = 'gzip'; }
  h['content-length'] = b.length; r.writeHead(200, h); r.end(b);
});
server.listen(0, '127.0.0.1', async () => {
  const b = await chromium.launch(), rows = []; let red = 0;
  for (const [name, file, ready, limit = LIMIT, why = ''] of PAGES) {
    const c = await b.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }), p = await c.newPage(); p.setDefaultTimeout(60000);
    await c.route(/^https?:\/\/(?!127\.0\.0\.1)/, x => x.abort());                     // fonts from outside: the page must work without them
    const s = await c.newCDPSession(p); await s.send('Network.enable'); await s.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 2e5, uploadThroughput: 9e4 }); await s.send('Emulation.setCPUThrottlingRate', { rate: 4 });
    let t = Infinity; const t0 = Date.now();
    try { await p.goto(`http://127.0.0.1:${server.address().port}/${file}`, { waitUntil: 'commit' }); await p.waitForFunction(`(()=>{try{return ${ready}}catch(e){return false}})()`, null, { polling: 50 }); t = (Date.now() - t0) / 1000; } catch (e) { why = String(e.message).split('\n')[0]; }
    const bad = t > limit; red += bad; rows.push([name, t.toFixed(1), limit, bad ? 'RED' : '', why]); console.log(`${bad ? 'RED ' : '    '}${name.padEnd(20)} ${t.toFixed(1).padStart(5)} s   limit ${limit} s ${why}`); await c.close();
  }
  const i = process.argv.indexOf('--table'); if (i > 0) fs.writeFileSync(process.argv[i + 1], ['| Page | Seconds until the first button works | Limit, s |', '|---|---|---|', ...rows.map(r => `| ${r[0]} | ${r[1]} | ${r[2]}${r[4] ? ', ' + r[4] : ''} |`)].join('\n') + '\n');
  await b.close(); server.close(); console.log(red ? `${red} too slow` : 'all within the limit'); process.exit(red ? 1 : 0);
});
