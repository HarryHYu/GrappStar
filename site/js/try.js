// The toy: one throw and one pull, both from physics.js, both drawn to scale. "Throw" plays them one after the other:
// the dart flies, the drills go in, the rope goes tight, and then the rover drives, or tips, or the dart ploughs.
import L from './shapes-launcher.js';
import { $, $$, calm, clamp, mix, smooth, dartSVG } from './site.js';
import { shoot, pullNeeded, heaviest, tipsAt, programPull, PULL_STOP, SOILS } from './physics.js';
import { launcherSVG, rover } from './rover.js';

const cap = t => t[0].toUpperCase() + t.slice(1), gauge = $('#gauge');
const svg = $('.scene'), verdict = $('.verdict'), button = $('.throw');
const val = id => +$('#' + id).value, pickOf = n => $$(`input[name=${n}]`).find(i => i.checked).value;
const out = (id, t) => { $(`output[for=${id}]`).textContent = t; };
const ground = { loam: 'var(--loam)', bed: '#5d3d29', damp: '#a87f50', sand: '#c99f63', hard: '#8a4a2a' };
const FULL = 49.75, HARD = 13, GAP = 420;      // degrees the drill arms reach, and in hard ground; how far rover or dart move in the picture, in the rover's millimetres
let shot = null, key = '', S = null, thrown = false, run = 0, el = {};

const rot = (x, y, d) => { const r = d * Math.PI / 180; return [x * Math.cos(r) - y * Math.sin(r), x * Math.sin(r) + y * Math.cos(r)]; };
const car = cls => `<g class="${cls}">${rover({ cls: 'wh' })}${launcherSVG()}</g>`;
const crumbs = (n, w, up) => Array.from({ length: n + 1 }, (_, i) => `${(i / n * w - w / 2).toFixed(0)} ${(-Math.sin(i / n * Math.PI) * up * (.72 + .28 * Math.sin(i * 7.3))).toFixed(1)}`).join('L');

