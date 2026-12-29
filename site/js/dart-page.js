// The dart's page: the close-up, the way of the pull through the dart, and how it stands up.
import DART from './shapes-dart.js';
import LANDINGS from './data-landings.js';
import { $, $$, calm, clamp, smooth, dartSVG } from './site.js';
import { bench } from './bench.js';
import { holds } from './holds.js';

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
    $('#r-stop').textContent = old ? '0 N' : Math.round(F * 198 / 75) + ' N';
    $('#r-motor').textContent = old ? (F * .9 / 49).toFixed(1) + ' N m' : '0.00 N m';
    $('#r-motor').parentElement.classList.toggle('bad', old && F * .9 / 49 > .21);
    say.textContent = old
      ? F * .9 / 49 > .21 ? 'In the old layout the tips pointed the other way. By our sums the pull would have folded the arms shut, against a motor that can only give 0.21 N m. That design was dropped.' : 'In the old layout the tips pointed the other way, so nothing but the small arm motor kept the drills down.'
      : F === 0 ? 'No pull. The arms rest on their stops.'
      : F < 3 ? 'Every ground in our sums should hold this.'
      : F <= 14 ? 'In dry sand the dart should let go somewhere here, at 3 to 14 N. Best guess 6.'
      : F < 20 ? 'By our sums dry sand has let go. Settled garden soil should hold, if the drills are in.'
      : F <= 40 ? 'Settled, moist garden soil should let go somewhere between 20 and 60 N. Best guess 38, the weight of about 4 kg.'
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
if ($('.stand')) {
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
