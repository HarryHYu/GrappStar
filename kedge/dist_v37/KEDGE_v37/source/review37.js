// node review36.js OUT views.json -> OUT/review/*.png. views: [name, leg, deploy, [tx,ty,tz], dist, az, el, cutAxis?, cutVal?, hide?, flags?, explode?, show?]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const OUT = path.resolve(process.argv[2] || 'out37');
const ROOT = path.resolve(__dirname);
const RD = path.join(OUT, process.argv[4] || 'review'); fs.mkdirSync(RD, { recursive: true });
const PORT = 8790 + Math.floor(Math.random() * 100);
const srv = http.createServer((q, s) => {
  let u = decodeURIComponent(q.url.split('?')[0]);
  let f = u === '/' || u === '/index.html' ? path.join(ROOT, 'viewer.html') : path.join(OUT, u);
  fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200); s.end(d); });
}).listen(PORT);
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1100, height: 760 } });
  await p.route('**/three.min.js', r => r.fulfill({ path: path.join(ROOT, 'vendor/three.min.js') }));
  await p.goto(`http://localhost:${PORT}/index.html`);
  await p.waitForFunction(() => window.AUD && window.AUD.ready(), null, { timeout: 120000 });
  await p.evaluate(() => document.body.classList.add('shot'));
  const P = await p.evaluate(() => J.P);
  const V = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
  for (const v of V) {
    let [n, k, d, t, r, a, e, ca, cv, hide, flags, ex, show] = v;
    k = k === 'K' ? P.LEG_DEG : k; d = d === 'D' ? P.DEPLOY_DEG : d;
    await p.evaluate(([k, d, t, r, a, e, ca, cv, hide, flags, ex, show]) => { const f = flags || [true, true, false]; AUD.flags(f[0], f[1], f[2]); AUD.exp(ex || 0);
      if (show) AUD.show(show); else AUD.hide(hide || []); AUD.cut(ca || 'y', ca ? cv : 999); AUD.pose(k, d); AUD.cam(t, r, a, e); }, [k, d, t, r, a, e, ca, cv, hide, flags, ex, show]);
    await p.waitForTimeout(600);
    await p.screenshot({ path: path.join(RD, n + '.png') });
  }
  await b.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
