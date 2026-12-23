// The launcher's gears in side view. Outlines, tooth counts and angles are the real ones, only the speed is not:
// the real draw takes about a minute and stops after each of its 24 steps to wind up loose rope.
import L from './shapes-launcher.js';
import { $, $$, calm, clamp, dartSVG, mix, smooth, whileSeen } from './site.js';

const DEG = Math.PI / 180;
const DRAW = 424.8, LET = 431.9, TURN = 40 / 26 * 360;      // degrees of the small drive gear: full draw, the last tooth lets go, one turn of the big gear
const MM = 26 / 40 * DEG * 50;                               // millimetres of sled for each of these degrees
const PLAY = 36, COLLAR = 29, RD = 26;                       // free play of the main shaft, what the collar needs of it, radius of the rope on the drum
const UP = 85;                                               // height of the rope over the main shaft, measured square to the rail
const g = (id, c, inner) => `<g data-g="${id}" transform="translate(${c[0].toFixed(2)} ${c[1].toFixed(2)})"><g>${inner}</g></g>`;
const path = (k, a) => `<path d="${L[k]}" fill-rule="evenodd" ${a}/>`;

export function mechanism(root) {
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
