// The printed, steel, brass and rubber surfaces. One shader for every part, one draw call for each machine.
import { ShaderMaterial, GLSL3, FrontSide, DoubleSide, Vector3 } from '../vendor/three.min.js';
import { NOISE, LIGHT, FOG } from './glsl.js';

// by the number tools/looks.py gives a material
export const SURF = [
  { rough: .43, metal: 0, f0: .05 },    // 0 carbon fibre plastic
  { rough: .37, metal: 0, f0: .047 },   // 1 plain print
  { rough: .50, metal: 0, f0: .036 },   // 2 rubber
  { rough: .27, metal: 1 },             // 3 steel
  { rough: .24, metal: 1 },             // 4 brass
  { rough: .50, metal: 1 },             // 5 cast metal
  { rough: .33, metal: 0, f0: .05 },    // 6 circuit board
  { rough: .22, metal: 0, f0: .05 },    // 7 shrink wrap
  { rough: .30, metal: 0, f0: .045 },   // 8 moulded plastic
  { rough: .16, metal: 0, f0: .05 },    // 9 clear print
  { rough: .36, metal: 0, f0: .045 },   // 10 wire
  { rough: .36, metal: 0, f0: .05 },    // 11 paint
  { rough: .42, metal: 0, f0: .045 },   // 12 chip
  { rough: .03, metal: 0, f0: .05 },    // 13 glass
  { rough: .55, metal: 0, f0: .045 },   // 14 rope wound on the drum
];

export const PART_VERT = /* glsl */`
precision highp float; precision highp sampler2D;
in vec2 aN; in float aP; in float aA;
uniform sampler2D uPart; uniform vec4 uQ; uniform mat4 uRoot;
vec3 octN(vec2 e){ vec3 n = vec3(e, 1.-abs(e.x)-abs(e.y)); float t = max(-n.z, 0.); n.x += n.x >= 0. ? -t : t; n.y += n.y >= 0. ? -t : t; return normalize(n); }
vec4 cell(int i){ return texelFetch(uPart, ivec2(i, int(aP+.5)), 0); }
`;

const VERT = PART_VERT + /* glsl */`
centroid out vec3 vW, vRest, vObj; centroid out vec3 vN, vNo; flat out vec3 vPd, vPdW, vRdW, vRd; flat out vec4 vCol, vSur, vEx; centroid out float vA;
void main(){
  vec4 a = cell(0), b = cell(1), c = cell(2); vCol = cell(3); vSur = cell(4); vec4 d = cell(5); vEx = vec4(cell(6).xyz, d.w);
  vec3 r = position*uQ.w+uQ.xyz; vRest = r;
  vec3 o = vec3(dot(a, vec4(r,1.)), dot(b, vec4(r,1.)), dot(c, vec4(r,1.))); vObj = o;
  vec3 n = octN(aN); mat3 M = transpose(mat3(a.xyz, b.xyz, c.xyz)), W = mat3(uRoot);
  vNo = M*n; vN = normalize(W*vNo); vPd = normalize(d.xyz); vRd = normalize(cross(vPd, vec3(.577,.68,.451)));
  vPdW = normalize(W*(M*vPd)); vRdW = normalize(W*(M*vRd));
  vec4 w = uRoot*vec4(o, 1.); vW = w.xyz; vA = aA;
  gl_Position = projectionMatrix*viewMatrix*w;
}`;

