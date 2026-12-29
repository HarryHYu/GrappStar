// Method (b): our own elastic-plastic soil program (material point method: MLS-MPM with APIC, quadratic weights). SIMULATED, nothing measured.
// Soil: elastic, then Drucker-Prager with friction angle phi (plane-strain fit to Mohr-Coulomb) and cohesion c, no volume change while it flows, opens in tension beyond a small limit.
// Half of the dart (mirror plane y = 0): one drill, its thread filled with soil (16 mm, last 14.5 mm pointed), half the round belly (r 21 mm), true weight. The rope end moves slowly, the dart is free to slide, lift and tip.
// The drills start in UNHURT soil: what drilling loosens is not in here. Axes: x aft (to the rover), y across, z up, ground z = 0; m, kg, s.
// g++ -O3 -march=native -ffast-math -o mpm mpm.cpp      ./mpm key=value ...   (all keys: see P below)   last line = json
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <map>
#include <string>
#include <algorithm>
#include <chrono>
#include <array>
using namespace std; typedef float R; typedef double D; const D PI = 3.14159265358979;
struct V { R x, y, z; }; static inline V operator+(V a, V b) { return {a.x+b.x,a.y+b.y,a.z+b.z}; } static inline V operator-(V a, V b) { return {a.x-b.x,a.y-b.y,a.z-b.z}; } static inline V operator*(R k, V a) { return {k*a.x,k*a.y,k*a.z}; } static inline R dot(V a, V b) { return a.x*b.x+a.y*b.y+a.z*b.z; } static inline R len(V a) { return sqrtf(dot(a,a)); }
struct Pt { R x[3], v[3], C[9], s[6], ex, kc; };                                   // s: xx yy zz xy xz yz
map<string,D> P = {{"kind",0},{"c",5},{"phi",30},{"gam",16},{"rope",6},{"dx",4},{"mu",.35},{"v",.08},{"way",16},{"w",50},{"d",100},{"rake",90},{"E",0},{"th",49.75},{"lift",0},{"K0",.5},{"ppc",2},{"belly",1},{"tenscut",.5},{"every",1000},{"plane",0},{"tilt",0},{"ring",1},{"ringmm",5},{"in",60},{"grams",100}};
int main(int ac, char** av) {
  for (int i = 1; i < ac; i++) { string a = av[i]; size_t k = a.find('='); string n = a.substr(0,k); if (!P.count(n)) { fprintf(stderr,"unknown key %s\n",n.c_str()); return 1; } P[n] = atof(a.c_str()+k+1); }
  bool one = P["kind"] > 1.5, plate = P["kind"] > .5 && !one; D c = P["c"]*1e3, phi = P["phi"]*PI/180, g = 9.81, rho = P["gam"]*1e3/g, dx = P["dx"]/1e3, mu = P["mu"], v = P["v"], way = P["way"]/1e3, th = P["th"]*PI/180, W2 = P["w"]/2e3, DP = P["d"]/1e3, lift = P["lift"]/1e3;
  D E = P["E"] > 0 ? P["E"]*1e6 : max(2e6, 400*c), nu = .3, K = E/3/(1-2*nu), G = E/2/(1+nu), t = tan(phi), eta = 3*t/sqrt(9+12*t*t), kc = 3*c/sqrt(9+12*t*t), pt = t > .01 ? min(kc/eta, P["tenscut"]*c+1.) : P["tenscut"]*c+1.;
  bool belly = P["belly"] > .5; D rk = P["rake"]*PI/180, cot = 1/tan(rk); D lo[3], hi[3];
  if (!plate) { lo[0]=.010; lo[1]=0; lo[2]=-.092; hi[0]=.235; hi[1]=.092; hi[2]=.052; } else { lo[0]=-.3*DP-.03; lo[1]=0; lo[2]=-1.6*DP; hi[0]=DP*(3.6+cot); hi[1]=W2+1.9*DP; hi[2]=.5*DP; if (P["plane"]>.5) { hi[1]=3*dx; W2=9; } }
  const int pad = 3; int ext[3]={(int)ceil(1.3*way/dx)+1,0,(int)ceil(.012/dx)+1}; int n[3]; D o[3], o0[3]; for (int k=0;k<3;k++) { n[k]=(int)ceil((hi[k]-lo[k])/dx)+2*pad+1+2*ext[k]; o0[k]=o[k]=lo[k]-(pad+ext[k])*dx; }   /* the grid travels with the body, so no soil slips between its points */ int NG = n[0]*n[1]*n[2]; D inv = 1/dx, TH = 2.6*dx;
  D dt = .3*dx/sqrt((K+4*G/3)/rho); long steps = (long)(way/v/dt);
  D in = P["in"]/1e3; if (one) { lo[0]=.025; hi[0]=.205; hi[1]=.076; lo[2]=-.080; hi[2]=.06; for (int k=0;k<3;k++) { n[k]=(int)ceil((hi[k]-lo[k])/dx)+2*pad+1+2*ext[k]; o0[k]=o[k]=lo[k]-(pad+ext[k])*dx; } NG=n[0]*n[1]*n[2]; belly=false; }   // one drill alone, cord on it at the ground, pulled level
  V A = {(R)cos(th),0,(R)-sin(th)}, pv = {.050f,.023f,(R)(.032+lift)}; if (one) pv = {(R)(.08-(.10263-in)*cos(th)),0,(R)((.10263-in)*sin(th))}; const R Ld = .10263f; R snr=sin(rk), csr=cos(rk);
  auto sdf = [&](V p, V& m)->R {
    if (plate) { // blade: front face through the tip (0, -DP); rake < 90 = top leans forward (cuts under the soil when negative)
      R f = (p.x - (R)((p.z+DP)*cot))*snr; R qx = fabsf(f+(R)TH/2)-(R)TH/2, qy = p.y-(R)W2, qz = -p.z-(R)DP;
      if (qx>=qy && qx>=qz) { R s = f > -TH/2 ? 1.f : -1.f; m = {s*snr,0,-s*csr}; return qx; } if (qy>=qz) { m={0,1,0}; return qy; } m={0,0,-1}; return qz; }
    V r = p-pv; R u = dot(r,A); V q = r-u*A; R l = len(q)+1e-9f, rad = .008f*min(1.f,max(.04f,(Ld-u)/.0145f)), d = l-rad; m = (1/l)*q;
    if (Ld-u < .0145f) { m = m+.55f*A; m = (1/len(m))*m; d *= .876f; } if (u-Ld > d) { d = u-Ld; m = A; }
    if (belly) { V b = {0,p.y,p.z-.021f-(R)lift}; R l2 = len(b)+1e-9f, d2 = l2-.021f, e = max(.021f-p.x,p.x-.156f); V m2 = (1/l2)*b; if (e>d2) { d2=e; m2={p.x>.1f?1.f:-1.f,0,0}; } if (d2<d) { d=d2; m=m2; } } return d; };
  D b0=-P["tilt"]*PI/180, bz0=.135*sin(-b0), Cb=cos(b0), Sb=sin(b0);   // tilt: the dart starts with its tail up, nose edge on the ground
  vector<Pt> pts; D h = dx/P["ppc"]; for (D z=-h/2; z>lo[2]; z-=h) for (D x=lo[0]+h/2; x<hi[0]; x+=h) for (D y=h/2; y<hi[1]; y+=h) { V q={(R)x,(R)y,(R)z}, m; if (!plate) { R a=x-(one?.08:.156), b=z-bz0; q={(R)((one?.08:.156)+Cb*a-Sb*b),(R)y,(R)(Sb*a+Cb*b)}; } R ds=sdf(q,m); if (ds < .25*dx) continue; Pt p; p.kc=kc*(!plate && ds<P["ringmm"]/1e3 && q.x>.05 && z<0 && m.y*m.y+m.x*m.x>.02 ? P["ring"] : 1.); for (int k=0;k<3;k++) p.v[k]=0; for (R& a: p.C) a=0; p.x[0]=x; p.x[1]=y; p.x[2]=z; for (R& a: p.s) a=0; p.s[2]=rho*g*z; p.s[0]=p.s[1]=P["K0"]*rho*g*z; p.ex=0; pts.push_back(p); }
  D vol = h*h*h, mp = vol*rho; struct Nd { R v[3], m; }; vector<Nd> gr(NG); size_t Np = pts.size(); auto t0 = chrono::steady_clock::now();
  D bx=0,bz=bz0,bt=b0,ux=0,uz=0,ut=0, M=.2551/2, J=5.4e-4/2, ks=6000, er[2]={cos(P["rope"]*PI/180),sin(P["rope"]*PI/180)}, cg[2]={.0801-.156,.0178+lift}, rp[2]={.004,.018+lift}, X0[3]={.156,0,0}; D w0=0; if (one) { X0[0]=.08; M=P["grams"]/2e3; J=M*2.4e-3; ks=3000; rp[0]=rp[1]=0; cg[0]=(in-.0513)*cos(th); cg[1]=-(in-.0513)*sin(th); } vector<array<D,5>> H; H.reserve(steps);
  auto cell = [&](const Pt& p) { return ((int)((p.x[0]-o[0])*inv)*n[1]+(int)((p.x[1]-o[1])*inv))*n[2]+(int)((p.x[2]-o[2])*inv); };
  const R rinv=inv, k4=-dt*vol*4*inv*inv, rmp=mp, rdx=dx; R lam3=K, G2=2*G;
  for (long it=0; it<steps; it++) {
    o[0]=o0[0]+bx; o[2]=o0[2]+min(max(bz-bz0,-.011),.011);
    if (it%250==0) sort(pts.begin(),pts.end(),[&](const Pt&a,const Pt&b){return cell(a)<cell(b);});
    fill(gr.begin(),gr.end(),Nd{{0,0,0},0});
    for (size_t i=0;i<Np;i++) { Pt& p=pts[i]; int b[3]; R f[3],w[3][3]; for (int k=0;k<3;k++) { R q=(p.x[k]-(R)o[k])*rinv; b[k]=(int)(q-.5f); f[k]=q-b[k]; w[0][k]=.5f*(1.5f-f[k])*(1.5f-f[k]); w[1][k]=.75f-(f[k]-1)*(f[k]-1); w[2][k]=.5f*(f[k]-.5f)*(f[k]-.5f); }
      const R* s=p.s; R a[9]={k4*s[0]+rmp*p.C[0],k4*s[3]+rmp*p.C[1],k4*s[4]+rmp*p.C[2],k4*s[3]+rmp*p.C[3],k4*s[1]+rmp*p.C[4],k4*s[5]+rmp*p.C[5],k4*s[4]+rmp*p.C[6],k4*s[5]+rmp*p.C[7],k4*s[2]+rmp*p.C[8]};
      for (int i1=0;i1<3;i1++) { R d0=(i1-f[0])*rdx; for (int i2=0;i2<3;i2++) { R d1=(i2-f[1])*rdx, ww=w[i1][0]*w[i2][1]; R e0=rmp*p.v[0]+a[0]*d0+a[1]*d1, e1=rmp*p.v[1]+a[3]*d0+a[4]*d1, e2=rmp*p.v[2]+a[6]*d0+a[7]*d1; Nd* q=&gr[((b[0]+i1)*n[1]+b[1]+i2)*n[2]+b[2]];
        for (int i3=0;i3<3;i3++) { R d2=(i3-f[2])*rdx, W=ww*w[i3][2]; q[i3].v[0]+=W*(e0+a[2]*d2); q[i3].v[1]+=W*(e1+a[5]*d2); q[i3].v[2]+=W*(e2+a[8]*d2); q[i3].m+=W*rmp; } } } }
    D Fx=0,Fz=0,Mt=0; R ct=cos(bt), sn=sin(bt);
    for (int I=0;I<n[0];I++) for (int j=0;j<n[1];j++) for (int k=0;k<n[2];k++) { Nd& q=gr[(I*n[1]+j)*n[2]+k]; if (q.m<1e-12f) continue; V u={q.v[0]/q.m,q.v[1]/q.m,(R)(q.v[2]/q.m-dt*g)}; V p={(R)(o[0]+I*dx),(R)(o[1]+j*dx),(R)(o[2]+k*dx)};
      R rx=p.x-X0[0]-bx, rz=p.z-bz; V b={(R)X0[0]+ct*rx-sn*rz,p.y,sn*rx+ct*rz}, m; R d=sdf(b,m);
      if (d<0) { V nw={ct*m.x+sn*m.z,m.y,-sn*m.x+ct*m.z}, ub={(R)(ux+ut*rz),0,(R)(uz-ut*rx)}, vr=u-ub; R vn=dot(vr,nw); if (vn<0) { V tt=vr-vn*nw; R tl=len(tt)+1e-9f; tt=max(0.f,1+(R)mu*vn/tl)*tt; V un=ub+tt; D fx=q.m*(u.x-un.x)/dt, fz=q.m*(u.z-un.z)/dt; Fx+=fx; Fz+=fz; Mt+=fx*rz-fz*rx; u=un; } }
      if (p.x<=lo[0]&&u.x<0) u.x=0; if (p.x>=hi[0]&&u.x>0) u.x=0; if (j<pad) { u.y=0; } if (j==pad) u.y=0; if (j>=n[1]-1-pad&&u.y>0) u.y=0; if (p.z<=lo[2]) u={0,0,0}; q.v[0]=u.x; q.v[1]=u.y; q.v[2]=u.z; }
    // mirror plane: what lies beyond y = 0 is the mirror picture of this side
    for (int I=0;I<n[0];I++) for (int j=1;j<=pad;j++) for (int k=0;k<n[2];k++) { Nd &a=gr[(I*n[1]+pad-j)*n[2]+k]; const Nd &b=gr[(I*n[1]+pad+j)*n[2]+k]; if (a.m>1e-12f&&b.m>1e-12f) { a.v[0]=b.v[0]; a.v[1]=-b.v[1]; a.v[2]=b.v[2]; } }
    for (size_t i=0;i<Np;i++) { Pt& p=pts[i]; int b[3]; R f[3],w[3][3]; for (int k=0;k<3;k++) { R q=(p.x[k]-(R)o[k])*rinv; b[k]=(int)(q-.5f); f[k]=q-b[k]; w[0][k]=.5f*(1.5f-f[k])*(1.5f-f[k]); w[1][k]=.75f-(f[k]-1)*(f[k]-1); w[2][k]=.5f*(f[k]-.5f)*(f[k]-.5f); }
      R nv[3]={0,0,0}, B[9]={0,0,0,0,0,0,0,0,0};
      for (int i1=0;i1<3;i1++) for (int i2=0;i2<3;i2++) { R ww=w[i1][0]*w[i2][1]; const Nd* q=&gr[((b[0]+i1)*n[1]+b[1]+i2)*n[2]+b[2]]; for (int i3=0;i3<3;i3++) { R W=ww*w[i3][2], a=W*q[i3].v[0], c1=W*q[i3].v[1], e=W*q[i3].v[2]; nv[0]+=a; nv[1]+=c1; nv[2]+=e; R d0=i1-f[0], d1=i2-f[1], d2=i3-f[2]; B[0]+=a*d0; B[1]+=a*d1; B[2]+=a*d2; B[3]+=c1*d0; B[4]+=c1*d1; B[5]+=c1*d2; B[6]+=e*d0; B[7]+=e*d1; B[8]+=e*d2; } }
      for (int k=0;k<9;k++) p.C[k]=B[k]*=4*rinv; for (int k=0;k<3;k++) { p.v[k]=nv[k]; p.x[k]+=dt*nv[k]; if (p.x[k]<lo[k]+1e-6) p.x[k]=lo[k]+1e-6; if (p.x[k]>hi[k]) p.x[k]=hi[k]; }
      R dtt=dt, e0=B[0]*dtt,e1=B[4]*dtt,e2=B[8]*dtt,e3=.5f*(B[1]+B[3])*dtt,e4=.5f*(B[2]+B[6])*dtt,e5=.5f*(B[5]+B[7])*dtt, w3=.5f*(B[1]-B[3])*dtt,w4=.5f*(B[2]-B[6])*dtt,w5=.5f*(B[5]-B[7])*dtt; R* s=p.s; R s0=s[0],s1=s[1],s2=s[2],s3=s[3],s4=s[4],s5=s[5];
      s[0]=s0+2*(w3*s3+w4*s4); s[1]=s1+2*(-w3*s3+w5*s5); s[2]=s2-2*(w4*s4+w5*s5); s[3]=s3+w3*(s1-s0)+w4*s5+w5*s4; s[4]=s4+w4*(s2-s0)+w3*s5-w5*s3; s[5]=s5+w5*(s2-s1)-w3*s4-w4*s3;
      R ev=e0+e1+e2, m3=ev/3; if (p.ex>0) { R q=p.ex+ev; ev=min(q,0.f); p.ex=max(q,0.f); } R tr=(s[0]+s[1]+s[2])/3, pr=-tr-lam3*ev; s[0]+=-tr+G2*(e0-m3); s[1]+=-tr+G2*(e1-m3); s[2]+=-tr+G2*(e2-m3); s[3]+=G2*e3; s[4]+=G2*e4; s[5]+=G2*e5;
      if (pr<-(R)pt) { p.ex+=(-(R)pt-pr)/lam3; pr=-pt; } R j=sqrtf(.5f*(s[0]*s[0]+s[1]*s[1]+s[2]*s[2])+s[3]*s[3]+s[4]*s[4]+s[5]*s[5])+1e-9f, ym=max(0.f,(R)(eta*pr)+p.kc); if (j>ym) { R q=ym/j; for (int k=0;k<6;k++) s[k]*=q; } s[0]-=pr; s[1]-=pr; s[2]-=pr; }
    if (plate) { ux=v*min(1.,it/300.); bx+=ux*dt; H.push_back({bx,-2*Fx,0,0,2*Fz}); }
    else { D C=cos(bt),S=sin(bt), rc[2]={C*cg[0]+S*cg[1],-S*cg[0]+C*cg[1]}, rr[2]={C*rp[0]+S*rp[1],-S*rp[0]+C*rp[1]}; D tx=bx+rr[0]-rp[0], tz=bz+rr[1]-rp[1], w=tx*er[0]+tz*er[1]-w0, vr=(ux+ut*rr[1])*er[0]+(uz-ut*rr[0])*er[1], T0=.03, tt=it*dt, pull=tt<T0?0:v*(tt-T0); if (it==0) { w0=w; w=0; } D T=tt<T0?0:max(0.,ks*(pull-w)+6*(v-vr));
      D fx=Fx+T*er[0], fz=Fz+T*er[1]-(one?.006:M)*g, mt=Mt+rr[1]*T*er[0]-rr[0]*T*er[1]+rc[0]*(one?.006:M)*g, mc=mt-(rc[1]*fx-rc[0]*fz), u2=ut+dt*(mc/J-(tt<T0?40:4)*ut), vx=ux+ut*rc[1]+dt*fx/M, vz=uz-ut*rc[0]+dt*fz/M, dmp=1-(tt<T0?40:3)*dt; vx*=dmp; vz*=dmp; ux=vx-u2*rc[1]; uz=vz+u2*rc[0]; ut=u2; bx+=ux*dt; bz+=uz*dt; bt+=ut*dt; H.push_back({w,2*T,bt*180/PI,bz,2*Fz}); }
    if (P["every"]>0 && it%(long)P["every"]==0) { D m=0; int q=min((size_t)200,H.size()); for (int k=0;k<q;k++) m+=H[H.size()-1-k][1]/q; fprintf(stderr,"%ld/%ld way %.2f mm force %.2f N turn %.2f deg tail up %.2f mm %.0f s\n",it,steps,H.back()[0]*1e3,m,H.back()[2],H.back()[3]*1e3,chrono::duration<D>(chrono::steady_clock::now()-t0).count()); }
    if (!(fabs(H.back()[1])<1e6)) { fprintf(stderr,"broke\n"); break; }
  }
  int w=max(5,(int)(.006/dt)); D sm=0, pk=0,pw=0,ptn=0,pl=0; vector<D> at={2,4,6,8,10,12,15}, val(at.size(),-1); for (size_t i=0;i<H.size();i++) { sm+=H[i][1]; if ((int)i>=w) sm-=H[i-w][1]; if ((int)i<w) continue; D f=sm/w; if (f>pk) { pk=f; pw=H[i][0]*1e3; ptn=H[i][2]; pl=H[i][3]*1e3; } for (size_t k=0;k<at.size();k++) if (val[k]<0&&H[i][0]*1e3>=at[k]) val[k]=f; }
  printf("{"); for (auto& q:P) if (q.first!="every") printf("\"%s\": %g, ",q.first.c_str(),q.second); if (P["plane"]>.5) printf("\"per_metre\": %.1f, ",pk/(2*3*dx)); printf("\"peak\": %.3f, \"way_at_peak\": %.2f, \"turn_at_peak\": %.2f, \"tailup_at_peak\": %.2f, \"end\": %.3f, \"way_end\": %.2f, \"turn_end\": %.2f, ",pk,pw,ptn,pl,sm/w,H.back()[0]*1e3,H.back()[2]); for (size_t k=0;k<at.size();k++) printf("\"F%g\": %.3f, ",at[k],val[k]); { D bs[64]={0}; int bn[64]={0}; for (auto& q:H) { int b=(int)(q[0]*1e3); if (q[0]>0&&b<64) { bs[b]+=q[1]; bn[b]++; } } printf("\"per_mm\": ["); int L=min(63,(int)(H.back()[0]*1e3)); for (int b=0;b<L;b++) printf("%s%.2f",b?", ":"",bn[b]?bs[b]/bn[b]:-1.); printf("], "); vector<D> ta(64,0); for (auto& q:H) { int b=(int)(q[0]*1e3); if (q[0]>0&&b<64) ta[b]=q[2]; } printf("\"turn_mm\": ["); for (int b=0;b<L;b++) printf("%s%.1f",b?", ":"",ta[b]); printf("], "); }
  printf("\"grains\": %zu, \"steps\": %ld, \"sec\": %.0f}\n",Np,steps,chrono::duration<D>(chrono::steady_clock::now()-t0).count()); }
