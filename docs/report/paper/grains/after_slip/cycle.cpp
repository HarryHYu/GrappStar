// Grain simulation: the dart with its two drills is pulled by the rope. Half of the picture is computed (mirror plane y = 0 through the middle of the dart).
// Grains: spheres, linear springs with damping, sliding friction, rolling friction, stickiness (a constant pull between grains that touch, ends when they part by a small gap).
// Units m, kg, s, N. x points along the ground toward the rover, z up, ground at z = 0. usage: hold key=value ...   (see main)
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <map>
#include <string>
#include <algorithm>
#include <random>
using namespace std; typedef double D; struct V { D x, y, z; };
static inline V operator+(V a, V b) { return {a.x+b.x,a.y+b.y,a.z+b.z}; } static inline V operator-(V a, V b) { return {a.x-b.x,a.y-b.y,a.z-b.z}; }
static inline V operator*(V a, D s) { return {a.x*s,a.y*s,a.z*s}; } static inline D dot(V a, V b) { return a.x*b.x+a.y*b.y+a.z*b.z; }
static inline V cross(V a, V b) { return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x}; } static inline D len(V a) { return sqrt(dot(a,a)); }
map<string,string> A; D num(const char*k, D d){ return A.count(k)?atof(A[k].c_str()):d; } string str(const char*k,string d){ return A.count(k)?A[k]:d; }
struct Pair { int j; int on; V t, q; }; int heal=1;            // on: 0 apart, 1 touching, 2 touching since the stickiness began. heal=0: only the contacts of kind 2 stick, broken soil does not stick again
//                       // neighbour, touching?, sliding spring, rolling spring
struct Wall { V t{0,0,0}, q{0,0,0}; };
int N; vector<V> X, U, W, F, M, X0; vector<D> R, Mi; vector<int> P0; vector<Pair> P; vector<Wall> wd, wb, ww[6];
D E, mu, mur, coh, gapf, zeta, dt, muw, cohw; D box[6];
// ---- drill table
int sn[3]; D so[3], sh; vector<float> sd;
bool sdf(V p, D&d, V&g){ D a=(p.x*1e3-so[0])/sh, b=(p.y*1e3-so[1])/sh, c=(p.z*1e3-so[2])/sh; int i=(int)floor(a), j=(int)floor(b), k=(int)floor(c); if(i<0||j<0||k<0||i>=sn[0]-1||j>=sn[1]-1||k>=sn[2]-1) return false;
  a-=i; b-=j; c-=k; const float*s=&sd[(size_t)(i*sn[1]+j)*sn[2]+k]; int J=sn[2], I=sn[1]*sn[2]; D v[8]={s[0],s[1],s[J],s[J+1],s[I],s[I+1],s[I+J],s[I+J+1]};
  D c00=v[0]*(1-c)+v[1]*c, c01=v[2]*(1-c)+v[3]*c, c10=v[4]*(1-c)+v[5]*c, c11=v[6]*(1-c)+v[7]*c; D c0=c00*(1-b)+c01*b, c1=c10*(1-b)+c11*b; d=(c0*(1-a)+c1*a)*1e-3;
  g={c1-c0,(c01-c00)*(1-a)+(c11-c10)*a,((v[1]-v[0])*(1-b)+(v[3]-v[2])*b)*(1-a)+((v[5]-v[4])*(1-b)+(v[7]-v[6])*b)*a}; D l=len(g); if(l<1e-9) return false; g=g*(1/l); return true; }
// one contact of grain i with something hard: normal n (from the hard thing to the grain), overlap o, speed of the hard surface vs. Returns force on the grain
static inline V hard(int i, V n, D o, V vs, Wall&s, D mu_, D c_){ D r=R[i], kn=2*E*r, kt=.5*kn, m=1/Mi[i]; V rel=U[i]-vs+cross(W[i],n*(-r)); D vn=dot(rel,n); D fn=max(0.,kn*o-2*zeta*sqrt(m*kn)*vn), fc=c_*r*r;
  V vt=rel-n*vn; s.t=s.t+vt*dt; s.t=s.t-n*dot(s.t,n); V ft=s.t*(-kt); D l=len(ft), lim=mu_*(fn+fc); if(l>lim&&l>0){ ft=ft*(lim/l); s.t=ft*(-1/kt); }
  V vr=W[i]-n*dot(W[i],n); s.q=s.q+vr*dt; D kr=kt*r*r*.25; V mr=s.q*(-kr); l=len(mr); lim=mur*r*(fn+fc); if(l>lim&&l>0){ mr=mr*(lim/l); s.q=mr*(-1/kr); }
  V f=n*(fn-fc)+ft; F[i]=F[i]+f; M[i]=M[i]+cross(n*(-r),f)+mr; return f; }
