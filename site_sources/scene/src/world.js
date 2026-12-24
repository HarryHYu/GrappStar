// The field: loam with grass at both sides, pebbles, a cut through the soil for the drills, flying crumbs and dust.
// Every texture is a formula, worked out once on the graphics card.
import { Group, Mesh, BufferGeometry, BufferAttribute, InstancedBufferGeometry, InstancedBufferAttribute, ShaderMaterial, RawShaderMaterial, GLSL3, DoubleSide, FrontSide, Vector2, Vector3, Vector4, Sphere,
  WebGLRenderTarget, HalfFloatType, UnsignedByteType, RGBAFormat, LinearFilter, LinearMipmapLinearFilter, RepeatWrapping, Scene, OrthographicCamera, PlaneGeometry, IcosahedronGeometry } from '../vendor/three.min.js';
import { NOISE, LIGHT, FOG } from './glsl.js';
const U = value => ({ value });
const TILE = .64;                                                          // the soil pattern repeats after this many metres

const SOIL = /* glsl */`
${NOISE}
float pn(vec2 p, float per){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); 
  return mix(mix(h12(mod(i,per)+per*3.), h12(mod(i+vec2(1,0),per)+per*3.), f.x), mix(h12(mod(i+vec2(0,1),per)+per*3.), h12(mod(i+vec2(1,1),per)+per*3.), f.x), f.y); }
// crumbs with flat broken faces, spread at random; x height, y a number of the crumb's own
vec2 crumbs(vec2 uv, float n, float cover, float seed){
  vec2 p = uv*n, c0 = floor(p); vec2 best = vec2(0.);
  for (int y=-1;y<=1;y++) for (int x=-1;x<=1;x++) {
    vec2 c = c0+vec2(x,y), k = mod(c, n)+seed; vec2 j = h22(k); float id = h12(k+7.7); if (id > cover) continue;
    vec2 d = p-c-.15-.7*j; float r = mix(.30, .82, h12(k+3.1)*h12(k+4.7)), q = 0., tilt = 0.; vec2 s = (h22(k+9.)-.5)*.9;
    for (int i=0;i<6;i++){ float a = (float(i)+h12(k+float(i)*1.7))*1.0472; q = max(q, dot(d, vec2(cos(a), sin(a)))/(r*mix(.62,1.,h12(k+float(i)*2.9)))); }
    if (q < 1.) { float h = min(pow(1.-q*q, .62), .80+.25*h12(k+5.)+dot(d,s)/r*.4); h = max(h,0.)*r; if (h > best.x) best = vec2(h, id/cover); } }
  return best;
}`;
const RAW_V = 'precision highp float; in vec3 position; out vec2 vU; void main(){ vU = position.xy*.5+.5; gl_Position = vec4(position.xy, 0., 1.); }';

function soilTextures(renderer, size) {
  const sc = new Scene(), cam = new OrthographicCamera(-1, 1, 1, -1, 0, 1), q = new Mesh(new PlaneGeometry(2, 2)); q.frustumCulled = false; sc.add(q);
  const rt = o => { const t = new WebGLRenderTarget(size, size, { format: RGBAFormat, depthBuffer: false, wrapS: RepeatWrapping, wrapT: RepeatWrapping, magFilter: LinearFilter, minFilter: LinearMipmapLinearFilter, generateMipmaps: true, anisotropy: 8, ...o }); return t; };
  const run = (fs, uniforms, t) => { q.material = new RawShaderMaterial({ glslVersion: GLSL3, vertexShader: RAW_V, fragmentShader: 'precision highp float; in vec2 vU; layout(location=0) out vec4 o;' + SOIL + fs, uniforms, depthTest: false }); renderer.setRenderTarget(t); renderer.render(sc, cam); q.material.dispose(); return t; };
  const h = run(`void main(){ vec2 u = vU; float big = pn(u*4.,4.)*.5+pn(u*9.,9.)*.3+pn(u*21.,21.)*.2; u += (vec2(pn(vU*32.,32.), pn(vU*32.+11.,32.))-.5)*.010;
    vec2 a = crumbs(u, 13., .22, 0.), b = crumbs(u, 29., .48, 40.), c = crumbs(u, 67., .78, 90.), d = crumbs(u, 139., .8, 200.), e = crumbs(u, 307., .8, 500.);
    float hh = big*.30, id = .5; float A = a.x*.50, B = b.x*.40, C = c.x*.24, D = d.x*.115, E = e.x*.050;
    if (A > .02) id = a.y; hh += A; if (B > A*.4+.01) { id = b.y; } hh += B*(1.-.7*step(.02,A)); if (C > .012) id = mix(id, c.y, .8); hh += C*(1.-.45*step(.02,A)); if (D > .01) id = mix(id, d.y, .6); hh += D; hh += E;
    hh += (pn(vU*500.,500.)-.5)*.014; o = vec4(hh, id, E*20., 1.); }`, {}, rt({ type: HalfFloatType }));
  const n = run(`uniform sampler2D tH; uniform float uN; float H(vec2 u){ return textureLod(tH, u, 0.).r; }
    void main(){ float e = 1./uN; float k = uN*${(0.021 / TILE).toFixed(5)}; vec2 g = vec2(H(vU-vec2(e,0.))-H(vU+vec2(e,0.)), H(vU-vec2(0.,e))-H(vU+vec2(0.,e)))*.5*k; float h0 = H(vU), occ = 0.;
    for (int i=0;i<12;i++){ float a = (float(i)+h12(gl_FragCoord.xy)*.9)*.5236, m = 0.; for (int j=1;j<=6;j++){ float r = pow(1.75, float(j))*1.1*e*uN/1024.; m = max(m, (H(vU+vec2(cos(a),sin(a))*r)-h0)*${(0.030 / TILE).toFixed(5)}/r); } occ += 1.-m/sqrt(1.+m*m); }
    vec2 nn = g/sqrt(1.+dot(g,g)); o = vec4(nn*.5+.5, occ/12., clamp(h0*.9, 0., 1.)); }`, { tH: U(h.texture), uN: U(size) }, rt({ type: UnsignedByteType }));
  renderer.setRenderTarget(null); q.geometry.dispose();
  return { h, n };
}