const FRAG = /* glsl */`
precision highp float; precision highp sampler2D; precision highp sampler3D;
centroid in vec3 vW, vRest, vObj; centroid in vec3 vN, vNo; flat in vec3 vPd, vPdW, vRdW, vRd; flat in vec4 vCol, vSur, vEx; centroid in float vA;
layout(location=0) out vec4 outC;
uniform sampler3D uField; uniform vec3 uFLo, uFSize; uniform float uFOn, uExp; uniform mat4 uRoot;
uniform float uDust; uniform vec3 uDustCol; uniform vec4 uClip; uniform float uFine, uCutY; uniform vec2 uCutK;
${NOISE}${LIGHT}${FOG}
void main(){
  if (dot(vW, uClip.xyz) > uClip.w) discard;
  if (vEx.z > 0. && vEx.z*1.02 > ign(gl_FragCoord.xy)) discard;                 // a part that fades out of the way
  vec3 v = normalize(cameraPosition-vW), ng = normalize(vN), n = ng, alb = vCol.rgb;
  float burn = 0.; float K = vSur.w > 1.5 ? uCutK.y : uCutK.x; if (vSur.w > .5 && vObj.y < uCutY && K > 0.) { float e = K*1.2-.1-(vObj.x+265.)/510.-.10*(vn2(vObj.xz*.09)-.5); if (e > 0.) discard; burn = smoothstep(-.022, 0., e); }          // the near half burns away from the back to the front
  if (!gl_FrontFacing) {                                                         // inside of a part that is cut open: the face of the cut
    if (vSur.w < .5) discard; vec3 cn = normalize(mat3(uRoot)*vec3(0.,-1.,0.)); float hatch = smoothstep(.40,.55, abs(fract((vObj.x+vObj.z)*.22)-.5)*2.);
    vec3 cc = mix(vec3(.70,.13,.015), vec3(.86,.24,.04), hatch)*.9; outC = vec4(haze(cc*(envAt(cn, 1.)*.9+uSunCol*.10)+cc*.05, vW), 1.); return; }
  int m = int(vCol.w+.5);
  float rough = vSur.x, metal = vSur.y, ao = 1.; vec3 f0 = vec3(vSur.z), bent = ng;
  vec3 no = normalize(vNo);
  // ---- how open this place is: the field round the machine, times what the part does to itself
  float open = .5, self = vA*vA;
  if (uFOn > .001) {
    vec3 u = (vObj+no*uFine-uFLo)/uFSize;
    vec3 e = smoothstep(vec3(0.), vec3(.04), u)*smoothstep(vec3(1.), vec3(.96), u); float in_ = e.x*e.y*e.z*uFOn;
    vec4 f = texture(uField, clamp(u, 0., 1.)); vec3 a1 = (f.rgb*2.-1.)*1.5; float a0 = f.a;
    float w = clamp(a0+.6667*dot(a1, no), 0., 1.);
    ao = mix(1., w, in_); open = mix(.5, a0, in_);
    vec3 bo = a1+no*.15; bent = normalize(mix(ng, normalize(mat3(uRoot)*bo), in_*.8));
  }
  ao *= mix(1., self, mix(1., .55, uFOn));                                         // what the part does to itself, finer than the cells
  float pix = length(fwidth(vRest));                                          // mm of the part under one pixel
  vec3 q = vRest+vEx.w*37.; float grime = fbm3(q*.09);
  // ---- printed: beads of 0.2 mm on the walls, lines of 0.42 mm on flat tops
  if (m == 0 || m == 1 || m == 2 || m == 9) {
    float s = abs(dot(no, normalize(vPdW*mat3(uRoot))));                      // 1: a flat top
    float wall = 1.-smoothstep(.93, .985, s);
    float ph = dot(vRest, vPd)/.2+vEx.w*9., fw = fwidth(ph)+1e-4, id = floor(ph), x = fract(ph)*2.-1.;
    float k = 1.-smoothstep(.22, .75, fw), A = m == 2 ? .20 : m == 0 ? .30 : .36;
    float tilt = x*x*x*A*k + (h11(id)-.5)*.10*(1.-smoothstep(.3, 1.2, fw)) + ((vn2(vec2(ph*.31, 3.))-.5)*.10*(1.-smoothstep(1.,4.,fw))+(vn2(vec2(ph*.07, 8.))-.5)*.07);
    vec3 t = vPdW-ng*dot(vPdW, ng);
    float top = 1.-wall, pr = dot(vRest, vRd)/.42, fr = fwidth(pr)+1e-4, xr = fract(pr)*2.-1., kr = 1.-smoothstep(.22, .75, fr);
    vec3 tr = vRdW-ng*dot(vRdW, ng);
    float wob = vn3(q*vec3(1.3))-.5;
    n = normalize(ng + t*tilt*wall*1.15 + tr*(xr*xr*xr*.22*kr+(h11(floor(pr)+7.)-.5)*.05*(1.-smoothstep(.3,1.5,fr)))*top + (h33(floor(q*9.))-.5)*.0 + wob*.02);
    rough = sqrt(rough*rough + (1.-k)*A*A*.16*wall + (1.-kr)*.006*top);
    alb *= 1.+(h11(id*.37)-.5)*.10*(1.-smoothstep(.4,2.,fw))*wall + (vn2(vec2(ph*.045, vEx.w*9.))-.5)*.16;
    alb *= mix(1., .62+.38*smoothstep(-1., -.55, x*sign(x)*-1.+.0), 0.);
    alb *= 1.-.42*k*wall*smoothstep(.72, 1., abs(x));                         // the groove between two beads lies in the shade
    alb *= 1.-.30*kr*top*smoothstep(.80, 1., abs(xr));
  }
  float glint = 0.;
  if (m == 0) {                                                                // chopped carbon fibres: tiny mirrors, each its own way
    float lv = max(0., log2(max(pix*1.1, .001)/.13)), c = .13*exp2(ceil(lv)), far = 1.-smoothstep(1.2, 3.2, lv);
    vec3 g = floor(q/c), l = fract(q/c)-.5, r3 = h33(g+vEx.w*91.), fd = normalize(r3-.5+vRd*.6); l -= (r3.yzx-.5)*.3;
    float ln = length(l-fd*clamp(dot(l, fd), -.34, .34)), dot_ = smoothstep(.20, .07, ln)*step(.50, r3.x);
    vec3 nf = normalize(n+(r3-.5)*.95), h = normalize(v+uSunDir);
    glint = dot_*pow(clamp(dot(nf, h), 0., 1.), 180.)*(.35+.65*far)*.9;
    vec3 rf = envAt(reflect(-v, nf), .25); alb = alb*(.80+.4*vn3(q*2.2)); alb += .045*dot_*far*pow(r3.y, 3.)*rf/(1.+rf); rough += (vn3(q*1.1)-.5)*.10;
  } else if (m == 3) {                                                         // steel: fine turning marks
    float l = vn2(vec2(dot(q, vec3(.3,.8,.52))*22., dot(q, vec3(1.,.1,.2))*1.1)); rough = rough*(.75+.6*l); alb *= .86+.2*l; alb *= 1.-.25*smoothstep(.55,.8,grime);
  } else if (m == 4) {                                                         // brass: rubbed bright on the edges, dull in the corners
    float wear = smoothstep(.42, .62, open+.25*(grime-.5)); alb = mix(alb*vec3(.50,.42,.32), alb*1.12, wear); rough = mix(.46, .2, wear)+.12*(vn3(q*3.)-.5);
  } else if (m == 5) {                                                         // cast: a grainy skin
    vec3 g = vec3(vn3(q*3.1), vn3(q*3.1+9.), vn3(q*3.1+19.))-.5; float kk = 1.-smoothstep(.12, .5, pix); n = normalize(n+g*.22*kk); rough += .06*(1.-kk); alb *= .72+.5*vn3(q*.6)*.7; alb *= 1.-.35*smoothstep(.5,.85,grime);
  } else if (m == 6) {                                                         // board: copper lines under the green
    vec2 u = abs(no.z) > .5 ? q.xy : abs(no.x) > .5 ? q.yz : q.xz; vec2 g = floor(u/1.27), f = fract(u/1.27)-.5; float h = h12(g+vEx.w*50.);
    float ln = h < .4 ? abs(f.x) : h < .8 ? abs(f.y) : abs(f.x+f.y)*.7; float tr = 1.-smoothstep(.10, .16+pix*.5, ln); alb = mix(alb, alb*1.9+.01, tr*.55*(1.-smoothstep(.3,1.2,pix)));
    float pad = step(.88, h)*(1.-smoothstep(.26,.32,length(f))); alb = mix(alb, vec3(.86,.62,.25), pad); metal = pad; rough = mix(rough, .28, pad);
  } else if (m == 7) { n = normalize(n+(vec3(vn3(q*.5),vn3(q*.5+5.),vn3(q*.5+11.))-.5)*.10); }
  else if (m == 2) { n = normalize(n+(vec3(vn3(q*7.),vn3(q*7.+5.),vn3(q*7.+11.))-.5)*.08*(1.-smoothstep(.1,.4,pix))); alb *= .85+.3*grime; }
  // ---- edges: nothing real is quite sharp
  float edge = smoothstep(.56, .70, open);
  if (m <= 2) { n = normalize(mix(n, bent, edge*.35)); alb *= 1.+edge*.22; rough -= edge*.05; }
  // ---- dust of the field
  if (uDust > .001) { float up = clamp(ng.y*.75+.35, 0., 1.), d = smoothstep(.70-uDust*.5, 1.05-uDust*.40, fbm3(q*.33)*.55+vn3(q*1.9)*.22+up*.26+(1.-ao)*.40)*min(1., uDust*2.4);
    alb = mix(alb, uDustCol*(.75+.5*vn3(q*4.)), d*.82); rough = mix(rough, .92, d*.9); metal *= 1.-d; glint *= 1.-d; }
  float vis = sunVis(vW, ng);
  vec3 c = shade(vW, n, ng, v, alb, clamp(rough, .03, 1.), metal, f0, ao, bent, vis, m == 2 || m == 1 ? .06 : 0.);
  c += keyLight(n, v, alb, clamp(rough, .03, 1.), metal, f0, ao);
  c += glint*uSunCol*vis*clamp(dot(ng, uSunDir)*3., 0., 1.)*.55;
  // ---- one part lit up, the others dim
  float fr = pow(1.-clamp(dot(ng, v), 0., 1.), 2.5);
  c = mix(c*vEx.y, c, 0.)+vEx.x*(vec3(1.,.42,.08)*(.10+1.1*fr));
  outC = vec4(haze(c, vW)+burn*vec3(3.2,1.15,.22), 1.);
}`;

