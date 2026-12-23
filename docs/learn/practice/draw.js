// All drawings of the practice page. FIG: pictures for the sums, made from the fresh numbers. LIVE: drawings that answer to a
// slider or a choice. Everything is drawn on 340 units width; colours come from style.css through the class names.

const txt = (x, y, s, o = {}) => `<text x="${x}" y="${y}"${o.a ? ` text-anchor="${o.a}"` : ''} class="${o.c || ''}"${o.t ? ` transform="${o.t}"` : ''}>${s}</text>`;
const lin = (x1, y1, x2, y2, c = 'k') => `<path d="M${x1} ${y1}L${x2} ${y2}" class="${c}"/>`;
const arr = (x1, y1, x2, y2, c = 'k') => { const a = Math.atan2(y2 - y1, x2 - x1), h = 8, p = s => `${(x2 - h * Math.cos(a + s)).toFixed(1)} ${(y2 - h * Math.sin(a + s)).toFixed(1)}`;
  return `<path d="M${x1} ${y1}L${x2} ${y2}M${p(.5)}L${x2} ${y2}L${p(-.5)}" class="${c}"/>`; };
const ground = (y, h, w = 340) => `<path class="soil" d="M-20 ${y}l24 1 18-2 26 2 20-1 34 2 22-2 30 1 26-1 32 2 24-2 30 1 22-1 34 2 26-2V${y + h}H-20Z"/>`;
const rotor = (cx, cy, r, n, a = 0, c = 'metal', gap = 0) => { // a gear; gap = number of teeth that are missing
  const p = []; for (let i = 0; i < n; i++) { const t = a + i / n * 2 * Math.PI, w = Math.PI / n, out = i < n - gap ? r + 3 : r - 3, at = (q, d) => `${(cx + q * Math.cos(d)).toFixed(1)} ${(cy + q * Math.sin(d)).toFixed(1)}`;
    p.push(at(r - 3, t - w), at(r - 3, t - w * .5), at(out, t - w * .3), at(out, t + w * .3), at(r - 3, t + w * .5)); }
  return `<path class="${c}" d="M${p.join('L')}Z"/>`; };
const spring = (x1, y1, x2, y2, n = 12, w = 6) => { const L = Math.hypot(x2 - x1, y2 - y1), ux = (x2 - x1) / L, uy = (y2 - y1) / L; let d = `M${x1} ${y1}`;
  for (let i = 0; i <= n * 2; i++) { const s = (i + .5) / (n * 2 + 1) * L, k = i % 2 ? w : -w; d += `L${(x1 + ux * s - uy * k).toFixed(1)} ${(y1 + uy * s + ux * k).toFixed(1)}`; } return `<path class="spr" d="${d}L${x2} ${y2}"/>`; };
const dart = (o = {}) => { const p = DART.pivots, g = (q, a, s) => `<g transform="translate(${q[0]} ${-q[2]}) rotate(${a})">${s}</g>`, arm = o.arm ?? 0;
  return g(p.arm, arm, `<path class="screw" d="${DART.drill}"/>`) + `<path class="skin" d="${DART.covers}"/><path class="nose" d="${DART.nose}"/><path class="body" fill-rule="evenodd" d="${DART.frame}"/>`
    + g(p.leg, o.leg || 0, `<path class="leg" d="${DART.leg}"/>`) + g(p.arm, arm, `<path class="arm" d="${DART.arm}"/>`); };
// the test rover with the launcher on its back: 0 0 on the ground under the front axle, units of about 0.43 for one millimetre at k = 1
const roverPic = (o = {}) => { const b = o.b || 30, x = -b * 2.4; return `<g class="rover"><path class="body" d="M${x - 14} -26H14l8 7v7H${x - 14}Z"/><circle class="wheel" cx="${x}" cy="-15" r="15"/><circle class="wheel" cx="0" cy="-15" r="15"/><circle class="hub" cx="${x}" cy="-15" r="5"/><circle class="hub" cx="0" cy="-15" r="5"/>`
  + (o.bare ? '' : `<path class="body" d="M${x / 2 - 26} -30h52v5h-52Z"/><path class="metal" d="M${x / 2 - 18} -30l8 -46 8 0 12 46Z"/><path class="rail" d="M${x / 2 - 30} -66L${x / 2 + 38} -112"/><path class="screw" d="M${x / 2 - 8} -85l22 -15 5 7 -22 15Z"/>`) + '</g>'; };
const deg = a => a * Math.PI / 180;

