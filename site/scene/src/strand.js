// The rope and the three springs: tubes that follow a line, bent on the graphics card.
import { ShaderMaterial, GLSL3, BufferGeometry, BufferAttribute, DataTexture, RGBAFormat, FloatType, NearestFilter, Mesh, DoubleSide, Vector2, Vector3 } from '../vendor/three.min.js';
import { NOISE, LIGHT, FOG } from './glsl.js';

function tube(rings, sides) {
  const p = new Float32Array(rings * (sides + 1) * 3), idx = [];
  for (let i = 0, k = 0; i < rings; i++) for (let j = 0; j <= sides; j++, k += 3) { p[k] = i; p[k + 1] = j / sides * Math.PI * 2; p[k + 2] = i / (rings - 1); }
  for (let i = 0; i < rings - 1; i++) for (let j = 0; j < sides; j++) { const a = i * (sides + 1) + j, b = a + sides + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new BufferGeometry();
  g.setAttribute('position', new BufferAttribute(p, 3)); g.setIndex(idx);
  return g;
}

export const ROPE_N = 220;
const ROPE_V = `precision highp float; precision highp sampler2D; uniform sampler2D uPts; uniform float uR, uPx;
vec4 at(float i){ return texelFetch(uPts, ivec2(int(clamp(i, 0., ${ROPE_N - 1}.)), 0), 0); }
`;
const ROPE_MAIN = `
  vec4 c = at(position.x); vec3 t = normalize(at(position.x+1.).xyz-at(position.x-1.).xyz+vec3(1e-6,0.,0.));
  vec3 a = normalize(cross(t, abs(t.y) > .9 ? vec3(1.,0.,0.) : vec3(0.,1.,0.))), b = cross(t, a);
  vec3 n = a*cos(position.y)+b*sin(position.y); float dist = length(c.xyz-cameraPosition), r = max(uR, uPx*dist);
  vec3 w = c.xyz+n*r;`;
export class Rope {
  constructor(shared) {
    this.pts = new Float32Array(ROPE_N * 4);
    this.tex = new DataTexture(this.pts, ROPE_N, 1, RGBAFormat, FloatType);
    this.tex.minFilter = this.tex.magFilter = NearestFilter;
    const own = { uPts: { value: this.tex }, uR: { value: .00085 }, uPx: { value: .0004 }, uCol: { value: new Vector3(.88, .455, .012) } };
    this.own = own;
    const mat = new ShaderMaterial({ glslVersion: GLSL3, uniforms: { ...shared, ...own },
      vertexShader: ROPE_V + `out vec3 vW, vN, vT; out vec2 vS; out float vR; void main(){ ${ROPE_MAIN} vW = w; vN = n; vT = t; vS = vec2(c.w, position.y); vR = r; gl_Position = projectionMatrix*viewMatrix*vec4(w, 1.); }`,
      fragmentShader: `precision highp float; precision highp sampler2D; in vec3 vW, vN, vT; in vec2 vS; in float vR; layout(location=0) out vec4 o; uniform vec3 uCol; uniform float uDust; uniform vec3 uDustCol; uniform vec4 uClip;
${NOISE}${LIGHT}${FOG}
void main(){ if (dot(vW, uClip.xyz) > uClip.w) discard;
  vec3 v = normalize(cameraPosition-vW), ng = normalize(vN), t = normalize(vT), b = cross(t, ng);
  float s = vS.x*1000./.95, a = vS.y*4./6.2831853; vec2 f = vec2(a+s, a-s), id = floor(f), g = fract(f)-.5; float fw = max(fwidth(f.x), 1e-4), k = 1.-smoothstep(.25, .9, fw);
  float over = step(.5, fract((id.x+id.y)*.5)); vec2 h = mix(g.xx*vec2(1.,1.), g.yy*vec2(1.,-1.), over);              // eight bundles over and under each other
  vec3 n = normalize(ng+k*(b*h.x*1.1+t*h.y*1.1)); float groove = 1.-.6*k*smoothstep(.30,.5,mix(abs(g.x), abs(g.y), over));
  float hair = vn2(vec2(s*9., a*22.)); vec3 alb = uCol*(.72+.42*hair)*groove; alb = mix(alb, uDustCol, uDust*.7*smoothstep(.35,.8,vn2(vec2(s*.05,a))+.2));
  float vis = sunVis(vW, ng); vec3 c = shade(vW, n, ng, v, alb, .52, 0., vec3(.045), .85, ng, vis, .25);
  o = vec4(haze(c, vW), 1.); }` });
    this.mesh = new Mesh(tube(ROPE_N, 8), mat);
    this.mesh.frustumCulled = false;
    this.mesh.userData.depth = new ShaderMaterial({ glslVersion: GLSL3, uniforms: own, vertexShader: ROPE_V + `void main(){ ${ROPE_MAIN} gl_Position = projectionMatrix*viewMatrix*vec4(c.xyz+n*uR*1.2, 1.); }`, fragmentShader: 'precision highp float; out vec4 o; void main(){ o = vec4(1.); }' });
  }
  // p: points in the world (Float32Array xyz), n of them; spreads the rings evenly along the line, more of them where it is short
  set(p, n) {
    let L = 0; const S = this.S || (this.S = new Float32Array(400)); S[0] = 0;
    for (let i = 1; i < n; i++) { L += Math.hypot(p[3 * i] - p[3 * i - 3], p[3 * i + 1] - p[3 * i - 2], p[3 * i + 2] - p[3 * i - 1]); S[i] = L; }
    let j = 0; const o = this.pts;
    for (let k = 0; k < ROPE_N; k++) {
      const u = k / (ROPE_N - 1), s = L * u;
      while (j < n - 2 && S[j + 1] < s) j++;
      const f = Math.min(1, Math.max(0, (s - S[j]) / Math.max(1e-7, S[j + 1] - S[j])));
      for (let c = 0; c < 3; c++) o[4 * k + c] = p[3 * j + c] + (p[3 * j + 3 + c] - p[3 * j + c]) * f;
      o[4 * k + 3] = s - L;                                               // counted from the dart: the braid runs out with it
    }
    this.tex.needsUpdate = true; this.length = L;
  }
}

const TURNS = 96, SEG = 8, HOOK = 16;
const SPRING_V = `precision highp float; uniform vec3 uA, uB, uUp; uniform float uTurns; uniform vec2 uShake;
vec3 wire(float i, vec3 X, vec3 Y, vec3 Z, float L){                       // mm from loop A towards loop B
  float n = uTurns*${SEG}., h = ${HOOK}., m = n+2.*h; float body = L-24.; const float R = 7.3, Q = 4.8;
  if (i < h || i > n+h) { float e = i < h ? i/h : (m-i)/h; float s = i < h ? 1. : -1.; float t = mix(2.75*3.14159, 1.02*3.14159, 0.)*0.;
    float a = (1.-e)*5.2; vec2 c = e < .72 ? vec2(cos(.75+e/.72*4.8), sin(.75+e/.72*4.8))*Q : mix(vec2(cos(5.55), sin(5.55))*Q, vec2(12., 0.), (e-.72)/.28);
    float r2 = e < .72 ? 0. : smoothstep(.72, 1., e)*R; vec3 o = X*(s > 0. ? c.x : L-c.x)+Y*(c.y+(e < .72 ? 0. : r2)); return o; }
  float k = i-h, a = k/${SEG}.*6.2831853; float w = uShake.x*sin(3.14159*k/n); return X*(12.+body*k/n+uShake.x*.8*sin(k/n*25.+uShake.y*1.7))+Y*(cos(a)*R+w*sin(uShake.y))+Z*(sin(a)*R+w*.6*cos(uShake.y*.83)); }          // uShake: how far (mm) and where in its swing, after the shot
`;
const SPRING_MAIN = `vec3 X = uB-uA; float L = length(X); X /= L; vec3 Y = normalize(cross(uUp, X)), Z = cross(X, Y);
  float i = position.x; vec3 c = wire(i, X, Y, Z, L), t = normalize(wire(i+.5, X, Y, Z, L)-wire(max(i-.5,0.), X, Y, Z, L)+X*1e-4);
  vec3 a = normalize(cross(t, abs(dot(t,X)) > .9 ? Z : X)), b = cross(t, a), n = a*cos(position.y)+b*sin(position.y); vec3 r = uA+c+n*.685;`;
export class Spring {
  constructor(shared, rootU) {
    if (!Spring.geo) Spring.geo = tube(TURNS * SEG + 2 * HOOK + 1, 4);
    const own = this.own = { uA: { value: new Vector3() }, uB: { value: new Vector3() }, uUp: { value: new Vector3(0, 0, 1) }, uTurns: { value: TURNS }, uRoot: rootU, uGlow: { value: 0 }, uAlive: { value: 1 }, uCutY: { value: -1e4 }, uShake: { value: new Vector2() } };
    const mat = new ShaderMaterial({ glslVersion: GLSL3, uniforms: { ...shared, ...own },
      vertexShader: SPRING_V + `uniform mat4 uRoot; out vec3 vW, vN, vT; out float vIn, vY; out vec2 vS; void main(){ ${SPRING_MAIN} vY = r.y; vec4 w = uRoot*vec4(r, 1.); vW = w.xyz; vN = normalize(mat3(uRoot)*n); vT = normalize(mat3(uRoot)*t);
        vec3 q = c-X*dot(c, X); vIn = dot(n, normalize(q+1e-4)); vS = vec2(position.x, position.y); gl_Position = projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `precision highp float; precision highp sampler2D; in vec3 vW, vN, vT; in float vIn, vY; in vec2 vS; layout(location=0) out vec4 o; uniform float uGlow, uAlive, uCutY; uniform vec4 uClip;
${NOISE}${LIGHT}${FOG}
void main(){ if (dot(vW, uClip.xyz) > uClip.w || vY < uCutY) discard; vec3 v = normalize(cameraPosition-vW), n = normalize(vN); float ao = mix(.30, 1., smoothstep(-1., .7, vIn));
  float l = vn2(vec2(vS.x*.15, vS.y*14.)); vec3 c = shade(vW, normalize(n+cross(n,normalize(vT))*(l-.5)*.12), n, v, vec3(.78,.78,.79)*(.86+.24*l), .21+.12*l, 1., vec3(.05), ao, n, sunVis(vW, n)*mix(.35,1.,ao), 0.)+keyLight(n, v, vec3(.74), .3, 1., vec3(.05), ao);
  float fr = pow(1.-clamp(dot(n, v), 0., 1.), 2.); o = vec4(haze(c*uAlive+uGlow*vec3(1.,.42,.08)*(.12+fr), vW), 1.); }` });
    this.mesh = new Mesh(Spring.geo, mat); this.mesh.frustumCulled = false;
    this.mesh.userData.depth = new ShaderMaterial({ glslVersion: GLSL3, uniforms: own, vertexShader: SPRING_V + `uniform mat4 uRoot; out float vY; void main(){ ${SPRING_MAIN} vY = r.y; r = uA+c*vec3(1.)-(c-X*dot(c,X))*.12+n*.25; gl_Position = projectionMatrix*viewMatrix*uRoot*vec4(r, 1.); }`, fragmentShader: 'precision highp float; in float vY; uniform float uCutY; out vec4 o; void main(){ if (vY < uCutY) discard; o = vec4(1.); }' });
  }
}

// a fine drawn line over the picture's things: strips of points in the world, always the same width on the screen
export class Mark {
  constructor(max = 96) {
    const g = new BufferGeometry(); this.pos = new BufferAttribute(new Float32Array(max * 12), 3); this.off = new BufferAttribute(new Float32Array(max * 12), 3); this.max = max;
    g.setAttribute('position', this.pos); g.setAttribute('to', this.off); const i = []; for (let k = 0; k < max; k++) i.push(4 * k, 4 * k + 1, 4 * k + 2, 4 * k + 2, 4 * k + 1, 4 * k + 3); g.setIndex(i);
    this.own = { uSize: { value: new Vector3(1, 1, 2) } };                   // half the width and height of the picture, half the width of the line in the same measure
    this.mesh = new Mesh(g, new ShaderMaterial({ glslVersion: GLSL3, uniforms: this.own, side: DoubleSide,
      vertexShader: `in vec3 to; uniform vec3 uSize; void main(){ vec4 a = projectionMatrix*viewMatrix*vec4(position, 1.), b = projectionMatrix*viewMatrix*vec4(position+to, 1.);
        vec2 d = normalize((b.xy/b.w-a.xy/a.w)*uSize.xy+1e-6), n = vec2(-d.y, d.x)*((gl_VertexID & 1) == 0 ? 1. : -1.), e = d*(gl_VertexID % 4 < 2 ? -.5 : .5); a.xy += (n+e)*uSize.z/uSize.xy*a.w; gl_Position = a; }`,
      fragmentShader: 'precision highp float; layout(location=0) out vec4 o; void main(){ o = vec4(.95, .88, .74, 1.); }' }));
    this.mesh.frustumCulled = false; this.mesh.visible = false;
  }
  set(strips) {
    let k = 0; const P = this.pos.array, T = this.off.array;
    for (const s of strips) for (let i = 0; i + 1 < s.length && k < this.max; i++, k++) for (let j = 0; j < 4; j++) {
      const a = s[i], b = s[i + 1], p = j < 2 ? a : b, o = 12 * k + 3 * j; P[o] = p.x; P[o + 1] = p.y; P[o + 2] = p.z; T[o] = b.x - a.x; T[o + 1] = b.y - a.y; T[o + 2] = b.z - a.z;
    }
    this.mesh.geometry.setDrawRange(0, 6 * k); this.pos.needsUpdate = this.off.needsUpdate = true; this.mesh.visible = k > 0;
  }
}
