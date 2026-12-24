// The open data page. The tables stand in the page already; this sorts and filters them, opens a line,
// and draws the figures out of the same text that can be downloaded.
import { $, $$ } from './site.js';
import { readCSV } from './csv.js';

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
    const key = b => b.dataset[by], n = ['n', 'kg', 'force', 'times', 'share'].includes(by);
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
    k.addEventListener('click', () => { up = by === t.dataset.by ? !up : !['kg', 'force', 'times', 'share'].includes(t.dataset.by); by = t.dataset.by; order(); });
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