void neigh(D skin){ static vector<int> head, nxt; D rm=0; for(D r:R) rm=max(rm,r); D c=2*rm+skin; V lo{1e9,1e9,1e9}, hi{-1e9,-1e9,-1e9}; for(auto&p:X){ lo={min(lo.x,p.x),min(lo.y,p.y),min(lo.z,p.z)}; hi={max(hi.x,p.x),max(hi.y,p.y),max(hi.z,p.z)}; }
  int nx=(int)((hi.x-lo.x)/c)+1, ny=(int)((hi.y-lo.y)/c)+1, nz=(int)((hi.z-lo.z)/c)+1; head.assign((size_t)nx*ny*nz,-1); nxt.assign(N,-1); auto id=[&](V p,int*q){ q[0]=(p.x-lo.x)/c; q[1]=(p.y-lo.y)/c; q[2]=(p.z-lo.z)/c; };
  for(int i=0;i<N;i++){ int q[3]; id(X[i],q); int h=(q[2]*ny+q[1])*nx+q[0]; nxt[i]=head[h]; head[h]=i; }
  vector<Pair> Q; Q.reserve(P.size()+1000); vector<int> Q0(N+1);
  for(int i=0;i<N;i++){ Q0[i]=Q.size(); int q[3]; id(X[i],q); for(int c2=max(0,q[2]-1);c2<=min(nz-1,q[2]+1);c2++) for(int b=max(0,q[1]-1);b<=min(ny-1,q[1]+1);b++) for(int a=max(0,q[0]-1);a<=min(nx-1,q[0]+1);a++)
    for(int j=head[(c2*ny+b)*nx+a];j>=0;j=nxt[j]) if(j>i){ V d=X[j]-X[i]; D s=R[i]+R[j]+skin; if(dot(d,d)<s*s){ Pair p{j,0,{0,0,0},{0,0,0}}; if(!P0.empty()) for(int k=P0[i];k<P0[i+1];k++) if(P[k].j==j){ p=P[k]; break; } Q.push_back(p); } } }
  Q0[N]=Q.size(); P.swap(Q); P0.swap(Q0); }
void grains(){ for(int i=0;i<N;i++){ V xi=X[i], ui=U[i], wi=W[i]; D ri=R[i], mi=1/Mi[i]; V fi{0,0,0}, ti{0,0,0};
  for(int k=P0[i];k<P0[i+1];k++){ Pair&p=P[k]; int j=p.j; V d=X[j]-xi; D s=ri+R[j], l2=dot(d,d); D re=ri*R[j]/s; D g=gapf*s; if(l2>(s+g)*(s+g)||(!p.on&&l2>s*s)){ if(p.on){ p.on=0; p.t=p.q={0,0,0}; } continue; }
    if(!p.on) p.on=1; D l=sqrt(l2), o=s-l; V n=d*(1/l); D kn=4*E*re, kt=.5*kn, me=mi/Mi[j]/(mi+1/Mi[j]); V rel=U[j]-ui-cross(wi*ri+W[j]*R[j],n); D vn=dot(rel,n), fc=(heal||p.on==2)?coh*4*re*re:0, fn=0;
    if(o>0) fn=max(0.,kn*o-2*zeta*sqrt(me*kn)*vn); else fc*=1+o/g;
    V vt=rel-n*vn; p.t=p.t+vt*dt; p.t=p.t-n*dot(p.t,n); V ft=p.t*(-kt); D q=len(ft), lim=mu*(fn+fc); if(q>lim&&q>0){ ft=ft*(lim/q); p.t=ft*(-1/kt); }
    V wr=W[j]-wi; wr=wr-n*dot(wr,n); p.q=p.q+wr*dt; D kr=kt*re*re; V mr=p.q*(-kr); q=len(mr); lim=mur*re*(fn+fc)*2; if(q>lim&&q>0){ mr=mr*(lim/q); p.q=mr*(-1/kr); }
    V f=n*(fn-fc)+ft; fi=fi-f; F[j]=F[j]+f; V tq=cross(n,f); ti=ti-tq*ri-mr; M[j]=M[j]-tq*R[j]+mr; }
  F[i]=F[i]+fi; M[i]=M[i]+ti; } }
