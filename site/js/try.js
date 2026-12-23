// The toy: one throw and one pull, both from physics.js, both drawn to scale.
import { $, $$, calm, clamp, dartSVG } from './site.js';
import { shoot, pullNeeded, heaviest, tipsAt, programPull, PULL_STOP, SOILS } from './physics.js';
import { machine } from './rover.js';

const cap = t => t[0].toUpperCase() + t.slice(1), gauge = $('#gauge');
const svg = $('.scene'), verdict = $('.verdict');
const val = id => +$('#' + id).value, pickOf = n => $$(`input[name=${n}]`).find(i => i.checked).value;
const out = (id, t) => { $(`output[for=${id}]`).textContent = t; };
const ground = { loam: ['var(--loam)'], bed: ['#5d3d29'], damp: ['#a87f50'], sand: ['#c99f63'], hard: ['#8a4a2a'] };
const XMIN = -.6, XMAX = 6.4;   // metres shown by the throw drawing
const throwBox = w => ({ wa: w < 760 ? w : w * .6, gy: w < 760 ? w * .42 : Math.min(w * .27, 380) });
let shot = null, key = '', fly = 0;

const draw = () => {
  const w = svg.clientWidth; if (!w) return;
  const springs = +pickOf('springs'), soil = pickOf('soil'), mass = val('k-mass'), slope = val('k-slope'), wheel = val('k-wheels'), pitch = val('k-pitch');
  out('k-mass', mass + ' kg'); out('k-slope', slope + '°'); out('k-wheels', wheel < 0 ? 'nothing' : wheel + '°'); out('k-pitch', pitch + '°');
  const k2 = springs + '/' + pitch;
  if (k2 !== key) { key = k2; shot = shoot({ springs, pitch }); play(); }
  const alone = wheel < 0 ? null : wheel, need = pullNeeded({ mass, slope, wheelsAlone: alone }), G = SOILS[soil], hold = G.hold, tips = tipsAt({ mass, slope }), n1 = Math.max(1, Math.round(need)), tn = Math.round(tips), slim = w < 760;

  // left: the throw. right (below on a phone): the slope
  const wa = slim ? w : w * .6, wb = slim ? w : w * .4, ha = slim ? w * .42 : Math.min(w * .27, 380), hb = slim ? w * .62 : ha, H = slim ? ha + hb + 40 : ha + 60;
  svg.setAttribute('viewBox', `0 0 ${w} ${H}`); svg.style.height = H + 'px';
  const k = wa / (XMAX - XMIN), gy = ha, X = x => (x - XMIN) * k, Z = z => gy - z * k;
  const [col] = ground[soil], fs = slim ? 14 : 16;
  const p = shot.path.map(q => X(q.x).toFixed(1) + ' ' + Z(q.z).toFixed(1)).join('L');
  const range = shot.landed ? shot.range : 0;
  // three limits: what the program gives with these springs at this distance, two thirds of the tipping pull, four fifths of what the ground holds
  const prog = programPull({ springs, dist: range }), pn = Math.floor(prog), safe = Math.min(tips * 2 / 3, hold * .8);

  // the slope drawing, in its own units: the rover is drawn at half a metre long whatever it weighs
  const ox = slim ? 0 : wa, oy = slim ? ha + 40 : 0, a = slope * Math.PI / 180, kr = wb / 1900, gx0 = ox, run = wb, rise = Math.tan(a) * run;
  const base = oy + hb - (slim ? 0 : 0), y0 = base, yAt = x => y0 - Math.tan(a) * (x - ox) * clamp((hb * .74) / Math.max(rise, 1), 0, 1);
  const real = rise > hb * .74, aa = real ? Math.atan(hb * .74 / run) : a, deg = aa * 180 / Math.PI;
  const cx = ox + wb * .3, cy = yAt(cx), dx = ox + wb * .84, dy = yAt(dx);
  // the rope leaves at the tip of the rail (232 ahead, 553 up in the drawing) and follows the machine when it falls
  const fall = !hold ? 0 : !tips ? -34 : need > tips ? 24 : 0, foot = tips ? 92 : -268;
  const turn = (x, y, d) => { const r = d * Math.PI / 180; return [x * Math.cos(r) - y * Math.sin(r), x * Math.sin(r) + y * Math.cos(r)]; };
  const nose = turn(232 - foot, -553, fall), [rx, ry] = turn(nose[0] + foot, nose[1], -deg);
  svg.innerHTML = `
    <path d="M0 ${gy}H${wa}V${slim ? ha + 34 : H}H0Z" fill="${col}"/>
    <path d="M${ox} ${y0}L${ox + wb} ${yAt(ox + wb)}V${H}H${ox}Z" fill="${col}"/>${slim ? '' : `<path d="M${wa} ${gy}V${H}" stroke="var(--sky3)" stroke-opacity=".0"/>`}
    <g font-size="${fs - 2}" style="color:var(--bone)">${Array.from({ length: 7 }, (_, i) => `<path d="M${X(i)} ${gy}v7" stroke="var(--bone)" stroke-width="2"/><text x="${X(i)}" y="${gy + 23}" text-anchor="middle">${i}${i === 6 ? ' m' : ''}</text>`).join('')}</g>
    <g transform="translate(${X(0)} ${gy}) scale(${k / 1000})">${machine()}</g>
    <path d="M${p}" fill="none" stroke="var(--mark)" stroke-width="${slim ? 2 : 3}" stroke-dasharray="2 8" stroke-linecap="round"/>
    <circle cx="${X(range)}" cy="${gy}" r="${slim ? 5 : 7}" fill="var(--mark)"/>
    <text class="d" x="${slim && range > 5.2 ? w - 10 : X(range) + 14}" y="${gy - (slim && range > 5.2 ? 22 : 14)}" text-anchor="${slim && range > 5.2 ? 'end' : 'start'}" font-size="${slim ? 20 : 30}">${range.toFixed(1)} m</text>
    <path data-l fill="none" stroke="var(--rope)" stroke-width="2"/><g data-d visibility="hidden"><g transform="scale(${-k / 1000 * 1.2} ${k / 1000 * 1.2}) translate(-82 0)">${dartSVG({ arm: 0 })}</g></g>
    <g transform="translate(${cx} ${cy}) rotate(${-deg}) scale(${kr})"><g class="nose" style="transform-origin:${foot}px 0;transform:rotate(${fall}deg)">${machine()}</g></g>
    <g transform="translate(${dx} ${dy}) rotate(${-deg}) scale(${-kr * 1.25} ${kr * 1.25}) translate(-80 -21)" color="${hold ? 'currentColor' : 'var(--on-sky2)'}">${dartSVG({ arm: hold ? 49.75 : 0, body: 'var(--machine)', drill: hold ? '#f4e4cc' : 'var(--machine)' })}</g>
    <path d="M${cx + rx * kr} ${cy + ry * kr}L${dx - 95 * kr * 1.25 * Math.cos(aa)} ${dy + 95 * kr * 1.25 * Math.sin(aa) - 20 * kr}" stroke="var(--rope)" stroke-width="${slim ? 2 : 3}"/>
    ${real ? `<text x="${ox + wb - 12}" y="${H - 12}" text-anchor="end" font-size="${fs - 2}" style="fill:var(--bone)">slope drawn flatter than it is</text>` : ''}`;

  const say = [];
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
  verdict.innerHTML = say.join(' ');

  // the same as a scale: what is needed against what the ground should hold
  const max = 78.48, pc = n => Math.min(100, n / max * 100).toFixed(2) + '%';
  gauge.innerHTML = `<div class="hrow"><b>${hold ? 'The ground should hold' : 'No number for hard ground'}</b><div class="lane">${hold ? `<i class="range" style="left:${pc(G.lo)};width:${pc(G.hi - G.lo)}"></i><i class="tick" style="left:${pc(hold)}"></i>` : ''}</div></div>
    <div class="hrow need"><b>The rope has to pull</b><div class="lane">${tips && tips < max ? `<i class="edge${tips > 52 ? ' l' : ''}" style="left:${pc(tips)}"><span>${tn} N, tips over</span></i>` : ''}<i class="amount" style="width:${pc(need)}"></i><span class="say2${need > 62 ? tips < 30 ? ' in r' : ' in' : ''}" style="left:${need > 62 ? (tips < 30 ? 'auto;right:10px' : '0') + ';color:var(--rope-ink)' : pc(need)}">${need <= 0 ? 'nothing' : need > max ? n1 + ' N, off the scale' : n1 + ' N'}</span></div></div>
    <div class="hrow axis" aria-hidden="true"><b></b><div class="lane">${[0, 2, 4, 6, 8].map(k => `<span style="left:${pc(k * 9.81)}">${k}${k === 8 ? ' kg' : ''}</span>`).join('')}</div></div>`;
};

