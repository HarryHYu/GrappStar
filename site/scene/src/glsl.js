// The light of the scene, shared by every shader: low sun with soft shadows, a sky that lights from all sides, dark crevices.
export const NOISE = /* glsl */`
float h11(float p){ p = fract(p*.1031); p *= p+33.33; p *= p+p; return fract(p); }
float h12(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec2 h22(vec2 p){ vec3 q = fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q += dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
float h13(vec3 p){ p = fract(p*.1031); p += dot(p, p.zyx+31.32); return fract((p.x+p.y)*p.z); }
vec3 h33(vec3 p){ p = fract(p*vec3(.1031,.1030,.0973)); p += dot(p, p.yxz+33.33); return fract((p.xxy+p.yxx)*p.zyx); }
float vn2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
  return mix(mix(h12(i), h12(i+vec2(1,0)), f.x), mix(h12(i+vec2(0,1)), h12(i+vec2(1,1)), f.x), f.y); }
float vn3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
  return mix(mix(mix(h13(i), h13(i+vec3(1,0,0)), f.x), mix(h13(i+vec3(0,1,0)), h13(i+vec3(1,1,0)), f.x), f.y),
             mix(mix(h13(i+vec3(0,0,1)), h13(i+vec3(1,0,1)), f.x), mix(h13(i+vec3(0,1,1)), h13(i+vec3(1,1,1)), f.x), f.y), f.z); }
float fbm2(vec2 p){ float a = .5, s = 0.; for(int i=0;i<5;i++){ s += a*vn2(p); p = mat2(1.6,1.2,-1.2,1.6)*p+7.3; a *= .5; } return s; }
float fbm3(vec3 p){ float a = .5, s = 0.; for(int i=0;i<4;i++){ s += a*vn3(p); p = p*2.03+vec3(3.1,1.7,5.2); a *= .5; } return s; }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p, vec2(.06711056,.00583715)))); }
`;

