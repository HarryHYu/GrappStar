// The toy: one throw and one pull, both from physics.js, both drawn to scale. "Throw" plays them one after the other:
// the dart flies and lands, and a meter shows whether the drills get past the first 2 cm. That is an open question, so the page stops there.
// The second button plays the rest as if they were in: the rope goes tight, and the rover drives, or tips, or the dart ploughs.
import L from './shapes-launcher.js';
import { $, $$, calm, clamp, mix, smooth, dartSVG } from './site.js';
import { shoot, pullNeeded, heaviest, tipsAt, programPull, PULL_STOP, SOILS, bite, advise, shareOf, HELP } from './physics.js';
import { launcherSVG, rover } from './rover.js';
import { bars } from './holds.js';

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
