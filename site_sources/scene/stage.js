// The film of GrappStar in one canvas. How to use it: README.md.
import { WebGLRenderer, Scene, PerspectiveCamera, OrthographicCamera, Mesh, BufferGeometry, BufferAttribute, Vector2, Vector3, Vector4, Matrix4, Quaternion, Color, WebGLRenderTarget, DepthTexture,
  UnsignedIntType, NearestFilter, DataTexture, Data3DTexture, RGBAFormat, UnsignedByteType, LinearFilter, FrontSide, BackSide, NoToneMapping, SRGBColorSpace, ShaderMaterial, GLSL3, PlaneGeometry, Frustum, Sphere } from './vendor/three.min.js';
import { loadScene } from './src/load.js';
import { Rig, Machine } from './src/rig.js';
import { SURF, solidMaterial, solidDepth, clearMaterial } from './src/solid.js';
import { NOISE, LIGHT, FOG } from './src/glsl.js';
import { Rope, Spring, Mark } from './src/strand.js';
import { Sky } from './src/sky.js';
import { World, fieldHeight } from './src/world.js';
import { Post } from './src/post.js';
import { Film, CHAPTERS, BANG, TEXT } from './src/film.js';
import { Rover, WHEEL } from './src/rover.js';
import { PIECES } from './src/pieces.js';
import FILES from './data/files.js';

const HERE = new URL('./data/', import.meta.url);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const U = value => ({ value });
const TIERS = [                                                          // from a slow phone to a good graphics card
  { dpr: .75, msaa: 0, shadow: 1024, taps: 4, bokeh: 0, grass: .35 },
  { dpr: 1, msaa: 2, shadow: 1024, taps: 6, bokeh: 16, grass: .55 },
  { dpr: 1.25, msaa: 4, shadow: 2048, taps: 8, bokeh: 28, grass: .8 },
  { dpr: 1.75, msaa: 4, shadow: 2048, taps: 12, bokeh: 40, grass: 1 },
];

export async function createStage(canvas, opts = {}) {
  const fail = e => { canvas.dispatchEvent(new CustomEvent('stageerror', { detail: e })); throw e; };
  const onProgress = opts.onProgress || (() => {}), onLabel = opts.onLabel || (() => {});
  let renderer;
  try {
    const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: !!opts.keep });
    if (!gl) throw new Error('WebGL2 is not available');
    renderer = new WebGLRenderer({ canvas, context: gl, antialias: false, alpha: false, depth: false });
    if (!gl.getExtension('EXT_color_buffer_float') && !gl.getExtension('EXT_color_buffer_half_float')) throw new Error('no float pictures');
  } catch (e) { fail(e); }
  let data;
  try { data = await loadScene(HERE, FILES, onProgress); if (!opts.early) await data.rest; } catch (e) { fail(e); }
  try {
    const S = new Stage(canvas, renderer, data, opts, onProgress, onLabel), api = S.api();
    api.whole = S.whole ? Promise.resolve() : data.rest.then(() => { if (!S.dead) S.arrive(); }).catch(e => { canvas.dispatchEvent(new CustomEvent('stageerror', { detail: e })); throw e; });          // opts.early: the film starts with the dart, the launcher comes later
    return api;
  } catch (e) { fail(e); }
}

class Stage {
  constructor(canvas, renderer, data, opts, onProgress, onLabel) {
    Object.assign(this, { canvas, renderer, data, opts, onLabel });
    renderer.toneMapping = NoToneMapping; renderer.outputColorSpace = SRGBColorSpace; renderer.autoClear = false; renderer.info.autoReset = false;
    renderer.setPixelRatio(1);
    this.reduced = opts.reducedMotion ?? matchMedia('(prefers-reduced-motion: reduce)').matches;
    this.phone = Math.min(screen.width, screen.height) < 600 || /Mobi|Android/i.test(navigator.userAgent);
    this.tier = opts.quality ?? (this.phone ? 1 : 2);
    this.scene = new Scene(); this.cam = new PerspectiveCamera(35, 1, .02, 400);
    const S = this.shared = {
      uEnv: U(null), uEnvLod: U(5), uEnvGain: U(1), uEnvTurn: U(new Vector2(1, 0)), uSunDir: U(new Vector3(.4, .25, -.8).normalize()), uSunCol: U(new Vector3(4.6, 3.05, 1.72)),
      uShadow: U(null), uShadowM: U(new Matrix4()), uShadowP: U(new Vector4(1 / 2048, 1, .0008, 0)), uPhase: U(0), uKeyDir: U(new Vector3(0, 1, 0)), uKeyCol: U(new Vector3()), uShadowTaps: U(8),
      uCap: U(Array.from({ length: 12 }, () => new Vector3(0, -99, 0))), uCapR: U(new Vector4()), uBoxA: U(new Vector4(0, 0, .001, .001)), uBoxB: U(new Vector4(0, .2, 0, 0)),
      uFogCol: U(new Vector3(.52, .50, .54)), uFogSun: U(new Vector3(1.5, .86, .45)), uFogD: U(.0055), uClip: U(new Vector4(0, 0, 0, 1)),
      uEye: U(new Vector4()), uEyeK: U(0), uDust: U(0), uDustCol: U(new Vector3(.23, .150, .088)), uTime: U(0),
    };
    this.rig = new Rig(data);
    this.machines = {}; this.whole = data.here('launcher.p');
    for (const n of ['dart', 'launcher']) this.addMachine(n);
    this.springs = data.head.springs.map(s => { const sp = new Spring(S, this.machines.launcher.uRoot); sp.def = s; this.scene.add(sp.mesh); return sp; });
    this.rope = new Rope(S); this.scene.add(this.rope.mesh); this.mark = new Mark(); this.scene.add(this.mark.mesh);
    this.rover = new Rover(S); this.scene.add(this.rover.mesh);
    this.sky = new Sky(renderer, S); this.scene.add(this.sky.dome);
    { const p = new Vector3(), q = new Quaternion(); this.rig.dartAt(data.head.events.deploy0, p, q); _v.set(80, 0, 0).applyQuaternion(q).add(p); this.world = new World(this, data, { x: _v.x / 1000, z: -_v.y / 1000 }); } this.scene.add(this.world.group);
    this.table = makeTable(S); this.scene.add(this.table);
    this.post = new Post(renderer);
    this.lightCam = new OrthographicCamera(-1, 1, 1, -1, .01, 6);
    this.film = new Film(this);
    this.theme = opts.theme === 'studio' ? 'studio' : 'day';
    this.text = TEXT; this.wheel = 0; this.modeName = 'mission'; this.s = 0; this.goal = 0; this.exp = 0; this.expGoal = 0; this.orbiting = false; this.orb = null;
    this.visible = true; this.clock = 0; this.frames = 0; this.slow = 0; this.acc = 0; this.last = 0; this.dead = false; this.lit = null;
    this.setTier(this.tier); this.listen();
    this.sky.bake('day');
    if (this.whole) onProgress(.98);
    this.resize();
    this.apply(0); this.draw({});                                      // compiles every shader before the page says "ready"
    if (this.whole) onProgress(1);
    if (!opts.manual) this.loop = requestAnimationFrame(t => this.frame(t));
  }

