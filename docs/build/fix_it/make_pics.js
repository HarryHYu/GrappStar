// Board pictures with the two meter tips on the real pads. The drawings and the places of the pads come from the two wiring guides,
// so a picture can never show another pad than the guide does. Usage: node make_pics.js   (writes pics/b_*.png)
// Spec: name: 'guide pad=r pad=b pad=y'   r red tip, b black tip, y "look here", n only the drawing
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), ROOT = path.resolve(__dirname, '../../..');
const G = { d: 'kedge/pack_v37/wire_guide.html', l: 'docs/build/wire_guide_launcher.html' };
const S = JSON.parse(fs.readFileSync(path.join(__dirname, 'boards.json')));
const T = {   // simple drawings of things that no drawing in the repository shows
  t_wifi: '<rect x="118" y="8" width="94" height="164" rx="12" fill="#fff" stroke="#000" stroke-width="5"/><path d="M130 24H200V148H130z" fill="#f3f3f3" stroke="#000" stroke-width="2"/><g fill="none" stroke="#000" stroke-width="7" stroke-linecap="round"><path d="M141 72q24-24 48 0"/><path d="M151 85q14-14 28 0"/></g><circle cx="165" cy="98" r="6"/><text x="165" y="132" text-anchor="middle" font-size="19" font-weight="bold">KEDGE</text>',
  t_batt: '<rect x="14" y="52" width="150" height="80" rx="10" fill="#e9e9e9" stroke="#000" stroke-width="4"/><text x="89" y="88" text-anchor="middle" font-size="19" font-weight="bold">flat pack</text><text x="89" y="112" text-anchor="middle" font-size="16">rover</text><path d="M164 78h18" stroke="#d00000" stroke-width="6"/><path d="M164 104h18" stroke="#000" stroke-width="6"/><rect x="180" y="68" width="22" height="46" fill="#ffd84d" stroke="#000" stroke-width="3"/><g fill="#cfe8cf" stroke="#000" stroke-width="3"><rect x="222" y="40" width="80" height="36" rx="5"/><path d="M302 50h8v16h-8z"/><rect x="222" y="104" width="80" height="36" rx="5"/><path d="M302 114h8v16h-8z"/></g><text x="264" y="96" text-anchor="middle" font-size="16">dart: 2 cells</text>',
  t_cell: '<rect x="70" y="62" width="170" height="66" rx="8" fill="#cfe8cf" stroke="#000" stroke-width="4"/><path d="M240 80h14v30h-14z" fill="#ddd" stroke="#000" stroke-width="4"/><circle cx="262" cy="95" r="10" fill="#d00000"/><circle cx="58" cy="95" r="10" fill="#000"/><text x="262" y="40" text-anchor="middle" font-size="18" font-weight="bold" fill="#d00000">button</text><text x="58" y="40" text-anchor="middle" font-size="18" font-weight="bold">flat end</text>',
  t_barrel: '<rect x="30" y="66" width="110" height="60" rx="10" fill="#444"/><rect x="140" y="74" width="100" height="44" fill="#ddd" stroke="#000" stroke-width="4"/><ellipse cx="240" cy="96" rx="9" ry="22" fill="#fff" stroke="#000" stroke-width="4"/><circle cx="242" cy="96" r="6" fill="#d00000"/><path d="M242 96L282 60" stroke="#d00000" stroke-width="4"/><text x="270" y="50" text-anchor="middle" font-size="18" font-weight="bold" fill="#d00000">middle</text><circle cx="190" cy="118" r="7"/><path d="M190 118L200 150" stroke="#000" stroke-width="4"/><text x="200" y="170" text-anchor="middle" font-size="18" font-weight="bold">outside</text>',
  t_cam: '<rect x="96" y="82" width="138" height="64" rx="8" fill="#444"/><path d="M116 82V20M214 82V20" stroke="#000" stroke-width="9" stroke-linecap="round"/><circle cx="122" cy="114" r="10" fill="#ffd84d" stroke="#fff" stroke-width="2"/><circle cx="206" cy="114" r="7" fill="#d00000"/><text x="165" y="172" text-anchor="middle" font-size="18" font-weight="bold">receiver RC832</text><text x="165" y="119" text-anchor="middle" font-size="14" fill="#fff">video</text>',
};
(async () => {
  const b = await chromium.launch();
  const OUT = { css: '', v: {}, p: {} }, CSS = {};                                      // boards.svg.json: css, the drawings of the boards (once), and per picture: size and [drawing, x, width, height, window, pins]
  for (const g of ['d', 'l']) {
    const p = await b.newPage({ viewport: { width: 900, height: 900 }, deviceScaleFactor: 2 });
    await p.goto('file://' + path.join(ROOT, G[g]));
    for (const [n, spec] of Object.entries(S)) {
      const [gg, ...pads] = spec.split(' '); if (gg !== g) continue;
      const err = await p.evaluate((pads) => {
        const D = JSON.parse(document.getElementById('data').textContent), by = {};
        for (const t of pads) { const [id, c] = t.split('='); const q = D.pads[id]; if (!q) return 'no pad ' + id; (by[q[0]] = by[q[0]] || []).push([q, c]); }
        document.querySelectorAll('header,main,footer').forEach(e => { e.style.visibility = 'hidden' }); let o = document.getElementById('OUT'); if (o) o.remove(); o = document.createElement('div'); o.id = 'OUT';
        o.style.cssText = 'position:fixed;left:0;top:0;z-index:999;background:#fff;display:flex;gap:6px;align-items:flex-start;padding:2px';
        const V = Object.keys(by), two = V.length > 1, W = two ? 166 : 330; const R = { parts: [] };
        for (const v of V) {
          let vb = D.views[v].slice(); const P = by[v];
          if (two) { const cx = P.reduce((a, q) => a + q[0][1], 0) / P.length, cy = P.reduce((a, q) => a + q[0][2], 0) / P.length, e = P[0][0][7], w = 23, h = 27;
            const x = e == 'end' ? cx - 11.5 : e == 'start' ? cx - 11.5 : cx - w / 2; vb = [x, Math.max(vb[1] - 1, Math.min(vb[1] + vb[3] + 1 - h, cy - h / 2)), w, h]; }
          const f = two ? 2.15 : Math.min(2.15, vb[2] / 15), r = 1.12; let s = '';
          for (const [q, c] of P) {
            if (c == 'n') continue;                                                          // only the drawing
            const col = c == 'r' ? '#d00000' : c == 'b' ? '#000' : '#ffbf00', w = q[4].length * f * .62 + 1, h = f * 1.12, mid = q[7] == 'end' || q[7] == 'start';
            const far = /^bts/.test(v) && !/T$/.test(v);                                    // these pins stand in two rows: their names stay where the guide has them
            const x = q[7] == 'end' ? (far ? q[5] - w + .5 : q[1] - r - .35 - w) : q[7] == 'start' ? (far ? q[5] - .5 : q[1] + r + .35) : q[5] - w / 2, y = mid ? q[2] - h / 2 : q[6] - .75 - h / 2;
            const X = Math.max(vb[0] + .2, Math.min(vb[0] + vb[2] - .2 - w, x));
            if (far) s += `<path d="M${q[1]} ${q[2]}H${X + w / 2}" stroke="${col}" stroke-width=".35"/>`;
            s += `<rect x="${X}" y="${y}" width="${w}" height="${h}" rx=".35" fill="${col}"/><text x="${X + w / 2}" y="${y + h * .83}" text-anchor="middle" font-family="Liberation Sans,Arial" font-weight="bold" font-size="${f}" fill="${c == 'y' ? '#000' : '#fff'}">${q[4]}</text>`;
            s += `<circle cx="${q[1]}" cy="${q[2]}" r="${r}" fill="${col}" stroke="#000" stroke-width=".3"/><circle cx="${q[1]}" cy="${q[2]}" r="${r * .45}" fill="#fff"/>`;
          }
          R.parts.push([v, W, Math.round(W * vb[3] / vb[2]), vb.map(x => +x.toFixed(3)).join(' '), s.replace(/(\d+\.\d{3})\d+/g, '$1').replace(/ font-family="[^"]*"/g, '')]);
          o.innerHTML += `<svg style="display:block;outline:${two ? '1px solid #999' : '0'}" xmlns="http://www.w3.org/2000/svg" width="${W}" height="${Math.round(W * vb[3] / vb[2])}" viewBox="${vb.join(' ')}"><use href="#v-${v}"/>${s}</svg>`;
        }
        document.body.appendChild(o); R.v = {}; R.css = {};
        for (const v of V) { const g = document.getElementById('v-' + v), c = g.cloneNode(true), A = [...g.querySelectorAll('*')], B = [...c.querySelectorAll('*')];
          A.forEach((e, i) => { const k = e.getAttribute('class'), y = getComputedStyle(e), t = e.tagName == 'text'; if (k && k != 'pd') R.css[e.tagName + '.' + k.split(' ').join('.')] = `fill:${y.fill};` + (y.stroke != 'none' ? `stroke:${y.stroke};stroke-width:${y.strokeWidth};` : '') + (t ? `font-size:${y.fontSize};font-weight:${y.fontWeight};` : '') + (y.opacity != 1 ? `opacity:${y.opacity};` : '') + (/stroke/.test(y.paintOrder) ? 'paint-order:stroke;' : ''); B[i].removeAttribute('data-pad'); if (k == 'pd') B[i].removeAttribute('class') });
          R.v[v] = c.innerHTML.replace(/><\/(rect|circle|path|line|ellipse|polygon|polyline)>/g, '/>').replace(/(\d+\.\d{3})\d+/g, '$1') }
        return R;
      }, pads);
      if (typeof err == 'string') throw n + ': ' + err;
      for (const v in err.v) OUT.v[g + v] = err.v[v]; for (const c in err.css) { const k = `.${g} ${c}`; if (CSS[k] && CSS[k] != err.css[c]) throw 'two looks of ' + k; CSS[k] = err.css[c] }
      OUT.p[n] = err.parts.map(([v, ...r]) => [g + v, ...r]);
      await (await p.$('#OUT')).screenshot({ path: path.join(__dirname, 'pics', n + '.png') });
    }
  }
  // whole drawings of the two guides: the meter, the boards of the dart with their names
  const p = await b.newPage({ viewport: { width: 700, height: 1000 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.join(ROOT, G.d) + '#need'); await p.waitForTimeout(200);
  await (await p.$$('main .ic'))[4].screenshot({ path: path.join(__dirname, 'pics/t_meter.png') });
  await p.goto('about:blank'); await p.goto('file://' + path.join(ROOT, G.d) + '#boards'); await p.waitForTimeout(300);
  await (await p.$('#map')).screenshot({ path: path.join(__dirname, 'pics/b_boards.png') });
  for (const [n, s] of Object.entries(T)) {
    await p.setContent(`<body style="margin:0"><svg id="x" style="display:block" xmlns="http://www.w3.org/2000/svg" width="330" height="184" viewBox="0 0 330 184" font-family="Liberation Sans,Arial">${s}</svg>`);
    await (await p.$('#x')).screenshot({ path: path.join(__dirname, 'pics', n + '.png') });
  }
  for (const [n, s] of Object.entries(T)) OUT.p[n] = `<svg xmlns="http://www.w3.org/2000/svg" width="330" height="184" viewBox="0 0 330 184" font-family="Arial,Liberation Sans,sans-serif">${s}</svg>`;
  const same = {}; for (const [k, v] of Object.entries(CSS)) (same[v.replace(/rgb\((\d+), (\d+), (\d+)\)/g, (_, ...c) => '#' + c.slice(0, 3).map(x => (+x).toString(16).padStart(2, '0')).join(''))] ||= []).push(k); OUT.css = Object.entries(same).map(([v, k]) => `${k.join()}{${v}}`).join('');
  fs.writeFileSync(path.join(__dirname, 'boards.svg.json'), JSON.stringify(OUT));
  await b.close();
})().catch(e => { console.error(e); process.exit(1) });