const FIG = {
  scale: p => [130, ground(98, 40)
    + `<g transform="translate(196 87) scale(.55)">${dart({ arm: 49.75 })}</g>`
    + `<path class="rope" d="M283 88L126 60"/><path class="body" d="M66 40h50a10 10 0 0 1 10 10v20a10 10 0 0 1-10 10H66Z"/><path class="k" d="M66 46H44a12 12 0 0 0-12 12v4a12 12 0 0 0 12 12h22"/>`
    + `<rect class="glass" x="70" y="47" width="50" height="26" rx="4"/>` + txt(95, 65, nice(p.kg, 1) + ' kg', { a: 'middle', c: 'on' }) + txt(196, 48, 'pull = ? N', { a: 'middle', c: 'big' })],
  area: p => areaFig(p.x2, 1, p.n),
  hang: p => [184, lin(60, 14, 280, 14, 'k2') + spring(110, 14, 110, 66, 14, 7) + txt(110, 90, 'alone', { a: 'middle' }) + spring(220, 14, 220, 110, 14, 7)
    + `<path class="body" d="M202 116h36l8 40h-52Z"/>` + txt(220, 143, nice(p.kg, 1) + ' kg', { a: 'middle', c: 'inv' }) + lin(140, 66, 200, 66, 'dash') + arr(165, 68, 165, 108, 'acc') + lin(150, 110, 200, 110, 'dash') + txt(156, 94, '?', { a: 'end', c: 'big' }) + txt(220, 177, 'one spring', { a: 'middle' })],
  speed: p => { const w = 300 * p.loss / p.e; return [150, `<path class="rail" d="M30 58H250"/>` + spring(150, 48, 246, 48, 10, 6) + `<path class="metal" d="M96 38h44v20H96Z"/>` + `<g transform="translate(196 44) scale(-.62 .62)">${dart()}</g>`
    + arr(256, 40, 322, 40, 'acc') + txt(290, 28, 'v = ?', { a: 'middle', c: 'big' }) + `<rect class="fillw" x="20" y="92" width="${w.toFixed(1)}" height="20"/><rect class="filla" x="${20 + w}" y="92" width="${300 - w}" height="20"/>`
    + txt(20, 132, 'rubbing', {}) + txt(320, 132, `moves ${p.g} g`, { a: 'end' }) + txt(170, 84, p.e + ' J', { a: 'middle' })]; },
  throw: p => { const f = throwBy(p.v), k = 40, X = m => 34 + m * k, Y = h => 128 - h * k; let a = '', b = ''; for (let i = 0; i <= 24; i++) { const t = f.t * i / 24, y = Y(.47 + f.vy * t - G / 2 * t * t).toFixed(1), x = f.vx * t; a += (i ? 'L' : 'M') + X(x).toFixed(1) + ' ' + y; b += (i ? 'L' : 'M') + X(x - .5 * 1.804 * t * t).toFixed(1) + ' ' + y; }
    return [160, ground(128, 40) + `<path class="rail" d="M16 122L${X(0)} ${Y(.47)}"/><path class="dash" d="${a}"/><path class="acc" d="${b}"/>` + txt(X(f.x), 122, '', {}) + lin(X(0), 138, X(f.x - f.lost), 138, 'inv-l') + txt((X(0) + X(f.x - f.lost)) / 2, 153, '? m', { a: 'middle', c: 'onsoil' }) + txt(332, 18, 'dashed: without the line', { a: 'end' })]; },
  gears: p => { const r = 20 + p.z / 40 * 24; return [170, rotor(196, 84, 60, 40, 0, 'metal') + rotor(196 - 62 - r * .9, 84, r * .9, p.z, .06, 'metal2') + `<circle class="hub" cx="196" cy="84" r="6"/><circle class="hub" cx="${196 - 62 - r * .9}" cy="84" r="5"/>`
    + txt(196, 112, '40 teeth', { a: 'middle', c: 'inv' }) + txt(196 - 62 - r * .9, 84 + r + 18, p.z + ' teeth', { a: 'middle' }) + arr(196, 21, 318, 21, 'acc') + txt(326, 44, `${p.n} × ${nice(p.f, 1)} N`, { a: 'end' }) + lin(196, 78, 196, 24, 'dash') + txt(202, 60, '50 mm', { c: 'inv' }) + txt(196 - 62 - r * .9, 84 - r - 10, '? N m', { a: 'middle', c: 'big' })]; },
  drum: p => [150, rotor(46, 66, 18, 14, 0, 'metal2') + rotor(112, 66, 42, 34, .05, 'metal') + `<path class="k2" d="M112 66H214"/><circle class="hub" cx="112" cy="66" r="5"/>` + txt(112, 126, 'main shaft', { a: 'middle' }) + `<circle class="body" cx="222" cy="66" r="30"/><circle class="ropef" cx="222" cy="66" r="22"/><circle class="body" cx="222" cy="66" r="9"/><path class="rope" d="M222 44H330"/>`
    + txt(222, 114, 'drum', { a: 'middle' }) + txt(222, 131, '1.5 times as fast', { a: 'middle' }) + txt(6, 102, p.t + ' N m', {}) + txt(290, 34, '? N', { a: 'middle', c: 'big' })],
  slope: p => slopeFig(p.a, p.m + ' kg', '? N', p.f),
  heavy: p => slopeFig(p.a, '? kg', p.F + ' N', p.f),
  tip: p => tipFig(p.b, p.m, 0, true),
  post: p => { const w = p.d * 9, h = p.h * 14; return [150, `<path class="metal" d="M60 20H190V${70 - h / 2}H60Z"/><path class="metal" d="M60 ${70 + h / 2}H190V122H60Z"/><path class="body" d="M${125 - w / 2} ${70 - h / 2}h${w}v${h}h${-w}Z"/>`
    + `<path class="rope thick" d="M${125 - w / 2 - 3} 70H318"/>` + arr(290, 70, 326, 70, 'acc') + txt(326, 58, p.F + ' N', { a: 'end', c: 'big' }) + arr(210, 70, 210, 70 - h / 2, 'k') + arr(210, 70, 210, 70 + h / 2, 'k') + txt(218, 92, nice(p.h, 1) + ' mm free', {}) + txt(125, 138, nice(p.d, 1) + ' mm thick', { a: 'middle' }) + txt(66, 38, 'tail', { c: 'inv' })]; },
  battery: p => [110, `<rect class="body" x="24" y="30" width="110" height="52" rx="6"/><rect class="body" x="134" y="46" width="8" height="20"/><rect class="fillw" x="30" y="36" width="19" height="40"/><rect class="filla" x="49" y="36" width="79" height="40"/>` + txt(88, 61, '80 %', { a: 'middle', c: 'on' }) + txt(79, 100, `11.1 V, ${p.ah} Ah`, { a: 'middle' })
    + arr(150, 56, 214, 56, 'acc') + `<rect class="metal" x="222" y="28" width="96" height="56" rx="5"/>` + txt(270, 53, 'computer', { a: 'middle', c: 'inv' }) + txt(270, 72, p.w + ' W', { a: 'middle', c: 'inv' }) + txt(182, 44, '? h', { a: 'middle', c: 'big' })],
};