  addMachine(name) {
    const { data, shared } = this, b = data.head.blocks[name], g = new BufferGeometry(), old = this.machines[name];
    if (!data.here(name + '.p')) {                                          // not there yet: its joints and places, but nothing to draw
      let o = 0; for (const q of b.parts) { q.i0 = o; o += q.ni; } const m = new Machine(this.rig, name, SURF), own = { uRoot: U(new Matrix4()), uField: U(null), uFOn: U(0), uDust: U(0), uCutK: U(new Vector2(-1e4, -1e4)) };
      const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; b.parts.forEach(q => { for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], q.lo[i]); hi[i] = Math.max(hi[i], q.hi[i]); } });
      Object.assign(m, { empty: true, uRoot: own.uRoot, own, full: g, far: g, sha: g, mesh: { geometry: g }, meshes: [], ball: { c: new Vector3(...lo).add(new Vector3(...hi)).multiplyScalar(.5), r: Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) / 2000 + .22 } }); this.machines[name] = m; return;
    }
    const p = data.get(name + '.p'), n = data.get(name + '.n'), a = data.get(name + '.a'), idx = data.get(name + '.i');
    const m = new Machine(this.rig, name, SURF);
    { let o = 0; for (const q of b.parts) { q.i0 = o; o += q.ni; } }
    const pid = new Uint16Array(b.nv); b.parts.forEach((q, i) => pid.fill(i, q.v0, q.v0 + q.nv));
    const n16 = new Int16Array(n.length); for (let i = 0; i < n.length; i++) n16[i] = n[i] * 32;
    g.setAttribute('position', new BufferAttribute(p, 3)); g.setAttribute('aN', new BufferAttribute(n16, 2, true));
    g.setAttribute('aP', new BufferAttribute(pid, 1)); g.setAttribute('aA', new BufferAttribute(a, 1, true));
    // clear covers last: their triangles go into a second geometry
    const solid = [], clear = [];
    const inside = q => /^(esp32|bts7960|perfboard|fuse20):/.test(q.id);                                // shut in the box: drawn only when the launcher is taken apart
    [...b.parts].sort((x, y) => inside(x) - inside(y)).forEach(q => { if (inside(q) && m.outer === undefined) m.outer = solid.length; const to = q.m === 9 ? clear : solid; for (let i = q.i0; i < q.i0 + q.ni; i++) to.push(idx[i]); });
    const g2 = new BufferGeometry(); for (const k of Object.keys(g.attributes)) g2.setAttribute(k, g.attributes[k]);
    g.setIndex(new BufferAttribute(new Uint32Array(solid), 1)); g2.setIndex(new BufferAttribute(new Uint32Array(clear), 1));
    const thin = (key, cnt) => { const all = data.get(name + key), out = []; let o = 0; for (const q of b.parts) { if (q.m !== 9 && !inside(q)) for (let i = 0; i < q[cnt]; i++) out.push(all[o + i]); o += q[cnt]; }
      const t = new BufferGeometry(); for (const k of Object.keys(g.attributes)) t.setAttribute(k, g.attributes[k]); t.setIndex(new BufferAttribute(new Uint32Array(out), 1)); return t; };
    m.full = g; m.far = thin('.far', 'nf'); m.sha = thin('.sha', 'ns');
    let field = null; const f = b.field;
    if (f) { field = new Data3DTexture(new Uint8Array(data.get(name + '.f')), ...f.n); field.format = RGBAFormat; field.type = UnsignedByteType; field.minFilter = field.magFilter = LinearFilter; field.needsUpdate = true; }
    const own = { uPart: U(m.tex), uQ: U(new Vector4(...b.lo, b.s)), uRoot: old ? old.uRoot : U(new Matrix4()), uField: U(field), uFLo: U(new Vector3(...(f ? f.lo : [0, 0, 0])).addScalar(f ? -f.h * .5 : 0)),
      uFSize: U(f ? new Vector3(...f.n).multiplyScalar(f.h) : new Vector3(1, 1, 1)), uFOn: U(f ? 1 : 0), uFine: U(f ? f.h * .75 : 1), uDust: U(0), uCutK: U(new Vector2(-1e4, -1e4)) };
    m.uRoot = own.uRoot; m.own = own;
    m.mesh = new Mesh(g, solidMaterial(shared, own)); m.mesh.frustumCulled = false; m.mesh.userData.depth = solidDepth(own); m.mesh.userData.depthGeo = m.sha;
    this.scene.add(m.mesh); m.meshes = [m.mesh]; if (m.outer !== undefined) g.setDrawRange(0, m.outer);
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; b.parts.forEach(q => { for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], q.lo[i]); hi[i] = Math.max(hi[i], q.hi[i]); } });
    m.ball = { c: new Vector3(...lo).add(new Vector3(...hi)).multiplyScalar(.5), r: Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) / 2000 + (name === 'dart' ? .10 : .22) };
    if (clear.length) for (const side of [BackSide, FrontSide]) { const c = new Mesh(g2, clearMaterial(shared, own, side)); c.frustumCulled = false; c.renderOrder = 100 + (side === FrontSide ? 1 : 0); this.scene.add(c); m.meshes.push(c); }
    this.machines[name] = m;
  }

  arrive() { this.addMachine('launcher'); this.whole = true; this.shiftNow = -1; this.setShift(0); this.dirty = true; this.opts.onProgress?.(1); }
  setTier(i) {
    this.tier = clamp(i, 0, TIERS.length - 1); const q = this.q = TIERS[this.tier];
    if (this.shadowRT) { this.shadowRT.depthTexture.dispose(); this.shadowRT.dispose(); }
    const s = q.shadow, rt = this.shadowRT = new WebGLRenderTarget(s, s, { minFilter: NearestFilter, magFilter: NearestFilter, generateMipmaps: false });
    rt.depthTexture = new DepthTexture(s, s, UnsignedIntType); rt.depthTexture.minFilter = rt.depthTexture.magFilter = NearestFilter;
    this.shared.uShadow.value = rt.depthTexture; this.shared.uShadowP.value.x = 1 / s; this.shared.uShadowTaps.value = q.taps;
    this.world.setDensity(q.grass);
    if (this.w) this.resize(true);
  }

  resize(force) {
    const r = this.canvas.getBoundingClientRect(), w = Math.max(2, r.width || this.canvas.clientWidth || 300), h = Math.max(2, r.height || this.canvas.clientHeight || 150);
    const d = Math.min(this.opts.dpr || window.devicePixelRatio || 1, this.q.dpr * (this.opts.dprScale || 1));
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (!force && pw === this.pw && ph === this.ph) return;
    this.w = w; this.h = h; this.pw = pw; this.ph = ph;
    this.renderer.setSize(pw, ph, false); this.post.size(pw, ph, this.q.msaa);
    this.cam.aspect = w / h; this.dirty = true; this.acc = 0;
  }

  // ---------------------------------------------------------------- the picture for place s of the film (chapter + part of it)
  apply(s) {
    const f = this.film.at(s, this);                                      // poses the rig, fills cam, lens, sun, labels
    this.pose(f); this.view(f); this.state = f;
    return f;
  }
  pose(f) {
    const R = this.rig, S = this.shared;
    for (const n of ['dart', 'launcher']) {
      const m = this.machines[n]; m.update();
      const on = f.show ? f.show[n] !== false : true; m.on = on; m.meshes.forEach(x => { x.visible = on; });
      m.fade(q => (f.gone && f.gone[q.g]) || (f.open && n === 'launcher' && wiped(q, f))); m.own.uDust.value = n === 'dart' ? f.dust || 0 : f.dustL || 0;
      if (n === 'launcher') { const c = f.open; m.own.uCutK.value.set(planeOf(1, f), planeOf(2, f)); if (!!c !== !!m.isCut) { m.isCut = !!c; m.cut(q => c && !/^[si]:/.test(q.id) && cutOf(q)); } }
      B2W(m.root, m.uRoot.value); if (f.lift) m.uRoot.value.elements[13] += f.lift;
      m.own.uFOn.value = (m.own.uField.value ? 1 : 0) * (1 - ease(f.explode || 0));
    }
    const lm = this.machines.launcher, rail = R.joints[R.byName.launch_rail], sled = R.joints[R.byName.launch_carriage];
    this.springs.forEach(sp => {
      const o = sp.own, x = (f.explode || 0);
      o.uA.value.set(...sp.def.a); o.uB.value.set(...sp.def.c);
      _m.multiplyMatrices(lm.rootInv, rail.world).multiply(rail.rest); o.uA.value.applyMatrix4(_m);
      _m.multiplyMatrices(lm.rootInv, sled.world).multiply(sled.rest); o.uB.value.applyMatrix4(_m);
      o.uUp.value.set(-.56, 0, .83); sp.mesh.visible = lm.on && !lm.empty; o.uShake.value.set(...(f.shake || [0, 0])); o.uCutY.value = planeOf(1, f);
      if (this.springShift) { const q = this.springShift; const k = sp.def.id === 'l' ? 1 : sp.def.id === 'r' ? -1 : -1.45; _v.set(q.x * x, q.y * x * k, q.z * x); o.uA.value.add(_v); o.uB.value.add(_v); }
    });
    S.uDust.value = f.dust || 0; this.table.visible = !!f.table;
    // the bodies that take sky from the ground
    const c = S.uCap.value, d = this.machines.dart, M = d.uRoot.value;
    const cap = (i, a, b, m) => { c[2 * i].set(...a); c[2 * i + 1].set(...b); if (m) { c[2 * i].applyMatrix4(m); c[2 * i + 1].applyMatrix4(m); } c[2 * i].applyMatrix4(M); c[2 * i + 1].applyMatrix4(M); };
    const at = n => _m2.multiplyMatrices(d.rootInv, R.joints[R.byName[n]].world);
    cap(0, [18, 0, 0], [145, 0, 0]);
    cap(1, [10, 0, 0], [95, 0, 0], at('dart_pod_L').clone()); cap(2, [10, 0, 0], [95, 0, 0], at('dart_pod_R').clone());
    cap(3, [0, 0, 4], [118, 0, 4], at('dart_leg').clone());
    S.uCapR.value.set(.021, .009, .009, .005).multiplyScalar(d.on ? 1 : 0);
    const bx = f.rover ? { x: -.08, z: -.068, a: .25, b: .14 } : { x: -.12, z: -.07, a: .24, b: .15 }, base = R.joints[0].val / 1000;
    this.rover.mesh.visible = !!f.rover; if (f.rover) this.rover.set(base, f.rover.y || 0, base / WHEEL * (f.rover.slip || 1) + (f.rover.spin || 0), f.rover.soil ?? .6);
    S.uBoxA.value.set(bx.x + base, bx.z, bx.a, bx.b); S.uBoxB.value.set(lm.on && this.modeName !== 'dart' ? 1 : 0, f.rover ? .40 : .48, 0, 0);
    // rope
    if (f.rope !== false) { const n = f.rope ? f.rope.n : R.line(R.now, this.lineBuf || (this.lineBuf = new Float32Array(R.lineN * 3))), p = f.rope ? f.rope.p : this.lineBuf;
      if (!f.rope || !f.rope.world) { for (let i = 0; i < n; i++) { const x = p[3 * i], y = p[3 * i + 1], z = p[3 * i + 2]; _r[3 * i] = x / 1000; _r[3 * i + 1] = (z - GZ) / 1000; _r[3 * i + 2] = -y / 1000; } this.soften(n); this.rope.set(_r, n); } else this.rope.set(p, n); }
    this.rope.mesh.visible = f.rope !== false; this.mark.set(f.mark || []);
    this.world.update(f, this);
  }
  soften(n) {                                                             // the loose rope behind the dart has no sharp bends
    for (let k = 0; k < 6; k++) for (let i = 26; i < n - 1; i++) for (let c = 0; c < 3; c++) _r[3 * i + c] += .5 * ((_r[3 * i - 3 + c] + _r[3 * i + 3 + c]) / 2 - _r[3 * i + c]);
  }
  view(f) {
    const c = this.cam, k = f.cam, S = this.shared, film = this.modeName === 'mission', D = k.pos.distanceTo(k.look), T0 = Math.tan(k.fov * Math.PI / 360);
    let back = 1, T = T0; c.up.set(Math.sin((k.roll || 0) + (f.tilt || 0)), Math.cos((k.roll || 0) + (f.tilt || 0)), 0); this.sky.tilt(f.tilt || 0); this.shift = [0, 0];
    const stand = () => { _v.copy(k.pos).sub(k.look).multiplyScalar(back).add(k.look); if (film) _v.y = Math.max(_v.y, fieldHeight(_v.x, _v.z) + (back > 1.05 ? .035 : k.minY ?? .012)); c.position.copy(_v); c.lookAt(k.look); c.updateMatrixWorld(); };
    if (film) {                                                           // what the shot is about fills the free part of the picture: the camera steps back and the lens opens, half each
      const [x0, y0, x1, y1] = this.roomAt(f.s), most = this.h / 2 / T0 * (this.rooms ? 1.15 : 1); let q, u;
      const size = () => { q = this.film.seen(f, c); u = ((x1 - x0) / 2 / q[2]) ** -8 + ((y1 - y0) / 2 / q[3]) ** -8 + most ** -8; u = u ** -.125; };
      stand(); size(); back = Math.min(3, Math.max(.9, Math.sqrt(this.h / 2 / u / T0))); stand(); size(); T = Math.min(.70, this.h / 2 / u); u = this.h / 2 / T;
      this.shift = [((x0 + x1) / 2 - q[0] * u) / this.w * 2 - 1, 1 - ((y0 + y1) / 2 + q[1] * u) / this.h * 2];
    } else {                                                              // an upright phone sees less to the sides
      const ta = this.w / this.h, p = clamp((1.33 - ta) / .4), need = lerp(D * T0 * ta, k.need, p); if (p > 0) { T = Math.min(.577, T0 * Math.sqrt(Math.max(1, need / (D * T0 * ta)))); back = need / (D * T * ta); } stand();
    }
    c.fov = Math.atan(T) * 360 / Math.PI;
    S.uEye.value.set(c.position.x, c.position.z, lerp(k.look.x, c.position.x, .12), lerp(k.look.z, c.position.z, .12)); S.uEyeK.value = 1 - ease((c.position.y - .13) / .12);           // a low camera: the grass right before it steps aside
    c.near = Math.max(.006, Math.min(.05, (k.focus || 1) * .06)); c.far = 300; this.lens();
    const L = this.post.lens; L.focus = (k.focusAt ? k.focusAt.distanceTo(c.position) : c.position.distanceTo(k.look)); L.aperture = this.q.bokeh || this.stilling ? (k.blur ?? .006) : 0; L.near = c.near; L.far = c.far; this.focusDist = L.focus;
    const o = this.post.mOut.uniforms; o.uExp.value = f.exposure ?? 1; this.post.mBokeh.uniforms.uMove.value.set(...(f.pan || [0, 0])); this.running(f);  o.uFade.value = f.fade ?? 1; o.uVig.value = f.vig ?? .8; o.uBloom.value = f.bloom ?? .055;
    this.rope.own.uPx.value = Math.tan(c.fov * Math.PI / 360) / this.ph * 1.15; this.mark.own.uSize.value.set(this.pw / 2, this.ph / 2, 1.1 * this.pw / this.w);
    _fr.setFromProjectionMatrix(_m.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse));                             // a machine out of the picture is not drawn
    for (const n of ['dart', 'launcher']) { const m = this.machines[n]; m.mesh.geometry = m.full; if (!m.on || f.explode || this.modeName !== 'mission') continue; _sp.center.copy(m.ball.c).applyMatrix4(m.uRoot.value); _sp.radius = m.ball.r * (n === 'launcher' ? 1 : 1.3); const v = _fr.intersectsSphere(_sp), small = f.small === n; m.meshes.forEach(x => { x.visible = v; }); m.mesh.geometry = small || c.position.distanceTo(_sp.center) * c.fov / 34 > (n === 'dart' ? .7 : .95) * (this.tier < 2 ? .7 : 1) ? m.far : m.full; if (n === 'launcher') this.springs.forEach(q => { q.mesh.visible = q.mesh.visible && v; }); }
    const K = f.key || [-.62, .70, .45, .95]; S.uKeyDir.value.set(K[0], K[1], K[2]).applyQuaternion(c.quaternion).normalize(); S.uKeyCol.value.set(...(f.keyCol || [.92, .98, 1.08])).multiplyScalar(K[3]);
    // sun and its shadow box round what matters
    S.uSunDir.value.copy(f.sun); this.sky.turn(f.sun); S.uSunCol.value.set(...(f.sunCol || [4.4, 2.95, 1.70])); S.uClip.value.copy(f.clip || _noclip);
    const ctr = f.shadowAt || k.look, R = f.shadowR = (f.shadowR || .5) * clamp((T * back / T0) ** .7, 1, 1.5); this.sunBox(ctr, R, f.sun);
  }
  running(f) {                                                            // the dart in the moment of the shot: smeared along its way
    const u = this.post.mBokeh.uniforms, c = this.cam; u.uRunR.value.x = 0; if (!f.run) return; const [a, b] = f.run.map(p => _v.copy(p).project(c).clone()); if (a.z > 1 || b.z > 1) return;
    _v.copy(f.run[0]).lerp(f.run[1], .5); const z = _v.distanceTo(c.position), P = this.post; const len = Math.hypot((b.x - a.x) * c.aspect, b.y - a.y) / 2; if (len < .004) return;
    u.uRun.value.set((a.x + b.x) / 4 + .5, (a.y + b.y) / 4 + .5, (b.x - a.x) / 4, (b.y - a.y) / 4); u.uRunR.value.set(.13 / z / Math.tan(c.fov * Math.PI / 360) / 2, c.aspect, P.lens.aperture * this.ph * .5 * (z - this.focusDist) / z, 2.2);
  }
  lens() {                                                                // the lens moved sideways: what stood in the middle now stands in the middle of the free part
    const c = this.cam, e = c.projectionMatrix.elements; c.updateProjectionMatrix(); e[8] -= this.shift[0]; e[9] -= this.shift[1]; c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
  }
  roomAt(s) {
    const L = this.rooms; if (!L) return [0, 0, this.w, this.h];                                        // [free part of the first chapter, of the others, of a picture without words, of the last one]
    const c = Math.min(CHAPTERS.length - 1, Math.floor(s)), u = s - c, [i, o] = this.text[c], k = (c ? ease((u - i + .09) / .09) : 1) * (1 - ease((u - o) / .10));
    const free = (c && L[2]) || L[1], end = L[3] && c === CHAPTERS.length - 1 ? ease((u - .70) / .16) : 0;
    return free.map((x, n) => lerp(lerp(x, L[c ? 1 : 0][n], k), L[3] ? L[3][n] : x, end));
  }
  sunBox(ctr, R, dir) {
    const L = this.lightCam, s = this.q.shadow; L.left = L.bottom = -R; L.right = L.top = R; const D = Math.max(1.2, R * 2.5); L.near = .01; L.far = D * 2;
    L.position.copy(ctr).addScaledVector(dir, D); L.up.set(0, 1, 0); L.lookAt(ctr); L.updateMatrixWorld();
    _v.copy(ctr).applyMatrix4(L.matrixWorldInverse); const tx = 2 * R / s;                            // whole pixels: no swimming edges
    L.left += _v.x - Math.round(_v.x / tx) * tx; L.right += _v.x - Math.round(_v.x / tx) * tx; L.updateProjectionMatrix();
    this.shared.uShadowM.value.makeScale(.5, .5, .5).setPosition(.5, .5, .5).multiply(L.projectionMatrix).multiply(L.matrixWorldInverse);
    const P = this.shared.uShadowP.value; P.x = 1 / s; P.y = (L.far - L.near) * (this.softSun ?? .020) / (2 * R); P.z = tx * 1.3; P.w = 1;
  }
  shadows() {
    const r = this.renderer, list = [], hide = [];
    this.scene.traverse(o => { if (!o.isMesh) return; if (o.visible && o.userData.depth) { list.push([o, o.material, o.geometry]); o.material = o.userData.depth; if (o.userData.depthGeo) o.geometry = o.userData.depthGeo; } else if (o.visible) { hide.push(o); o.visible = false; } });
    this.world.thin(this.cam, true); r.setRenderTarget(this.shadowRT); r.clear(true, true, false); r.render(this.scene, this.lightCam);
    for (const [o, m, g] of list) { o.material = m; o.geometry = g; } for (const o of hide) o.visible = true; this.world.thin(this.cam, false);
  }
  draw({ still = 0 } = {}) {
    const r = this.renderer, T = this.post.targets; r.info.reset();
    this.shared.uPhase.value = 0; this.shadows();
    this.shadowTri = r.info.render.triangles; r.setRenderTarget(T.main); r.clear(true, true, false); r.render(this.scene, this.cam); this.mainTri = r.info.render.triangles - this.shadowTri;
    this.post.finish({ time: this.reduced || still ? 0 : this.clock, taps: this.q.bokeh });
  }
  // a finished still: many exposures, each through another point of the lens and with the sun seen from another point of its disc
  async still(chapter, n = 48, at) {
    const back = this.stilling; this.stilling = true; const s = chapter + (at ?? CHAPTERS[chapter]?.still ?? .5);
    if (chapter >= 0) { this.s = this.goal = Math.min(s, CHAPTERS.length - 1e-4); }
    const keepT = this.shared.uShadowTaps.value; this.shared.uShadowTaps.value = Math.max(8, keepT);
    if (!this.opts.manual || this.w === undefined) this.resize();
    const f = this.modeName === 'mission' ? this.apply(this.s) : this.applyFree(); this.labels(f);
    await this.expose(f, n);
    this.shared.uShadowTaps.value = keepT; this.stilling = back; this.heldStill = true;
  }
  async expose(f, n) {
    const r = this.renderer, c = this.cam, post = this.post, pos = c.position.clone(), F = this.focusDist, look = new Vector3(0, 0, -1).applyQuaternion(c.quaternion), sun = f.sun.clone();
    const right = new Vector3(1, 0, 0).applyQuaternion(c.quaternion), up = new Vector3(0, 1, 0).applyQuaternion(c.quaternion), A = post.lens.aperture * 2 * Math.tan(c.fov * Math.PI / 360) * F;
    const token = this.token = {}; post.accStart();
    for (let i = 0; i < n; i++) {
      const u = halton(i + 1, 2), v = halton(i + 1, 3), a = 2 * Math.PI * halton(i + 1, 5), q = Math.sqrt(halton(i + 1, 7));
      const ex = Math.cos(a) * q * A, ey = Math.sin(a) * q * A;
      c.position.copy(pos).addScaledVector(right, ex).addScaledVector(up, ey);
      // shear the picture so that the plane in focus stays where it is, and move it by a part of a pixel
      this.lens(); const e = c.projectionMatrix.elements;
      e[8] += -2 * (u - .5) / this.pw - ex / F * e[0]; e[9] += -2 * (v - .5) / this.ph - ey / F * e[5]; c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); c.updateMatrixWorld();
      const b = 2 * Math.PI * halton(i + 1, 11), g = Math.sqrt(halton(i + 1, 13)) * .022;
      _v.crossVectors(sun, _y).normalize(); _v2.crossVectors(_v, sun); _v3.copy(sun).addScaledVector(_v, Math.cos(b) * g).addScaledVector(_v2, Math.sin(b) * g).normalize();
      this.shared.uSunDir.value.copy(_v3); this.softSun = .006; this.sunBox(f.shadowAt || f.cam.look, f.shadowR || .5, _v3); this.softSun = undefined;
      this.shared.uPhase.value = i * .618; this.shadows();
      r.setRenderTarget(post.targets.main); r.clear(true, true, false); r.render(this.scene, c); post.accAdd();
      if (this.opts.manual ? false : i % 4 === 3) { post.finish({ still: true }); await new Promise(z => requestAnimationFrame(z)); if (this.token !== token) return; }
    }
    c.position.copy(pos); this.lens(); c.updateMatrixWorld(); this.shared.uSunDir.value.copy(sun);
    post.finish({ still: true });
  }

  labels(f) {
    const out = [], took = [];
    for (const l of f.labels || []) {
      if (l.along) {                                                        // a name on a long line: at the place of the line that lies low in the free part of the picture
        const [x0, y0, x1, y1] = this.roomAt(f.s), want = y0 + (y1 - y0) * .80, on = q => _v.lerpVectors(l.along[0], l.along[1], q).project(this.cam); let best = -1, d = 1e9;
        for (let i = 0; i <= 60; i++) { on(i / 60); const x = (_v.x * .5 + .5) * this.w, y = (.5 - _v.y * .5) * this.h; if (_v.z > 1 || x < x0 || x > x1 - 40 || y < y0 || y > y1) continue; const e = Math.abs(y - want); if (e < d) { d = e; best = i / 60; } }
        if (best < 0) continue; l.at = new Vector3().lerpVectors(l.along[0], l.along[1], best);
      }
      _v.copy(l.at).project(this.cam); const x = (_v.x * .5 + .5) * this.w, y = (.5 - _v.y * .5) * this.h;
      let on = _v.z < 1 && l.on !== false && x > 0 && y > 0 && x < this.w && y < this.h; const hw = l.text.length * 3.8 + 12, X = Math.min(x, this.w - 2 * hw - 46);                  // names that would lie on top of each other: the later one waits
      if (on && took.some(q => Math.abs(q.x - X) < q.hw + hw && Math.abs(q.y - y) < 27)) on = false; if (on) took.push({ x: X, y, hw });
      out.push({ id: l.id, text: l.text, x: Math.round(x * 10) / 10, y: Math.round(y * 10) / 10, visible: on });
    }
    const key = JSON.stringify(out), shot = f.cam.shot, cut = shot !== this.lastShot; this.lastShot = shot; if (key !== this.lastLabels) { this.lastLabels = key; this.onLabel(out, cut); }          // cut: another picture, the old names have to go at once
  }

  // ---------------------------------------------------------------- the free modes: one machine alone, to turn and to take apart
  applyFree() {
    const n = this.modeName, m = this.machines[n], x = this.exp;
    const f = this.film.free(n, this, x);
    this.pose(f); this.view(f); this.state = f; return f;
  }

  frame(now) {
    if (this.dead) return;
    this.loop = requestAnimationFrame(t => this.frame(t));
    const dt = Math.min(.1, (now - this.last) / 1000 || .016); this.last = now;
    if (!this.visible || document.hidden || this.stilling || this.lost) { this.t0 = 0; return; }
    this.clock += dt; this.shared.uTime.value = this.clock;
    if (this.reduced) {                                                     // no motion of its own: finished stills; what the visitor turns by hand is drawn at once
      const k = this.goalStill(); if (k !== this.moved) { this.moved = k; this.movedAt = now; if (this.modeName !== 'mission') { const f = this.applyFree(); this.draw({ still: 1 }); this.labels(f); } }
      else if (this.heldS !== k && now - this.movedAt > (this.modeName === 'mission' ? 60 : 350)) { this.heldS = k; this.still(this.modeName === 'mission' ? Math.floor(this.goal) : -1, 32); }
      return;
    }
    if (this.playing) { const p = this.playing; p.t += dt / p.len; this.goal = this.s = p.i + Math.min(.9999, ease2(p.t)); if (p.t >= 1) { this.playing = null; p.done(); } }
    else this.go(dt);
    { const g = this.dugGoal ?? 1, k = this.film.dug1 ?? 1; this.film.dug1 = Math.abs(g - k) < .004 ? g : k + (g - k) * (1 - Math.exp(-dt * 5)); }
    this.wheel += dt * 9.5 * this.film.digging(this.s);
    const e0 = this.exp; this.exp += (this.expGoal - this.exp) * (1 - Math.exp(-dt * 5));
    const f = this.modeName === 'mission' ? this.apply(this.s) : this.applyFree();
    this.draw({}); this.labels(f); this.measure(now);
    if (this.opts.onFrame && this.modeName === 'mission') this.opts.onFrame({ s: this.s, bang: this.bang, t: f.t, pull: f.pull, dig: this.film.digging(this.s) });
  }
  // after the scroll, softly; and the shot, which runs by itself once it has been set off
  go(dt) {
    const B = BANG, d = this.goal - this.s, was = this.s; if (this.bang !== undefined) {
      this.bang += dt; this.s = B.a + (B.b - B.a) * Math.min(.9999, this.bang / B.len); if (this.bang >= B.len) { this.bang = undefined; this.fired = true; } return; }
    let s = was + (Math.abs(d) > 1.6 ? d : d * (1 - Math.exp(-dt * 7))); if (Math.abs(this.goal - s) < 1e-5) s = this.goal;
    if (was < B.a && s >= B.a && !this.fired && this.goal < B.b + 1.2) { this.s = B.a; this.bang = 0; return; }
    if (s >= B.b) this.fired = true;
    if (this.goal < B.a) { if (was >= B.a && s < B.b) s = B.a - 1e-4; if (s < B.a) this.fired = false; }                  // scrolled back: ready for the next one
    else if (this.fired && s < B.b) s = B.b - 1e-4;                                                                       // it has flown: the picture after it stays
    this.s = s;
  }
  goalStill() { const b = this.orb; return [this.modeName, this.dugGoal, Math.floor(this.goal), this.exp, this.lit, this.pw, this.ph, b ? [b.az, b.el, b.zoom].map(x => x.toFixed(3)) : ''].join(); }
  measure(now) {                                                          // the time between pictures decides how much each may cost
    const d = now - (this.t0 || now); this.t0 = now; if (d <= 0 || d > 1500) return;
    this.ms = this.ms ? this.ms * .95 + d * .05 : d; this.frames++;
    if (this.opts.quality !== undefined || this.frames < (this.ms > 90 ? 6 : this.ms > 45 ? 18 : 45)) return;
    if (this.ms > 27 && this.tier > 0) { const slow = this.ms; this.frames = 0; this.ms = 0; const down = this.tier - (slow > 60 ? 2 : 1); this.capTier = Math.max(0, down); this.setTier(down); }
    else if (this.ms < 17.6 && this.frames > 240 && this.tier < (this.capTier ?? (this.phone ? 2 : 3))) { this.frames = 0; this.ms = 0; this.setTier(this.tier + 1); }
  }

  listen() {
    const c = this.canvas; const on = (t, e, f, o) => { t.addEventListener(e, f, o); (this.off ||= []).push(() => t.removeEventListener(e, f, o)); };
    this.ro = new ResizeObserver(() => this.resize()); this.ro.observe(c);
    this.io = new IntersectionObserver(e => { this.visible = e[e.length - 1].isIntersecting; }, { rootMargin: '80px' }); this.io.observe(c);
    on(c, 'webglcontextlost', e => { e.preventDefault(); this.lost = true; c.dispatchEvent(new CustomEvent('stagelost')); });
    on(c, 'webglcontextrestored', () => { this.lost = false; this.sky.env = {}; this.sky.bake(this.modeName === 'mission' ? this.theme : 'studio'); this.setTier(this.tier); c.dispatchEvent(new CustomEvent('stagerestored')); });
    const P = new Map(); let pinch = 0;
    const act = () => this.orbiting && this.modeName !== 'mission';
    on(c, 'pointerdown', e => { if (!act()) return; P.set(e.pointerId, e); c.setPointerCapture(e.pointerId); });
    on(c, 'pointermove', e => {
      if (!P.has(e.pointerId)) return; const o = P.get(e.pointerId), b = this.orb; P.set(e.pointerId, e); if (!b) return;
      if (P.size === 1) { b.vaz = -(e.clientX - o.clientX) * .0055; b.vel = (e.clientY - o.clientY) * .0045; b.az += b.vaz; b.el = clamp(b.el + b.vel, -.35, 1.45); b.touched = true; }
      else { const [p, q] = [...P.values()], d = Math.hypot(p.clientX - q.clientX, p.clientY - q.clientY); if (pinch) b.zoom = clamp(b.zoom * pinch / d, .35, 1.8); pinch = d; }
    });
    const up = e => { P.delete(e.pointerId); pinch = 0; }; on(c, 'pointerup', up); on(c, 'pointercancel', up);
    on(c, 'wheel', e => { if (!act() || !(e.ctrlKey || this.opts.wheelZoom)) return; e.preventDefault(); this.orb.zoom = clamp(this.orb.zoom * Math.exp(e.deltaY * .002), .35, 1.8); }, { passive: false });
  }

  api() {
    const S = this;
    return {
      chapters: CHAPTERS.map(({ id, title }) => ({ id, title })),
      setScroll(i, t) { if (S.playing) { S.playing.done(); S.playing = null; } S.goal = S.film.offCut(clamp(i + clamp(t, 0, .9999), 0, S.whole ? CHAPTERS.length - 1e-4 : .50)); },
      play(i) { return new Promise(done => { if (S.playing) S.playing.done(); if (S.reduced) { S.goal = i; done(); return; } S.playing = { i, t: 0, len: CHAPTERS[i].len, done }; }); },
      mode(m) {
        if (!['mission', 'dart', 'launcher'].includes(m) || m === S.modeName) return;
        S.modeName = m; S.highlight(null); S.exp = S.expGoal = 0; S.shiftNow = -1; S.setShift(0); S.orb = m === 'mission' ? null : S.film.orbit0(m); S.sky.bake(m === 'mission' ? S.theme : 'studio');
      },
      explode(x) { S.expGoal = clamp(x); if (S.opts.manual || S.reduced) S.exp = S.expGoal; },
      orbit(on) { S.orbiting = !!on; S.canvas.style.touchAction = on ? 'none' : ''; },
      highlight(id) { S.highlight(id); },
      parts() { return PIECES.filter(p => S.modeName === 'mission' || p.of === S.modeName).map(({ id, name, what }) => ({ id, name, what })); },
      ground(k) { S.dugGoal = k === 'settled' ? 0 : 1; if (S.opts.manual || S.reduced) S.film.dug1 = S.dugGoal; },
      still(i, n) { return S.still(i, n); },
      room(list, text) { S.rooms = list && list.length ? [list[0], list[1] || list[0], ...list.slice(2)] : null; if (text) S.text = text; },
      pick(x, y) { return S.pick(x, y); },
      resize() { S.resize(); }, dispose() { S.dispose(); },
      _stage: S,
    };
  }
  // which named piece is in front at x, y (CSS pixels from the canvas' top left corner)? null: none. Only for the two free modes
  pick(x, y) {
    const n = this.modeName, m = this.machines[n]; if (!m || m.empty) return null;
    this.applyFree(); const c = this.cam, X = x / this.w * 2 - 1, Y = 1 - y / this.h * 2, a = new Vector3(X, Y, -1).unproject(c), b = new Vector3(X, Y, .9).unproject(c), root = new Matrix4().copy(m.uRoot.value).invert();
    a.applyMatrix4(root); b.applyMatrix4(root).sub(a).normalize();                                       // the ray in the machine's own frame, mm
    const pos = m.full.getAttribute('position').array, idx = m.idx || (m.idx = this.data.get(n + '.i')), k = this.data.head.blocks[n], q = [0, 0, 0], d = [0, 0, 0], T = m.data, W = T.length / m.parts.length; let best = Infinity, id = null;
    m.parts.forEach((p, i) => {
      const o = i * W; if (T[o + 26] > .5 || (m.outer !== undefined && /^(esp32|bts7960|perfboard|fuse20):/.test(p.id) && this.exp < .01)) return;
      const M = T.subarray(o, o + 12), t0 = a.x - M[3], t1 = a.y - M[7], t2 = a.z - M[11];                       // the part has only been turned and moved: back into its rest frame
      for (let j = 0; j < 3; j++) { q[j] = M[j] * t0 + M[4 + j] * t1 + M[8 + j] * t2; d[j] = M[j] * b.x + M[4 + j] * b.y + M[8 + j] * b.z; }
      let u = 0, v = best; for (let j = 0; j < 3; j++) { const r = 1 / (d[j] || 1e-12), s = (p.lo[j] - .5 - q[j]) * r, e = (p.hi[j] + .5 - q[j]) * r; u = Math.max(u, Math.min(s, e)); v = Math.min(v, Math.max(s, e)); } if (u > v) return;
      for (let e = p.i0; e < p.i0 + p.ni; e += 3) {
        const A = 3 * idx[e], B = 3 * idx[e + 1], C = 3 * idx[e + 2], ax = pos[A] * k.s, ay = pos[A + 1] * k.s, az = pos[A + 2] * k.s;
        const e1x = pos[B] * k.s - ax, e1y = pos[B + 1] * k.s - ay, e1z = pos[B + 2] * k.s - az, e2x = pos[C] * k.s - ax, e2y = pos[C + 1] * k.s - ay, e2z = pos[C + 2] * k.s - az;
        const hx = d[1] * e2z - d[2] * e2y, hy = d[2] * e2x - d[0] * e2z, hz = d[0] * e2y - d[1] * e2x, det = e1x * hx + e1y * hy + e1z * hz; if (Math.abs(det) < 1e-9) continue;
        const sx = q[0] - k.lo[0] - ax, sy = q[1] - k.lo[1] - ay, sz = q[2] - k.lo[2] - az, f = (sx * hx + sy * hy + sz * hz) / det; if (f < 0 || f > 1) continue;
        const gx = sy * e1z - sz * e1y, gy = sz * e1x - sx * e1z, gz = sx * e1y - sy * e1x, g = (d[0] * gx + d[1] * gy + d[2] * gz) / det; if (g < 0 || f + g > 1) continue;
        const z = (e2x * gx + e2y * gy + e2z * gz) / det; if (z > 0 && z < best) { best = z; id = p.g; }
      }
    });
    if (n === 'launcher') for (const sp of this.springs) {                                                    // a spring is a round bar for the finger
      const A = sp.own.uA.value, B = sp.own.uB.value, u = _v.copy(B).sub(A), w = _v2.copy(a).sub(A), uu = u.dot(u), ub = u.dot(b), wb = w.dot(b), wu = w.dot(u), den = uu - ub * ub; if (den < 1e-6) continue;
      const s = clamp((wu - wb * ub) / den), z = s * ub - wb; if (_v3.copy(a).addScaledVector(b, z).sub(A).addScaledVector(u, -s).length() < 9 && z > 0 && z - 7 < best) { best = z - 7; id = 'springs'; }
    }
    return PIECES.some(p => p.id === id && p.of === n) ? id : null;
  }
  highlight(id) {
    this.lit = id; const p = PIECES.find(q => q.id === id);
    for (const n of ['dart', 'launcher']) this.machines[n].setGlow(q => !p ? [0, 1] : q.g === id ? [1, 1] : [0, .13]);
    this.springs.forEach(s => { s.own.uGlow.value = id === 'springs' ? 1 : 0; s.own.uAlive.value = p && id !== 'springs' ? .13 : 1; });
  }
  setShift(x) {
    if (x === this.shiftNow) return; this.shiftNow = x;
    const L = this.machines.launcher; L.full.setDrawRange(0, x > .01 && this.modeName === 'launcher' ? Infinity : L.outer);
    for (const n of ['dart', 'launcher']) this.machines[n].parts.forEach((q, i) => { const d = this.film.away(n, q); const k = this.modeName === n ? x : 0; this.machines[n].shift[i].set(d[0] * k, d[1] * k, d[2] * k); });
    this.springShift = this.modeName === 'launcher' ? this.film.springAway : null;
  }
  dispose() {
    this.dead = true; cancelAnimationFrame(this.loop); this.ro.disconnect(); this.io.disconnect(); (this.off || []).forEach(f => f());
    this.scene.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); if (o.userData.depth) o.userData.depth.dispose(); });
    this.post.dispose(); this.sky.dispose(); this.world.dispose(); this.shadowRT.depthTexture.dispose(); this.shadowRT.dispose(); this.renderer.dispose();
  }
}
const _fr = new Frustum(), _sp = new Sphere();
const CUT = new Set(['rail', 'side_r', 'sled', 'yoke', 'axle', 'bumpers', 'levers', 'pins', 'sleeve', 'drive_gear']);         // what the cut through the launcher opens
const SIDE = new Set(['motor_mount', 'motor_inside', 'pinion', 'fuse', 'motor', 'main_gear', 'idlers', 'idler_bar', 'stand', 'winch_gear']);          // the motor side, out of the way for the gear with the gap
const cutOf = q => SIDE.has(q.g) || /winch_sw_index|third lever/.test(q.id) ? 2 : CUT.has(q.g) ? 1 : 0;
const planeOf = (c, f) => { const k = c === 2 ? f.side : f.open; return k ? c === 2 ? lerp(-74, 63, k) : lerp(14, CUTY, k) : -1e4; };                  // how far the straight cut has come in from the side
const wiped = (q, f) => { const c = cutOf(q); return c && /^[si]:/.test(q.id) && (q.lo[1] + q.hi[1]) / 2 < planeOf(c, f) + .2 ? 1 : 0; };                                              // a screw goes when its axis lies on the side that is taken away
const CUTY = 130.9, GZ = -173, _m = new Matrix4(), _m2 = new Matrix4(), _v = new Vector3(), _v2 = new Vector3(), _v3 = new Vector3(), _y = new Vector3(0, 1, 0), _noclip = new Vector4(0, 0, 0, 1), _r = new Float32Array(600);
const TO = new Matrix4().set(.001, 0, 0, 0, 0, 0, .001, -GZ / 1000, 0, -.001, 0, 0, 0, 0, 0, 1);           // base frame (mm, z up) to the world (m, y up)
function B2W(m, out) { return out.multiplyMatrices(TO, m); }
function makeTable(shared) {                                                // the dark table of the two free modes
  return new Mesh(new PlaneGeometry(12, 12).rotateX(-Math.PI / 2), new ShaderMaterial({ glslVersion: GLSL3, uniforms: { ...shared }, vertexShader: 'out vec3 vW; void main(){ vW = position; gl_Position = projectionMatrix*viewMatrix*vec4(position, 1.); }',
    fragmentShader: `precision highp float; precision highp sampler2D; in vec3 vW; layout(location=0) out vec4 o; ${NOISE}${LIGHT}${FOG}
void main(){ vec3 v = normalize(cameraPosition-vW), n = vec3(0.,1.,0.); vec2 p = vW.xz; float g = vn2(p*900.)*.5+vn2(p*2300.)*.5, m = fbm2(p*7.); n = normalize(n+vec3(vn2(p*1600.)-.5, 0., vn2(p*1600.+9.)-.5)*.05);
  float ao = bodyAO(vW, vec3(0.,1.,0.)); vec3 c = shade(vW, n, vec3(0.,1.,0.), v, vec3(.030,.031,.034)*(.8+.4*g), .47+.03*m, 0., vec3(.03), ao, vec3(0.,1.,0.), sunVis(vW, vec3(0.,1.,0.)), 0.);
  float d = length(p); c = mix(c, vec3(.010,.011,.013), smoothstep(.9, 3.8, d)); o = vec4(c, 1.); }` }));
}
function halton(i, b) { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; }
function ease2(x) { return clamp(x); }
