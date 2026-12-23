// The rover under the launcher: a stand-in, plain and dark, with the side view of js/rover.js. Six wheels, a flat deck 142 mm above the ground.
import { Mesh, BufferGeometry, BufferAttribute, ShaderMaterial, GLSL3, Vector3, Vector4 } from '../vendor/three.min.js';
import { NOISE, LIGHT, FOG } from './glsl.js';

export const MID = -.068, TRACK = .208, WHEEL = .072, AXLES = [-.268, -.088, .092], DECK = .142;               // metres, from the foot of the main shaft; MID and TRACK across

function build() {
  const P = [], N = [], A = [];                                                   // place, normal, (kind: 0 paint 1 tyre 2 metal, 1 if it turns, x of its axle)
  const a = new Vector3(), b = new Vector3(), n = new Vector3();
  const tri = (p, q, r, k, w, ax, ns) => {
    a.set(q[0] - p[0], q[1] - p[1], q[2] - p[2]); b.set(r[0] - p[0], r[1] - p[1], r[2] - p[2]); n.crossVectors(a, b).normalize();
    [p, q, r].forEach((v, i) => { P.push(...v); N.push(...(ns ? ns[i] : [n.x, n.y, n.z])); A.push(k, w, ax); });
  };
  const quad = (p, q, r, s, k, w = 0, ax = 0, ns) => { tri(p, q, r, k, w, ax, ns && [ns[0], ns[1], ns[2]]); tri(p, r, s, k, w, ax, ns && [ns[0], ns[2], ns[3]]); };
  // an outline in x, y pushed from z0 to z1, all edges broken by c
  const slab = (o, z0, z1, c, k) => {
    const m = o.length, mx = o.reduce((s, p) => s + p[0], 0) / m, my = o.reduce((s, p) => s + p[1], 0) / m;
    const inn = o.map((p, i) => { const q = o[(i + m - 1) % m], r = o[(i + 1) % m]; const d1 = [p[0] - q[0], p[1] - q[1]], d2 = [r[0] - p[0], r[1] - p[1]], l1 = Math.hypot(...d1), l2 = Math.hypot(...d2);
      const n1 = [-d1[1] / l1, d1[0] / l1], n2 = [-d2[1] / l2, d2[0] / l2], s = (mx - p[0]) * n1[0] + (my - p[1]) * n1[1] > 0 ? 1 : -1, k2 = c / Math.max(.3, 1 + n1[0] * n2[0] + n1[1] * n2[1]); return [p[0] + s * (n1[0] + n2[0]) * k2, p[1] + s * (n1[1] + n2[1]) * k2]; });
    const ccw = o.reduce((s, p, i) => { const q = o[(i + 1) % m]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) > 0, F = (p, q, r, s) => ccw ? quad(p, q, r, s, k) : quad(s, r, q, p, k);
    for (let i = 0; i < m; i++) { const j = (i + 1) % m, p = o[i], q = o[j], p2 = inn[i], q2 = inn[j];
      F([p[0], p[1], z1 - c], [p[0], p[1], z0 + c], [q[0], q[1], z0 + c], [q[0], q[1], z1 - c]); F([p2[0], p2[1], z1], [p[0], p[1], z1 - c], [q[0], q[1], z1 - c], [q2[0], q2[1], z1]); F([p[0], p[1], z0 + c], [p2[0], p2[1], z0], [q2[0], q2[1], z0], [q[0], q[1], z0 + c]); }
    for (let i = 1; i < m - 1; i++) { const f = (z, up) => { const t = [[...inn[0], z], [...inn[i], z], [...inn[i + 1], z]]; if (ccw !== up) t.reverse(); tri(...t, k, 0, 0); }; f(z1, true); f(z0, false); }
  };
  const bar = (x0, y0, x1, y1, w, z0, z1, c, k) => { const l = Math.hypot(x1 - x0, y1 - y0), u = (x1 - x0) / l, v = (y1 - y0) / l, h = w / 2; slab([[x0 - v * h, y0 + u * h], [x0 + v * h, y0 - u * h], [x1 + v * h, y1 - u * h], [x1 - v * h, y1 + u * h]], z0, z1, c, k); };
  // a shape turned round the axle: outline in radius, z
  const turn = (o, x, y, z, seg, k, w) => { for (let i = 0; i < seg; i++) { const t0 = i / seg * 6.283185, t1 = (i + 1) / seg * 6.283185; for (let j = 0; j + 1 < o.length; j++) {
    const [r0, z0, n0] = o[j], [r1, z1, n1] = o[j + 1], q = (r, t, zz) => [x + r * Math.cos(t), y + r * Math.sin(t), z + zz], m = (nn, t) => [nn[0] * Math.cos(t), nn[0] * Math.sin(t), nn[1]]; const d = [z1 - z0, r0 - r1], l = Math.hypot(...d) || 1, f = [d[0] / l, d[1] / l], a0 = n0 || f, a1 = n1 || f;
    quad(q(r0, t0, z0), q(r0, t1, z0), q(r1, t1, z1), q(r1, t0, z1), k, w, x, [m(a0, t0), m(a0, t1), m(a1, t1), m(a1, t0)]); } } };

  // the body: a flat box with a sloping nose, a deck plate on it
  slab([[-.352, .092], [.176, .092], [.196, .104], [.196, .118], [.166, .134], [-.334, .134], [-.352, .124]], -.128, .128, .004, 0);
  slab([[-.344, .134], [.158, .134], [.158, DECK], [-.344, DECK]], -.158, .158, .002, 0);
  for (const s of [-1, 1]) {
    const z = (p, q) => s > 0 ? [p, q] : [-q, -p];
    bar(-.268, .110, -.088, .086, .016, ...z(.146, .160), .003, 2); bar(-.088, .086, .092, .110, .016, ...z(.146, .160), .003, 2);            // the arms that carry the wheels
    for (const x of AXLES) {
      bar(x, .116, x, .060, .020, ...z(.146, .160), .003, 2);
      const c = s * TRACK, y = WHEEL;
      turn([[.010, -.062], [.010, -.018]].map(p => s > 0 ? p : [p[0], -p[1]]).sort((p, q) => p[1] - q[1]), x, y, c, 14, 2, 1);
      const w = .026, S = [[.050, -w], [.060, -w], [.0655, -w + .003], [.068, -w + .008], [.068, w - .008], [.0655, w - .003], [.060, w], [.050, w], [.048, w - .004], [.046, .004], [.046, -.004], [.048, -w + .004], [.050, -w]];
      turn(S, x, y, c, 40, 1, 1);
      turn([[.0001, -.017], [.013, -.017], [.016, -.013], [.016, .013], [.013, .017], [.0001, .017]], x, y, c, 18, 2, 1);
      for (let i = 0; i < 6; i++) { const t = i / 6 * 6.283185, u = Math.cos(t), v = Math.sin(t), q = (r, h, zz) => [x + u * r - v * h, y + v * r + u * h, c + zz], h = .0048, g = .007; const C = [q(.012, -h, -g), q(.049, -h, -g), q(.049, h, -g), q(.012, h, -g), q(.012, -h, g), q(.049, -h, g), q(.049, h, g), q(.012, h, g)];
        quad(C[4], C[5], C[6], C[7], 2, 1, x); quad(C[3], C[2], C[1], C[0], 2, 1, x); quad(C[0], C[1], C[5], C[4], 2, 1, x); quad(C[2], C[3], C[7], C[6], 2, 1, x); }
      for (let i = 0; i < 20; i++) { const t = (i + .5) / 20 * 6.283185, u = Math.cos(t), v = Math.sin(t), q = (r, h, zz) => [x + u * r - v * h, y + v * r + u * h, c + zz], h = .0030, r0 = .066, r1 = WHEEL, e = w - .002;      // the ribs that should bite
        const C = [q(r0, -h, -e), q(r0, h, -e), q(r1, h * .6, -e + .002), q(r1, -h * .6, -e + .002), q(r0, -h, e), q(r0, h, e), q(r1, h * .6, e - .002), q(r1, -h * .6, e - .002)];
        quad(C[3], C[2], C[6], C[7], 1, 1, x); quad(C[0], C[3], C[7], C[4], 1, 1, x); quad(C[2], C[1], C[5], C[6], 1, 1, x); quad(C[4], C[7], C[6], C[5], 1, 1, x); quad(C[1], C[2], C[3], C[0], 1, 1, x); }
    }
  }
  const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array(P), 3)); g.setAttribute('normal', new BufferAttribute(new Float32Array(N), 3)); g.setAttribute('aK', new BufferAttribute(new Float32Array(A), 3));
  return g;
}

