// base/tools/web/system_app.js: GrappStar system sim (D51 base + KEDGE v35 dart), data from tools/system_sim.py.
// Uses viewer_core.js unchanged: the base joints ride a "rover" slide joint, the dart hangs on a free joint
// (dart_root) whose transform this app sets from CAD_DATA.dart_track before every pose; leg, pods, axle and augers are
// ordinary rev joints under it. Soil, ground grid and distance marks are drawn here.
CADV.boot(function () {
  'use strict';
  const D = window.CAD_DATA, $ = s => document.querySelector(s);
  const T = D.tracks.t, N = T.length, T0 = T[0], T_END = T[N - 1];
  const PH = D.phases;
  const css = v => getComputedStyle(document.documentElement).getPropertyValue(v || '--bg').trim() || '#eef1f4';
  const isDark = () => { const a = document.documentElement.dataset.theme; return a ? a === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches; };
  const V = CADV.build($('#view'), D, { hd: true, bg: css(), dark: isDark() });
  CADV.installAUD(V);
  V.setGround(false);
  const V3 = THREE.Vector3;
  $('#ttl').textContent = D.title;
  const nBase = V.list.filter(r => r.p.side === 'base').length, nDart = V.list.length - nBase;
  $('#sub').textContent = `${nBase} base parts (D51 assembly kinematics) and ${nDart} dart parts (kedge/out35), ${N} samples over ${(T_END - T0).toFixed(1)} s of real time.`;
  document.title = 'GrappStar System Sim';

  // ------------------------------------------------------------------ the dart's free joint
  const DT = D.dart_track, Jroot = V.joints[DT.root];
  const DP = CADV.b64(DT.p, Float32Array), DQ = CADV.b64(DT.q, Float32Array);
  const qa = new THREE.Quaternion(), qb = new THREE.Quaternion(), pv = new V3(), ONE = new V3(1, 1, 1);
  const dartQ = new THREE.Quaternion();
  function setDart(s) {
    s = Math.max(0, Math.min(N - 1, s));
    const i = Math.min(N - 2, Math.floor(s)), f = s - i, j = i + 1;
    pv.set(DP[3 * i] + (DP[3 * j] - DP[3 * i]) * f, DP[3 * i + 1] + (DP[3 * j + 1] - DP[3 * i + 1]) * f, DP[3 * i + 2] + (DP[3 * j + 2] - DP[3 * i + 2]) * f);
    qa.set(DQ[4 * i], DQ[4 * i + 1], DQ[4 * i + 2], DQ[4 * i + 3]);
    qb.set(DQ[4 * j], DQ[4 * j + 1], DQ[4 * j + 2], DQ[4 * j + 3]);
    qa.slerp(qb, f);
    dartQ.copy(qa);
    Jroot.pre.compose(pv, qa, ONE);
  }
  const baseRecs = V.list.filter(r => r.p.side === 'base'), dartRecs = V.list.filter(r => r.p.side === 'dart');
  const baseNames = baseRecs.map(r => r.p.name), dartNames = dartRecs.map(r => r.p.name);

  // explode: base parts away from the base centre, dart parts away from the dart centre in the dart's own frame
  setDart(0); V.sample(0);
  const bb0 = V.bbox(baseNames).getCenter(new V3()), db0 = V.bbox(dartNames).getCenter(new V3());
  const q0inv = dartQ.clone().invert();
  for (const r of V.list) {
    const c = r.mesh.geometry.boundingBox.getCenter(new V3()).applyMatrix4(r.world);
    if (r.p.side === 'base') r.dir.copy(c).sub(bb0);
    else r.dirL = c.clone().sub(db0).applyQuaternion(q0inv);
  }
  function dartDirs() { for (const r of dartRecs) r.dir.copy(r.dirL).applyQuaternion(dartQ); }
  function pose(s) { setDart(s); dartDirs(); V.sample(s); }

  // ------------------------------------------------------------------ soil, ground grid, distance marks
  const GZ = D.ground_z, MK = D.marks || {}, BX = D.box_track;
  const yc = MK.rail_y != null ? MK.rail_y : 140;
  const x0g = Math.floor(Math.min(-1000, BX[0][0] - 500) / 1000) * 1000;
  const x1g = Math.ceil((Math.max(BX[1][0], (MK.range_m || 0) * 1000) + 800) / 1000) * 1000;
  const y0g = yc - 1500, y1g = yc + 1500;
  const soilMat = new THREE.MeshStandardMaterial({ color: new THREE.Color('#8f7a5c').convertSRGBToLinear(), roughness: 1, metalness: 0,
    transparent: true, opacity: 0.55, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
  const soil = new THREE.Mesh(new THREE.PlaneGeometry(x1g - x0g + 3000, y1g - y0g + 3000), soilMat);
  soil.position.set((x0g + x1g) / 2, yc, GZ - 0.2); soil.receiveShadow = true; soil.renderOrder = 3; V.scene.add(soil);
  const gridGroup = new THREE.Group(); V.scene.add(gridGroup);
  function lineSet(segs, color, opacity) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(segs, 3));
    const m = new THREE.LineBasicMaterial({ color, transparent: true, opacity, depthWrite: false });
    const l = new THREE.LineSegments(g, m); l.renderOrder = 4; return l;
  }
  function label(text, color, h) {
    const c = document.createElement('canvas'), ctx = c.getContext('2d'), fs = 64;
    ctx.font = `bold ${fs}px Arial`; const w = Math.ceil(ctx.measureText(text).width) + 24;
    c.width = w; c.height = fs + 24; ctx.font = `bold ${fs}px Arial`;
    ctx.fillStyle = 'rgba(255,255,255,0.78)'; ctx.fillRect(0, 0, w, fs + 24);
    ctx.fillStyle = color; ctx.textBaseline = 'middle'; ctx.fillText(text, 12, (fs + 24) / 2);
    const tex = new THREE.CanvasTexture(c); tex.encoding = THREE.sRGBEncoding;
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthWrite: false, depthTest: false, transparent: true, sizeAttenuation: false }));
    sp.scale.set(h * w / (fs + 24), h, 1); sp.renderOrder = 6; sp.userData.label = true; return sp;
  }
  function buildGrid() {
    while (gridGroup.children.length) gridGroup.remove(gridGroup.children[0]);
    const dk = isDark(), z = GZ + 0.6;
    const minor = [], major = [], ticks = [];
    for (let x = x0g; x <= x1g + 1e-6; x += 100) ((x % 1000 === 0) ? major : minor).push(x, y0g, z, x, y1g, z);
    for (let y = y0g; y <= y1g + 1e-6; y += 100) (((y - yc) % 1000 === 0) ? major : minor).push(x0g, y, z, x1g, y, z);
    for (let x = 0; x <= x1g; x += 500) ticks.push(x, yc - 160, z + 0.3, x, yc + 160, z + 0.3);
    ticks.push(Math.max(x0g, -600), yc, z + 0.3, x1g, yc, z + 0.3);
    gridGroup.add(lineSet(minor, dk ? 0x5a5040 : 0x6b5a40, dk ? 0.35 : 0.28));
    gridGroup.add(lineSet(major, dk ? 0xd8c8a8 : 0x3a3020, dk ? 0.7 : 0.65));
    gridGroup.add(lineSet(ticks, dk ? 0xffffff : 0x111111, 0.85));
    for (let m = 0; m * 1000 <= x1g; m++) {
      const s = label(m === 0 ? '0 (rail pivot)' : `${m} m`, dk ? '#111' : '#222', 0.011);
      s.center.set(0, 0.5); s.position.set(m * 1000 + 30, yc - 420, z + 5); gridGroup.add(s);
    }
    const mk = (x, col, text, yoff) => {
      const l = lineSet([x, yc - 700, z + 0.5, x, yc + 700, z + 0.5], col, 1.0); gridGroup.add(l);
      const s = label(text, '#' + col.toString(16).padStart(6, '0'), 0.011); s.position.set(x, yc + yoff, z + 5); gridGroup.add(s);
    };
    if (MK.range_m) mk(MK.range_m * 1000, 0xc46d00, `D51 base physics range ${MK.range_m.toFixed(2)} m`, 1250);
    if (MK.impact_m) mk(MK.impact_m * 1000, 0x1f6fb2, `dart physics impact ${MK.impact_m.toFixed(2)} m`, 820);
    if (MK.rest_m) mk(MK.rest_m * 1000, 0x1f6fb2, `anchored ${MK.rest_m.toFixed(2)} m`, -780);
  }
  buildGrid();
  $('#legend').innerHTML = 'Ground grid 0.1 m (bold every 1 m), ticks every 0.5 m, distances from the ground point under the rail pivot ' +
    '(the base starts there). <b style="color:#c46d00">Orange</b>: the D51 base physics range. <b style="color:var(--dart)">Blue</b>: ' +
    'where the dart physics lands and anchors. The orange line is the tether.';

  // key light that follows the camera target (shadows sized to the view)
  const key = V.scene.children.find(o => o.isDirectionalLight && o.castShadow);
  function updateLight() {
    if (!key) return;
    const g = V.camGet(), R = Math.max(250, Math.min(3000, g.r / 2.2)), t = new V3(...g.t);
    key.position.set(t.x + R * 1.2, t.y - R * 1.6, t.z + R * 3.0); key.target.position.copy(t);
    const sc = key.shadow.camera; sc.left = sc.bottom = -R * 1.6; sc.right = sc.top = R * 1.6; sc.near = R * 0.1; sc.far = R * 8; sc.updateProjectionMatrix();
    const far = g.r > 2200;                                   // distance labels only in the wide views
    gridGroup.children.forEach(o => { if (o.userData.label) o.visible = far; });
    V.mark();
  }
  if (V.ctl) V.ctl.addEventListener('change', updateLight);

  // ------------------------------------------------------------------ time
  function sampleOf(t) {
    if (t <= T[0]) return 0; if (t >= T[N - 1]) return N - 1;
    let lo = 0, hi = N - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (T[m] <= t) lo = m; else hi = m; }
    return lo + (t - T[lo]) / Math.max(1e-9, T[hi] - T[lo]);
  }
  let t = T0, playing = !window.CAD_SHOT, speed = 1, last = performance.now();

  // ------------------------------------------------------------------ phase bar and list
  const bar = $('#bar'), segs = [];
  // the stepped cock (D51j / D52) is 4 phases per step; one button per run of steps keeps the list short
  const STEP = /^(re_)?(unclutch|cock|clutch_in|take_up)$/;
  function stepGroup(nm) {
    const m = nm.match(STEP); if (!m) return null;
    return { key: (m[1] || '') + 'cock', label: m[1] ? 're cock' : 'cock', cock: m[2] === 'cock' ? 1 : 0, parts: 'unclutch, cock, clutch in, take up' };
  }
  let lastB = null;
  PH.forEach((p, i) => {
    const s = document.createElement('div'); s.className = 'seg';
    s.style.left = (100 * (p.t0 - T0) / (T_END - T0)) + '%'; s.style.width = (100 * (p.t1 - p.t0) / (T_END - T0)) + '%';
    s.title = `${i + 1}. ${p.name.replace(/_/g, ' ')}: ${p.text || ''}`; bar.appendChild(s); segs.push(s);
    const g = stepGroup(p.name);
    if (g && lastB && lastB.grp === g.key) { p.btn = lastB; lastB.n += g.cock; lastB.textContent = `${lastB.i0} ${g.label} (${lastB.n} steps)`; return; }
    const b = document.createElement('button'); b.textContent = `${i + 1} ${p.name.replace(/_/g, ' ')}`; b.title = p.text || '';
    b.onclick = () => { t = p.t0 + 1e-4; lastS = -1; update(); }; $('#phases').appendChild(b); p.btn = b;
    if (g) { b.grp = g.key; b.n = g.cock; b.i0 = i + 1; b.title = g.label + ': each step is ' + g.parts; } lastB = b;
  });
  const cur = document.createElement('div'); cur.className = 'cur'; bar.appendChild(cur);
  function scrub(e) { const r = bar.getBoundingClientRect(); t = T0 + (T_END - T0) * Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)); }
  let dragging = false;
  bar.addEventListener('pointerdown', e => { dragging = true; bar.setPointerCapture(e.pointerId); scrub(e); });
  bar.addEventListener('pointermove', e => { if (dragging) scrub(e); });
  bar.addEventListener('pointerup', () => { dragging = false; });
  $('#play').textContent = playing ? 'pause' : 'play';
  $('#play').onclick = () => { playing = !playing; if (playing && t >= T_END) t = T0; $('#play').textContent = playing ? 'pause' : 'play'; };
  $('#speed').onchange = e => { speed = +e.target.value; };
  document.addEventListener('keydown', e => {
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT') return;
    if (e.key === ' ') { e.preventDefault(); $('#play').click(); }
    if (e.key === 'ArrowRight') t = Math.min(T_END, t + 0.5); if (e.key === 'ArrowLeft') t = Math.max(T0, t - 0.5);
  });

  // ------------------------------------------------------------------ readout
  const cols = D.states || {};
  const RO = [['wiper_deg', 'wiper', 'deg', 1], ['pin_out', 'collar in', '', 2], ['carriage_mm', 'carriage drawn', 'mm', 1],
    ['line_out_m', 'line out (from load)', 'm', 3], ['tension_n', 'line tension', 'N', 1], ['rover_m', 'rover moved', 'm', 3],
    ['dart_x_m', 'tail knot from pivot', 'm', 3], ['dart_to_roller_m', 'tail knot to lip roller', 'm', 3], ['dart_pitch_deg', 'dart nose pitch', 'deg', 1],
    ['leg_deg', 'righting leg', 'deg', 1], ['pods_deg', 'pods', 'deg', 1], ['auger_turns', 'auger turns', '', 2]];
  function readout(s) {
    const i = Math.round(s);
    let h = `<span>t</span><span>${t.toFixed(2)} s</span>`;
    for (const [k, lab, u, dg] of RO) if (cols[k]) h += `<span>${lab}</span><span>${(+cols[k][i]).toFixed(dg)}${u ? ' ' + u : ''}</span>`;
    $('#ro').innerHTML = h;
  }

  // ------------------------------------------------------------------ parts list, tooltips
  const tip = $('#tip');
  function partText(p) {
    return `<b>${p.name}</b><br>${p.subsystem ? p.subsystem + ', ' : ''}${p.material}${p.qty > 1 ? ', qty ' + p.qty : ''}` +
      `${p.mass_g != null ? ', ' + p.mass_g + ' g' : ''}${p.bought_ref ? '<br>' + p.bought_ref : ''}${p.notes ? '<br>' + p.notes : ''}`;
  }
  function addGroup(title, recs) {
    const g = document.createElement('div'); g.className = 'grp'; g.textContent = `${title} (${recs.length})`; $('#plist').appendChild(g);
    for (const r of recs) {
      const p = r.p, d = document.createElement('div'); d.className = 'pi';
      d.innerHTML = `<span class="sw" style="background:${p.color}"></span><div><div class="n">${p.name}</div>` +
        `<div class="d">${p.material}${p.bought_ref ? ', ' + p.bought_ref : ''}${p.notes ? ': ' + p.notes : ''}</div></div>`;
      d.title = `${p.name}\n${p.material}${p.bought_ref ? ', ' + p.bought_ref : ''}${p.mass_g != null ? ', ' + p.mass_g + ' g' : ''}\n${p.notes || ''}`;
      d.onmouseenter = () => V.highlight([p.name]); d.onmouseleave = () => V.highlight([]);
      d.onclick = () => { r.hidden = !r.hidden; d.classList.toggle('off', r.hidden); applyShow(); };
      $('#plist').appendChild(d);
    }
  }
  addGroup('D51 base station', baseRecs);
  addGroup('KEDGE v35 dart', dartRecs);
  const cv = V.renderer.domElement;
  cv.addEventListener('pointermove', e => {
    if (e.buttons) { tip.style.display = 'none'; return; }
    const r = V.pick(e.clientX, e.clientY);
    if (!r) { tip.style.display = 'none'; return; }
    tip.innerHTML = partText(r.p); tip.style.display = 'block';
    const w = tip.offsetWidth, h = tip.offsetHeight;
    let x = e.clientX + 14, y = e.clientY + 14;
    if (x + w > innerWidth - 8) x = e.clientX - 14 - w; if (y + h > innerHeight - 8) y = e.clientY - 14 - h;
    tip.style.left = Math.max(8, x) + 'px'; tip.style.top = Math.max(8, y) + 'px';
  });
  cv.addEventListener('pointerleave', () => { tip.style.display = 'none'; });

  // ------------------------------------------------------------------ show / hide
  function applyShow() {
    const sb = $('#sBase').checked, sd = $('#sDart').checked;
    const keep = V.list.filter(r => (r.p.side === 'base' ? sb : sd)).map(r => r.p.name);
    V.show(keep.length === V.list.length ? null : keep);
    if (V.showLine) V.showLine($('#sLine').checked);
    V.render();
  }
  ['#sBase', '#sDart', '#sLine'].forEach(s => { $(s).onchange = applyShow; });
  function applySoil() {
    const see = $('#sSoil').checked;
    soilMat.transparent = see; soilMat.opacity = see ? 0.55 : 1.0; soilMat.depthWrite = !see; soilMat.needsUpdate = true; V.render();
  }
  $('#sSoil').onchange = applySoil;

  // ------------------------------------------------------------------ cameras
  let follow = false, followC = null;
  function overviewBox() {
    const xr = Math.max(BX[1][0] + 100, (MK.range_m || 0) * 1000 + 300);        // the base's range mark in view too
    const b = new THREE.Box3(new V3(Math.max(BX[0][0], -500), yc - 500, GZ), new V3(xr, yc + 500, Math.min(BX[1][2], 1200)));
    return b;
  }
  function setCam(name) {
    follow = false; followC = null;
    const db = V.bbox(dartNames);
    if (name === 'overview') V.view(-62, 20, 0.85, overviewBox());
    else if (name === 'side') V.view(-90, 4, 0.9);
    else if (name === 'top') V.view(-90, 89, 0.85, overviewBox());
    else if (name === 'base') V.view(-55, 24, 0.95, V.bbox(baseNames));
    else if (name === 'rail') {
      const nm = baseNames.filter(n => /^(launch_|spincast_)/.test(n));
      V.view(118, 16, 0.85, V.bbox(nm));
    } else if (name === 'seat') {
      const nm = baseNames.filter(n => /^(spincast_cover|launch_carriage$|launch_muzzle_roller$)/.test(n));
      const b = V.bbox(nm), near = b.distanceToPoint(db.getCenter(new V3())) < 600;
      V.view(90, 3, 0.9, near ? b.union(db) : b);
    } else if (name === 'muzzle') {
      const b = V.bbox(baseNames.filter(n => /^launch_muzzle_roller$/.test(n))), c = b.getCenter(new V3());
      const near = b.distanceToPoint(db.getCenter(new V3())) < 900;
      const bx = new THREE.Box3(c.clone().add(new V3(-260, -60, -300)), c.clone().add(new V3(160, 60, 80)));
      if (near) bx.union(db);
      V.view(90, 4, 0.95, bx);
    } else if (name === 'dart') V.view(-38, 24, 2.4, db);
    else if (name === 'soil') { $('#sSoil').checked = true; applySoil(); V.view(-15, 9, 2.0, db); }
    else if (name === 'follow') { V.view(-55, 18, 4.0, db); follow = true; followC = db.getCenter(new V3()); }
    else if (name === 'auto') V.view(-55, 24, 0.95);
    document.querySelectorAll('[data-c]').forEach(b => b.classList.toggle('on', b.dataset.c === name));
    updateLight(); V.render();
  }
  document.querySelectorAll('[data-c]').forEach(b => b.onclick = () => setCam(b.dataset.c));
  function followCam() {
    if (!follow) return;
    const c = V.bbox(dartNames).getCenter(new V3());
    if (followC) { const g = V.camGet(); V.cam([g.t[0] + c.x - followC.x, g.t[1] + c.y - followC.y, g.t[2] + c.z - followC.z], g.r, g.az, g.el); updateLight(); }
    followC = c;
  }

  // ------------------------------------------------------------------ explode, section cut, theme
  $('#explode').oninput = e => { V.explode(+e.target.value / 100); };
  let cutBox = null;
  function applyCut(fresh) {
    const ax = $('#cax').value;
    if (ax === 'none') { V.cut(null); $('#cval').textContent = ''; V.render(); return; }
    if (fresh || !cutBox) cutBox = V.bbox();
    const lo = cutBox.min[ax], hi = cutBox.max[ax], c = lo + (hi - lo) * (+$('#cut').value / 1000);
    V.cut(ax, c, $('#cflip').checked); $('#cval').textContent = `${ax} = ${c.toFixed(1)} mm`; V.render();
  }
  $('#cax').onchange = () => applyCut(true); $('#cut').oninput = () => applyCut(false); $('#cflip').onchange = () => applyCut(false);
  const themes = ['auto', 'light', 'dark']; let th = 0;
  $('#theme').onclick = () => {
    th = (th + 1) % 3; if (th === 0) document.documentElement.removeAttribute('data-theme'); else document.documentElement.dataset.theme = themes[th];
    $('#theme').textContent = 'theme: ' + themes[th]; applyTheme();
  };
  function applyTheme() { V.setTheme(isDark(), css()); V.setGround(false); buildGrid(); V.render(); }
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', applyTheme);
  $('#tInfo').onclick = () => $('#info').classList.toggle('more');
  $('#tTools').onclick = () => { $('#tools').classList.toggle('open'); $('#toggles').classList.toggle('up'); };

  // ------------------------------------------------------------------ frame loop
  let lastPhase = -1, lastS = -1;
  function update() {
    const s = sampleOf(t); if (s === lastS) return; pose(s); lastS = s; followCam();
    let pi = -1; for (let k = 0; k < PH.length; k++) if (t >= PH[k].t0 - 1e-9) pi = k; if (pi < 0) pi = 0;
    if (pi !== lastPhase) {
      lastPhase = pi; const p = PH[pi];
      $('#ptitle').textContent = `${pi + 1}. ${p.name.replace(/_/g, ' ')}`; $('#ptext').textContent = p.text || '';
      segs.forEach((g, j) => g.classList.toggle('on', j === pi)); PH.forEach(q => q.btn.classList.remove('on')); PH[pi].btn.classList.add('on');
    }
    readout(s);
    cur.style.left = (100 * (t - T0) / (T_END - T0)) + '%';
    $('#time').textContent = `${t.toFixed(2)} / ${T_END.toFixed(1)} s`;
  }
  function frame(now) {
    const dt = Math.min(0.25, (now - last) / 1000); last = now;
    if (playing && !dragging) {
      t += dt * speed;
      if (t > T_END) { if ($('#loop').checked) t = T0; else { t = T_END; playing = false; $('#play').textContent = 'play'; } }
    }
    if (!V.frozen()) update();
    V.renderIfNeeded(); requestAnimationFrame(frame);
  }
  update(); setCam('overview'); applySoil();
  window.SIM = {
    seek: x => { t = Math.max(T0, Math.min(T_END, +x)); lastS = -1; update(); V.render(); },
    pause: () => { playing = false; $('#play').textContent = 'play'; },
    play: () => { playing = true; $('#play').textContent = 'pause'; },
    time: () => t, phases: PH, viewer: V, cam: setCam,
    show: (b, d, l) => { $('#sBase').checked = b !== false; $('#sDart').checked = d !== false; $('#sLine').checked = l !== false; applyShow(); },
    cut: (axis, frac, flip) => { $('#cax').value = axis || 'none'; $('#cut').value = Math.round(1000 * (frac == null ? 0.5 : frac)); $('#cflip').checked = !!flip; applyCut(true); },
    cutAt: (axis, value, flip) => {
      $('#cax').value = axis; $('#cflip').checked = !!flip; cutBox = V.bbox();
      const lo = cutBox.min[axis], hi = cutBox.max[axis];
      $('#cut').value = Math.round(1000 * Math.max(0, Math.min(1, (value - lo) / Math.max(1e-6, hi - lo)))); applyCut(false);
    },
    explode: f => { $('#explode').value = Math.round(100 * f); V.explode(f); V.render(); },
    dartBox: () => { const b = V.bbox(dartNames); return [b.min.toArray(), b.max.toArray()]; },
  };
  window.SIM_SEEK = window.SIM.seek; window.SIM_PAUSE = window.SIM.pause; window.SIM_CAM = setCam; window.SIM_SHOW = window.SIM.show;
  window.SIM_CUT = window.SIM.cut; window.SIM_CUTAT = window.SIM.cutAt; window.SIM_EXPLODE = window.SIM.explode;
  window.SIM_CLEAN = () => { document.querySelectorAll('.panel').forEach(p => { p.style.display = 'none'; }); V.render(); };
  requestAnimationFrame(frame);
  window.READY = true;
});
