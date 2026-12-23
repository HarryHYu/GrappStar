// The sky and the studio: both are formulas, drawn once into a cube that lights everything, and once more as the backdrop.
import { Scene, Mesh, SphereGeometry, ShaderMaterial, GLSL3, BackSide, PMREMGenerator, Vector3 } from '../vendor/three.min.js';
import { NOISE } from './glsl.js';

export const SKY = /* glsl */`
uniform vec3 uSunDir; uniform float uStudio;
float ridge(float a, float f, float s){ return vn2(vec2(a*f, s))*.6+vn2(vec2(a*f*2.7, s+3.))*.28+vn2(vec2(a*f*7.3, s+9.))*.12; }
vec3 skyAir(vec3 d){
  float up = max(d.y, 0.), s = max(dot(d, uSunDir), 0.); vec2 dh = normalize(d.xz+1e-5), sh = normalize(uSunDir.xz);
  float az = dot(dh, sh)*.5+.5;
  vec3 zen = vec3(.085,.17,.36), mid = vec3(.30,.38,.50), hor = mix(vec3(.46,.44,.50), vec3(1.30,.70,.33), pow(az, 2.2));
  vec3 c = mix(mid, zen, smoothstep(.10, .75, up)); c = mix(c, hor, exp(-up*7.5));
  c += vec3(1.25,.62,.24)*(.42*pow(s, 7.)) + vec3(2.2,1.35,.7)*(.55*pow(s, 60.));
  vec2 q = d.xz/(up+.16); float cl = fbm2(q*vec2(.55,1.5)+vec2(3.,1.)), wisp = smoothstep(.46, .82, cl)*smoothstep(.015, .20, up);
  vec3 gold = mix(vec3(.70,.62,.64), vec3(2.5,1.45,.75), pow(az,1.4)*(.5+.5*pow(s,2.)));
  c = mix(c, gold*(.75+.5*cl), wisp*.55);
  vec2 k = d.xz/(up+.09)*vec2(.62,.85)+vec2(1.3,4.1); float n1 = fbm2(k), n2 = fbm2(k+sh*.16+vec2(0.,.05)), den = smoothstep(.50, .66, n1)*smoothstep(.02,.10,up)*(1.-smoothstep(.42,.75,up));      // a bank of clouds, bright on the side of the sun
  float lit = clamp((n1-n2)*5.+.42, 0., 1.); vec3 cc = mix(vec3(.36,.35,.43), gold*1.25, lit*lit*(.45+.55*az)); c = mix(c, cc, den*.80);
  return c;
}
vec3 skyField(vec3 d){
  vec3 c = skyAir(d); float a = atan(d.z, d.x), y = d.y; vec2 dh = normalize(d.xz+1e-5); float az = dot(dh, normalize(uSunDir.xz))*.5+.5;
  vec3 hz = skyAir(normalize(vec3(d.x, .02, d.z)));
  vec2 k = vec2(cos(a), sin(a));                                               // ridges without a seam
  float r1 = .020+.040*vn2(k*2.3+4.)+.014*vn2(k*7.+1.), r2 = .010+.022*vn2(k*4.1+9.)+.010*vn2(k*15.);
  float tr = .010+.034*pow(vn2(k*9.+2.), 1.4)+.016*vn2(k*46.)+.007*vn2(k*140.);
  c = mix(c, mix(hz, vec3(.17,.20,.29), .42), smoothstep(-.0012,.0012, r1-y));
  c = mix(c, mix(hz, vec3(.09,.11,.12), .62), smoothstep(-.0012,.0012, r2-y));
  c = mix(c, mix(hz, vec3(.020,.030,.017), .88), smoothstep(-.0020,.0020, tr-y));
  vec3 gr = mix(vec3(.105,.122,.045), vec3(.34,.29,.10), pow(az,3.)*.7);
  c = mix(c, mix(gr*.9, hz*.55, exp(y*22.)*.45), smoothstep(.0015, -.002, y));
  return c;
}
float box_(vec3 d, vec3 c, vec3 ux, vec3 uy, vec2 s, float soft){ float t = dot(c, c)/max(dot(d, c), 1e-4); vec3 p = d*t-c; vec2 q = abs(vec2(dot(p,ux), dot(p,uy)))-s; float e = max(q.x,q.y); return dot(d,c) > 0. ? smoothstep(soft, -soft, e) : 0.; }
vec3 skyStudio(vec3 d){
  vec3 c = mix(vec3(.010,.011,.014), vec3(.030,.034,.042), smoothstep(-.2, 1., d.y));
  c += vec3(1.,.97,.92)*7.0*box_(d, vec3(-.55,1.3,.65), normalize(vec3(.8,.5,.0)), normalize(vec3(0.,.4,-1.)), vec2(.75,.42), .10);
  c += vec3(.75,.88,1.)*5.2*box_(d, vec3(1.5,.55,-.55), normalize(vec3(.3,0.,1.)), vec3(0,1,0), vec2(.22,1.0), .06);
  c += vec3(1.,.70,.44)*3.4*box_(d, vec3(-1.4,.35,-1.), normalize(vec3(1.,0.,-1.4)), vec3(0,1,0), vec2(.12,.85), .05);
  c += vec3(.96,.97,1.)*2.4*box_(d, vec3(.2,.36,1.6), vec3(1,0,0), vec3(0,1,0), vec2(1.2,.13), .08);
  c += vec3(.8,.9,1.)*1.5*box_(d, vec3(-1.6,.1,.5), normalize(vec3(.3,0.,1.)), vec3(0,1,0), vec2(.5,.5), .5);
  return c;
}
vec3 skyAt(vec3 d){ return uStudio > .5 ? skyStudio(d) : skyField(d); }
`;