function areaFig(x2, zero, n = 1) { // force of one spring over stretch; zero = 0 shows half k x squared instead
  const X = x => 44 + x * .92, Y = f => 150 - f * 3.4, f = x => (zero ? 4 : 0) + .114 * x, x1 = zero ? 24 : 0;
  const tick = [0, 100, 200, 300].map(x => txt(X(x), 168, x, { a: 'middle' })).join('') + [0, 10, 20, 30].map(v => txt(38, Y(v) + 5, v, { a: 'end' }) + (v ? lin(44, Y(v), 326, Y(v), 'grid') : '')).join('');
  return [192, tick + `<path class="${zero ? 'area' : 'area bad'}" d="M${X(x1)} ${Y(0)}V${Y(f(x1))}L${X(x2)} ${Y(f(x2))}V${Y(0)}Z"/>` + lin(X(0), Y(f(0)), X(300), Y(f(300)), 'k') + lin(44, 150, 326, 150, 'k') + lin(44, 30, 44, 150, 'k')
    + (zero ? `<circle class="dot" cx="${X(0)}" cy="${Y(4)}" r="4"/>` + txt(X(0) + 6, Y(4) - 24, '4 N', {}) : '') + txt(326, 186, 'stretch in mm', { a: 'end' }) + txt(8, 18, `newton, one spring${n > 1 ? ` of ${n}` : ''}`, {})];
}
function slopeFig(a, load, pull, drag) {
  const c = Math.cos(deg(a)), s = Math.sin(deg(a)), dy = 178, at = (q, up = 0) => [30 + q * c - up * s, dy - q * s - up * c], end = 178 - 320 * s / c;
  const [cx, cy] = at(104, 10), up = Math.min(0, at(236, 66)[1] - 22, at(152, 112)[1] - 8);
  return [222 - up, `<g transform="translate(0 ${-up})"><path class="soil" d="M-10 ${dy}H30L350 ${end}V260H-10Z"/><path class="dash light" d="M30 ${dy + 1}H150"/>` + txt(92, dy + 18, a + '°', { c: 'onsoil' })
    + `<g transform="translate(${at(136)}) rotate(${-a})">${roverPic({ b: 26 })}<path class="rope" d="M8 -112L150 -2"/></g>`
    + arr(cx, cy, cx, cy + 46, 'inv-l') + txt(cx + 8, cy + 44, load, { c: 'onsoil big2' }) + txt(332, dy + 36, `drag ${drag}`, { a: 'end', c: 'onsoil' }) + txt(...at(236, 66), pull, { a: 'middle', c: 'big' }) + '</g>'];
}
function tipFig(b, m, turn, ask, F) { // the rover turns around the ground contact of the front wheel
  const x = 176, y = 150;
  return [190, ground(y, 50) + `<g transform="translate(${x} ${y}) rotate(${turn})">${roverPic({ b })}` + `</g>` + (() => { const a = deg(turn), px = -b * 1.2 + 38, py = -112, qx = x + px * Math.cos(a) - py * Math.sin(a), qy = y + px * Math.sin(a) + py * Math.cos(a);
    const g = 38 / (330 - qx); return `<path class="rope" d="M${qx.toFixed(1)} ${qy.toFixed(1)}L330 ${(qy + 38).toFixed(1)}"/>` + arr(qx + 40, qy + 40 * g, qx + 84, qy + 84 * g, 'acc') + txt(326, Math.max(24, qy - 4), ask ? 'pull = ?' : F + ' N', { a: 'end', c: 'big' }); })()
    + `<circle class="dot" cx="${x}" cy="${y}" r="5"/>` + txt(x + 8, y + 20, 'turns here', { c: 'onsoil' }) + (ask ? lin(x - b * 2.4, y + 12, x, y + 12, 'inv-l') + txt(x - b * 1.2, y + 32, b + ' cm', { a: 'middle', c: 'onsoil' }) + arr(250, y - 2, 250, y - 104, 'k') + txt(256, y - 20, '57 cm', {}) : '')];
}