const PUT = `in vec3 aK; uniform vec4 uAt; void main(){ vec3 p = position; vec3 n = normal; if (aK.y > .5) { float c = cos(uAt.z), s = sin(uAt.z); vec2 q = p.xy-vec2(aK.z, ${WHEEL}); p.xy = vec2(aK.z, ${WHEEL})+vec2(c*q.x+s*q.y, c*q.y-s*q.x); n.xy = vec2(c*n.x+s*n.y, c*n.y-s*n.x); }
  vec3 w = p+vec3(uAt.x, uAt.y, ${MID}); `;
export class Rover {
  constructor(shared) {
    const own = this.own = { uAt: { value: new Vector4() }, uSoil: { value: .5 } };                                // x, height, turn of the wheels, spare
    const mat = new ShaderMaterial({ glslVersion: GLSL3, uniforms: { ...shared, ...own },
      vertexShader: `precision highp float; out vec3 vW, vN, vP; out float vK; ${PUT} vW = w; vN = n; vP = position; vK = aK.x; gl_Position = projectionMatrix*viewMatrix*vec4(w, 1.); }`,
      fragmentShader: `precision highp float; precision highp sampler2D; in vec3 vW, vN, vP; in float vK; layout(location=0) out vec4 o; uniform vec4 uAt; uniform float uSoil; uniform vec3 uDustCol;
${NOISE}${LIGHT}${FOG}
void main(){ vec3 v = normalize(cameraPosition-vW), ng = normalize(vN), n = ng; int k = int(vK+.5); float g = fbm3(vP*38.), px = length(fwidth(vP))*1000.;
  vec3 alb = k == 0 ? vec3(.026,.028,.032) : k == 1 ? vec3(.0135,.0130,.0125) : vec3(.060,.062,.066); float rough = k == 0 ? .42 : k == 1 ? .78 : .46;
  n = normalize(n+(vec3(vn3(vP*1400.), vn3(vP*1400.+9.), vn3(vP*1400.+19.))-.5)*(k == 1 ? .30 : .12)*(1.-smoothstep(.3, 1.2, px)));
  float high = vW.y-uAt.y, low = smoothstep(k == 1 ? .15 : .13, .03, high), so = clamp(low*.75+(g-.5)*1.5, 0., 1.)*uSoil; if (k == 1) so = max(so, uSoil*.55*smoothstep(.42,.62,g)); so *= .55+.45*smoothstep(-.3,.7,ng.y+g-.4);
  alb = mix(alb, uDustCol*(.5+.7*vn3(vP*300.)), so*.8); rough = mix(rough, .92, so);
  float under = k == 0 ? mix(.25, 1., smoothstep(-.9, .1, ng.y)) : 1., ao = under*mix(.35, 1., smoothstep(-.01, .05, high))*(k == 0 ? 1. : mix(.45, 1., smoothstep(.155, .19, abs(vW.z-(${MID})))));
  vec3 c = shade(vW, n, ng, v, alb, rough, 0., vec3(k == 1 ? .03 : .045), ao, ng, sunVis(vW, ng), .0)+keyLight(n, v, alb, rough, 0., vec3(.04), ao)*.6;
  o = vec4(haze(c, vW), 1.); }` });
    this.mesh = new Mesh(build(), mat); this.mesh.frustumCulled = false;
    this.mesh.userData.depth = new ShaderMaterial({ glslVersion: GLSL3, uniforms: own, vertexShader: PUT + 'gl_Position = projectionMatrix*viewMatrix*vec4(w, 1.); }', fragmentShader: 'precision highp float; out vec4 o; void main(){ o = vec4(1.); }' });
  }
  set(x, y, turn, soil) { this.own.uAt.value.set(x, y, turn, 0); this.own.uSoil.value = soil; }
}
