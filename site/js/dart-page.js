// The dart's page: the close-up, the way of the pull through the dart, and how it stands up.
import DART from './shapes-dart.js';
import LANDINGS from './data-landings.js';
import { $, $$, calm, clamp, dartSVG } from './site.js';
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

// ---------- how it stands up: 80 simulated landings, each at the angle it came to rest, further out = slower
{
  const small = matchMedia('(max-width:640px)').matches ? 13 : 8.5;
  const svg = $('.stand svg'), tip = $('.stand .say'), R = t => 26 + t * 7.2, idle = tip.textContent;
  const at = (roll, t) => { const a = (roll + 90) * Math.PI / 180; return [Math.cos(a) * R(t), Math.sin(a) * R(t)]; };
  svg.innerHTML = [5, 10, 15].map(t => `<circle r="${R(t)}" fill="none" stroke="currentColor" stroke-opacity=".35"/><text x="${R(t) * .7071 + 3}" y="${-R(t) * .7071 - 3}" font-size="${small - 1}">${t} s</text>`).join('')
    + `<g><rect x="-13" y="-8.600" width="26" height="17.200" rx="3" fill="currentColor"/><rect x="-9" y="-10.500" width="18" height="3" rx="1.500" fill="var(--mark)"/><path d="M-16-4h3v7h-3zM13-4h3v7h-3z" fill="currentColor"/></g>`
    + LANDINGS.map(([roll, t], i) => { const [x, y] = at(roll, t); return `<circle data-i="${i}" cx="${x}" cy="${y}" r="2.900" fill="none" stroke="currentColor" stroke-width="1.500"/>`; }).join('')
    + `<text y="${163 + small * .6}" font-size="${small}" text-anchor="middle">landed on its belly</text><text y="${small > 9 ? -164 : -162}" font-size="${small}" text-anchor="middle">landed on its back</text>`;
  svg.addEventListener('pointermove', e => {
    const p = svg.createSVGPoint(); p.x = e.clientX; p.y = e.clientY;
    const q = p.matrixTransform(svg.getScreenCTM().inverse());
    let best = 9, hit = null;
    for (const l of LANDINGS) { const [x, y] = at(l[0], l[1]), d = Math.hypot(x - q.x, y - q.y); if (d < best) { best = d; hit = l; } }
    tip.textContent = hit ? `Came to rest ${Math.abs(hit[0])} degrees from belly down, upright after ${hit[1]} seconds.` : idle;
  });
  svg.addEventListener('pointerleave', () => { tip.textContent = idle; });
}
