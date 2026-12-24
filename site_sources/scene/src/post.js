// From the raw light to the picture: depth of field, glow, film curve, vignette, grain. And the slow way for stills: many
// pictures with the lens, the sun and the pixel moved a little each time, averaged.
import { WebGLRenderTarget, HalfFloatType, FloatType, RGBAFormat, LinearFilter, NearestFilter, DepthTexture, UnsignedIntType, Scene, OrthographicCamera, Mesh, PlaneGeometry,
  RawShaderMaterial, GLSL3, Vector2, Vector4, NoBlending, CustomBlending, OneFactor, ClampToEdgeWrapping } from '../vendor/three.min.js';

const QV = `precision highp float; in vec3 position; out vec2 vU; void main(){ vU = position.xy*.5+.5; gl_Position = vec4(position.xy, 0., 1.); }`;
const H = `precision highp float; precision highp sampler2D; in vec2 vU; layout(location=0) out vec4 o;\n`;
const mat = (fs, uniforms, extra) => new RawShaderMaterial({ glslVersion: GLSL3, vertexShader: QV, fragmentShader: H + fs, uniforms, depthTest: false, depthWrite: false, blending: NoBlending, ...extra });
const U = value => ({ value });

export class Post {
  constructor(renderer) {
    this.r = renderer;
    this.scene = new Scene(); this.cam = new OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.quad = new Mesh(new PlaneGeometry(2, 2), null); this.quad.frustumCulled = false; this.scene.add(this.quad);
    this.lens = { focus: 1, aperture: 0, near: .01, far: 200 };
    const rt = (o = {}) => new WebGLRenderTarget(4, 4, { type: HalfFloatType, format: RGBAFormat, minFilter: LinearFilter, magFilter: LinearFilter, depthBuffer: false, generateMipmaps: false, ...o });
    this.rt = rt; this.targets = {};
    this.mDown = mat(`uniform sampler2D tC, tD; uniform vec2 uT; uniform vec4 uL; uniform float uMax;
float coc(float d){ float z = uL.z*uL.w/(uL.w-d*(uL.w-uL.z)); return clamp(uL.y*(z-uL.x)/z, -uMax, uMax); }
void main(){ vec3 c = vec3(0.); float w = 0., k = 0., m = 0.; for (int i=0;i<4;i++){ vec2 e = (vec2(i&1, i>>1)-.5)*uT; vec3 s = min(texture(tC, vU+e).rgb, vec3(40.)); float q = coc(texture(tD, vU+e).r); float a = 1./(1.+max(s.r,max(s.g,s.b))); c += s*a; w += a; if (abs(q) > m) { m = abs(q); k = q; } }
 o = vec4(c/w, k); }`, { tC: U(null), tD: U(null), uT: U(new Vector2()), uL: U(new Vector4()), uMax: U(24) });
    this.mBokeh = mat(`uniform sampler2D tC; uniform vec2 uT; uniform float uMax, uN; uniform vec2 uMove; uniform vec4 uRun, uRunR;
float ign(vec2 p){ return fract(52.9829189*fract(dot(p, vec2(.06711056,.00583715)))); }
void main(){ vec4 c0 = texture(tC, vU); vec3 acc = c0.rgb; float wt = 1., mine = abs(c0.a), near = 0.; float a = ign(gl_FragCoord.xy)*6.2831853;
 for (int i=0;i<64;i++){ if (float(i) >= uN) break; float r = sqrt((float(i)+.5)/uN), t = float(i)*2.39996323+a; vec2 e = vec2(cos(t), sin(t))*r*uMax; vec4 s = texture(tC, vU+e*uT); float d = r*uMax, q = abs(s.a);
  if (s.a > c0.a) q = min(q, mine*2.); float w = smoothstep(d-1.2, d+1.2, q); float hot = 1.+.35*min(6., max(0., dot(s.rgb, vec3(.33))-1.2)); acc += mix(acc/wt, s.rgb, w)*mix(1., hot, w); wt += mix(1., hot, w); if (s.a < 0.) near = max(near, w*smoothstep(1., 3., q)); }
 float al = max(smoothstep(.6, 2.2, mine), near); vec3 col = acc/wt; float far = smoothstep(1.0, 3.5, c0.a);                          // the camera swings with the dart: what is far behind runs
 if (far > 0. && dot(uMove, uMove) > 1e-8) { vec3 m = vec3(0.); float w = 0.; for (int i=0;i<14;i++){ vec4 s = texture(tC, vU+uMove*((float(i)+fract(a))/14.-.5)); float k = smoothstep(.6, 2.5, s.a)+1e-3; m += s.rgb*k; w += k; } col = mix(col, m/w, far); al = max(al, far); }
 if (uRunR.x > 0.) { vec2 k = vec2(uRunR.y, 1.), q = (vU-uRun.xy)*k, d = uRun.zw*k; float h = clamp(dot(q, d)/max(dot(d, d), 1e-9), -1., 1.);                       // the flying dart: its light is spread along the way it goes while the shutter is open
  if (length(q-d*h) < uRunR.x) { vec3 hit = vec3(0.), bk = vec3(0.); float n = 0.; for (int i=0;i<18;i++){ vec4 s = texture(tC, vU+uRun.zw*((float(i)+fract(a))/9.-1.)); float on = 1.-step(uRunR.w, abs(s.a-uRunR.z)); hit += s.rgb*on; bk += s.rgb*(1.-on); n += on; }
   if (n > 0.) { vec3 b = abs(c0.a-uRunR.z) < uRunR.w ? (n < 18. ? bk/(18.-n) : hit/n) : col; col = hit/18.+b*(1.-n/18.); al = 1.; } } }
 o = vec4(col, al); }`, { tC: U(null), uT: U(new Vector2()), uMax: U(24), uN: U(36), uMove: U(new Vector2()), uRun: U(new Vector4()), uRunR: U(new Vector4()) });
    this.mBDown = mat(`uniform sampler2D tC; uniform vec2 uT; uniform float uFirst; vec3 g(vec2 e){ vec3 c = texture(tC, vU+e*uT).rgb; if (uFirst > .5){ float l = max(c.r,max(c.g,c.b)); c *= smoothstep(.85, 2.6, l); c = min(c, vec3(14.)); } return c; }
void main(){ vec3 s = g(vec2(0.))*.125; s += (g(vec2(-1.,-1.))+g(vec2(1.,-1.))+g(vec2(-1.,1.))+g(vec2(1.,1.)))*.125; s += (g(vec2(-2.,0.))+g(vec2(2.,0.))+g(vec2(0.,-2.))+g(vec2(0.,2.)))*.0625; s += (g(vec2(-2.,-2.))+g(vec2(2.,-2.))+g(vec2(-2.,2.))+g(vec2(2.,2.)))*.03125; o = vec4(s, 1.); }`, { tC: U(null), uT: U(new Vector2()), uFirst: U(0) });
    this.mBUp = mat(`uniform sampler2D tC, tB; uniform vec2 uT; void main(){ vec3 s = vec3(0.); for (int y=-1;y<=1;y++) for (int x=-1;x<=1;x++) s += texture(tC, vU+vec2(x,y)*uT*1.1).rgb*float((2-abs(x))*(2-abs(y)))/16.; o = vec4(texture(tB, vU).rgb+s*.86, 1.); }`, { tC: U(null), tB: U(null), uT: U(new Vector2()) });
    this.mOut = mat(`uniform sampler2D tC, tDof, tB; uniform vec2 uT; uniform float uDof, uBloom, uExp, uGrain, uTime, uVig, uSat, uFade; uniform vec3 uTint;
vec3 curve(vec3 x){ vec3 a = x*x, b = a*a; return 15.5*b*a-40.14*b*x+31.96*b-6.868*a*x+.4298*a+.1191*x-.00232; }
vec3 agx(vec3 c){ c = mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104)*c;
 c = clamp(log2(max(c, 1e-7)), -12.47393, 4.026069); c = (c+12.47393)/16.5; c = curve(c);
 float l = dot(c, vec3(.2126,.7152,.0722)); c = max(c, 0.); c = pow(c, vec3(1.24))*1.04; c = mix(vec3(dot(c, vec3(.2126,.7152,.0722))), c, uSat);
 return mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116)*c; }
float h(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ vec3 c = texture(tC, vU).rgb; if (uDof > .5) { vec2 e = uT*1.5; vec4 d = (texture(tDof, vU+e)+texture(tDof, vU-e)+texture(tDof, vU+vec2(e.x,-e.y))+texture(tDof, vU+vec2(-e.x,e.y)))*.25; c = mix(c, d.rgb, d.a); }
 c += texture(tB, vU).rgb*uBloom; vec2 q = (vU-.5)*vec2(1.12, 1.); float r2 = dot(q,q); c *= mix(1., 1./(1.+r2*1.6)/(1.+r2*1.6)*1.0, uVig);
 c = agx(c*uExp*uTint); float l = dot(c, vec3(.2126,.7152,.0722)); c = mix(c, c*vec3(.985,1.0,1.02), 1.-smoothstep(0., .45, l));
 float g = h(gl_FragCoord.xy+fract(uTime)*vec2(97.,61.))+h(gl_FragCoord.xy*1.7+fract(uTime*1.3)*vec2(37.,17.))-1.; c += g*uGrain*(1.-.6*l); o = vec4(clamp(c*uFade, 0., 1.), 1.); }`,
      { tC: U(null), tDof: U(null), tB: U(null), uT: U(new Vector2()), uDof: U(0), uBloom: U(.055), uExp: U(1), uGrain: U(.022), uTime: U(0), uVig: U(.8), uSat: U(1.32), uFade: U(1), uTint: U([1, 1, 1]) });
    this.mAcc = mat(`uniform sampler2D tC; uniform float uW; void main(){ o = vec4(min(texture(tC, vU).rgb, vec3(60.))*uW, uW); }`, { tC: U(null), uW: U(1) }, { blending: CustomBlending, blendSrc: OneFactor, blendDst: OneFactor });
    this.mAvg = mat(`uniform sampler2D tC; void main(){ vec4 c = texture(tC, vU); o = vec4(c.rgb/max(c.a, 1e-4), 1.); }`, { tC: U(null) });
  }
  size(w, h, samples) {
    this.w = w; this.h = h;
    this.free();
    const T = this.targets, rt = this.rt;
    T.main = rt({ depthBuffer: true, samples }); T.main.setSize(w, h);
    T.main.depthTexture = new DepthTexture(w, h, UnsignedIntType); T.main.depthTexture.minFilter = T.main.depthTexture.magFilter = NearestFilter;
    const hw = Math.max(2, w >> 1), hh = Math.max(2, h >> 1);
    T.half = rt(); T.half.setSize(hw, hh); T.dof = rt(); T.dof.setSize(hw, hh);
    T.b = []; T.u = [];
    for (let i = 0, bw = hw, bh = hh; i < 6 && Math.min(bw, bh) > 6; i++) { bw = Math.max(2, bw >> 1); bh = Math.max(2, bh >> 1); const a = rt(), b = rt(); a.setSize(bw, bh); b.setSize(bw, bh); T.b.push(a); T.u.push(b); }
  }
  pass(m, target, clear = false) { this.quad.material = m; this.r.setRenderTarget(target); if (clear) this.r.clear(true, false, false); this.r.render(this.scene, this.cam); }
  accStart() { const T = this.targets; if (!T.acc) { T.acc = this.rt({ type: FloatType, minFilter: NearestFilter, magFilter: NearestFilter }); T.acc.setSize(this.w, this.h); T.avg = this.rt(); T.avg.setSize(this.w, this.h); } this.r.setRenderTarget(T.acc); const c = this.r.getClearAlpha(); this.r.setClearAlpha(0); this.r.clear(true, false, false); this.r.setClearAlpha(c); }
  accAdd(w = 1) { this.mAcc.uniforms.tC.value = this.targets.main.texture; this.mAcc.uniforms.uW.value = w; this.pass(this.mAcc, this.targets.acc); }
  // from the raw picture (or the average) to the screen
  finish({ dof = true, still = false, time = 0, taps = 36, target = null } = {}) {
    const T = this.targets, L = this.lens;
    let src = T.main.texture;
    if (still) { this.mAvg.uniforms.tC.value = T.acc.texture; this.pass(this.mAvg, T.avg); src = T.avg.texture; dof = false; }
    const d = this.mDown.uniforms; d.tC.value = src; d.tD.value = T.main.depthTexture; d.uT.value.set(1 / this.w, 1 / this.h);
    d.uL.value.set(L.focus, L.aperture * this.h * .5, L.near, L.far); d.uMax.value = Math.max(4, this.h * .017);
    this.pass(this.mDown, T.half);
    const useDof = dof && L.aperture > 0;
    if (useDof) { const b = this.mBokeh.uniforms; b.tC.value = T.half.texture; b.uT.value.set(1 / T.half.width, 1 / T.half.height); b.uMax.value = d.uMax.value; b.uN.value = taps; this.pass(this.mBokeh, T.dof); }
    let s = useDof ? T.dof : T.half;
    T.b.forEach((t, i) => { const u = this.mBDown.uniforms; u.tC.value = s.texture; u.uT.value.set(1 / s.width, 1 / s.height); u.uFirst.value = i === 0 ? 1 : 0; this.pass(this.mBDown, t); s = t; });
    for (let i = T.b.length - 2; i >= 0; i--) { const u = this.mBUp.uniforms; u.tC.value = s.texture; u.tB.value = T.b[i].texture; u.uT.value.set(1 / s.width, 1 / s.height); this.pass(this.mBUp, T.u[i]); s = T.u[i]; }
    const o = this.mOut.uniforms; o.tC.value = src; o.tDof.value = T.dof.texture; o.tB.value = s.texture; o.uDof.value = useDof ? 1 : 0; o.uTime.value = time; o.uT.value.set(1 / this.w, 1 / this.h);
    this.pass(this.mOut, target);
  }
  free() { const T = this.targets; for (const t of Object.values(T)) { if (Array.isArray(t)) t.forEach(x => x.dispose()); else { t.depthTexture && t.depthTexture.dispose(); t.dispose(); } } this.targets = {}; }
  dispose() { this.free(); for (const m of [this.mDown, this.mBokeh, this.mBDown, this.mBUp, this.mOut, this.mAcc, this.mAvg]) m.dispose(); this.quad.geometry.dispose(); }
}