void alloc(){ N=X.size(); U.assign(N,{0,0,0}); W=F=M=U; Mi.resize(N); wd.assign(N,Wall()); wb=wd; for(auto&w:ww) w=wd; P.clear(); P0.clear(); }
void load(const char*f){ FILE*h=fopen(f,"rb"); if(!h){ puts("no packing"); exit(1); } int n; if(fread(&n,4,1,h)!=1) exit(1); X.resize(n); R.resize(n); if(fread(X.data(),sizeof(V),n,h)!=(size_t)n||fread(R.data(),8,n,h)!=(size_t)n) exit(1); fclose(h); alloc(); }
void save(const char*f){ FILE*h=fopen(f,"wb"); fwrite(&N,4,1,h); fwrite(X.data(),sizeof(V),N,h); fwrite(R.data(),8,N,h); fclose(h); }
D wallF[6];
void walls(int open, D muf, bool all=false){ static const V n[6]={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}}; for(int k=0;k<6;k++) wallF[k]=0; for(int i=0;i<N;i++){ D c[3]={X[i].x,X[i].y,X[i].z}; for(int k=0;k<6;k++){ if(k==5&&open) continue; D g=(k&1)?box[k]-c[k/2]:c[k/2]-box[k]; D o=R[i]-g; if(o>0){ V f=hard(i,n[k],o,{0,0,0},ww[k][i],(k==2||all)?0:muf,0); wallF[k]+=dot(f,n[k]); } else ww[k][i]=Wall(); } } }
D rho; void masses(){ for(int i=0;i<N;i++) Mi[i]=1/(rho*4./3*M_PI*R[i]*R[i]*R[i]); }
D kick(D gz, D bg, V&vmaxd){ D v2=0; for(int i=0;i<N;i++){ U[i]=U[i]+(F[i]*Mi[i]+V{0,0,-gz}-U[i]*bg)*dt; W[i]=W[i]+(M[i]*(2.5*Mi[i]/(R[i]*R[i]))-W[i]*bg)*dt; X[i]=X[i]+U[i]*dt; D q=dot(U[i],U[i]); if(q>v2) v2=q; F[i]=M[i]={0,0,0}; } return sqrt(v2); }