// everything that follows from the settings
const setUp = () => {
  const w = svg.clientWidth; if (!w) return false;
  const springs = +pickOf('springs'), soil = pickOf('soil'), mass = val('k-mass'), slope = val('k-slope'), wheel = val('k-wheels'), pitch = val('k-pitch');
  out('k-mass', mass + ' kg'); out('k-slope', slope + '°'); out('k-wheels', wheel < 0 ? 'nothing' : wheel + '°'); out('k-pitch', pitch + '°');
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
  S = { w, springs, soil, mass, slope, alone, need, G, hold, tips, range, prog, safe, slim, H, base, wa, wb, k, XMIN, XMAX, aa, deg: aa * 180 / Math.PI, flat, kr, ox: wa, end, col: ground[soil] };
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
    <g data-g="lens"><g clip-path="url(#lens)"><circle r="${r}" fill="var(--sky2)"/><path d="M${-r} ${r * .02}H${r}V${r}H${-r}Z" fill="${col}"/><g data-g="near" transform="scale(${-r / 100} ${r / 100}) translate(-84 -19)"></g></g><circle r="${r}" fill="none" stroke="var(--on-sky)" stroke-width="2"/></g>
    <g transform="translate(${cx} ${cy}) rotate(${-deg}) scale(${kr})"><path data-g="rut" fill="#1b0d06" fill-opacity=".34"/><g data-g="car">${car('two')}</g><path data-g="soil" d="M-400 60V6L${crumbs(11, 800, 26)}L400 6V60Z" fill="${col}"/>
      <path data-g="furrow" fill="#1b0d06" fill-opacity=".4"/><g data-g="hold"><g transform="scale(-1.25 1.25) translate(-80 -21)"></g></g><path data-g="heap" d="M${crumbs(9, 190, 58)}Z" fill="${col}" stroke="#1b0d06" stroke-opacity=".25" stroke-width="4"/></g>
    <path data-g="rope" fill="none" stroke="var(--rope)" stroke-width="${slim ? 2.4 : 3.4}" stroke-linecap="round"/>`;
  el = {}; $$('[data-g]', svg).forEach(e => { el[e.dataset.g] = e; });
  el.turn = $$('.two .wh>g>g', svg);
  el.arms = {};
  S.W = W;
};
const dartIn = (g, arm, o) => { const id = g.dataset.g + arm.toFixed(1); if (el.arms[g.dataset.g] !== id) { el.arms[g.dataset.g] = id; (g.dataset.g === 'near' ? g : g.firstElementChild).innerHTML = dartSVG({ arm, ...o }); } };

// one picture. f: sample of the flight, arm: 0 to 1 drills in, pan: phone only, which half is seen, tight: 0 slack rope to 1, go: 0 to 1 of what happens at the end
const pose = ({ f = 0, arm = 0, pan = 0, tight = 0, go = 0, spin = 0 }) => {
  const there = f >= shot.path.length - 1 ? smooth(arm, .45, .8) : 0;         // the slope gets its dart and its rope once the drills are in
  el.hold.style.opacity = el.rope.style.opacity = there;
  const { X, Z, base, k, w, H, end, kr, deg, cx, cy, hold, slim, tips } = S, n = shot.path.length - 1, i = Math.min(Math.floor(f), n), q = shot.path[i], b = shot.path[Math.min(i + 1, n)], c = shot.path[Math.max(0, i - 1)], up = f > 0;
  svg.setAttribute('viewBox', `${slim ? pan * w : 0} 0 ${w} ${H}`);
  const landed = f >= n, reach = arm * (hold ? FULL : HARD);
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
const DONE = { f: 1e6, arm: 1, pan: 1, tight: 1, go: 1 };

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
  return say.join(' ');
};

// the same as a scale: what is needed against what the ground should hold
const scale = () => {
  const { need, G, hold, tips } = S, n1 = Math.max(1, Math.round(need)), tn = Math.round(tips), max = 78.48, pc = n => Math.min(100, n / max * 100).toFixed(2) + '%';
  gauge.innerHTML = `<div class="hrow"><b>${hold ? 'The ground should hold' : 'No number for hard ground'}</b><div class="lane">${hold ? `<i class="range" style="left:${pc(G.lo)};width:${pc(G.hi - G.lo)}"></i><i class="tick" style="left:${pc(hold)}"></i>` : ''}</div></div>
    <div class="hrow need"><b>The rope has to pull</b><div class="lane">${tips && tips < max ? `<i class="edge${tips > 52 ? ' l' : ''}" style="left:${pc(tips)}"><span>${tn} N, tips over</span></i>` : ''}<i class="amount" style="width:${pc(need)}"></i><span class="say2${need > 62 ? tips < 30 ? ' in r' : ' in' : ''}" style="left:${need > 62 ? (tips < 30 ? 'auto;right:10px' : '0') + ';color:var(--rope-ink)' : pc(need)}">${need <= 0 ? 'nothing' : need > max ? n1 + ' N, off the scale' : n1 + ' N'}</span></div></div>
    <div class="hrow axis" aria-hidden="true"><b></b><div class="lane">${[0, 2, 4, 6, 8].map(k => `<span style="left:${pc(k * 9.81)}">${k}${k === 8 ? ' kg' : ''}</span>`).join('')}</div></div>`;
};

const ready = { f: 0, arm: 0, pan: 0, tight: 0, go: 0 };
let half = 0;                                           // phone: the half of the picture in which the last change shows
const rest = () => { pose(thrown ? { ...DONE, pan: half } : { ...ready, pan: half }); if (thrown) verdict.innerHTML = sentences(); };
const stop = () => { cancelAnimationFrame(run); run = 0; button.textContent = thrown ? 'Throw again' : 'Throw'; };
const change = e => {
  if (e?.target.id) half = /k-(slope|mass|wheels)/.test(e.target.id) || (thrown && e.target.name === 'soil') ? 1 : 0;
  if (!setUp()) return;
  stop(); build(); scale(); rest();
};

const play = () => {
  stop(); thrown = true;
  if (calm) { half = 1; button.textContent = 'Throw again'; return rest(); }
  button.textContent = 'Throwing';
  const n = shot.path.length - 1, FLY = n * .02 / .8, BITE = FLY + .25, PAN = BITE + 1.7, PULL = PAN + (S.slim ? .55 : .1), GO = PULL + .8, STOP = GO + ({ nose: 1.1, back: 1.1, stuck: 1.3 }[S.end] || 2.6);
  const hold = S.hold, tell = [[0, 'It flies.'], [BITE, hold ? 'The drills go in.' : 'The drills scrape. The ground is too hard.'], [PULL, S.end === 'alone' ? 'The wheels turn.' : S.end === 'back' ? 'It is too steep.' : S.end === 'home' ? 'Nothing holds. The rope comes back.' : 'The rope goes tight.']];
  let t0 = 0, said = -1;
  const step = now => {
    t0 ||= now;
    const t = (now - t0) / 1000, i = tell.findLastIndex(([at]) => t >= at);
    if (i !== said) { said = i; verdict.textContent = tell[i][1]; }
    const tight = smooth(t, PULL, GO - .1);
    pose({ f: Math.max(.01, Math.min(t / .02 * .8, n)), arm: clamp((t - BITE) / 1.4), pan: smooth(t, PAN, PAN + .5), tight, go: clamp((t - GO) / (STOP - GO)),
      spin: S.end === 'plough' || S.end === 'stuck' ? Math.max(0, t - PULL) * 260 : 0 });
    if (t < STOP) run = requestAnimationFrame(step);
    else { run = 0; half = 1; button.textContent = 'Throw again'; verdict.innerHTML = sentences(); }
  };
  run = requestAnimationFrame(step);
};
button.addEventListener('click', play);
$('#toy').addEventListener('input', change);
let seenW = 0;
new ResizeObserver(() => { if (svg.clientWidth !== seenW) { seenW = svg.clientWidth; change(); } }).observe(svg);
change();