export function solidMaterial(shared, own) {
  const m = new ShaderMaterial({ glslVersion: GLSL3, vertexShader: VERT, fragmentShader: FRAG, uniforms: { ...shared, ...own }, side: DoubleSide });
  return m;
}

const DEPTH_VERT = PART_VERT + /* glsl */`
out vec3 vY; uniform float uCutY; uniform vec2 uCutK;
void main(){ vec4 a = cell(0), b = cell(1), c = cell(2); vec4 r = vec4(position*uQ.w+uQ.xyz, 1.); vec3 o = vec3(dot(a, r), dot(b, r), dot(c, r));
  vY = vec3(cell(4).w > .5 ? o.y-uCutY : 1., (o.x+265.)/510., cell(4).w > 1.5 ? uCutK.y : uCutK.x); if (cell(6).z > .5) { gl_Position = vec4(0., 0., 2., 1.); return; } gl_Position = projectionMatrix*viewMatrix*uRoot*vec4(o, 1.); }`;
export function solidDepth(own) {
  return new ShaderMaterial({ glslVersion: GLSL3, vertexShader: DEPTH_VERT, fragmentShader: 'precision highp float; in vec3 vY; out vec4 o; void main(){ if (vY.x < 0. && vY.y < vY.z*1.2-.1) discard; o = vec4(1.); }', uniforms: own, side: DoubleSide });
}