// the throw, once, whenever springs or rail change
const play = () => {
  if (calm) return;
  cancelAnimationFrame(fly); const t0 = performance.now();
  const step = t => {
    const g = $('[data-d]', svg), l = $('[data-l]', svg); if (!g) { fly = requestAnimationFrame(step); return; }
    const f = Math.max(0, t - t0) / 1000 * .8 / .02, i = Math.min(Math.floor(f), shot.path.length - 1), q = shot.path[i], n = shot.path[Math.min(i + 1, shot.path.length - 1)], m = shot.path[Math.max(0, i - 1)];
    const { wa, gy } = throwBox(svg.clientWidth), k = wa / (XMAX - XMIN), X = x => (x - XMIN) * k, Z = z => gy - z * k;
    g.setAttribute('visibility', 'visible');
    g.setAttribute('transform', `translate(${X(q.x)} ${Z(q.z)}) rotate(${Math.atan2(-(n.z - m.z), n.x - m.x || .001) * 180 / Math.PI})`);
    l.setAttribute('d', 'M' + q.line.map(a => X(a[0]).toFixed(1) + ' ' + Z(a[1]).toFixed(1)).join('L'));
    if (f < shot.path.length + 25) fly = requestAnimationFrame(step);
  };
  fly = requestAnimationFrame(step);
};
$('#toy').addEventListener('input', draw);
$('#toy').addEventListener('change', draw);
new ResizeObserver(draw).observe(svg);
draw();