const V = `out vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix*mat4(mat3(viewMatrix))*vec4(position, 1.); gl_Position = p.xyww; }`;
const F = (disc) => `precision highp float; in vec3 vD; out vec4 o; ${NOISE}${SKY}
void main(){ vec3 d = normalize(vD); vec3 c = skyAt(d);
${disc ? 'if (uStudio < .5) { float s = dot(d, uSunDir); float q = 1.-s; c += vec3(1.,.74,.48)*(15.*exp(-q*15000.)+.95*exp(-q*1300.)+.30*exp(-q*130.)); } else c = mix(vec3(.020,.022,.026), vec3(.05,.055,.064), smoothstep(-.1,.5,d.y+.12*(d.x*uSunDir.x)))*.55;' : ''}
o = vec4(c, 1.); }`;

const BAKED = new Vector3(.60, .40, -.72).normalize();
export class Sky {
  constructor(renderer, shared) {
    this.r = renderer; this.shared = shared;
    const g = new SphereGeometry(10, 48, 32), mk = disc => new ShaderMaterial({ glslVersion: GLSL3, vertexShader: V, fragmentShader: F(disc), uniforms: { uSunDir: shared.uSunDir, uStudio: { value: 0 } }, side: BackSide, depthWrite: false, depthTest: disc });
    this.dome = new Mesh(g, mk(true)); this.dome.frustumCulled = false; this.dome.renderOrder = 50;
    this.src = new Scene(); this.srcMat = mk(false); this.src.add(new Mesh(g, this.srcMat));
    this.env = {};
  }
  bake(theme) {
    if (!this.env[theme]) {
      const p = new PMREMGenerator(this.r);
      this.srcMat.uniforms.uStudio.value = theme === 'studio' ? 1 : 0; this.at = Math.atan2(BAKED.z, BAKED.x); const now = this.shared.uSunDir.value.clone(); this.shared.uSunDir.value.copy(BAKED);
      this.env[theme] = p.fromScene(this.src, 0, .1, 100, { size: 256 });
      p.dispose(); this.shared.uSunDir.value.copy(now);
    }
    this.dome.material.uniforms.uStudio.value = theme === 'studio' ? 1 : 0;
    this.shared.uEnv.value = this.env[theme].texture;
    this.shared.uEnvLod.value = Math.log2(this.env[theme].width / 8);
  }
  // the sun of a shot: the baked light turns with it, so every shot has its own sky for the price of one
  turn(sun) { const a = this.dome.material.uniforms.uStudio.value ? 0 : this.at - Math.atan2(sun.z, sun.x); this.shared.uEnvTurn.value.set(Math.cos(a), Math.sin(a)); }
  dispose() { for (const e of Object.values(this.env)) e.dispose(); this.dome.geometry.dispose(); this.dome.material.dispose(); this.srcMat.dispose(); }
}