export const LIGHT = /* glsl */`
#define PI 3.14159265
uniform samplerCube uEnv; uniform float uEnvLod, uEnvGain; uniform vec2 uEnvTurn;
uniform vec3 uSunDir, uSunCol;
uniform sampler2D uShadow; uniform mat4 uShadowM; uniform vec4 uShadowP;   // x texel, y half angle of the sun in shadow units, z bias, w on
uniform float uPhase, uShadowTaps; uniform vec3 uKeyDir, uKeyCol;
uniform vec3 uCap[12]; uniform vec4 uCapR; uniform vec4 uBoxA, uBoxB;       // simple bodies that darken the ground: capsules of the dart, box of the base

float sunVis(vec3 p, vec3 n){
  if (uShadowP.w < .5) return 1.;
  float nl = clamp(dot(n, uSunDir), 0., 1.);
  vec3 q = (uShadowM*vec4(p + n*(uShadowP.z*(1.2-nl)), 1.)).xyz;
  if (any(lessThan(q, vec3(.002))) || any(greaterThan(q, vec3(.998)))) return 1.;
  float a = (ign(gl_FragCoord.xy)+uPhase)*6.2831853, blk = 0., nb = 0.;
  mat2 R = mat2(cos(a), sin(a), -sin(a), cos(a));
  float wide = uShadowP.y*.06;                                             // look for what stands in the way
  for (int i=0;i<6;i++){ float r = sqrt((float(i)+.5)/6.), t = float(i)*2.39996323; vec2 o = R*vec2(cos(t), sin(t))*r*wide;
    float d = textureLod(uShadow, q.xy+o, 0.).r; if (d < q.z-.0004){ blk += d; nb += 1.; } }
  if (nb < .5) { float d = textureLod(uShadow, q.xy, 0.).r; if (d >= q.z-.0003) return 1.; blk = d; nb = 1.; }
  float pen = clamp((q.z-blk/nb)*uShadowP.y, uShadowP.x*1.1, .03), s = 0., N = uShadowTaps;
  for (int i=0;i<16;i++){ if (float(i) >= N) break; float r = sqrt((float(i)+.5)/N), t = float(i)*2.39996323+1.3; vec2 o = R*vec2(cos(t), sin(t))*r*pen;
    vec2 g = (q.xy+o)/uShadowP.x-.5, f = fract(g); ivec2 k = ivec2(floor(g)); float z = q.z-.0003;                                 // four neighbours, blended
    vec4 v = step(vec4(z), vec4(texelFetch(uShadow, k, 0).r, texelFetch(uShadow, k+ivec2(1,0), 0).r, texelFetch(uShadow, k+ivec2(0,1), 0).r, texelFetch(uShadow, k+ivec2(1,1), 0).r));
    s += mix(mix(v.x, v.y, f.x), mix(v.z, v.w, f.x), f.y); }
  vec2 e = smoothstep(vec2(.5), vec2(.46), abs(q.xy-.5));
  return mix(1., s/N, e.x*e.y);
}
float D_GGX(float nh, float a){ float a2 = a*a, d = nh*nh*(a2-1.)+1.; return a2/(PI*d*d+1e-7); }
float V_SM(float nl, float nv, float a){ float a2 = a*a; return .5/(nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2)+1e-5); }
vec3 F_S(vec3 f0, float vh){ return f0+(clamp(f0.g*28., 0., 1.)-f0)*pow(1.-vh, 5.); }                      // matt soil and grass have next to no shine even at a flat angle
vec2 dfg(float nv, float r){ vec4 x = r*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04); float a = min(x.x*x.x, exp2(-9.28*nv))*x.x+x.y; return vec2(-1.04,1.04)*a+x.zw; }
vec3 envAt(vec3 d, float rough){ float r = clamp(rough, 0., 1.); return textureLod(uEnv, vec3(d.x*uEnvTurn.x-d.z*uEnvTurn.y, d.y, d.x*uEnvTurn.y+d.z*uEnvTurn.x), uEnvLod*r*(2.-r)).rgb*uEnvGain; }       // one baked sky, turned to where the sun of the shot stands

// p, n, v in metres of the world; ao how open the place is; bent where the light comes from
vec3 shade(vec3 p, vec3 n, vec3 ng, vec3 v, vec3 alb, float rough, float metal, vec3 f0d, float ao, vec3 bent, float vis, float wrap){
  float nv = clamp(dot(n, v), .02, 1.), a = max(rough*rough, .0025);
  vec3 f0 = mix(f0d, alb, metal), dif = alb*(1.-metal);
  vec3 h = normalize(v+uSunDir); float nl = dot(n, uSunDir), nh = clamp(dot(n, h), 0., 1.), vh = clamp(dot(v, h), 0., 1.);
  float sunR = 0.0; float nls = clamp(nl, 0., 1.);
  vec3 F = F_S(f0, vh);
  float nlw = clamp((nl+wrap)/(1.+wrap), 0., 1.);
  vec3 sun = uSunCol*vis*((1.-F)*dif*nlw + F*(D_GGX(nh, a)*V_SM(nls, nv, a)*PI)*nls);
  vec3 irr = envAt(normalize(mix(n, bent, .55)), 1.);
  vec3 mb = max(vec3(ao), ((ao*(2.0404*dif-.3324)-4.7951*dif+.6417)*ao+2.7552*dif+.6903)*ao);        // light that finds its way out of a crevice
  vec2 ab = dfg(nv, rough); vec3 Fe = f0*ab.x+ab.y*clamp(f0d.g*28.+metal, 0., 1.), ms = 1.+f0*(1./(ab.x+ab.y)-1.);
  vec3 r = reflect(-v, n); r = normalize(mix(r, n, a*a));
  float hz = clamp(1.+1.2*dot(r, ng), 0., 1.);
  float so = clamp(pow(nv+ao, exp2(-16.*rough-1.))-1.+ao, 0., 1.);
  so *= mix(1., smoothstep(-.35, .55, dot(r, bent)), clamp(1.6-1.6*ao, 0., 1.));
  vec3 amb = dif*irr*mb*(1.-Fe) + envAt(r, rough)*Fe*ms*so*hz*hz;
  return sun+amb;
}
// a second, wide and soft lamp beside the camera, for the machines only: it draws the long highlights on black plastic
vec3 keyLight(vec3 n, vec3 v, vec3 alb, float rough, float metal, vec3 f0d, float ao){
  float a = clamp(rough*rough+.10, 0., 1.), nl = clamp(dot(n, uKeyDir), 0., 1.), nv = clamp(dot(n, v), .02, 1.); vec3 h = normalize(v+uKeyDir), f0 = mix(f0d, alb, metal);
  return uKeyCol*ao*nl*(alb*(1.-metal)*.35+F_S(f0, clamp(dot(v,h),0.,1.))*D_GGX(clamp(dot(n,h),0.,1.), a)*V_SM(nl, nv, a)*PI*1.6);
}
float capAO(vec3 p, vec3 n, vec3 a, vec3 b, float r){ vec3 ba = b-a, pa = p-a; float h = clamp(dot(pa,ba)/dot(ba,ba), 0., 1.); vec3 d = pa-h*ba; float l = length(d); return clamp(1.+dot(n,d)*r*r/(l*l*l), 0., 1.); }
float bodyAO(vec3 p, vec3 n){                                                                            // the sky that dart and base take from the ground
  float o = 1.;
  for (int i=0;i<4;i++) o *= capAO(p, n, uCap[i*2], uCap[i*2+1], uCapR[i]);
  vec2 d = abs(p.xz-uBoxA.xy)-uBoxA.zw; float e = length(max(d, 0.))+min(max(d.x,d.y), 0.);
  o *= mix(1., mix(uBoxB.y, 1., smoothstep(-.06, .16, e)), uBoxB.x);
  return o;
}
`;

export const FOG = /* glsl */`
uniform vec3 uFogCol, uFogSun; uniform float uFogD;
vec3 haze(vec3 c, vec3 p){ vec3 d = p-cameraPosition; float l = length(d); float f = 1.-exp(-l*uFogD); float s = pow(max(dot(d/l, uSunDir), 0.), 6.);
  return mix(c, mix(uFogCol, uFogSun, s), f); }
`;
