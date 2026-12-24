// Made by site/src/bundle.py. Change the sources in js/ and scene/ and run site/src/build.py.
(() => {
  const here = new URL('.', document.currentScript.src).href, first = document.currentScript.dataset.run, defs = {}, made = {}, asked = {}, pieces = {};
  const G = self.grappstar = {
    def(name, fn) { defs[name] = fn; },
    use(name) {
      if (made[name]) return made[name];
      if (!defs[name]) throw new Error('no ' + name);
      const out = made[name] = {};
      defs[name](out, G.use, G.load, G.fetch);
      return out;
    },
    // a plain script tag is the one thing that loads everywhere
    script(file) {
      return asked[file] ??= new Promise((ok, no) => {
        const s = document.createElement('script');
        s.src = here + file;
        s.onload = () => { s.remove(); ok(); };
        s.onerror = () => { s.remove(); delete asked[file]; no(new Error(file + ' did not load')); };
        document.head.append(s);
      });
    },
    async load(name) { if (!defs[name]) await G.script('scene.js'); return G.use(name); },
    piece(i, text) { pieces[i] = text; },
    // answers scene/src/load.js like fetch does, piece by piece
    async fetch(url) {
      const todo = [...G.parts[String(url).split('/').pop()]], got = todo.map(i => G.script(`scene-${String(i).padStart(2, '0')}.js`));
      got.forEach(p => p.catch(() => {}));
      return { ok: true, body: { getReader: () => ({ async read() {
        if (!todo.length) return { done: true };
        const i = todo.shift();
        await got.shift();
        const t = atob(pieces[i]), value = new Uint8Array(t.length);
        delete pieces[i];
        for (let k = 0; k < t.length; k++) value[k] = t.charCodeAt(k);
        return { done: false, value };
      } }) } };
    },
  };
  G.start = () => { G.use('js/site.js'); if (first) G.use(first); };
})();
grappstar.parts = {"scene.json": [0], "scene.bin": [1, 2, 3, 4, 5], "launcher.bin": [6, 7, 8, 9, 10, 11, 12]};
grappstar.def('js/bench.js', (__out, __use, __load, fetch) => { 'use strict';
// The close-up of one machine: turn it, take it apart, tap a part or its name. The names are in the page itself (build.py).
const { $, $$, calm, clamp, thin, whenNear } = __use('js/site.js');
const { startStage } = __use('js/stage-loader.js');

async function bench(root, mode) {
  const canvas = $('canvas.gl', root), box = $('.labels', root), pick = $('.pick', root), told = $('.told', root), slider = $('input[type=range]', root), more = $('.more', root);
  const names = $$('button[data-id]', pick), main = names.filter(b => !b.hidden).map(b => b.dataset.id), idle = told.innerHTML, moreText = more.textContent;
  let held = null, stage = null, all = false;

  const show = () => {
    names.forEach(b => { b.hidden = !(all || main.includes(b.dataset.id) || b.dataset.id === held); b.setAttribute('aria-pressed', b.dataset.id === held); });
    more.setAttribute('aria-expanded', all);
    more.textContent = all ? 'Main parts only' : moreText;
  };
  const hold = id => {
    held = id;
    stage?.highlight(id);
    show();
    const b = names.find(q => q.dataset.id === id);
    told.innerHTML = b ? `<b>${b.textContent}.</b> ${b.dataset.what}` : idle;
    // the name comes into sight in its row or list; the page itself stays where it is
    if (b) pick.scrollTo({ left: b.offsetLeft - (pick.clientWidth - b.offsetWidth) / 2, top: b.offsetTop - (pick.clientHeight - b.offsetHeight) / 2, behavior: calm ? 'auto' : 'smooth' });
    tags();
  };
  // the row of names goes on to the right: an arrow says so until its end is reached
  const edge = () => pick.classList.toggle('end', pick.scrollLeft + pick.clientWidth > pick.scrollWidth - 8);
  pick.addEventListener('scroll', edge, { passive: true }); new ResizeObserver(edge).observe(pick); edge();
  pick.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b === more) { all = !all; show(); tags(); } else hold(held === b.dataset.id ? null : b.dataset.id);
  });

  // The names on the picture stand in two columns beside the machine, each with a thin line to its part, so that they cover nothing.
  const lines = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), tag = new Map();
  box.append(lines);
  let list = [], run = 0;
  const tags = (now = list) => { list = now; if (!run) run = requestAnimationFrame(place); };
  const place = () => {
    run = 0;
    const w = box.clientWidth, h = box.clientHeight, slim = w < 640;
    const seen = list.filter(l => l.visible && (held ? l.id === held : !slim && +slider.value > .35 && (all || main.includes(l.id))));
    const x0 = Math.min(...seen.map(l => l.x)), x1 = Math.max(...seen.map(l => l.x)), mid = (x0 + x1) / 2;
    for (const l of seen) {
      let t = tag.get(l.id);
      if (!t) { t = { el: document.createElement('span'), y: null, side: 0 }; t.el.textContent = l.text; box.append(t.el); tag.set(l.id, t); t.w = t.el.offsetWidth; }
      if (!t.side || (l.x - mid) * t.side < -36) t.side = l.x < mid ? -1 : 1;       // it changes its column only when the part is clearly on the other side
      if (held) t.side = l.x + 34 + t.w > w - 10 ? -1 : 1;
      t.l = l;
    }
    let moving = false, d = '';
    for (const side of [-1, 1]) {
      const col = seen.map(l => tag.get(l.id)).filter(t => t.side === side).sort((a, b) => a.l.y - b.l.y), gap = 34, top = 24, foot = h - (slim ? 84 : 40);
      let y = top;
      col.forEach(t => { t.to = y = Math.max(y, held ? t.l.y - 46 : t.l.y); y += gap; });
      for (let i = col.length - 1, lim = foot; i >= 0; i--, lim -= gap) col[i].to = Math.min(col[i].to, lim);
      for (const t of col) {
        t.y = t.y === null || calm ? t.to : t.y + (t.to - t.y) * .22;
        if (Math.abs(t.to - t.y) > .5) moving = true; else t.y = t.to;
        const edge = held ? t.l.x + side * 34 : side < 0 ? x0 - 54 : x1 + 54, x = clamp(side < 0 ? edge - t.w : edge, 10, w - t.w - 10);
        t.el.style.transform = `translate(${x.toFixed(1)}px,${(t.y - 14).toFixed(1)}px)`;
        const a = side < 0 ? x + t.w : x;
        d += `M${a.toFixed(1)} ${t.y.toFixed(1)}h${side * -10}L${t.l.x.toFixed(1)} ${t.l.y.toFixed(1)}m-2.500 0a2.500 2.500 0 1 0 5 0a2.500 2.500 0 1 0-5 0`;
      }
    }
    for (const [id, t] of tag) { const on = seen.some(l => l.id === id); t.el.classList.toggle('on', on); if (!on) t.y = null; }
    lines.innerHTML = `<path d="${d}"/>`;
    if (moving) run = requestAnimationFrame(place);
  };

  // without 3D: a film of the machine turning, and the names still work
  const fail = () => {
    root.classList.add('off');
    const img = $('.poster', root), v = document.createElement('video');
    Object.assign(v, { preload: calm || thin ? 'none' : 'auto', autoplay: !calm && !thin, src: img.dataset.film, muted: true, loop: true, playsInline: true, controls: true, poster: img.src, className: 'poster' });
    v.setAttribute('aria-label', img.alt + ', turning');
    v.addEventListener('error', () => v.replaceWith(img), { once: true });
    img.replaceWith(v);
    slider.parentElement.hidden = true;
    told.textContent = 'A film instead of the 3D model, because this browser cannot show it. The names still say what each part does.';
  };

  // the 3D model is 4 MB: it loads when it comes on the screen, on a very slow line when somebody touches it
  let asked = false;
  await new Promise(ok => {
    const go = () => { asked = true; ok(); };
    if (thin) for (const ev of ['pointerdown', 'click', 'input']) root.addEventListener(ev, go, { once: true });
    else whenNear(root, ok, matchMedia('(pointer:coarse)').matches ? '-40%' : '-12%');         // on a phone not before somebody scrolls to it
  });
  let first = told.innerHTML;
  const wait = p => { if (!asked || told.innerHTML !== first) return; told.textContent = `The 3D model is loading: ${Math.round(p * 100)} %`; first = told.innerHTML; };
  stage = await startStage(canvas, { fail, onLabel: tags, theme: 'studio', onProgress: wait });
  if (stage && asked && told.innerHTML === first) told.innerHTML = idle;
  if (!stage) return null;
  stage.mode(mode);
  stage.orbit(true);
  canvas.style.touchAction = 'pan-y';                 // a finger that moves sideways turns the machine, up and down still scrolls the page
  const open = () => { stage.explode(+slider.value); root.classList.toggle('apart', +slider.value > .25); tags(); };
  open();
  if (held) stage.highlight(held);
  root.classList.add('on');
  slider.addEventListener('input', open);

  // a tap on the machine picks the part under the finger, and lets it go when nothing is there
  let from = null;
  canvas.addEventListener('pointerdown', e => { from = e.isPrimary ? [e.clientX, e.clientY, e.timeStamp] : null; });
  canvas.addEventListener('pointerup', e => {
    if (!from || Math.hypot(e.clientX - from[0], e.clientY - from[1]) > 7 || e.timeStamp - from[2] > 600) return;
    const r = canvas.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
    let id = null;
    if (stage.pick) id = stage.pick(x, y);
    else { let best = 60; for (const l of list) { const q = Math.hypot(l.x - x, l.y - y); if (l.visible && q < best) { best = q; id = l.id; } } }
    hold(id && names.some(b => b.dataset.id === id) && id !== held ? id : null);
  });
  return stage;
}
Object.assign(__out, { bench });
});
grappstar.def('js/csv.js', (__out, __use, __load, fetch) => { 'use strict';
// Reads a table file: lines that begin with # are remarks, a field in quotes may hold commas, quotes (doubled) and line ends.
function readCSV(text) {
  const rows = [[]]; let field = '', quoted = false, fresh = true;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (fresh && c === '#') { while (i < text.length && text[i] !== '\n') i++; continue; }
    fresh = false;
    if (quoted) { if (c !== '"') field += c; else if (text[i + 1] === '"') { field += c; i++; } else quoted = false; }
    else if (c === '"') quoted = true;
    else if (c === ',') { rows.at(-1).push(field); field = ''; }
    else if (c === '\n') { rows.at(-1).push(field); field = ''; rows.push([]); fresh = true; }
    else if (c !== '\r') field += c;
  }
  if (field || rows.at(-1).length) rows.at(-1).push(field); else rows.pop();
  const [head, ...body] = rows;
  return body.map(r => Object.fromEntries(head.map((h, i) => [h, r[i]])));
}
Object.assign(__out, { readCSV });
});
grappstar.def('js/dart-page.js', (__out, __use, __load, fetch) => { 'use strict';
// The dart's page: the close-up, the way of the pull through the dart, and how it stands up.
const DART = __use('js/shapes-dart.js').default;
const LANDINGS = __use('js/data-landings.js').default;
const { $, $$, calm, clamp, smooth, dartSVG } = __use('js/site.js');
const { bench } = __use('js/bench.js');
const { holds } = __use('js/holds.js');

holds($('#holds'), { max: 75, keys: ['loam', 'bed', 'sand'] });

bench($('.bench'), 'dart');

// ---------- the way of the pull, from the rope to the soil
{
  const root = $('.pull'), svg = $('svg', root), slider = $('#pull'), out = $('#pull-out'), say = $('.say', root), kinds = $$('input[name=rake]', root);
  const POST = [156, 2], AXLE = [DART.pivots.arm[0], -DART.pivots.arm[2]], A = 49.75 * Math.PI / 180;
  const on = (r, a = A) => [AXLE[0] + r * Math.cos(a), AXLE[1] + r * Math.sin(a)];
  const draw = () => {
    const F = +slider.value, old = kinds.find(k => k.checked).value === 'old';
    const wN = 1.5 + F / 75 * 7, stop = on(14.7), tip = on(84), mid = on(66);
    out.textContent = F + ' N';
    const soil = F > 38 ? 'var(--rope)' : 'var(--bone)';
    const arrows = [44, 54, 64, 74].map(r => { const p = on(r), len = 8 + F / 75 * 30; return `<path d="M${p[0] + 12 + len} ${p[1] - 2}L${p[0] + 11} ${p[1] - 2}" marker-end="url(#ah)" stroke="${soil}" stroke-width="1.6"/>`; }).join('');
    const H = DART.hist.v34, look = { body: '#e9dcc6', skin: '#4a4038', drill: '#cdbfa8', nose: '#6b5e52', legc: '#8d7f70' };
    const body = old ? `<path d="${H.body}" fill="${look.skin}"/><path d="${H.leg}" fill="${look.legc}"/><path d="${H.drills}" fill="${look.drill}"/><path d="${H.arms}" fill="${look.body}"/>` : dartSVG(look);
    const [sx, sy] = stop, [ax, ay] = old ? [131, -11] : AXLE, [tx, ty] = old ? [84, 40] : mid, rx = old ? 150 : POST[0];
    svg.innerHTML = `<path d="M-600 21H900V2000H-600Z" fill="var(--top)" opacity=".72"/><path d="M-400 21H700" stroke="#0006" stroke-width="1.5"/><defs><marker id="ah" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 8 4 0 8z" fill="context-stroke"/></marker>
        </defs>
      
      ${body}
      <g fill="none" stroke-linecap="round">${old ? '' : arrows}
        <path d="M${rx} ${POST[1]}L270 -26" stroke="var(--rope)" stroke-width="${Math.max(2, wN * .55)}"/>
        <path d="M${rx} ${POST[1]}L${ax} ${ay}L${old ? ax : sx} ${old ? ay : sy}L${tx} ${ty}" stroke="var(--rope)" stroke-width="${wN}" stroke-linejoin="round" opacity=".92"/></g>
      <circle cx="${rx}" cy="${POST[1]}" r="4" fill="#1b0d06" stroke="var(--rope)" stroke-width="2"/>
      ${old ? `<circle cx="${ax}" cy="${ay}" r="${7 + F / 75 * 5}" fill="none" stroke="#ff9d7a" stroke-width="2.4"/>` : `<circle cx="${sx}" cy="${sy}" r="6" fill="#1b0d06" stroke="#f0d489" stroke-width="2.4"/>`}
      <g font-size="var(--ts)" class="tags"><text x="${old ? 20 : 122}" y="72">soil pushes back</text><text x="222" y="-30" text-anchor="end">to the rover</text></g>`;
    $('#r-stop').textContent = old ? '0 N' : Math.round(F * 197 / 75) + ' N';
    $('#r-motor').textContent = old ? (F * .9 / 49).toFixed(1) + ' N m' : '0.00 N m';
    $('#r-motor').parentElement.classList.toggle('bad', old && F * .9 / 49 > .21);
    say.textContent = old
      ? F * .9 / 49 > .21 ? 'In the old layout the tips pointed the other way. The pull folded the arms shut, against a motor that can only give 0.21 N m. That design was dropped.' : 'In the old layout the tips pointed the other way, so nothing but the small arm motor kept the drills down.'
      : F === 0 ? 'No pull. The arms rest on their stops.'
      : F < 3 ? 'Every ground in our sums should hold this.'
      : F <= 14 ? 'In dry sand the dart lets go somewhere here, at 3 to 14 N. Best guess 6.'
      : F < 20 ? 'Dry sand has let go. Settled garden soil should hold.'
      : F <= 40 ? 'Settled, moist garden soil lets go somewhere between 20 and 60 N. Best guess 38, the weight of about 4 kg.'
      : F <= 60 ? 'The program aims at 40 N, and at 50 N at most. A short, stiff rope can overshoot by 10 to 18 N. A good soil might still hold here.'
      : F < 75 ? 'Settled garden soil and sand have let go in every one of our sums, and the dart plows through. Only firm lawn should hold 59 to 115 N, if the drills get all the way in.'
      : 'The frame is designed for this pull. The soil gives way long before the plastic does, by the calculation.';
  };
  slider.addEventListener('input', draw);
  kinds.forEach(k => k.addEventListener('change', draw));
  draw();
}

// ---------- how it stands up: 80 simulated landings, each at the angle it came to rest, further out = slower.
// The dart in the middle, seen end on, lies the way it landed and does the push of the leg, about four times as fast as calculated.
{
  const small = matchMedia('(max-width:640px)').matches ? 13 : 8.5;
  const svg = $('.stand svg'), tip = $('.stand .say'), R = t => 26 + t * 7.2;
  const at = (roll, t) => { const a = (roll + 90) * Math.PI / 180; return [Math.cos(a) * R(t), Math.sin(a) * R(t)]; };
  svg.innerHTML = [5, 10, 15].map(t => `<circle r="${R(t)}" fill="none" stroke="currentColor" stroke-opacity=".35"/><text x="${R(t) * .7071 + 3}" y="${-R(t) * .7071 - 3}" font-size="${small - 1}">${t} s</text>`).join('')
    + `<path d="M-33 21.500H33" stroke="currentColor" stroke-width="1.500" stroke-linecap="round"/><g data-dart><path data-leg stroke="var(--mark)" stroke-width="4" stroke-linecap="round"/><rect x="-15" y="-10" width="30" height="20" rx="4" fill="currentColor"/><circle cx="-16" r="5.500" fill="var(--mark)"/><circle cx="16" r="5.500" fill="var(--mark)"/><rect x="-7" y="-12" width="14" height="3.500" rx="1.700" fill="currentColor"/></g>`
    + LANDINGS.map(([roll, t], i) => { const [x, y] = at(roll, t); return `<circle data-i="${i}" cx="${x}" cy="${y}" r="2.900" fill="none" stroke="currentColor" stroke-width="1.500"/>`; }).join('')
    + `<text y="${163 + small * .6}" font-size="${small}" text-anchor="middle">landed on its belly</text><text y="${small > 9 ? -164 : -162}" font-size="${small}" text-anchor="middle">landed on its back</text>`;
  const dart = $('[data-dart]', svg), leg = $('[data-leg]', svg), marks = $$('[data-i]', svg);
  // roll in degrees, out: how far the leg stands out of the back, in drawing units. The lowest point always touches the ground line.
  const lie = (roll, out) => {
    const c = Math.cos(roll * Math.PI / 180), n = Math.abs(Math.sin(roll * Math.PI / 180));
    const low = Math.max(21.5 * n, 10 * Math.abs(c) + 5 * n, out > .5 ? -(12 + out) * c : 0);
    dart.setAttribute('transform', `translate(0 ${(20.7 - low).toFixed(2)}) rotate(${roll.toFixed(1)})`);
    leg.setAttribute('d', out > .5 ? `M0 -10V${(-12 - out).toFixed(1)}` : '');
  };
  let run = 0, now = -1;
  const show = i => {
    if (i === now) return;
    now = i;
    cancelAnimationFrame(run);
    const [roll, t] = LANDINGS[i], back = Math.abs(roll) > 60, len = t * 250, t0 = performance.now();
    marks.forEach((m, k) => { m.classList.toggle('now', k === i); });
    tip.textContent = `Came to rest ${Math.abs(roll)} degrees from belly down, upright after ${t} seconds.`;
    if (calm) return lie(roll, back ? 16 : 0);
    const step = n => {
      const k = clamp((n - t0) / len), out = back ? 20 * smooth(k, .12, .5) * (1 - smooth(k, .86, 1)) : 0;
      lie(roll * (1 - smooth(k, back ? .42 : .25, back ? .84 : .7)), out);
      if (k < 1) run = requestAnimationFrame(step);
    };
    run = requestAnimationFrame(step);
  };
  const near = e => {
    const p = svg.createSVGPoint(); p.x = e.clientX; p.y = e.clientY;
    const q = p.matrixTransform(svg.getScreenCTM().inverse());
    let best = e.type === 'pointerdown' ? 16 : 9, hit = -1;
    LANDINGS.forEach((l, i) => { const [x, y] = at(l[0], l[1]), d = Math.hypot(x - q.x, y - q.y); if (d < best) { best = d; hit = i; } });
    if (hit < 0) return;
    if (e.type === 'pointerdown') now = -1;
    show(hit);
  };
  svg.addEventListener('pointermove', near);
  svg.addEventListener('pointerdown', near);
  // by button, one after the other, the slow ones on the back first
  const order = LANDINGS.map((l, i) => i).sort((a, b) => (Math.abs(LANDINGS[b][0]) > 120) - (Math.abs(LANDINGS[a][0]) > 120));
  let next = 0;
  $('.stand .again').addEventListener('click', () => show(order[next++ % order.length]));
  lie(0, 0);
  // the first one plays by itself when the ring comes into view
  if (!calm) new IntersectionObserver((es, io) => { if (es.some(e => e.isIntersecting)) { io.disconnect(); if (now < 0) show(order[next++]); } }, { threshold: .7 }).observe(svg);
}
});
grappstar.def('js/data-landings.js', (__out, __use, __load, fetch) => { 'use strict';
// 80 different random simulated landings of the present dart: [roll at landing in degrees (0 = on its belly), seconds until upright]
__out.default = [[140,13.0],[-45,5.0],[-66,4.8],[31,3.5],[-103,5.0],[80,8.9],[-120,9.0],[60,3.6],[52,4.4],[-12,4.3],[147,13.5],[-159,15.2],[120,14.5],[111,9.4],[124,13.5],[-32,3.8],[87,16.0],[70,8.8],[121,4.8],[-11,4.1],[172,17.1],[-154,15.8],[143,10.6],[166,16.0],[-147,9.2],[175,15.0],[114,9.2],[-146,11.6],[25,3.3],[-82,6.8],[-134,9.2],[-124,8.9],[137,13.6],[-150,15.7],[38,3.4],[63,8.8],[53,4.6],[-104,3.8],[143,15.8],[92,3.4],[-119,4.4],[-53,4.5],[78,6.7],[141,14.1],[138,14.5],[-174,9.2],[-145,9.1],[21,4.4],[3,1.1],[39,3.5],[122,8.7],[154,13.5],[113,3.8],[-149,8.8],[-124,4.6],[117,14.5],[-97,4.7],[-35,3.4],[-151,14.4],[54,9.0],[-22,5.4],[-177,15.7],[-22,3.2],[-104,4.5],[141,15.8],[-173,15.6],[106,4.2],[50,4.0],[-31,4.5],[156,15.0],[171,16.0],[148,15.7],[-107,4.4],[140,8.7],[-177,15.8],[-83,1.1],[56,9.1],[100,4.6],[118,8.5],[167,15.9]];
});
grappstar.def('js/data-page.js', (__out, __use, __load, fetch) => { 'use strict';
// The open data page. The tables stand in the page already; this sorts and filters them, opens a line,
// and draws both figures out of the same text that can be downloaded.
const { $, $$ } = __use('js/site.js');
const { readCSV } = __use('js/csv.js');

const file = n => readCSV($('#raw-' + n).value), cases = file('stuck_robots'), list = file('small_anchors').map(r => ({ ...r, m: +r.own_mass_kg, f: +r.force_N, lo: +r.low_N || +r.force_N, hi: +r.high_N || +r.force_N, ours: r.state === 'calculated' }));
const round = x => { const d = 10 ** Math.max(0, Math.floor(Math.log10(x)) - 2); return x < 100 ? String(+x.toPrecision(3)) : String(Math.round(x / d) * d).replace(/\B(?=(\d{3})+$)/g, ' '); };

// ---------- tables
for (const table of $$('table.open')) {
  const box = table.closest('.one'), rows = $$('tbody', table), all = rows.length, count = $('.count', box), tools = $('.tools', box), find = $('input[type=search]', box), picks = $$('select', box);
  tools.hidden = false;
  let by = 'n', up = true;
  for (const b of rows) {                                            // the name opens the rest of the line
    const name = $('th span', b), more = $('.more', b), knob = document.createElement('button');
    more.id = b.id + '-more'; knob.type = 'button'; knob.innerHTML = name.outerHTML; knob.setAttribute('aria-expanded', 'false'); knob.setAttribute('aria-controls', more.id);
    name.replaceWith(knob);
    knob.addEventListener('click', () => knob.setAttribute('aria-expanded', String(b.classList.toggle('on'))));
  }
  const order = () => {
    const key = b => b.dataset[by], n = ['n', 'kg', 'force', 'times'].includes(by);
    rows.sort((a, b) => {
      const x = key(a), y = key(b), own = a.classList.contains('ours') - b.classList.contains('ours');
      if (own) return own;                                           // calculated ones never mix with measured ones
      if (!x || !y) return !x - !y || a.dataset.n - b.dataset.n;     // no value: at the end, whichever way round
      return (n ? x - y : x.localeCompare(y)) * (up ? 1 : -1) || a.dataset.n - b.dataset.n;
    });
    table.append(...rows);
    $$('thead th[data-by]', table).forEach(t => t.dataset.by === by ? t.setAttribute('aria-sort', up ? 'ascending' : 'descending') : t.removeAttribute('aria-sort'));
  };
  const sift = () => {
    const words = find.value.toLowerCase().split(/\s+/).filter(Boolean); let n = 0;
    for (const b of rows) { const t = b.textContent.toLowerCase(); b.hidden = !(words.every(w => t.includes(w)) && picks.every(p => !p.value || b.dataset[p.dataset.by] === p.value)); n += !b.hidden; }
    count.textContent = n === all ? `All ${all} lines` : n ? `${n} of ${all} lines` : 'Nothing fits. Take a word or a choice away.';
    table.dispatchEvent(new Event('sift'));
  };
  $$('thead th[data-by]', table).forEach(t => {
    const k = document.createElement('button'); k.type = 'button'; k.textContent = t.textContent; t.replaceChildren(k);
    k.addEventListener('click', () => { up = by === t.dataset.by ? !up : !['kg', 'force', 'times'].includes(t.dataset.by); by = t.dataset.by; order(); });
  });
  tools.addEventListener('input', sift);
  sift();
}

// ---------- what they were stuck on: count the lines of the file; a press shows only those in the table
{
  const n = {}; cases.forEach(r => { n[r.ground_group] = (n[r.ground_group] || 0) + 1; });
  const pick = $('#p-ground'), most = Math.max(...Object.values(n)), root = $('#f-ground');
  root.innerHTML = Object.entries(n).sort((a, b) => b[1] - a[1]).map(([k, v]) => `<li><button type="button" aria-pressed="false" style="--w:${v / most * 100}%"><span></span><b>${v}</b></button></li>`).join('');
  const names = Object.keys(n).sort((a, b) => n[b] - n[a]), knobs = $$('button', root);
  knobs.forEach((k, i) => { $('span', k).textContent = names[i]; k.addEventListener('click', () => { pick.value = pick.value === names[i] ? '' : names[i]; pick.dispatchEvent(new Event('input', { bubbles: true })); }); });
  $('#t-stuck').addEventListener('sift', () => knobs.forEach((k, i) => k.setAttribute('aria-pressed', String(pick.value === names[i]))));
}

// ---------- force over own mass, both in steps of ten
{
  const svg = $('#f-force'), told = $('#f-told'); let W = 0, at = [];
  // words beside a point: name in the file, words, side, up or down, also on a phone?
  const SAY = [['Tent stake, loam', 'tent stake', 'start', 0, 1], ['Thrown plough', 'thrown plough', 'start', 4, 1], ['Small screw auger', 'small screw', 'start', 0, 1], ['Hammered earth anchor (Duckbill 138)', 'hammered anchor, 3 m deep', 'end', -4, 0], ['Hammered earth anchor (Duckbill 138)', 'hammered anchor', 'end', -4, 2],
    ['Soft burrowing robot', 'digging robot', 'start', -14, 0], ['Soft burrowing robot', 'digging robot', 'under', 22, 2], ['Root-like device', 'growing root', 'start', -8, 0], ['Mantus dinghy', 'dinghy anchor', 'start', 0, 1], ['Fortress FX-125', 'boat anchors', 'end', -6, 1], ['Our dart, dry sand', 'our dart, dry sand', 'start', 5, 1], ['Our light scoop, dry sand', 'our light scoop', 'start', 4, 0]];
  const draw = () => {
    W = svg.clientWidth; if (!W) return;
    const slim = W < 620, H = slim ? 430 : 560, L = slim ? 46 : 74, B = slim ? 46 : 54, x0 = Math.log10(.008), x1 = Math.log10(60), y0 = Math.log10(2), y1 = Math.log10(150000), T = 14, R = 14;
    const X = m => L + (Math.log10(m) - x0) / (x1 - x0) * (W - L - R), Y = f => H - B - (Math.log10(f) - y0) / (y1 - y0) * (H - B - T);
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.style.height = H + 'px';
    const grid = [10, 100, 1000, 10000, 100000].map(f => `<path d="M${L} ${Y(f)}H${W - R}" stroke="var(--rule)"/><text x="${L - 8}" y="${Y(f) + 5}" text-anchor="end">${slim && f >= 1000 ? f / 1000 + ' k' : round(f)}</text>`).join('') + [.01, .1, 1, 10].map(m => `<text x="${X(m)}" y="${H - B + 22}" text-anchor="middle">${m}</text>`).join('');
    const times = [10, 100, 1000].map(k => { const f = m => k * m * 9.80665, a = Math.max(.008, 2 / 9.80665 / k), b = Math.min(60, 150000 / 9.80665 / k); return `<path d="M${X(a)} ${Y(f(a))}L${X(b)} ${Y(f(b))}" stroke="var(--rule)" stroke-dasharray="2 6"/>`; }).join('');
    const kx = (W - L - R) / (x1 - x0), ky = (H - B - T) / (y1 - y0), tilt = -Math.atan2(ky, kx) * 57.2958;
    const along = [[10, slim ? 4 : 2.6, slim], [100, slim ? 3.4 : .55], [1000, slim ? .06 : .06]].map(([k, m, under]) => `<text class="k" transform="translate(${X(m)} ${Y(k * m * 9.80665) + (under ? 18 : -6)}) rotate(${tilt.toFixed(1)})">${k}${slim ? ' x' : ' times its weight'}</text>`).join('');
    const shape = (r, big = 0) => { const s = 5.5 + big, x = X(r.m), y = Y(r.f); return r.direction === 'up' ? `M${x} ${y - s * 1.25}L${x + s * 1.15} ${y + s * .85}H${x - s * 1.15}Z` : `M${x - s} ${y}a${s} ${s} 0 1 0 ${2 * s} 0a${s} ${s} 0 1 0 ${-2 * s} 0Z`; };
    at = list.map(r => ({ r, x: X(r.m), y: Y(r.f), d: shape(r, 3) }));
    svg.innerHTML = grid + times + along + `<text class="t" x="${W - R}" y="${H - 4}" text-anchor="end">own mass in kg</text><text class="t" x="${L + 6}" y="${T + 6}">force in N</text>`
      + list.map(r => `<g class="${r.ours ? 'ours' : 'real'}">${r.hi > r.lo ? `<path class="span" d="M${X(r.m)} ${Y(r.lo)}V${Y(r.hi)}"/>` : ''}${r.at_least ? `<path class="span more" d="M${X(r.m) - 4} ${Y(r.hi) - 3}l4-6 4 6"/>` : ''}<path class="dot" d="${shape(r)}"/></g>`).join('')
      + SAY.filter(s => slim ? s[4] : s[4] < 2 && (W > 950 || s[1] !== 'our light scoop')).map(([n, w, side, dy]) => { const r = list.find(r => r.name === n); return `<text class="n" x="${X(r.m) + ({ start: 12, end: -12, under: -14 })[side]}" y="${Y(r.f) + 5 + dy}" text-anchor="${side === 'end' ? 'end' : 'start'}">${w}</text>`; }).join('') + '<path class="hit" d=""/>';
  };
  const tell = i => { const { r, d } = at[i]; $('.hit', svg).setAttribute('d', d); told.textContent = `${r.name}: ${r.at_least ? 'over ' : ''}${round(r.f)} N with ${+r.m.toPrecision(3)} kg, ${round(r.f / r.m / 9.80665)} times its weight. Pulled ${r.direction}, ${r.soil}. ${r.ours ? 'Calculated by us, never tested.' : `Measured by ${r.who}, ${r.year}.`}`; };
  let now = -1;
  const near = e => { const b = svg.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top; let best = 0, far = 1e9; at.forEach((p, i) => { const q = (p.x - x) ** 2 + (p.y - y) ** 2; if (q < far) { far = q; best = i; } }); if (far < 1600) tell(now = best); };
  svg.addEventListener('pointermove', near); svg.addEventListener('pointerdown', near);
  svg.addEventListener('keydown', e => { const s = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (!s) return; e.preventDefault(); now = (now + s + list.length) % list.length; tell(now); });
  svg.tabIndex = 0;
  new ResizeObserver(() => { if (svg.clientWidth !== W) { draw(); if (now >= 0) tell(now); } }).observe(svg);
  draw();
}
});
grappstar.def('js/data-sheets.js', (__out, __use, __load, fetch) => { 'use strict';
// Made by src/build.py: the pages of the paper sheets, width and height in pixels.
__out.default = {"know-your-machine":{"title":"Know your machine","pages":[[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500]],"from":"4287fe7a58f6"},"test-sheets":{"title":"Test sheets","pages":[[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500],[1061,1500]],"from":"88106d4382d6"},"mounting-sheet":{"title":"The launcher on the rover","pages":[[1060,1500],[1060,1500]],"from":"b0cc1797a234"},"test-day-card":{"title":"Test day card","pages":[[1061,1500]],"from":"285e1b7cab15"},"table-test":{"title":"Kitchen table test","pages":[[1060,1500]],"from":"15a5728cc310"},"hazards":{"title":"What can go wrong","pages":[[1725,1220],[1725,1220],[1725,1220],[1725,1220],[1725,1220]],"from":"3b65e0dac6d5"},"wheels-in-sand":{"title":"Small wheels in dry sand","pages":[[1060,1500]],"from":"3184335570a4"},"is-it-normal":{"title":"Is my number normal?","pages":[[1060,1500]],"from":"8fe676a0071b"}};
});
grappstar.def('js/data-throws.js', (__out, __use, __load, fetch) => { 'use strict';
// Made with physics.js: 1, 2 and 3 springs, rail at 34 degrees. p = path of the dart, f = the rope every 0.04 s, all in metres.
__out.default = [{"say":"1.7","range":1.676,"apex":0.688,"v":3.821,"t":0.573,"p":[[0.076,0.469],[0.139,0.509],[0.202,0.546],[0.264,0.578],[0.326,0.606],[0.388,0.63],[0.449,0.65],[0.51,0.666],[0.57,0.677],[0.63,0.685],[0.69,0.688],[0.749,0.687],[0.807,0.682],[0.865,0.672],[0.922,0.659],[0.979,0.641],[1.035,0.62],[1.09,0.594],[1.145,0.564],[1.199,0.53],[1.252,0.493],[1.304,0.451],[1.356,0.405],[1.406,0.355],[1.456,0.301],[1.505,0.244],[1.553,0.182],[1.6,0.117],[1.646,0.047],[1.676,0]],"f":[[[-0.213,0.274],[0.076,0.469]],[[-0.213,0.274],[0.202,0.546]],[[-0.213,0.274],[0.326,0.606]],[[-0.213,0.274],[0.449,0.65]],[[-0.213,0.274],[0.57,0.677]],[[-0.213,0.274],[0.69,0.688]],[[-0.213,0.274],[0.807,0.682]],[[-0.213,0.274],[0.922,0.659]],[[-0.213,0.274],[0.456,0.459],[1.035,0.62]],[[-0.213,0.274],[0.558,0.439],[1.145,0.564]],[[-0.213,0.274],[0.658,0.404],[1.252,0.493]],[[-0.213,0.274],[0.758,0.355],[1.356,0.405]],[[-0.213,0.274],[0.856,0.292],[1.456,0.301]],[[-0.213,0.274],[0.954,0.214],[1.553,0.182]],[[-0.213,0.274],[0.455,0.193],[1.051,0.121],[1.646,0.047]],[[-0.213,0.274],[0.488,0.173],[1.082,0.088],[1.676,0]]]},{"say":"3.5","range":3.505,"apex":1.012,"v":6.034,"t":0.77,"p":[[0.076,0.469],[0.176,0.534],[0.275,0.595],[0.374,0.652],[0.473,0.705],[0.571,0.754],[0.669,0.798],[0.766,0.838],[0.862,0.874],[0.959,0.906],[1.054,0.934],[1.15,0.957],[1.244,0.976],[1.338,0.991],[1.432,1.002],[1.525,1.009],[1.618,1.012],[1.709,1.01],[1.801,1.005],[1.891,0.995],[1.981,0.981],[2.071,0.963],[2.16,0.941],[2.248,0.915],[2.335,0.885],[2.421,0.85],[2.507,0.812],[2.592,0.77],[2.676,0.723],[2.759,0.673],[2.842,0.618],[2.924,0.56],[3.005,0.498],[3.085,0.431],[3.164,0.361],[3.242,0.287],[3.319,0.209],[3.395,0.127],[3.47,0.042],[3.505,0]],"f":[[[-0.213,0.274],[0.076,0.469]],[[-0.213,0.274],[0.275,0.595]],[[-0.213,0.274],[0.473,0.705]],[[-0.213,0.274],[0.669,0.798]],[[-0.213,0.274],[0.338,0.582],[0.862,0.874]],[[-0.213,0.274],[0.522,0.656],[1.054,0.934]],[[-0.213,0.274],[0.704,0.716],[1.244,0.976]],[[-0.213,0.274],[0.883,0.76],[1.432,1.002]],[[-0.213,0.274],[0.505,0.563],[1.061,0.788],[1.618,1.012]],[[-0.213,0.274],[0.673,0.595],[1.237,0.8],[1.801,1.005]],[[-0.213,0.274],[0.839,0.614],[1.41,0.798],[1.981,0.981]],[[-0.213,0.274],[0.426,0.454],[1.004,0.618],[1.581,0.78],[2.16,0.941]],[[-0.213,0.274],[0.584,0.466],[1.167,0.606],[1.751,0.747],[2.335,0.885]],[[-0.213,0.274],[0.741,0.463],[1.329,0.581],[1.918,0.697],[2.507,0.812]],[[-0.213,0.274],[0.897,0.448],[1.49,0.542],[2.083,0.634],[2.676,0.723]],[[-0.213,0.274],[0.457,0.351],[1.053,0.42],[1.649,0.488],[2.245,0.555],[2.842,0.618]],[[-0.213,0.274],[0.61,0.334],[1.208,0.377],[1.807,0.42],[2.406,0.461],[3.005,0.498]],[[-0.213,0.274],[0.764,0.302],[1.364,0.32],[1.964,0.337],[2.564,0.351],[3.164,0.361]],[[-0.213,0.274],[0.919,0.258],[1.519,0.249],[2.119,0.239],[2.719,0.226],[3.319,0.209]],[[-0.213,0.274],[0.476,0.233],[1.075,0.199],[1.674,0.163],[2.273,0.126],[2.872,0.086],[3.47,0.042]],[[-0.213,0.274],[0.513,0.224],[1.112,0.183],[1.71,0.141],[2.309,0.098],[2.907,0.051],[3.505,0]]]},{"say":"4.8","range":4.786,"apex":1.248,"v":7.243,"t":0.883,"p":[[0.076,0.469],[0.196,0.548],[0.315,0.622],[0.434,0.693],[0.553,0.759],[0.671,0.821],[0.788,0.879],[0.905,0.932],[1.022,0.982],[1.138,1.027],[1.253,1.068],[1.368,1.104],[1.482,1.137],[1.596,1.165],[1.709,1.189],[1.822,1.209],[1.934,1.225],[2.046,1.237],[2.156,1.244],[2.267,1.248],[2.376,1.247],[2.485,1.242],[2.594,1.233],[2.701,1.22],[2.808,1.202],[2.914,1.181],[3.019,1.155],[3.124,1.126],[3.228,1.092],[3.332,1.055],[3.434,1.013],[3.536,0.967],[3.636,0.917],[3.736,0.863],[3.836,0.806],[3.934,0.744],[4.031,0.678],[4.127,0.608],[4.223,0.535],[4.317,0.457],[4.411,0.376],[4.503,0.291],[4.595,0.201],[4.685,0.109],[4.775,0.012],[4.786,0]],"f":[[[-0.213,0.274],[0.076,0.469]],[[-0.213,0.274],[0.315,0.622]],[[-0.213,0.274],[0.553,0.759]],[[-0.213,0.274],[0.788,0.879]],[[-0.213,0.274],[0.501,0.683],[1.022,0.982]],[[-0.213,0.274],[0.725,0.782],[1.253,1.068]],[[-0.213,0.274],[0.413,0.592],[0.947,0.865],[1.482,1.137]],[[-0.213,0.274],[0.626,0.673],[1.167,0.931],[1.709,1.189]],[[-0.213,0.274],[0.837,0.739],[1.385,0.982],[1.934,1.225]],[[-0.213,0.274],[0.491,0.562],[1.046,0.79],[1.601,1.018],[2.156,1.244]],[[-0.213,0.274],[0.691,0.614],[1.252,0.826],[1.814,1.037],[2.376,1.247]],[[-0.213,0.274],[0.89,0.652],[1.457,0.846],[2.025,1.04],[2.594,1.233]],[[-0.213,0.274],[0.514,0.498],[1.087,0.675],[1.66,0.852],[2.234,1.029],[2.808,1.202]],[[-0.213,0.274],[0.703,0.525],[1.282,0.684],[1.861,0.843],[2.44,1.001],[3.019,1.155]],[[-0.213,0.274],[0.893,0.539],[1.476,0.679],[2.06,0.819],[2.644,0.957],[3.228,1.092]],[[-0.213,0.274],[0.493,0.418],[1.081,0.539],[1.669,0.66],[2.256,0.781],[2.845,0.898],[3.434,1.013]],[[-0.213,0.274],[0.677,0.425],[1.268,0.526],[1.86,0.627],[2.451,0.727],[3.044,0.824],[3.636,0.917]],[[-0.213,0.274],[0.86,0.419],[1.455,0.5],[2.049,0.58],[2.644,0.658],[3.24,0.734],[3.836,0.806]],[[-0.213,0.274],[0.446,0.34],[1.044,0.4],[1.641,0.459],[2.238,0.518],[2.835,0.575],[3.433,0.629],[4.031,0.678]],[[-0.213,0.274],[0.628,0.327],[1.227,0.366],[1.826,0.405],[2.425,0.442],[3.024,0.477],[3.623,0.509],[4.223,0.535]],[[-0.213,0.274],[0.811,0.302],[1.411,0.32],[2.011,0.336],[2.611,0.352],[3.211,0.364],[3.811,0.373],[4.411,0.376]],[[-0.213,0.274],[0.395,0.269],[0.995,0.265],[1.595,0.26],[2.195,0.254],[2.795,0.247],[3.395,0.236],[3.995,0.222],[4.595,0.201]],[[-0.213,0.274],[0.58,0.239],[1.18,0.212],[1.779,0.185],[2.379,0.157],[2.978,0.127],[3.577,0.094],[4.176,0.056],[4.775,0.012]],[[-0.213,0.274],[0.592,0.236],[1.191,0.208],[1.79,0.18],[2.39,0.151],[2.989,0.12],[3.588,0.085],[4.187,0.046],[4.786,0]]]}];
});
grappstar.def('js/foot.js', (__out, __use, __load, fetch) => { 'use strict';
// The foot of every page: a last picture between the page and the ground, another one on each page. All shapes are the real ones.
const L = __use('js/shapes-launcher.js').default;
const DART = __use('js/shapes-dart.js').default;
const { machine, rover } = __use('js/rover.js');

const soft = (share, to) => `color-mix(in srgb,var(--machine) ${share}%,${to})`;
const look = { body: 'var(--machine)', skin: soft(86, '#6b5b4c'), drill: '#c9b69c', nose: soft(62, '#7a6a5b'), legc: soft(74, '#7a6a5b'), armc: soft(50, '#8a7868') };
const rope = (d, w) => `<path d="${d}" fill="none" stroke="var(--rope)" stroke-width="${w}" stroke-linecap="round"/>`;

// what stands on the ground. w, h: the size of the picture in pixels; g: height of the ground line; slim: a phone; dartSVG from site.js
const scenes = {
  // the dart holds the rope, drills in the ground
  dart({ w, h, slim, dart }) {
    const k = slim ? w / 330 : Math.min(w / 640, h / 96), gx = slim ? w * .2 : w * .5, g = h - 58 * k, ty = g - 21 * k;
    return { g, k, flat: [gx - 9 * k, gx + 175 * k], back: rope(`M${w + 5} ${g - (slim ? 60 : 88) * k}L${gx + 156 * k} ${ty + 2 * k}`, Math.max(2.5, 1.3 * k)), front: `<g transform="translate(${gx} ${ty}) scale(${k})">${dart(look)}</g>` };
  },
  // the launcher on its rover, rope out
  launcher({ w, h, slim }) {
    const k = h * .8 / 600, x = slim ? w * .42 : w * .64, g = h * .84;
    return { g, k: 2, back: rope(`M${x + 232 * k} ${g - 553 * k}Q${x + 600 * k} ${g - 420 * k} ${w + 5} ${g - 300 * k}`, 3), front: `<g transform="translate(${x} ${g}) scale(${k})" color="var(--machine)">${machine({ dart: false })}</g>` };
  },
  // in the air
  films({ w, h, slim, dart }) {
    const k = slim ? w / 420 : Math.min(w / 900, h / 130), x = w * (slim ? .56 : .62), y = h * .42;
    return { g: h * .86, k: 2, back: '', front: rope(`M-5 ${h * .5}Q${w * .3} ${h * .1} ${x - 156 * k * .9} ${y - 6 * k}`, Math.max(2, k)) + `<g transform="translate(${x} ${y}) rotate(12) scale(${-k} ${k})">${dart({ ...look, arm: 0 })}</g>` };
  },
  // only its outline: calculated, not there yet
  proof({ w, h, slim }) {
    const k = slim ? w / 330 : Math.min(w / 640, h / 96), gx = slim ? w * .2 : w * .5, g = h - 58 * k, p = DART.pivots, a = d => `transform="translate(${p.arm[0]} ${-p.arm[2]}) rotate(49.75)" d="${d}"`;
    return { g, k, flat: [gx - 9 * k, gx + 175 * k], back: '', front: `<g transform="translate(${gx} ${g - 21 * k}) scale(${k})" fill="none" stroke="var(--on-sky)" stroke-width="${1.6 / k}"><path d="${DART.covers}"/><path d="${DART.nose}"/><path d="${DART.frame}"/><path stroke="var(--bone)" ${a(DART.drill)}/></g>` };
  },
  // the rover alone, dug in up to its axles, no rope
  why({ w, h, slim }) {
    const k = h * .55 / 190, x = slim ? w * .55 : w * .66, g = h * .74;
    return { g, k: 3, back: `<g transform="translate(${x} ${g + 62 * k}) rotate(-5) scale(${k})" color="var(--machine)">${rover()}</g>`, front: '', heap: [x - 400 * k, x + 210 * k, 16 * k] };
  },
  // the parts of the dart in a row, before it is put together
  build({ w, h, slim }) {
    const k = slim ? w / 300 : Math.min(w / 820, h / 74), g = h * .88, p = (d, x, y, f, r = 0) => `<path transform="translate(${x * k} ${g + y * k}) rotate(${r}) scale(${k})" d="${d}" fill="${f}" fill-rule="evenodd"/>`, a = slim ? 22 : 300;
    return { g, k: 2, back: '', front: p(DART.frame, a, -21, look.body) + (slim ? '' : p(DART.nose, a - 60, -21, look.nose) + p(DART.leg, a + 190, -7, look.legc) + p(DART.arm, a + 370, -13, look.armc)) + p(DART.drill, slim ? 208 : a + 370, -13, '#6d4a34') };
  },
  // a screw set in firm ground, and the rover drives on
  next({ w, h, slim }) {
    const k = h * .5 / 200, x = slim ? w * .74 : w * .72, g = h * .56, s = slim ? w * .24 : w * .44, d = (h - g) * .9;
    const thread = Array.from({ length: 9 }, (_, i) => `M-${9 * k} ${(i + .6) * d / 10}l${18 * k}-${5 * k}v${4 * k}l-${18 * k} ${5 * k}z`).join('');
    return { g, k: 2, over: `<g transform="translate(${s} ${g}) rotate(-12)" fill="#c9b69c"><path d="M-${2.4 * k} -${26 * k}h${4.8 * k}V${d}l-${2.4 * k} ${8 * k}l-${2.4 * k}-${8 * k}z"/><path d="${thread}"/></g>`,
      back: rope(`M${s - 6 * k} ${g - 24 * k}L${x - 352 * k} ${g - 104 * k}`, 3), front: `<g transform="translate(${x} ${g}) scale(${k})" color="var(--machine)">${rover()}</g>` };
  },
  // thrown: the launcher on the left, the dart on its way
  try({ w, h, slim, dart }) {
    const k = h * .66 / 600, x = slim ? w * .16 : w * .1, g = h * .86, X = x + 232 * k, Y = g - 553 * k, dx = w * (slim ? .8 : .74), dy = g - h * .42, q = slim ? w / 900 : Math.min(w / 1500, h / 220);
    return { g, k: 2, back: '', front: `<g transform="translate(${x} ${g}) scale(${k})" color="var(--machine)">${machine()}</g><path d="M${X} ${Y}Q${w * .5} ${-h * .22} ${dx} ${dy}" fill="none" stroke="var(--rope-sky)" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round"/>`
      + `<g transform="translate(${dx + 80 * q} ${dy + 40 * q}) rotate(28) scale(${-q} ${q})">${dart({ ...look, arm: 0 })}</g>` };
  },
};

function foot(hole, dart) {
  const name = document.body.className.match(/\bp-(\w+)/)?.[1], scene = scenes[name] || scenes.dart;
  const put = () => {
    const w = hole.clientWidth, h = hole.clientHeight;
    if (!w) return;
    const s = scene({ w, h, slim: w < 700, dart }), { g, k } = s, [a, b, up] = s.heap || [0, 0, 0];
    const top = Array.from({ length: 81 }, (_, i) => {
      const x = i / 80 * w, level = s.flat && x > s.flat[0] && x < s.flat[1];
      return `${x.toFixed(0)} ${(level ? g : g + Math.sin(x / w * 9) * 1.4 * k + (i % 3) * .6 - (x > a && x < b ? Math.sin((x - a) / (b - a) * Math.PI) ** 2 * up : 0)).toFixed(1)}`;
    }).join('L');
    hole.innerHTML = `<svg width="${w}" height="${h}" aria-hidden="true">${s.back}<path d="M0 ${h}V${g}L${top}V${h}Z" fill="var(--loam)"/>${s.over || ''}${s.front}
      <path d="M0 ${h}V${h - 26}Q${w * .25} ${h - 50} ${w * .5} ${h - 24}T${w} ${h - 34}V${h}Z" fill="var(--top)"/></svg>`;
  };
  new ResizeObserver(() => requestAnimationFrame(put)).observe(hole);
}
Object.assign(__out, { foot });
});
grappstar.def('js/holds.js', (__out, __use, __load, fetch) => { 'use strict';
// What the ground should hold: a hollow bar for the likely range, a tick for the best guess. A measured value is solid.
// The numbers come from the project's own soil sums for the present dart. None of ours is measured.
const { SOILS } = __use('js/physics.js');

const kg = n => { const k = n / 9.81; return k < .75 ? 'half a kilogram' : (k < 3 ? k.toFixed(1) : Math.round(k)) + ' kg'; };

function holds(root, { max = 78.48, rival = false, keys = ['loam', 'bed', 'damp', 'sand'] } = {}) {
  const pc = n => (n / max * 100).toFixed(2) + '%';
  const row = ([name, lo, best, hi]) => `<div class="hrow"><b>${name}</b><div class="lane"><i class="range" style="left:${pc(lo)};width:${pc(hi - lo)}"></i><i class="tick" style="left:${pc(best)}"></i><span class="say2" style="left:${pc(hi)}">about ${kg(best)}, ${lo} to ${hi} N</span></div></div>`;
  root.innerHTML = keys.map(k => row([SOILS[k].name, SOILS[k].lo, SOILS[k].hold, SOILS[k].hi])).join('')
    + (rival ? `<div class="hrow rival"><b>A thrown plough of the same mass in dry beach sand, after 60 cm of dragging</b><div class="lane"><i class="dot" style="left:${pc(75)}"></i><span class="say2 left" style="right:calc(${(100 - 75 / max * 100).toFixed(2)}% + 24px)">7.6 kg on average, measured</span></div></div>` : '')
    + `<div class="hrow axis" aria-hidden="true"><b></b><div class="lane">${[0, 2, 4, 6, 8].filter(k => k * 9.81 <= max + 1).map(k => `<span style="left:${pc(k * 9.81)}">${k}${k === 8 ? ' kg' : ''}</span>`).join('')}</div></div>`;
}

// The same picture for any other list: [name, lowest, best guess, highest] in newtons, all calculated.
function bars(root, list, { max, ticks }) {
  const pc = n => (n / max * 100).toFixed(2) + '%';
  root.innerHTML = list.map(([name, lo, best, hi]) => `<div class="hrow"><b>${name}</b><div class="lane"><i class="range" style="left:${pc(lo)};width:${pc(hi - lo)}"></i><i class="tick" style="left:${pc(best)}"></i></div><span class="n">about ${best} N${lo === hi ? '' : `, likely ${lo} to ${hi}`}</span></div>`).join('')
    + `<div class="hrow axis" aria-hidden="true"><b></b><div class="lane">${ticks.map((k, i) => `<span style="left:${pc(k)}">${k}${i === ticks.length - 1 ? ' N' : ''}</span>`).join('')}</div></div>`;
}
Object.assign(__out, { kg, holds, bars });
});
grappstar.def('js/home.js', (__out, __use, __load, fetch) => { 'use strict';
// The front page: the mission film, tied to scrolling, and the drawing of the three throws.
const { $, $$, clamp, smooth, calm, thin } = __use('js/site.js');
const { startStage, nameTags } = __use('js/stage-loader.js');
const { throwsChart } = __use('js/throws.js');
const { holds } = __use('js/holds.js');
const { sound } = __use('js/sound.js');

// For each chapter: the part of it in which its words are on the screen, and how many seconds "Play the film" gives it.
// Between the words of two chapters there is a picture that says it alone: the shot, the landing, the first bite, the dart coming home.
const PLAN = [
  { id: 'hero', text: [0, .84], secs: 5, scene: [0, 0, .5] }, { id: 'ask', text: [.14, .92], secs: 9, scene: [0, .5, 1] }, { id: 'load', text: [.08, .84], secs: 5 }, { id: 'draw', text: [.08, .84], secs: 6 },
  { id: 'shot', text: [.06, .50], secs: 9 }, { id: 'flight', text: [.12, .74], secs: 9 }, { id: 'landing', text: [.24, .86], secs: 13 },
  { id: 'drill', text: [.32, .88], secs: 14 }, { id: 'pull', text: [.08, .86], secs: 13 }, { id: 'home', text: [.08, .60], secs: 15 },
];
// scene: which chapter of the 3D film it shows, and from where to where. Two of the page's chapters share the first one of the film.
PLAN.forEach((p, i) => { p.scene ||= [i - 1, 0, 1]; });
const FADE = .05;

const film = $('.film'), canvas = $('canvas', film), chaps = $$('.chaps>li', film), caps = chaps.map(c => $('.cap', c)), last = chaps.length - 1;
const gauge = $('.gauge', film), end = $('.end', film);
let stage = null, whole = false, spots = [], vh = 1, now = -1, place = 0, part = 0, names = null;
const upright = matchMedia('(max-aspect-ratio:10/11)');

const flat = () => {
  film.classList.add('flat');
  film.classList.remove('on');
  caps.forEach(c => { c.style.visibility = ''; c.style.removeProperty('--o'); });      // the scroll may have hidden some already
};

// Where each chapter begins and ends on the page. A chapter is on when the middle line of the window is inside it.
const measure = () => {
  vh = innerHeight;
  const y = scrollY;
  spots = chaps.map((c, i) => {
    const r = c.getBoundingClientRect();
    const top = i ? 0 : vh * .5, end = i === last ? vh * .5 : 0;      // the first one starts, the last one ends with the window
    return { a: r.top + y + top, h: r.height - top - end, b: r.bottom + y };
  });
  rooms();
};

// The part of the picture that no words cover: the scene keeps what each chapter is about inside it.
// First between the headline and the lines at the bottom, then right of the words, on an upright screen above them; without words the whole picture.
const sideways = matchMedia('(max-height:560px) and (min-aspect-ratio:10/11)');
let words = { x: 0, y: 0 }, low = false;
const rooms = () => {
  low = upright.matches;
  const b = canvas.getBoundingClientRect(), W = b.width, H = b.height, box = q => q.getBoundingClientRect();
  const first = box(caps[0]), h1 = box($('.state', caps[0])).bottom - first.top, under = box($('.under', caps[0])).top - first.top;
  const cap = caps[1], end = W - (low ? 26 : Math.max(16, innerWidth * .024) + 52);
  words = { x: box(cap).right - b.left, y: parseFloat(getComputedStyle(cap).top) };
  stage?.room([
    sideways.matches ? [box(caps[0]).right - b.left + 20, 76, end, H - 24] : [low ? 8 : W * .1, h1 + 6, end, Math.min(H, under - 10)],
    low ? [8, 72, end, words.y - 26] : [words.x + 30, 72, end, H - 24],
    low ? [8, 80, end, H * .82] : [W * .07, 78, end, H - 30],
    [low ? 8 : W * .07, 78, end, H - 118],                      // the last picture stands above its two buttons
  ], PLAN.filter(p => p.id !== 'ask').map(p => p.scene[2] < 1 ? [0, p.text[1] * p.scene[2]] : p.text));
};

const knots = $('.knots ol');
knots.innerHTML = chaps.map((c, i) => {
  const t = i ? $('h2', c).textContent : 'The dart';
  return `<li><button type="button" data-i="${i}" aria-label="Step ${i + 1}: ${t}"><span>${t}</span></button></li>`;
}).join('');
const goTo = i => scrollTo({ top: i ? spots[i].a + spots[i].h * (PLAN[i].text[0] + .10) - vh * .5 : 0, behavior: calm ? 'auto' : 'smooth' });
knots.addEventListener('click', e => {
  const b = e.target.closest('button');
  if (b) { stop(); goTo(+b.dataset.i); }
});

// Until the scene runs, the finished picture of the chapter stands there, and changes with the chapter.
const first = $('.poster', film), shown = { 0: first };
const picture = i => {
  if (!shown[i]) {
    const p = shown[i] = new Image();
    p.alt = '';
    p.className = 'poster over';
    p.src = $('.still', chaps[i]).getAttribute('src');
    p.decode().catch(() => {}).then(() => requestAnimationFrame(() => p.classList.toggle('now', now === i)));
    first.parentElement.after(p);
  }
  for (const k in shown) if (+k) shown[k].classList.toggle('now', +k === i && shown[k].complete);
};
const live = () => film.classList.toggle('on', !!stage && (whole || place < .46));

const plays = $$('[data-play]', film), side = $('.play', film), root = document.documentElement;
let queued = false, playing = 0;
const update = () => {
  queued = false;
  if (film.classList.contains('flat') || !spots.length) return;
  const L = scrollY + vh * .5;
  let i = spots.findIndex(s => L < s.a + s.h);
  if (i < 0) i = last;
  const t = clamp((L - spots[i].a) / spots[i].h), [a, b] = PLAN[i].text, on = (i ? smooth(t, a, a + FADE) : 1) * (1 - smooth(t, b - FADE, b));
  caps.forEach((c, k) => {
    const o = k === i && on > .5 ? 1 : 0;               // the words are there or not: whoever stops scrolling half way never reads half a caption
    c.style.setProperty('--o', o);
    c.style.visibility = o < .01 ? 'hidden' : '';
  });
  const over = i === last ? smooth(t, .86, .93) : 0;
  end.style.setProperty('--o', over.toFixed(3));
  end.style.visibility = over < .01 ? 'hidden' : '';
  side.classList.toggle('gone', over > .3);
  film.style.setProperty('--h', i || on < .5 ? 0 : 1);
  film.style.setProperty('--v', i && on > .5 ? 1 : 0);
  const [film3, from, to] = PLAN[i].scene, u = from + (to - from) * t;
  place = film3 + u;
  part = t;
  stage?.setScroll(film3, u);
  knots.style.setProperty('--f', clamp((i + t) / last).toFixed(4));
  if (i !== now) {
    now = i;
    side.hidden = !i && !playing;
    if (!whole) picture(i);
    $$('button', knots).forEach((b, k) => {
      b.classList.toggle('done', k < i);
      if (k === i) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
    });
  }
  if (!whole) live();
  names?.();                 // the words have moved: which names of parts may stand beside them now
};
const ask = () => { if (!queued) { queued = true; requestAnimationFrame(update); } };

// "Play the film": the page scrolls by itself. Any touch of wheel, key or finger stops it.
const stop = () => {
  if (!playing) return;
  cancelAnimationFrame(playing);
  playing = 0;
  plays.forEach(p => { p.textContent = 'Play the film'; });
  side.hidden = now < 1;
  root.style.scrollBehavior = '';
};
const play = from => {
  const end = spots.at(-1).b - vh, begin = spots[0].a - vh * .5;
  let y = from || scrollY < begin || scrollY > end - 60 ? begin : scrollY, then = performance.now();
  root.style.scrollBehavior = 'auto';
  plays.forEach(p => { p.textContent = 'Stop'; });
  side.hidden = false;
  const step = t => {
    y += Math.min(60, t - then) / 1000 * spots[Math.max(0, now)].h / PLAN[Math.max(0, now)].secs;
    then = t;
    scrollTo(0, y);
    if (y < end) playing = requestAnimationFrame(step); else stop();
  };
  playing = requestAnimationFrame(step);
};
plays.forEach(p => p.addEventListener('click', () => { if (playing) stop(); else play(); }));
$('[data-again]', film).addEventListener('click', () => { stop(); scrollTo({ top: 0, behavior: 'instant' }); measure(); play(true); });
for (const ev of ['wheel', 'touchstart', 'keydown']) addEventListener(ev, e => { if (!e.target.closest?.('[data-play],[data-again]')) stop(); }, { passive: true });

// What the scene says about each picture: the pull in the rope for the needle, the moment of the shot for the sound.
const hum = sound($('.hear', film));
const frame = f => {
  const on = f.s > 7.1 && f.s < 7.98;
  if (gauge.classList.contains('on') !== on) { gauge.classList.toggle('on', on); names?.(); }
  if (on) {
    gauge.style.setProperty('--a', (-90 + 180 * Math.min(1, f.pull / 40)).toFixed(1) + 'deg');
    const n = Math.round(f.pull) + ' N';
    if (gauge.dataset.n !== n) gauge.dataset.n = $('.num', gauge).textContent = n;
  }
  hum(f);
};

if (calm || navigator.connection?.saveData) flat();
else {
  measure();
  update();
  addEventListener('scroll', ask, { passive: true });
  new ResizeObserver(() => requestAnimationFrame(() => { measure(); ask(); })).observe(document.body);
  // the picture first, then the film: the scene starts to load when the page itself is complete
  const free = l => gauge.classList.contains('on') && l.x > gauge.offsetLeft - 130 && l.x < gauge.offsetLeft + gauge.offsetWidth && l.y < gauge.offsetTop + gauge.offsetHeight + 14 ? false       // not under the needle
    : l.id !== 'rover' && part < PLAN[Math.max(0, now)].text[1] && part > PLAN[Math.max(0, now)].text[0] - .04
    ? low ? l.y < words.y - 20 : l.x > words.x - 2 || l.y < words.y - 24 : true;       // not under the words
  const say = $('.wait', film);
  const begin = async () => {
    film.classList.add('loading');
    names = nameTags($('.labels', film), canvas, free);
    stage = await startStage(canvas, { fail: flat, early: true, onFrame: frame, onLabel: names,
      onProgress: p => { film.style.setProperty('--l', p); say.textContent = `The 3D film is loading: ${Math.round(p * 100)} %`; } });
    if (!stage) return;
    measure();
    update();
    stage.whole.then(() => { whole = true; film.classList.add('whole'); live(); update(); }, flat);
  };
  // on a very slow line the pictures of the chapters tell the story, and the 3D film loads when somebody asks for the film
  // on a phone it loads with the first touch: whoever only looks at the first screen does not pay 4 MB for it
  if (thin) plays.forEach(p => p.addEventListener('click', () => { if (!stage && !film.classList.contains('loading')) begin(); }));
  else if (matchMedia('(pointer:coarse)').matches) {
    const go = () => { for (const ev of ['touchstart', 'pointerdown', 'keydown', 'scroll']) removeEventListener(ev, go); begin(); };
    for (const ev of ['touchstart', 'pointerdown', 'keydown', 'scroll']) addEventListener(ev, go, { passive: true });
  } else if (document.readyState === 'complete') begin(); else addEventListener('load', begin, { once: true });
}
throwsChart($('.throws'));
holds($('#holds'), { rival: true });
});
grappstar.def('js/launcher-page.js', (__out, __use, __load, fetch) => { 'use strict';
// The launcher's page: the close-up and the moving side view of the gears.
const { $ } = __use('js/site.js');
const { bench } = __use('js/bench.js');
const { mechanism } = __use('js/mech.js');

mechanism($('.mech'));
bench($('.bench'), 'launcher');
});
grappstar.def('js/mech.js', (__out, __use, __load, fetch) => { 'use strict';
// The launcher's gears in side view. Outlines, tooth counts and angles are the real ones, only the speed is not:
// the real draw takes about a minute and stops after each of its 24 steps to wind up loose rope.
const L = __use('js/shapes-launcher.js').default;
const { $, $$, calm, clamp, dartSVG, mix, smooth, whileSeen } = __use('js/site.js');

const DEG = Math.PI / 180;
const DRAW = 424.8, LET = 431.9, TURN = 40 / 26 * 360;      // degrees of the small drive gear: full draw, the last tooth lets go, one turn of the big gear
const MM = 26 / 40 * DEG * 50;                               // millimetres of sled for each of these degrees
const PLAY = 36, COLLAR = 29, RD = 26;                       // free play of the main shaft, what the collar needs of it, radius of the rope on the drum
const UP = 85;                                               // height of the rope over the main shaft, measured square to the rail
const g = (id, c, inner) => `<g data-g="${id}" transform="translate(${c[0].toFixed(2)} ${c[1].toFixed(2)})"><g>${inner}</g></g>`;
const path = (k, a) => `<path d="${L[k]}" fill-rule="evenodd" ${a}/>`;

function mechanism(root) {
  const svg = $('svg', root), say = $('.say', root), buttons = $$('button[data-m]', root), c = L.c;
  const along = (a, u) => [a * .82904 + u * -.55919, a * -.55919 - u * .82904];         // way along the rail and height over it, to the drawing
  const P = (a, u) => along(a, u).map(v => v.toFixed(1)).join(' ');
  const wheel = (k, col) => g(k, c[k] || c.big, path(k, `fill="${col}"`) + '<circle r="4.5" fill="#141210"/>');
  // the colours of the printed parts, the black ones a little lighter so that they show on black
  const BLUE = '#1f6be0', GREY = '#8d9297', BLACK = '#41454c', line = 'stroke="#868c95" stroke-width="1"';
  const dark = (k, id = k) => g(id, c[k] || c.big, path(k, `fill="${BLACK}" ${line}`) + '<circle r="4.5" fill="#141210"/>');
  // the 13 missing teeth: a piece of a ring on the layer that touches the sled
  const arc = (r, a) => `${(r * Math.cos(a * DEG)).toFixed(2)} ${(r * Math.sin(a * DEG)).toFixed(2)}`, gap = `<path data-gap d="M${arc(47.4, 144.5)}L${arc(53, 144.5)}A53 53 0 0 1 ${arc(53, 257)}L${arc(47.4, 257)}A47.4 47.4 0 0 0 ${arc(47.4, 144.5)}Z" fill="#ff6a1f"/>`;
  svg.innerHTML = `<defs><linearGradient id="away" gradientUnits="userSpaceOnUse" x1="250" x2="352" y1="0" y2="0"><stop stop-color="#ff5a1f"/><stop offset="1" stop-color="#ff5a1f" stop-opacity="0"/></linearGradient></defs>
    ${path('deck', `fill="${GREY}"`)}${path('side', `fill="${BLUE}" fill-opacity=".13" stroke="${BLUE}" stroke-width="1.6"`)}
    ${path('stand', 'fill="#5d6166"')}${path('rail', 'fill="#6c7176" stroke="#a3a7ab" stroke-width="1"')}
    ${path('gearbox', 'fill="#b9bdc2"')}${path('bumper', 'fill="#f56b13"')}
    <g data-g="sled">${path('sled', `fill="${BLACK}" ${line}`)}${path('yoke', `fill="#2f3237" ${line}`)}</g>
    <path data-g="rope" fill="none" stroke="var(--rope)" stroke-width="3" stroke-linejoin="round"/>
    <g data-g="dart"><g transform="translate(${P(234, 87)}) rotate(-34) scale(-1 1)">${dartSVG({ arm: 0, body: '#3a3e45', skin: '#5a6068', drill: '#ff6a2c', nose: '#ff6a2c', legc: '#6b717a', armc: '#3c4047' })}</g></g>
    <path data-g="spring" fill="none" stroke="#d9d2c6" stroke-width="2.6" stroke-linejoin="round"/>
    <circle cx="${c.launch_pin_gate_r[0]}" cy="${c.launch_pin_gate_r[1]}" r="6" fill="#d9d2c6"/>
    <g class="t-launch">${g('big_full', c.big, path('big_full', 'fill="#292c31" stroke="#6b717a" stroke-width="1"'))}${g('big_sector', c.big, gap + path('big_sector', `fill="${BLACK}" ${line}`) + '<circle r="5" fill="#141210"/>')}</g>
    <g class="t-winch">${wheel('i1', BLUE)}${wheel('i2', BLUE)}${wheel('i3', BLUE)}${dark('drum')}<circle cx="${c.drum[0]}" cy="${c.drum[1]}" r="${RD}" fill="none" stroke="#ff5a1f" stroke-width="4"/>${dark('wgear')}</g>
    <g class="t-motor">${wheel('main', '#2f7bf0')}${dark('pinion')}</g>
    <g class="t-launch">${dark('drive')}</g>`;
  const el = {};
  $$('[data-g]', svg).forEach(e => { el[e.dataset.g] = e; });
  const hole = $('[data-gap]', svg);
  const turn = (id, deg) => el[id].firstElementChild.setAttribute('transform', `rotate(${deg.toFixed(2)})`);

  // the state. main: motor side; play: 0 to 36; drive: the draw; sled in mm drawn; out: way of the dart along the rail, null = lying in the launcher
  const s = { mode: 'stop', main: 0, play: 0, drive: 0, sled: 0, winch: 0, drum: 0, out: null, shot: 0, far: false };

  const draw = () => {
    turn('pinion', -s.main * 44 / 16); turn('main', s.main); turn('drive', s.drive);
    turn('big_full', -s.drive * 26 / 40); turn('big_sector', -s.drive * 26 / 40);
    turn('i1', -s.winch * 30 / 26); turn('i2', s.winch * 30 / 26); turn('i3', -s.winch * 30 / 26); turn('wgear', s.winch * 1.5); turn('drum', s.drum);
    const back = along(-s.sled, 0).join(' ');
    el.sled.setAttribute('transform', `translate(${back})`);
    const d = s.out ?? -s.sled, seen = !s.far;
    el.dart.setAttribute('transform', `translate(${along(d, 0).join(' ')})`);
    el.dart.style.opacity = seen ? 1 : 0;
    const tail = 74 + d, from = P(-236, 57.1 + RD + 1.5);
    el.rope.setAttribute('d', s.far ? `M${from}L${P(255, UP)}Q${P(420, UP - 10)} 470 -90` : `M${from}L${P(tail, UP)}`);
    // the spring between its two pins
    const a0 = 63.25 - s.sled, a1 = 252.15, n = 26, q = [];
    for (let i = 0; i <= n; i++) q.push(P(mix(a0 + 12, a1 - 12, i / n), 74 + (i % 2 ? 7 : -7)));
    el.spring.setAttribute('d', `M${P(a0, 74)}L${q.join('L')}L${P(a1, 74)}`);
    el.rope.setAttribute('stroke', s.far ? 'url(#away)' : 'var(--rope)');         // it fades before it reaches the words beside the picture
    const now = s.drive % TURN;
    hole.style.opacity = s.shot ? 1 : (.3 + .7 * smooth(now, DRAW - 150, DRAW - 20) * (1 - smooth(now, LET, LET + 60))).toFixed(2);
    svg.dataset.on = s.mode;
  };

  const texts = {
    stop: 'The motor is off. Its worm gear and a one-way bearing hold everything where it is, without current.',
    fplay: 'First 36 degrees of free play. In the first 29 of them a collar screws itself out of the drum, so the drum is free before the sled moves.',
    draw: 'Forward. A one-way bearing grips, the big gear pulls the sled back, the springs stretch. The winch gears turn along, but the drum is free.',
    gap: 'The gap has come round. No tooth holds the sled, so the springs throw it forward, and the dart with it.',
    rest: 'The big gear turns on until its first tooth stands ready for the next draw.',
    bplay: 'Backward. The first one-way bearing slips, a second one keeps the big gear from following. The collar screws itself into the drum.',
    wind: 'The collar is in, the drum turns with the motor and winds the rope. With an anchored dart the rover moves. With a free one the dart comes home.',
    held: 'Nothing to wind in. A second one-way bearing keeps the big gear still, so the springs stay drawn. Only a shot empties them.',
    idle: 'The dart already sits in the launcher, so there is nothing to wind in.',
    home: 'The dart is back in the launcher. One motor has done both jobs, and nothing had to be switched.',
  };
  let told = '';
  const tell = k => { if (k !== told) { told = k; say.textContent = texts[k]; } };
  const setMode = m => {
    s.mode = m;
    buttons.forEach(b => b.setAttribute('aria-pressed', b.dataset.m === m));
    if (m === 'stop') tell('stop');
  };

  const step = dt => {
    if (s.shot > 0) {                                   // the shot: sled first, then the dart alone
      s.shot += dt;
      const t = s.shot, a = clamp(t / .22);
      s.sled = 241 * (1 - a * a);
      const o = t < .22 ? -s.sled : (t - .22) * 1500;
      s.drum += (o - s.out) / RD / DEG; s.out = o;
      if (o > 620) { s.shot = 0; s.far = true; s.out = 620; }
    }
    if (s.mode === 'fwd') {
      const d = 118 * dt;
      s.main += d; s.winch += d;
      if (s.play < PLAY) { s.play = Math.min(PLAY, s.play + d); tell('fplay'); return; }
      const before = s.drive % TURN, now = before + d;
      s.drive += d;
      if (now < DRAW) { if (!s.shot) { s.sled = now * MM; tell(before < 2 && s.far ? 'draw' : 'draw'); } }
      else if (before < LET && now >= LET) { s.shot = 1e-6; if (s.out === null) s.out = -241; else s.shot = 1e-6; tell('gap'); }
      else if (now >= LET && !s.shot) tell('rest');
      if (now >= TURN) { s.drive = Math.round(s.drive / TURN) * TURN; if (s.far) setMode('stop'); }
    } else if (s.mode === 'back') {
      const d = 210 * dt;
      s.main -= d; s.winch -= d;
      if (s.play > 0) s.play = Math.max(0, s.play - d);
      if (s.play > PLAY - COLLAR) { tell('bplay'); return; }
      s.drum -= d * 1.5;
      if (s.out !== null) {
        tell('wind');
        s.far = false; s.out -= d * 1.5 * DEG * RD;
        if (s.out <= 0) { s.out = null; setMode('stop'); tell('home'); }
      } else { setMode('stop'); tell(s.sled > 1 ? 'held' : 'idle'); }
    }
  };

  // for those who want no motion: every press jumps to the next standing picture
  const jump = m => {
    setMode(m);
    if (m === 'fwd') {
      if (s.sled < 1 && !s.far) { s.drive = DRAW; s.sled = 241; tell('draw'); }
      else if (!s.far) { s.drive = TURN; s.sled = 0; s.far = true; s.out = 620; tell('gap'); }
    } else if (m === 'back') { const was = s.far; s.far = false; s.out = null; tell(was ? 'home' : s.sled > 1 ? 'held' : 'idle'); }
    draw();
  };

  let run = 0, last = 0, seen = false;
  const tick = t => {
    const dt = Math.min(.05, (t - last) / 1000); last = t;
    for (let i = 0; i < 4; i++) step(dt / 4);
    draw();
    run = seen && (s.mode !== 'stop' || s.shot) ? requestAnimationFrame(tick) : 0;
  };
  const wake = () => { if (!run && seen) { last = performance.now(); run = requestAnimationFrame(tick); } };
  buttons.forEach(b => b.addEventListener('click', () => {
    const m = b.dataset.m;
    if (m === 'fwd' && s.far) { say.textContent = 'The dart is still out there. Wind it in first: motor backward.'; told = ''; return; }
    if (calm) return jump(m);
    if (m === 'fwd' && s.out === null && s.sled < 1) s.drive = Math.round(s.drive / TURN) * TURN;
    setMode(m); wake();
  }));
  whileSeen(svg, () => { seen = true; if (s.mode !== 'stop' || s.shot) wake(); }, () => { seen = false; });
  setMode('stop');
  draw();
}
Object.assign(__out, { mechanism });
});
grappstar.def('js/next-page.js', (__out, __use, __load, fetch) => { 'use strict';
// The Next page: the sinking wheel, three goals, the screw anchor that is set first, and the small tests.
const { SOILS, HELP } = __use('js/physics.js');
const { $, $$, calm, dartSVG, whileSeen } = __use('js/site.js');
const { machine, rover } = __use('js/rover.js');
const { bars } = __use('js/holds.js');

const block = (x, y, part = 1) => `<rect x="${x}" y="${y}" width="56" height="56" rx="4" fill="none" stroke="#d3bfa6" stroke-width="2"/><rect x="${x}" y="${y + 56 * (1 - part)}" width="56" height="${56 * part}" rx="4" fill="#d3bfa6" fill-opacity=".45"/>`;
const now = +document.body.dataset.ready;                              // kg with battery and dart; every square is one kilogram
$('#g-mass').innerHTML = `<g>${Array.from({ length: Math.ceil(now) }, (_, i) => block(4 + (i % 4) * 64, 146 - Math.floor(i / 4) * 64, Math.min(1, now - i))).join('')}${block(340, 146, .8)}</g>
  <path d="M0 204H560" stroke="#8a7a69" stroke-width="2"/><g font-size="17" color="#d3bfa6"><text x="4" y="230">today, about ${now} kg, ready to go</text><text x="340" y="230">goal, 0.8 kg</text></g>`;
const pale = { body: '#e9dcc6', skin: '#5a4c40', nose: '#6b5e52', legc: '#8d7f70', armc: '#b8a68f' };
// dry sand, N: lowest, best guess, highest. Drills: js/physics.js. Scoops: HELP in js/physics.js, out of docs/next_version/system_sum/limits.py
bars($('#g-hold'), [['Today\'s drills, if they get in', SOILS.sand.lo, SOILS.sand.hold, SOILS.sand.hi], ['The small scoop, thrown', ...HELP.thrown], ['The big scoop, laid out', ...HELP.scoop]], { max: 100, ticks: [0, 25, 50, 75, 100] });

const lean = 17 * Math.PI / 180, nx = 92 + 140 * Math.cos(lean) + 553 * Math.sin(lean), ny = 140 * Math.sin(lean) - 553 * Math.cos(lean);
$('#g-low').innerHTML = `<path d="M-400 0H1040V70H-400Z" fill="#3b2a20"/><g opacity=".22">${machine()}</g><g class="lean">${machine()}</g>
  <path class="rp" d="M${nx.toFixed(0)} ${ny.toFixed(0)}L842 -24" stroke="var(--rope)" stroke-width="7"/><g transform="translate(1000 -21) scale(-1 1)">${dartSVG({ arm: 49.75, drill: '#d3bfa6', ...pale })}</g>
  <path d="M560 -553v553M540 -553h40M540 0h40" stroke="var(--bone)" stroke-width="4"/><text x="592" y="-300" font-size="44">55 cm</text>`;

// The screw anchor, 1 unit = 1 mm, but the screw itself is drawn three times as big: 10 cm would hardly be seen. The rover turns it in on firm ground, pulls to test it, drives on, sinks, winds itself back.
// The screw leans 15 degrees away from the pull.
const ahead = $('.ahead'), acts = $$('.acts li'), WIDE = 3600, bury = 95;
const slim = innerWidth < 760, from = slim ? 1150 : 0, post = slim ? 1400 : 700;
const ground = x => x < 2150 ? 0 : x < 2700 ? 20 * (1 - Math.cos((x - 2150) / 550 * Math.PI)) : 40;
const ribs = Array.from({ length: 24 }, (_, i) => `M-34 ${-410 + i * 30}l68-17v10l-68 17z`).join('');
ahead.setAttribute('viewBox', `${from} -620 ${WIDE - from} 990`);
ahead.innerHTML = `<defs><clipPath id="wound"><rect x="-40" y="22" width="80" height="244"/></clipPath></defs>
  <path d="M${from} 0H2150C2350 0 2500 40 2700 40H${WIDE}V370H${from}Z" fill="var(--loam)"/><path d="M2150 0C2350 0 2500 40 2700 40H${WIDE}V370H2600C2480 200 2260 90 2150 0Z" fill="var(--drift)"/>
  <g transform="translate(${post} 0) rotate(-15)"><g class="core"><path d="M-6-20h12V264L0 298l-6-34z" fill="#4c4138"/><path d="M-15-34h30v22h-30z" fill="var(--brass)"/></g><g clip-path="url(#wound)"><path d="${ribs}" fill="#4c4138"/></g></g>
  <path class="line" fill="none" stroke="var(--rope)" stroke-width="9"/><g class="car"></g>
  <path d="M2150 0C2350 0 2500 40 2700 40H${WIDE}V370H2600C2480 200 2260 90 2150 0Z" fill="var(--drift)" fill-opacity=".8"/>
  <text class="cm" x="${post + 130}" y="${slim ? 200 : 180}" font-size="${slim ? 74 : 52}" style="color:var(--bone)">10 cm<tspan x="${post + 130}" dy="1.2em" font-size="${slim ? 52 : 36}">drawn 3 times as big</tspan></text>`;
const car = $('.car', ahead), line = $('.line', ahead), core = $('.core', ahead), wound = $('#wound rect', ahead), cm = $('.cm', ahead);
const R15 = 15 * Math.PI / 180, HOME = post + 440, TEST = HOME + 230, END = 2950, UP = 312;

// high: how far the screw still stands out of the ground. motor: how high its motor sits on the mast.
const put = (x, turn, high, motor) => {
  const sink = Math.max(0, Math.min(1, (x - 2350) / 600)) * bury, y = ground(x) + sink, h = high + 12;
  core.setAttribute('transform', `translate(0 ${-high})`);
  wound.setAttribute('y', 22 - high);
  cm.style.opacity = 1 - high / UP;
  car.setAttribute('transform', `translate(${x} ${y}) rotate(${sink / bury * -4})`);
  car.innerHTML = `<g color="var(--machine)">${rover({ turn })}<g transform="translate(-440 0) rotate(-15)"><path d="M-30-560h9V-52h-9zM21-560h9V-52h-9z" fill="currentColor"/><path d="M-44 ${-150 - motor}h88v108h-88z" fill="var(--brass)"/></g>
    <path d="M-460-150h130v26h-130z" fill="currentColor"/><circle cx="-352" cy="-100" r="20" fill="var(--brass)"/></g>`;
  line.setAttribute('d', `M${(post - Math.sin(R15) * h).toFixed(1)} ${(-Math.cos(R15) * h).toFixed(1)}L${(x - 352).toFixed(1)} ${(y - 104).toFixed(1)}`);
};
const act = i => acts.forEach((li, k) => li.classList.toggle('on', k === i));

if (calm) put(END, 0, 0, UP);
else {
  let t = 0, last = 0, run = 0, spin = 0, was = HOME;
  const ease = (a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
  const step = now => {
    const dt = Math.min(50, now - (last || now)) / 1000;
    last = now;
    t = (t + dt) % 20;
    const high = UP * (1 - Math.min(1, t / 4)), motor = t < 4 ? high : UP * ease(4.1, 5);
    const x = HOME + (TEST - HOME) * ease(4.6, 5.6) + (END - TEST) * (ease(7.2, 11.4) - ease(13.6, 18.6));
    spin += t > 11.2 && t < 13.2 ? dt * 9 : (x - was) / 72;          // stuck: the wheels turn, the rover does not
    was = x;
    put(x, spin * 57.3, high, motor);
    line.style.strokeWidth = t > 5.8 && t < 7 ? 9 + 5 * Math.sin((t - 5.8) / 1.2 * Math.PI) : 9;
    act(t < 4.4 ? 0 : t < 7.2 ? 1 : t < 11.2 ? 2 : t < 13.6 ? 3 : 4);
    run = requestAnimationFrame(step);
  };
  put(HOME, 0, UP, UP);
  whileSeen(ahead, () => { last = 0; run = requestAnimationFrame(step); }, () => cancelAnimationFrame(run));
}

// the small tests, not to scale
const soil = `<defs><linearGradient id="down" x2="0" y2="1"><stop offset=".45" stop-color="#2a1a10"/><stop offset="1" stop-color="#2a1a10" stop-opacity="0"/></linearGradient></defs><path d="M0 92l38-3 24 2 61-3 18 3 77-1 30 2 52-4 26 3 90 0 22-3 47 3 63-2 19 3 58-2 75 1V430H0Z" fill="url(#down)"/>`;
const pull = (x, y, to) => `<path d="M${x} ${y}H${to}" stroke="var(--rope)" stroke-width="4"/><path d="M${to - 6} ${y - 8}l16 8-16 8z" fill="var(--rope)"/>`;
const bottle = x => `<path d="M${x} 6l7-14v-9h12v9l7 14v52h-26z" fill="#9fb4bf"/><path d="M${x + 6}-22h14v6h-14z" fill="var(--rope)"/>`;
const flight = Array.from({ length: 8 }, (_, i) => `M-38 ${120 + i * 26}l76-15v8l-76 15z`).join('');

// the four first tests: these drawings stand there until the pictures are made (build.py, <!--shot-->), not to scale
const ink = '#2a1a10', big = slim ? 30 : 22, words = (a, c = ink) => a.map(([x, y, s]) => `<text x="${x}" y="${y}" font-size="${big}" style="color:${c}">${s}</text>`).join('');
const floor = (h, c) => `<path d="M0 92l38-3 24 2 61-3 18 3 77-1 30 2 52-4 26 3 90 0 22-3 47 3 63-2 19 3 41-2 92 2V${h}H0Z" fill="${c}"/>`;
const scale = (x, y) => `<path d="M${x + 86} ${y}h60" stroke="var(--rope-sky)" stroke-width="4"/><rect x="${x}" y="${y - 22}" width="86" height="44" rx="6" fill="#4c4138"/><text x="${x + 12}" y="${y + 8}" font-size="24" style="color:#f7ead7">kg ?</text>`;
const first = {
  'f-drill': () => `${floor(210, '#2a1a10')}<g transform="translate(340 108) rotate(45)"><path d="M-26-240h52v106l-12 14h-28l-12-14z" fill="var(--rope)"/><path d="M-7-126h14V-24L0 0l-7-24z" fill="var(--rope)"/><path d="${Array.from({ length: 5 }, (_, i) => `M-27 ${-104 + i * 19}l54-14v8l-54 14z`).join('')}" fill="var(--rope)"/></g>
    <g transform="translate(530 -82) rotate(45)"><path d="M-6-60h12V-18h13L0 8l-19-26h13z" fill="${ink}"/></g><path d="M446 90A90 90 0 0 0 419 29" fill="none" stroke="${ink}" stroke-width="3"/>
    ${words([[462, 64, '45 degrees'], [40, -76, 'push like 150 g,'], [40, -76 + big * 1.35, 'turn 40 times']])}${words([[40, 160, 'how deep?']], '#f7ead7')}`,
  'f-garden': () => `${floor(330, '#2a1a10')}<path d="M92 34h40V240l-20 26-20-26z" fill="#d3bfa6"/><path d="M570 34h22V240l-11 26-11-26z" fill="#d3bfa6"/><g transform="translate(300 0)"><path d="M-11 34h22V240L0 266l-11-26z" fill="var(--rope)"/><path d="${Array.from({ length: 6 }, (_, i) => `M-28 ${118 + i * 22}l56-12v8l-56 12z`).join('')}" fill="var(--rope)"/></g>
    <path d="M311 58H372" stroke="var(--rope-sky)" stroke-width="4"/>${scale(372, 58)}${words([[56, 306, 'thick stick'], [264, 306, 'screw'], [slim ? 496 : 516, 306, 'middle stick']], '#f7ead7')}`,
  'f-table': () => `<path d="M0 210H500V236H0Z" fill="#8a6a48"/><path d="M44 130H496V204H44Z" fill="#fbf6ea"/><path d="M40 96V206H500V96" fill="none" stroke="#4c4138" stroke-width="8"/><g fill="#4c4138"><circle cx="170" cy="130" r="38"/><circle cx="320" cy="130" r="38"/><path d="M136 84H354V98H136Z"/></g><path d="M200 66h90v18h-90z" fill="var(--rope)"/>
    <path d="M354 92L508 82Q532 82 532 104V226" fill="none" stroke="var(--rope-sky)" stroke-width="3"/><circle cx="510" cy="100" r="17" fill="#4c4138"/><path d="M500 226h68l-10 72h-48z" fill="var(--rope)"/>
    ${words([[60, 190, 'salt'], [206, 52, 'coins'], [582, 256, 'pour salt'], [582, 256 + big * 1.25, 'slowly']])}`,
  'g-cart': () => `<g transform="translate(190 104) scale(.42)" color="#4c4138"><path d="M-300-300h360v150h-360z" fill="none" stroke="#4c4138" stroke-width="12"/><g transform="translate(0 30)">${rover()}</g></g>${floor(210, '#a87f4c')}
    ${pull(262, 56, 470).replaceAll('--rope', '--rope-sky')}${scale(482, 56)}${words([[60, 140, 'sunk to the axles'], [60, 140 + big * 1.3, 'wheels blocked, then free']], '#1d120a')}`,
};
for (const [id, draw] of Object.entries(first)) if ($('#' + id)) $('#' + id).innerHTML = draw();
$('#g-turn').innerHTML = `${soil}<g transform="translate(150 0)"><path d="M-8 58h16V318L0 344l-8-26z" fill="var(--rope)"/><path d="${flight}" fill="var(--rope)"/>
  <path d="M-46 58h92v10h-92z" fill="#d8b27a"/>${bottle(-34)}${bottle(8)}</g>${pull(200, 82, 378)}
  <g font-size="20"><text x="215" y="40">press as the rover can</text><text x="402" y="89">then pull, scale</text><text x="215" y="230">10 cm screw</text></g>`;

// the scoop: it lies on the ground, is dragged to the left and goes down as it goes
const share = (x, y, a, o) => `<path d="M0 0L36-54L142-114L168-80Z" transform="translate(${x} ${y}) rotate(${a})" fill="var(--rope)" opacity="${o}"/>`;
$('#g-plough').innerHTML = `${soil}<path d="M520 88Q400 120 250 330" fill="none" stroke="#d3bfa6" stroke-width="2.500" stroke-dasharray="7 8"/>${share(508, 86, 27, .3)}${share(392, 176, 14, .55)}
  <path d="M345 246L262 92L120 84" fill="none" stroke="#d3bfa6" stroke-width="10" stroke-linejoin="round"/>${share(250, 330, 0, 1)}
  <path d="M120 84H34" stroke="var(--rope)" stroke-width="4"/><path d="M38 76l-16 8 16 8z" fill="var(--rope)"/>
  <g font-size="20"><text x="${slim ? 400 : 452}" y="282">digs itself in</text><text x="${slim ? 400 : 452}" y="${slim ? 320 : 308}">while it is dragged</text></g>`;


// How late is too late? A wheel spins on the spot in dry sand. Depths in mm and turns come out of the report point_of_no_return, seconds out of WEBCAM_ALONE.md.
// Written by  python3 site/src/check_physics.py --write.  z: for sum 1 and sum 2, for each n: lowest, best, highest. late: turns until it cannot back out
// DIG-BEGIN
const DIG = {n:[0,0.05,0.1,0.15,0.25,0.35,0.5,0.75,1,1.5,2,3,4,5],r:50.0,v:0.2,smooth:{z:[[[4.8,7.3,10.6],[5.6,8.1,11.4],[6.1,8.9,12.4],[6.5,9.4,13.1],[6.8,9.9,14.0],[7.1,10.3,14.5],[7.2,10.6,15.0],[7.4,10.9,15.4],[7.5,11.0,15.7],[7.6,11.2,16.0],[7.7,11.3,16.1],[7.7,11.4,16.3],[7.8,11.5,16.4],[7.8,11.5,16.4]],[[4.8,7.3,10.6],[4.9,7.5,11.1],[5.0,7.7,11.5],[5.1,7.9,12.0],[5.3,8.4,12.8],[5.5,8.8,13.6],[5.8,9.3,14.7],[6.2,10.2,16.4],[6.7,11.0,17.9],[7.4,12.5,20.6],[8.1,13.9,23.1],[9.4,16.2,27.4],[10.5,18.3,31.2],[11.5,20.3,34.6]]],late:[[0.01,0.01,0.01],[0.1,1.02,4.21]]},ribbed:{z:[[[4.8,7.3,10.6],[7.8,10.9,15.1],[9.7,13.6,18.5],[11.0,15.5,21.2],[12.8,18.1,25.1],[14.0,20.0,27.8],[15.2,21.8,30.7],[16.4,23.8,33.7],[17.1,25.0,35.7],[17.9,26.4,38.0],[18.4,27.2,39.3],[18.9,28.1,40.8],[19.2,28.6,41.6],[19.4,28.9,42.1]],[[4.8,7.3,10.6],[5.5,8.9,13.4],[6.1,10.2,15.8],[6.7,11.4,17.8],[7.6,13.5,21.3],[8.5,15.4,24.3],[9.7,17.8,28.3],[11.5,21.4,34.2],[13.1,24.5,39.5],[15.8,30.1,49.0],[18.3,35.0,52.5],[22.5,43.7,52.5],[26.3,51.9,52.5],[29.7,52.5,52.5]]],late:[[0.0,0.0,0.0],[0.02,0.14,0.63]]},cam:{fast:{runs:71,before:59,two:0,warn:0.2,stuck:3.2},mid:{runs:72,before:71,two:2,warn:0.9,stuck:2.9},slow:{runs:66,before:66,two:58,warn:2.6,stuck:2.4}}};
// DIG-END
{
  const slider = $('#l-turn'), spin = $('#l-spin'), figs = $$('.spin figure'), when = $('.when'), of = n => $$(`input[name=${n}]`).find(i => i.checked).value;
  const PER = DIG.v / (2 * Math.PI * DIG.r / 1000), A = +slider.min, Z = +slider.max, pc = n => ((Math.max(A, Math.min(Z, n)) - A) / (Z - A) * 100).toFixed(2) + '%';   // PER: turns in a second
  const f1 = n => n.toFixed(1), few = n => n < .95 ? n.toFixed(2) : f1(n), turns = n => `${f1(n)} ${f1(n) === '1.0' ? 'turn' : 'turns'}`, sec = n => n < .05 ? 'just as the rover stops' : `${f1(n)} s before the rover stops`;
  const depth = (t, n) => { let i = 1; while (i < DIG.n.length - 1 && DIG.n[i] < n) i++; const k = Math.max(0, (n - DIG.n[i - 1]) / (DIG.n[i] - DIG.n[i - 1])); return t[i - 1].map((a, j) => a + (t[i][j] - a) * k); };
  const fate = (n, [lo, best, hi]) => n < 0 ? ['y', 'In time: the rover still creeps'] : n === 0 ? ['o', 'It has just stopped'] : n <= lo ? ['y', 'It can still back out'] : n <= best ? ['o', 'Perhaps it can still back out'] : n <= hi ? ['o', 'Probably too late'] : ['n', 'Too late'];
  const R = DIG.r, ribs = Array.from({ length: 15 }, (_, i) => `<path transform="rotate(${i * 24})" d="M-1.500 ${-R}h3v9h-3z"/>`).join('');
  for (const f of figs) $('svg', f).innerHTML = `<path d="M-110 0H110V66H-110Z" fill="var(--drift)"/><g class="w"><path d="M-5-125H5V0H-5Z" fill="var(--machine)"/><g class="t"></g></g><path d="M-110 0H110V66H-110Z" fill="var(--drift)" fill-opacity=".45"/><rect class="r" x="-110" width="220" fill="var(--rope)" fill-opacity=".5"/><path class="b" d="M-110 0H110" stroke="#1d140e" stroke-width="1.600"/>`;
  const show = () => {
    const n = +slider.value, kind = of('l-wheel'), d = DIG[kind];
    figs.forEach((f, i) => {
      const [lo, best, hi] = depth(d.z[i], Math.max(0, n)), [v, words] = fate(n, d.late[i]), c = $('.can', f);
      $('.w', f).setAttribute('transform', `translate(0 ${(best - R).toFixed(1)})`); $('.t', f).setAttribute('transform', `rotate(${(n * 360).toFixed(0)})`);
      $('.r', f).setAttribute('y', lo); $('.r', f).setAttribute('height', Math.max(.5, hi - lo)); $('.b', f).setAttribute('transform', `translate(0 ${best})`);
      $('.deep', f).textContent = `${Math.round(best)} mm deep (${Math.round(lo)} to ${Math.round(hi)})`; c.textContent = words; c.dataset.v = v;
    });
    const text = n < 0 ? `${turns(-n)} before the rover stops` : n === 0 ? 'the rover stops here' : `${turns(n)} on the spot, ${f1(n / PER)} s`;
    $('output[for=l-turn]').textContent = text; slider.setAttribute('aria-valuetext', text); when.style.setProperty('--at', pc(n));
  };
  const plan = () => {
    const kind = of('l-wheel'), d = DIG[kind], c = DIG.cam[of('l-grow')], warn = -c.warn * PER, off = warn + PER, [, two] = d.late;
    for (const f of figs) $('.t', f).innerHTML = `<circle r="${kind === 'ribbed' ? R - 7 : R}" fill="var(--tyre)"/>${kind === 'ribbed' ? `<g fill="var(--tyre)">${ribs}</g>` : ''}<circle r="31" fill="var(--machine)"/><path d="M0-29V29M-25-14L25 14M-25 14L25-14" stroke="var(--tyre)" stroke-width="5"/><circle r="7" fill="var(--tyre)"/>`;
    const lane = (words, inner) => `<p>${words}</p><div class="lane2">${inner}</div>`, bar = (cls, a, b) => `<i class="${cls}" style="left:${pc(a)};width:calc(${pc(b)} - ${pc(a)})"></i>`, tick = (cls, a) => `<i class="${cls}" style="left:${pc(a)}"></i>`;
    when.innerHTML = lane(`<b>The webcam warns</b> ${sec(c.warn)}. Bar: one second for a person to react, a guess. Second mark: it says STUCK, ${f1(c.stuck)} s after the stop.`, bar('hand', warn, off) + tick('mark', warn) + tick('mark late2', c.stuck * PER))
      + lane(`<b>Too late by sum 1:</b> as good as at once.`, tick('mark no', Math.max(0, d.late[0][1])))
      + lane(`<b>Too late by sum 2:</b> after about ${few(two[1])} turns, anything from ${few(two[0])} to ${few(two[2])}.`, bar('span', two[0], two[2]) + tick('mark no', two[1]))
      + `<div class="lane2 axis" aria-hidden="true">${[-2, 0, 1, 2, 3, 4, 5].map(k => `<span style="left:${pc(k)}">${k === 0 ? 'stops' : k === -2 ? '-2 turns' : k}</span>`).join('')}</div>`;
    const how = `In ${c.before} of ${c.runs} made-up runs the webcam warned before the stop, in ${c.two || 'none'} at least 2 seconds before.`;
    $('#l-say').textContent = off <= 0 ? `If a person stops the wheels one second after the warning, the rover has not even come to a stop. That should be in time: both sums only begin when it stops. ${how}`
      : `If a person stops the wheels one second after the warning, they have made ${few(off)} turns on the spot. By sum 1 that is too late. By sum 2 it is ${off <= two[0] ? 'in time' : off <= two[1] ? 'perhaps still in time' : off <= two[2] ? 'probably too late' : 'too late as well'}. ${how}`;
    show();
  };
  let run = 0;
  const halt = () => { cancelAnimationFrame(run); run = 0; spin.textContent = 'Spin it at real speed'; };
  $('#late').addEventListener('input', e => { if (e.target === slider) { if (run) halt(); show(); } else plan(); });
  spin.hidden = calm;
  spin.addEventListener('click', () => {
    if (run) return halt();
    let last = 0, n = A; spin.textContent = 'Stop';
    const step = now => { n += last ? Math.min(.1, (now - last) / 1000) * PER : 0; last = now; slider.value = n; show(); dispatchEvent(new Event('refill')); if (n < Z) run = requestAnimationFrame(step); else halt(); };
    run = requestAnimationFrame(step);
  });
  plan();
}
});
grappstar.def('js/physics.js', (__out, __use, __load, fetch) => { 'use strict';
// The project's own throw model, carried over line by line from base/physics (launcher.py, flight.py, payout.py)
// with the launcher's present numbers (base/physics/d51.py). Checked against the Python version: site/src/check_physics.py.
// Everything here is a calculation. No spring has been weighed and nothing has been fired yet.

const G = 9.81, RHO = 1.20, PI = Math.PI;

const MODEL = {
  dart: { mass: 0.2547, cda: 0.0026 },
  line: { d: 0.001, lam: 0.0006, cdn: 1.2, cfa: 0.010 },
  spring: { k: 114, f0: 4.0, mass: 0.05300129601155581, preload: 0.0238 },
  stroke: 0.2409, sled: 0.1521, mu: 0.30,
  pushW: 0.085, springW: 0.074, third: 0.065, single: 0.047, shoe: [0.252, 0.209],
  pivotH: 0.315, releaseU: 0.149, dartW: 0.085, guideU: -0.2, guideW: 0.085,
  drum: { i: 1.763683959572249e-05, m: 0.0408, core: 0.020, width: 0.010, pitch2: 1.15e-6, rim: 0.0315, stored: 9 },
  gain: 1.1226851851851851, hub: 0.0007506489375000001, muPad: 0.60, rFull: 0.027,
};

const lineRadius = left => {
  const d = MODEL.drum;
  return Math.sqrt(d.core ** 2 + Math.max(left, 0) * d.pitch2 / (PI * d.width));
};
const drumInertia = left => {
  const d = MODEL.drum, r = lineRadius(left);
  return d.i + 0.5 * MODEL.line.lam * left * (d.core ** 2 + r ** 2);
};
const fingerDrag = pad => MODEL.muPad * pad * MODEL.drum.rim / MODEL.rFull;

// what the line does to the dart while the springs push: a steady drag and the drum that has to spin up
function strokeLoad(pad) {
  const full = MODEL.drum.stored;
  return {
    force: (fingerDrag(pad) + 2 * MODEL.hub / MODEL.rFull) * MODEL.gain,
    mass: drumInertia(full) / lineRadius(full) ** 2 * MODEL.gain,
  };
}

// one shot from full draw: every spring is cut into 16 masses with stiff bits between, the sled and the dart ride on the rail
function launch({ springs = 3, pitch = 34, pad = 0.5, n = 16, dt = 1e-5 } = {}) {
  const M = MODEL, sp = M.spring, S = M.stroke, th = pitch * PI / 180;
  const e0 = sp.preload, eFull = e0 + S, load = strokeLoad(pad);
  const force = x => (x > 0 ? sp.f0 + sp.k * x : 0), energy = x => sp.f0 * x + 0.5 * sp.k * x * x;
  const resist = m => m * G * (Math.sin(th) + M.mu * Math.cos(th));
  const springW = M.springW - (springs === 1 ? M.single : springs % 2 ? M.third / springs : 0), dw = Math.abs(M.pushW - springW);
  const tilt = (F, x) => {                                  // the springs pull under the dart: the sled presses harder on its rail
    const L = Math.max(0.03, M.shoe[0] + (M.shoe[1] - M.shoe[0]) * Math.min(Math.max(x / S, 0), 1));
    return M.mu * 2 * F * dw / L;
  };
  const mNode = sp.mass / n, kEl = sp.k * n, extFull = eFull / n, kSolid = 200 * kEl, cEl = 0.04 * Math.sqrt(kEl * mNode);
  const u = new Float64Array(n + 1), w = new Float64Array(n + 1), fs = new Float64Array(n + 1);
  const kCord = 3e5, fFull = force(eFull), md = M.dart.mass, mc = M.sled;
  let x = 0, v = 0, t = 0, aPeak = 0;
  const trace = [];
  while (x < S && t < 1) {
    for (let i = 1; i <= n; i++) {
      const ext = extFull - (u[i] - u[i - 1]);
      fs[i] = (ext > 0 ? sp.f0 + kEl * ext : kSolid * ext) + cEl * (w[i - 1] - w[i]);
    }
    const cord = Math.max(0, fFull + kCord * (u[n] - x));
    for (let i = 1; i <= n; i++) {
      let f = fs[i] - (i < n ? fs[i + 1] : 0);
      if (i === n) f -= cord;
      w[i] += f / (i === n ? mNode / 2 : mNode) * dt;
      u[i] += w[i] * dt;
    }
    const F = springs * cord;
    const a = (F - resist(mc) - resist(md) - load.force - tilt(F, x)) / (mc + md + load.mass);
    if (a > aPeak) aPeak = a;
    v += a * dt; x += v * dt;
    if (v < 0 && t > 1e-3) return { stalled: true, v: 0 };
    if (Math.round(t / dt) % 200 === 0) trace.push([t, x, v]);
    t += dt;
  }
  return { v, tStroke: t, energy: springs * (energy(eFull) - energy(e0)), aPeakG: aPeak / G, springLoad: springs * fFull, trace };
}

// the flight: the dart is a point with air drag, the line a chain of small weights that the free drum lets out
function fly({ v, pitch = 34, pad = 0.5, record = true } = {}) {
  const M = MODEL, L = M.line, th = pitch * PI / 180, c = Math.cos(th), s = Math.sin(th);
  const seg = 0.60, ea = 3000, brake = fingerDrag(pad), mb = L.lam * seg;
  const ex = M.guideU * c - M.guideW * s, ez = M.pivotH + M.guideU * s + M.guideW * c;
  const mx = M.releaseU * c - M.dartW * s, mz = M.pivotH + M.releaseU * s + M.dartW * c;
  let X = [mx], Z = [mz], VX = [v * c], VZ = [v * s];                       // the last one is the dart
  const d0 = Math.hypot(mx - ex, mz - ez), ux0 = (mx - ex) / d0, uz0 = (mz - ez) / d0;
  let payRate = Math.max(0, VX[0] * ux0 + VZ[0] * uz0), l0 = d0, paid = d0, omega = payRate / lineRadius(M.drum.stored - d0);
  const brakeTorque = brake * lineRadius(M.drum.stored), hub = 2 * M.hub;
  const dt = Math.min(2e-4, 0.35 * Math.sqrt(mb / (ea / seg)));
  let t = 0, apex = mz, landed = false, next = 0;
  const path = [];
  const snap = () => path.push({ t, x: X[X.length - 1], z: Z[Z.length - 1], line: [[ex, ez], ...X.map((q, i) => [q, Z[i]])] });
  while (t < 6) {
    if (record && t >= next) { snap(); next += 0.02; }
    const n = X.length, FX = new Array(n).fill(0), FZ = new Array(n).fill(0);
    let T0 = 0, px = ex, pz = ez, pvx = 0, pvz = 0, ux = 0, uz = 0, u0x = 0, u0z = 0;
    for (let i = 0; i < n; i++) {
      const dx = X[i] - px, dz = Z[i] - pz, len = Math.max(Math.hypot(dx, dz), 1e-6);
      ux = dx / len; uz = dz / len;
      if (i === 0) { u0x = ux; u0z = uz; pvx = payRate * ux; pvz = payRate * uz; }
      const rest = i === 0 ? Math.max(l0, 1e-4) : seg, k = ea / rest;
      let T = k * (len - rest);
      if (T > 0) T += Math.sqrt(k * mb) * ((VX[i] - pvx) * ux + (VZ[i] - pvz) * uz); else T = 0;
      if (T < 0) T = 0;
      if (i === 0) T0 = T;
      FX[i] -= T * ux; FZ[i] -= T * uz;
      if (i > 0) { FX[i - 1] += T * ux; FZ[i - 1] += T * uz; }
      const vmx = 0.5 * (VX[i] + pvx), vmz = 0.5 * (VZ[i] + pvz), vt = vmx * ux + vmz * uz;
      const vnx = vmx - vt * ux, vnz = vmz - vt * uz, vn = Math.hypot(vnx, vnz), q = -0.5 * RHO * L.d * len;
      const fx = q * (L.cdn * vn * vnx + PI * L.cfa * Math.abs(vt) * vt * ux), fz = q * (L.cdn * vn * vnz + PI * L.cfa * Math.abs(vt) * vt * uz);
      FX[i] += 0.5 * fx; FZ[i] += 0.5 * fz;
      if (i > 0) { FX[i - 1] += 0.5 * fx; FZ[i - 1] += 0.5 * fz; }
      px = X[i]; pz = Z[i]; pvx = VX[i]; pvz = VZ[i];
    }
    const j = n - 1, sp = Math.hypot(VX[j], VZ[j]);
    for (let i = 0; i < n; i++) FZ[i] -= (i === j ? M.dart.mass + 0.5 * mb : mb) * G;
    FX[j] -= 0.5 * RHO * M.dart.cda * sp * VX[j]; FZ[j] -= 0.5 * RHO * M.dart.cda * sp * VZ[j];
    for (let i = 0; i < n; i++) {
      const m = i === j ? M.dart.mass + 0.5 * mb : mb;
      VX[i] += FX[i] / m * dt; VZ[i] += FZ[i] / m * dt;
      X[i] += VX[i] * dt; Z[i] += VZ[i] * dt;
      if (i < j && Z[i] < 0) { Z[i] = 0; VX[i] = 0; VZ[i] = 0; }
    }
    // the drum
    let dl = 0;
    if (paid < M.drum.stored) {
      const left = M.drum.stored - paid, r = lineRadius(left), drive = T0 / M.gain * r, res = brakeTorque + hub;
      if (omega > 0 || drive > res) { omega = Math.max(0, omega + (drive - res) / drumInertia(left) * dt); dl = omega * r * dt; }
    } else omega = 0;
    paid += dl; l0 += dl; payRate = dl / dt;
    if (l0 > 2 * seg) {                                                       // a new bit of line leaves the drum
      const f = (l0 - seg) / l0, vx = payRate * u0x, vz = payRate * u0z;
      const nx = ex + (X[0] - ex) * f, nz = ez + (Z[0] - ez) * f, nvx = vx + f * (VX[0] - vx), nvz = vz + f * (VZ[0] - vz);
      X.unshift(nx); Z.unshift(nz); VX.unshift(nvx); VZ.unshift(nvz); l0 -= seg;
    }
    const k = X.length - 1;
    if (Z[k] > apex) apex = Z[k];
    t += dt;
    if (Z[k] <= 0) { landed = true; break; }
  }
  if (record) snap();
  const k = X.length - 1;
  return { landed, range: X[k], time: t, apex, vEnd: Math.hypot(VX[k], VZ[k]), path };
}

function shoot(o = {}) {
  const a = launch(o), f = fly({ ...o, v: a.v });
  return { ...a, ...f };
}

// pull on the line that moves a rover up a slope: weight along the slope, plus rolling drag, less what the wheels still do.
// wheelsAlone = the steepest slope in degrees that the wheels manage without help, or null for wheels that do nothing.
function pullNeeded({ mass, slope, wheelsAlone = null, drag = 0.2, g = G }) {
  const a = slope * PI / 180;
  const net = wheelsAlone === null ? drag : -Math.tan(wheelsAlone * PI / 180);
  return Math.max(0, mass * g * (Math.sin(a) + net * Math.cos(a)));
}
function heaviest({ pull, slope, wheelsAlone = null, drag = 0.2, g = G }) {
  const one = pullNeeded({ mass: 1, slope, wheelsAlone, drag, g });
  return one > 1e-9 ? pull / one : Infinity;
}

// The rope leaves the launcher 55 cm above the ground, so it also pulls the rover over its front wheels. This is the pull
// that lifts the rear wheels, straight ahead, nose uphill, dart 4 m away. Level plate 15 cm high, launcher in the middle
// (docs/rover/ROVER_FIT.md). 0 = it falls over backward by itself. Lengths in metres from the front wheels' ground point. mass = rover and launcher together.
function tipsAt({ mass, slope = 0, base = 0.3, g = G }) {
  const mid = -base / 2, M = 6.0, sl = Math.tan(slope * PI / 180), gl = Math.hypot(sl, 1), rope = [mid + 0.29838, 0.55328], far = Math.hypot(4, 0.02 - rope[1]);
  const pull = [4 / far, (0.02 - rope[1]) / far], turn = (x, z, fx, fz) => x * fz - z * fx;
  const weigh = edge => turn(mid - edge, 0.10, -sl / gl, -1 / gl) * Math.max(0, mass - M) + turn(mid + 0.01376 - edge, 0.28364, -sl / gl, -1 / gl) * M;
  const own = weigh(0);
  if (weigh(-base) >= 0) return 0;                          // so steep that it falls over backward by itself
  return Math.max(0, -own * g / turn(rope[0], rope[1], pull[0], pull[1]));
}

// holding force of the present dart in N: best guess and likely range, from the project's soil sums of 23 December 2026
// (a wedge of soil in front of two leaning drills, 200 random soils for each kind). None of them is measured.
const SOILS = {
  loam: { name: 'Settled, moist garden soil', short: 'settled garden soil', lo: 20, hold: 38, hi: 60 },
  bed:  { name: 'Freshly dug garden bed', short: 'a freshly dug bed', lo: 10, hold: 17, hi: 28 },
  damp: { name: 'Damp sand', short: 'damp sand', lo: 8, hold: 14, hi: 25 },
  sand: { name: 'Dry sand', short: 'dry sand', lo: 3, hold: 6, hi: 14 },
  hard: { name: 'Hard dry ground, gravel', short: 'hard dry ground', lo: 0, hold: 0, hi: 0 },
};
// how hard the launcher's program pulls: 40 N, and less near the launcher, because the steep rope would push the sled off its
// stop. Fewer springs hold the sled less. The same formula as towCapN() in firmware/base (three springs 41 N with the dart
// 2 m away, two 27 N, one 14 N). It works the pull out from the motor's current; a short, stiff rope can overshoot by 10 to 18 N.
const PULL_STOP = 40;
function programPull({ springs, dist, rail = 34 }) {
  const held = 12.06 * springs / 2, push = 1.091 - Math.cos(rail * PI / 180 + Math.atan(0.566 / Math.max(dist, 0.01)));
  return Math.min(PULL_STOP, held / push);
}

// Do the drills get into the ground at all? Two teams worked it out separately and do not agree. Nothing here is measured.
// PUSH: what one drill has along its own length, in N, for a pull on the rope of 0, 1 and 3 N (second sum; the first says 0.2 and 1.6).
// need: the push one drill needs for its first 2 cm in 90 seconds, in N, 8 of 10 soils. share: in how many of 100 such soils it gets past 2 cm, at a rope pull of `at` N.
// Both sums are read from docs/next_version/drill_bite/turning/expect.json (corrected on 24 December: how much turning helps was measured by others).
// A pull that drags the dart away counts as let go. That is why a harder pull does not help more.
// Hard, dry ground counts as a no: in firm lawn both sums already say "mostly not" at every pull.
const PUSH = { at: [0, 1, 3], lo: [.17, .3, 1.3], hi: [.25, .7, 1.8] };
const AT = [0, 1, 2, 3];
const BITE = {
  loam: { one: { need: [0.8, 7.1], share: [3, 15, 6, 3] }, two: { need: [0.1, 3.1], share: [16, 26, 25, 16] } },
  bed:  { one: { need: [0.3, 2.9], share: [15, 40, 16, 15] }, two: { need: [0, 1], share: [46, 81, 61, 46] } },
  damp: { one: { need: [0, 0], share: [100, 100, 100, 100] }, two: { need: [0, 0.7], share: [71, 94, 71, 71] } },
  sand: { one: { need: [0, 0.2], share: [97, 100, 97, 97] }, two: { need: [0, 0.2], share: [99, 100, 99, 99] } },
};
const along = (x, xs, ys) => { let i = 1; while (i < xs.length - 1 && x > xs[i]) i++; const t = Math.max(0, Math.min(1, (x - xs[i - 1]) / (xs[i] - xs[i - 1]))); return ys[i - 1] + (ys[i] - ys[i - 1]) * t; };
const YES = 50, NO = 20;                              // both sums at least YES: it probably gets in. Both at most NO: it probably stays out. Our choice.
function bite({ soil, pull }) {
  const push = [along(pull, PUSH.at, PUSH.lo), along(pull, PUSH.at, PUSH.hi)], b = BITE[soil];
  if (!b) return { push, end: 'out' };
  const one = along(pull, AT, b.one.share), two = along(pull, AT, b.two.share);
  return { push, one: { need: b.one.need, share: one }, two: { need: b.two.need, share: two }, end: Math.min(one, two) >= YES ? 'in' : Math.max(one, two) <= NO ? 'out' : 'open' };
}

// ---------- "Would any of this help my robot?"  The numbers in HELP are written by  python3 site/src/check_physics.py --write
// out of the reports and their programs. Do not type into the line: the check stops when it differs from the reports.
// HELP-BEGIN
const HELP = {rover:{m:[2,3,5,10],base:[0.2,0.24,0.3,0.4],wheel:[0.1,0.11,0.12,0.15]},turning:[0.0,0.3,0.8],locked:{m:[2,5,10,30],r:[[0.9,1.6,3.0],[0.8,1.3,2.3],[0.8,1.2,2.1],[0.8,1.0,1.8]]},firmRoll:[0.05,0.1,0.2],firmLocked:[0.3,0.5,0.8],uphill:{deg:15,f:0.65},reserve:1.5,scoop:[30.0,55.0,90.0],thrown:[0,30,55],light:{mass:0.87,line:12,winch:30,deck:40.0,way:[0.76,1.6],wayNeeded:0.5},set:{mass:0.45,winch:21},wiper:{mass:1.7,winch:50.0},screw:{loam:{m:[2,3,5],low:[0.0,0.0,3.0],best:[1.0,3.0,11.0],high:[7.0,19.0,49.0]},bed:{m:[2,3,5],low:[1.0,2.0,8.0],best:[5.0,13.0,25.0],high:[32.0,49.0,49.0]},damp:{m:[2,3,5],low:[19.0,19.0,20.0],best:[54.0,54.0,54.0],high:[54.0,54.0,54.0]}},lawnTurn:0.16,lift:30.0,slip:[0.04,0.1,0.2],drive:0.25,cases:{all:25,early:[6,5],scoop:[0,0],second:[2,13]},stuck:{hard:9,mud:5,loose:3,snow:3,water:2,sea:1,wood:1,unknown:1},today:{mass:6.6,line:55.0},second:[5,10,17],pass:25.0};
// HELP-END

const interp = (x, xs, ys) => { if (x <= xs[0]) return ys[0]; for (let i = 1; i < xs.length; i++) if (x <= xs[i]) return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1]); return ys[ys.length - 1]; };
const LOOSE = ['sand', 'damp', 'bed'], sin = deg => Math.sin(deg * PI / 180);
/* the wheel share: pull that moves the stuck robot on the level / everything that moves. Low, our guess, high. Loose ground, sunk to the axles: SYSTEM_SUM (dry sand;
   nobody has the others). Firm ground: the row for wet grass in which_ground. */
function shareOf({ ground, locked, total }) {
  if (!LOOSE.includes(ground)) return locked ? HELP.firmLocked : HELP.firmRoll;
  return locked ? [0, 1, 2].map(i => interp(Math.log(Math.max(total, 2)), HELP.locked.m.map(Math.log), HELP.locked.r.map(r => r[i]))) : HELP.turning;
}
/* the largest wheel share that anchor, winch and tipping still allow. The same sum as lim() and before() in docs/next_version/system_sum/limits.py.
   up: 1 = it is pulled up the slope, -1 = the way back is downhill. No chances: nobody knows them */
function limitOf({ mass, extra, slope, hold, line = 0, winch, up = 1, reserve = HELP.reserve }) {
  const M = (mass + extra) * G, less = up > 0 ? 1 + (HELP.uphill.f - 1) * slope / HELP.uphill.deg : 1;
  const high = Math.max(line / 100 - interp(mass, HELP.rover.m, HELP.rover.wheel) / 2, .001), tips = line ? M * Math.cos(slope * PI / 180) * interp(mass, HELP.rover.m, HELP.rover.base) / 2 / high : Infinity;
  const all = { hold: hold * less / reserve, winch, tips: tips / reserve }, by = Object.keys(all).reduce((a, b) => all[b] < all[a] ? b : a);
  return { share: all[by] / M - up * sin(slope), by, most: all[by], tips };
}
/* yes: the pull stays under the limit with half as much again in reserve. open: only without any reserve. share: measured by the user, or our guess */
const weigh = o => {
  const total = o.mass + o.extra, up = o.up ?? 1, range = o.share === null ? shareOf({ ...o, total }) : [o.share, o.share, o.share], less = up > 0 ? 1 + (HELP.uphill.f - 1) * o.slope / HELP.uphill.deg : 1;
  const pull = r => Math.max(0, total * G * (r + up * sin(o.slope))), at = (h, reserve) => limitOf({ ...o, up, hold: h, reserve }), L = at(o.hold[1]), bare = at(o.hold[1], 1);
  const ok = range[1] <= L.share, span = r => Array.from({ length: 21 }, (_, i) => r[0] + (r[2] - r[0]) * i / 20);
  return { total, range, need: range.map(pull), hold: o.hold.map(h => h * less), limit: L.share, by: L.by, most: L.most, tips: L.tips, verdict: ok ? 'yes' : range[1] <= bare.share ? 'open' : 'no',
    turns: { need: span(range).filter(r => (r <= L.share) !== ok).length, hold: span(o.hold).filter(h => (range[1] <= at(h).share) !== ok).length } };
};
/* today's launcher on ground where its drills could hold: never more than "open", because of the first 2 cm */
const today = o => {
  const s = SOILS[o.ground]; if (!s || !s.hold || o.ground === 'sand') return null;
  const r = weigh({ ...o, extra: HELP.today.mass, hold: [s.lo, s.hold, s.hi], line: HELP.today.line, winch: PULL_STOP });
  return { ...r, verdict: r.verdict === 'yes' ? 'open' : 'no' };
};
/* set before the crossing, the way back is downhill. The patch ahead is loose sand; ground = what lies behind the robot, where the anchor sits */
const setFirst = o => {
  const q = { ...o, ground: 'sand', up: -1 }, sandy = o.ground === 'sand', at = HELP.screw[o.ground];
  if (!sandy && !at) return null;
  const small = { extra: HELP.set.mass, winch: HELP.set.winch };
  if (!sandy) {                                             // only the hand test can say what it holds, so a screw is never more than "open". The limit then counts with the pass mark of that test
    const hold = [at.low, at.best, at.high].map(h => interp(o.mass, at.m, h)), r = weigh({ ...q, ...small, hold });          // at the depth to which a robot of this weight can press it
    return r.verdict === 'no' ? r : { ...weigh({ ...q, ...small, hold: [hold[0], HELP.pass, hold[2]] }), hold, verdict: 'open' };
  }
  const r = weigh({ ...q, ...small, hold: HELP.scoop });
  return r.verdict === 'yes' ? r : { ...weigh({ ...q, extra: HELP.wiper.mass, winch: HELP.wiper.winch, hold: HELP.scoop }), big: true };
};
/* the whole question. stuck: it sits in `ground` now. not stuck: `ground` is behind it and loose sand ahead. share: null = our guess */
function advise({ share = null, ...rest }) {
  const o = { ...rest, share }, old = o.stuck ? today(o) : null, set = o.stuck ? null : setFirst(o);
  const thrown = o.stuck && o.ground === 'sand' ? weigh({ ...o, extra: HELP.light.mass, hold: HELP.thrown, line: HELP.light.line, winch: HELP.light.winch }) : null;
  const way = set ? (o.ground === 'sand' ? 'lay' : 'screw') : thrown ? 'throw' : old ? 'today' : 'none', r = set || thrown || old;
  if (r && r.verdict !== 'no') return { way, ...r };
  const free = o.locked ? advise({ ...o, locked: false, share: null }) : null, ground = o.stuck ? o.ground : 'sand', range = share === null ? shareOf({ ...o, ground, total: o.mass }) : [share, share, share];
  return { way: 'none', tried: r ? way : '', ...(r || { range, need: range.map(d => Math.max(0, o.mass * G * (d + (o.stuck ? 1 : -1) * sin(o.slope)))), hold: null }), verdict: 'no', free };
}
Object.assign(__out, { MODEL, fingerDrag, launch, fly, shoot, pullNeeded, heaviest, tipsAt, SOILS, PULL_STOP, programPull, PUSH, AT, BITE, YES, NO, bite, HELP, shareOf, limitOf, advise });
});
grappstar.def('js/proof-page.js', (__out, __use, __load, fetch) => { 'use strict';
// The old darts, all to the same scale, drills down as if at work.
const DART = __use('js/shapes-dart.js').default;
const { $ } = __use('js/site.js');
const { holds } = __use('js/holds.js');

holds($('#holds'), { rival: true });

const story = {
  v29: ['Version 29, November', 'A kick leg planted a third drill ahead of the nose. The dart could not lie on its belly by itself, and the drills had to sweep sideways through the soil. No small motor can do that.'],
  v32: ['Version 32', 'The motors moved into thick, hollow drills. So thick that they might never have unscrewed again.'],
  v33: ['Version 33', 'Slim, pointed drills. Still no way to stand up after a landing on the back.'],
  v34: ['Version 34', 'The long leg arrived, and one motor fell away. But the tips pointed forward, so the pull folded the arms shut: about 0.9 N m against a motor that gives 0.21.'],
  v35: ['Version 35', 'The arms turned round, tips back like a tent peg. The most important step of all. The shell of two halves still carried the load.'],
  v36: ['Version 36, December', 'One frame for all forces, longer stops. The first one printed at full size. It showed nine things that felt wrong in the hand.'],
  v37: ['Version 37, now', 'All nine answered. The rope runs round a post, five screws hold everything. The plastic test build is on the printer.'],
};
$('#old').insertAdjacentHTML('afterbegin', Object.entries(story).map(([k, [h, t]]) => {
  const v = DART.hist[k];
  return `<figure><svg viewBox="-92 -44 292 144" class="draw" role="img" aria-label="${h}, side view"><path d="M-92 21.5H200V100H-92Z" fill="var(--loam)"/><g fill="#1d1713"><path d="${v.body}"/></g><path d="${v.leg}" fill="#8a7a69"/><path d="${v.drills}" fill="var(--mark)"/><path d="${v.arms}" fill="#5d4a3c"/></svg><figcaption><h3>${h}</h3><p>${t}</p></figcaption></figure>`;
}).join(''));
// the window would stay with the two launchers that were there first: back to the oldest dart
requestAnimationFrame(() => $('#old').scrollTo({ left: 0, behavior: 'instant' }));
});
grappstar.def('js/rover.js', (__out, __use, __load, fetch) => { 'use strict';
// A plain test rover with the launcher on its back, side view, true to size: millimetres, 0 0 is on the ground under the main shaft.
// The launcher's outlines are the real ones, the rover is a stand-in.
const L = __use('js/shapes-launcher.js').default;


function wheels(turn = 0, cls = '') {
  const w = x => `<g transform="translate(${x} -72)"><circle r="72"/><circle r="50" fill="var(--tyre)"/><g transform="rotate(${turn})" stroke="currentColor" stroke-width="9">${[0, 60, 120].map(a => `<path transform="rotate(${a})" d="M-50 0H50"/>`).join('')}</g><circle r="15"/></g>`;
  return `<g class="${cls}" fill="currentColor">${w(-268)}${w(-88)}${w(92)}</g>`;
}

function launcherSVG({ gears = true, dart = false, tone = 'currentColor' } = {}) {
  const q = (k, o = 1) => `<path d="${L[k]}" fill="${tone}" fill-opacity="${o}" fill-rule="evenodd"/>`;
  return `<g transform="translate(0 -315)">${q('deck')}${q('computer')}${q('box')}${q('motorplate')}${q('side')}${q('rail')}${q('stand')}${q('wframe')}${q('sled')}${q('yoke')}`
    + (gears ? ['main', 'big_full', 'i1', 'i2', 'i3', 'drum'].map(k => { const c = L.c[k] || L.c.big; return `<path transform="translate(${c[0].toFixed(1)} ${c[1].toFixed(1)})" d="${L[k]}" fill="${tone}" fill-rule="evenodd"/>`; }).join('') : '')
    + (dart ? q('dart') : '') + '</g>';
}

function rover(o = {}) {
  return `<g fill="currentColor"><path d="M-352-150l24-34h470l46 26v30H-352z" fill-opacity=".92"/><path d="M-268-132L-88-92 92-132" fill="none" stroke="currentColor" stroke-width="15"/>${wheels(o.turn, o.cls)}</g>`;
}

const machine = (o = {}) => rover(o) + launcherSVG(o);
Object.assign(__out, { wheels, launcherSVG, rover, machine });
});
grappstar.def('js/shapes-dart.js', (__out, __use, __load, fetch) => { 'use strict';
// Outlines of the dart, side view, in millimetres (x from the nose tip backward, y down). Traced from the project's own
// part files, so they are true to size. "hist" holds the old versions in their working pose.
__out.default = {
  "frame": "M15.1 -13.4L15 16.5L18.1 18.2L18.9 18L19.4 18.1L19.9 18.5L20.2 19.2L21.4 19.2L21.8 19L26 19L26.2 18.4L26.5 18.3L39.4 18.3L39.5 18.1L39.5 16.2L39.7 16L39.9 16.2L39.9 19.5L40 19.6L43.5 19.6L44 19.5L56.1 19.5L56.5 19.6L155 19.6L155.5 19.4L156.1 18.7L157.2 18.4L158.4 17.6L159.4 16.1L160 14.1L160 -18.7L159.7 -19.5L159 -19.5L158 -18.7L156.1 -18.7L156 -13.5L155.8 -13.3L153.6 -13.3L153.4 -13.5L153.2 -15.2L152.8 -15.5L152.1 -15.3L151.8 -16.2L62.9 -16.2L62.3 -15.7L62.1 -15.9L62 -16.5L61.5 -17.1L59.9 -17.1L59.3 -16.8L53.7 -16.8L53.4 -16.4L53.4 -15.6L53.2 -15.4L51.1 -16.2L43 -17.5L42.4 -18L41.6 -19.5L40.7 -20.8L39.2 -21.9L27.1 -22L26.4 -21.7L25.6 -20.9L25.5 -16.8L25.3 -16L20.6 -15.9L20.1 -15.4L20 -14.4L19.7 -13.5L19 -12.9L17.3 -12.8ZM58.6 16.2L58.9 16L137 16L137.3 16.2L137.3 17.8L137 18L132 18L131.7 17.9L131.7 16.4L129.5 16.4L129.3 16.5L129.3 17.8L129 18L111 18L110.8 17.9L110.7 16.4L108.5 16.4L108.4 16.5L108.4 17.8L108.1 18L92.8 18L92.6 17.9L92.5 16.4L90.3 16.4L90.1 16.5L90.1 17.8L89.9 18L71.9 18L71.6 17.9L71.6 16.4L69.4 16.4L69.2 16.5L69.2 17.8L69 18L58.9 18L58.6 17.9ZM61 -15.9L61.3 -15.7L61.5 -15.4L61.5 -14L61 -13.5L60.6 -13.6L60.5 -14.1L60.5 -15.5Z",
  "covers": "M20.2 15.5L20.2 20.1L21.2 21L154.5 21L155.6 20.8L155.9 20.5L155.8 15.1L154.4 15.3L148.6 15.3L148.4 15L148.4 13.2L148.3 13L22.2 13L22 13.2L22 15.2L20.3 15.3ZM155.9 -18.5L155.7 -18.7L154.7 -18.7L154.5 -17.8L153 -17.7L152.5 -18L150.9 -19.6L141.5 -20.5L62.5 -20.3L62.3 -20.1L62.3 -17.5L62 -16.8L62 -15.3L61.8 -15L59.1 -15L56.8 -16.2L40.6 -16.2L40.4 -16L40.4 -14.8L40.6 -14.6L44.6 -14.6L45 -15L56.6 -15L58.9 -13.8L64.9 -13.8L65.4 -13.1L151.9 -13.1L152.2 -13L152.3 -12.1L155.7 -12L155.9 -12.2Z",
  "nose": "M12 -15.4L10.6 -15L8.5 -13.8L0.1 -8.7L0.1 10.5L0.4 11.1L0.8 11.4L19.6 20.7L20 20.3L20 -15.2L19.5 -15.6L18.3 -14.9L17.2 -14.6L14 -15.5Z",
  "arm": "M26.19 -7.85L11.5 -7.89L11.16 -7.41L10.33 -7.39L9.97 -7.88L8.67 -7.94L8.41 -8.88L7.83 -9.3L7.25 -9.31L6.75 -9.05L5.7 -7.97L5.66 -6.64L5.5 -6.41L-0.09 -6.39L-2.59 -6.06L-3.42 -6.56L-4.25 -7.8L-5 -8.03L-7.17 -6.31L-7.74 -5.56L-7.84 -4.97L-7.55 -4.39L-6.42 -3.64L-5.99 -2.89L-5.92 -2.39L-6.34 -0.64L-6.33 0.86L-6.13 1.86L-5.13 3.86L-4.09 4.94L-2.67 5.84L-1 6.36L0.66 6.49L1.16 6.74L1.66 7.36L3.87 17.03L4.16 17.53L4.91 17.86L7.25 17.09L7.89 16.61L8.08 15.94L8.08 9.44L8.53 8.78L8.67 8.07L9.91 8.03L10.33 7.53L11.16 7.54L11.5 8.03L26.19 7.97ZM-2.25 -3.93L2.33 -3.94L3.33 -3.22L4.06 -2.14L4.44 -1.31L4.66 -0.14L4.44 1.36L4.06 2.28L3.33 3.28L2.33 4.03L0.66 4.61L-1.17 4.47L-2.59 3.81L-3.33 3.19L-3.99 2.28L-4.38 1.36L-4.59 0.11L-4.36 -1.31L-3.63 -2.72Z",
  "drill": "M8.74 -8.73L8.74 8.86L8.91 9.19L9.24 9.36L37.07 9.36L38.41 8.92L41.57 6.84L42.49 6L44.07 5.12L45.07 4.86L48.32 4.69L48.99 4.79L52.41 7.89L53.41 8.02L53.97 7.69L56.16 4.4L60.16 4.22L60.82 4.62L64.41 7.89L65.41 8.02L66.02 7.61L68.42 3.95L70.32 3.77L71.99 3.9L76.24 7.77L76.74 8.02L77.41 8.02L78.02 7.61L80.75 3.45L82.32 3.27L83.41 3.4L88.16 7.69L88.91 7.94L89.41 7.81L89.87 7.36L92.99 2.23L98.32 1.19L99.16 1.44L100.24 1.39L101.66 0.57L102.49 0.39L102.66 0.19L102.49 -0.3L98.24 -1.16L97.28 -2.31L96.11 -4.14L95.24 -4.88L94.32 -4.88L93.82 -4.68L90.74 -2.61L87.07 -3.06L86.7 -3.39L83.91 -7.64L83.32 -7.98L82.74 -7.96L82.32 -7.77L77.99 -3.81L77.32 -3.43L75.49 -3.48L74.57 -3.66L71.91 -7.64L71.32 -7.98L70.74 -7.96L70.32 -7.77L66.07 -3.94L65.49 -3.89L62.25 -4.11L59.91 -7.64L59.32 -7.98L58.74 -7.96L58.32 -7.77L54.66 -4.44L53.41 -4.39L49.92 -4.61L47.91 -7.64L47.32 -7.98L46.49 -7.88L43.41 -5.81L42.91 -5.66L39.41 -8.27L37.91 -9.05L36.82 -9.31L9.32 -9.31L8.99 -9.14Z",
  "leg": "M-5.6 -0.4L-5.3 1.9L-4.6 3.2L-3.7 4.2L-1.8 5.3L-0.6 5.6L0.6 5.6L2.3 5.2L13 -0.7L13.9 -1.9L14.1 -2L23.9 -2L26.1 -0.8L79.2 -0.8L82.8 -1.5L87.9 -3L90.6 -3.4L120.4 -3.4L120.6 -3.1L120.6 4.4L120.8 4.9L121.4 5.3L124.2 5.3L124.8 4.9L125 4.4L125 -5.5L124.7 -6.2L124 -6.5L8.4 -6.5L8.2 -6.4L8 -5.9L7.3 -5.8L-0.6 -5.5L-2.4 -5L-3.4 -4.4L-4.4 -3.4L-5.3 -1.8ZM-0.1 -3L0.9 -2.9L1.8 -2.4L3.1 -0.1L3 0.5L1.8 2.5L1 2.9L0 3.1L-1.6 2.6L-3 0.3L-2.9 -0.4L-1.8 -2.4L-1.2 -2.7Z",
  "pivots": {"arm": [50.0, -23.0, 11.0], "leg": [33.0, 0.0, 14.5]},
  "cells": "M99.4 -0.2L99.5 18.4L135.6 18.3L135.6 12.3L135.7 12.1L136.3 11.9L136.3 6.2L135.6 5.9L135.5 -0.3ZM62.3 -0.2L62.3 18.4L98.4 18.3L98.4 12.3L98.5 12.1L99.1 11.9L99.1 6.2L98.4 5.8L98.3 -0.3Z",
  "boards": "M102.3 -6.1L102.2 -1.7L102.4 -1.6L127.7 -1.6L127.9 -1.7L127.8 -6.2ZM128.7 -6.2L128.7 -1.7L128.8 -1.6L154.2 -1.6L154.4 -1.7L154.3 -6.3ZM59.2 -7.4L59.2 -1.7L59.4 -1.6L101.2 -1.6L101.4 -1.7L101.4 -7.4L101.2 -7.6L59.4 -7.6ZM104.6 -12.6L104.6 -9.3L104.7 -9.1L124.7 -9.1L124.9 -9.3L124.9 -12.5L124.7 -12.6ZM83.1 -12.6L83.1 -9.3L83.2 -9.1L103.2 -9.1L103.4 -9.3L103.4 -12.5L103.2 -12.6ZM59.7 -13.1L59.7 -9.3L59.8 -9.1L81.7 -9.1L81.9 -9.3L81.8 -13.1ZM132.6 -9.3L132.7 -9.1L153.9 -9.1L154.2 -10.1L155.3 -10.3L155.3 -13.2L155.2 -13.4L148.2 -13.4L148.1 -10.3L147.8 -10.1L146.8 -10.1L146.6 -10.4L146.5 -13.6L133.7 -13.6L133.6 -10.3L132.6 -10.1Z",
  "hist": {"v29": {"body": "M0.1 -10.5L0 10.3L0.3 11L20.2 21L141.4 21L141.6 18.8L141.8 18.6L148.4 18.6L148.6 20.9L149.7 21L151.1 20.5L152 19L152 -18.5L151.4 -20.1L150 -20.9L60.3 -21L60 -21.2L60.1 -33.3L59.9 -34.1L59.2 -34.8L58.8 -34.9L58.5 -34.3L25.4 -34.4L25 -34.9L24 -35L23.8 -21.1L19.9 -20.9L0.9 -11.4ZM31.1 -28.9L32.2 -28.7L32.8 -27.6L32.5 -26.5L31.5 -26L30.5 -26.2L29.9 -27.1L30.1 -28.3Z", "arms": "M47.1 -9.5L63.2 5.1L63.9 4.8L65.9 6.6L65.7 7.3L79.4 20L80.7 20.5L81.8 20.1L82.3 20.3L84.5 18.1L85.3 18.6L115.3 45.8L115.8 46.5L114.9 47.8L117.6 50.3L118.1 50.1L121.8 46L121.8 45.5L119.2 43.1L117.9 44.1L117.1 43.6L87.2 16.4L86.7 15.6L88.7 13.4L88.4 12.9L88.8 11.6L88.3 10.7L83.7 6.5L82.7 6.1L63.7 -11.2L63.3 -12L59.8 -15.2L58.3 -16L56.6 -16.4L55.4 -16.3L53.5 -15.8L51.9 -14.9ZM55.8 -13.6L56.8 -13.4L59.3 -11.2L59.7 -10.3L59.5 -9L58.8 -7.5L57.8 -6.8L56.5 -6.4L55.3 -6.4L54 -7L52.9 -8.1L52.4 -9.6L52.6 -11.2L53.5 -12.5L54.3 -13.2Z", "drills": "M-58.3 17.2L-67.9 21.1L-66.6 24.7L-68.4 29.5L-67.9 30.7L-67.3 31L-65.2 31L-62.7 30.7L-62.2 31L-61.6 32.6L-64.3 39.3L-64.2 40L-63.7 41L-62.8 41.3L-58.3 40.9L-57.5 42.6L-60.2 49.5L-59.8 50.8L-58.3 51.3L-53.3 50.9L-49 56.5L-49.2 54L-46.9 52.5L-46.4 51.5L-47.2 49.7L-49.9 48.1L-50.1 46.2L-51 44L-47.8 41.4L-46.9 40.1L-47.7 38.7L-54.2 35.6L-54.5 35.2L-55 33.7L-51.9 31.3L-51 30L-51.7 28.5L-56.2 26.4L-57.8 22.6L-55.7 20.8L-55.2 20L-55.1 19.5L-55.8 18.2ZM87.1 15.1L84 18.6L84.4 19.5L85.7 20.9L86.2 28L86.7 28.7L87.4 29.3L88.1 29.3L92.3 26.9L93.5 27.8L93.9 28.5L94.6 35.9L95.9 36.8L97.5 36.2L100.5 34.3L101.6 35.1L102.1 36.1L102.7 43.2L103.7 44.1L104.2 44.1L105.3 43.7L108.7 41.7L109.7 42.5L110.2 43.1L110.8 50.5L112 51.5L114.7 50.5L117.3 52.7L118.4 52L118.8 57.7L119.7 58.7L120.4 59L121.4 58.6L125.1 56.5L128 59L128.6 62.8L129.7 64L131 64L134.6 62.6L137.9 64.4L132.5 56.5L134.7 51.7L134.8 51L134.5 50.5L133.5 49.8L126.4 50L125.9 49.8L124.7 48.5L126.6 44.5L126.7 43.5L126.2 42.9L125.3 42.4L120.3 42.7L119.9 42.1L120.2 41.4L119.3 40.5L117.4 42L116.6 41.1L118.5 37L118.6 36.1L118 35.5L117.1 35L110 35.1L108.5 34L110.4 29.5L110.4 28.7L109.2 27.6L101.7 27.7L100.6 26.8L100.4 26.1L102.1 22.6L102.2 21.3L101 20.2L93.8 20.4L92.3 19.2L92.3 18.7L94.2 14.4L94 13.8L93.2 13L90.3 12.9L88 15.3Z", "leg": "M58.1 -32.4L37.4 -32.5L37 -33.5L25.3 -33.4L25.2 -29.5L24.9 -29.2L-33.9 -5.8L-34.2 -5.8L-34.8 -6.5L-38.3 -5.1L-39.2 -7.2L-39.6 -7.2L-53 -1.9L-53.2 -1L-55.7 -0.1L-56.1 -0.7L-75.3 7L-76 7.7L-76.1 8.8L-71.4 20.5L-70.2 21L-65.5 19.4L-62.6 26.2L-60.5 25.1L-63.1 18.6L-62.9 18.2L-33.8 6.6L-34.5 4.3L-31 2.8L-31.2 2L-30.7 1.6L27 -21.4L37 -21.5L37.4 -22.5L58.1 -22.5Z"}, "v31": {"body": "M0.1 -10.5L0 10.3L0.3 11L20.2 21L141.3 21L141.7 20.4L147.4 20.4L147.7 21L149.7 21L151.1 20.5L152 19L152 -18.5L151.4 -20.1L150 -20.9L147.8 -21L147.4 -20.6L141.7 -20.6L141.3 -21L61.3 -21L61 -21.2L61.1 -33.3L60.9 -34.1L60.2 -34.8L59.8 -34.9L59.5 -34.3L25.4 -34.4L25 -34.9L24 -35L23.8 -21.1L19.9 -20.9L0.9 -11.4ZM57.7 -17.2L58 -17.5L61 -17.5L61.4 -17.1L58 -17ZM31.1 -28.9L32.2 -28.7L32.8 -27.6L32.5 -26.5L31.5 -26L30.5 -26.2L29.9 -27.1L30.1 -28.3Z", "arms": "M51.4 -15.4L47.1 -10.8L47.3 -10.3L63.8 5.1L64.7 4.8L66.6 6.6L66.4 7.5L80.1 20.2L82.9 20.4L84.8 18.4L85.3 18.3L114.5 45.5L115.4 46.5L114.5 47.9L117.1 50.3L117.7 50.1L121.4 46L121.4 45.6L118.7 43.2L117.5 44.2L116.6 43.6L87.3 16.3L87.3 15.8L89.2 13.6L89 13.1L89.3 11.6L88.2 10.2L79.7 2.8L63.6 -12.2L63.5 -12.8L59.7 -16.3L57.4 -17.2L55.6 -17.4L53.3 -16.8ZM55.9 -14.6L57 -14.4L59.3 -12.2L59.7 -11.3L59.5 -9.9L58.7 -8.4L57.7 -7.7L56.5 -7.4L55 -7.5L53.8 -8.1L52.8 -9.4L52.4 -10.7L52.6 -12.2L53.4 -13.4L54.6 -14.3Z", "drills": "M-59.8 17.3L-68.1 20.6L-66.2 25.5L-67.2 28.4L-66.4 29.9L-65.1 30.2L-62.9 30.1L-61.4 33.9L-63.1 38.7L-62.6 39.9L-62.1 40.2L-58.8 40.3L-57.3 43.9L-59 48.4L-58.6 49.9L-57.1 50.4L-53.8 50.3L-49.2 56L-49.3 53.9L-47.9 52.6L-47.5 51.2L-48.2 49.5L-49.8 48.5L-50.1 45.8L-51 43.3L-49 41.3L-48.5 40.2L-49.2 38.7L-53.8 36.4L-55.1 33L-52.9 30.8L-52.6 29.9L-53.2 28.5L-57.7 26.3L-56.5 25.6L-58.1 21.9L-56.8 20.4L-56.7 19.6L-57.3 18.3ZM89.2 13.7L84.1 19.2L86.7 21.9L87.3 27L88.1 27.8L88.7 28L92 26.7L94.8 29.4L95.1 34.1L95.7 34.9L96.8 35.5L99.8 34.2L100.2 34.3L102.8 36.8L103.2 41.7L104 42.7L104.5 43L105.3 42.9L108.1 41.7L110.9 44.4L111.2 49.3L112.2 50.3L112.8 50.5L114 50.2L116.8 52.8L118.3 51.4L118.8 51.6L119.3 56.8L120.1 57.7L121 58L124.2 56.7L127.5 59.8L127.9 63.3L128.9 64.4L130.3 64.4L133.2 63.3L139.3 66.6L137.8 64.2L138.6 62.4L138.5 61.9L137.3 60.9L135.4 60.5L132.4 56L133.3 53L133.1 52L132 51.1L126.8 50.9L124.3 48.4L125.3 45.2L125.2 44.7L124.4 43.9L123.9 43.6L121 43.7L119.5 42.4L119.9 41.5L118.9 40.6L117.5 41.8L117 41.8L116.2 40.9L117.3 37.9L116.9 36.9L115.9 36.1L110.8 35.9L108.2 33.4L109.3 30.2L108.9 29.4L107.8 28.6L102.8 28.4L100.1 25.9L101.2 22.9L100.8 21.9L99.8 21.1L94.8 21L92 18.4L93.2 15.1L92.9 14.5L91.8 13.6Z", "leg": "M58.1 -32.4L37.4 -32.5L37 -33.5L25.3 -33.4L25.2 -29.5L24.9 -29.2L-33.9 -5.8L-34.2 -5.8L-34.8 -6.5L-38.3 -5.1L-39.2 -7.2L-39.6 -7.2L-53 -1.9L-53.2 -1L-55.7 -0.1L-56.1 -0.7L-75.3 7L-76 7.7L-76.1 8.8L-71.4 20.5L-70.2 21L-65.5 19.4L-62.6 26.2L-60.5 25.1L-63.1 18.6L-62.9 18.2L-33.8 6.6L-34.5 4.3L-31 2.8L-31.2 2L-30.7 1.6L27 -21.4L37 -21.5L37.4 -22.5L58.1 -22.5Z"}, "v32": {"body": "M0 -9.8L0 10.3L0.2 10.9L1 11.5L20.2 21L141.3 21L141.7 20.4L147.4 20.4L147.8 21L149.9 21L151.4 20.2L152 18.6L152.1 3.9L152.5 3.9L152.7 5L158.4 5L158.8 4.5L178.1 4.5L179.5 3.1L179.4 1.5L176.5 1.4L176.5 -2.4L179.5 -2.6L179.4 -3.3L178.1 -4.5L158.8 -4.5L158.4 -5L152.7 -5L152.5 -3.9L152.1 -3.8L152 -18.5L151.6 -19.9L150.3 -20.8L147.8 -21L147.4 -20.6L141.7 -20.6L141.3 -21L62.8 -21L62.4 -21.4L60.5 -29.2L59.3 -31L57.5 -32.3L54.8 -33L33.5 -34.7L32.9 -34.2L29.7 -34.3L29.4 -34.6L27.2 -33.6L25.7 -32.2L24.3 -29.9L22.7 -21.6L22.2 -20.7L20.1 -20.5L1 -11.1L0.3 -10.6ZM169.3 -1.6L170.5 -2.4L173.4 -2.4L173.5 1.4L170.8 1.5L169.8 1.1L169.1 -0.1ZM64.5 -16.6L65 -17.5L68 -17.5L68.5 -16.5L68.3 -16.2L64.8 -16.2Z", "arms": "M138.2 59.7L137.2 60.3L134.5 57.8L133.6 58.5L125.8 66.4L128.4 69.2L127.7 70.2L135.1 70L135.9 69.7L137.9 67.5ZM51.4 -16.4L47.4 -12.4L47.2 -11.9L55.3 -3.7L55.3 -3.4L54.4 -2.4L54.5 -0.2L55.4 0.5L56.4 -0.1L56.7 -0.1L68.8 12L69.1 12L70.2 10.9L70.5 11L76.7 17.2L77 17.2L79.9 14.4L80.3 14.3L113.7 47.7L113.8 48.1L112.9 49.2L114.3 50.8L114.6 50.8L115.7 49.8L116.9 51L117.1 51.3L116.1 52.6L118.6 55.1L118.9 55.1L123.1 51L123.1 50.6L120.5 48.1L119.4 49L118.9 48.9L117.9 47.7L118.9 46.4L117.5 45L117.2 44.9L116.1 45.8L115.7 45.7L82.3 12.3L82.3 12L85.3 8.7L79 2.5L79 2.1L80.1 1L67.8 -11.4L68.6 -12.6L67.8 -13.4L65.6 -13.6L64.4 -12.7L59.7 -17.2L58.3 -18L56.7 -18.3L53.9 -18ZM55.9 -15.6L56.9 -15.4L59.5 -12.8L59.7 -12L59.4 -10.8L58.8 -9.6L57.6 -8.7L56.4 -8.4L55.3 -8.4L54.1 -8.9L53 -10L52.4 -11.4L52.6 -13L53.4 -14.4L54.4 -15.2Z", "drills": "M-61.8 21L-70.8 21L-70.9 26.2L-72.8 28.6L-72.6 30.3L-69.5 31.7L-69.3 32L-69.4 35.7L-72.8 39.6L-72.8 40.9L-72.5 41.4L-69.3 42.9L-69.4 46.7L-72.6 50.1L-72.8 50.7L-72.6 52.3L-69.5 53.7L-69.3 54L-69.4 57.7L-72.6 61.1L-72.8 61.7L-72.6 63.3L-69.4 64.8L-69.3 68.5L-72.6 72.2L-72.8 73.8L-71.8 74.8L-69.4 75.8L-69.3 78.9L-68.8 81.2L-70 83L-70 84.7L-68.8 85.9L-67.1 86.7L-66.3 88.9L-64 81.4L-61 80.3L-59.8 79.3L-60 77.7L-63.3 74L-63.3 70.3L-60.8 69.3L-59.8 68.3L-60 66.7L-63.3 63L-63.3 59.3L-60.8 58.3L-59.8 57.3L-60 55.7L-63.3 52L-63.3 48.3L-60.1 46.8L-59.8 46.3L-60 44.7L-63.3 41L-63.3 37.3L-60.1 35.8L-59.8 35.3L-60 33.7L-63.2 30.2L-63.1 30L-61.8 29.8L-62 25.8L-60.3 25L-59.8 24.3L-59.9 22.9ZM68.6 -12.3L55.7 0.9L61.6 6.9L62 9.6L63.2 10.5L64.7 10.2L72.2 17.4L72.4 19.9L73.9 21.2L75.4 20.8L82.7 28L83.2 30.8L84.2 31.7L86 31.4L93.4 38.7L93.8 41.4L95 42.3L96.6 42L104 49.2L104.2 51.7L105.1 52.7L105.7 52.9L107.4 52.7L114.6 59.8L114.8 62.2L115.7 63.3L116.4 63.6L118 63.3L122 67.2L127.7 70.1L138.1 59.7L136.1 55.6L136.3 53.5L135.2 52.5L133.5 52.2L126.1 44.8L126.2 42.7L125.2 41.7L122.2 41.5L121.5 40.9L121.4 40.2L115.4 34.2L115.7 32.4L115.4 31.8L114.3 30.9L111.9 30.7L104.8 23.6L105 21.7L104 20.5L101.3 20.1L94.2 13L94.4 11.1L94.2 10.6L93.2 9.7L90.7 9.5L83.6 2.3L83.8 0.5L83.6 -0L82.6 -0.9L80.2 -1.1L72.9 -8.5L73.2 -10L72.9 -10.7L72 -11.5L69.8 -11.6Z", "leg": "M58.1 -32.4L37.4 -32.5L37 -33.5L25.3 -33.4L25 -29.4L-29.4 -8.7L-47.8 5.7L-52.5 5.7L-52.8 6.5L-55.4 6.4L-55.8 5.7L-73.1 5.9L-73.8 7L-73.7 19.8L-73.2 20.4L-72.4 20.7L-67.9 20.8L-67.7 28.2L-65.4 28.1L-65.2 20.7L-33.7 20.7L-33.5 17.6L-24.5 -2L26.7 -21.4L37 -21.5L37.4 -22.5L58.1 -22.5Z"}, "v33": {"body": "M0 -9.8L0 10.3L0.2 10.9L1 11.5L20.2 21L141.3 21L141.7 20.4L147.4 20.4L147.8 21L149.9 21L151.4 20.2L152 18.6L152.1 3.9L152.5 3.9L152.7 5L158.4 5L158.8 4.5L178.1 4.5L179.5 3.1L179.4 1.5L176.5 1.4L176.5 -2.4L179.5 -2.6L179.4 -3.3L178.1 -4.5L158.8 -4.5L158.4 -5L152.7 -5L152.5 -3.9L152.1 -3.8L152 -18.5L151.6 -19.9L150.3 -20.8L147.8 -21L147.4 -20.6L141.7 -20.6L141.3 -21L62.8 -21L62.4 -21.4L60.5 -29.2L59.3 -31L57.5 -32.3L54.8 -33L33.5 -34.7L32.9 -34.2L29.7 -34.3L29.4 -34.6L27.2 -33.6L25.7 -32.2L24.3 -29.9L22.7 -21.6L22.2 -20.7L20.1 -20.5L1 -11.1L0.3 -10.6ZM169.3 -1.6L170.5 -2.4L173.4 -2.4L173.5 1.4L170.8 1.5L169.8 1.1L169.1 -0.1ZM64.5 -16.6L65 -17.5L68 -17.5L68.5 -16.5L68.3 -16.2L64.8 -16.2Z", "arms": "M47.4 -13.1L47.4 -12.3L54.5 -3.8L53.6 -2.6L53.4 -0.9L54.2 0.4L55.3 -0.2L55.7 -0L66.6 12.9L67 13L68.4 12.1L74.1 18.9L74.4 18.9L77.5 16.4L78 16.4L80.9 20L79.8 21.2L80.9 22.6L81.4 22.9L82.5 22.1L82.8 22.2L113.6 58.9L113.9 59L115.8 57.3L115.4 56.6L85 20.4L84.9 20L86 19L84.6 17.2L83.4 18.1L83.1 18L80.2 14.6L80.2 14.1L83.4 11.3L77.6 4.4L78.8 3.1L78.8 2.8L67.8 -10.2L67.8 -10.6L68.6 -11.4L67.8 -12.4L65.7 -12.8L64.5 -12L60.4 -16.7L58.4 -17.9L56.6 -18.4L54.7 -18.2L53 -17.6ZM55.9 -15.6L57.1 -15.3L59.6 -12.2L59.4 -10.7L58.6 -9.4L57.6 -8.7L56.5 -8.4L55 -8.5L53.7 -9.2L52.8 -10.3L52.4 -11.8L52.6 -13.1L53.4 -14.4L54.6 -15.3Z", "drills": "M-70.3 21L-70.8 21.5L-70.8 30.1L-70.4 32.2L-69.8 33L-69.7 38L-72.7 41.5L-72.8 42.5L-72.5 43.1L-69.5 45.1L-69.3 48.6L-72.7 52.5L-72.8 53.5L-72.5 54.1L-69.1 56.5L-68.9 59.1L-72.7 63.5L-72.8 64.5L-72.5 65.1L-68.7 67.8L-68.5 71.2L-70.9 74.1L-71.1 75.5L-70.8 76L-68.2 78L-67.4 83.4L-67.7 85.4L-66.9 87.2L-66.7 88.8L-66.2 89L-65.2 83.2L-63.4 81.5L-63.1 80.9L-63.2 79.7L-64.4 77.8L-64.2 73.2L-60.4 70.5L-60 69.9L-60.2 68.8L-63.8 64.7L-63.9 63.7L-63.7 62L-60.2 59.5L-59.8 59L-60 58L-63.6 54L-63.4 50.8L-60.2 48.6L-59.8 48L-60 47L-63.1 43.5L-63.1 39.6L-60 37.4L-59.8 36.4L-62.7 32.7L-61.8 30.1L-61.9 21.3L-62.4 21ZM68.3 -10.9L54.8 0.5L54.9 1.2L72.7 22.4L74.6 23.4L79 24.4L80.5 25L83.9 28.6L83.7 33.2L84.2 34L84.9 34.2L88.7 33.8L91.4 36.7L91.4 42.5L91.8 43.1L92.7 43.5L97 42.9L99.2 45.2L99.3 47L99.1 51.5L99.5 52.3L100.5 52.6L105.4 52.1L108.8 55.7L109 58.7L109.6 59.5L110.2 59.8L113.2 59.6L121.1 65.8L121.3 65.3L119.4 61.9L119.7 60.2L119.5 59L118.8 58.2L117 57.5L113.8 52L114.8 48.2L114.7 47.3L114 46.7L109.1 45.9L106.8 43L108.1 38.2L108 37.5L107.2 36.9L101.4 36L99.2 33.1L100.4 29.2L100.3 28.3L99.7 27.7L95.1 27.1L94.3 26.8L91.7 23.3L92.7 19.8L92.5 19.1L92.1 18.6L88 17.3L87.7 12.5L86.8 10.1L69.1 -11Z", "leg": "M58.1 -32.4L37.4 -32.5L37 -33.5L25.3 -33.4L25 -29.4L-29.4 -8.7L-47.8 5.7L-52.5 5.7L-52.8 6.5L-55.4 6.4L-55.8 5.7L-73.1 5.9L-73.8 7L-73.7 19.8L-73.2 20.4L-72.4 20.7L-67.9 20.8L-67.7 28.2L-65.4 28.1L-65.2 20.7L-33.7 20.7L-33.5 17.6L-24.5 -2L26.7 -21.4L37 -21.5L37.4 -22.5L58.1 -22.5Z"}, "v34": {"body": "M0.1 -9.4L0 10.3L0.3 11L20.2 21.1L149.5 21.1L150.6 20.8L151.4 20.2L152 18.8L152 -18.8L151.3 -20.2L150 -20.9L149.6 -20.8L149.5 -9.8L149.3 -9.5L148.5 -9.8L148.5 -18.6L144.6 -18.7L144.4 -17.7L143.5 -17.7L143.3 -17.8L143.1 -19.7L130.8 -20.7L62.5 -20.4L62.3 -17.8L62 -17.6L42.7 -17.6L40.5 -20.9L38.4 -21.3L27.7 -21.3L25.4 -20.8L23.5 -17.6L20.2 -17.6L12.1 -12.6L6.3 -8.3L3.8 -8.4L3.3 -11.7L0.8 -10.4Z", "arms": "M140.6 -10.2L135.7 -14.7L134.2 -15.5L132.6 -15.9L130.1 -15.6L128.4 -14.7L123.6 -10L122.3 -10.8L120.3 -10.7L119.5 -9.7L120.3 -8.8L120.2 -8.4L108.7 3.8L108.5 4.3L109.5 5.2L109.5 5.7L103.5 12.1L106.4 15.1L106.4 15.7L103.2 19L101.9 18.1L100.3 19.7L101.3 20.8L101.2 21.2L68.7 55.7L68.5 56.4L70.1 58L70.5 58L103.4 23.1L103.7 23L104.9 24L106.1 22.8L106.4 22.2L105.4 21.1L108.6 17.6L109 17.6L112 20.4L112.3 20.3L118.3 14L118.7 13.9L120 14.9L131.8 2.3L133.1 3L134 2.1L134.2 1.3L135.3 1.1L136.3 0.6L137 -0.2L137.4 -1.2L138 -6.4L140.8 -9.5ZM135.3 -3.2L135.9 -2.2L135.6 -0.9L134.5 -0.4L133.2 -0.9L133.1 -1.2L135 -3.2ZM131.4 -12.9L132.8 -12.9L134 -12.4L135 -11.4L135.6 -9.8L135.4 -8.3L134.7 -7.2L133.7 -6.4L132.4 -5.9L131.1 -6.1L130.1 -6.5L129.1 -7.5L128.6 -8.8L128.7 -10.1Z", "drills": "M132.6 3L119.9 -9L119.4 -9.3L118.8 -9.1L100.1 10.8L99.1 13.2L98.5 17.9L94.5 19L93.8 19.5L93.7 20.2L94.5 23.7L91.8 26.8L91.1 27.3L86.3 27.7L85.6 28.2L85.4 28.8L86.4 32.9L84 35.8L78.1 36.4L77.4 36.9L77.2 37.8L78.3 42.3L76.1 45.1L70.8 45.8L70.1 46.4L69.9 47.1L70.7 51.2L67.3 56.3L65.6 56.9L64.7 57.7L64.4 58.7L64.5 60.7L62.5 64L62.6 64.3L63 64.5L70.9 58.8L74 59.1L74.6 58.7L75.2 58L75.5 55.2L79.1 51.7L84 52.5L84.9 52.3L85.5 51.4L85.7 45.2L88.1 43L92.1 43.7L93.2 43.5L93.6 42.9L93.9 37.2L96.9 34.4L100.8 35.1L101.5 34.7L101.9 34L102.1 29.2L105.6 26.1L111.6 24.8L113.6 23.7L132.5 3.7Z", "leg": "M27.4 -14.9L27.7 -12.6L29.3 -10.3L31.2 -9.2L33.6 -8.9L35.6 -9.5L46.3 -15.3L112.1 -15.3L115.8 -16L120.1 -17.3L123.5 -17.9L143.3 -17.9L143.5 -17.6L143.6 -9.7L144.4 -9.2L148.5 -9.2L149 -9.4L149.4 -10L149.4 -20L149.1 -20.6L148.4 -21L41.2 -21L41 -20.4L32.4 -20L30.6 -19.5L28.6 -17.9L27.7 -16.3Z"}, "v35": {"body": "M0.1 -9.4L0 10.3L0.3 11L20.2 21.1L149.5 21.1L150.6 20.8L151.4 20.2L152 18.8L152 -18.8L151.3 -20.2L150 -20.9L149.6 -20.8L149.5 -9.8L149.3 -9.5L148.5 -9.8L148.5 -18.6L144.6 -18.7L144.4 -17.7L143.5 -17.7L143.3 -17.8L143.1 -19.7L130.8 -20.7L62.5 -20.4L62.3 -17.8L61.6 -17.5L62 -16.8L62 -16L61.3 -15.2L60.3 -15L59.5 -15.4L59.1 -16.1L59.4 -17.6L53.4 -17.6L51.5 -18.3L49.5 -18.7L47.2 -18.5L44.7 -17.6L42.7 -17.6L40.5 -20.9L38.4 -21.3L27.7 -21.3L25.4 -20.8L23.5 -17.6L20.2 -17.6L12.1 -12.6L6.3 -8.3L3.8 -8.4L3.3 -11.7L0.8 -10.4Z", "arms": "M41.5 -10.2L41.3 -9.5L44.1 -6.4L44.7 -1.1L45.5 0.4L46.8 1.1L47.9 1.3L48.1 2.1L49 3.1L50.3 2.3L62 14.9L62.4 14.9L63.4 13.9L63.8 14L69.8 20.3L70.1 20.3L72.7 17.9L73.5 17.6L76.6 21L75.7 22.4L77 23.9L77.4 23.9L78.4 23L78.7 23.1L111.5 58L111.9 58L113.6 56.4L113.1 55.5L80.8 21.1L80.8 20.7L81.8 19.7L80.7 18.5L80.1 18.1L78.9 19L75.6 15.6L75.6 15.2L78.5 12.5L78.6 12.1L72.5 5.6L72.5 5.3L73.6 4.3L73.5 4L61.9 -8.4L61.8 -8.8L62.6 -9.7L61.8 -10.6L59.8 -10.8L58.4 -10L53.5 -14.9L51.4 -15.7L49.5 -15.9L48.1 -15.6L46.5 -14.8ZM46.5 -2.9L46.9 -3.2L47.2 -3.1L48.9 -1.3L48.9 -0.8L48 -0.4L46.7 -0.8L46.2 -1.6ZM49 -12.8L50.8 -12.8L53.5 -9.9L53.5 -8.7L52.9 -7.4L52.2 -6.7L51 -6.1L49.7 -5.9L48.4 -6.4L47.2 -7.4L46.7 -8.4L46.5 -9.9L46.9 -11L48 -12.3Z", "drills": "M49.6 2.9L49.5 3.6L68.5 23.8L70.5 24.8L74.8 25.5L76.6 26.1L80 29.2L80.2 34.2L80.7 34.8L81.3 35.1L85.2 34.4L88.1 37.2L88.4 37.9L88.4 42.7L89 43.6L89.9 43.7L94 43L96.4 45.2L96.6 51.6L97 52.2L98.1 52.5L103 51.7L106.6 55.2L106.9 58.1L107.5 58.8L108.8 59.1L111.2 58.8L119 64.4L119.5 64.3L119.6 64L117.6 60.7L117.7 58.8L117.4 57.8L116.5 56.9L114.7 56.3L111.3 51.2L112.1 47.3L111.9 46.2L110.9 45.8L106.5 45.3L105.9 44.9L103.8 42.4L104.9 37.7L104.5 36.7L104 36.4L98.4 36L98 35.7L95.7 33.1L96.6 29.1L96.4 28.1L95.8 27.7L91 27.3L90.5 27.1L87.7 23.7L88.5 20L88.2 19.4L87.6 18.9L83.6 17.9L82.9 12.9L81.9 10.7L63.2 -9.1L62.6 -9.2Z", "leg": "M27.4 -14.9L27.7 -12.6L29.3 -10.3L31.2 -9.2L33.6 -8.9L35.6 -9.5L46.1 -15.2L50.5 -15.3L50.6 -16.7L50.9 -16.9L57.4 -16.9L59.6 -15.3L112.1 -15.3L115.8 -16L120.1 -17.3L123.5 -17.9L143.3 -17.9L143.5 -17.6L143.6 -9.7L144.4 -9.2L148.5 -9.2L149 -9.4L149.4 -10L149.4 -20L149.1 -20.6L148.4 -21L41.2 -21L41 -20.4L32.4 -20L30.6 -19.5L28.6 -17.9L27.7 -16.3Z"}, "v36": {"body": "M0.1 -8.6L0 10.3L0.3 11L19.9 21L20.2 20.8L20.8 21.1L154.3 21.1L155.5 20.8L156 20.4L156.6 20.5L158 19.5L159.1 18.3L160 16.6L160 -18.7L159.5 -19.9L158.4 -20.8L158.1 -18.7L154.7 -18.7L154.4 -17.7L153.4 -17.8L153.3 -19.7L142.6 -20.6L62.5 -20.4L62.3 -20.3L62.1 -17.6L52 -17.6L51.5 -16.9L48.5 -16.9L48.1 -17.6L42.6 -17.7L40.8 -20.8L39.1 -21.8L27.1 -21.9L25.6 -20.8L25.4 -16L20 -15.9L18.4 -14.9L17.4 -14.6L13.2 -15.5L11.3 -15.2L4.1 -11.3ZM58.6 -16L59.6 -16.9L60.7 -15.9L61 -15.1L59.5 -15Z", "arms": "M48.5 -18.8L48.1 -18.2L48.3 -16.6L48 -15.8L45.2 -13.6L44.4 -12.6L43.8 -10.9L43.7 -8.7L43.9 -7.7L45.5 -4.8L45.6 -3.8L39.5 4.5L39.3 5.1L39.6 5.8L42.2 7.3L43.4 7.6L48.6 3L49.2 3L50.2 2.3L62.1 14.9L63.5 13.9L63.8 14L69.8 20.4L70.2 20.4L73.2 17.5L73.5 17.5L76.7 21L75.7 22.4L77.2 24L78.4 23L78.7 23.1L111.8 58.1L113.6 56.3L113.2 55.6L81 21.4L80.7 20.8L81.7 19.7L80.2 18L78.8 19.1L75.6 15.7L75.6 15.3L78.6 12.4L78.6 12.1L72.5 5.6L73.6 4.4L73.6 4L61.8 -8.5L62.5 -9.8L61.4 -10.8L59.7 -10.8L58.7 -10L58.3 -10.1L54.2 -14.3L52.7 -15.6L52.5 -16.6L52.8 -17.9L52.5 -18.6L50.7 -19.1ZM49.5 -14L51.4 -13.7L54.4 -10.6L54.6 -9.6L54.3 -7.9L53.4 -6.5L52.1 -5.4L50.7 -5L48.5 -5.2L47.2 -6L46.1 -7.2L45.5 -9.1L45.8 -11L46.7 -12.5L48.1 -13.5Z", "drills": "M49.6 2.9L49.5 3.6L68.5 23.8L70.5 24.8L74.8 25.5L76.6 26.1L80 29.2L80.2 34.2L80.7 34.8L81.3 35.1L85.2 34.4L88.1 37.2L88.4 38L88.4 42.7L89 43.6L89.9 43.7L94 43L96.4 45.3L96.6 51.5L97.2 52.4L98 52.5L102.9 51.7L104.7 53.3L105 54.2L105.2 59.5L105.8 60.4L106.6 60.6L112.2 59.5L119 64.4L119.5 64.3L119.6 64L118 61.3L118.5 58.2L118.4 56.9L117.5 56.1L114 55.1L111.8 51.9L113.1 46.2L112.9 45.7L112.2 45.2L105.9 44.7L105.4 44.3L103.8 42.3L104.9 37.7L104.6 36.8L104 36.4L98 35.8L95.7 33L96.6 29L96.4 28.1L95.8 27.7L91 27.3L90.5 27.1L87.6 23.7L88.5 20L88.2 19.4L87.6 18.9L83.6 17.9L82.9 12.9L81.9 10.7L63.2 -9.1L62.6 -9.2Z", "leg": "M27.4 -14.9L27.7 -12.6L29.3 -10.3L31.2 -9.2L33.6 -8.9L35.6 -9.5L45 -14.6L46.6 -15.7L50.5 -15.7L50.6 -17L50.9 -17.1L57.4 -17.1L59.7 -15.3L112.2 -15.3L115.8 -16L120.9 -17.5L123.6 -17.9L153.4 -17.9L153.6 -17.6L153.8 -9.6L154.4 -9.2L157.2 -9.2L157.8 -9.6L158 -10.1L158 -20L157.7 -20.7L157 -21L41.2 -21L41 -20.4L32.4 -20L30.6 -19.5L28.6 -17.9L27.7 -16.3Z"}, "v37": {"body": "M0.1 -8.6L0 10.2L0.2 10.9L0.7 11.4L19.4 20.7L20.3 20.3L21.1 21L154.5 21L155.8 20.7L156.1 18.7L157.4 18.3L158.6 17.4L159.5 15.9L160 13.5L160 -18.7L159.6 -19.5L159 -19.5L158 -18.7L154.7 -18.7L154.5 -17.8L153 -17.7L151 -19.6L141.4 -20.5L62.5 -20.3L62.3 -20L62.3 -17.5L61.9 -16.8L61.4 -17.1L59.9 -17.1L59.3 -16.8L53.8 -16.8L53.1 -16.2L51.3 -16.2L43 -17.5L42.4 -18L40.7 -20.9L39.1 -21.9L27.1 -22L26.4 -21.7L25.6 -20.9L25.5 -16.8L25.2 -16L20.7 -15.9L20.1 -15.5L19.5 -15.6L17.6 -14.7L13.4 -15.5L11.5 -15.3L6.4 -12.6Z", "arms": "M49 -20.4L48.5 -19.6L48.7 -18.1L48.4 -17.5L45.2 -15.2L44.4 -14.1L43.8 -12.3L43.9 -9.2L45.6 -6.1L45.6 -5.2L39.6 2.9L39.3 3.5L39.5 4.2L41.5 5.4L42.7 5.7L48.1 1.2L49.5 0.8L50.4 1.8L50.4 2.7L51.3 2.9L60.7 13.9L61 14.1L62.2 13.1L62.6 13.1L68.2 19.9L68.6 19.9L71.6 17.3L72.1 17.3L73.3 18.8L73.1 19.5L75.3 22.1L74.8 23.1L76.9 25.6L77.8 25.2L80.2 27.9L81 27.8L107.8 59.5L108.2 59.7L110.1 58.1L110.1 57.8L83.1 25.7L83.3 25.1L81.1 22.4L81.6 21.4L79.5 19L78.6 19.4L76.3 16.9L75.6 17L74.3 15.4L74.3 15L77.5 12.1L71.8 5.4L71.7 5L72.8 4.1L72.9 3.7L63.5 -7.3L63.5 -8.4L62.6 -8.5L61.8 -9.6L62.2 -10.3L62.2 -11.1L61.6 -11.7L59.8 -11.8L58.7 -11L58.4 -11.1L55 -15.1L53 -16.9L52.8 -17.7L53.2 -19.4L52.9 -20L50.6 -20.6ZM49.7 -15.6L51.7 -15.2L54.4 -12L54.7 -11.2L54.4 -9.4L53.5 -7.9L52.5 -7.1L50.7 -6.4L48.6 -6.6L47.1 -7.5L45.9 -9L45.4 -11L45.7 -12.5L46.5 -13.9L47.9 -15Z", "drills": "M62.4 -10L49 1.3L48.9 2.2L66.9 23.3L69.1 24.4L74.4 25.8L76.5 27.6L78 29.4L77.9 34.1L78.4 34.9L79 35.1L82.8 34.7L85.8 37.9L85.6 43.2L86.1 44.1L86.8 44.3L91.2 43.7L93.4 46L93.6 46.5L93.4 52.3L93.9 53.2L95 53.4L99.5 52.8L101.1 54.4L101.4 54.9L101.1 61.4L101.5 62.1L102.6 62.3L108.4 61.4L112.6 64.8L113.7 66.3L116.3 67.5L116.5 67L114.4 63.2L115.4 59.3L115.3 58.5L114.4 57.6L110.6 56.5L108.6 53.5L110.1 48.2L110 47.5L109.3 46.8L103.5 46.1L102.5 45.6L101 43.6L102.3 39.1L102.2 38.3L101.5 37.7L96.1 37L95.5 36.6L93.4 33.9L94.6 29.9L94.5 29.1L93.7 28.5L88.6 27.7L85.9 24.1L86.9 20.5L86.7 19.9L86 19.4L82.1 18.1L81.8 13.5L80.8 10.9L63.1 -10Z", "leg": "M27.4 -14.9L27.7 -12.6L28.4 -11.3L29.3 -10.3L31.2 -9.2L33.6 -8.9L35.3 -9.3L46 -15.2L47.1 -16.5L56.9 -16.5L59.1 -15.3L112.2 -15.3L115.8 -16L120.9 -17.5L123.6 -17.9L153.4 -17.9L153.6 -17.6L153.8 -9.6L154.4 -9.2L157.2 -9.2L157.8 -9.6L158 -10.1L158 -20L157.7 -20.7L157 -21L41.4 -21L41 -20.4L32.4 -20L30.6 -19.5L28.6 -17.9L27.7 -16.3Z"}},
};
});
grappstar.def('js/shapes-launcher.js', (__out, __use, __load, fetch) => { 'use strict';
// Outlines of the launcher, side view, in millimetres (0, 0 is the main shaft, y down). Traced from the project's own
// part files, so every tooth is true. "c" holds the centres of the gears; a gear is drawn around its own centre.
__out.default = {
  "c": {"pinion": [-53.20978528428771, 53.2097852842877], "main": [0.0, -0.0], "drive": [0.0, -0.0], "big": [68.6028591289297, -46.27321276220431], "i1": [-69.15863518601981, 12.334734663016597], "i2": [-133.39494758299907, 23.791552268167244], "i3": [-197.63125997997832, 35.24836987331789], "wgear": [-227.59113726594813, 84.61909250333049], "drum": [-227.59113726594813, 84.61909250333049], "collar": [-227.59113726594813, 84.61909250333049], "sleeve": [0.0, -0.0], "launch_pin_gate_r": [167.66154906291848, -202.3492709792219], "launch_pin_yoke_r": [11.056351607271111, -96.71773151359783]},
  "deck": "M53.5 162.2L53.3 162L47.1 161.9L47 155.2L46.8 155L-35.7 155L-36 154.8L-36.1 143.1L-55.8 143L-56 143.2L-56 164.8L-56.3 165L-61.9 165L-62 162.2L-62.2 162L-159.8 162L-160 162.2L-160 164.8L-160.2 165L-160.4 164.8L-160.5 162.1L-165.2 162L-165.4 162.2L-165.4 164.8L-165.7 165L-185.3 165.1L-185.4 172.8L-185.2 173L53.3 173L53.5 172.8ZM0 160.2L0.3 160L13.8 160.1L14 160.4L14 164.4L13.7 164.6L0.2 164.6L0 164.4Z",
  "side": "M65.7 -117.9L63.7 -118.3L61.5 -117.4L-78.2 -23.2L-79.7 -22.1L-80.5 -20.9L-80.9 -18.9L-80 -16.7L-64.9 5.7L-63.3 7.7L-61.4 8.5L-28.4 17.3L-26.5 18.5L-25.6 20.5L-33.9 136.9L-34.8 137.2L-34.8 150.8L-35.2 151.6L-36 152L-49.9 152.1L-49.9 164.5L-39 165L48 164.9L48.1 163.8L48.8 162.3L100.5 -37.4L101.2 -40.8L101.6 -44.2L101.6 -48.4L101.3 -51L100.5 -55.1L99.7 -57.5L84.3 -91.3L67.6 -116.3L66.7 -117.3ZM-12.6 45.5L-11 45.3L-10 45.6L-9.3 46.1L-8.7 47L28.4 141L28.5 142.5L28.2 143.4L27.5 144.3L26.7 144.8L26 145L16.2 145L16 144.7L16 142.2L15.8 142L12.1 142.1L12 144.7L11.7 145L-7.7 145L-8 144.8L-8 142.2L-8.2 142L-11.9 142.1L-12 144.7L-12.2 145L-18.7 145L-20.3 144.2L-21.1 142.8L-21.2 141.1L-14.5 48.2L-13.8 46.4ZM-0.2 -15.1L3 -14.8L5.4 -14.1L8.4 -12.5L10.2 -11.1L12.2 -9L13.6 -6.6L14.7 -3.8L15.1 -1.2L15.1 1.4L14.7 3.9L13.7 6.5L12 9.3L9.9 11.5L7.1 13.4L4.9 14.4L1.4 15.1L-2.1 15L-5.1 14.3L-8 12.8L-10.5 10.9L-12.1 9L-13.6 6.6L-14.6 3.7L-15.1 0.5L-14.9 -2.4L-13.9 -5.7L-12.2 -8.8L-10.6 -10.7L-8.6 -12.3L-6.3 -13.7L-4 -14.5ZM-65.9 -22.6L-53.8 -20.3L-56.2 -8.2L-68.2 -10.6ZM-47.9 -29.7L-46.8 -29.3L-46.1 -28L-46.5 -27L-47.7 -26.3L-48.4 -26.4L-49 -26.8L-49.5 -27.8L-49.4 -28.5L-48.6 -29.5ZM28.9 -38.1L30.4 -37.8L31.7 -36.8L33.5 -31.7L35.3 -27.9L37.4 -24.6L39.7 -21.6L42.7 -18.4L45.9 -15.7L48.4 -14L52.9 -11.6L59 -9.4L63.3 -8.6L67.8 -8.2L71.4 -8.3L75.8 -8.9L76.6 -8.7L77.6 -8.2L78.3 -7.4L78.7 -6.4L78.7 -5.4L42.7 134L42.3 135.2L41.8 136L40.6 136.8L39.7 137L38.1 136.6L37.3 135.9L36.8 135.2L-3.2 33.6L-3.2 32.4L-2.9 31.6L-1.5 30.3L-0.3 30L4 29.8L8.1 29L12.6 27.3L17.1 24.8L20.2 22.3L23.3 19L26 15.1L27.4 12.4L28.9 8.5L29.7 4.6L30 2L29.9 -3L29 -8L27.2 -12.8L25 -16.7L22.2 -20.2L20.1 -22.3L17.1 -24.7L16.4 -26.1L16.3 -27L16.6 -28.1L17.3 -28.9L27.2 -37.3ZM-23.2 -46.4L-22 -46.1L-21.3 -45.1L-21.5 -43.9L-22.7 -43.1L-23.9 -43.3L-24.6 -44.3L-24.3 -45.7ZM-11.2 -59.5L0.9 -57.2L-1.5 -45.1L-13.5 -47.5ZM72.7 -67.2L88.8 -43.6L89.6 -42.1L64.6 -25.3L63.1 -27.3L48.7 -48.6L47.7 -50.3ZM6.2 -71.2L18.3 -68.9L15.9 -56.9L3.9 -59.3ZM23.4 -77.8L24.6 -77.3L25.2 -76.2L24.9 -75.1L23.7 -74.4L22.6 -74.6L22.1 -75.2L21.8 -75.9L21.9 -76.6L22.2 -77.2ZM46 -93.3L47.2 -93.3L48.2 -92.5L48.4 -91.4L47.9 -90.6L47.4 -90.2L46.2 -90.1L45.2 -91L45.1 -92.2L45.4 -92.8ZM56.8 -105.3L68.8 -103L66.5 -91L54.5 -93.4Z",
  "rail": "M169.6 -212.9L169 -212.9L157.1 -204.7L166.6 -190.4L166.8 -189.9L166.5 -189.6L127.1 -163L126.2 -162.8L115.9 -155.9L115.6 -155.3L-6.2 -73.1L-6.5 -72.7L-5.8 -71.5L-5.9 -71.3L-6.9 -72.5L-7.3 -72.4L-183.2 46.3L-183.1 46.9L-158.3 83.7L-157.8 83.6L-148.2 77.1L-145.3 62.2L-145.1 61.7L185.5 -161.3L186.2 -161.4L188.4 -158.4L200.6 -166.6L200.5 -167ZM-122.8 27.2L-117.6 34.8L-117.5 35.4L-132.4 45.5L-134.8 46.9L-139.9 39.4L-140.1 38.7L-123.4 27.3ZM-89.7 4.8L-84.5 12.4L-84.3 13L-101.6 24.5L-106.8 16.9L-106.9 16.3L-90.2 4.9Z",
  "sled": "M236 -229.1L234.8 -230.3L233 -230.9L231.3 -230.8L229.8 -230.1L226.9 -228L223.8 -222.9L223.3 -222.4L140.1 -166.3L129 -162.8L129 -162.3L130.5 -160.1L130.2 -159.6L11.4 -79.5L9.4 -76.9L11.6 -73.5L12.1 -73.2L15 -74.1L51.8 -98.9L52.2 -98.7L54.9 -94.7L55.3 -94.7L230.1 -212.6L230.7 -213.3L228 -217.5L231.1 -219.8L231.7 -220.7L234.7 -222.7L235.9 -223.8L236.5 -224.7L236.9 -226.3L236.7 -227.6Z",
  "yoke": "M114.5 -180.3L110 -177.5L11.1 -110.7L10.6 -110.9L6.1 -117.4L-6.2 -109.1L-4.2 -105.9L23.3 -65.3L26.1 -67L35.7 -73.6L25.7 -88.5L25.6 -89.2L38.3 -97.8L38.4 -98.2L37.6 -99.7L110 -148.7L110.6 -148.8L113.3 -148.4L124.7 -156.1L123.9 -157.5L123.9 -157.9L127.7 -160.7ZM37.7 -125.1L50.2 -123.3L47.2 -111.1L34.8 -112.8ZM56 -137.5L68.4 -135.6L65.5 -123.4L53 -125.1Z",
  "bumper": "M73.5 -124.7L73.1 -124.6L21.5 -89.8L21.5 -89.3L34 -70.8L34.6 -70.8L86.2 -105.6L86.1 -106.2ZM76 -114.6L76.7 -114.5L77.3 -114.2L78 -112.9L77.6 -111.8L76.5 -111.1L75.2 -111.4L74.5 -112.5L74.7 -113.8L75.3 -114.3Z",
  "motorplate": "M13.8 -19.7L11.5 -21L8.8 -22.3L5.2 -23.4L2.5 -23.8L-1.2 -23.9L-5.5 -23.3L-8.7 -22.3L-13 -20.1L-73.4 19.3L-77.8 22.3L-81.8 25.9L-83.6 27L-85.6 27.8L-88 28.3L-104.6 28.3L-106.2 28.5L-108 29.1L-109.2 29.8L-111 31.2L-112.7 33.2L-113.9 33.3L-113.9 165L-48.5 165L-48.4 116.3L-48 113.9L-47.1 111.7L-25.7 81.9L-22.5 78.3L-20.2 75.1L20.5 12.7L22.7 8.1L23.6 5L24.1 1.4L23.9 -2.4L23 -7L21 -11.6L19.3 -14.3L17.2 -16.8ZM-68.4 77.2L-67.2 77.2L-66.4 78.2L-66.3 79.4L-67.2 80.3L-68.4 80.4L-69.4 79.6L-69.5 78.2ZM-24.2 51.6L-23 51.7L-22.3 52.3L-22 52.9L-22.1 54.1L-23.2 54.9L-24.5 54.8L-25.3 53.8L-25.1 52.5ZM-54.2 43.1L-52.2 43.1L-50.3 43.4L-48.6 44.1L-46.8 45.2L-45.8 46.2L-44.3 48.2L-43.3 50.5L-43 52.2L-43 54.4L-43.4 56.5L-44.3 58.4L-45.6 60.2L-47.7 61.9L-49 62.6L-50.7 63.2L-53 63.6L-55 63.4L-56.8 62.9L-58.2 62.2L-60 60.9L-61.3 59.5L-62.4 57.8L-63.2 55.4L-63.4 53.4L-62.8 49.8L-61.8 47.8L-60.7 46.3L-59.2 45L-57.6 44ZM-68.4 26.1L-67.2 26.2L-66.4 27.1L-66.3 28.3L-67.2 29.2L-68.4 29.3L-69.4 28.5L-69.5 27.1Z",
  "stand": "M37.7 60.3L31.9 50.2L30.7 49.2L29.1 48.7L27.9 48.7L26.6 49.2L12.1 57.5L10.7 57.6L6.1 56.9L4.3 56.3L-47.9 15.1L-48.6 14.3L-49 13.5L-49.4 9.1L-50.5 5.1L-51.8 2.4L-54 -0.7L-56.5 -3.2L-60.5 -5.7L-63.6 -6.9L-66.9 -7.5L-70.3 -7.6L-72.7 -7.3L-203.1 16L-205.7 17L-208.2 18.3L-210.5 20L-212.6 22L-214.4 24.5L-215.9 27.2L-216.8 29.8L-217.5 33.1L-217.6 36.6L-216.9 40.5L-215.7 43.9L-213.9 46.9L-212.4 48.8L-208.9 51.8L-204.9 53.9L-201.9 54.8L-198.9 55.3L-195.3 55.2L-185.7 53.5L-184 53.8L-149.3 82.9L-148.5 84.1L-148.3 85.5L-160 139.1L-160 164.9L-159.8 165.1L-47.1 165.1L-47 150L-46.5 148.5L6.7 83.1L8.4 81.7L36.4 65.5L37.4 64.6L38.1 63.2L38.2 62ZM-127.9 57.9L-125.7 57.2L-123.6 57.3L-121.8 58.1L-120 59.8L-76.5 132.9L-76.1 134.5L-76.1 135.6L-76.9 138.2L-79 140.2L-80.4 140.8L-82.1 141.1L-133.7 141.1L-135.6 140.7L-136.7 140.2L-138 139.2L-138.9 137.9L-139.5 136.3L-139.7 134.8L-131 62.5L-130 59.9L-129.2 58.9ZM-50.7 42.2L-49.4 42.2L-48.4 42.7L-25.3 60.9L-23.6 62.5L-23 64.1L-23.1 65.1L-23.7 66.2L-25.5 68L-26 70.3L-25.5 71.9L-20.8 80.3L-20.8 81.7L-21.7 83.1L-43.6 110.1L-44.7 110.9L-45.6 111.2L-47 111L-48.2 110.3L-48.9 108.9L-53.2 45.9L-53.1 44.5L-52.6 43.4L-52 42.7ZM-108.3 40L-106.2 39.3L-70.6 33L-69 33.1L-67.5 33.7L-66.2 34.6L-65.3 35.7L-64.5 37.2L-64.3 38.4L-64.3 39.6L-65.2 44.1L-65.2 46.3L-61 108.6L-61 110.4L-61.5 112.2L-62.6 113.8L-64.2 115L-66.7 115.7L-68.2 115.5L-70.3 114.6L-71.9 113.1L-110.3 48.8L-111.4 46.1L-111.2 43.8L-110.2 41.7Z",
  "wframe": "M-158.2 83.8L-175.9 57.5L-176.4 57.1L-182.7 61.4L-181.7 63.5L-185 66.4L-224.1 58.9L-226 58.7L-230.1 58.8L-232.9 59.2L-236.7 60.3L-240.6 62.2L-244.1 64.6L-247.1 67.6L-249.3 70.4L-250.9 73.3L-252.6 77.7L-253.4 82.1L-253.5 86L-253 89.9L-241.9 106.3L-239.5 107.7L-236.6 109L-232.9 110.1L-229.3 110.7L-219.4 125.1ZM-228.7 74.6L-226.3 74.6L-224.6 74.9L-222.9 75.6L-221.3 76.6L-220.1 77.8L-218.8 79.6L-217.8 81.9L-217.4 83.6L-217.4 85.9L-217.8 87.6L-218.9 90L-220.4 92L-222.9 93.7L-224.6 94.4L-226.4 94.8L-228.6 94.8L-234.6 93.6L-238.4 87.9L-237.3 81.8L-236 79L-234.6 77.4L-232.8 76L-230.7 75ZM-227.1 67.2L-227 67.4L-227.4 67.7L-229.7 67.8L-233.2 68.6L-235.6 69.7L-237.4 70.8L-239.3 72.4L-241.2 74.6L-242.8 77.2L-243.6 79L-244.5 83.6L-244.5 85.8L-244.1 88.7L-236.2 100.6L-236.4 100.8L-238.8 100.3L-239.4 99.9L-246.2 89.6L-244.6 80.7L-243.9 78.4L-242.8 76.2L-241 73.5L-237.7 70.4L-235.7 69.2L-232.3 67.8L-229.5 67.3Z",
  "box": "M-181.4 107.2L-181.3 165L-53.7 165L-52 163.6L-52 153.6L-53.6 152.1L-57.2 152L-57.5 151.8L-57.6 107.1Z",
  "computer": "M-43.1 143.2L-43.2 164.8L-43 165L47.1 165L47.3 164.8L47.3 143.2L47.1 143L39.4 142.9L39.2 130.1L-35 130.1L-35.2 142.9Z",
  "dart": "M139.2 -206.2L138.4 -206.4L126.4 -205.5L124.5 -204.7L121.1 -201.5L119.2 -201.2L118.7 -200.8L117.8 -200.8L114.2 -198.5L113.4 -198.8L111.3 -202L110.3 -202.3L109.4 -202.2L99.5 -195.5L99 -194.8L98.6 -193.4L97.7 -193.2L2.1 -128.7L1.7 -127.9L2.5 -126.4L1.1 -126.3L0.7 -125.8L0.9 -125.3L15.7 -103.1L19.4 -98L21.1 -96.7L22.7 -96L25.2 -96.3L26.4 -94.9L27.7 -95.3L138.3 -169.9L138.6 -171L139.6 -171.3L149.9 -189.8L149.7 -190.6Z",
  "bar": "M-55.8 5.5L-57 3.5L-58.6 1.7L-61.5 -0.6L-65.4 -2.2L-68.1 -2.6L-70.1 -2.6L-199.6 20.4L-202.3 21L-204.4 21.9L-207.6 24.1L-209.9 26.7L-231.8 62.5L-233.5 63.7L-237.5 65.3L-240.6 67.2L-243.7 70.1L-246.3 73.7L-248.3 78.2L-249.3 83.5L-249.3 85.9L-248.9 88.6L-248.3 91.1L-247.3 93.8L-245.8 96.5L-244.5 98.3L-242.2 100.8L-238.5 103.5L-235.2 105L-232.2 105.9L-230.1 106.3L-225.9 106.4L-221.7 105.6L-218.3 104.4L-216 103.1L-212.5 100.4L-210.1 97.6L-208.2 94.7L-206.8 91.1L-206 87.7L-205.8 83.5L-206.2 79.7L-205.8 77.9L-189.1 50.4L-187.6 49.1L-185.7 48.4L-65 26.8L-61.9 25.6L-59.1 23.6L-57.3 21.6L-55.6 19L-54.5 15.6L-54.1 11.8L-54.7 8.4ZM-228 69.4L-225.2 69.6L-222.6 70.2L-220.2 71.3L-217.5 73.2L-215.4 75.5L-214.1 77.5L-212.8 80.8L-212.3 83.8L-212.4 86.6L-213.2 90L-214.6 92.8L-216.5 95.2L-218.2 96.7L-220.4 98.2L-223.3 99.3L-226.3 99.9L-228.8 99.9L-231.8 99.3L-234.3 98.4L-237.3 96.4L-239.3 94.4L-241 91.9L-242.1 89.2L-242.8 85.7L-242.7 82.7L-241.9 79.6L-240.4 76.5L-238.9 74.5L-236.8 72.5L-234.2 70.9L-230.7 69.7ZM-197.6 33.6L-196.5 34L-195.9 35.2L-196.3 36.4L-197.3 37L-198 36.9L-198.8 36.5L-199.3 35.3L-198.8 34.1ZM-69.6 10.7L-68.4 10.9L-67.8 11.4L-67.5 12L-67.6 13.1L-68.7 14L-69.9 13.9L-70.8 12.8L-70.5 11.5Z",
  "gearbox": "M-184.8 9.7L-184.8 47.5L-91 47.6L-90.8 48L-91.5 53.3L-91.4 58.2L-90.5 63.4L-89.3 67.4L-87.1 72.2L-84.6 76.2L-82.4 78.9L-77.3 83.7L-78.5 86.4L-78.5 88.7L-77.5 90.5L-76.6 91.2L-75.4 91.8L-73.8 92L-71.8 91.3L-70.8 90.5L-69.3 88.2L-65.7 89.4L-62.4 90.2L-57.6 90.8L-54.1 90.8L-47.5 89.8L-41.6 87.8L-38.7 86.4L-34.7 83.9L-30.1 79.9L-27.9 77.4L-25.9 74.7L-24.1 71.6L-22.5 68.3L-22.1 68.2L-19.8 68.7L-18.1 68.3L-16.6 67.5L-15.3 65.5L-15.2 63.6L-15.9 61.6L-17.5 60.2L-20.2 59.2L-20.1 56.6L-20.2 52.2L-21.2 46.1L-22 43.4L-23.3 40.3L-24.8 37.4L-27.1 33.8L-29.6 30.8L-31.3 29.1L-35.3 25.8L-39.1 23.5L-44.7 21.1L-48 20.2L-53 19.4L-53.3 13.6L-84.6 13.6L-84.8 13.4L-84.9 9.8L-85.1 9.6ZM-74.4 85.9L-73.3 86.2L-72.6 87.3L-72.9 88.5L-74.1 89.1L-75.3 88.6L-75.8 87.5L-75.3 86.4ZM-20.1 62.6L-18.9 62.7L-18.1 63.7L-18.2 64.8L-19.2 65.6L-20.5 65.5L-21.2 64.5L-20.9 63.2Z",
  "pinion": "M-0.5 -22.5L-0.8 -22.2L-1.5 -20.8L-2 -19.2L-2 -17.6L-2.3 -17L-2.7 -16.7L-3.5 -16.5L-3.9 -16.5L-4.5 -16.8L-5 -17.2L-5.5 -18.5L-6.3 -19.6L-7.2 -20.5L-8 -21L-8.8 -20.7L-9.2 -20.4L-9.4 -18.9L-9.3 -17.8L-9.1 -16.7L-8.7 -15.7L-8.6 -15L-8.9 -14.3L-9.5 -13.9L-10 -13.7L-10.7 -13.8L-11.2 -14.1L-12.1 -14.9L-13 -15.5L-15.2 -16.4L-15.5 -16.3L-16.2 -15.5L-16.4 -15.2L-15.5 -12.9L-14.9 -12L-14.1 -11.2L-13.7 -10.7L-13.7 -10.4L-13.7 -9.8L-14.2 -9L-14.6 -8.7L-15 -8.6L-15.7 -8.7L-16.9 -9.2L-17.7 -9.3L-18.9 -9.4L-20.5 -9.2L-21 -8L-21 -7.8L-20 -6.7L-19.1 -5.9L-18.4 -5.4L-17.6 -5.1L-17 -4.8L-16.6 -4.3L-16.5 -3.9L-16.5 -3.5L-16.7 -2.7L-17.2 -2.2L-17.8 -2L-19.1 -2L-20 -1.8L-21.5 -1.2L-22.4 -0.7L-22.5 0.6L-22.3 0.8L-21.5 1.3L-20 1.8L-19.2 2L-17.6 2.1L-17.1 2.3L-16.7 2.8L-16.5 4L-16.8 4.7L-17.2 5L-18.2 5.4L-19 5.9L-20.4 7.2L-21 8L-20.5 9.2L-20.3 9.3L-19 9.5L-17.7 9.4L-16.7 9.1L-15.7 8.7L-15 8.7L-14.3 9L-13.9 9.6L-13.7 10.1L-13.7 10.8L-14 11.2L-14.8 12L-15.5 13.1L-16.4 15.3L-16.3 15.5L-15.5 16.3L-15.2 16.4L-13.6 15.9L-12.2 15.1L-11 14L-10.5 13.8L-9.8 13.8L-8.9 14.5L-8.6 15.1L-8.7 15.8L-9.1 17L-9.3 17.8L-9.4 19L-9.2 20.6L-8 21L-7.8 21L-7.2 20.5L-5.9 19.2L-5.5 18.5L-5 17.3L-4.5 16.8L-4 16.5L-3.2 16.6L-2.5 16.9L-2.1 17.4L-2 17.9L-2 19.2L-1.8 20.1L-1.5 21L-0.7 22.4L-0.5 22.5L0.6 22.5L0.8 22.4L1.2 21.8L1.8 20.1L2 19.2L2 18L2.2 17.4L2.9 16.7L4 16.5L4.6 16.8L5 17.2L5.4 18.3L6.2 19.5L7.2 20.5L8 21L9.2 20.6L9.3 20.5L9.5 19L9.4 17.9L9.2 17L8.7 15.5L8.7 14.9L9.1 14.3L10 13.8L10.6 13.8L11.3 14.1L12.3 15.1L13 15.5L15.3 16.4L15.6 16.3L16.3 15.6L16.4 15.3L15.9 13.8L15.1 12.3L14 11.1L13.8 10.5L13.8 9.9L14.5 8.9L15.1 8.7L16 8.8L16.8 9.1L17.8 9.4L19 9.5L20.6 9.2L21 8.1L21 7.8L20.5 7.2L19.3 6L18.6 5.6L17.6 5.2L17 4.8L16.6 4.2L16.6 3.3L16.9 2.6L17.4 2.2L17.8 2L19.3 2L20.1 1.8L21 1.5L22.4 0.8L22.5 0.6L22.5 -0.5L22.4 -0.7L21.8 -1.1L20.1 -1.8L19.3 -2L18 -2L17.4 -2.1L17 -2.4L16.7 -2.8L16.5 -3.9L16.8 -4.5L17.5 -5L18.5 -5.4L19.5 -6.2L20.5 -7.2L21.1 -8L20.6 -9.1L20.5 -9.2L19 -9.4L17.8 -9.3L17 -9.1L15.5 -8.6L14.8 -8.7L14.2 -9.1L13.8 -9.9L13.8 -10.5L14.1 -11.2L15 -12L15.6 -13L16.4 -15.2L16.3 -15.5L15.6 -16.2L15.3 -16.4L13.1 -15.5L12.3 -15L11.5 -14.2L10.8 -13.8L10.5 -13.7L9.8 -13.8L9 -14.4L8.7 -15L8.8 -15.9L9.2 -16.8L9.4 -17.8L9.5 -19L9.2 -20.5L8.1 -21L7.8 -20.9L7.2 -20.4L5.9 -19L5.5 -18.4L5.2 -17.5L4.8 -17L4.3 -16.5L3.5 -16.5L2.6 -16.8L2.2 -17.3L2 -17.8L2 -19.2L1.8 -20L1.5 -21L0.8 -22.3L0.6 -22.5ZM-0.4 -10.2L1.8 -10L3.5 -9.6L5.3 -8.7L6.8 -7.6L8.3 -6L9.2 -4.5L9.8 -2.8L10.3 -0.4L10.1 1.7L9.6 3.5L8.8 5.3L7.5 7L5.8 8.4L4.5 9.2L2.8 9.8L0.5 10.2L-1.6 10.1L-3.4 9.6L-5.4 8.7L-7.1 7.3L-8.5 5.6L-9.3 4.1L-9.9 2.2L-10.2 0.4L-10.1 -1.2L-9.6 -3.4L-8.6 -5.3L-7.5 -6.9L-5.7 -8.4L-4 -9.3L-2.5 -9.9Z",
  "main": "M-0.7 -57.5L-0.8 -57.4L-1.6 -55.7L-2.5 -52.3L-2.9 -51.9L-3.3 -51.8L-4.2 -51.7L-4.9 -52.2L-6.3 -55.4L-7.2 -56.8L-7.5 -57L-8.8 -56.8L-9 -56.7L-9.7 -53.9L-9.9 -51.5L-10.2 -51L-10.9 -50.7L-11.7 -50.6L-12.4 -51L-13.8 -53.4L-15.3 -55.3L-15.5 -55.4L-16.9 -54.9L-17.1 -54L-17.2 -52.2L-17.2 -49.6L-17.5 -48.8L-18.5 -48.4L-19 -48.5L-19.4 -48.7L-21.3 -51L-23 -52.5L-23.2 -52.5L-24.2 -52.1L-24.6 -51.8L-24.6 -50.4L-24.5 -48.8L-24 -46.5L-24.2 -46L-24.5 -45.7L-25.5 -45.2L-26.1 -45.4L-28.6 -47.6L-30.1 -48.6L-30.4 -48.7L-31.6 -48L-31.8 -47.8L-31.3 -45.3L-30.4 -42.5L-30.6 -42L-31.1 -41.5L-31.8 -41.1L-32.4 -41.2L-35 -43L-37 -43.9L-38.2 -42.9L-38.1 -42.5L-37.6 -41L-36.2 -37.8L-36.3 -37.1L-37 -36.4L-37.4 -36.2L-38 -36.2L-39.2 -36.9L-41.5 -37.9L-42.8 -38.2L-43 -38.1L-43.9 -37.1L-43.9 -36.8L-42.9 -34.9L-41.2 -32.4L-41.1 -31.7L-41.8 -30.8L-42.5 -30.4L-45.3 -31.3L-47.9 -31.7L-48.7 -30.5L-48.7 -30.2L-47.3 -28.2L-45.4 -26.2L-45.2 -25.7L-45.4 -25L-45.9 -24.3L-46.5 -24L-50.4 -24.6L-51.8 -24.6L-52 -24.4L-52.5 -23.3L-52.6 -23L-50.9 -21.2L-48.8 -19.6L-48.5 -19.2L-48.4 -18.5L-48.8 -17.6L-49.4 -17.2L-49.8 -17.1L-52.3 -17.2L-54 -17.1L-54.9 -16.9L-55.4 -15.5L-55.3 -15.3L-52.9 -13.4L-51.1 -12.4L-50.6 -11.8L-50.7 -10.9L-51 -10.2L-51.5 -9.9L-54.3 -9.6L-56.7 -9L-56.8 -8.7L-57 -7.4L-56.8 -7.2L-55.4 -6.3L-53.6 -5.5L-52.3 -5L-51.8 -4.5L-51.7 -3.7L-51.8 -3L-52.3 -2.5L-54.6 -1.9L-55.9 -1.5L-57.4 -0.8L-57.5 -0.7L-57.5 0.8L-57.4 0.9L-55.7 1.6L-52.3 2.6L-51.8 3.1L-51.7 3.8L-51.8 4.6L-52.2 5L-55.2 6.3L-56.3 6.9L-57 7.5L-56.8 8.8L-56.7 9L-53.8 9.8L-51.5 10L-51 10.2L-50.7 11L-50.6 11.8L-50.9 12.3L-53.5 13.9L-55.2 15.3L-55.3 15.5L-54.9 16.9L-54.5 17.1L-52.3 17.3L-49.5 17.3L-48.8 17.7L-48.4 18.5L-48.5 19L-48.7 19.5L-50.5 21L-51.9 22.3L-52.5 23L-52.5 23.4L-52 24.5L-51.8 24.7L-49.5 24.6L-46.5 24.1L-45.9 24.4L-45.6 24.8L-45.2 25.5L-45.4 26.2L-47.9 29.1L-48.6 30.2L-48.7 30.5L-48 31.7L-47.8 31.8L-45.3 31.3L-42.6 30.5L-42 30.6L-41.4 31.2L-41.1 32L-41.3 32.5L-42.9 35L-43.9 37L-43.8 37.2L-42.9 38.2L-42.5 38.2L-40.9 37.7L-37.8 36.3L-37.2 36.3L-36.4 37L-36.2 37.5L-36.2 38L-37.7 41.2L-38.2 42.8L-38.1 43.1L-37.1 43.9L-36.8 44L-34.2 42.6L-32.5 41.3L-32 41.2L-31.7 41.2L-31.2 41.4L-30.7 41.9L-30.4 42.6L-31.3 45.4L-31.7 47.9L-30.5 48.8L-30.2 48.8L-28.2 47.4L-26.1 45.4L-25.5 45.3L-24.8 45.5L-24.3 46L-24 46.6L-24.4 48.5L-24.6 50.5L-24.6 51.9L-24.4 52.1L-23.2 52.6L-23 52.6L-22.5 52.2L-21.1 50.8L-19.6 48.9L-19.2 48.6L-18.5 48.5L-17.6 48.9L-17.2 49.5L-17.1 49.9L-17.2 51.1L-17.2 52.4L-17 54.7L-16.9 55L-15.5 55.4L-15.3 55.4L-13.6 53.2L-12.4 51.1L-11.8 50.7L-10.8 50.8L-10.2 51.1L-9.9 51.8L-9.7 54L-9 56.7L-8.8 56.8L-7.5 57L-7.2 56.8L-6.3 55.5L-4.9 52.3L-4.5 51.9L-3.6 51.8L-3 51.9L-2.5 52.4L-2 54.5L-0.9 57.4L-0.7 57.5L0.8 57.5L0.9 57.4L1.8 55.4L2.6 52.4L3.1 51.9L3.7 51.8L4.5 51.9L5 52.3L6.2 55.2L7.2 56.8L7.5 57L8.9 56.8L9.1 56.7L9.7 54.3L10 51.5L10.3 51L10.9 50.8L11.8 50.7L12.3 50.9L13.9 53.5L15.4 55.4L15.5 55.4L16.9 55L17.1 54.6L17.3 52.4L17.3 49.5L17.7 48.8L18.5 48.5L19 48.5L19.5 48.8L21.1 50.8L22.4 52L23.1 52.6L23.4 52.6L24.5 52L24.7 51.8L24.6 49.6L24.1 46.6L24.4 46L24.8 45.6L25.5 45.3L26.2 45.5L27.5 46.8L29.1 48L30.2 48.8L30.5 48.8L31.7 48L31.8 47.8L31.3 45.4L30.5 42.7L30.6 42L31.2 41.5L31.9 41.2L32.5 41.3L34.7 42.8L36.9 44L37.2 43.9L38.2 43L38.2 42.5L37.5 40.6L36.3 37.9L36.3 37.2L37 36.4L37.4 36.3L38 36.3L41.1 37.7L42.8 38.3L43.1 38.2L43.9 37.2L44 36.9L42.8 34.7L41.3 32.5L41.2 32L41.2 31.8L41.5 31.2L42 30.7L42.7 30.5L45.4 31.3L47.9 31.8L48.7 30.8L48.8 30.3L47.3 28.2L45.4 26.1L45.3 25.5L45.7 24.7L46.1 24.3L46.6 24.1L48.5 24.5L50.5 24.7L51.8 24.7L52.1 24.5L52.6 23.1L51 21.3L48.8 19.6L48.6 19.2L48.5 18.5L48.8 17.8L49.5 17.3L53.4 17.2L54.8 17.1L55 16.8L55.4 15.6L55.3 15.3L53.2 13.6L51.1 12.4L50.7 11.8L50.8 10.9L51.1 10.2L51.6 10L54.7 9.6L56.7 9.1L56.8 8.9L57 7.5L56.8 7.2L55.5 6.4L52.3 5L51.9 4.5L51.8 3.7L51.9 3.1L52.4 2.6L54.5 2.1L57.4 0.9L57.5 0.8L57.5 -0.7L57.4 -0.9L55.4 -1.7L52.4 -2.5L51.9 -3L51.8 -3.6L51.8 -4.2L52.2 -4.9L55.2 -6.2L56.8 -7.1L57 -7.5L56.8 -8.8L56.7 -9L54.4 -9.6L51.5 -9.9L51 -10.2L50.8 -10.8L50.7 -11.8L51.1 -12.4L53.6 -13.9L55.4 -15.3L55.4 -15.5L55 -16.9L54.8 -17L52.4 -17.2L49.7 -17.2L48.9 -17.5L48.5 -18.5L48.6 -19.1L48.9 -19.5L50.7 -21L52 -22.2L52.6 -23L52.6 -23.3L52.1 -24.4L51.9 -24.6L49.6 -24.5L46.8 -24L46.2 -24.1L45.8 -24.5L45.3 -25.4L45.3 -25.8L45.5 -26.2L47.7 -28.6L48.4 -29.5L48.8 -30.4L48.1 -31.6L47.8 -31.8L45.4 -31.3L42.6 -30.4L42 -30.6L41.5 -31.1L41.2 -31.8L41.3 -32.4L43 -34.8L44 -36.9L43.8 -37.2L43 -38.2L42.5 -38.1L40.7 -37.5L37.8 -36.2L37.2 -36.3L36.4 -37L36.3 -37.3L36.3 -38L37.7 -40.9L38.3 -42.7L38.2 -43L37.2 -43.9L36.9 -43.9L34.6 -42.7L32.6 -41.3L32 -41.1L31.8 -41.2L30.8 -41.8L30.6 -42.2L30.5 -42.6L31.3 -45.3L31.8 -47.9L30.8 -48.6L30.2 -48.7L28.3 -47.3L26.2 -45.4L25.8 -45.2L25.2 -45.3L24.4 -45.8L24.1 -46.5L24.5 -48.5L24.7 -50.4L24.7 -51.8L24.5 -52L23.1 -52.6L21.3 -50.9L19.7 -48.8L19.2 -48.5L18.5 -48.4L17.8 -48.7L17.4 -49.1L17.3 -49.4L17.3 -52.3L17.1 -54.5L16.9 -54.9L15.5 -55.3L15.4 -55.3L14 -53.6L12.4 -51L11.8 -50.6L11 -50.7L10.2 -51L10 -51.5L9.7 -54.2L9 -56.7L8.8 -56.8L7.5 -57L7.2 -56.8L6.3 -55.2L5 -52.2L4.5 -51.8L3.8 -51.7L3.1 -51.8L2.6 -52.3L2.1 -54.4L1.5 -56L0.9 -57.4L0.8 -57.5ZM-5.3 -11.1L-5 -11.2L5.1 -11.2L6.1 -10.7L6.8 -10.3L7.3 -9.8L12.3 -1.2L12.4 -0.5L12.4 0.6L12.2 1.2L7.3 9.9L6.8 10.3L6.1 10.8L5.1 11.2L-5 11.2L-5.9 10.9L-7.2 10L-12.1 1.3L-12.3 0.7L-12.3 -0.6L-12 -1.5L-7.2 -9.9L-6.4 -10.5Z",
  "drive": "M-4.8 -34.6L-5 -34.5L-5.2 -33.9L-5.7 -32L-5.8 -30L-5.7 -29.2L-6 -28.8L-8 -28.2L-8.3 -28.3L-8.5 -28.5L-9 -29.8L-9.9 -31.2L-11.2 -32.7L-11.6 -32.9L-11.8 -32.9L-13 -32.5L-13.1 -32.3L-13.2 -30.9L-13.2 -29.2L-12.9 -27.9L-12.5 -26.8L-12.7 -26.4L-14.6 -25.5L-14.8 -25.5L-15.2 -25.9L-15.8 -26.7L-16.7 -27.6L-19 -29.1L-19.5 -29L-20.4 -28.4L-20.5 -28.1L-20.3 -27.2L-19.9 -25.4L-19.3 -24.1L-18.6 -23L-18.7 -22.6L-20.1 -21.4L-20.4 -21.2L-20.7 -21.3L-21.9 -22.3L-24 -23.3L-25.5 -23.7L-25.7 -23.6L-26.6 -22.7L-26.6 -22.3L-25.8 -20.7L-25.3 -19.8L-24.6 -18.9L-23.7 -18.1L-23.5 -17.8L-23.7 -17.2L-24.8 -15.7L-25.2 -15.7L-26.5 -16.3L-28.4 -16.8L-30.5 -16.9L-30.7 -16.8L-31.2 -15.7L-31.2 -15.4L-30 -13.9L-29 -12.9L-28 -12.2L-27.2 -11.8L-27.1 -11.6L-27.1 -11.3L-27.7 -9.5L-28.1 -9.2L-29.6 -9.5L-31.5 -9.5L-33.1 -9.3L-33.8 -9L-34.1 -7.7L-34 -7.4L-32.7 -6.4L-31.8 -5.9L-30.5 -5.3L-29.3 -5L-29.1 -4.7L-29 -4.4L-29.2 -2.9L-29.3 -2.4L-29.7 -2.1L-30.8 -2.2L-31.9 -2L-33 -1.6L-34.7 -0.9L-35 -0.7L-35 0.7L-34.8 0.9L-33.7 1.4L-32 2L-31 2.2L-29.5 2.3L-29.3 2.5L-29.2 2.9L-29 4.6L-29.1 4.8L-29.3 5L-30.6 5.4L-32.2 6.2L-34 7.5L-34.1 7.8L-33.8 9.1L-33.7 9.2L-32.2 9.5L-30.7 9.6L-29.5 9.6L-28.6 9.3L-28 9.3L-27.8 9.6L-27.1 11.5L-27.2 11.8L-29 12.9L-30 14L-31.2 15.5L-31.2 15.8L-30.6 16.9L-29.7 17L-27.7 16.7L-26.5 16.4L-25.1 15.7L-24.7 15.9L-23.5 17.6L-23.5 17.8L-23.7 18.1L-24.6 19L-25.4 20.1L-26.6 22.5L-26.6 22.8L-25.7 23.8L-25 23.7L-23.1 23L-22 22.4L-20.6 21.3L-20.1 21.4L-18.6 22.8L-18.6 23L-18.6 23.3L-19.3 24.2L-19.9 25.6L-20.5 28.1L-20.5 28.3L-20.3 28.5L-19.2 29.2L-18.7 29L-16.7 27.7L-16 27L-15.1 25.8L-14.8 25.6L-14.5 25.6L-13 26.4L-12.6 26.7L-12.5 27L-13 28.3L-13.2 29.3L-13.2 31L-13.1 32.4L-11.7 33L-11.5 32.9L-9.7 31.1L-8.8 29.6L-8.6 28.8L-8.2 28.4L-7.9 28.3L-6 28.8L-5.7 29.3L-5.8 30.1L-5.7 31.9L-5.1 34.4L-4.9 34.7L-3.7 34.8L-3.3 34.7L-2.2 32.8L-1.7 31.4L-1.4 29.9L-1.2 29.6L-1 29.4L1.2 29.4L1.5 29.8L1.6 30.8L1.9 32.1L2.9 34.1L3.5 34.8L4.4 34.8L5 34.6L5.4 33.6L5.9 31.3L5.9 30.1L5.8 29.2L6 28.8L8 28.3L8.3 28.4L8.6 28.7L8.9 29.6L9.9 31.1L11.5 32.9L11.8 33L13.1 32.5L13.3 31.9L13.3 31.1L13.3 29.3L13 28L12.6 27.2L12.6 26.8L12.9 26.4L14.3 25.7L14.7 25.6L15 25.6L16 26.9L16.8 27.6L18 28.6L19.1 29.2L19.5 29.1L20.5 28.4L20.5 27.6L20 25.6L19.4 24.2L18.8 23.4L18.6 23.1L18.8 22.6L20.3 21.4L20.8 21.3L22.3 22.5L24.1 23.3L25.5 23.8L25.8 23.7L26.6 22.8L26.7 22.5L25.8 20.6L24.6 18.8L23.7 18.1L23.6 17.6L24.8 15.9L25.2 15.7L26.1 16.2L27.2 16.6L28.9 16.9L30.6 16.9L31.3 15.8L31.3 15.5L30.1 14L29.1 13L28.4 12.5L27.3 11.8L27.1 11.5L27.8 9.6L28.3 9.2L29.5 9.6L30.8 9.6L32.3 9.5L33.7 9.2L33.9 8.9L34.2 7.8L34 7.5L33.5 7L31.7 5.8L30.5 5.3L29.5 5.1L29.2 4.9L29.1 4.5L29.4 2.5L29.7 2.2L31 2.2L32.3 1.9L33.8 1.4L34.9 0.9L35 0.7L35 -0.6L34.8 -0.9L33.7 -1.4L32.3 -1.9L31 -2.2L29.8 -2.1L29.5 -2.2L29.3 -2.8L29.1 -4.6L29.4 -5L30.6 -5.3L31.9 -5.9L34 -7.4L34.2 -7.7L33.9 -8.9L33.7 -9.1L31.5 -9.5L29.7 -9.5L28.3 -9.2L27.9 -9.4L27.1 -11.3L27.2 -11.7L27.4 -11.9L28.1 -12.2L29.3 -13.1L30.1 -13.9L31.1 -15.2L31.3 -15.6L30.7 -16.8L30.5 -16.9L29 -16.9L27 -16.5L25.1 -15.7L24.8 -15.9L23.8 -17.2L23.6 -17.6L23.6 -17.9L24.7 -18.9L25.8 -20.5L26.7 -22.4L26.6 -22.7L25.8 -23.6L25.6 -23.7L25.1 -23.6L22.8 -22.7L22 -22.3L20.6 -21.2L20.2 -21.3L18.7 -22.7L18.6 -22.9L18.7 -23.2L19.3 -24.1L19.7 -24.7L20.3 -26.9L20.5 -28.2L20.4 -28.4L19.4 -29.1L19.2 -29.1L18 -28.5L16.6 -27.4L15.7 -26.5L15.1 -25.6L14.7 -25.5L13 -26.3L12.6 -26.7L12.6 -27.1L13.1 -28.2L13.3 -30L13.3 -31.8L13.2 -32.4L13 -32.5L11.8 -32.9L11.4 -32.7L10.5 -31.9L9.4 -30.4L8.9 -29.5L8.5 -28.4L8.3 -28.3L7.9 -28.3L6.2 -28.7L5.8 -28.9L5.8 -29.2L5.9 -30L5.9 -31.3L5.5 -33.2L5.1 -34.4L4.9 -34.6L3.5 -34.8L2.8 -33.8L2 -32.1L1.6 -30.8L1.5 -30.1L1.4 -29.5L1 -29.3L-0.8 -29.3L-1.3 -29.6L-1.5 -29.9L-1.5 -30.6L-1.8 -31.8L-2.4 -33.2L-3.4 -34.7L-3.5 -34.8ZM-1.3 -18.9L2.1 -18.9L5.5 -18.2L7.1 -17.6L8.8 -16.9L10.8 -15.7L12.2 -14.6L14.3 -12.5L15.6 -10.8L16.9 -8.7L17.7 -7L18.3 -5.3L18.8 -2.9L19 -0.9L19 1L18.9 2.4L18.6 4.3L18.1 6.1L17.4 7.8L16.5 9.5L15.3 11.4L13.2 13.8L11.5 15.2L9.9 16.3L8.3 17.2L6.6 17.9L5 18.4L2.8 18.8L0.5 19.1L-1.5 19L-3.1 18.8L-4.7 18.4L-6.6 17.8L-8 17.3L-10.2 16.1L-13 13.9L-15.2 11.4L-16.1 10.1L-17 8.5L-17.8 6.6L-18.3 5.1L-18.7 3L-19 1L-19 -0.9L-18.8 -2.4L-18.5 -4.2L-18 -5.9L-17 -8.5L-16.3 -9.7L-15.2 -11.3L-14.2 -12.5L-12.7 -14L-11 -15.5L-7.8 -17.3L-4.9 -18.3L-3.1 -18.7Z",
  "i1": "M-3.5 -34.8L-4.8 -34.6L-5 -34.4L-5.7 -31.9L-5.8 -29.8L-5.9 -29.4L-6.3 -28.8L-6.9 -28.5L-7.5 -28.4L-8.3 -28.7L-9.7 -30.9L-10.3 -31.7L-11.6 -32.9L-11.8 -32.9L-13.1 -32.4L-13.2 -31.9L-13.2 -30.1L-13.1 -28.7L-12.8 -27.2L-13 -26.4L-13.8 -25.9L-14.4 -25.7L-15 -25.9L-16.5 -27.5L-18.1 -28.6L-19 -29.1L-19.3 -29.1L-20.2 -28.5L-20.5 -28.2L-20.2 -26.7L-19.9 -25.4L-19.1 -23.9L-18.9 -23.2L-18.9 -22.8L-19.2 -22.1L-19.8 -21.6L-20.2 -21.5L-20.8 -21.6L-22.8 -22.7L-24.5 -23.5L-25.5 -23.7L-26 -23.4L-26.6 -22.7L-26.6 -22.4L-25.6 -20.2L-23.9 -18L-23.8 -17.7L-23.9 -17.2L-24.5 -16.3L-24.8 -16.1L-25.2 -15.9L-26.9 -16.5L-28.4 -16.8L-29.9 -16.9L-30.5 -16.9L-30.7 -16.8L-31.3 -15.6L-31.2 -15.4L-30.1 -13.9L-29.4 -13.2L-27.7 -11.9L-27.3 -11.3L-27.3 -10.8L-27.7 -9.9L-28.4 -9.4L-28.8 -9.4L-29.6 -9.5L-31.5 -9.5L-33.1 -9.3L-33.8 -9L-34.1 -7.7L-34 -7.5L-33.1 -6.7L-32 -6L-29.6 -4.9L-29.2 -4.2L-29.1 -3.5L-29.3 -2.8L-29.9 -2.3L-32.4 -1.8L-34 -1.2L-34.9 -0.8L-35 -0.6L-35 0.7L-34.9 0.9L-34 1.3L-32.5 1.9L-29.9 2.4L-29.6 2.6L-29.3 3L-29.1 4.1L-29.2 4.4L-29.5 4.8L-30 5.1L-31.1 5.6L-32.4 6.3L-34 7.6L-34.1 7.8L-33.8 9.1L-33.7 9.2L-32.6 9.4L-30.8 9.6L-28.4 9.5L-28 9.7L-27.6 10L-27.2 11.1L-27.5 11.7L-27.8 12.1L-28.8 12.8L-29.8 13.6L-31.2 15.4L-31.2 15.8L-30.7 16.8L-30.5 17L-28.3 16.8L-27 16.6L-25.5 16.1L-24.8 16.1L-24.5 16.3L-24.1 16.8L-23.8 17.3L-24 18.2L-25.4 20.1L-26.2 21.4L-26.6 22.6L-26.6 22.8L-25.8 23.7L-25.5 23.8L-25 23.7L-23.1 23L-20.7 21.6L-20.2 21.6L-19.8 21.7L-19.2 22.2L-18.9 22.7L-18.9 23.3L-20 25.9L-20.5 28.1L-20.4 28.4L-19.4 29.1L-19 29.2L-17 27.9L-15 26L-14.4 25.8L-13.7 26L-13 26.5L-12.8 27.3L-13.2 29.2L-13.2 30.1L-13.1 32.4L-11.7 33L-11.5 32.9L-10.5 31.9L-9.1 30.1L-8.6 29.2L-8.2 28.8L-7.8 28.5L-6.8 28.6L-6.2 29L-5.9 29.6L-5.8 31.3L-5.7 32.3L-5 34.6L-4.8 34.7L-3.8 34.8L-3.3 34.7L-2.5 33.5L-1.8 31.8L-1.2 30L-0.9 29.6L-0.5 29.4L0.6 29.5L1 29.7L1.4 30.2L2.1 32.4L2.6 33.6L3.3 34.7L3.8 34.8L4.9 34.7L5.1 34.5L5.8 31.8L5.9 29.6L6.3 28.9L6.9 28.6L7.8 28.5L8.4 28.8L9.8 31L10.6 32L11.5 32.9L11.8 33L13 32.6L13.2 32.3L13.3 30.1L13.2 28.8L12.8 27.3L13.1 26.4L13.6 26.1L14.4 25.8L15 25.9L15.4 26.3L15.9 26.8L16.9 27.8L19.1 29.2L19.5 29.1L20.4 28.5L20.5 28.1L20.2 26.4L19.8 25L19.1 23.8L19 23.2L19 22.8L19.1 22.4L20 21.7L20.5 21.6L21.1 21.7L22.5 22.6L25 23.7L25.7 23.8L26.2 23.3L26.6 22.8L26.7 22.5L25.7 20.3L24 18.1L23.9 17.7L23.9 17.2L24.5 16.3L25.1 16.1L25.8 16.1L26.7 16.4L28.4 16.8L29.8 17L30.5 17L30.7 16.8L31.3 15.8L31.3 15.5L29.7 13.5L27.7 11.9L27.4 11.3L27.4 10.8L27.7 10L28.3 9.5L29.2 9.5L30.9 9.6L32.7 9.4L33.8 9.1L34.2 7.8L34 7.5L33 6.7L31.7 5.8L30 5.1L29.6 4.8L29.2 4.3L29.2 3.6L29.4 2.8L30 2.4L32.8 1.8L34.9 0.8L35 0.7L35 -0.6L34.8 -0.9L32.9 -1.7L32 -2L30 -2.3L29.5 -2.6L29.3 -3L29.2 -4.1L29.5 -4.7L30 -5.1L31.4 -5.6L32.7 -6.4L33.8 -7.2L34.2 -7.7L33.9 -8.9L33.7 -9.1L31.6 -9.5L29.8 -9.5L28.8 -9.4L27.9 -9.7L27.5 -10.4L27.3 -11L27.6 -11.7L29.5 -13.3L31.3 -15.4L31.3 -15.7L30.6 -16.9L30 -16.9L28 -16.7L25.3 -15.9L24.6 -16.2L24 -17L23.9 -17.7L24 -18.1L25.2 -19.5L25.7 -20.4L26.7 -22.4L26.7 -22.7L25.9 -23.6L25.7 -23.7L25.4 -23.7L23.8 -23.2L22.5 -22.6L21.2 -21.7L20.8 -21.6L20.3 -21.5L19.9 -21.6L19.1 -22.4L19 -23.2L19.1 -23.7L19.6 -24.6L20.1 -26.1L20.5 -28L20.4 -28.4L19.4 -29.1L19.1 -29.1L17.3 -28L16.4 -27.3L15.5 -26.2L15 -25.9L14.5 -25.7L13.9 -25.9L13.2 -26.3L12.9 -26.7L12.8 -27.2L13.2 -28.7L13.3 -30.1L13.2 -32.4L11.8 -32.9L11.2 -32.6L9.8 -31L9.1 -30L8.6 -29L8.3 -28.7L7.6 -28.4L6.8 -28.6L6.2 -28.9L6 -29.4L5.9 -29.8L5.9 -31.4L5.6 -32.7L5.1 -34.4L4.8 -34.6L3.6 -34.8L3.4 -34.7L2.4 -33.2L1.9 -31.8L1.5 -30.3L1 -29.6L0.5 -29.4L-0.7 -29.4L-1.3 -30L-2 -32.3L-3 -34.2L-3.4 -34.7ZM-0.5 -10.2L1.8 -10.1L3.5 -9.6L5.3 -8.8L6.8 -7.6L8.2 -6.1L9.1 -4.8L9.8 -2.9L10.2 -1L10.2 1.1L9.8 3L9.4 4.3L8.9 5.2L7.8 6.7L6.8 7.8L5 9L3 9.9L0.8 10.3L-1.3 10.2L-3 9.8L-4.5 9.2L-5.8 8.4L-7.2 7.3L-8.1 6.2L-9.2 4.6L-9.8 3L-10.2 1.1L-10.2 -0.9L-10 -2.1L-9.6 -3.4L-9.3 -4.2L-8.7 -5.3L-7.3 -7.2L-5.9 -8.3L-4.4 -9.2L-2.8 -9.8Z",
  "i2": "M-3.5 -34.8L-4.8 -34.6L-5 -34.4L-5.7 -31.9L-5.8 -29.8L-5.9 -29.4L-6.3 -28.8L-6.9 -28.5L-7.5 -28.4L-8.3 -28.7L-9.7 -30.9L-10.3 -31.7L-11.6 -32.9L-11.8 -32.9L-13.1 -32.4L-13.2 -31.9L-13.2 -30.1L-13.1 -28.7L-12.8 -27.2L-13 -26.4L-13.8 -25.9L-14.4 -25.7L-15 -25.9L-16.5 -27.5L-18.1 -28.6L-19 -29.1L-19.3 -29.1L-20.2 -28.5L-20.5 -28.2L-20.2 -26.7L-19.9 -25.4L-19.1 -23.9L-18.9 -23.2L-18.9 -22.8L-19.2 -22.1L-19.8 -21.6L-20.2 -21.5L-20.8 -21.6L-22.8 -22.7L-24.5 -23.5L-25.5 -23.7L-26 -23.4L-26.6 -22.7L-26.6 -22.4L-25.6 -20.2L-23.9 -18L-23.8 -17.7L-23.9 -17.2L-24.5 -16.3L-24.8 -16.1L-25.2 -15.9L-26.9 -16.5L-28.4 -16.8L-29.9 -16.9L-30.5 -16.9L-30.7 -16.8L-31.3 -15.6L-31.2 -15.4L-30.1 -13.9L-29.4 -13.2L-27.7 -11.9L-27.3 -11.3L-27.3 -10.8L-27.7 -9.9L-28.4 -9.4L-28.8 -9.4L-29.6 -9.5L-31.5 -9.5L-33.1 -9.3L-33.8 -9L-34.1 -7.7L-34 -7.5L-33.1 -6.7L-32 -6L-29.6 -4.9L-29.2 -4.2L-29.1 -3.5L-29.3 -2.8L-29.9 -2.3L-32.4 -1.8L-34 -1.2L-34.9 -0.8L-35 -0.6L-35 0.7L-34.9 0.9L-34 1.3L-32.5 1.9L-29.9 2.4L-29.6 2.6L-29.3 3L-29.1 4.1L-29.2 4.4L-29.5 4.8L-30 5.1L-31.1 5.6L-32.4 6.3L-34 7.6L-34.1 7.8L-33.8 9.1L-33.7 9.2L-32.6 9.4L-30.8 9.6L-28.4 9.5L-28 9.7L-27.6 10L-27.2 11.1L-27.5 11.7L-27.8 12.1L-28.8 12.8L-29.8 13.6L-31.2 15.4L-31.2 15.8L-30.7 16.8L-30.5 17L-28.3 16.8L-27 16.6L-25.5 16.1L-24.8 16.1L-24.5 16.3L-24.1 16.8L-23.8 17.3L-24 18.2L-25.4 20.1L-26.2 21.4L-26.6 22.6L-26.6 22.8L-25.8 23.7L-25.5 23.8L-25 23.7L-23.1 23L-20.7 21.6L-20.2 21.6L-19.8 21.7L-19.2 22.2L-18.9 22.7L-18.9 23.3L-20 25.9L-20.5 28.1L-20.4 28.4L-19.4 29.1L-19 29.2L-17 27.9L-15 26L-14.4 25.8L-13.7 26L-13 26.5L-12.8 27.3L-13.2 29.2L-13.2 30.1L-13.1 32.4L-11.7 33L-11.5 32.9L-10.5 31.9L-9.1 30.1L-8.6 29.2L-8.2 28.8L-7.8 28.5L-6.8 28.6L-6.2 29L-5.9 29.6L-5.8 31.3L-5.7 32.3L-5 34.6L-4.8 34.7L-3.8 34.8L-3.3 34.7L-2.5 33.5L-1.8 31.8L-1.2 30L-0.9 29.6L-0.5 29.4L0.6 29.5L1 29.7L1.4 30.2L2.1 32.4L2.6 33.6L3.3 34.7L3.8 34.8L4.9 34.7L5.1 34.5L5.8 31.8L5.9 29.6L6.3 28.9L6.9 28.6L7.8 28.5L8.4 28.8L9.8 31L10.6 32L11.5 32.9L11.8 33L13 32.6L13.2 32.3L13.3 30.1L13.2 28.8L12.8 27.3L13.1 26.4L13.6 26.1L14.4 25.8L15 25.9L15.4 26.3L15.9 26.8L16.9 27.8L19.1 29.2L19.5 29.1L20.4 28.5L20.5 28.1L20.2 26.4L19.8 25L19.1 23.8L19 23.2L19 22.8L19.1 22.4L20 21.7L20.5 21.6L21.1 21.7L22.5 22.6L25 23.7L25.7 23.8L26.2 23.3L26.6 22.8L26.7 22.5L25.7 20.3L24 18.1L23.9 17.7L23.9 17.2L24.5 16.3L25.1 16.1L25.8 16.1L26.7 16.4L28.4 16.8L29.8 17L30.5 17L30.7 16.8L31.3 15.8L31.3 15.5L29.7 13.5L27.7 11.9L27.4 11.3L27.4 10.8L27.7 10L28.3 9.5L29.2 9.5L30.9 9.6L32.7 9.4L33.8 9.1L34.2 7.8L34 7.5L33 6.7L31.7 5.8L30 5.1L29.6 4.8L29.2 4.3L29.2 3.6L29.4 2.8L30 2.4L32.8 1.8L34.9 0.8L35 0.7L35 -0.6L34.8 -0.9L32.9 -1.7L32 -2L30 -2.3L29.5 -2.6L29.3 -3L29.2 -4.1L29.5 -4.7L30 -5.1L31.4 -5.6L32.7 -6.4L33.8 -7.2L34.2 -7.7L33.9 -8.9L33.7 -9.1L31.6 -9.5L29.8 -9.5L28.8 -9.4L27.9 -9.7L27.5 -10.4L27.3 -11L27.6 -11.7L29.5 -13.3L31.3 -15.4L31.3 -15.7L30.6 -16.9L30 -16.9L28 -16.7L25.3 -15.9L24.6 -16.2L24 -17L23.9 -17.7L24 -18.1L25.2 -19.5L25.7 -20.4L26.7 -22.4L26.7 -22.7L25.9 -23.6L25.7 -23.7L25.4 -23.7L23.8 -23.2L22.5 -22.6L21.2 -21.7L20.8 -21.6L20.3 -21.5L19.9 -21.6L19.1 -22.4L19 -23.2L19.1 -23.7L19.6 -24.6L20.1 -26.1L20.5 -28L20.4 -28.4L19.4 -29.1L19.1 -29.1L17.3 -28L16.4 -27.3L15.5 -26.2L15 -25.9L14.5 -25.7L13.9 -25.9L13.2 -26.3L12.9 -26.7L12.8 -27.2L13.2 -28.7L13.3 -30.1L13.2 -32.4L11.8 -32.9L11.2 -32.6L9.8 -31L9.1 -30L8.6 -29L8.3 -28.7L7.6 -28.4L6.8 -28.6L6.2 -28.9L6 -29.4L5.9 -29.8L5.9 -31.4L5.6 -32.7L5.1 -34.4L4.8 -34.6L3.6 -34.8L3.4 -34.7L2.4 -33.2L1.9 -31.8L1.5 -30.3L1 -29.6L0.5 -29.4L-0.7 -29.4L-1.3 -30L-2 -32.3L-3 -34.2L-3.4 -34.7ZM-0.5 -10.2L1.8 -10.1L3.5 -9.6L5.3 -8.8L6.8 -7.6L8.2 -6.1L9.1 -4.8L9.8 -2.9L10.2 -1L10.2 1.1L9.8 3L9.4 4.3L8.9 5.2L7.8 6.7L6.8 7.8L5 9L3 9.9L0.8 10.3L-1.3 10.2L-3 9.8L-4.5 9.2L-5.8 8.4L-7.2 7.3L-8.1 6.2L-9.2 4.6L-9.8 3L-10.2 1.1L-10.2 -0.9L-10 -2.1L-9.6 -3.4L-9.3 -4.2L-8.7 -5.3L-7.3 -7.2L-5.9 -8.3L-4.4 -9.2L-2.8 -9.8Z",
  "i3": "M-3.5 -34.8L-4.8 -34.6L-5 -34.4L-5.7 -31.9L-5.8 -29.8L-5.9 -29.4L-6.3 -28.8L-6.9 -28.5L-7.5 -28.4L-8.3 -28.7L-9.7 -30.9L-10.3 -31.7L-11.6 -32.9L-11.8 -32.9L-13.1 -32.4L-13.2 -31.9L-13.2 -30.1L-13.1 -28.7L-12.8 -27.2L-13 -26.4L-13.8 -25.9L-14.4 -25.7L-15 -25.9L-16.5 -27.5L-18.1 -28.6L-19 -29.1L-19.3 -29.1L-20.2 -28.5L-20.5 -28.2L-20.2 -26.7L-19.9 -25.4L-19.1 -23.9L-18.9 -23.2L-18.9 -22.8L-19.2 -22.1L-19.8 -21.6L-20.2 -21.5L-20.8 -21.6L-22.8 -22.7L-24.5 -23.5L-25.5 -23.7L-26 -23.4L-26.6 -22.7L-26.6 -22.4L-25.6 -20.2L-23.9 -18L-23.8 -17.7L-23.9 -17.2L-24.5 -16.3L-24.8 -16.1L-25.2 -15.9L-26.9 -16.5L-28.4 -16.8L-29.9 -16.9L-30.5 -16.9L-30.7 -16.8L-31.3 -15.6L-31.2 -15.4L-30.1 -13.9L-29.4 -13.2L-27.7 -11.9L-27.3 -11.3L-27.3 -10.8L-27.7 -9.9L-28.4 -9.4L-28.8 -9.4L-29.6 -9.5L-31.5 -9.5L-33.1 -9.3L-33.8 -9L-34.1 -7.7L-34 -7.5L-33.1 -6.7L-32 -6L-29.6 -4.9L-29.2 -4.2L-29.1 -3.5L-29.3 -2.8L-29.9 -2.3L-32.4 -1.8L-34 -1.2L-34.9 -0.8L-35 -0.6L-35 0.7L-34.9 0.9L-34 1.3L-32.5 1.9L-29.9 2.4L-29.6 2.6L-29.3 3L-29.1 4.1L-29.2 4.4L-29.5 4.8L-30 5.1L-31.1 5.6L-32.4 6.3L-34 7.6L-34.1 7.8L-33.8 9.1L-33.7 9.2L-32.6 9.4L-30.8 9.6L-28.4 9.5L-28 9.7L-27.6 10L-27.2 11.1L-27.5 11.7L-27.8 12.1L-28.8 12.8L-29.8 13.6L-31.2 15.4L-31.2 15.8L-30.7 16.8L-30.5 17L-28.3 16.8L-27 16.6L-25.5 16.1L-24.8 16.1L-24.5 16.3L-24.1 16.8L-23.8 17.3L-24 18.2L-25.4 20.1L-26.2 21.4L-26.6 22.6L-26.6 22.8L-25.8 23.7L-25.5 23.8L-25 23.7L-23.1 23L-20.7 21.6L-20.2 21.6L-19.8 21.7L-19.2 22.2L-18.9 22.7L-18.9 23.3L-20 25.9L-20.5 28.1L-20.4 28.4L-19.4 29.1L-19 29.2L-17 27.9L-15 26L-14.4 25.8L-13.7 26L-13 26.5L-12.8 27.3L-13.2 29.2L-13.2 30.1L-13.1 32.4L-11.7 33L-11.5 32.9L-10.5 31.9L-9.1 30.1L-8.6 29.2L-8.2 28.8L-7.8 28.5L-6.8 28.6L-6.2 29L-5.9 29.6L-5.8 31.3L-5.7 32.3L-5 34.6L-4.8 34.7L-3.8 34.8L-3.3 34.7L-2.5 33.5L-1.8 31.8L-1.2 30L-0.9 29.6L-0.5 29.4L0.6 29.5L1 29.7L1.4 30.2L2.1 32.4L2.6 33.6L3.3 34.7L3.8 34.8L4.9 34.7L5.1 34.5L5.8 31.8L5.9 29.6L6.3 28.9L6.9 28.6L7.8 28.5L8.4 28.8L9.8 31L10.6 32L11.5 32.9L11.8 33L13 32.6L13.2 32.3L13.3 30.1L13.2 28.8L12.8 27.3L13.1 26.4L13.6 26.1L14.4 25.8L15 25.9L15.4 26.3L15.9 26.8L16.9 27.8L19.1 29.2L19.5 29.1L20.4 28.5L20.5 28.1L20.2 26.4L19.8 25L19.1 23.8L19 23.2L19 22.8L19.1 22.4L20 21.7L20.5 21.6L21.1 21.7L22.5 22.6L25 23.7L25.7 23.8L26.2 23.3L26.6 22.8L26.7 22.5L25.7 20.3L24 18.1L23.9 17.7L23.9 17.2L24.5 16.3L25.1 16.1L25.8 16.1L26.7 16.4L28.4 16.8L29.8 17L30.5 17L30.7 16.8L31.3 15.8L31.3 15.5L29.7 13.5L27.7 11.9L27.4 11.3L27.4 10.8L27.7 10L28.3 9.5L29.2 9.5L30.9 9.6L32.7 9.4L33.8 9.1L34.2 7.8L34 7.5L33 6.7L31.7 5.8L30 5.1L29.6 4.8L29.2 4.3L29.2 3.6L29.4 2.8L30 2.4L32.8 1.8L34.9 0.8L35 0.7L35 -0.6L34.8 -0.9L32.9 -1.7L32 -2L30 -2.3L29.5 -2.6L29.3 -3L29.2 -4.1L29.5 -4.7L30 -5.1L31.4 -5.6L32.7 -6.4L33.8 -7.2L34.2 -7.7L33.9 -8.9L33.7 -9.1L31.6 -9.5L29.8 -9.5L28.8 -9.4L27.9 -9.7L27.5 -10.4L27.3 -11L27.6 -11.7L29.5 -13.3L31.3 -15.4L31.3 -15.7L30.6 -16.9L30 -16.9L28 -16.7L25.3 -15.9L24.6 -16.2L24 -17L23.9 -17.7L24 -18.1L25.2 -19.5L25.7 -20.4L26.7 -22.4L26.7 -22.7L25.9 -23.6L25.7 -23.7L25.4 -23.7L23.8 -23.2L22.5 -22.6L21.2 -21.7L20.8 -21.6L20.3 -21.5L19.9 -21.6L19.1 -22.4L19 -23.2L19.1 -23.7L19.6 -24.6L20.1 -26.1L20.5 -28L20.4 -28.4L19.4 -29.1L19.1 -29.1L17.3 -28L16.4 -27.3L15.5 -26.2L15 -25.9L14.5 -25.7L13.9 -25.9L13.2 -26.3L12.9 -26.7L12.8 -27.2L13.2 -28.7L13.3 -30.1L13.2 -32.4L11.8 -32.9L11.2 -32.6L9.8 -31L9.1 -30L8.6 -29L8.3 -28.7L7.6 -28.4L6.8 -28.6L6.2 -28.9L6 -29.4L5.9 -29.8L5.9 -31.4L5.6 -32.7L5.1 -34.4L4.8 -34.6L3.6 -34.8L3.4 -34.7L2.4 -33.2L1.9 -31.8L1.5 -30.3L1 -29.6L0.5 -29.4L-0.7 -29.4L-1.3 -30L-2 -32.3L-3 -34.2L-3.4 -34.7ZM-0.5 -10.2L1.8 -10.1L3.5 -9.6L5.3 -8.8L6.8 -7.6L8.2 -6.1L9.1 -4.8L9.8 -2.9L10.2 -1L10.2 1.1L9.8 3L9.4 4.3L8.9 5.2L7.8 6.7L6.8 7.8L5 9L3 9.9L0.8 10.3L-1.3 10.2L-3 9.8L-4.5 9.2L-5.8 8.4L-7.2 7.3L-8.1 6.2L-9.2 4.6L-9.8 3L-10.2 1.1L-10.2 -0.9L-10 -2.1L-9.6 -3.4L-9.3 -4.2L-8.7 -5.3L-7.3 -7.2L-5.9 -8.3L-4.4 -9.2L-2.8 -9.8Z",
  "wgear": "M-0.5 -27.5L-0.9 -27.2L-1.8 -25L-2 -24L-2 -23.1L-2.3 -22.2L-2.5 -22L-3 -21.7L-4 -21.5L-4.6 -21.8L-5 -22.4L-5.9 -24.3L-6.9 -25.5L-7.8 -26.3L-8.7 -26.1L-9.2 -25.8L-9.5 -23.4L-9.4 -22.4L-9 -21L-9 -20.5L-9.3 -19.8L-10.1 -19.3L-10.4 -19.2L-11.2 -19.3L-13.1 -21.2L-13.9 -21.8L-15.2 -22.5L-15.6 -22.6L-16.7 -21.8L-16.7 -21.6L-16.3 -19.7L-16 -18.6L-15 -17L-14.9 -16.5L-15.1 -15.8L-16 -15L-16.5 -14.9L-16.9 -15L-18.6 -16L-20 -16.4L-21.6 -16.7L-21.9 -16.6L-22.6 -15.6L-22.5 -15.2L-21.4 -13.4L-20.8 -12.6L-19.8 -11.8L-19.4 -11.3L-19.2 -10.9L-19.3 -10.2L-19.8 -9.4L-20.5 -9L-21 -9L-22 -9.3L-23.4 -9.5L-25.1 -9.3L-25.9 -9.1L-26.3 -8L-26.2 -7.5L-25.5 -6.9L-24.2 -5.9L-22 -4.8L-21.6 -4.2L-21.5 -3.5L-21.8 -2.8L-22.3 -2.2L-23.1 -2L-23.8 -2L-24.8 -1.9L-26 -1.4L-27.3 -0.8L-27.5 -0.6L-27.5 0.7L-27.3 0.9L-25.1 1.8L-23.9 2.1L-22.5 2.2L-22.1 2.4L-21.7 3L-21.5 4L-21.8 4.6L-22.4 5.1L-23.5 5.5L-24.6 6.2L-25.6 7L-26.3 7.9L-26.1 8.8L-25.8 9.3L-23.3 9.5L-22.5 9.5L-21 9.1L-20.5 9.1L-20 9.3L-19.5 9.9L-19.2 10.5L-19.3 11.2L-19.7 11.7L-20.7 12.5L-21.4 13.5L-22.6 15.5L-22.5 15.8L-21.9 16.6L-21.7 16.8L-19.5 16.4L-18.6 16L-17 15.1L-16.5 15L-15.8 15.2L-15 16L-14.9 16.5L-15 16.8L-16.1 19L-16.5 20.4L-16.7 21.9L-15.7 22.6L-15.4 22.7L-14 21.9L-13.1 21.3L-11.2 19.4L-10.4 19.3L-9.8 19.5L-9.4 19.9L-9 20.5L-9 21.1L-9.3 22.1L-9.5 23.5L-9.2 25.8L-8.9 26.1L-7.8 26.4L-6.9 25.6L-6.1 24.6L-5.6 23.8L-5 22.5L-4.7 22L-4 21.6L-3 21.7L-2.5 22L-2.2 22.5L-1.8 25.1L-0.8 27.4L-0.6 27.5L0.7 27.5L0.9 27.4L1.3 26.5L1.8 25.2L2.1 24L2.2 22.6L2.4 22.2L2.9 21.8L4 21.6L4.6 21.9L5.1 22.5L5.5 23.5L6.4 25L7.8 26.3L8 26.3L9.1 26L9.3 25.8L9.5 23.4L9.5 22.5L9.1 21.2L9.1 20.6L9.4 20L9.9 19.5L10.5 19.3L11.2 19.4L11.5 19.6L12.5 20.7L14 21.9L15.5 22.7L15.8 22.6L16.7 21.9L16.6 20.6L16.1 19L15.1 17.1L15 16.6L15.2 15.8L15.8 15.2L16.3 15L16.8 15L17.5 15.3L18.5 15.9L19.8 16.4L21.8 16.8L21.9 16.7L22.6 15.8L22.7 15.5L21.5 13.5L20.8 12.6L19.5 11.4L19.3 11L19.3 10.3L19.8 9.6L20.1 9.3L20.5 9.1L21.2 9.1L22.2 9.4L23.4 9.5L25.2 9.4L26 9.2L26.3 8L26.3 7.7L25.7 7L24.6 6.2L23.8 5.7L22.5 5.1L22 4.8L21.6 4.2L21.6 3.6L21.8 2.9L22.4 2.3L23.2 2.1L24.4 2L25.2 1.8L26.5 1.3L27.4 0.8L27.5 0.7L27.5 -0.5L27.2 -0.9L25.1 -1.8L24 -2L23.2 -2L22.3 -2.3L22 -2.5L21.7 -3L21.6 -4L21.9 -4.6L22.4 -5L23.3 -5.3L24.6 -6.1L25.6 -6.9L26.4 -7.8L26.1 -8.8L25.8 -9.2L23.5 -9.5L22.5 -9.4L21.1 -9L20.6 -9L19.8 -9.4L19.4 -10.1L19.3 -10.4L19.4 -11.2L21.5 -13.4L22.7 -15.4L22.6 -15.7L21.9 -16.7L21.7 -16.7L19.8 -16.4L18.4 -15.8L17.2 -15.1L16.5 -14.9L15.8 -15.1L15.1 -16L15 -16.5L15.1 -16.9L16 -18.6L16.4 -19.7L16.8 -21.7L16.7 -21.9L15.7 -22.6L15.3 -22.5L14 -21.8L13.2 -21.2L11.4 -19.4L11 -19.2L10.3 -19.3L9.4 -19.8L9.1 -20.5L9.1 -21L9.4 -22.1L9.5 -23.3L9.3 -25.5L9.2 -25.9L8 -26.3L7.7 -26.2L7 -25.6L6 -24.3L4.8 -22L4.3 -21.6L3.7 -21.5L3 -21.7L2.3 -22.3L1.9 -24.8L1.4 -26.3L0.9 -27.3L0.7 -27.5ZM-4.9 -8.5L4.9 -8.5L5.1 -8.4L9.9 0L5 8.6L-4.9 8.6L-9.7 0.3L-9.8 -0Z",
  "drum": "M-1.1 -31.4L-3.8 -31.2L-6.8 -30.7L-10.6 -29.6L-13.4 -28.4L-15.5 -27.4L-18.1 -25.7L-21.3 -23.1L-23.1 -21.3L-25.5 -18.4L-27 -16.1L-28.2 -13.9L-29.6 -10.6L-30.3 -8.5L-31.1 -4.8L-31.4 -1.2L-31.4 1.3L-31.2 3.9L-30.6 7.3L-29.7 10.4L-28.7 12.9L-27.4 15.6L-25.3 18.8L-23.1 21.4L-21.2 23.3L-18.4 25.6L-15.7 27.3L-13.4 28.5L-10.2 29.8L-6.9 30.7L-4.8 31.1L-1.4 31.5L1.6 31.5L3.9 31.3L7 30.7L9.9 29.9L13.4 28.5L15.9 27.2L18.2 25.7L20.8 23.7L23.2 21.4L25.2 19L27 16.3L28.5 13.5L29.5 11.1L30.4 8.4L31.1 4.9L31.5 1.6L31.5 -1.4L31.1 -4.8L30.4 -8.3L29.5 -11L28.5 -13.4L27.2 -15.9L25.4 -18.6L23.3 -21.2L21.5 -23L19.4 -24.8L16.9 -26.5L14.5 -27.9L11.2 -29.4L8.1 -30.4L4.4 -31.1L1.3 -31.4ZM-0.6 -13.2L0.7 -13.2L2.1 -13.1L4.4 -12.5L5.6 -12L7.1 -11.2L8.9 -9.9L10.5 -8.1L11.8 -6.1L12.4 -4.9L12.8 -3.5L13.3 -0.8L13.2 1.6L12.6 4.2L11.8 6.2L11 7.4L9.9 8.9L8.9 9.9L6.9 11.4L5.6 12L3.6 12.8L0.9 13.3L-1.5 13.2L-4.2 12.6L-6.3 11.7L-7.7 10.8L-8.7 10L-10.5 8.1L-11.3 7L-12 5.7L-12.7 3.8L-13.1 2.1L-13.2 0.7L-13.2 -0.6L-13.1 -2L-12.5 -4.4L-12.1 -5.2L-11.1 -7.1L-9.6 -9L-8.7 -9.9L-7.6 -10.8L-5.2 -12.1L-2.9 -12.9Z",
  "big_sector": "M-1.3 -31L-3.8 -30.7L-7.1 -30.1L-10.3 -29.2L-12.9 -28.2L-15.8 -26.7L-18 -25.2L-20.6 -23.1L-22.5 -21.2L-24.6 -18.8L-26.4 -16.2L-27.8 -13.7L-29.1 -10.6L-29.9 -8.2L-30.6 -4.7L-30.9 -2.2L-31 1L-30.7 4.3L-30.2 6.8L-29.6 9.3L-28.3 12.8L-26.8 15.5L-25.2 18L-23.5 20.2L-20.9 22.9L-19.7 24L-17.8 25.4L-15.5 26.8L-13.8 27.8L-10.8 29.1L-8.2 29.9L-4.7 30.7L-1 31L1.1 31L4.2 30.8L7.5 30.1L11 29.1L13.5 28L15.9 26.7L18.2 25.2L21.2 22.7L22.8 21.1L24.8 18.8L26.5 16.1L28.1 13.3L29.2 10.6L30 7.8L30.7 4.9L31 1.5L31 -1.5L30.7 -4.8L30 -7.7L29.2 -10.5L27.9 -13.7L26.7 -15.7L25 -18.3L23.5 -20.3L21.2 -22.7L19 -24.5L16.2 -26.4L13.5 -27.9L10.4 -29.2L7.2 -30.1L4.5 -30.7L1.5 -31ZM-1.3 -23.6L1.4 -23.6L3 -23.4L5.5 -23L7.5 -22.4L10.2 -21.3L12 -20.4L14.3 -18.8L15.4 -18L17.4 -16L17.8 -15.5L17.7 -15.2L17 -14.7L17 -14.5L19.8 -10.2L20.1 -10.1L21 -10.6L21.2 -10.5L22.2 -8.3L22.8 -6.5L23.3 -4.2L23.7 -1.5L23.7 1.5L23.5 3.4L22.8 6.3L22.3 8.1L21.4 10.1L20 12.8L19.3 13.8L17.5 16L15.9 17.6L14.5 18.8L12.6 20.1L10.5 21.2L8.3 22.2L6.2 22.9L3.7 23.4L1.1 23.7L-1 23.7L-3.6 23.4L-5.9 22.9L-8 22.3L-10.8 21.1L-12.8 19.9L-14.8 18.5L-16.2 17.3L-17.7 15.7L-19.1 14L-20.4 12L-21.5 9.8L-22.3 7.8L-23.1 5L-23.4 3.3L-23.6 1L-23.6 -0.9L-23.4 -3.2L-23.1 -5L-22.2 -8L-21.5 -9.8L-20.2 -12.2L-19.2 -13.8L-17.8 -15.5L-16.1 -17.2L-14.5 -18.6L-12.7 -19.9L-9.9 -21.4L-7.6 -22.4L-6 -22.8L-3.8 -23.3ZM1.1 -52.4L1 -52.3L-0 -50.2L-0.4 -49.1L-0.8 -47.1L-1.3 -46.8L-2.8 -46.7L-3.2 -47L-4.2 -49.8L-5.5 -52.1L-5.7 -52.2L-7.2 -51.9L-7.8 -49.8L-8.1 -47.9L-8.1 -46.6L-8.4 -46.1L-12 -45.3L-16.1 -44L-18.7 -42.9L-22.5 -41.1L-25.6 -39.2L-29.2 -36.6L-32 -34.2L-34.5 -31.7L-37.3 -28.3L-39.6 -25L-41.9 -21L-43 -18.5L-44.5 -14.6L-45.6 -10.8L-46.4 -6.5L-46.8 -1.5L-46.8 1.8L-46.4 6.5L-45.7 10.5L-44.4 14.9L-43.3 18L-41.6 21.6L-39.4 25.3L-36.1 30L-36.1 30.3L-37.6 32.5L-37.6 32.9L-36.2 34.5L-35.3 35.4L-34.5 35.1L-32.6 33.9L-32.1 34.1L-30.9 35.3L-31 35.8L-31.8 37.2L-32.4 39L-32.9 40.8L-33 41.8L-32.4 42.2L-31.5 41.9L-29 40.4L-27 38.7L-26.6 38.6L-25.3 39.4L-25 39.9L-25.8 42.8L-26.1 45L-26 45.6L-24.7 46.3L-24.5 46.2L-22.5 44.6L-21.7 43.8L-20.6 42.4L-20.1 42.4L-18.6 43.1L-18.4 43.5L-18.7 44.9L-18.8 46.8L-18.8 48.5L-18.7 49L-18.5 49.1L-17.3 49.6L-17 49.5L-15.7 48.1L-14.8 47L-13.8 45.3L-13.5 45L-13.1 45L-11.8 45.4L-11.5 45.5L-11.4 45.8L-11.4 48L-11.2 49.7L-10.8 51.3L-10.6 51.4L-9.2 51.7L-7.6 49.3L-6.5 46.7L-6.3 46.6L-5.7 46.5L-4.5 46.7L-4.3 46.8L-4.1 47L-3.7 49.6L-2.7 52.3L-2.5 52.5L-1.3 52.5L-0.9 52.4L-0.2 51L0.5 48.8L0.8 47.3L1.1 47L2.9 46.8L3.2 47L3.9 49L4.5 50.3L5.2 51.6L5.7 52.2L7.1 52L7.3 51.9L8 49.1L8.3 46.4L8.7 46.1L10 45.8L10.4 45.8L10.6 46L11.2 47.2L12.1 48.8L13.5 50.5L13.9 50.7L15.1 50.3L15.3 50.1L15.6 47.9L15.6 46.2L15.4 44.6L15.6 44.3L17.3 43.6L17.7 43.8L19.1 45.7L21.4 47.9L21.6 47.9L22.9 47.2L23 45.6L22.8 44.3L22.2 41.6L22.5 41.2L23.7 40.5L24.1 40.4L24.4 40.5L25.4 41.6L26.3 42.4L28.6 44L28.9 43.9L30 43.2L30.1 43L29.5 40.3L29 39L28.4 37.7L28.6 37.2L30 36.2L30.3 36.2L32.2 37.5L34.6 38.7L35.2 38.9L35.6 38.7L36.4 37.8L35.4 35.1L34 32.8L34 32.5L34.1 32.3L35.2 31.1L35.5 31L38.3 32.3L40.7 33L41 32.9L41.8 31.8L41.9 31.6L40.5 29.2L39.6 28L38.7 27.1L38.6 26.8L38.6 26.6L39.5 25.3L40 25L41.5 25.6L43.3 26L45 26.2L45.6 26.1L46.3 24.8L46.3 24.6L45.5 23.5L43.9 21.9L42.4 20.6L42.3 20.3L43.1 18.7L43.4 18.5L45 18.8L46.7 18.9L49 18.8L49.2 18.5L49.5 17.5L49.5 17L48 15.7L46.3 14.4L45.2 13.8L45 13.5L45.4 11.8L45.7 11.5L48.7 11.4L51.4 10.9L51.7 9.2L50.7 8.5L49.3 7.7L46.7 6.5L46.5 6.3L46.7 4.5L47.1 4.1L48 4L49.6 3.7L52.2 2.8L52.4 2.6L52.5 2L52.5 1.2L52.3 0.9L49.9 -0.1L48.5 -0.6L47.2 -0.8L46.9 -1.2L46.8 -2.7L47.1 -3.2L49.8 -4.2L51.9 -5.3L52.2 -5.7L52 -7L51.9 -7.2L50.6 -7.6L48.7 -8L46.5 -8.2L46.2 -8.4L45.8 -10.1L46 -10.5L48.5 -11.9L50.6 -13.6L50.7 -13.7L50.3 -15.2L49.9 -15.3L47.9 -15.5L46.2 -15.5L44.6 -15.3L44.2 -15.7L43.7 -17L43.7 -17.4L43.8 -17.7L44.6 -18.1L46 -19.2L47.8 -21.2L47.9 -21.5L47.4 -22.7L47.1 -22.9L44.9 -22.8L43 -22.5L41.7 -22.1L41.3 -22.3L40.4 -23.7L40.4 -24.2L42.2 -26L44 -28.5L44 -28.7L43.1 -29.9L42.1 -29.8L40 -29.3L37.8 -28.4L37.5 -28.3L37.1 -28.7L36.3 -29.6L36.1 -30L36.2 -30.3L37.1 -31.5L38.1 -33.2L38.9 -35L38.9 -35.3L38 -36.3L37.7 -36.3L35.4 -35.4L33.9 -34.6L32.9 -33.9L32.6 -33.9L32.2 -34.1L31.1 -35L31 -35.5L31.8 -37L32.3 -38.4L33 -40.7L32.9 -40.9L31.9 -41.7L31.6 -41.8L29.7 -40.7L28.2 -39.7L27.1 -38.6L26.7 -38.6L25.3 -39.5L25 -39.9L25.8 -42.5L26.1 -44L26.2 -45.4L24.9 -46.2L24.6 -46.2L22.9 -44.8L20.6 -42.3L20.2 -42.3L18.8 -42.9L18.5 -43.4L18.9 -46.1L18.8 -48.9L18.7 -49.1L17.3 -49.5L17.1 -49.5L16.1 -48.5L14.8 -46.7L13.7 -45L13.5 -44.9L11.7 -45.4L11.5 -45.7L11.5 -48.3L10.9 -51.2L10.7 -51.4L9.3 -51.6L8.9 -51.2L7.7 -49.2L6.5 -46.6L6.2 -46.5L4.5 -46.7L4.1 -47L4 -48.5L3.6 -49.9L2.9 -52L2.6 -52.4ZM-1.6 -40L1.7 -40L6.1 -39.5L10.6 -38.6L13.7 -37.6L17.4 -36L20 -34.7L22.8 -32.8L26.4 -30.1L29.4 -27.2L31.8 -24.3L34 -21.2L36.1 -17.3L37.4 -14.3L38.6 -10.5L39.6 -6L40 -1.7L40 1.8L39.6 6L38.8 10L37.6 13.8L36.6 16.3L34.1 21L31.8 24.4L29.2 27.4L26.9 29.7L23.4 32.5L20.2 34.5L17.2 36.2L14.1 37.5L11.3 38.4L9.1 39L5.4 39.7L1.4 40L-2.5 40L-6.3 39.5L-10.4 38.6L-13.6 37.6L-16 36.7L-19.6 34.9L-23.5 32.4L-26.8 29.7L-29.4 27.1L-31.7 24.5L-34.2 20.7L-36 17.3L-37.8 13L-38.9 9L-39.6 5.4L-40 1.1L-39.9 -2.5L-39.5 -5.8L-38.9 -9L-37.7 -13.4L-36.3 -16.7L-34.2 -20.7L-32 -23.9L-29.5 -27L-27 -29.5L-24.3 -31.7L-20.5 -34.3L-17.6 -35.9L-14.2 -37.3L-10.8 -38.5L-6.4 -39.4Z",
  "big_full": "M-31 35.9L-32.1 37.9L-32.8 40.4L-33.1 41.7L-32.5 42.2L-32.2 42.2L-30.2 41.1L-28.9 40.3L-27.4 39.1L-29.2 40.5L-31.5 41.8L-31.8 41.8L-32.7 41.1L-32.9 40.6L-32.4 38.9L-31.9 37.6ZM-36.3 30.6L-37.1 31.6L-37.7 32.6L-38.9 35.1L-38.8 35.3L-37.8 36.4L-36.7 36.1L-35.4 35.5L-34.2 35L-33 34.2L-34.4 35L-35.2 35.4L-37 33.7L-37.6 33L-37.7 32.6ZM-1.5 -23.6L-4 -23.3L-6.6 -22.7L-10.2 -21.3L-11.9 -20.4L-14.2 -18.8L-15.9 -17.4L-17.9 -15.4L-19.1 -13.9L-20.6 -11.6L-21.6 -9.6L-22.3 -7.9L-23 -5.4L-23.4 -2.9L-23.6 -1.4L-23.6 1.4L-23.3 3.9L-22.8 6.3L-22.2 8.1L-21.4 10L-19.9 12.8L-18.9 14.2L-17.2 16.2L-15.3 18.1L-13.8 19.2L-11.9 20.5L-10.1 21.4L-7.5 22.4L-5.2 23.1L-3.6 23.4L-1.8 23.6L0.8 23.7L3.2 23.5L5.3 23.1L8 22.3L10 21.5L12 20.4L13.8 19.3L15.5 17.9L17.3 16.3L18.4 14.9L20.2 12.4L21.5 9.9L22.3 8.1L22.9 6L23.4 3.7L23.7 1.1L23.7 -1L23.5 -3.2L23.1 -5L22.4 -7.6L21.5 -10L21 -10.7L20.1 -10.2L19.8 -10.4L17 -14.5L17.1 -14.8L17.8 -15.3L17.8 -15.6L15.9 -17.5L14 -19L12.7 -20L9.7 -21.6L8 -22.3L5.5 -23L3.1 -23.4L1.6 -23.6ZM-0.3 -10.1L1.7 -9.9L3.3 -9.5L4.8 -8.9L6.8 -7.5L7.8 -6.4L9 -4.5L9.7 -2.9L10.1 -0.8L10 1.4L9.5 3.6L8.7 5.3L7.5 6.8L6 8.1L4.4 9.1L2.6 9.8L0.8 10.1L-1.2 10.1L-3.2 9.6L-5 8.8L-6.6 7.6L-8.2 5.9L-9.2 4.1L-9.8 2.5L-10.1 0.1L-10 -1.1L-9.8 -2.4L-9.3 -3.9L-8.5 -5.4L-7.2 -7L-5.7 -8.3L-4 -9.2L-2.1 -9.8ZM-1.9 -39.9L-5.1 -39.6L-8.9 -39L-13.3 -37.7L-16.9 -36.2L-20 -34.6L-22.4 -33.1L-25.7 -30.6L-28.7 -27.8L-31.7 -24.3L-34 -21L-35.3 -18.7L-36.4 -16.6L-37.4 -14L-38.6 -10.3L-39.4 -6.4L-39.9 -2.8L-40 1.6L-39.8 3.7L-39.4 6.5L-38.5 10.8L-37.5 13.9L-35.9 17.6L-33.9 21.2L-31.9 24.1L-29.8 26.7L-27 29.6L-24.2 31.9L-21 34.1L-16.7 36.4L-13 37.9L-9 39L-4.7 39.8L-0.5 40.1L2.4 40L6.7 39.5L10.7 38.6L13.7 37.6L17.6 36L21.5 33.8L24.5 31.7L27.1 29.5L29.6 27L32.1 23.9L34.5 20.4L36.4 16.8L37.7 13.5L38.6 10.5L39.5 6.3L40 2.6L40 -1.3L39.7 -5.3L39 -9L37.8 -13.2L36.5 -16.4L34.5 -20.3L32.4 -23.5L29.8 -26.7L27.3 -29.3L24.3 -31.8L21.3 -33.9L19.1 -35.1L16.7 -36.4L13.4 -37.7L10.1 -38.7L6.2 -39.5L2 -39.9ZM-1.7 -30.9L1.8 -30.9L4 -30.7L7 -30.2L10 -29.3L11.8 -28.6L15 -27.1L18.2 -25.1L20.5 -23.3L22.3 -21.5L24.7 -18.7L26.3 -16.4L28 -13.4L29.2 -10.4L29.9 -8.2L30.6 -5.1L31 -2.2L31 1.1L30.8 3.6L30.3 6.6L29.7 9L28.8 11.7L27.4 14.6L26.2 16.6L24 19.8L21.4 22.5L19.2 24.4L16.2 26.5L14 27.7L11.3 28.9L8.2 29.9L5 30.6L2 31L-0.7 31.1L-3.5 30.8L-7 30.2L-9.6 29.5L-13.2 28L-16.2 26.4L-18.5 24.9L-21.4 22.5L-22.4 21.4L-25.1 18.1L-27.1 15.1L-28.2 13L-29.2 10.3L-30.1 7.2L-30.7 3.9L-31 1.4L-31 -1.4L-30.7 -4.4L-30 -7.7L-29 -10.9L-27.9 -13.4L-26.1 -16.7L-24.7 -18.7L-22.9 -20.9L-20.5 -23.2L-18.3 -25L-16.2 -26.4L-13.2 -28L-10.7 -29L-8.3 -29.8L-5 -30.6ZM-13.6 -50.6L-15.2 -50.1L-15.5 -47.8L-15.5 -46.2L-15.3 -44.5L-15.7 -44.1L-17 -43.6L-17.3 -43.6L-17.7 -43.7L-18.1 -44.5L-19.7 -46.4L-21.3 -47.8L-21.6 -47.8L-22.8 -47.2L-22.9 -47L-22.8 -44.7L-22.4 -42.6L-22.1 -41.6L-22.4 -41.1L-23.7 -40.4L-24 -40.3L-24.2 -40.4L-25.9 -42L-28.5 -43.9L-28.7 -43.9L-29.9 -43.1L-30 -42.9L-29.6 -40.7L-29.1 -39.4L-28.3 -37.6L-28.5 -37.2L-29.8 -36.1L-30.3 -36.1L-32.3 -37.6L-35 -38.9L-35.3 -38.8L-36.2 -38L-36.3 -37.7L-35.9 -36.4L-35.2 -34.7L-33.9 -32.8L-33.9 -32.5L-34 -32.2L-35 -31.1L-35.5 -30.9L-37.2 -31.8L-38.2 -32.2L-40.6 -32.9L-40.9 -32.9L-41.7 -31.8L-41.8 -31.5L-41.1 -30.2L-40.2 -28.9L-38.6 -27L-38.6 -26.6L-39.1 -25.7L-39.6 -25.1L-39.9 -24.9L-41.1 -25.4L-42.5 -25.8L-45.3 -26.2L-45.5 -26L-46.2 -24.8L-46.2 -24.5L-44.7 -22.7L-42.3 -20.5L-42.3 -20.2L-42.9 -18.8L-43.3 -18.4L-45.9 -18.8L-48.9 -18.7L-49.5 -17.2L-49.5 -17L-48.6 -16.2L-47 -14.9L-45.1 -13.8L-44.9 -13.4L-45.3 -11.9L-45.6 -11.4L-47.5 -11.4L-49 -11.3L-51.2 -10.8L-51.4 -10.7L-51.6 -9.3L-51.5 -9.1L-49.1 -7.5L-46.6 -6.4L-46.5 -6.2L-46.6 -4.6L-46.8 -4.2L-47 -4.1L-49.1 -3.8L-51.2 -3.1L-52.3 -2.7L-52.5 -1.9L-52.4 -1L-51.6 -0.5L-49.7 0.2L-47 0.9L-46.8 1.3L-46.7 2.8L-46.8 3.1L-47.1 3.4L-49.7 4.2L-52 5.5L-52.2 5.8L-52 7L-51.9 7.3L-50.4 7.7L-48.4 8.1L-46.5 8.2L-46.1 8.6L-45.7 10.1L-45.8 10.6L-47.3 11.3L-49 12.3L-50.5 13.6L-50.6 13.8L-50.3 15.1L-50.1 15.3L-48.2 15.6L-45.7 15.6L-44.5 15.4L-44.3 15.5L-44.1 15.8L-43.6 17.1L-43.6 17.4L-43.7 17.6L-45.6 19.1L-47.3 20.8L-47.8 21.6L-47.3 22.8L-47 23L-44 22.8L-41.6 22.2L-41.2 22.3L-40.4 23.8L-40.4 24.2L-42.1 26.1L-43.9 28.6L-43.8 29L-43 30L-40.1 29.4L-37.6 28.4L-37.2 28.5L-36.7 29.1L-38.4 26.8L-39.8 24.7L-41.3 22.1L-42.9 18.9L-43.8 16.6L-44.8 13.6L-45.6 11L-46.2 8L-46.6 4.9L-46.8 2.2L-46.7 -3.3L-46.4 -6.6L-45.8 -9.9L-45.2 -12.3L-44.3 -15.1L-43.2 -18L-42.3 -20.1L-40.7 -23.1L-39.3 -25.4L-37.8 -27.7L-35.5 -30.5L-33.4 -32.9L-31.1 -35L-29 -36.8L-25.7 -39.2L-22.7 -40.9L-20.2 -42.2L-15.7 -44.1L-12.3 -45.2L-9.4 -45.9L-10.2 -45.7L-10.6 -45.9L-11.3 -47.4L-12 -48.6Z",
};
});
grappstar.def('js/sheets.js', (__out, __use, __load, fetch) => { 'use strict';
// The paper sheets, opened inside the page: #sheet-test-day-card shows that sheet over whatever page is open.
// On a wide screen the pages stand side by side (buttons, arrow keys), on a phone one under the other. A tap zooms.
// The pictures come out of src/build.py and load only once a sheet is opened.
const SHEETS = __use('js/data-sheets.js').default;
const STACK = 4;                                                          // pages in one picture, the same number as in src/build.py

function sheets() {
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, wide = matchMedia('(min-width:801px)');
  let box = null, strip, zoom, big, name = '', at = 0, zoomed = false, y = 0;
  const q = s => box.querySelector(s), leaves = () => [...strip.children];
  const wanted = () => { const m = location.hash.match(/^#sheet-([\w-]+)$/); return m && SHEETS[m[1]] ? m[1] : ''; };
  const file = i => `papers/${name}-${String(Math.floor(i / STACK) + 1).padStart(2, '0')}.webp`;
  const many = i => Math.min(STACK, SHEETS[name].pages.length - Math.floor(i / STACK) * STACK);      // how many pages its picture holds
  const frame = ([w, h], i) => `--r:${(w / h).toFixed(4)};--n:${many(i)};--k:${i % STACK}`;

  const make = () => {
    box = document.createElement('dialog');
    box.className = 'sheets';
    box.setAttribute('aria-labelledby', 'sheet-title');
    box.innerHTML = `<div class="sheetbar"><h2 id="sheet-title"></h2><p aria-live="polite"></p>
      <div><button class="btn line sheet-prev" type="button">Back</button><button class="btn line sheet-next" type="button">Next</button><button class="btn hot sheet-shut" type="button">Close</button></div></div>
      <div class="sheetrow" tabindex="-1"></div><div class="sheetzoom" tabindex="-1" hidden><span class="leafpic"><img alt=""></span></div>`;
    document.body.append(box);
    strip = q('.sheetrow'); zoom = q('.sheetzoom'); big = q('.sheetzoom img');
    q('.sheet-shut').addEventListener('click', () => box.close());
    q('.sheet-prev').addEventListener('click', () => go(at - 1));
    q('.sheet-next').addEventListener('click', () => go(at + 1));
    let queued = false;
    strip.addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; look(); }); } }, { passive: true });
    strip.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      const i = leaves().indexOf(b.parentElement), r = b.getBoundingClientRect();
      if (wide.matches && i !== at) return go(i);
      grow(i, e.detail ? (e.clientX - r.left) / r.width : .5, e.detail ? (e.clientY - r.top) / r.height : 0);
    });
    zoom.addEventListener('click', shrink);
    document.addEventListener('keydown', e => {                             // the whole page listens: a click beside the sheet must not make the keys dead
      if (!name) return;
      const to = { ArrowRight: at + 1, PageDown: at + 1, ArrowLeft: at - 1, PageUp: at - 1, Home: 0, End: SHEETS[name].pages.length - 1 }[e.key];
      if (to === undefined || e.altKey || e.ctrlKey || e.metaKey || (!wide.matches && !zoomed && !e.key.startsWith('Arrow'))) return;
      if (zoomed && e.key.startsWith('Page')) return;                    // inside a big page these keys scroll
      e.preventDefault(); go(to);
    });
    box.addEventListener('cancel', e => { if (zoomed) { e.preventDefault(); shrink(); } });       // Esc: first out of the zoom, then out of the sheet
    box.addEventListener('close', () => {
      strip.innerHTML = ''; big.removeAttribute('src'); name = ''; zoomed = false; zoom.hidden = true;
      if (wanted()) location.replace(location.href.split('#')[0] + '#papers');                   // a plain name that is nowhere on the page: nothing jumps
      scrollTo({ top: y, behavior: 'instant' });
    });
  };

  const tell = () => {
    const n = SHEETS[name].pages.length;
    q('p').textContent = n > 1 ? `Page ${at + 1} of ${n}` : 'One page';
    q('.sheet-prev').hidden = q('.sheet-next').hidden = n < 2;
    q('.sheet-prev').ariaDisabled = !at; q('.sheet-next').ariaDisabled = at === n - 1;     // not "disabled": that would throw the focus away
    leaves().forEach((l, i) => l.classList.toggle('now', i === at));
  };
  // which page is in the middle of the window
  const look = () => {
    if (!name || zoomed) return;
    const s = strip.getBoundingClientRect(), side = wide.matches, line = s.top + s.height * .25;
    const far = r => side ? Math.abs((r.left + r.right) / 2 - (s.left + s.right) / 2) : Math.max(r.top - line, line - r.bottom, 0);
    const d = leaves().map(l => far(l.getBoundingClientRect()));
    const i = !side && strip.scrollTop > 4 && strip.scrollTop + strip.clientHeight > strip.scrollHeight - 4 ? d.length - 1 : d.indexOf(Math.min(...d));
    if (i !== at) { at = i; tell(); }
  };
  const place = (i, how) => {
    const l = leaves()[i];
    strip.scrollTo(wide.matches ? { left: l.offsetLeft + l.offsetWidth / 2 - strip.clientWidth / 2, behavior: how } : { top: l.offsetTop - 12, behavior: how });
  };
  const go = i => {
    if (i < 0 || i >= SHEETS[name].pages.length) return;
    if (zoomed) { at = i; tell(); picture(); zoom.scrollTo(0, 0); place(i, 'instant'); } else place(i, calm || Math.abs(i - at) > 2 ? 'instant' : 'smooth');
  };
  const picture = () => {
    big.parentElement.style = frame(SHEETS[name].pages[at], at);
    big.src = file(at); big.alt = `Page ${at + 1}, large`;
  };
  const grow = (i, x, z) => {                                             // the place under the finger stays under the finger
    at = i; zoomed = true; zoom.hidden = false; tell(); picture();
    zoom.scrollTo(x * zoom.scrollWidth - zoom.clientWidth / 2, z * zoom.scrollHeight - zoom.clientHeight / 2);
    zoom.focus({ preventScroll: true });
  };
  const shrink = () => { zoomed = false; zoom.hidden = true; leaves()[at].firstElementChild.focus({ preventScroll: true }); };

  const open = n => {
    if (!box) make();
    if (!box.open) y = scrollY;
    name = n; at = 0; zoomed = false; zoom.hidden = true;
    const s = SHEETS[n];
    q('h2').textContent = s.title;
    strip.innerHTML = s.pages.map(([w, h], i) => `<div class="sheetleaf" style="${frame([w, h], i)}"><button type="button"><span class="leafpic"><img src="${file(i)}" loading="lazy" decoding="async" alt="${s.title}, page ${i + 1} of ${s.pages.length}. Zoom in"></span></button></div>`).join('');
    if (!box.open) box.showModal();
    strip.scrollTo(0, 0); place(0, 'instant'); tell();
    q('.sheet-shut').focus({ preventScroll: true });
  };
  const follow = () => { const n = wanted(); if (n) { if (n !== name) open(n); } else if (box?.open) box.close(); };
  // by hand, so that it also works where the page has another base address
  document.addEventListener('click', e => { const a = e.target.closest('a[href^="#sheet-"]'); if (a) { e.preventDefault(); y = scrollY; location.hash = a.hash; follow(); } });
  addEventListener('hashchange', follow);
  addEventListener('resize', () => { if (name && !zoomed) place(at, 'instant'); });
  follow();
}
Object.assign(__out, { sheets });
});
grappstar.def('js/site.js', (__out, __use, __load, fetch) => { 'use strict';
// Things every page shares: the menu, the rover that winches itself along the top bar, figures that come to rest,
// slider fills, and the dart at the bottom of the hole.
const DART = __use('js/shapes-dart.js').default;
const { sheets } = __use('js/sheets.js');
const { foot } = __use('js/foot.js');

const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = (x, a = 0, b = 1) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const mix = (a, b, t) => a + (b - a) * t;

// calls fn once, shortly before the element comes on the screen. Inside a frame from another address the margin only counts
// when the document itself is named as the root, which old browsers do not know.
function whenNear(el, fn, margin = '60%') {
  const seen = es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); fn(); } }, rootMargin = `${margin} 0px`;
  let io;
  try { io = new IntersectionObserver(seen, { root: document, rootMargin }); } catch { io = new IntersectionObserver(seen, { rootMargin }); }
  io.observe(el);
}
// films in the text play while they are on the screen, silently, unless less motion is wanted
// (and unless data are to be saved). Before that not even their picture is loaded.
const still = calm || navigator.connection?.saveData;
// a very slow line, or somebody who saves data: big things load only when they are asked for
const thin = navigator.connection?.saveData || /2g|3g/.test(navigator.connection?.effectiveType || '');
document.querySelectorAll('video[data-play]').forEach(v => {
  whenNear(v, () => { if (v.dataset.poster) v.poster = v.dataset.poster; });
  if (!still && v.dataset.play !== 'ask') new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? v.ended || v.play().catch(() => {}) : v.pause()), { threshold: .4 }).observe(v);
});
// the loop behind a page's head lies over the picture and shows itself once it runs
const ready = fn => document.readyState === 'complete' ? fn() : addEventListener('load', fn, { once: true });      // the picture and the words first, then the film
if (!still) ready(() => document.querySelectorAll('video[data-src]').forEach(v => {
  const hush = v.parentElement.querySelector('.hush');
  let held = false;
  v.addEventListener('playing', () => { v.classList.add('on'); hush.hidden = false; }, { once: true });
  // a film that does not run in a circle ends on the picture that lies under it: it rests there for a while, fades out and starts again
  if ('once' in v.dataset) v.addEventListener('ended', () => setTimeout(() => {
    v.classList.remove('on');
    setTimeout(() => { v.currentTime = 0; if (!held) v.play().then(() => v.classList.add('on')).catch(() => {}); }, 900);
  }, 4500));
  hush.addEventListener('click', () => { held = !held; hush.textContent = held ? 'Play' : 'Pause'; held ? v.pause() : v.play(); });
  new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return v.pause();
    if (!v.src) v.src = v.dataset.small && innerWidth * devicePixelRatio < 1300 ? v.dataset.small : v.dataset.src;
    if (!held && !v.ended) v.play().catch(() => {});
  })).observe(v);
}));

function whileSeen(el, on, off) {
  const io = new IntersectionObserver(es => { for (const e of es) (e.isIntersecting ? on : off)(); });
  io.observe(el);
}

// the dart in side view. fold and leg in degrees, 49.75 = arms at work, 0 = folded
function dartSVG({ arm = 49.75, leg = 0, body = 'currentColor', skin = body, drill = body, nose = body, legc = body, armc = drill } = {}) {
  const p = DART.pivots, g = (piv, deg, inner) => `<g transform="translate(${piv[0]} ${-piv[2]}) rotate(${deg})">${inner}</g>`;
  const d = g(p.arm, arm, `<path d="${DART.drill}" fill="${drill}"/>`), folded = arm < 9;        // folded, the drill lies on the outside of the body
  return (folded ? '' : d)
    + `<path d="${DART.covers}" fill="${skin}"/><path d="${DART.nose}" fill="${nose}"/><path d="${DART.frame}" fill="${body}" fill-rule="evenodd"/>` + (folded ? d : '')
    + g(p.leg, leg, `<path d="${DART.leg}" fill="${legc}"/>`)
    + g(p.arm, arm, `<path d="${DART.arm}" fill="${armc}" stroke="${body}" stroke-width=".5"/>`);
}

{
  document.documentElement.classList.remove('nojs');
  sheets();
  const menu = $('.menu'), nav = $('.bar nav');
  if (menu) {
    const set = o => { nav.classList.toggle('open', o); menu.setAttribute('aria-expanded', o); menu.textContent = o ? 'Close' : 'Menu'; };
    menu.addEventListener('click', () => set(!nav.classList.contains('open')));
    addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { set(false); menu.focus(); } });
    nav.addEventListener('click', e => { if (e.target.closest('a')) set(false); });
  }

  // reading progress: a rover on a rope
  const tow = $('.tow');
  if (tow) {
    tow.innerHTML = `<div class="rope"></div>
      <svg class="rover" viewBox="0 0 38 15" fill="currentColor"><path d="M3 9.2 5 6.4h8l1.5-2.3 9.8-3.9 1 1.7L17 6.4h13l3.4 1.8v2H3z"/><circle cx="8" cy="11.6" r="3.2"/><circle cx="19" cy="11.6" r="3.2"/><circle cx="30" cy="11.6" r="3.2"/></svg>
      <svg class="dart" viewBox="-6 -26 172 86" style="transform:scaleX(-1)">${dartSVG()}</svg>`;
    let queued = false;
    const put = () => { queued = false; const h = document.documentElement.scrollHeight - innerHeight; tow.style.setProperty('--p', h > 40 ? clamp(scrollY / h).toFixed(4) : 0); };
    const ask = () => { if (!queued) { queued = true; requestAnimationFrame(put); } };
    addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask); put();
  }

  // figures run up once and settle
  const roll = el => {
    const end = el.textContent, m = end.match(/^([^\d]*)([\d,]+(?:\.\d+)?)(.*)$/s); if (!m) return;
    const dec = (m[2].split('.')[1] || '').length, val = +m[2].replace(/,/g, ''), t0 = performance.now(), len = 1100;
    el.style.minWidth = el.offsetWidth + 'px'; el.style.display = 'inline-block';
    const step = now => {
      const t = clamp((now - t0) / len), s = 1 - (1 - t) ** 4;                 // never past the number: a figure that is too high for a moment is a wrong figure
      el.textContent = t < 1 ? m[1] + (val * s).toLocaleString('en-AU', { minimumFractionDigits: dec, maximumFractionDigits: dec }) + m[3] : end;
      if (t < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };
  if (!calm) {
    const io = new IntersectionObserver(es => { for (const e of es) if (e.isIntersecting) { io.unobserve(e.target); roll(e.target); } }, { threshold: .8 });
    $$('[data-roll]').forEach(e => io.observe(e));
  }

  // the filled part of a slider
  const fill = e => e.style.setProperty('--q', (e.value - e.min) / (e.max - e.min) * 100 + '%');
  addEventListener('input', e => { if (e.target.type === 'range') fill(e.target); });
  $$('input[type=range]').forEach(fill);
  window.addEventListener('refill', () => $$('input[type=range]').forEach(fill));

  // sideways strips: buttons
  $$('.arrows').forEach(a => {
    const s = document.getElementById(a.dataset.for);
    a.addEventListener('click', e => { const b = e.target.closest('button'); if (b) s.scrollBy({ left: (b.dataset.d === 'back' ? -1 : 1) * (s.firstElementChild.offsetWidth + 24), behavior: calm ? 'auto' : 'smooth' }); });
  });

  const hole = $('.hole');
  if (hole) foot(hole, dartSVG);
}
Object.assign(__out, { calm, $, $$, clamp, smooth, mix, whenNear, thin, whileSeen, dartSVG });
});
grappstar.def('js/sound.js', (__out, __use, __load, fetch) => { 'use strict';
// The sound of the film, off until somebody asks for it. The clips are computed (scene/tools/sound.py, the shot in docs/media/src/sound.py) and come as one plain script, app/sound.js, with the first tap.
const { clamp, smooth } = __use('js/site.js');

// button: "Sound: off". Gives back a function that wants to know, for every picture, where the film is: { s, bang, dig, pull }
function sound(button) {
  let air = null, main = null, clips = null, on = false, was = { s: 0 };
  const loops = {}, G = self.grappstar;
  button.hidden = !(G && (self.AudioContext || self.webkitAudioContext));

  const bytes = text => { const t = atob(text), b = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) b[i] = t.charCodeAt(i); return b.buffer; };
  // a steady sound whose end runs softly into its beginning
  const circle = b => {
    const r = b.sampleRate, cut = Math.round(.06 * r), over = Math.round(.3 * r), n = b.length - 2 * cut - over, out = air.createBuffer(1, n, r), x = b.getChannelData(0), y = out.getChannelData(0);
    for (let i = 0; i < n; i++) { const k = i / over; y[i] = k < 1 ? x[cut + i] * Math.sin(k * Math.PI / 2) + x[cut + n + i] * Math.cos(k * Math.PI / 2) : x[cut + i]; }
    return out;
  };
  const load = async () => {
    await G.script('sound.js');
    const names = Object.keys(G.sounds), all = await Promise.all(names.map(n => air.decodeAudioData(bytes(G.sounds[n]))));
    clips = Object.fromEntries(names.map((n, i) => [n, all[i]]));
    for (const n of ['drill', 'winch', 'dig']) {
      const s = air.createBufferSource(), g = air.createGain();
      s.buffer = circle(clips[n]); s.loop = true; g.gain.value = 0; s.connect(g).connect(main); s.start();
      loops[n] = g.gain;
    }
  };
  const show = () => { button.textContent = on ? 'Sound: on' : 'Sound: off'; button.setAttribute('aria-pressed', on); };
  button.addEventListener('click', async () => {
    on = !on;
    show();
    try {
      if (!air) { air = new (self.AudioContext || self.webkitAudioContext)(); main = air.createGain(); main.connect(air.destination); await load(); }
      if (on) await air.resume();
      main.gain.setTargetAtTime(on ? .8 : 0, air.currentTime, .05);
      if (!on) setTimeout(() => { if (!on) air.suspend(); }, 400);
    } catch (e) { on = false; show(); button.hidden = true; console.info('No sound:', e.message); }
  });
  document.addEventListener('visibilitychange', () => { if (air && on) document.hidden ? air.suspend() : air.resume(); });

  const once = (name, late = 0) => { const s = air.createBufferSource(); s.buffer = clips[name]; s.connect(main); s.start(0, Math.max(0, late)); };
  return f => {
    if (on && clips) {
      const s = f.s, part = (a, b, c, d) => smooth(s, a, b) * (1 - smooth(s, c, d)), run = clamp(Math.abs(s - was.s) * 60 / .06);      // a loop falls silent when nobody scrolls
      if (f.bang !== undefined && was.bang === undefined) once('bang', f.bang);
      if (was.s < 5.12 && s >= 5.12 && s < 5.4) once('land');
      const set = (n, v) => loops[n].setTargetAtTime(v, air.currentTime, .12);
      set('dig', .8 * (f.dig || 0));
      set('drill', .7 * part(6.16, 6.22, 6.84, 6.88) * run);
      set('winch', .7 * Math.max(part(2.08, 2.14, 2.88, 2.94), part(7.04, 7.10, 7.96, 8), .6 * part(8.25, 8.3, 8.86, 8.92)) * run);
    }
    was = { s: f.s, bang: f.bang };
  };
}
Object.assign(__out, { sound });
});
grappstar.def('js/stage-loader.js', (__out, __use, __load, fetch) => { 'use strict';
// Starts the 3D scene in a canvas. If that cannot work (no WebGL, a file missing, a phone that gives up), the page falls
// back to its still pictures, which are in the HTML from the start.

async function startStage(canvas, { onProgress, onLabel, onFrame, early, theme = 'day', fail }) {
  try {
    const probe = document.createElement('canvas').getContext('webgl2');
    if (!probe) throw new Error('no WebGL2');
    probe.getExtension('WEBGL_lose_context')?.loseContext();
    const { createStage } = await __load('scene/stage.js');
    canvas.addEventListener('stageerror', () => fail(), { once: true });
    return await createStage(canvas, { onProgress, onLabel, onFrame, early, theme });
  } catch (e) {
    console.info('Still pictures instead of the 3D scene:', e.message);
    fail(e);
    return null;
  }
}

// Names on the picture, as HTML. show(label) says which ones may be seen now.
function nameTags(box, canvas, show) {
  const tags = new Map();
  let last = [];
  return (list = last, cut) => {
    last = list;
    if (list.length && cut !== undefined) box.classList.toggle('swap', cut);          // another picture: the old names go at once
    const seen = new Set();
    for (const l of list) {
      let t = tags.get(l.id);
      if (!t) {
        t = document.createElement('span');
        t.textContent = l.text;
        box.append(t);
        tags.set(l.id, t);
      }
      const on = l.visible && show(l);
      t.classList.toggle('on', on);
      if (on) {
        seen.add(l.id);
        t.style.setProperty('--x', Math.max(4, Math.min(l.x, box.clientWidth - t.offsetWidth - 16)) + 'px');
        t.style.setProperty('--y', l.y + 'px');
      }
    }
    for (const [id, t] of tags) if (!seen.has(id)) t.classList.remove('on');
  };
}
Object.assign(__out, { startStage, nameTags });
});
grappstar.def('js/story-page.js', (__out, __use, __load, fetch) => { 'use strict';
// The dart in the middle changes from version to version while the text goes by. Without a script, or when less motion
// is wanted, every step keeps its own picture and nothing here is needed.
const { $, $$, calm } = __use('js/site.js');

const box = $('.story');
if (box && !calm && 'IntersectionObserver' in window) {
  box.classList.add('live');
  const view = $('.view', box), imgs = $$('img', view), buttons = $$('[data-pick]', box), name = $('.name', box);
  const show = v => {
    for (const i of imgs) {
      const on = i.dataset.v === v;
      if (on && !i.src) i.src = i.dataset.src;
      i.classList.toggle('on', on);
    }
    buttons.forEach(b => b.setAttribute('aria-pressed', b.dataset.pick === v));
    name.textContent = `Version ${v}`;
    view.setAttribute('aria-label', `The dart, version ${v}`);
  };
  buttons.forEach(b => b.addEventListener('click', () => show(b.dataset.pick)));
  const steps = $$('.told li[data-v]', box);
  // the step that is at the reading line, three quarters down the window, gives the picture
  let now = null, queued = false;
  const read = () => {
    queued = false;
    let at = steps[0];
    for (const s of steps) if (s.getBoundingClientRect().top < innerHeight * .72) at = s;
    if (at !== now) { now = at; show(at.dataset.v); }
  };
  const ask = () => { if (!queued) { queued = true; requestAnimationFrame(read); } };
  addEventListener('scroll', ask, { passive: true });
  addEventListener('resize', ask);
  read();
  // all nine are small: fetch them once the story is near
  setTimeout(() => imgs.forEach(i => { if (!i.src) i.src = i.dataset.src; }), 1500);
}
});
grappstar.def('js/throws.js', (__out, __use, __load, fetch) => { 'use strict';
// The three calculated throws, drawn to scale: launcher on the rover, level ground, rope on.
const { $, clamp, calm, whenNear, dartSVG } = __use('js/site.js');
const DATA = __use('js/data-throws.js').default;
const { machine } = __use('js/rover.js');

function throwsChart(svg) {
  let w = 0, k, X, Z, run = 0, started = false;
  const names = ['1 spring', '2 springs', '3 springs'];
  const draw = () => {
    w = svg.clientWidth; if (!w) return;
    const slim = w < 900, xmin = slim ? -.55 : -.75, xmax = slim ? 5.8 : 6.1, h = Math.round(w / (xmax - xmin) * 2.05) + (slim ? 66 : 58);
    k = w / (xmax - xmin); X = x => (x - xmin) * k; Z = z => h - (slim ? 64 : 54) - z * k;
    svg.setAttribute('viewBox', `0 0 ${w} ${h}`); svg.style.height = h + 'px';
    svg.innerHTML = `<path d="M0 ${Z(0)}H${w}" stroke="currentColor" stroke-width="2"/>`
      + Array.from({ length: slim ? 6 : 7 }, (_, i) => `<path d="M${X(i)} ${Z(0)}v8" stroke="currentColor" stroke-width="2"/><text x="${X(i)}" y="${Z(0) + 25}" font-size="${slim ? 13 : 15}" text-anchor="middle">${i}${i === 5 ? ' m' : ''}</text>`).join('')
      + `<g transform="translate(${X(0)} ${Z(0)}) scale(${k / 1000})" color="var(--mbody,currentColor)">${machine()}</g>`
      + DATA.map((d, i) => `<path class="tr" data-i="${i}" d="M${d.p.map(q => X(q[0]).toFixed(1) + ' ' + Z(q[1]).toFixed(1)).join('L')}" fill="none" stroke="var(--mark)" stroke-width="${slim ? 2 : 3}" stroke-dasharray="2 ${slim ? 6 : 8}" stroke-linecap="round"/>`
        + `<g transform="translate(${X(d.range)} ${Z(0)})"><circle r="${slim ? 4 : 6}" fill="var(--mark)"/></g>`
        // hollow, because calculated. Each distance stands right of its landing point: that is the only place no curve crosses. On a phone it stands under the ground line
        + `<text class="d hol" x="${X(d.range) + (slim ? 0 : 13)}" y="${Z(0) + (slim ? 53 : -13)}" font-size="${slim ? clamp(w * .034, 17, 28) : 36}"${slim ? ' text-anchor="middle"' : ''}>${d.say} m</text>`
        + (slim ? '' : `<text x="${X(d.range) + 14}" y="${Z(0) - 54}" font-size="15" opacity=".8">${names[i]}</text>`)).join('')
      + `<path class="line" fill="none" stroke="var(--rope)" stroke-width="2"/><g class="fly" visibility="hidden"><g transform="scale(${-k / 1000 * 1.15} ${k / 1000 * 1.15}) translate(-82 0)">${dartSVG({ arm: 0 })}</g></g>`;
  };
  const fly = () => {
    if (run) return; const g = $('.fly', svg), line = $('.line', svg); let i = 0, t0 = performance.now(); run = 1;
    const step = now => {
      const d = DATA[i], t = Math.max(0, now - t0) / 1000 * .8, f = t / .04, a = Math.min(Math.floor(f), d.f.length - 1), b = Math.min(a + 1, d.f.length - 1), q = clamp(f - a);
      const A = d.f[a], B = d.f[b], pa = A[A.length - 1], pb = B[B.length - 1], x = pa[0] + (pb[0] - pa[0]) * q, z = pa[1] + (pb[1] - pa[1]) * q;
      const ang = Math.atan2(-(pb[1] - pa[1]), pb[0] - pa[0] || 1e-3) * 180 / Math.PI;
      const g2 = $('.fly', svg), l2 = $('.line', svg);
      g2.setAttribute('visibility', 'visible'); g2.setAttribute('transform', `translate(${X(x)} ${Z(z)}) rotate(${ang})`);
      l2.setAttribute('d', 'M' + A.slice(0, -1).map(p => X(p[0]).toFixed(1) + ' ' + Z(p[1]).toFixed(1)).join('L') + `L${X(x)} ${Z(z)}`);
      if (a >= d.f.length - 1) { if (t > d.f.length * .04 + .5) { i++; t0 = now; } }
      if (i < DATA.length) requestAnimationFrame(step); else { run = 0; g2.setAttribute('visibility', 'hidden'); l2.setAttribute('d', ''); }
    };
    requestAnimationFrame(step);
  };
  const ro = new ResizeObserver(() => requestAnimationFrame(draw)); ro.observe(svg);
  if (!calm) whenNear(svg, () => { if (!started) { started = true; setTimeout(fly, 300); } }, '-25%');
  return { fly };
}
Object.assign(__out, { throwsChart });
});
grappstar.def('js/try.js', (__out, __use, __load, fetch) => { 'use strict';
// The toy: one throw and one pull, both from physics.js, both drawn to scale. "Throw" plays them one after the other:
// the dart flies and lands, and a meter shows whether the drills get past the first 2 cm. That is an open question, so the page stops there.
// The second button plays the rest as if they were in: the rope goes tight, and the rover drives, or tips, or the dart ploughs.
const L = __use('js/shapes-launcher.js').default;
const { $, $$, calm, clamp, mix, smooth, dartSVG } = __use('js/site.js');
const { shoot, pullNeeded, heaviest, tipsAt, programPull, PULL_STOP, SOILS, bite, advise, shareOf, HELP } = __use('js/physics.js');
const { launcherSVG, rover } = __use('js/rover.js');
const { bars } = __use('js/holds.js');

const cap = t => t[0].toUpperCase() + t.slice(1), gauge = $('#gauge');
const svg = $('.scene'), verdict = $('.verdict'), button = $('.throw'), pull = $('.haul'), box = $('#bite');
const val = id => +$('#' + id).value, pickOf = n => $$(`input[name=${n}]`).find(i => i.checked).value;
const out = (id, t) => { $(`output[for=${id}]`).textContent = t; };
const ground = { loam: 'var(--loam)', bed: '#5d3d29', damp: '#a87f50', sand: '#c99f63', hard: '#8a4a2a' };
const FULL = 49.75, GAP = 420, REST = { in: 1, open: .5, out: .4 };      // degrees the drill arms reach; how far rover or dart move in the picture, in the rover's millimetres; how far the arms are out when the first 2 cm are decided
let shot = null, key = '', S = null, stage = 0, run = 0, el = {};

const rot = (x, y, d) => { const r = d * Math.PI / 180; return [x * Math.cos(r) - y * Math.sin(r), x * Math.sin(r) + y * Math.cos(r)]; };
const car = cls => `<g class="${cls}">${rover({ cls: 'wh' })}${launcherSVG()}</g>`;
const crumbs = (n, w, up) => Array.from({ length: n + 1 }, (_, i) => `${(i / n * w - w / 2).toFixed(0)} ${(-Math.sin(i / n * Math.PI) * up * (.72 + .28 * Math.sin(i * 7.3))).toFixed(1)}`).join('L');

// everything that follows from the settings
const setUp = () => {
  const w = svg.clientWidth; if (!w) return false;
  const springs = +pickOf('springs'), soil = pickOf('soil'), mass = val('k-mass'), slope = val('k-slope'), wheel = val('k-wheels'), pitch = val('k-pitch'), soft = val('k-rope');
  out('k-mass', mass + ' kg'); out('k-slope', slope + '°'); out('k-wheels', wheel < 0 ? 'nothing' : wheel + '°'); out('k-pitch', pitch + '°'); out('k-rope', soft ? `${soft} N, like ${soft * 100} g` : 'nothing, it hangs loose');
  const k2 = springs + '/' + pitch;
  if (k2 !== key) { key = k2; shot = shoot({ springs, pitch }); }
  const alone = wheel < 0 ? null : wheel, need = pullNeeded({ mass, slope, wheelsAlone: alone }), G = SOILS[soil], hold = G.hold, tips = tipsAt({ mass, slope });
  const range = shot.landed ? shot.range : 0;
  // three limits: what the program gives with these springs at this distance, two thirds of the tipping pull, four fifths of what the ground holds
  const prog = programPull({ springs, dist: range }), safe = Math.min(tips * 2 / 3, hold * .8);

  const slim = w < 760, high = innerHeight;
  const H = slim ? clamp(high * .3, 196, 270) : clamp(Math.min(high * .46, w * .44), 300, 470), base = H - (slim ? 38 : 56);
  const wa = slim ? w : w * .6, wb = slim ? w : w * .4, XMIN = -.6, XMAX = slim ? Math.max(range + 2.1, 4) : Math.max(6.4, range + 1.5), k = wa / (XMAX - XMIN);
  const a = slope * Math.PI / 180, room = base - (slim ? 74 : 120), flat = Math.tan(a) * wb > room, aa = flat ? Math.atan(room / wb) : a, kr = wb / 1900;
  // what happens at the end of the rope, in the same order as the verdict
  const end = !hold ? 'home' : !tips ? 'back' : need <= 0 ? 'alone' : need > tips && tips < G.hi ? 'nose' : need > prog && need <= G.hi ? 'stuck' : need > tips * 2 / 3 && need <= G.hi ? 'stuck'
    : need <= G.lo ? 'drive' : need > safe && need <= hold ? 'stuck' : need <= hold ? 'drive' : 'plough';
  S = { w, springs, soil, mass, slope, alone, need, G, hold, tips, range, prog, safe, slim, H, base, wa, wb, k, XMIN, XMAX, aa, deg: aa * 180 / Math.PI, flat, kr, ox: wa, end, soft, B: bite({ soil, pull: soft }), col: ground[soil] };
  return true;
};

const build = () => {
  const { slim, H, base, wa, wb, k, XMAX, aa, deg, flat, kr, ox, col, range, hold } = S, X = x => (x + .6) * k, fs = slim ? 13 : 15, up = Math.tan(aa) * wb, r = slim ? 44 : 78;
  const cx = ox + wb * .3, cy = base - Math.tan(aa) * wb * .3, W = slim ? 2 * S.w : S.w;
  const lens = [Math.min(X(range) + r * .72, wa - r - 8), base - r - (slim ? 38 : 62)];
  Object.assign(S, { X, Z: z => base - z * k, r, lens, cx, cy });
  svg.style.height = H + 'px';
  svg.innerHTML = `<defs><clipPath id="lens"><circle r="${r}"/></clipPath></defs>
    <path d="M0 ${base}H${ox}L${ox + wb} ${base - up}V${H}H0Z" fill="${col}"/>
    <g font-size="${fs}" style="color:var(--on-sky2)"><text x="${slim ? 14 : Math.max(18, (S.w - 1240) / 2, S.w * .05)}" y="${slim ? 22 : 26}">The throw, on flat ground</text><text x="${ox + (slim ? 14 : 24)}" y="${slim ? 22 : 26}">The pull, on ${S.slope ? 'your slope' : 'flat ground'}${flat ? ', drawn flatter than it is' : ''}</text></g>
    <g font-size="${fs}" style="color:${S.soil === 'sand' || S.soil === 'damp' ? '#1d140e' : 'var(--bone)'}">${Array.from({ length: Math.floor(XMAX - .3) + 1 }, (_, i) => `<path d="M${X(i)} ${base}v7" stroke="currentColor" stroke-width="2"/><text x="${X(i)}" y="${base + 22}" text-anchor="middle">${i}${i === Math.floor(XMAX - .3) ? ' m' : ''}</text>`).join('')}</g>
    <g transform="translate(${X(0)} ${base}) scale(${k / 1000})">${car('one')}<g data-g="load"><g transform="translate(0 -315)"><path d="${L.dart}" fill="var(--mark)"/></g></g></g>
    <path data-g="arc" fill="none" stroke="var(--mark)" stroke-width="${slim ? 2 : 3}" stroke-dasharray="2 8" stroke-linecap="round"/>
    <g data-g="far"><circle cx="${X(range)}" cy="${base}" r="${slim ? 4 : 6}" fill="var(--mark)"/><text class="d hol" x="${X(range) + (slim ? 8 : 14)}" y="${base - (slim ? 9 : 14)}" font-size="${slim ? 24 : S.w < 1100 ? 30 : 42}">${range.toFixed(1)} m</text></g>
    <path data-g="line" fill="none" stroke="var(--rope)" stroke-width="2"/><g data-g="dart"><g transform="scale(${-k / 1000 * 1.2} ${k / 1000 * 1.2}) translate(-82 0)"></g></g>
    <g data-g="lens"><g clip-path="url(#lens)"><circle r="${r}" fill="var(--sky2)"/><path d="M${-r} ${r * .02}H${r}V${r}H${-r}Z" fill="${col}"/><g data-g="near" transform="scale(${-r / 100} ${r / 100}) translate(-84 -19)"></g></g><circle r="${r}" fill="none" stroke="var(--on-sky)" stroke-width="2"/><text data-g="ask" class="d" text-anchor="middle" x="0" y="${-r * .5}" font-size="${r * .46}" style="color:var(--mark)">?</text></g>
    <g transform="translate(${cx} ${cy}) rotate(${-deg}) scale(${kr})"><path data-g="rut" fill="#1b0d06" fill-opacity=".34"/><g data-g="car">${car('two')}</g><path data-g="soil" d="M-400 60V6L${crumbs(11, 800, 26)}L400 6V60Z" fill="${col}"/>
      <path data-g="furrow" fill="#1b0d06" fill-opacity=".4"/><g data-g="hold"><g transform="scale(-1.25 1.25) translate(-80 -21)"></g></g><path data-g="heap" d="M${crumbs(9, 190, 58)}Z" fill="${col}" stroke="#1b0d06" stroke-opacity=".25" stroke-width="4"/></g>
    <path data-g="rope" fill="none" stroke="var(--rope)" stroke-width="${slim ? 2.4 : 3.4}" stroke-linecap="round"/>`;
  el = {}; $$('[data-g]', svg).forEach(e => { el[e.dataset.g] = e; });
  el.turn = $$('.two .wh>g>g', svg);
  el.arms = {};
  S.W = W;
};
const dartIn = (g, arm, o) => { const id = g.dataset.g + arm.toFixed(1); if (el.arms[g.dataset.g] !== id) { el.arms[g.dataset.g] = id; (g.dataset.g === 'near' ? g : g.firstElementChild).innerHTML = dartSVG({ arm, ...o }); } };

// one picture. f: sample of the flight, arm: 0 to 1 drill arms out, on: the slope has its dart and its rope, ask: the question mark, pan: phone only, which half is seen, tight: 0 slack rope to 1, go: 0 to 1 of what happens at the end
const pose = ({ f = 0, arm = 0, on = 0, ask = 0, pan = 0, tight = 0, go = 0, spin = 0 }) => {
  el.hold.style.opacity = el.rope.style.opacity = on; el.ask.style.opacity = ask;
  const { X, Z, base, k, w, H, end, kr, deg, cx, cy, hold, slim, tips } = S, n = shot.path.length - 1, i = Math.min(Math.floor(f), n), q = shot.path[i], b = shot.path[Math.min(i + 1, n)], c = shot.path[Math.max(0, i - 1)], up = f > 0;
  svg.setAttribute('viewBox', `${slim ? pan * w : 0} 0 ${w} ${H}`);
  const landed = f >= n, reach = arm * FULL;
  el.load.style.display = up ? 'none' : ''; el.dart.style.display = el.line.style.display = up ? '' : 'none'; el.far.style.display = landed ? '' : 'none';
  if (up) {
    el.arc.setAttribute('d', 'M' + shot.path.slice(0, i + 1).map(p => X(p.x).toFixed(1) + ' ' + Z(p.z).toFixed(1)).join('L'));
    const ang = Math.atan2(-(b.z - c.z), b.x - c.x || .001) * 180 / Math.PI;
    el.dart.setAttribute('transform', landed ? `translate(${X(S.range)} ${base - 21 * k / 1000 * 1.2})` : `translate(${X(q.x)} ${Z(q.z)}) rotate(${ang})`);
    el.line.setAttribute('d', 'M' + q.line.map(p => X(p[0]).toFixed(1) + ' ' + Math.min(base, Z(p[1])).toFixed(1)).join('L'));
    dartIn(el.dart, landed ? reach : 0, { body: 'var(--on-sky)', drill: 'var(--mark)' });
  } else el.arc.setAttribute('d', '');
  const open = landed ? smooth(arm, 0, .25) : 0;
  el.lens.setAttribute('transform', `translate(${mix(X(S.range), S.lens[0], open)} ${mix(base, S.lens[1], open)}) scale(${open || .001})`);
  if (open) dartIn(el.near, reach, { body: 'var(--machine)', skin: 'color-mix(in srgb,var(--machine) 82%,#8a7868)', drill: '#ff6a2c', nose: '#ff6a2c' });

  // the slope: x along it, y square to it, in the rover's millimetres
  const g = smooth(go), drive = end === 'drive' || end === 'alone' ? g * GAP : 0, sunk = end === 'alone' ? 0 : 26 * (1 - clamp(drive / 130)), back = end === 'plough' ? go * GAP * .8 : end === 'home' ? g * 610 : 0;
  const drop = x => x * x * (1 + .9 * Math.sin(Math.min(1, x) * 3.14)), fall = end === 'nose' ? 24 * clamp(drop(go)) : end === 'back' ? -34 * clamp(drop(go)) : 0, foot = end === 'back' ? -268 : 92, DX = wbUnits(.54), shake = end === 'stuck' && go > 0 && go < 1 ? Math.sin(go * 90) * 3 * (1 - go) : 0;
  el.car.setAttribute('transform', `translate(${drive + shake} ${sunk}) rotate(${fall} ${foot} 0)`);
  el.turn.forEach(t => t.setAttribute('transform', `rotate(${(drive / 72 * 57.3 + spin).toFixed(1)})`));
  el.soil.style.display = end === 'alone' ? 'none' : '';
  el.rut.setAttribute('d', drive > 20 && end !== 'alone' ? `M-330 -2H${(drive - 300).toFixed(0)}l-24 22H-330Z` : '');
  el.hold.setAttribute('transform', `translate(${DX - back} 0)`);
  dartIn(el.hold, hold ? FULL : 0, { body: 'var(--machine)', drill: '#f4e4cc' });
  const plough = end === 'plough' && back > 6;
  el.furrow.setAttribute('d', plough ? `M${DX - back + 40} 0H${DX + 60}l-20 ${40}l-60 12H${DX - back + 60}Z` : '');
  el.heap.style.display = plough ? '' : 'none';
  if (plough) el.heap.setAttribute('transform', `translate(${DX - back - 60} 4) scale(${Math.min(1, back / 160).toFixed(2)})`);
  // the rope leaves at the tip of the rail and follows the machine when it falls
  const nose = rot(232 - foot, -553, fall), P = (x, y) => { const [u, v] = rot(x * kr, y * kr, -deg); return [cx + u, cy + v]; };
  const A = P(nose[0] + foot + drive + shake, nose[1] + sunk), B = P(DX - back - 95 * 1.25 + 10, -20), len = Math.hypot(B[0] - A[0], B[1] - A[1]), loose = end === 'alone' ? .16 + .1 * g : (1 - tight) * .13 + (fall ? clamp(go) * .1 : 0) + (end === 'home' ? .04 : 0);
  el.rope.setAttribute('d', `M${A.map(v => v.toFixed(1)).join(' ')}Q${((A[0] + B[0]) / 2).toFixed(1)} ${((A[1] + B[1]) / 2 + len * loose * 2).toFixed(1)} ${B.map(v => v.toFixed(1)).join(' ')}`);
};
const wbUnits = x => x * 1900 / Math.cos(S.aa);
const DOWN = () => ({ f: 1e6, arm: REST[S.B.end], ask: S.B.end === 'open' ? 1 : 0 }), DONE = () => ({ f: 1e6, arm: S.hold ? 1 : REST.out, on: 1, tight: 1, go: 1 });

const sentences = () => {
  const { springs, slope, need, G, hold, tips, prog, safe, range, alone } = S, n1 = Math.max(1, Math.round(need)), tn = Math.round(tips), pn = Math.floor(prog), say = [];
  if (!hold) say.push('<b>No.</b> In hard, dry ground the drills stop part of the way or do not bite at all. The dart comes home and the rover stays.');
  else if (!tips) say.push('<b>No, it falls over backward.</b> With the launcher on top, a rover this light cannot even stand on this slope.');
  else if (need <= 0) say.push('<b>It does not need us.</b> The wheels manage this slope alone.');
  else if (need > tips && tips < G.hi) say.push(`<b>No, it falls on its nose.</b> It would take ${n1} N. The rope leaves the launcher 55 cm above the ground, so this rover tips over at about ${tn} N, whatever the soil holds.`);
  else if (need > prog && need <= G.hi) say.push(`<b>No, not with ${springs === 1 ? 'one spring' : springs === 2 ? 'two springs' : 'this launcher'}.</b> It would take ${n1} N. ${prog < PULL_STOP ? `With the dart ${range.toFixed(1)} m away the program pulls with ${pn} N at most, or the steep rope would push the sled off its stop.` : `The program pulls with ${PULL_STOP} N, and with 50 at most if somebody asks for it.`}${springs < 3 ? ' A real rescue needs three.' : ''}`);
  else if (need > tips * 2 / 3 && need <= G.hi) say.push(`<b>Not by our own rules.</b> It would take ${n1} N, and at about ${tn} N this rover falls on its nose. We allow two thirds of that, ${Math.floor(tips * 2 / 3)} N.`);
  else if (need <= G.lo) say.push(`<b>Yes, by the calculation.</b> The rope has to pull with ${n1} N, and ${G.short} should hold at least ${G.lo}.`);
  else if (need > safe && need <= hold) say.push(`<b>Just not, by our own rules.</b> It would take ${n1} N. ${cap(G.short)} might hold that, but we stop at four fifths of what the dart holds, here about ${Math.floor(hold * .8)} N.`);
  else if (need <= hold) say.push(`<b>Probably.</b> The rope has to pull with ${n1} N. ${cap(G.short)} should hold about ${hold}, but it could be as little as ${G.lo}.`);
  else if (need <= G.hi) say.push(`<b>Probably not.</b> It would take ${n1} N. Our best guess for ${G.short} is ${hold}, with luck up to ${G.hi}.`);
  else say.push(`<b>No.</b> It would take ${n1} N, and ${G.short} should hold ${G.hi} at the very most. The dart would plow through the ground.`);
  const top = hold && tips ? heaviest({ pull: Math.min(hold, prog), slope, wheelsAlone: alone }) : 0;
  if (hold && tips && need > hold && need <= tips) say.push(top < +document.body.dataset.ready ? `At this slope our best guess would not even move the launcher, which weighs about ${document.body.dataset.ready} kg with battery and dart.` : `At this slope our best guess gets out about ${Math.round(top)} kg, launcher included.`);
  return (hold && tips && need > 0 ? 'If the drills are in: ' : '') + say.join(' ');
};

// the same as a scale: what is needed against what the ground should hold
const scale = () => {
  const { need, G, hold, tips } = S, n1 = Math.max(1, Math.round(need)), tn = Math.round(tips), max = 78.48, pc = n => Math.min(100, n / max * 100).toFixed(2) + '%';
  gauge.innerHTML = `<div class="hrow"><b>${hold ? 'If the drills are in, the ground should hold' : 'No number for hard ground'}</b><div class="lane">${hold ? `<i class="range" style="left:${pc(G.lo)};width:${pc(G.hi - G.lo)}"></i><i class="tick" style="left:${pc(hold)}"></i>` : ''}</div></div>
    <div class="hrow need"><b>The rope has to pull</b><div class="lane">${tips && tips < max ? `<i class="edge${tips > 52 ? ' l' : ''}" style="left:${pc(tips)}"><span>${tn} N, tips over</span></i>` : ''}<i class="amount" style="width:${pc(need)}"></i><span class="say2${need > 62 ? tips < 30 ? ' in r' : ' in' : ''}" style="left:${need > 62 ? (tips < 30 ? 'auto;right:10px' : '0') + ';color:var(--rope-ink)' : pc(need)}">${need <= 0 ? 'nothing' : need > max ? n1 + ' N, off the scale' : n1 + ' N'}</span></div></div>
    <div class="hrow axis" aria-hidden="true"><b></b><div class="lane">${[0, 2, 4, 6, 8].map(k => `<span style="left:${pc(k * 9.81)}">${k}${k === 8 ? ' kg' : ''}</span>`).join('')}</div></div>`;
};

// the first 2 cm: the push a drill has against the push it needs, by both sums, and how many of ten soils let it in
const TOP = 6, nice = n => n < 10 ? String(+n.toFixed(1)) : n.toFixed(0), span = ([a, b]) => `${nice(a)} to ${nice(b)} N`, tens = s => Math.round(s / 10);
const TELL = { in: 'It probably gets in', open: 'Open question', out: 'It probably stays out' };
const meter = (fill = 1) => {
  const { B, G } = S, pc = n => Math.min(100, n / TOP * 100).toFixed(2) + '%', p = B.push.map(n => n * fill);
  const need = (t, s) => `<div class="hrow"><b>${t} <span>${s ? s.need[1] < .05 ? 'almost none' : span(s.need) : 'no number'}</span></b><div class="lane">${s ? `<i class="range${s.need[1] > TOP ? ' on' : ''}" style="left:${pc(s.need[0])};width:${pc(Math.min(s.need[1], TOP) - s.need[0])}"></i>` : ''}</div></div>`;
  $('.push', box).innerHTML = `<div class="hrow"><b>Each drill can push <span>${S.soft ? span(B.push) : 'about 0.2 N'}</span></b><div class="lane"><i class="has" style="width:${pc(p[1])}"></i><i class="has sure" style="width:${pc(p[0])}"></i></div></div>${need('It needs, first sum', B.one)}${need('It needs, second sum', B.two)}
    <div class="hrow axis" aria-hidden="true"><b></b><div class="lane">${[0, 2, 4, 6].map(k => `<span style="left:${pc(k)}">${k}${k === TOP ? ' N' : ''}</span>`).join('')}</div></div>`;
  const row = (t, s) => `<div class="ten"><span>${t}</span><span class="dots" aria-hidden="true">${Array.from({ length: 10 }, (_, i) => `<i${i < tens(s.share) ? ' class="y"' : ''}></i>`).join('')}</span><b>${tens(s.share)} of 10</b></div>`;
  $('.fate', box).innerHTML = fill < 1 ? '<h3>Does it get in?</h3>' : `<h3>${TELL[B.end]}</h3>` + (B.one ? `<p>Ten soils like ${G.short}: how many let a drill past 2 cm?</p>${row('First sum', B.one)}${row('Second sum', B.two)}` : '<p>Neither sum covers hard, dry ground. It is harder than a lawn, and in a lawn the drills already mostly fail with a loose rope. So we count it as a no.</p>');
};
const decided = () => {
  const { B, G, soft } = S, w = soft ? `With ${soft} N on the rope` : 'With a loose rope';
  return `<b>${TELL[B.end]}.</b> ` + (!B.one ? 'The drills scrape over hard, dry ground.' : B.end === 'in' ? `${w} both sums let the drills start in ${G.short} at least every second time.` : B.end === 'out' ? `${w} both sums say the drills mostly scrape over ${G.short}.${soft < 1 ? ' Pull a little harder while it drills.' : soft > 1 ? ' Pull more softly, about 1 N: a harder pull drags it away.' : ''}`
    : `${w} the drills get past 2 cm in ${tens(B.one.share)} of 10 soils like ${G.short} by one sum, and in ${tens(B.two.share)} by the other.`) + ' Calculated, never tested.';
};

const ready = { f: 0, arm: 0, tight: 0, go: 0 };
let half = 0;                                           // phone: the half of the picture in which the last change shows
const show = () => {                                     // what is on the page at each stage: 0 ready, 1 landed, 2 pulled
  box.hidden = !stage; pull.hidden = stage !== 1; gauge.hidden = stage !== 2; pull.textContent = S.hold ? 'If it gets in: pull' : 'Pull the rope';
  button.textContent = stage ? 'Throw again' : 'Throw'; if (stage) meter();
};
const rest = () => { pose({ ...(stage === 2 ? DONE() : stage ? DOWN() : ready), pan: half }); show(); if (stage) verdict.innerHTML = stage === 2 ? sentences() : decided(); };
const stop = () => { cancelAnimationFrame(run); run = 0; };
const change = e => {
  if (e?.target.id) half = /k-(slope|mass|wheels)/.test(e.target.id) || (stage === 2 && e.target.name === 'soil') ? 1 : 0;
  if (!setUp()) return;
  stop(); build(); scale(); rest();
};

// plays a film of `len` seconds: tell = what the verdict says from when on, draw = the picture at a time
const film = (len, tell, draw) => {
  let t0 = 0, said = -1;
  const step = now => {
    t0 ||= now;
    const t = (now - t0) / 1000, i = tell.findLastIndex(([at]) => t >= at);
    if (i !== said) { said = i; verdict.textContent = tell[i][1]; }
    if (t < len) { draw(t); run = requestAnimationFrame(step); } else { run = 0; rest(); }
  };
  run = requestAnimationFrame(step);
};
// the meter belongs to the picture: bring it up under the picture when it is still below the window
const seeMeter = () => {
  const f = $('.toy .field'), under = getComputedStyle(f).position === 'sticky' ? 66 + f.offsetHeight : 66, r = box.getBoundingClientRect();
  if (r.top + Math.min(r.height, 230) > innerHeight) scrollBy({ top: r.top - under, behavior: calm ? 'auto' : 'smooth' });
};
const play = () => {
  stop(); stage = 1; half = 0;
  if (calm) { rest(); return seeMeter(); }
  box.hidden = pull.hidden = gauge.hidden = true; button.textContent = 'Throwing';
  const n = shot.path.length - 1, FLY = n * .02 / .8, BITE = FLY + .25, PRESS = BITE + 1.1, LEN = PRESS + 1.5, end = REST[S.B.end];
  film(LEN, [[0, 'It flies.'], [BITE, 'It is down. The drill arms swing out.'], [PRESS, S.soft ? 'The drills turn, and the rope pulls softly.' : 'The drills turn. Only the weight of the dart helps.']], t => {
    const p = clamp((t - PRESS) / 1.3);
    pose({ f: Math.max(.01, Math.min(t / .02 * .8, n)), arm: t < PRESS ? clamp((t - BITE) / 1) * REST.out : mix(REST.out, end, p) + Math.sin(t * 55) * .012 });
    if (t >= PRESS) { const first = box.hidden; box.hidden = false; meter(Math.min(.999, p)); if (first) seeMeter(); }
  });
};
const haul = () => {
  stop(); stage = 2;
  if (calm) { half = 1; rest(); return button.focus({ preventScroll: true }); }
  const { end, hold, B } = S, PAN = .7, PULL = PAN + (S.slim ? .55 : .1), GO = PULL + .8, LEN = GO + ({ nose: 1.1, back: 1.1, stuck: 1.3 }[end] || 2.6), from = REST[B.end], to = hold ? 1 : from;
  pull.hidden = true; button.focus({ preventScroll: true }); half = 1;
  film(LEN, [[0, hold ? 'Say the drills are in.' : 'The drills have no hold.'], [PULL, end === 'alone' ? 'The wheels turn.' : end === 'back' ? 'It is too steep.' : end === 'home' ? 'Nothing holds. The rope comes back.' : 'The rope goes tight.']], t =>
    pose({ f: 1e6, arm: mix(from, to, smooth(t, 0, .6)), on: smooth(t, .2, .6), pan: smooth(t, PAN, PAN + .5), tight: smooth(t, PULL, GO - .1), go: clamp((t - GO) / (LEN - GO)), spin: end === 'plough' || end === 'stuck' ? Math.max(0, t - PULL) * 260 : 0 }));
};
pull.addEventListener('click', haul);
button.addEventListener('click', play);
$('#toy').addEventListener('input', change);
let seenW = 0;
new ResizeObserver(() => { if (svg.clientWidth !== seenW) { seenW = svg.clientWidth; change(); } }).observe(svg);
change();

// ---------- "Would any of this help my robot?"  The sums are advise() in physics.js, the numbers come out of the reports.
{
  const say = $('#r-say'), pic = $('#r-pic'), of = n => $$(`input[name=${n}]`).find(i => i.checked).value, N = n => `${Math.max(0, Math.round(n))} N`, m = n => `${n} m`;
  const soilOf = { ...ground, lawn: '#4d6a35' }, called = { sand: 'dry sand', damp: 'damp sand', bed: 'a freshly dug bed', loam: 'settled soil', lawn: 'a lawn', hard: 'hard ground' };
  const L1 = HELP.light, T = n => n.toFixed(2);
  let own = false;                                         // has somebody moved the slider for the measured pull?
  const NAME = { throw: 'throw a scoop with the light launcher', lay: 'lay out a scoop by hand before you drive in', screw: 'set a screw before you drive in', today: "today's launcher" };
  const C = HELP.cases, some = ([a, b]) => `${a} of ${C.all} cases${b ? `, and perhaps in ${b} more` : ''}`;
  const EARLY = `<b>First: notice it early, stop, and drive back the way you came.</b> We read ${C.all} public reports of stuck robots. That would probably have helped in ${some(C.early)}. A scoop like ours in none.`;
  const title = a => a.way === 'back' ? 'Stop now, and drive back the way you came.' : a.way === 'none' ? 'No. Nothing we have drawn helps your robot here.' : a.way === 'today' ? "Perhaps, as a test: today's launcher might pull it out, if its drills get in."
    : a.way === 'screw' ? 'Perhaps: set a screw before you drive in. Only a test in the soil can tell if it holds.' : a.verdict === 'yes' ? `On paper, yes: ${NAME[a.way]}. It works while the pull stays under ${T(a.limit)} of the weight.` : `Too close to call: ${NAME[a.way]}. It would have nothing in reserve.`;
  const NEEDS = o => o.locked ? 'how hard sunk, locked wheels pull back. Measure it: pull the stuck robot with a scale, and divide by its weight' : `how hard your stuck robot pulls back while its wheels turn. We take ${T(shareFor(o)[1])} of its weight, but nobody has measured it. It could be anything from ${T(shareFor(o)[0])} to ${T(shareFor(o)[2])}. Pull it with a scale and set the slider`;
  const shareFor = o => shareOf({ ground: o.stuck ? o.ground : 'sand', locked: o.locked, total: o.mass });

  const decides = (a, o) => {
    if (a.way === 'back') return `<b>How early you notice.</b> A wheel that only begins to slip needs a small pull. Dug in to the axles, the same robot needs about ${N(o.mass * 9.81 * HELP.turning[1])}, and its own wheels give no more than about ${N(o.mass * 9.81 * HELP.drive)} on loose ground.`;
    const way = a.way === 'none' ? a.tried : a.way, t = a.turns;
    if (!a.hold) return `<b>Neither guess.</b> Nothing we have drawn gets a grip in ${called[o.ground]}.${o.ground === 'lawn' && !o.stuck ? ` The screw needs ${HELP.lawnTurn} N m there, more than its small motor may give. A person with a crank could turn it in.` : ''}`;
    if (way === 'screw' && a.way !== 'none') return `<b>The hold.</b> Nobody knows how deep the screw gets and what it holds there: our sums say ${N(a.hold[0])} to ${N(a.hold[2])}. If it passes its garden test with ${N(HELP.pass)}, the pull may be up to ${T(a.limit)} of the weight.${o.ground === 'damp' ? ' For damp sand we only have an older sum, and it is probably too kind.' : ''}`;
    if (way === 'screw') return `<b>How deep it gets.</b> By our sums a robot like yours can press the screw only part of the way in. There it holds about ${N(a.hold[1])}, somewhere between ${N(a.hold[0])} and ${N(a.hold[2])}. That is too little.`;
    if (way === 'today' && a.way !== 'none') return '<b>The hold.</b> It counts only if the drills get past the first 2 cm of soil, and that is an open question.';
    if (!t.need && !t.hold) return a.way === 'none' ? '<b>Neither guess.</b> Even at its good end each of them still leaves a no.' : '<b>Neither guess alone.</b> Even at its bad end each of them still leaves the same answer.';
    return t.need >= t.hold ? `<b>The pull it needs:</b> ${NEEDS(o)}.` : `<b>The hold:</b> ${way === 'today' ? 'what the drills hold, and whether they get in at all' : way === 'throw' ? 'what the small scoop holds after the little way it can dig' : 'what the scoop holds'}. Our sums say ${N(a.hold[0])} to ${N(a.hold[2])}.`;
  };
  const ways = { back: () => `<p>${EARLY}</p><p class="dim">Do not spin the wheels, that only digs the robot in. If it does not come back at the first try, it is stuck: choose "Stuck now". <a href="next.html#late">See how fast a wheel digs itself in</a></p>`,
    throw: () => `<p><b>We would still not build this next.</b> A person with a line is better wherever a person can stand. For the next crossing, setting an anchor before you drive in is lighter, and nothing flies.</p><p class="dim">Mind the way as well: ${m(L1.way[1])} are left to pull the robot forward, ${m(L1.way[0])} after a short throw and slow digging, and about ${m(L1.wayNeeded)} are needed. Loose dry sand only. The deck has to be ${L1.deck} cm long. No spring goes in before the police registry has answered.</p>`,
    lay: a => `<p class="dim">It has to slip 60 to 120 cm before it holds most. A person has to lay it down, how a robot could do it is not drawn.${a.big ? ` The small winch is too weak for this one. We counted the wiper motor, and a set of ${HELP.wiper.mass} kg.` : ''} It brings the robot back, not across.</p>`,
    screw: a => `<p class="dim">The robot turns it in, pulls on it as a test, then drives in with the line running out.${a.big ? ` The small winch is too weak for this one. We counted the wiper motor, and a set of ${HELP.wiper.mass} kg.` : ''} It brings the robot back, not across.</p>`,
    today: () => `<p class="dim">It is a test machine of about ${HELP.today.mass} kg, and it pulls from high up. Do the tipping test by hand first.</p>` };
  const instead = (a, o) => `<h3>What does help</h3><ul>${[
    a.free && a.free.way !== 'none' && `<b>Let the wheels turn.</b> With slowly turning wheels the pull falls from about ${N(a.need[1])} to ${N(a.free.need[1])}, and our answer would be: "${title(a.free)}"`,
    !o.stuck && '<b>Look for another way around,</b> or go in slowly and stop as soon as the wheels turn and the robot does not move on.',
    o.stuck && `<b>A person.</b> Up to ${HELP.lift} kg one person can lift it, or pull it out with a line. In a contest that costs points.`,
    `<b>A second robot with a tow line,</b> if it is much heavier or stands on firm ground. On sand one of 5 kg pulls only ${HELP.second[0]} to ${HELP.second[2]} N.`,
    '<b>Bigger wheels or tracks,</b> while the robot can still be changed.'].filter(Boolean).map(t => `<li>${t}</li>`).join('')}</ul>`;

  // the picture: the robot, its ground and the way out. 1 robot unit = 1 mm, made smaller; everything turns with the slope
  const blade = '<path d="M0 0L36-54L142-114L168-80Z" fill="var(--rope)"/>', spiral = Array.from({ length: 6 }, (_, i) => `M-13 ${16 + i * 13}l26-7v5l-26 7z`).join('');
  const scoop = (x, y, s, turn) => `<g transform="translate(${x} ${y}) scale(${s} .34) rotate(${turn})">${blade}</g>`;
  const person = x => `<g transform="translate(${x} 0)" stroke="var(--machine)" stroke-width="7" stroke-linecap="round" fill="none"><circle cx="8" cy="-94" r="11" fill="var(--machine)" stroke="none"/><path d="M6-78L14-40L0 0M14-40L32 0M7-72L-14-52L-34-52"/></g>`;
  const paint = (a, o) => {
    const s = .2 + .0065 * o.mass, w = a.way, sand = soilOf.sand, here = soilOf[o.ground], sunk = o.ground === 'lawn' || o.ground === 'hard' || o.ground === 'loam' ? 14 : 72, X = w === 'back' ? 400 : o.stuck ? 170 : w === 'none' ? 230 : 500, y = w === 'back' ? 14 * s : o.stuck || w !== 'none' ? (o.stuck ? sunk : 72) * s : 0, nose = X + 150 * s, tail = X - 350 * s, eye = y - 132 * s;
    const line = (x1, y1, x2, y2) => `<path d="M${x1} ${y1}L${x2} ${y2}" stroke="var(--rope)" stroke-width="4" stroke-linecap="round" fill="none"/>`;
    const far = 560, near = 120, light = `<g fill="none" stroke="var(--machine)" stroke-width="22" stroke-linecap="round"><path d="M-300-176L60-350M20-176V-330"/></g>`;
    const things = w === 'throw' ? scoop(far - 30, 44, .34, 0) + line(nose, eye + 6, far - 4, 18) : w === 'today' ? line(X + 230 * s, y - 553 * s, far - 38, -5) + `<g transform="translate(${far + 24} -6) scale(-.42 .42)">${dartSVG({ arm: 49.75, body: 'var(--machine)', drill: 'var(--rope)' })}</g>`
      : w === 'back' ? `<path d="M${tail - 14} ${eye + 20}H${tail - 130}" stroke="var(--rope)" stroke-width="9" fill="none"/><path d="M${tail - 124} ${eye}l-34 20 34 20z" fill="var(--rope)"/>` : w === 'lay' ? `<g transform="scale(-1 1)">${scoop(-near - 30, 44, .34, 0)}</g>` + line(tail, eye, near + 6, 18) : w === 'screw' ? `<path d="M${near - 3} -8h6V84l-3 12-3-12z" fill="var(--bone)"/><path transform="translate(${near} 0)" d="${spiral}" fill="var(--bone)"/>` + line(tail, eye, near, -4)
      : o.stuck ? line(nose, eye, far - 34, -52) + person(far) : `<path d="M${nose + 26} -96v94" stroke="var(--machine)" stroke-width="7"/><path d="M${nose + 26 - 24} -122h48l0 34h-48z" fill="var(--rope)"/>`;
    const words = { throw: [far, 62, 'scoop'], lay: [near, 62, 'scoop'], screw: [near + 104, 46, 'screw, drawn big'], today: [far, 64, 'dart'], back: [tail - 90, 40, 'drive back'], none: o.stuck ? [far, 40, 'a person with a line'] : [nose + 26, 34, 'stop here'] }[w], pale = !['sand', 'damp'].includes(o.stuck || words[0] < 330 ? o.ground : 'sand');
    pic.innerHTML = `<g transform="translate(0 165) rotate(${-o.slope} 360 0)"><path d="M-2400 0H3100V900H-2400Z" fill="${here}"/>${o.stuck ? '' : `<path d="M330 0H3100V900H640C470 300 380 60 330 0Z" fill="${sand}"/>`}
      ${w === 'throw' || w === 'today' || w === 'none' || w === 'back' ? things : ''}<g transform="translate(${X} ${y}) scale(${s})" color="var(--machine)">${rover()}${w === 'today' ? launcherSVG() : w === 'throw' ? light : ''}</g>${w === 'lay' || w === 'screw' ? things : ''}
      ${y ? `<path d="M${X - 380 * s} 0H${X + 190 * s}V${y + 10}H${X - 380 * s}Z" fill="${o.stuck ? here : sand}" fill-opacity=".8"/>` : ''}
      <text x="${words[0]}" y="${words[1] + 14}" text-anchor="middle" font-size="22" transform="rotate(${o.slope} ${words[0]} ${words[1]})" style="color:${pale ? 'var(--bone)' : '#1d140e'}">${words[2]}</text></g>`;
    pic.setAttribute('aria-label', `A robot of ${o.mass} kg, ${a.way === 'back' ? `beginning to slip on ${called[o.ground]}` : o.stuck ? `stuck in ${called[o.ground]}` : `before a patch of loose sand, with ${called[o.ground]} behind it`}${o.slope ? `, ${o.slope} degrees uphill` : ''}. ${title(a)}`);
  };

  const answer = () => {
    const o = { mass: val('r-mass'), slope: val('r-slope'), ground: of('r-ground'), locked: of('r-wheels') === 'locked', stuck: of('r-state') !== 'ahead' }, state = of('r-state'), u = shareFor(o); if (!own) $('#r-share').value = u[1].toFixed(2);
    o.share = own ? val('r-share') : null; const W = o.mass * 9.81, a = state === 'slip' ? { way: 'back', verdict: 'yes', need: HELP.slip.map(r => r * W), hold: null } : advise(o), way = a.way === 'none' ? a.tried : a.way;
    out('r-mass', o.mass + ' kg'); out('r-slope', o.slope ? o.slope + '\u00b0' : 'level');
    out('r-share', own ? `${T(o.share)}, yours` : `${T(u[1])}, our guess`); $('#r-again').hidden = !own;
    dispatchEvent(new Event('refill'));
    $('#r-where').textContent = state === 'slip' ? 'What ground is it on?' : o.stuck ? 'What ground is it stuck in?' : 'What ground is behind it?';
    const text = state === 'ahead' ? `First: stop at the first slip and drive back. ${a.way === 'none' ? 'Nothing we have drawn helps you here.' : `Besides that, ${a.verdict === 'yes' ? 'on paper' : 'perhaps'}: ${NAME[a.way]}.`}` : title(a); if (say.textContent !== text) say.textContent = text;
    say.dataset.v = a.verdict; paint(a, o);
    const r = n => Math.round(n), top = Math.max(60, ...a.need, ...(a.hold || [])), step = top <= 60 ? 20 : top <= 120 ? 40 : top <= 240 ? 80 : 160, list = [[own ? 'The pull it needs, by your number' : 'The pull it needs', ...a.need.map(r)]];
    if (state === 'slip') list.push(['What its own wheels can give', ...[HELP.drive, HELP.drive, HELP.drive].map(d => r(d * W))]);
    if (a.hold) list.push([{ throw: 'What the small scoop holds', lay: 'What the scoop holds', screw: 'What the screw holds', today: "What today's drills hold" }[way], ...a.hold.map(r)]);
    bars($('#r-bars'), list, { max: step * 3 * (top > step * 3 ? top / step / 3 : 1), ticks: [0, step, step * 2, step * 3] });
    const extra = a.total ? Math.round((a.total - o.mass) * 100) / 100 : 0;
    $('#r-why').innerHTML = `${extra ? `The pull counts everything that moves: ${o.mass} kg of robot and ${extra} kg of machine on it.` : 'The pull counts the robot alone.'}${a.hold ? { hold: ' The anchor sets the limit.', winch: ` The winch sets the limit, it gives ${N(a.most)}.`, tips: ` Tipping sets the limit: the rope lifts the rear wheels at about ${N(a.tips)}.` }[a.by] + (a.way === 'none' ? a.limit > 0 ? ` It could work only if the pull stayed under ${T(a.limit)} of the weight.` : ' It could not work even with wheels that cost nothing.' : '') : ''}${!o.stuck && o.slope ? ' The way back is downhill, so the weight helps.' : ''}${o.stuck && ['damp', 'bed'].includes(o.ground) ? ' For the wheels we took the number for dry sand, nobody has one for this ground.' : ''}${state === 'stuck' && ['loam', 'lawn', 'hard'].includes(o.ground) ? ' Lawn, settled soil and hard ground all use the wheel drag of wet grass.' : ''}${state === 'slip' ? ' Level ground, the wheels not dug in yet.' : ''}`;
    $('#r-more').innerHTML = (state === 'ahead' ? `<p>${EARLY}</p>` : '') + `<p>${decides(a, o)}</p>` + (a.way === 'none' ? instead(a, o) : ways[a.way](a));
  };
  $('#r-slope').max = HELP.uphill.deg;
  $('#ask').addEventListener('input', e => { if (e.target.id === 'r-share') own = true; else if (/^r-wheels|^r-ground|^r-state/.test(e.target.name || '')) own = own && e.target.name === 'r-state'; answer(); });
  $('#r-again').addEventListener('click', () => { own = false; answer(); $('#r-share').focus({ preventScroll: true }); });
  answer();
}
});
grappstar.def('js/why-page.js', (__out, __use, __load, fetch) => { 'use strict';
// Teams on the lists of the Australian Rover Challenge: every team is one small rover, stacked by year.
const { $, calm, whenNear } = __use('js/site.js');

const svg = $('.grow svg'), data = [[2023, 8], [2024, 14], [2025, 24], [2026, 30], [2027, 40]];
const one = (x, y, i) => `<g class="r" style="--i:${i}" transform="translate(${x} ${y})"><path d="M2 9.500 4.200 6.300h8.500l2-2.300 7.500-3 .8 1.400-7.300 4H27l2.500 1.700v2z"/><circle cx="7" cy="12" r="3.200"/><circle cx="16" cy="12" r="3.200"/><circle cx="25" cy="12" r="3.200"/></g>`;
svg.innerHTML = `<g fill="currentColor">${data.map(([y, n], c) => {
  const x = 18 + c * 126, cols = 3;
  return Array.from({ length: n }, (_, i) => one(x + (i % cols) * 34, 322 - Math.floor(i / cols) * 20, c * 8 + i)).join('')
    + `<text class="d" x="${x}" y="${322 - Math.ceil(n / cols) * 20 + 8}" font-size="28">${n}</text><text x="${x}" y="364" font-size="17">${y}</text>`;
}).join('')}</g><path d="M0 339H640" stroke="currentColor" stroke-width="2"/>`;
if (!calm) { svg.classList.add('wait'); whenNear(svg, () => svg.classList.remove('wait'), '-15%'); }
});
grappstar.start();