int main(int c, char**v){ for(int i=1;i<c;i++){ string s=v[i]; size_t e=s.find('='); if(e!=string::npos) A[s.substr(0,e)]=s.substr(e+1); } string mode=str("mode","pull");
  D d=num("d",4)*1e-3; E=num("E",2e6); mu=num("mu",.5); mur=num("mur",.1); coh=0; gapf=num("gap",.002); zeta=num("zeta",.35); rho=num("rho",2650); muw=num("muw",.4); D cohT=num("coh",0); D g=9.81; mt19937 rng((int)num("seed",1)); uniform_real_distribution<D> uu(0,1);
  D rmin=.4*d; D mm=rho*4./3*M_PI*rmin*rmin*rmin; dt=num("safe",.09)*M_PI*sqrt(mm/2/(2*E*rmin)); D skin=.25*d, moved=0; V dum;
  auto step=[&](D gz,D bg){ D vm=kick(gz,bg,dum); moved+=vm*dt; if(moved>skin*.5||P0.empty()){ neigh(skin); moved=0; } };
  if(mode=="pack"){ D Lx=num("Lx",.24), Ly=num("Ly",.111), H=num("H",.105); D s=1.24*d, top=H*1.22; box[0]=0; box[1]=Lx; box[2]=0; box[3]=Ly; box[4]=-H; box[5]=1;
    { D want=Lx*Ly*top*num("fill",.60), hh=2.0*top; int cx=(int)(Lx/(1.2*d)), cy=(int)(Ly/(1.2*d)), cz=(int)(hh/(1.2*d)); vector<vector<int>> G((size_t)cx*cy*cz); long tries=0; D vv=0; while(vv<want&&tries++<400000000L){ D r=d/2*(.8+.4*uu(rng)); V p{r+uu(rng)*(Lx-2*r),r+uu(rng)*(Ly-2*r),r+uu(rng)*(hh-2*r)}; int q[3]={min(cx-1,(int)(p.x/Lx*cx)),min(cy-1,(int)(p.y/Ly*cy)),min(cz-1,(int)(p.z/hh*cz))}; bool ok=true; V w{p.x,p.y,p.z-H};
      for(int a=max(0,q[0]-1);a<=min(cx-1,q[0]+1)&&ok;a++) for(int b=max(0,q[1]-1);b<=min(cy-1,q[1]+1)&&ok;b++) for(int c2=max(0,q[2]-1);c2<=min(cz-1,q[2]+1)&&ok;c2++) for(int j:G[(size_t)(a*cy+b)*cz+c2]) if(len(X[j]-w)<.97*(R[j]+r)){ ok=false; break; } if(ok){ G[(size_t)(q[0]*cy+q[1])*cz+q[2]].push_back(X.size()); X.push_back(w); R.push_back(r); vv+=4./3*M_PI*r*r*r; } } }      // grains at random places, not in rows (rows hold too much)
    alloc(); masses(); for(auto&u:U) u={(uu(rng)-.5)*.3,(uu(rng)-.5)*.3,-.1}; X0=X; mu=num("mup",.3); mur=num("murp",0); neigh(skin); D Tt=num("T",.5); for(D t=0;t<Tt;t+=dt){ grains(); walls(1,.3); step(g,t>.6*Tt?40:1); }
    vector<V> x; vector<D> r; for(int i=0;i<N;i++) if(X[i].z<=0-R[i]*.3){ x.push_back(X[i]); r.push_back(R[i]); }
    vector<int> o(x.size()); for(size_t i=0;i<o.size();i++) o[i]=i; D q=2.5*d; sort(o.begin(),o.end(),[&](int a,int b){ auto K=[&](int i){ return tuple<int,int,int,D>((x[i].z+H)/q,x[i].y/q,x[i].x/q,x[i].x); }; return K(a)<K(b); }); X.clear(); R.clear(); for(int i:o){ X.push_back(x[i]); R.push_back(r[i]); } N=X.size(); save(str("out","pack.bin").c_str());
    D vol=0; for(int i=0;i<N;i++) if(X[i].z<-.02&&X[i].z>-H+.02&&X[i].x>.02&&X[i].x<Lx-.02&&X[i].y>.02&&X[i].y<Ly-.02) vol+=4./3*M_PI*pow(R[i],3); printf("grains %d solid share %.3f dt %.2e\n",N,vol/((Lx-.04)*(Ly-.04)*(H-.04)),dt); return 0; }
  if(mode=="tri"){ // squeeze a cube: side pressure s3 held, top pushed down. gives the friction angle and the cohesion of the grain mix
    D L=num("L",14)*d, s=1.24*d, s3=num("s3",1000), rate=num("rate",.5), end=num("end",.25); box[0]=box[2]=box[4]=0; box[1]=box[3]=L; box[5]=L*1.5; { D hh=L*2.1; box[5]=hh; int cx=(int)(L/(1.2*d)), cz=(int)(hh/(1.2*d)); vector<vector<int>> G(cx*cx*cz); long tries=0; while((D)X.size()*M_PI/6*d*d*d*1.04<L*L*L*.60&&tries++<40000000){ D r=d/2*(.8+.4*uu(rng)); V p{r+uu(rng)*(L-2*r),r+uu(rng)*(L-2*r),r+uu(rng)*(hh-2*r)}; int q[3]={min(cx-1,(int)(p.x/L*cx)),min(cx-1,(int)(p.y/L*cx)),min(cz-1,(int)(p.z/hh*cz))}; bool ok=true;
      for(int a=max(0,q[0]-1);a<=min(cx-1,q[0]+1)&&ok;a++) for(int b=max(0,q[1]-1);b<=min(cx-1,q[1]+1)&&ok;b++) for(int c2=max(0,q[2]-1);c2<=min(cz-1,q[2]+1)&&ok;c2++) for(int j:G[(a*cx+b)*cz+c2]) if(len(X[j]-p)<.97*(R[j]+r)){ ok=false; break; } if(ok){ G[(q[0]*cx+q[1])*cz+q[2]].push_back(X.size()); X.push_back(p); R.push_back(r); } } }      // grains at random places
    
    alloc(); masses(); X0=X; D keep=mu, keepr=mur; mu=num("mup",.3); mur=0; neigh(skin); D t=0, mass=0; for(int i=0;i<N;i++) mass+=1/Mi[i]; const D num_gain=num("gain",.4); D ks=2*E*d/2*(L*L/(d*d)); auto servo=[&](int k,D want){ D q=wallF[k]-want; D dx=q/ks*num_gain; dx=max(-.4*dt,min(.4*dt,dx)); if(wallF[k]<.3*want) dx=-.25*dt; box[k]+=dx; };
    D Tc=num("Tc",.25); int n=0; for(;t<Tc;t+=dt){ grains(); walls(0,0,true); D lx=box[1],ly=box[3],lz=box[5]; servo(1,s3*ly*lz); servo(3,s3*lx*lz); servo(5,s3*lx*ly); step(0,t<.1?5:30); }
    mu=keep; mur=keepr; coh=cohT; for(t=0;t<.04;t+=dt){ grains(); walls(0,0,true); D lx=box[1],ly=box[3],lz=box[5]; servo(1,s3*ly*lz); servo(3,s3*lx*lz); servo(5,s3*lx*ly); step(0,20); }
    D z0=box[5], vol=0, best=0, sum=0, avg=0; int na=0; for(int i=0;i<N;i++) vol+=4./3*M_PI*pow(R[i],3); D por=vol/(box[1]*box[3]*box[5]); D a1=0, a3=0, late3=0, b3=1; int k1=0; for(t=0;(z0-box[5])/z0<end;t+=dt){ grains(); walls(0,0,true); D lx=box[1],ly=box[3],lz=box[5]; servo(1,s3*ly*lz); servo(3,s3*lx*lz); box[5]-=rate*z0*min(1.,t/.01)*dt; a1+=.5*(wallF[5]+wallF[4])/(lx*ly); a3+=.25*((wallF[0]+wallF[1])/(ly*lz)+(wallF[2]+wallF[3])/(lx*lz)); k1++; step(0,0); if(++n%400==0){ D s1=a1/k1, s3m=a3/k1, e=(z0-box[5])/z0; a1=a3=0; k1=0; if(s1-s3m>best){ best=s1-s3m; b3=s3m; } if(e>.6*end){ avg+=s1; late3+=s3m; na++; } if(num("show",0)) printf("%.4f %.1f %.4f\n",e,s1,vol/(lx*ly*lz)); } }
    printf("tri s3 %.0f coh %.0f mu %.2f mur %.2f d %.1f N %d share %.3f peak s3 %.0f s1 %.0f late s3 %.0f s1 %.0f\n",s3,cohT,mu,mur,d*1e3,N,por,b3,best+b3,late3/na,avg/na); return 0; }
  // ---------------------------------------------------------------- pull
  load(str("pack","pack.bin").c_str()); D Lx=num("Lx",.24), Ly=num("Ly",.111), H=num("H",.105), xo=num("xoff",0); box[0]=xo; box[1]=xo+Lx; box[2]=0; box[3]=Ly; box[4]=-H-.3*d; box[5]=1; for(auto&p:X) p.z-=.3*d, p.x+=xo; masses();   // tops of the upper grains then lie at the ground line
  { FILE*h=fopen(str("sdf","drill.sdf").c_str(),"rb"); if(!h||fread(sn,4,3,h)!=3||fread(so,8,3,h)!=3||fread(&sh,8,1,h)!=1) exit(1); sd.resize((size_t)sn[0]*sn[1]*sn[2]); if(fread(sd.data(),4,sd.size(),h)!=sd.size()) exit(1); fclose(h); }
  D an=num("angle",50)*M_PI/180, up=num("rope",5)*M_PI/180, part=num("part",1), spin=num("rpm",0)*2*M_PI/60, vel=num("v",.05), way=num("way",.026), kr=num("krope",5e4); int body=num("body",1), lock=num("lock",0); D m=num("m",.2551), I=m*.16*.16/12*1.1; D cb=num("cohwall",.5);
  D trad=num("trad",12.5)*1e-3, tal=num("tal",8)*1e-3; V piv{num("pivx",50)*1e-3,num("pivy",23)*1e-3,.032}, cg{.0801,0,.0178}, rope{num("ropex",160)*1e-3,0,num("ropez",18)*1e-3}; D L=num("tip",102.63)*1e-3, s0=piv.z/sin(an), in=(L-s0)*part; D shift=(L-s0)*(1-part), shv=0; heal=num("heal",1);       // half in: the same drill pushed back along its own axis, so that only its point part is in the ground
  V ax{cos(an),0,-sin(an)}, ez{sin(an),0,cos(an)};                                                        // drill frame: x along the drill, y, z
  V pos=cg; D th=0, vx=0, vz=0, om=0, sp=0, spv=0; D grow=num("grow0",-.0035); bool wbody=false;                                          // dart: place of its middle, nose-up angle about y
  { vector<V> x; vector<D> r; for(int i=0;i<N;i++){ V p=X[i]-piv; V q{dot(p,ax)+shift,p.y,dot(p,ez)}; D dd; V gg; if(sdf(q,dd,gg)&&dd<0) continue; x.push_back(X[i]); r.push_back(R[i]); } X=x; R=r; alloc(); masses(); }
  neigh(skin); X0=X; V Fd, Fb; D Td, Tb, Ts; 
  auto dart=[&](){ Fd=Fb={0,0,0}; Td=Tb=Ts=0; D co=cos(th), si=sin(th); auto toB=[&](V p){ p=p-pos; return V{p.x*co-p.z*si,p.y,p.x*si+p.z*co}; }; auto toW=[&](V p){ return V{p.x*co+p.z*si,p.y,-p.x*si+p.z*co}; };   // turn about +y by th: nose (at small x) goes up
    V pv=piv-cg; D cs=cos(sp), ss=sin(sp); V axw=toW(ax);
    for(int i=0;i<N;i++){ if(X[i].z<-.09&&0) continue; V b=toB(X[i]); V p=b-pv; D ly_=p.y; D al=dot(p,ax)+shift; D lz_=dot(p,ez); D rr=R[i]; if(al>tal&&al<L+rr&&ly_*ly_+lz_*lz_<(trad+rr)*(trad+rr)){ V q{al,ly_*cs+lz_*ss,-ly_*ss+lz_*cs}; D dd; V gg; 
          if(sdf(q,dd,gg)){ dd-=grow; D o=rr-dd; if(o>0){ V n1{gg.x,gg.y*cs-gg.z*ss,gg.y*ss+gg.z*cs}; V nb=ax*n1.x+V{0,n1.y,0}+ez*n1.z; V n=toW(nb); V cpt=X[i]-n*(rr-o); V rc=cpt-pos; V vs=V{vx,0,vz}+cross(V{0,om,0},rc)+cross(axw*spv,toW(b-pv-ax*(al-shift))-n*(rr-o))-axw*shv; V f=hard(i,n,o,vs,wd[i],muw,coh*cb); Fd=Fd-f; V tq=cross(rc,f*-1.); Td+=tq.y; Ts+=dot(cross(toW(b-pv-ax*(al-shift))-n*(rr-o),f*-1.),axw); } else if(wd[i].t.x!=0) wd[i]=Wall(); } }
      if(wbody&&X[i].z>-.02){ V r0=b; D bx=r0.x+cg.x, by=r0.y, bz=r0.z+cg.z; D rad=hypot(by,bz-.021); if(rad<1e-9) continue; V n; D dd; D e0=.021-bx, e1=bx-.156, er=rad-.021; if(e0>0||e1>0){ D ex=max(e0,e1), e2=max(er,0.); D l=hypot(ex,e2); dd=l; n={(e1>e0?1:-1)*ex/l,by/rad*e2/l,(bz-.021)/rad*e2/l}; } else { dd=er; n={0,by/rad,(bz-.021)/rad}; if(er<0&&max(e0,e1)>er){ dd=max(e0,e1); n={e1>e0?1.:-1.,0,0}; } }
          D o=rr-dd; if(o>0){ n=toW(n); V rc=X[i]-n*(rr-o)-pos; V vs=V{vx,0,vz}+cross(V{0,om,0},rc); V f=hard(i,n,o,vs,wb[i],muw,coh*cb); Fb=Fb-f; Tb+=cross(rc,f*-1.).y; } else if(wb[i].t.x!=0) wb[i]=Wall(); } } };
  V rb=rope-cg; D T=0, Tdam=2*.7*sqrt(kr*m), th0=0; string outn=str("out","run"); string snap=str("snap",""); auto ropept=[&](){ D co=cos(th), si=sin(th); return pos+V{rb.x*co+rb.z*si,0,-rb.x*si+rb.z*co}; };
  auto shot=[&](const char*w){ if(snap.empty()) return; char b[300]; snprintf(b,300,"%s_%s.txt",snap.c_str(),w); FILE*h=fopen(b,"w"); fprintf(h,"# %.5f %.5f %.5f %.5f\n",pos.x,pos.z,th,shift); for(int i=0;i<N;i++) fprintf(h,"%.5f %.5f %.5f %.5f %.5f %.5f %.5f\n",X[i].x,X[i].y,X[i].z,R[i],X0[i].x,X0[i].y,X0[i].z); fclose(h); };
  D press=num("press",10), va=num("va",.3); auto fresh=[&](){ for(int i=0;i<N;i++){ wd[i]=Wall(); wb[i]=Wall(); } vx=vz=om=0; spv=shv=0; };
  // put the dart down flat with its middle at x0, press it to the ground with at most `press` newton, then screw the drills in along themselves as deep as pr (1 = all the way), one pitch of 12 mm a turn
  auto drillin=[&](D x0, D pr){ fresh(); th=0; pos={x0,0,cg.z+.045}; shift=L-s0; grow=0; wbody=true; D end=(L-s0)*(1-pr), tq=0, t=0, Fa=0; int n=0; for(;;t+=dt){ grains(); walls(1,mu); dart(); D dn=-2*(Fb.z+Fd.z); (void)dn; D up_=2*Fb.z; vz=pos.z<=cg.z?0:(up_<press?-.4*min(1.,(press-up_)/press*2):(up_>2*press?.03:0)); if(pos.z<cg.z+.045&&vz>0&&pos.z>cg.z+.04) vz=0;
      bool down=t>.03&&(vz==0||fabs(vz)<.1||pos.z<=cg.z); static bool go; if(t==0) go=false; if(down) go=true; if(go&&shift>end){ shv=-va; spv=-2*M_PI*va/.012; Fa+=2*dot(Fd,ax); tq+=Ts; n++; } else { shv=spv=0; } pos.z+=vz*dt; shift=max(end,shift+shv*dt); sp+=spv*dt; if(go&&shift<=end){ shv=spv=0; th0+=dt; if(th0>.03){ th0=0; break; } } step(g,3); if(t>1.2) break; }
      vz=0; printf("drilled in: body %.1f mm above the first ground, shift left %.1f mm, mean push along the drills %.2f N, torque %.4f\n",(pos.z-cg.z)*1e3,shift*1e3,n?Fa/n:0,n?tq/n:0); };
  D peak=0; // one pull. stop: end when the pull (mean over 1 mm) has fallen by this share under the highest one
  auto pullit=[&](const char*tag, D stop, D ww){ string f_=outn+tag+".csv"; FILE*o=fopen(f_.c_str(),"w"); fprintf(o,"way_mm,rope_N,drill_x_N,drill_z_N,body_x_N,body_z_N,pitch_deg,lift_mm,turn_Nm_per_drill,time_s\n"); D acc[9]={0}; int na=0; D nextp=0, s=0, pull=0, Ts0=num("Ts",.04); peak=0; vector<D> last; V r00; D zz=pos.z; fresh(); D stp=num("steplen",0)*1e-3, pau=num("pause",0), slack=num("slack",0)*1e-3, told=0, wait=0; bool rel=false;
    for(D t=-Ts0;;t+=dt){ grains(); walls(1,mu); dart(); V rp=ropept(); if(t<0) r00=rp; V e{cos(up),0,sin(up)}; V dv=rp-r00; s=dot(dv,e); V vr=V{vx,0,vz}+cross(V{0,om,0},rp-pos); D vs=dot(vr,e); D vp=t>0?vel*min(1.,t/.02):0;
      if(stp>0&&t>0){ if(wait>0){ wait-=dt; vp=0; if(slack>0&&rel){ vp=-vel; if(pull<told-slack) { rel=false; } if(!rel) vp=0; } } else if(pull-told>stp){ told=pull; wait=pau; rel=true; vp=0; } }
      pull+=vp*dt; T=t>0?max(0.,kr*(pull-s)+Tdam*(vp-vs)):0; if(t>0&&pull-s<=0) T=0;
      V f=(Fd+Fb)*2.+V{0,0,-m*g}+e*T; D tq=2*(Td+Tb)+cross(rp-pos,e*T).y; D gd=t<0?60:3; vx+=(f.x/m-gd*vx)*dt; vz+=(f.z/m-gd*vz)*dt; if(!lock) om+=(tq/I-gd*om)*dt; if(t<-.6*Ts0){ vx=0; om=0; } pos.x+=vx*dt; pos.z+=vz*dt; th+=om*dt;
      if(!isfinite(T)||!isfinite(pos.x)){ puts("BLOWN UP"); exit(1); }
      D q[9]={T,2*Fd.x,2*Fd.z,2*Fb.x,2*Fb.z,th*180/M_PI,(pos.z-zz)*1e3,Ts,t}; for(int k=0;k<9;k++) acc[k]+=q[k]; na++; step(g,t<0?10:0);
      if(t>=0&&s*1e3>=nextp){ fprintf(o,"%.3f",s*1e3); for(int k=0;k<9;k++) fprintf(o,",%.4f",acc[k]/na); fprintf(o,"\n"); last.push_back(acc[0]/na); for(D&a:acc) a=0; na=0; nextp+=.1; int n=last.size(); if(n>=10){ D a=0; for(int k=n-10;k<n;k++) a+=last[k]/10; if(s>.002) peak=max(peak,a); if(stop>0&&s>.003&&peak>num("floor",0)&&a<(1-stop)*peak) break; } }
      if(s>=ww||t>ww/vel*2.5+(stp>0?ww/stp*pau:0)||fabs(th)>1.05) break; }
    fclose(o); printf("pull%s: way %.1f mm highest(1 mm mean) %.2f N nose up %.1f deg point moved x %.1f z %.1f\n",tag,s*1e3,peak,th*180/M_PI,(pos.x-cg.x)*1e3,(pos.z-zz)*1e3); };
  D Tg=num("Tg",.06); int first=num("first",0);       // first=0: the drills stand in untouched soil. 1: they were screwed in
  if(first==0){ for(D t=0;t<Tg;t+=dt){ grow=num("grow0",-.0035)*max(0.,1-t/(Tg*.7)); grains(); walls(1,mu); dart(); step(g,20); } grow=0; }
  coh=cohT; if(first==1){ for(D t=0;t<.02;t+=dt){ grains(); walls(1,mu); step(g,20); } }
  for(auto&p:P) if(p.on) p.on=2; X0=X; wbody=true; if(first==1) drillin(cg.x,part);
  for(D t=0;t<.005;t+=dt){ grains(); walls(1,mu); dart(); vx=vz=om=0; step(g,20); } if(first==0) for(auto&p:P) if(p.on) p.on=2;
  shot("a"); pullit("_1",num("stop",0),way); shot("b"); if(num("cycles",2)<2) return 0;
  D xm=pos.x; { D want=num("move",-1); D x1=want>=0?cg.x+want*1e-3:xm; for(D t=0;t<.06;t+=dt){ grains(); walls(1,mu); step(g,10); } printf("second place: %.1f mm from the first\n",(x1-cg.x)*1e3); drillin(x1,num("part2",1)); } shot("c"); pullit("_2",0,num("way2",.022)); shot("d"); return 0; }