// ---- the clear covers: drawn after everything else, first the far wall, then the near one
const CLEAR = /* glsl */`
precision highp float; precision highp sampler2D;
centroid in vec3 vW, vRest, vObj; centroid in vec3 vN, vNo; flat in vec3 vPd, vPdW, vRdW, vRd; flat in vec4 vCol, vSur, vEx; centroid in float vA;
layout(location=0) out vec4 outC; uniform vec4 uClip; uniform float uDust; uniform vec3 uDustCol;
${NOISE}${LIGHT}${FOG}
void main(){
  if (dot(vW, uClip.xyz) > uClip.w) discard;
  vec3 v = normalize(cameraPosition-vW), ng = normalize(vN); if (!gl_FrontFacing) ng = -ng;
  float ph = dot(vRest, vPd)/.2, fw = fwidth(ph)+1e-4, x = fract(ph)*2.-1., k = 1.-smoothstep(.22,.8,fw);
  vec3 t = vPdW-ng*dot(vPdW, ng); vec3 n = normalize(ng+t*(x*x*x*.5*k+(h11(floor(ph))-.5)*.10*(1.-smoothstep(.3,1.5,fw))+(vn2(vec2(ph*.11,2.))-.5)*.07));
  float nv = clamp(dot(n, v), .03, 1.), F = .045+.955*pow(1.-nv, 5.), rough = mix(.34, .17, k);
  vec3 r = reflect(-v, n), h = normalize(v+uSunDir); float vis = sunVis(vW, ng), a = rough*rough, nl = dot(n, uSunDir);
  vec3 spec = envAt(r, rough)*(F*1.05+.01) + uSunCol*vis*D_GGX(clamp(dot(n,h),0.,1.), a)*V_SM(clamp(nl,0.,1.), nv, a)*PI*clamp(nl,0.,1.)*F_S(vec3(.045), clamp(dot(v,h),0.,1.)) + keyLight(n, v, vec3(0.), rough, 0., vec3(.05), 1.);
  spec = min(spec, vec3(3.));                                                   // no lone sample brighter than the film can take
  float milk = .045+.10*(1.-nv)+.03*(vn2(vec2(ph*.2, 1.))-.5);                      // every layer line scatters a little light
  vec3 body = vCol.rgb*(envAt(n, 1.)*.55+uSunCol*vis*(.18*abs(nl)+.12))*milk;
  float d = uDust > .001 ? smoothstep(.62-uDust*.5, .95-uDust*.35, fbm3(vRest*.09)*.7+vn3(vRest*.6)*.25+clamp(ng.y*.75+.35,0.,1.)*.28)*min(1.,uDust*2.2) : 0.;
  body += uDustCol*(envAt(n,1.)+uSunCol*vis*max(nl,0.))*d*.55;
  float al = clamp(milk*1.1+F*.8+d*.55, 0., 1.);
  outC = vec4(haze(body+spec, vW)*vEx.y+vEx.x*vec3(1.,.42,.08)*(.08+.8*pow(1.-nv,2.)), mix(al*.4, al, vEx.y));
}`;
export function clearMaterial(shared, own, side) {
  return new ShaderMaterial({ glslVersion: GLSL3, vertexShader: VERT, fragmentShader: CLEAR, uniforms: { ...shared, ...own }, side, transparent: true, depthWrite: side === FrontSide, premultipliedAlpha: true, polygonOffset: true, polygonOffsetFactor: .16, polygonOffsetUnits: 3 });
}