// ---------------------------------------------------------------- drawings that move
// ctl: { k, label, min, max, step, unit, v } is a slider; { k, label, pick: [[value, word]...], v } is a choice.
const LIVE = {
  rake: { ctl: [{ k: 'F', label: 'Pull on the line', min: 0, max: 60, step: 1, unit: 'N', v: 15 }, { k: 'o', label: 'Which dart', pick: [['new', 'This dart'], ['old', 'Older dart']], v: 'new' }],
    svg: s => { const old = s.o === 'old', w = 2 + s.F / 60 * 6, A = deg(49.75), on = r => [50 + r * Math.cos(A), -11 + r * Math.sin(A)], P = q => q.map(n => n.toFixed(1)).join(' ');
      const back = !old ? [44, 58, 72].map(r => { const q = on(r); return arr(q[0] + 16 + 6 + s.F * .5, q[1], q[0] + 14, q[1], 'inv-l'); }).join('') : [22, 34].map(y => arr(140 + s.F * .5, y + 8, 116 - y * .4, y + 8, 'inv-l')).join('');
      return [190, ground(108, 90) + `<g transform="translate(48 86)">` + (old ? `<path class="skin" d="${DART.old.body}"/><path class="leg" d="${DART.old.leg}"/><path class="screw" d="${DART.old.drills}"/><path class="body" d="${DART.old.arms}"/>` : dart({ arm: 49.75 }))
        + (s.F ? back : '') + `<path class="rope" style="stroke-width:${w}" d="M${old ? 150 : 156} 2L300 -34"/><path class="flow" style="stroke-width:${w}" d="${old ? `M150 2L131 -11L84 40` : `M156 2L50 -11L${P(on(14.7))}L${P(on(66))}`}"/>`
        + (old ? `<circle class="alarm" cx="131" cy="-11" r="${7 + s.F / 9}"/>` : `<circle class="ok" cx="${on(14.7)[0].toFixed(1)}" cy="${on(14.7)[1].toFixed(1)}" r="6"/>`) + '</g>' + txt(332, 24, 'to the rover', { a: 'end' }) + txt(332, 182, 'soil pushes back', { a: 'end', c: 'onsoil' })]; },
    say: s => s.o === 'old' ? (s.F * .9 / 49 > .21 ? `Red ring: the arm motor has to hold ${(s.F * .9 / 49).toFixed(1)} N m. It can give about 0.2.` : 'Tips forward: the pull wants to fold the arms shut. Only the small motor holds against it.')
      : s.F ? `The pull goes from the post to the axle, over the hard step into the drill. The motor carries 0 N m, the step about ${Math.round(s.F * 197 / 75)} N.` : 'No pull. The arms rest on their steps.' },

  gap: { ctl: [{ k: 'a', label: 'The gear turns', min: 0, max: 100, step: 1, unit: '%', v: 30 }],
    svg: s => { const f = s.a / 100, end = .9, on = f < end, d = on ? f / end : 0, x = 236 - d * 128, turn = -Math.PI / 2 + .06 - (f / end) * 27 / 40 * 2 * Math.PI;
      return [188, `<path class="rail" d="M26 62H318"/>` + spring(x + 44, 40, 312, 40, 12, 6) + lin(312, 28, 312, 62, 'k2') + `<path class="metal2" d="M${x} 30h44v22h-44Z"/><path class="metal2" d="M${x - 40} 52h84v6H${x - 40}Z"/>` + rotor(170, 126, 56, 40, turn, 'metal', 13) + `<circle class="hub" cx="170" cy="126" r="6"/>`
        + txt(170, 158, on ? 'teeth hold' : 'the gap', { a: 'middle', c: 'inv' }) + (on ? arr(x + 20, 20, x - 20, 20, 'k') : arr(x + 6, 20, x + 60, 20, 'acc')) + txt(on ? 314 : 26, 20, on ? 'springs' : 'sled is free', { a: on ? 'end' : 'start' })]; },
    say: s => s.a === 0 ? 'The sled is at the front. Move the slider.' : s.a < 80 ? 'Tooth by tooth the gear pulls the sled back. The springs get longer.' : s.a < 90 ? 'Here the program stops and waits. A person gives the order to fire.' : 'No teeth are left. Nothing holds the sled, and the springs shoot it forward.' },

  ways: { ctl: [{ k: 'w', label: 'The motor turns', pick: [['f', 'Forward'], ['b', 'Backward'], ['o', 'Off']], v: 'f' }],
    svg: s => { const f = s.w === 'f', b = s.w === 'b'; return [186, rotor(52, 104, 22, 16, 0, 'metal2') + txt(52, 146, 'motor', { a: 'middle' }) + `<path class="k2" d="M74 104H266"/>`
      + rotor(168, 74, 34, 28, 0, f ? 'live' : 'metal') + rotor(168, 124, 13, 12, .1, 'metal2') + txt(168, 163, 'big gear', { a: 'middle' }) + txt(168, 180, f ? 'gripped' : b ? 'slips, stands still' : 'stands still', { a: 'middle', c: f ? 'hot' : '' }) + `<path class="metal2" d="M${f ? 122 : 176} 20h52v14h-52Z"/>` + spring(f ? 176 : 230, 27, 318, 27, f ? 12 : 9, 5) + txt(f ? 114 : 166, 32, 'sled', { a: 'end' })
      + `<circle class="body" cx="282" cy="104" r="30"/><circle class="${b ? 'ropef' : 'ropef pale'}" cx="282" cy="104" r="21"/><path class="rope${b ? '' : ' pale'}" d="M282 83H336"/>` + txt(282, 163, 'drum', { a: 'middle' }) + txt(282, 180, b ? 'winds the line in' : f ? 'runs free' : 'held', { a: 'middle', c: b ? 'hot' : '' })
      + (s.w === 'o' ? '' : `<path class="acc" d="${f ? 'M36 78A30 30 0 0 1 68 78l-1-9m1 9l-9 0' : 'M68 78A30 30 0 0 0 36 78l1-9m-1 9l9 0'}"/>`)]; },
    say: s => ({ f: 'Forward: the one-way bearing grips. The gear draws the sled back and later lets it go.', b: 'Backward: the bearing slips, so the sled feels nothing. The drum winds in the line.', o: 'Off: the worm gear in the motor cannot be turned from outside. It holds the springs or the line without current.' })[s.w] },

  collar: { ctl: [{ k: 'a', label: 'The shaft turns forward', min: 0, max: 60, step: 1, unit: '°', v: 0 }],
    svg: s => { const q = Math.min(1, s.a / 29), x = 176 - q * 34, sled = Math.max(0, s.a - 36) * 1.6; let th = ''; for (let i = 0; i < 9; i++) th += `M${70 + i * 13} 84l8 24`;
      const teeth = (x0, dir) => [0, 1, 2, 3].map(i => `<path class="metal2" d="M${x0} ${70 + i * 14}h${dir * 10}l${-dir * 2} 9h${-dir * 8}Z"/>`).join('');
      return [186, `<path class="body" d="M20 84H300V108H20Z"/><path class="thr" d="${th}"/>` + `<path class="live" d="M${x} 66h30v60h-30Z"/>` + teeth(x + 30, 1) + teeth(222, -1) + `<path class="body" d="M222 58h10v76h-10Z"/><path class="body" d="M282 58h10v76h-10Z"/><path class="ropef" d="M232 70h50v52h-50Z"/>`
        + `<path class="k2" d="M${x + 15} 148v-20"/>` + txt(x + 15, 164, 'soft finger', { a: 'middle' }) + txt(x + 15, 58, 'collar', { a: 'middle' }) + txt(257, 50, 'drum', { a: 'middle' }) + `<path class="metal2" d="M${200 - sled} 10h46v14h-46Z"/>` + txt(254 - sled, 22, 'sled', {})]; },
    say: s => s.a === 0 ? 'The teeth of collar and drum are together. The drum winds with the shaft. Now turn forward.' : s.a < 29 ? 'The finger holds the collar back, so it walks along the thread, out of the teeth.' : s.a <= 36 ? 'Out at 29 degrees. The drum is free, and the sled has not moved yet.' : 'After 36 degrees the sled starts to go back. The drum has been free for a while.' },

  share: { ctl: [{ k: 'n', label: 'Springs', pick: [[1, 'One'], [2, 'Two'], [3, 'Three']], v: 3 }],
    svg: s => { const E = [4.93, 9.85, 14.78][s.n - 1], loss = [1.63, 1.17, 2.151][s.n - 1], d = [1.86, 4.63, 6.68][s.n - 1], k = 300 / 14.78, a = d * k, b = loss * k, c = (E - d - loss) * k;
      return [158, txt(20, 24, nice(E, 1) + ' J in the springs', { c: 'big2' }) + `<rect class="filla" x="20" y="38" width="${a}" height="40"/><rect class="fillm" x="${20 + a}" y="38" width="${c}" height="40"/><rect class="fillw" x="${20 + a + c}" y="38" width="${b}" height="40"/>`
        + `<rect class="filla" x="20" y="96" width="12" height="12"/>` + txt(38, 107, `the dart: ${nice(d, 1)} J`, {}) + `<rect class="fillm" x="20" y="116" width="12" height="12"/>` + txt(38, 127, `sled, springs and drum: ${nice(E - d - loss, 1)} J`, {}) + `<rect class="fillw" x="20" y="136" width="12" height="12"/>` + txt(38, 147, `rubbing: ${nice(loss, 1)} J`, {})]; },
    say: s => `The dart gets ${Math.round(100 * [1.86, 4.63, 6.68][s.n - 1] / [4.93, 9.85, 14.78][s.n - 1])} percent. All of it is calculated.` },

  area: { ctl: [{ k: 'x', label: 'Pulled to', min: 40, max: 300, step: 5, unit: 'mm', v: 265 }, { k: 'z', label: 'Which formula', pick: [[1, 'With the 4 N'], [0, 'Half k x²']], v: 1 }],
    svg: s => areaFig(s.x, +s.z), say: s => { const x = s.x / 1000, r = (6.736 + 4 + 114 * x) / 2 * (x - .024), w = .5 * 114 * x * x; return +s.z ? `The coloured area is the energy of one spring: ${nice(r, 1)} J.` : `Half k x squared gives ${nice(w, 1)} J. The right area gives ${nice(r, 1)} J.`; } },

  throw: { ctl: [{ k: 'n', label: 'Springs', pick: [[1, 'One'], [2, 'Two'], [3, 'Three']], v: 3 }, { k: 'l', label: 'The line', pick: [[1, 'Tied on'], [0, 'Left off']], v: 1 }],
    svg: s => { const k = 52, X = m => 26 + m * k, Y = h => 112 - h * k, T = THROWS[s.n - 1], f = throwBy([3.8, 6.05, 7.17][s.n - 1]); let d = '';
      if (+s.l) d = T.p.map((q, i) => (i ? 'L' : 'M') + X(q[0]).toFixed(1) + ' ' + Y(q[1]).toFixed(1)).join(''); else for (let i = 0; i <= 24; i++) { const t = f.t * i / 24; d += (i ? 'L' : 'M') + X(f.vx * t).toFixed(1) + ' ' + Y(.47 + f.vy * t - G / 2 * t * t).toFixed(1); }
      const end = +s.l ? T.range : f.x; return [150, ground(112, 50) + `<path class="rail" d="M4 104L${X(.07)} ${Y(.47)}"/><path class="acc" d="${d}"/><circle class="dot" cx="${X(end)}" cy="112" r="5"/>` + [1, 2, 3, 4, 5].map(m => lin(X(m), 114, X(m), 122, 'inv-l') + txt(X(m), 138, m + ' m', { a: 'middle', c: 'onsoil' })).join('') + txt(8, 20, `lands at ${nice(end, 1)} m`, { c: 'big2' })]; },
    say: s => +s.l ? 'With the line, by the model. Nothing has been fired yet.' : 'The hand sum without the line. The dart would fly further, but then there is nothing to pull on.' },

  slope: { H: 262, ctl: [{ k: 'a', label: 'Slope', min: 0, max: 35, step: 1, unit: '°', v: 30 }, { k: 'm', label: 'Rover and launcher', min: 6, max: 50, step: 1, unit: 'kg', v: 10 }],
    svg: s => slopeFig(s.a, s.m + ' kg', Math.round(slopeN(s)) + ' N', .2), say: s => { const F = slopeN(s); return `${Math.round(s.m * G * Math.sin(deg(s.a)))} N along the slope and ${Math.round(.2 * s.m * G * Math.cos(deg(s.a)))} N drag. ${F <= 38 ? 'Good garden soil should hold that, by our sum.' : `That is more than the 38 N that we expect in good garden soil.`}`; } },

  tip: { ctl: [{ k: 'F', label: 'Pull on the line', min: 0, max: 60, step: 1, unit: 'N', v: 15 }, { k: 'm', label: 'Rover without launcher', pick: [[3, '3 kg'], [5, '5 kg'], [10, '10 kg']], v: 5 }],
    svg: s => { const lim = tipBy({ m: +s.m, b: 30 }).F; return tipFig(30, s.m, s.F > lim ? Math.min(28, 6 + (s.F - lim) * 1.2) : 0, false, s.F); },
    say: s => { const lim = tipBy({ m: +s.m, b: 30 }).F; return s.F > lim ? `The rear wheels lift. This rover tips at about ${Math.round(lim)} N.` : s.F > lim * 2 / 3 ? 'It still stands. But this is over two thirds of the limit. Too close.' : 'It stands. The weight wins.'; } },

  soil: { ctl: [{ k: 'F', label: 'You pull with', min: 0, max: 80, step: 1, unit: 'N', v: 15 }],
    svg: s => { const X = f => 20 + f * 3.75, rows = [['Settled garden soil', 20, 38, 60], ['Freshly dug bed', 10, 17, 28], ['Damp sand', 8, 14, 25], ['Dry sand', 3, 6, 14]];
      return [238, lin(X(s.F), 22, X(s.F), 218, 'acc') + rows.map(([n, a, b, c], i) => { const y = 34 + i * 40, st = s.F < a ? 'fillm' : s.F > c ? 'fillw' : 'filla'; return txt(20, y - 8, n, { c: 'halo' }) + txt(332, y - 8, s.F < a ? 'should hold' : s.F > c ? 'lets go' : 'may let go', { a: 'end' }) + lin(20, y + 6, 332, y + 6, 'grid') + `<rect class="${st}" x="${X(a)}" y="${y}" width="${X(c) - X(a)}" height="12" rx="2"/><path class="k2" d="M${X(b)} ${y - 2}v16"/>`; }).join('')
        + `<path class="k2" d="M${X(75) - 6} 200l12 12m0-12l-12 12"/>` + txt(20, 212, 'Plough of a university, dry sand', { c: 'halo' }) + txt(332, 234, 'bars calculated, cross measured', { a: 'end' })]; },
    say: s => s.F < 3 ? 'Every ground in our sums should hold this.' : s.F <= 14 ? 'Dry sand lets go somewhere here.' : s.F < 20 ? 'Dry sand is gone. Damp sand and a dug bed may let go.' : s.F <= 40 ? 'Garden soil may let go now. Best guess: at 38 N.' : s.F <= 60 ? 'The program stops at 40 N. More than this it only asks for in a special case, up to 50 N.' : 'By our sum even good garden soil has let go. The plough held 75 N in dry sand. That was measured.' },

  depth: { ctl: [{ k: 'F', label: 'Pull on the line', min: 0, max: 60, step: 1, unit: 'N', v: 10 }],
    svg: s => { const t = Math.max(0, s.F - 30) / 30, a = t * 15; return [180, ground(92, 90) + `<g transform="translate(40 71) rotate(${a} 156 14) translate(0 0)">${dart({ arm: 49.75 })}</g>` + `<path class="rope thick" d="M196 73H330"/>` + arr(290, 60, 326, 60, 'acc') + arr(96, 142, 58, 142, 'inv-l') + txt(332, 48, `${s.F} N above the ground`, { a: 'end' }) + txt(20, 170, 'the drills hold below it', { c: 'onsoil' }) + (t ? arr(44, 60, 44, 60 - 8 - t * 26, 'acc') : '')]; },
    say: s => s.F <= 30 ? 'One pull above the ground, one below it. Together they want to turn the dart.' : s.F <= 38 ? 'The nose begins to lift. The drills come out a little.' : 'The nose is up, the drills hold less and less, the dart comes out. So says the sum. No test has shown it yet.' },

  talk: { ctl: [{ k: 'x', label: 'What fails', pick: [['n', 'Nothing'], ['w', 'WiFi'], ['c', 'Big computer']], v: 'n' }],
    svg: s => { const no = (x, y) => `<path class="alarm" d="M${x - 9} ${y - 9}l18 18m0-18l-18 18"/>`, box = (x, y, w, a, b, off) => `<rect class="${off ? 'ghost' : 'body'}" x="${x}" y="${y}" width="${w}" height="50" rx="5"/>` + txt(x + w / 2, y + 21, a, { a: 'middle', c: off ? '' : 'inv' }) + txt(x + w / 2, y + 39, b, { a: 'middle', c: off ? '' : 'inv' });
      return [190, lin(170, 62, 80, 128, s.x === 'c' ? 'dash' : 'k2') + lin(170, 62, 262, 128, s.x === 'n' ? 'dash strong' : 'dash') + box(96, 12, 148, 'Rover computer', 'eyes and plan', s.x === 'c') + box(6, 128, 148, 'Launcher board', 'the big motor') + box(186, 128, 148, 'Dart board', 'four small motors') + txt(94, 92, 'cable', { a: 'end' }) + txt(246, 92, 'WiFi', {}) + (s.x === 'w' ? no(216, 95) : '') + (s.x === 'c' ? no(256, 22) : '')]; },
    say: s => ({ n: 'The big computer plans. Each small board guards its own motors.', w: 'The dart finishes what it has begun and keeps its own limits. The launcher board hears the computer by cable, as before.', c: 'No new plan comes. The launcher board still stops its motor by itself, and the dart board stops drills that jam.' })[s.x] },

  score: { ctl: [{ k: 'p', label: 'Points from the pictures', min: 0, max: 100, step: 1, unit: '', v: 52 }],
    svg: s => { const X = v => 20 + v * 3; return [104, `<rect class="fillw" x="${X(0)}" y="44" width="120" height="22"/><rect class="fillm" x="${X(40)}" y="44" width="60" height="22"/><rect class="filla" x="${X(60)}" y="44" width="120" height="22"/>` + txt(X(20), 88, 'no go', { a: 'middle' }) + txt(X(50), 88, 'unsure', { a: 'middle' }) + txt(X(80), 88, 'go', { a: 'middle' }) + `<path class="ptr" d="M${X(s.p)} 42l-8-14h16Z"/>` + txt(X(s.p), 20, s.p, { a: 'middle', c: 'big2' })]; },
    say: s => s.p < 40 ? 'The advice is: do not drill here. A person still decides.' : s.p < 60 ? 'Unsure. A person has to look at the picture.' : 'The advice is: drill. A person still has to say yes, and the test pull still comes.' },

  echo: { ctl: [{ k: 'f', label: 'Somebody types in, for each drill', min: 5, max: 50, step: 1, unit: 'N', v: 25 }],
    svg: s => [130, `<rect class="body" x="118" y="34" width="104" height="60" rx="6"/>` + txt(170, 60, 'simulation', { a: 'middle', c: 'inv' }) + txt(170, 79, 'two drills', { a: 'middle', c: 'inv' }) + arr(76, 64, 112, 64, 'acc') + arr(228, 64, 264, 64, 'acc') + txt(38, 60, s.f + ' N', { a: 'middle', c: 'big' }) + txt(38, 80, 'goes in', { a: 'middle' }) + txt(302, 60, Math.round(s.f * 1.96) + ' N', { a: 'middle', c: 'big' }) + txt(302, 80, 'comes out', { a: 'middle' })],
    say: s => s.f === 25 ? 'This is where the 49 N came from. It is an echo, not a result.' : 'Whatever you type in, it gives back twice of it. It cannot know the soil.' },
};
const slopeN = s => s.m * G * (Math.sin(deg(s.a)) + .2 * Math.cos(deg(s.a)));

// put the steps of one round in order
const ORDER = ['The motor draws the springs', 'Everybody clear, a person gives the order', 'The sled flies, the dart lands', 'The computer judges the ground, a person says yes', 'The leg turns the dart upright', 'The drills go in while the line pulls gently', 'A small test pull', 'The winch pulls the rover', 'The drills turn back, the dart comes home'];
// what kind of number is it?
const SORT = [['The drill motors take 700 mA when held', 'm', 'Measured on a test board.'], ['The throw goes 4.8 m', 'c', 'Calculated from springs, masses and rubbing.'], ['The big motor gives 6 N m', 'g', 'A guess. Nobody has tested this motor yet.'],
  ['The dart holds 38 N in garden soil', 'c', 'Calculated. And the soil values inside are partly guessed.'], ['22,000 orders without a mistake', 'm', 'Counted on real boards, with older programs.'], ['85 percent arrives after the rubbing in the gears', 'g', 'A sensible number that was put in.'],
  ['The plough held 75 N in dry sand', 'm', 'Measured. But by the other team, not by you.'], ['The dart weighs 255 g', 'c', 'Added up in the drawing. A scale will make it measured.']];

if (typeof module !== 'undefined') module.exports = { FIG, LIVE, ORDER, SORT };