// where the ground is trodden and bare, how high it lies: the same for grid, crumbs, grass and cut
const FIELD = /* glsl */`
#define LEVEL .44
uniform sampler2D uH, uNA; uniform vec4 uMound[2]; uniform vec4 uScuff, uBed; uniform float uBedW; uniform vec4 uCut; uniform float uCutOn; uniform vec4 uRov; uniform float uHill, uLines; uniform vec4 uPlot; uniform float uDug;
float plot(vec2 p){ vec2 q = (p-uPlot.xy)/uPlot.zw; q *= q; float d = sqrt(sqrt(dot(q, q)))+.035*sin(p.x*7.+p.y*3.)*sin(p.y*5.); return 1.-smoothstep(.86, 1., d); }                       // the garden bed round the place where the dart drills: freshly dug and bare (uDug 1) or settled, with grass at its side (0)
float lane(vec2 p){ float w = .42+.10*sin(p.x*1.7+.6)+.07*sin(p.x*4.3+p.y*2.)+.05*sin(p.x*9.1); float d = abs(p.y+.11)-w; d = max(d, max(-p.x-1.0, p.x-8.2)); return mix(d, min(d, -.25), plot(p)*uDug); }     // below 0: bare soil
float swell(vec2 p){ float d = clamp(lane(p)*1.6, 0., 1.); return .0022*(sin(p.x*7.+p.y*3.)+sin(p.y*11.-p.x*2.3))*(1.-d)*0. + d*(.018*sin(p.x*1.9+1.)*sin(p.y*2.3)+.03*d) + .10*sin(p.x*.23)*sin(p.y*.31+1.)*smoothstep(2., 9., abs(p.y)) - uHill*(.55*smoothstep(1.1, 3.2, abs(p.y+.07)-.05*sin(p.x*1.3))+.10*max(abs(p.y)-3., 0.)); }                                                        // uHill: the bank of the pull shot, it falls away at both sides
float mound(vec2 p){ float m = 0.; for (int i=0;i<2;i++){ vec4 q = uMound[i]; float r = length((p-q.xy)*vec2(1.,1.15))/max(q.z, 1e-4); m += q.w*exp(-r*r*1.6)*(1.-.55*exp(-r*r*14.)); }
  if (uBedW > 0.) { vec2 a = uBed.zw-uBed.xy, d = p-uBed.xy; float e = length(d-a*clamp(dot(d,a)/dot(a,a), 0., 1.)); m += uBedW*(.0010+.0050*smoothstep(.005,.017,e))*(1.-smoothstep(.017,.044,e)); }          // the dart has settled a little: soil lies against its belly
  return m; }
// what the rover's wheels do to the ground. uRov: how far it has come (m), on, how deep it has dug itself in. Three wheels on each side; each cuts its own round hole and, when it rolls, a rut
float track(vec2 p, out float e){ e = abs(abs(p.y+.068)-.208); float a = max(-.268-p.x, p.x-.092-uRov.x), b = 1.; if (uRov.x < .17) { a = 1.; for (int i=0;i<3;i++) { float x = -.268+.18*float(i); a = min(a, max(x-p.x, p.x-x-uRov.x)); } } a = max(a, 0.); return a < .0719 ? .072-sqrt(.005184-a*a) : 1.; }
float dig(vec2 p){ if (uRov.y < .5 || p.x < -.80 || p.x > uRov.x+.50 || abs(p.y+.068) > .36) return 0.; float e, w = track(p, e);
  float loose = smoothstep(-.56,-.38,p.x)*smoothstep(.34,.20,p.x)*uRov.z, b = clamp(textureLod(uH, p*1.1, 2.).r*2.2-.45, 0., 1.);
  float h = loose*(.012*smoothstep(.13,.05,e)+.030*smoothstep(.062,.034,e)*(.55+.9*b))+(w < 1. ? .0075*(1.-smoothstep(.0,.06,w))*smoothstep(.060,.034,e)*(.5+.9*b) : 0.);        // soil thrown up beside the wheels
  h += loose*.030*smoothstep(-.34,-.40,p.x)*smoothstep(-.60,-.43,p.x)*smoothstep(.075,.02,e)*(.6+.8*b);                                                              // and a heap behind them
  return mix(h, min(h, w-.0015), smoothstep(.0335,.0265,e)); }
float fresh(vec2 p){ if (uRov.y < .5 || abs(p.y+.068) > .36 || p.x < -.8 || p.x > uRov.x+.5) return 0.; float e, w = track(p, e); return clamp(smoothstep(-.60,-.42,p.x)*smoothstep(.34,.20,p.x)*uRov.z*smoothstep(.10,.04,e)+(w < 1. ? smoothstep(.05,.02,e)*(1.-smoothstep(.0,.06,w)) : 0.), 0., 1.); }
float wheels(vec2 p){ if (uRov.y < .5) return 1.; vec2 q = vec2(p.x-uRov.x, abs(p.y+.068)-.208); q.x -= clamp(floor((q.x+.268)/.18+.5), 0., 2.)*.18-.268; return mix(.30, 1., smoothstep(.55, 1.5, length(q/vec2(.046, .034)))); }        // no sky under a wheel
float scuff(vec2 p){ float u = clamp((p.x-uScuff.x)/max(uScuff.y-uScuff.x, 1e-4), 0., 1.); float d = length(vec2(p.x-mix(uScuff.x, uScuff.y, u), (p.y-uScuff.z-.004*sin(p.x*40.)))); return uScuff.w*smoothstep(.022, .006, d); }
float bedded(vec2 p){ if (uBedW <= 0.) return 0.; vec2 a = uBed.zw-uBed.xy, d = p-uBed.xy; return uBedW*(1.-smoothstep(.010,.024,length(d-a*clamp(dot(d,a)/dot(a,a), 0., 1.)))); }
float relief(vec2 p){ return swell(p)+mound(p)+dig(p); }
float crumb(vec2 p, float lod){ return textureLod(uH, p/${TILE}, lod).r; }
float ground(vec2 p, float lod){ float s = scuff(p); return swell(p)+(crumb(p, lod)-LEVEL)*.0125*(1.+plot(p)*mix(-.35, .55, uDug))*(1.-.6*s)*(1.-.8*bedded(p))-.0012*s+mound(p)+dig(p); }
`;

const N = 64;                                                              // cells along one side of a ring (a multiple of 8, or the rings do not close)
const CHUNK = 1;                                                           // grass and stones come in strips of 1 m, so that only those in view are drawn

// the same height as in FIELD, without crumbs, for the camera
export function fieldHeight(x, z) {
  const S = Math.sin, w = .42 + .10 * S(x * 1.7 + .6) + .07 * S(x * 4.3 + z * 2) + .05 * S(x * 9.1), lane = Math.max(Math.abs(z + .11) - w, Math.max(-x - 1, x - 8.2)), d = Math.min(1, Math.max(0, lane * 1.6));
  let e = Math.min(1, Math.max(0, (Math.abs(z) - 2) / 7)); e = e * e * (3 - 2 * e); return d * (.018 * S(x * 1.9 + 1) * S(z * 2.3) + .03 * d) + .10 * S(x * .23) * S(z * .31 + 1) * e;
}

let RX = 5, RZ = 0;                                                       // where the dart comes to rest
export class World {
  constructor(stage, data, rest) {
    RX = rest.x; RZ = rest.z;
    this.stage = stage; const S = this.shared = stage.shared;
    this.group = new Group();
    this.soil = soilTextures(stage.renderer, stage.phone || stage.opts.smallSoil ? 1024 : 2048);
    const F = this.f = { uH: U(this.soil.h.texture), uNA: U(this.soil.n.texture), uMound: U([new Vector4(0, 0, .03, 0), new Vector4(0, 0, .03, 0)]), uScuff: U(new Vector4(0, 0, 0, 0)), uCut: U(new Vector4(0, 0, 0, 0)), uCutOn: U(0), uBed: U(new Vector4(5.985, 0, 6.125, -.0075)), uBedW: U(0), uRov: U(new Vector4()), uHill: U(0), uLines: U(0), uPlot: U(new Vector4(RX + .05, RZ - .10, 1.35, 1.10)), uDug: U(1) };
    this.ground(); this.stakes(); this.section(); this.stones(); this.clods(); this.grass(); this.chips(); this.dust();
    this.density = 1;
  }

  ground() {
    const n = N + 1, p = new Float32Array(n * n * 3), idx = [];
    for (let i = 0, k = 0; i < n; i++) for (let j = 0; j < n; j++, k += 3) { p[k] = j - N / 2; p[k + 1] = 0; p[k + 2] = i - N / 2; }
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) { const a = i * n + j, b = a + 1, c = a + n, d = c + 1; if ((i + j) & 1) idx.push(a, c, b, b, c, d); else idx.push(a, c, d, a, d, b); }
    const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(p, 3)); g.setIndex(idx);
    this.rings = [];
    let step = .008;
    for (let l = 0; l < 5; l++, step *= 4) {
      const own = { uC: U(new Vector3(0, 0, step)), uIn: U(new Vector4(9e9, 9e9, 9e9, 9e9)), uLod: U(Math.max(0, Math.log2(step / (TILE / 1024)) - 1.2)) };
      const m = new Mesh(g, new ShaderMaterial({ glslVersion: GLSL3, uniforms: { ...this.shared, ...this.f, ...own },
        vertexShader: `precision highp float; precision highp sampler2D; uniform vec3 uC; uniform float uLod; out vec3 vW; ${FIELD}
void main(){ vec2 q = position.xz; float e = max(abs(q.x), abs(q.y))/${N / 2}.; vec2 w = uC.xy+q*uC.z; float c4 = uC.z*4., k = smoothstep(.80, .97, e); vec2 r = floor(w/c4+.5)*c4; w = mix(w, r, k);
  float y = ground(w, mix(uLod, uLod+2., k)); vW = vec3(w.x, y, w.y); gl_Position = projectionMatrix*viewMatrix*vec4(vW, 1.); }`,
        fragmentShader: `precision highp float; precision highp sampler2D; in vec3 vW; layout(location=0) out vec4 o; uniform vec4 uIn;
${NOISE}${LIGHT}${FOG}${FIELD}
void main(){ vec2 p = vW.xz; if (p.x > uIn.x && p.x < uIn.z && p.y > uIn.y && p.y < uIn.w) discard;
  if (uCutOn > .5 && dot(vW, uCut.xyz) > uCut.w) discard;
  vec3 v = cameraPosition-vW; float dist = length(v); v /= dist; float ln = lane(p), wild = smoothstep(-.05, .20, ln+.10*(vn2(p*9.)-.5));
  vec4 a = texture(uNA, p/${TILE}), b = texture(uNA, mat2(.8,.6,-.6,.8)*p/${TILE}*2.63+.37), h = texture(uH, p/${TILE});
  float e = .004*max(1., dist*1.5); vec2 g = vec2(relief(p-vec2(e,0.))-relief(p+vec2(e,0.)), relief(p-vec2(0.,e))-relief(p+vec2(0.,e)))/(2.*e);
  float sc = scuff(p); vec2 d1 = (a.xy*2.-1.)*(1.-.65*sc), d2 = (b.xy*2.-1.)*.8*(1.-smoothstep(1.2, 5., dist)); float near = 1.-smoothstep(1.5, 9., dist);
  float px = length(fwidth(p))*1000.; vec2 gr = vec2(vn2(p*2400.), vn2(p*2400.+31.))-.5; 
  vec3 n = normalize(vec3(d1.x*.72+d2.x*.6+g.x+gr.x*.45*(1.-smoothstep(.15,.6,px)), 1., d1.y*.72+d2.y*.6+g.y+gr.y*.45*(1.-smoothstep(.15,.6,px))));
  float ao = mix(1., a.b*a.b, .9)*mix(1., b.b, .35), macro = fbm2(p*1.7), id = h.g;
  vec3 wet = vec3(.040,.0250,.0150), dry = vec3(.172,.120,.078); float dr = clamp(.18+.55*(h.r-.35)+.45*(macro-.45)+.35*(id-.5)+.22*(b.a-.4), 0., 1.);
  vec3 alb = mix(wet, dry, dr); alb *= (.80+.40*vn2(p*900.))*(.66+.68*id)*mix(.55, 1.15, a.b*a.b); alb *= .84+.32*texture(uH, mat2(.8,.6,-.6,.8)*p/${TILE}*2.63+.37).g; alb = mix(alb, vec3(.21,.165,.115), step(.955, id)*step(.45,h.r)*.8);           // a few pale stones and dry crumbs
  alb = mix(alb, wet*1.05, sc*.75); float mo = clamp(mound(p)*90., 0., 1.); alb = mix(alb, wet*1.35, max(mo*.75, fresh(p)*.55));
  float straw = vn2(vec2(dot(p,vec2(.7,.7))*60., dot(p,vec2(-.7,.7))*600.)); alb = mix(alb, vec3(.33,.25,.12), smoothstep(.90,.97,straw)*(.25+.6*wild)*(1.-smoothstep(.4,1.6,px)));
  vec3 turf = mix(vec3(.030,.058,.011), vec3(.082,.108,.026), fbm2(p*vec2(.9,1.3)+4.)); turf *= .55+.9*fbm2(p*vec2(14.,30.)); turf *= mix(1., .7+.6*vn2(p*vec2(3.,.7)), smoothstep(3.,12.,dist)); { float w = smoothstep(2.5, 9., dist), big = fbm2(p*vec2(.21,.34)+7.); turf = mix(turf, mix(vec3(.085,.088,.026), vec3(.030,.050,.014), smoothstep(.36,.62,big)), w*.62); turf *= mix(1., .62+.76*vn2(p*vec2(.35,2.1)+3.), w); }         // far off the field lies in patches
  alb = mix(alb, turf, wild*mix(.72, 1., smoothstep(1., 5., dist))); n = normalize(mix(n, vec3(0.,1.,0.), wild*smoothstep(1.,7.,dist)*.7));
  if (uLines > .5) { float m = p.x-.105, k = floor(m+.5), w = max(px*.0007, .001), q = abs(m-k)+.010*(vn2(vec2(p.y*22., k))-.5); float chalk = (1.-smoothstep(.017-w, .017+w, q))*step(.5, k)*step(k, 4.5)*smoothstep(.30, .55, abs(p.y+.11))*(1.-smoothstep(7., 7.4, abs(p.y+.11))); chalk *= .55+.6*smoothstep(.25, .6, vn2(p*55.)+.4*vn2(p*13.)); alb = mix(alb, vec3(.62,.61,.56), clamp(chalk, 0., 1.)*.92); }         // a chalk line for every metre
  vec3 ng = normalize(vec3(g.x, 1., g.y)); float body = bodyAO(vW, ng)*wheels(p); ao *= body*mix(1., .55, wild*near);
  float vis = sunVis(vW, n);
  float hs = smoothstep(-.45, .55, dot(n, uSunDir)-uSunDir.y*.4);                                                                 // crumbs throw small shadows on each other
  vec3 c = shade(vW, n, ng, v, alb, .86-.10*(1.-dr), 0., vec3(.006), ao, ng, vis*mix(1., hs*mix(.45,1.,a.b), .62), 0.);
  c += turf*uSunCol*vis*wild*pow(clamp(dot(-v, uSunDir), 0., 1.), 3.)*.22;                                                                      // low sun shines through the stalks
  o = vec4(haze(c, vW), 1.); }` }));
      m.frustumCulled = false; m.userData.own = own; m.userData.ground = true; this.rings.push(m); this.group.add(m);
    }
  }
  // four wooden stakes beside the way, one for every metre from the launcher
  stakes() {
    const P = [], N = [], w = .008, box = (x, z, y0, y1) => { const c = [[-w, -w], [w, -w], [w, w], [-w, w]], n = [[0, 0, -1], [1, 0, 0], [0, 0, 1], [-1, 0, 0]];
      for (let i = 0; i < 4; i++) { const p = c[i], q = c[(i + 1) % 4], v = [[p, y0], [q, y0], [q, y1], [p, y0], [q, y1], [p, y1]]; for (const [e, y] of v) { P.push(x + e[0], y, z + e[1]); N.push(...n[i]); } } for (const i of [0, 2, 1, 0, 3, 2]) { P.push(x + c[i][0], y1, z + c[i][1]); N.push(0, 1, 0); } };
    this.stakeAt = [1, 2, 3, 4].map(m => new Vector3(.105 + m, .215 + fieldHeight(.105 + m, -.47), -.47)); for (const a of this.stakeAt) box(a.x, a.z, a.y - .30, a.y);
    const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array(P), 3)); g.setAttribute('normal', new BufferAttribute(new Float32Array(N), 3));
    const vs = 'out vec3 vW, vN; void main(){ vW = position; vN = normal; gl_Position = projectionMatrix*viewMatrix*vec4(position, 1.); }';
    const m = this.stakeMesh = new Mesh(g, new ShaderMaterial({ glslVersion: GLSL3, side: DoubleSide, uniforms: { ...this.shared }, vertexShader: vs, fragmentShader: `precision highp float; precision highp sampler2D; in vec3 vW, vN; layout(location=0) out vec4 o; ${NOISE}${LIGHT}${FOG}
void main(){ vec3 v = normalize(cameraPosition-vW), n = normalize(vN); float g = vn2(vec2((vW.x+vW.z)*900., vW.y*24.)); vec3 alb = mix(vec3(.30,.215,.125), vec3(.46,.35,.22), g); alb = mix(alb, vec3(.80,.19,.035), step(.172, vW.y)); alb *= mix(.35, 1., smoothstep(.02,.09,vW.y));
  o = vec4(haze(shade(vW, n, n, v, alb, .7, 0., vec3(.04), 1., n, sunVis(vW, n), 0.), vW), 1.); }` })); m.userData.depth = new ShaderMaterial({ glslVersion: GLSL3, vertexShader: vs, fragmentShader: 'precision highp float; out vec4 o; void main(){ o = vec4(1.); }' }); m.visible = false; this.group.add(m);
  }
  centre(x, z) {
    let prev = null;
    for (const m of this.rings) {
      const o = m.userData.own, s = o.uC.value.z, g = s * 4; const cx = Math.round(x / g) * g, cz = Math.round(z / g) * g;
      o.uC.value.x = cx; o.uC.value.y = cz; const h = N / 2 * s;
      if (prev) o.uIn.value.set(...prev); prev = [cx - h, cz - h, cx + h, cz + h];
    }
  }

  section() {
    const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, -1, 0, 1, 1, 0, -1, 1, 0]), 3));
    this.cutOwn = { uX: U(6), uAugA: U(new Vector4(0, 0, 0, 0)), uAugB: U(new Vector4(0, 0, 0, 0)), uT: U(0) };
    this.cutMesh = new Mesh(g, new ShaderMaterial({ glslVersion: GLSL3, side: DoubleSide, uniforms: { ...this.shared, ...this.f, ...this.cutOwn },
      vertexShader: `precision highp float; uniform vec4 uCut; uniform float uX; out vec3 vW; void main(){ vW = vec3(uX+position.x*3., position.y > 0. ? .06 : -1.4, uCut.w/uCut.z); gl_Position = projectionMatrix*viewMatrix*vec4(vW, 1.); }`,
      fragmentShader: `precision highp float; precision highp sampler2D; in vec3 vW; layout(location=0) out vec4 o; uniform vec4 uAugA, uAugB; uniform float uT;
${NOISE}${LIGHT}${FOG}${FIELD}
void main(){ float top = ground(vW.xz, 1.); if (vW.y > top) discard; float d = top-vW.y; vec2 q = vW.xy; vec3 v = normalize(cameraPosition-vW);
  vec2 w = q+(vec2(vn2(q*30.),vn2(q*30.+9.))-.5)*.01; vec4 a = texture(uNA, w/${TILE}*1.0), b = texture(uNA, w.yx/${TILE}*.42+.2), h = texture(uH, w/${TILE}*1.0);
  vec2 pa = q-uAugA.xy, ax = uAugB.xy; float s = dot(pa, ax), r = abs(dot(pa, vec2(-ax.y, ax.x))); float L = uAugA.z, hole = uAugA.w*smoothstep(.0135, .0105, r+(.003*(vn2(q*400.)-.5)))*step(0., s)*smoothstep(L+.004, L, s);   // loosened round the screw
  float near = uAugA.w*smoothstep(.034, .010, r)*step(-.01, s)*smoothstep(L+.02, L-.01, s);
  vec3 n = normalize(vec3((a.xy*2.-1.)*.85+(b.xy*2.-1.)*.35, 1.)); 
  float layer = d+.010*(vn2(vec2(q.x*22., 3.))-.5)+.02*(vn2(vec2(q.x*5., 1.))-.5);
  float dryEdge = .0205+.0055*vn2(vec2(q.x*34., 5.))+.0028*vn2(vec2(q.x*120., 7.)), wetK = smoothstep(dryEdge-.0012, dryEdge+.0022, d);                                       // the sun has dried the first two centimetres
  vec3 topc = mix(vec3(.215,.150,.097), vec3(.098,.058,.033), wetK), sub = vec3(.170,.102,.054), deep = vec3(.150,.098,.060); vec3 alb = mix(topc, sub, smoothstep(.060, .110, layer)); alb = mix(alb, deep, smoothstep(.16, .30, layer));
  alb *= 1.-.45*wetK*smoothstep(.010, .0, d-dryEdge); alb *= .62+.85*h.r*.9+.35*(h.g-.5); alb *= .7+.6*h.g;
  float root = smoothstep(.90,.99, vn2(vec2(q.x*520.+9.*vn2(vec2(q.y*38.,1.)), q.y*20.)))*smoothstep(.075, .0, d+.05*vn2(vec2(q.x*31.,4.))); alb = mix(alb, vec3(.21,.155,.085), root*.75);
  float ao = a.b*a.b*mix(1., .35, hole)*mix(.55, 1., smoothstep(.0, .012, d)); alb = mix(alb, vec3(.125,.076,.044), near*.7); 
  vec3 k = (envAt(normalize(n+vec3(0.,.5,0.)), 1.)*2.5+uSunCol*.40*clamp(dot(n, normalize(vec3(-.55,.75,.45))), 0., 1.))*alb*ao;
  k += envAt(reflect(-v, n), .7)*.018*ao; k *= mix(1., .20, smoothstep(.12, .45, d)); k += uSunCol*alb*.6*smoothstep(.004, .0, d);
  o = vec4(haze(k, vW), 1.); }` }));
    this.cutMesh.frustumCulled = false; this.cutMesh.visible = false; this.group.add(this.cutMesh);
  }

  // things that lie or grow on the field, sorted into strips of 1 m
  scatter(geo, mat, depth, list, big) {
    const by = new Map(); for (const q of list) { const k = Math.floor(q.x / CHUNK); if (!by.has(k)) by.set(k, []); by.get(k).push(q); }
    const out = [];
    for (const [, l] of by) {
      const g = new InstancedBufferGeometry(); g.index = geo.index; for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]);
      const A = new Float32Array(l.length * 4), B = new Float32Array(l.length * 4);
      let x0 = 9e9, x1 = -9e9, z0 = 9e9, z1 = -9e9;
      l.sort((a, b) => a.r - b.r).forEach((q, i) => { A.set([q.x, q.y || 0, q.z, q.s], 4 * i); B.set([q.a, q.b ?? 0, q.c ?? 0, q.d ?? 0], 4 * i); x0 = Math.min(x0, q.x); x1 = Math.max(x1, q.x); z0 = Math.min(z0, q.z); z1 = Math.max(z1, q.z); });
      g.setAttribute('iA', new InstancedBufferAttribute(A, 4)); g.setAttribute('iB', new InstancedBufferAttribute(B, 4)); g.instanceCount = l.length;
      g.boundingSphere = new Sphere(new Vector3((x0 + x1) / 2, .05, (z0 + z1) / 2), Math.hypot(x1 - x0, z1 - z0) / 2 + .2);
      const m = new Mesh(g, mat); m.userData.full = l.length; if (depth) m.userData.depth = depth; this.group.add(m); out.push(m);
    }
    return out;
  }
  laneJ(x, z) { const w = .42 + .10 * Math.sin(x * 1.7 + .6) + .07 * Math.sin(x * 4.3 + z * 2) + .05 * Math.sin(x * 9.1); return Math.max(Math.abs(z + .11) - w, Math.max(-x - 1.0, x - 8.2)); }

  stones() {
    const g = new IcosahedronGeometry(1, 1), p = g.attributes.position, seen = {};
    for (let i = 0; i < p.count; i++) { _v.fromBufferAttribute(p, i); const n = 1 + .16 * Math.sin(_v.x * 3.1 + 1) + .13 * Math.sin(_v.y * 4.3 + _v.z * 2) + .10 * Math.sin(_v.z * 5.7 + 2) + .05 * Math.sin(_v.x * 11 + _v.y * 9); _v.multiplyScalar(n); p.setXYZ(i, _v.x, _v.y * .68, _v.z * .86); }
    // one normal per place, so that they look worn and round
    const nn = new Map(), key = i => `${p.getX(i).toFixed(4)},${p.getY(i).toFixed(4)},${p.getZ(i).toFixed(4)}`; g.computeVertexNormals(); const q = g.attributes.normal;
    for (let i = 0; i < p.count; i++) { const k = key(i); if (!nn.has(k)) nn.set(k, new Vector3()); nn.get(k).add(_v.fromBufferAttribute(q, i)); } for (let i = 0; i < p.count; i++) { _v.copy(nn.get(key(i))).normalize(); q.setXYZ(i, _v.x, _v.y, _v.z); }
    g.deleteAttribute('uv');
    const R = rand(11), list = [];
    for (let i = 0; i < 1500; i++) {
      const at = R(), x = at < .42 ? RX + (R() + R() - 1) * .95 : at < .62 ? (R() + R() - 1) * .95 : -1.2 + R() * 9.6, z = -.09 + (R() + R() - 1) * .62, big = R(); const s = .0016 + .0052 * big * big * big * big + (big > .985 ? .006 * R() : 0);
      if (this.keep(x, z, s)) continue; list.push({ x, z, s: i % 9 ? s * .85 : s, a: R() * 6.28, b: R(), c: i % 9 ? .7 + .3 * R() : .5 * R(), r: -s });
    }
    const V = `in vec4 iA, iB; vec3 put(vec3 q, out mat2 M){ float c = cos(iB.x), s = sin(iB.x); M = mat2(c, s, -s, c); q.xz = M*q.xz; return iA.xyz+q*iA.w; }`;
    this.stoneM = new ShaderMaterial({ glslVersion: GLSL3, uniforms: { ...this.shared, ...this.f },
      vertexShader: `precision highp float; precision highp sampler2D; out vec3 vW, vN, vO; out float vS; ${FIELD} ${V} void main(){ mat2 M; vec3 w = put(position, M); w.y += ground(iA.xz, 4.)-iA.w*.12; vN = normal; vN.xz = M*vN.xz; vW = w; vO = position+iB.y*9.; vS = iB.z; gl_Position = projectionMatrix*viewMatrix*vec4(w, 1.); }`,
      fragmentShader: `precision highp float; precision highp sampler2D; in vec3 vW, vN, vO; in float vS; layout(location=0) out vec4 o; uniform vec4 uCut; uniform float uCutOn; ${NOISE}${LIGHT}${FOG}
void main(){ if (uCutOn > .5 && dot(vW, uCut.xyz) > uCut.w) discard; vec3 v = normalize(cameraPosition-vW), ng = normalize(vN); float a = fbm3(vO*2.3), b = vn3(vO*14.);
 vec3 n = normalize(ng+(vec3(vn3(vO*6.),vn3(vO*6.+9.),vn3(vO*6.+19.))-.5)*.5); vec3 alb = mix(vec3(.066,.050,.036), vec3(.125,.103,.079), a)*(.8+.4*b); alb = mix(alb, mix(vec3(.075,.046,.026), vec3(.150,.098,.056), a*.6+(vS-.7)*1.4), step(.62, vS)); alb = mix(alb, vec3(.07,.045,.026), smoothstep(.1,-.5,ng.y)*.8);
 float ao = smoothstep(-.75, .5, ng.y)*.85+.15; vec3 c = shade(vW, n, ng, v, alb, .72, 0., vec3(.035), ao*bodyAO(vW, ng), ng, sunVis(vW, ng), 0.); o = vec4(haze(c, vW), 1.); }` });
    const depth = new ShaderMaterial({ glslVersion: GLSL3, uniforms: this.f, vertexShader: `precision highp float; precision highp sampler2D; ${FIELD} ${V} void main(){ mat2 M; vec3 w = put(position, M); w.y += ground(iA.xz, 4.)-iA.w*.12; gl_Position = projectionMatrix*viewMatrix*vec4(w, 1.); }`, fragmentShader: 'precision highp float; out vec4 o; void main(){ o = vec4(1.); }' });
    this.stoneMeshes = this.scatter(g, this.stoneM, depth, list);
  }
  // clods with flat broken faces, some half sunk, thick round the dart and the rover: four shapes, each the hull of a dozen random points
  clods() {
    const shape = seed => { const R = rand(seed), P = []; for (let i = 0; i < 13; i++) { const z = 1 - 2 * (i + .5) / 13 + .1 * (R() - .5), a = i * 2.4 + R() * .9, r = Math.sqrt(Math.max(0, 1 - z * z)), k = .72 + .5 * R(); P.push(new Vector3(r * Math.cos(a) * k, z * k * .74, r * Math.sin(a) * k * .86)); }
      const out = [], a = new Vector3(), b = new Vector3(), n = new Vector3(); for (let i = 0; i < 13; i++) for (let j = i + 1; j < 13; j++) for (let k = j + 1; k < 13; k++) { n.crossVectors(a.subVectors(P[j], P[i]), b.subVectors(P[k], P[i])); const d = P.map((q, m) => m === i || m === j || m === k ? 0 : a.subVectors(q, P[i]).dot(n)); const up = d.some(x => x > 1e-9), dn = d.some(x => x < -1e-9); if (up && dn) continue; for (const q of up ? [i, k, j] : [i, j, k]) out.push(P[q].x, P[q].y, P[q].z); }
      const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array(out), 3)); g.setIndex([...Array(out.length / 3).keys()]); return g; };
    const R = rand(4711), lists = [[], [], [], []], bed = this.f.uBed.value;
    const put = (x, z, s, sunk) => lists[Math.floor(R() * 4)].push({ x, z, s, a: R() * 6.28, b: R(), c: sunk, d: R(), r: -s });
    for (let i = 0; i < 2700; i++) {
      const rover = i % 5 < 2, w = rover ? .62 : .58, r = Math.pow(R(), .62) * w, t = R() * 6.283, x = rover ? -.06 + 1.25 * r * Math.cos(t) : RX + 1.15 * r * Math.cos(t), z = rover ? -.02 + r * Math.sin(t) : RZ + r * Math.sin(t), big = R(), s = .0019 + .0062 * big ** 5;
      if (this.laneJ(x, z) > .10 || this.track(x, z) || (Math.abs(x - RX) < .13 && Math.abs(z - RZ) < .030 + s)) continue; put(x, z, s, R() < .45 || s > .0055 ? .32 + .45 * R() : .15 * R());
    }
    for (let i = 0; i < 260; i++) { const x = .6 + R() * 7, z = -.11 + (R() + R() - 1) * .5, s = .0022 + .0055 * R() ** 5; if (this.laneJ(x, z) < .05 && !this.track(x, z)) put(x, z, s, .3 * R()); }             // some on the way
    for (let i = 0; i < 46; i++) { const u = R(), side = i % 2 ? 1 : -1, s = .0024 + .0040 * R() * R(); put(bed.x + (bed.z - bed.x) * u, bed.y + (bed.w - bed.y) * u + side * (.0225 + s + .012 * R() * R()), s, .1); }                       // against the belly of the dart
    const V = `in vec4 iA, iB; vec3 put(vec3 q, out mat3 M){ float c = cos(iB.x), s = sin(iB.x), u = (iB.w-.5)*1.1, v = (iB.y-.5)*1.1; M = mat3(c,0.,s, 0.,1.,0., -s,0.,c)*mat3(1.,0.,0., 0.,cos(u),sin(u), 0.,-sin(u),cos(u))*mat3(cos(v),sin(v),0., -sin(v),cos(v),0., 0.,0.,1.); vec3 w = M*q*iA.w; w += vec3(iA.x, ground(iA.xz, 2.)+iA.w*(.42-.75*iB.z), iA.z); return w; }`;
    const mat = new ShaderMaterial({ glslVersion: GLSL3, uniforms: { ...this.shared, ...this.f },
      vertexShader: `precision highp float; precision highp sampler2D; out vec3 vW, vO; out float vH, vK; ${FIELD} ${V} void main(){ mat3 M; vec3 w = put(position, M); vW = w; vO = position*iA.w*1000.+iB.y*40.; vH = (w.y-ground(iA.xz, 2.))/iA.w; vK = iB.w; gl_Position = projectionMatrix*viewMatrix*vec4(w, 1.); }`,
      fragmentShader: `precision highp float; precision highp sampler2D; in vec3 vW, vO; in float vH, vK; layout(location=0) out vec4 o; uniform vec4 uCut; uniform float uCutOn; ${NOISE}${LIGHT}${FOG}
void main(){ if (uCutOn > .5 && dot(vW, uCut.xyz) > uCut.w) discard; vec3 v = normalize(cameraPosition-vW), ng = normalize(cross(dFdx(vW), dFdy(vW))); if (dot(ng, v) < 0.) ng = -ng;
 float px = length(fwidth(vO)), a = vn3(vO*.42), b = vn3(vO*1.7), c0 = vn3(vO*4.5); vec3 r = vec3(vn3(vO*1.1+7.), vn3(vO*1.1+17.), vn3(vO*1.1+27.))-.5, f = vec3(c0, vn3(vO*4.5+5.), vn3(vO*4.5+11.))-.5; vec3 n = normalize(ng+r*.75*(1.-smoothstep(1., 4., px))+f*.55*(1.-smoothstep(.25, 1., px)));
 vec3 alb = mix(vec3(.046,.029,.0175), vec3(.128,.086,.054), clamp(.26+.45*vK+.5*(a-.5)+.22*n.y, 0., 1.))*(.62+.76*b); float ao = mix(.22, 1., smoothstep(-.15, .75, vH))*(.75+.25*c0);
 vec3 c = shade(vW, n, ng, v, alb, .88, 0., vec3(.006), ao*bodyAO(vW, ng), normalize(ng+vec3(0.,.6,0.)), sunVis(vW, ng), 0.); o = vec4(haze(c, vW), 1.); }` });
    const depth = new ShaderMaterial({ glslVersion: GLSL3, uniforms: this.f, vertexShader: `precision highp float; precision highp sampler2D; ${FIELD} ${V} void main(){ mat3 M; gl_Position = projectionMatrix*viewMatrix*vec4(put(position, M), 1.); }`, fragmentShader: 'precision highp float; out vec4 o; void main(){ o = vec4(1.); }' });
    this.clodM = mat; this.clodMeshes = lists.flatMap((l, i) => this.scatter(shape(31 + i), mat, depth, l));
  }
  track(x, z) { return x > -.42 && x < 3.1 && Math.abs(Math.abs(z + .068) - .208) < .036; }                              // where the wheels stand and roll
  // where dart and base stand nothing may stick through them
  keep(x, z, s) { const inn = (a, b, c, d) => x > a && x < b && z > c && z < d; return (s > .003 && this.track(x, z)) || (s > .003 && (inn(RX - .22, RX + .35, RZ - .24, RZ + .13) || inn(RX - 2.5, RX + .35, RZ - .25, RZ + .16) && s > .0045)); }

  grass() {
    const tuft = (blades, seg, seed, wide = 1) => {
      const R = rand(seed), p = [], a = [], idx = [];
      for (let b = 0; b < blades; b++) {
        const az = R() * 6.283, r = Math.sqrt(R()) * .55 * wide, h = .45 + .55 * R(), lean = .38 + .62 * R() * R(), w = .020 + .016 * R(), s0 = R(), base = p.length / 3, la = az + (R() - .5) * 1.4, tw = R() * 3;
        for (let i = 0; i <= seg; i++) { const t = i / seg, bend = lean * t * t * .9; for (const e of i === seg ? [0] : [-1, 1]) {
          const cx = Math.cos(az) * r * .4 + Math.cos(la) * bend, cz = Math.sin(az) * r * .4 + Math.sin(la) * bend, y = h * (t - .22 * lean * t * t * t); const ww = w * (1 - t * t * .85) * e;
          p.push(cx - Math.sin(la + tw * t * .4) * ww, y, cz + Math.cos(la + tw * t * .4) * ww); a.push(t, s0, la, e); } }
        for (let i = 0; i < seg - 1; i++) { const q = base + 2 * i; idx.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } const q = base + 2 * (seg - 1); idx.push(q, q + 1, q + 2);
      }
      const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array(p), 3)); g.setAttribute('aB', new BufferAttribute(new Float32Array(a), 4)); g.setIndex(idx); return g;
    };
    const FB = FIELD;
    const V = `precision highp float; precision highp sampler2D; in vec4 iA, iB, aB; uniform float uTime, uEyeK; uniform vec4 uEye; ${FB}
vec3 put(out vec3 nn){ float c = cos(iB.x), s = sin(iB.x); mat2 M = mat2(c, s, -s, c); vec2 ea = uEye.zw-uEye.xy, ed = iA.xz-uEye.xy; float eh = clamp(dot(ed, ea)/max(dot(ea, ea), 1e-6), 0., 1.), room = mix(1., smoothstep(.04+.05*eh, .13+.12*eh, length(ed-ea*eh)), uEyeK)*(1.-smoothstep(.25, .60, plot(iA.xz)*uDug)); vec3 q = position*vec3(iA.w, iA.w*(.75+.6*iB.y), iA.w)*room; q.xz = M*q.xz; float t = aB.x, wd = sin(uTime*1.3+iA.x*2.1+iA.z*1.3)*.5+sin(uTime*2.9+iA.x*5.+aB.y*6.)*.25; q.x += wd*t*t*iA.w*.06; q.z += wd*t*t*iA.w*.03;
  vec2 L = M*vec2(cos(aB.z), sin(aB.z)); nn = normalize(vec3(-L.x*.2+L.y*aB.w*.55, .55, -L.y*.2-L.x*aB.w*.55)-vec3(L.x,0.,L.y)*.55); vec3 w = iA.xyz+q; w.y += ground(iA.xz, 5.)-.002; return w; }`;
    this.grassM = new ShaderMaterial({ glslVersion: GLSL3, side: DoubleSide, uniforms: { ...this.shared, ...this.f },
      vertexShader: V + `out vec3 vW, vN; out vec4 vB; out float vT; void main(){ vec3 n; vec3 w = put(n); vW = w; vN = n; vB = aB; vT = iB.z; gl_Position = projectionMatrix*viewMatrix*vec4(w, 1.); }`,
      fragmentShader: `precision highp float; precision highp sampler2D; in vec3 vW, vN; in vec4 vB; in float vT; layout(location=0) out vec4 o; uniform vec4 uCut; uniform float uCutOn; ${NOISE}${LIGHT}${FOG}
void main(){ if (uCutOn > .5 && dot(vW, uCut.xyz) > uCut.w) discard; vec3 v = normalize(cameraPosition-vW), n = normalize(vN); if (dot(n, v) < 0.) n = -n; float t = vB.x, dryb = step(.86, fract(vB.y*7.3+vT));
 vec3 alb = mix(vec3(.026,.066,.010), vec3(.135,.245,.034), t); alb = mix(alb, mix(vec3(.13,.115,.040), vec3(.36,.31,.12), t), clamp(dryb*.75+vT*.14, 0., 1.)); alb *= .8+.4*vB.y; alb *= 1.-.25*smoothstep(.35, .0, abs(vB.w))*step(t,.98);
 float ao = mix(.07, 1., smoothstep(0., .72, t)), vis = sunVis(vW, uSunDir)*mix(.25, 1., smoothstep(.05,.6,t)); float back = clamp(dot(-n, uSunDir), 0., 1.), fwd = pow(clamp(dot(-v, uSunDir), 0., 1.), 4.);
 vec3 c = shade(vW, n, n, v, alb, .52, 0., vec3(.04), ao, vec3(0.,1.,0.), vis, .25); c += alb*vec3(1.25,1.2,.5)*uSunCol*vis*(.55*back+1.3*fwd); o = vec4(haze(c, vW), 1.); }` });
    const depth = new ShaderMaterial({ glslVersion: GLSL3, side: DoubleSide, uniforms: { ...this.f, uTime: this.shared.uTime, uEye: this.shared.uEye, uEyeK: this.shared.uEyeK }, vertexShader: V + 'void main(){ vec3 n; gl_Position = projectionMatrix*viewMatrix*vec4(put(n), 1.); }', fragmentShader: 'precision highp float; out vec4 o; void main(){ o = vec4(1.); }' });
    const near = [], far = [], R = rand(5);
    for (let i = 0; i < 20000 && near.length < 4000; i++) {
      const x = -2.0 + R() * 11.5, z = -.11 + (R() < .5 ? -1 : 1) * (.18 + 1.75 * Math.pow(R(), 1.1)), l = this.laneJ(x, z); if (l < .02 && !(R() < .035 && l > -.3)) continue; if (this.keep(x, z, 1) || inBox(x, z) || Math.abs(x - .105 - Math.round(x - .105)) < .028 && x > .6 && x < 4.6) continue;
      const k = Math.min(1, .35 + l * 1.6); near.push({ x, z, s: (.016 + .036 * k * (.5 + R())) , a: R() * 6.28, b: R(), c: R(), r: R() });
    }
    for (let i = 0; i < 2600; i++) { const x = -7 + R() * 22, z = -.11 + (R() < .5 ? -1 : 1) * (1.15 + 11 * Math.pow(R(), 1.6)); far.push({ x, z, s: .060 + .045 * R(), a: R() * 6.28, b: R() * .8, c: R(), r: R() }); }
    this.near = this.scatter(tuft(9, 3, 3, 1.5), this.grassM, depth, near); this.far = this.scatter(tuft(16, 2, 8, 3.8), this.grassM, null, far);
  }
  setDensity(k) { this.density = k; }
  // strips far from the camera carry fewer stalks and stones; the shadow pass makes do with fewer still
  thin(cam, shadow) {
    const f = (m, k) => { const n = Math.ceil(m.userData.full * Math.min(1, Math.max(0, k))); m.geometry.instanceCount = n; }, far = m => m.geometry.boundingSphere.center.distanceTo(cam.position), D = this.density;
    const blades = (m, n, tri, k) => m.geometry.setDrawRange(0, 3 * tri * Math.max(3, Math.round(n * Math.min(1, k))));
    for (const m of this.near) { const d = far(m); f(m, D * (shadow ? .62 : 1) * Math.min(1, 1.45 - d * .20)); blades(m, 9, 5, 1.35 - d * .17); }
    for (const m of this.far) { const d = far(m); f(m, D * Math.max(.45, 1.2 - d * .05)); blades(m, 16, 3, Math.max(.5, 1.25 - d * .06)); }
    for (const m of this.clodMeshes) { const d = far(m); f(m, (.35 + .65 * D) * (shadow ? .55 : 1) * Math.min(1, Math.max(.10, 1.5 - d * .45))); }
    for (const m of this.stoneMeshes) { const d = far(m); f(m, (.4 + .6 * D) * (shadow ? .22 : 1) * Math.min(1, Math.max(.06, 1.25 - d * .55))); }
  }

  // crumbs in the air: each knows when and where it starts, so the picture is the same for the same moment, forwards and backwards
  chips() {
    const geo = new IcosahedronGeometry(1, 0); geo.deleteAttribute('uv'); geo.deleteAttribute('normal');
    const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) * (.8 + .5 * Math.abs(Math.sin(p.getY(i) * 9))), p.getY(i) * .7, p.getZ(i));
    const mk = (n, seed, main, own) => {
      const g = new InstancedBufferGeometry(); g.setAttribute('position', geo.attributes.position); const R = rand(seed), A = new Float32Array(n * 4), B = new Float32Array(n * 4); for (let i = 0; i < 4 * n; i++) { A[i] = R(); B[i] = R(); }
      g.setAttribute('iA', new InstancedBufferAttribute(A, 4)); g.setAttribute('iB', new InstancedBufferAttribute(B, 4)); g.instanceCount = n;
      const vs = `precision highp float; precision highp sampler2D; in vec4 iA, iB; out vec3 vW; out float vS; uniform float uT; ${FIELD} mat3 rot(vec3 a, float t){ a = normalize(a); float c = cos(t), s = sin(t); return mat3(c)+mat3(0.,a.z,-a.y,-a.z,0.,a.x,a.y,-a.x,0.)*s+outerProduct(a,a)*(1.-c); }
vec3 fly(vec3 p, vec3 v, float t, out float air){ float y0 = ground(p.xz+v.xz*.2, 4.)+.001; float tl = (v.y+sqrt(max(v.y*v.y+19.62*max(p.y-y0, 0.), 0.)))/9.81; air = min(t, tl); return vec3(p.xz+v.xz*air, max(p.y+v.y*air-4.905*air*air, y0)).xzy; } ${own.glsl} ${main}`;
      const u = { ...this.shared, ...this.f, uT: U(-1), ...own.u };
      const m = new Mesh(g, new ShaderMaterial({ glslVersion: GLSL3, uniforms: u, vertexShader: vs, fragmentShader: `precision highp float; precision highp sampler2D; in vec3 vW; in float vS; layout(location=0) out vec4 o; uniform float uIn; ${NOISE}${LIGHT}${FOG}
void main(){ vec3 v = normalize(cameraPosition-vW), n = normalize(cross(dFdx(vW), dFdy(vW))); if (dot(n,v) < 0.) n = -n; vec3 alb = mix(vec3(.050,.030,.016), vec3(.15,.095,.052), vS); vec3 c = shade(vW, n, n, v, alb, .85, 0., vec3(.03), .8, n, sunVis(vW, n), .1); c += envAt(n, 1.)*alb*uIn; o = vec4(haze(c, vW), 1.); }` }));
      u.uIn = u.uIn || U(0); m.frustumCulled = false; m.visible = false; m.userData.u = u;
      m.userData.depth = new ShaderMaterial({ glslVersion: GLSL3, uniforms: u, vertexShader: vs, fragmentShader: 'precision highp float; out vec4 o; void main(){ o = vec4(1.); }' });
      this.group.add(m); return m;
    };
    // thrown up when the dart comes down and slides
    this.splash = mk(260, 21, `void main(){ float tb = iA.x*iA.x*uDur; float t = uT-tb, u = tb/uDur; u = 1.-(1.-u)*(1.-u); vec3 p = mix(uFrom, uTo, u); float e = iA.w; p.z += (iB.w-.5)*.03; vec3 v = vec3(.35+1.3*iB.x, .45+1.5*iB.y*iB.y, (iB.z-.5)*1.3)*mix(1.25, .45, u)*(.5+.7*e); float air; vec3 w = fly(p, v, max(t, 0.), air);
      float s = t < 0. ? 0. : mix(.0008, .0042, pow(iA.z, 3.)); vS = iA.y; vW = w+rot(iB.xyz-.5, air*(20.+30.*iA.y))*position*s; gl_Position = projectionMatrix*viewMatrix*vec4(vW, 1.); }`, { glsl: 'uniform vec3 uFrom, uTo; uniform float uDur;', u: { uFrom: U(new Vector3()), uTo: U(new Vector3()), uDur: U(.5), uIn: U(0) } });
    // brought up by the two screws
    this.spoil = mk(620, 33, `void main(){ int k = iA.w < .5 ? 0 : 1; vec4 E = uE[k]; vec3 ax = uAx; float per = 2.6, tb0 = iA.x*per, n = floor((uT-tb0)/per); n = min(n, floor((uEnd-tb0)/per)); float tb = tb0+n*per, t = uT-tb; bool ok = n >= 0.;
      float up = .55, dep = E.w*.92; vec3 sd = normalize(cross(ax, vec3(0.,0.,1.))); vec3 w; float air = 0., s = mix(.0006, .0023, pow(iA.z, 2.5));
      if (t < up) { float f = t/up, a = iB.x*6.283+f*9., r = .0085+.003*iB.y; w = E.xyz+ax*dep*(1.-f)*(.3+.7*iB.z)+(vec3(0.,0.,1.)*cos(a)+sd*sin(a))*r; }
      else { float a = iB.x*6.283; vec3 v = vec3(cos(a)*.24*(.4+iB.y), .28+.55*iB.z, sin(a)*.24*(.4+iB.y)); vec3 p = E.xyz+vec3(cos(a),.3,sin(a))*.010; w = fly(p, v, t-up, air); }
      if (!ok) s = 0.; vS = iA.y; vW = w+rot(iB.xyz-.5, air*30.+iB.w*6.)*position*s; gl_Position = projectionMatrix*viewMatrix*vec4(vW, 1.); }`, { glsl: 'uniform vec4 uE[2]; uniform vec3 uAx; uniform float uEnd;', u: { uE: U([new Vector4(), new Vector4()]), uAx: U(new Vector3(0, -1, 0)), uEnd: U(9), uIn: U(.5) } });
    // thrown back by wheels that spin
    this.spray = mk(760, 55, `void main(){ int k = int(iA.w*5.999); vec3 ax = vec3(-.268+.18*float(k%3)+uX, 0., -.068+(k < 3 ? -.208 : .208)); float per = .50+.35*iB.y, t = fract(uT/per+iA.x)*per, on = step(iA.y, uAmt);
      vec3 p = ax+vec3(-.050, .022, (iB.z-.5)*.046), v = vec3(-(.55+1.5*iB.x), .55+1.45*iB.w*iB.w, (iB.z-.5)*.5); float air; vec3 w = fly(p, v, t, air); float s = on*mix(.0010, .0070, pow(iA.z, 3.))*smoothstep(1., .85, t/per); vS = iB.w; vW = w+rot(iB.xyz-.5, air*(18.+24.*iA.y))*position*s; gl_Position = projectionMatrix*viewMatrix*vec4(vW, 1.); }`, { glsl: 'uniform float uAmt, uX;', u: { uAmt: U(0), uX: U(0), uIn: U(.2) } });
  }
  dust() {
    const g = new InstancedBufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    const n = 26, R = rand(77), A = new Float32Array(n * 4); for (let i = 0; i < 4 * n; i++) A[i] = R(); g.setAttribute('iA', new InstancedBufferAttribute(A, 4)); g.instanceCount = n;
    const u = this.dustU = { ...this.shared, uT: U(-1), uFrom: U(new Vector3()), uTo: U(new Vector3()), uAmt: U(1), uSize: U(.05) };
    this.dustMesh = new Mesh(g, new ShaderMaterial({ glslVersion: GLSL3, uniforms: u, transparent: true, depthWrite: false, premultipliedAlpha: true,
      vertexShader: `precision highp float; in vec4 iA; uniform float uT, uSize; uniform vec3 uFrom, uTo; out vec2 vQ; out float vL, vK; out vec3 vW; void main(){ float t = max(uT-iA.x*.35, 0.); vec3 p = mix(uFrom, uTo, iA.x); float g = 1.-exp(-t*2.6); p += vec3((iA.y-.3)*.22, .02+.10*iA.z*g, (iA.w-.5)*.26)*g+vec3(.05,.015,.02)*t*.5; float r = uSize*(.35+1.7*g)*(.6+.8*iA.z);
        vec3 X = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), Y = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]); vW = p+(X*position.x+Y*position.y)*r; vQ = position.xy; vL = uT < iA.x*.35 ? 0. : exp(-t*1.1)*smoothstep(0.,.05,t); vK = iA.w*40.; gl_Position = projectionMatrix*viewMatrix*vec4(vW, 1.); }`,
      fragmentShader: `precision highp float; precision highp sampler2D; in vec2 vQ; in float vL, vK; in vec3 vW; uniform float uAmt; layout(location=0) out vec4 o; ${NOISE}${LIGHT}${FOG} void main(){ float r = length(vQ), f = fbm2(vQ*2.2+vK), a = smoothstep(1., .1, r+.7*(f-.45))*vL*uAmt*.34*smoothstep(-.005, .03, vW.y); if (a < .002) discard;
        vec3 v = normalize(cameraPosition-vW); float s = pow(max(dot(-v, uSunDir), 0.), 3.); vec3 c = vec3(.34,.25,.165)*(envAt(vec3(0.,1.,0.), 1.)*.9+uSunCol*sunVis(vW, uSunDir)*(.22+.9*s)); o = vec4(haze(c, vW)*a, a); }` }));
    this.dustMesh.frustumCulled = false; this.dustMesh.renderOrder = 200; this.dustMesh.visible = false; this.group.add(this.dustMesh);
  }

  update(f, stage) {
    const on = f.world !== false; this.group.visible = on; if (!on) return;
    this.stakeMesh.visible = !!f.stakes; this.f.uLines.value = f.stakes ? 1 : 0; const w = f.fx || {}, L = f.groundAt || f.cam.look; this.centre(L.x, L.z);
    const m = this.f.uMound.value; for (let i = 0; i < 2; i++) { const q = w.mound && w.mound[i]; if (q) m[i].copy(q); else m[i].set(0, 0, .03, 0); }
    if (w.scuff) this.f.uScuff.value.copy(w.scuff); else this.f.uScuff.value.set(0, 0, 0, 0);
    this.f.uRov.value.set(...(f.rover ? [f.rover.x, 1, f.rover.dug ?? 1, 0] : [0, 0, 0, 0])); this.f.uHill.value = f.tilt ? 1 : 0;
    this.f.uDug.value = f.dug ?? 1; if (w.bed) { this.f.uBed.value.copy(w.bed); this.f.uBedW.value = w.bedW; } else this.f.uBedW.value = 0;
    this.f.uCutOn.value = w.cut ? 1 : 0; this.cutMesh.visible = !!w.cut; if (w.cut) { this.f.uCut.value.copy(w.cut.plane); this.cutOwn.uX.value = w.cut.x; this.cutOwn.uAugA.value.copy(w.cut.a); this.cutOwn.uAugB.value.copy(w.cut.b); }
    const s = this.splash.userData.u; this.splash.visible = !!w.splash; if (w.splash) { s.uT.value = w.splash.t; s.uFrom.value.copy(w.splash.from); s.uTo.value.copy(w.splash.to); }
    const p = this.spoil.userData.u; this.spoil.visible = !!w.spoil; if (w.spoil) { p.uT.value = w.spoil.t; p.uEnd.value = w.spoil.end; p.uE.value[0].copy(w.spoil.e[0]); p.uE.value[1].copy(w.spoil.e[1]); p.uAx.value.copy(w.spoil.ax); }
    const y = this.spray.userData.u; this.spray.visible = !!w.spray; if (w.spray) { y.uT.value = w.spray.t; y.uAmt.value = w.spray.amt; y.uX.value = w.spray.x; }
    this.dustMesh.visible = !!w.dust; if (w.dust) { const d = this.dustU; d.uT.value = w.dust.t; d.uFrom.value.copy(w.dust.from); d.uTo.value.copy(w.dust.to); d.uAmt.value = w.dust.amt ?? 1; d.uSize.value = w.dust.size ?? .05; }
  }
  dispose() { this.soil.h.dispose(); this.soil.n.dispose(); }
}
const _v = new Vector3();
function inBox(x, z) { return (x > -.42 && x < 3.1 && z > -.31 && z < .175) || (x > RX - .27 && x < RX + .40 && z > RZ - .27 && z < RZ + .18); }
function rand(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
