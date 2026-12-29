// Grain simulation (discrete elements) of ONE dart drill, true shape from the STL, turned at a set speed and pushed along its own axis with a set force.
// Grains are balls (fine round the drill, coarser outside), the drill is a signed distance field. Simulated, not measured. SI units.
//   g++ -Ofast -march=native -o drill_dem drill_dem.cpp ;  ./drill_dem key=value ...      (keys and defaults: struct Par)
// Contact: linear spring + damper, Coulomb friction with memory, rolling friction, stickiness as a constant pull Fc = 1.05 * st * d^2 while two grains touch (st: tensile strength of the soil, Rumpf).
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <string>
#include <map>
#include <algorithm>
#include <random>
#include <cstring>
using namespace std; typedef double D; struct V{D x,y,z;};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};} static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};} static inline V operator*(V a,D s){return{a.x*s,a.y*s,a.z*s};}
static inline D dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} static inline D len(V a){return sqrt(dot(a,a));}
map<string,string> A; D par(const char*k,D d){auto i=A.find(k);return i==A.end()?d:atof(i->second.c_str());} string pars(const char*k,const char*d){auto i=A.find(k);return i==A.end()?string(d):i->second;}
const D PI=M_PI, TIP=0.10263;
// ---------------- the drill as a distance field, in its own frame: x along the axis towards the point (metres)
struct Field{ int nx,ny,nz; D h; V o; vector<float> f;
  static D tri(V p,V a,V b,V c){V ab=b-a,ac=c-a,ap=p-a;D d1=dot(ab,ap),d2=dot(ac,ap);if(d1<=0&&d2<=0)return len(ap);V bp=p-b;D d3=dot(ab,bp),d4=dot(ac,bp);if(d3>=0&&d4<=d3)return len(bp);D vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0)return len(ap-ab*(d1/(d1-d3)));V cp=p-c;D d5=dot(ab,cp),d6=dot(ac,cp);if(d6>=0&&d5<=d6)return len(cp);D vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0)return len(ap-ac*(d2/(d2-d6)));D va=d3*d6-d5*d4;if(va<=0&&(d4-d3)>=0&&(d5-d6)>=0){D w=(d4-d3)/((d4-d3)+(d5-d6));return len(p-(b+(c-b)*w));}V n=cross(ab,ac);D l=len(n);return l>0?fabs(dot(n,ap))/l:len(ap);}
  bool load(const char*q){FILE*g=fopen(q,"rb");if(!g)return false;bool ok=fread(&nx,4,3,g)==3&&fread(&h,8,1,g)==1&&fread(&o,sizeof o,1,g)==1;f.resize((size_t)nx*ny*nz);ok=ok&&fread(f.data(),4,f.size(),g)==f.size();fclose(g);return ok;}
  void save(const char*q){FILE*g=fopen(q,"wb");fwrite(&nx,4,3,g);fwrite(&h,8,1,g);fwrite(&o,sizeof o,1,g);fwrite(f.data(),4,f.size(),g);fclose(g);}
  void build(const char*stl){FILE*g=fopen(stl,"rb");char hd[80];unsigned n;if(!g||fread(hd,1,80,g)!=80||fread(&n,4,1,g)!=1){puts("no stl");exit(1);}vector<V> t(3*n);for(unsigned i=0;i<n;i++){float b[12];unsigned short u;if(fread(b,4,12,g)!=12||fread(&u,2,1,g)!=1)exit(1);for(int k=0;k<3;k++)t[3*i+k]={b[3+3*k]*1e-3,b[4+3*k]*1e-3,b[5+3*k]*1e-3};}fclose(g);
    h=0.35e-3;const D B=4.2e-3;o={0.030,-0.0145,-0.0145};nx=(int)((TIP+0.005-o.x)/h);ny=nz=(int)(0.029/h)+1;f.assign((size_t)nx*ny*nz,(float)B);
    for(unsigned i=0;i<n;i++){V a=t[3*i],b=t[3*i+1],c=t[3*i+2];int l[3],u[3];D mn[3]={min({a.x,b.x,c.x}),min({a.y,b.y,c.y}),min({a.z,b.z,c.z})},mx[3]={max({a.x,b.x,c.x}),max({a.y,b.y,c.y}),max({a.z,b.z,c.z})},oo[3]={o.x,o.y,o.z};int N[3]={nx,ny,nz};for(int k=0;k<3;k++){l[k]=max(0,(int)((mn[k]-B-oo[k])/h));u[k]=min(N[k]-1,(int)((mx[k]+B-oo[k])/h)+1);}
      for(int x=l[0];x<=u[0];x++)for(int y=l[1];y<=u[1];y++)for(int z=l[2];z<=u[2];z++){float&q=f[((size_t)x*ny+y)*nz+z];D d=tri({o.x+x*h,o.y+y*h,o.z+z*h},a,b,c);if(d<q)q=(float)d;}}
    vector<vector<D>> cr((size_t)nx*ny);const D j1=1.3e-7,j2=0.7e-7;       // inside or outside: count the walls along z
    for(unsigned i=0;i<n;i++){V a=t[3*i],b=t[3*i+1],c=t[3*i+2];int x0=max(0,(int)((min({a.x,b.x,c.x})-o.x)/h)),x1=min(nx-1,(int)((max({a.x,b.x,c.x})-o.x)/h)+1),y0=max(0,(int)((min({a.y,b.y,c.y})-o.y)/h)),y1=min(ny-1,(int)((max({a.y,b.y,c.y})-o.y)/h)+1);D de=(b.x-a.x)*(c.y-a.y)-(c.x-a.x)*(b.y-a.y);if(fabs(de)<1e-18)continue;
      for(int x=x0;x<=x1;x++)for(int y=y0;y<=y1;y++){D px=o.x+x*h+j1,py=o.y+y*h+j2,u=((px-a.x)*(c.y-a.y)-(c.x-a.x)*(py-a.y))/de,v=((b.x-a.x)*(py-a.y)-(px-a.x)*(b.y-a.y))/de;if(u>=0&&v>=0&&u+v<=1)cr[(size_t)x*ny+y].push_back(a.z+u*(b.z-a.z)+v*(c.z-a.z));}}
    for(int x=0;x<nx;x++)for(int y=0;y<ny;y++){auto&c=cr[(size_t)x*ny+y];sort(c.begin(),c.end());for(int z=0;z<nz;z++){D pz=o.z+z*h;size_t k=lower_bound(c.begin(),c.end(),pz)-c.begin();float&q=f[((size_t)x*ny+y)*nz+z];if(k&1)q=-q;
      D X=o.x+x*h,r=hypot(o.y+y*h,pz);auto cyl=[&](D R,D a,D b){return max(r-R,max(a-X,X-b));};q=min(q,(float)min(cyl(9.3e-3,0.0,38.0e-3),cyl(2.6e-3,0.0,85.0e-3)));}}}      // the hollow for the motor and its shaft is filled: no grain gets there
  void cone(){       // the farmers' cone: 1 cm2, 30 degrees, rod a little thinner; point where the drill's point is
    h=0.35e-3;o={0.030,-0.0145,-0.0145};nx=(int)((TIP+0.005-o.x)/h);ny=nz=(int)(0.029/h)+1;f.assign((size_t)nx*ny*nz,0.0042f);const D r=5.642e-3,l=r/tan(15*PI/180),q=4.8e-3;D px[4]={TIP,TIP-l,TIP-l-0.002,0.0},pr[4]={0,r,q,q};
    for(int x=0;x<nx;x++)for(int y=0;y<ny;y++)for(int z=0;z<nz;z++){D X=o.x+x*h,R=hypot(o.y+y*h,o.z+z*h),b=1;for(int k=0;k<3;k++){D ex=px[k+1]-px[k],er=pr[k+1]-pr[k],t=min(1.0,max(0.0,((X-px[k])*ex+(R-pr[k])*er)/(ex*ex+er*er)));b=min(b,hypot(X-px[k]-t*ex,R-pr[k]-t*er));}
      D lim=X>TIP?-1:X>px[1]?(TIP-X)*r/l:X>px[2]?q+(r-q)*(X-px[2])/(px[1]-px[2]):q;f[((size_t)x*ny+y)*nz+z]=(float)min(R<lim?-b:b,0.0042);}}
  inline D at(D x,D y,D z,V&n)const{D a=(x-o.x)/h,b=(y-o.y)/h,c=(z-o.z)/h;if(a<0||b<0||c<0||a>=nx-1||b>=ny-1||c>=nz-1)return 1;int i=(int)a,j=(int)b,k=(int)c;a-=i;b-=j;c-=k;const float*p=&f[((size_t)i*ny+j)*nz+k];const float*q=p+(size_t)ny*nz;D p00=p[0],p01=p[1],p10=p[nz],p11=p[nz+1],q00=q[0],q01=q[1],q10=q[nz],q11=q[nz+1];
    D c00=p00+(q00-p00)*a,c01=p01+(q01-p01)*a,c10=p10+(q10-p10)*a,c11=p11+(q11-p11)*a,c0=c00+(c10-c00)*b,c1=c01+(c11-c01)*b;
    n={((q00-p00)*(1-b)*(1-c)+(q01-p01)*(1-b)*c+(q10-p10)*b*(1-c)+(q11-p11)*b*c),((c10-c00)*(1-c)+(c11-c01)*c),c1-c0};D l=len(n);if(l>0)n=n*(1/l);return c0+(c1-c0)*c;}
};
// ---------------- grains
int N; vector<V> X,U,W,F,M,Td; vector<D> R,Ms,In; vector<int> st,nb; vector<V> ht; vector<V> X0; D LX,LY; D dt;
D kn0,mu,mur,en,ST,muD,stD; D rmax,rmin,skin;
void neighbours(){ static vector<int> hd,nx; D c=2*rmax+skin; D zt=0; for(auto&p:X)zt=max(zt,p.z); int a=(int)(LX/c)+3,b=(int)(LY/c)+3,d=(int)(zt/c)+3; hd.assign((size_t)a*b*d,-1); nx.resize(N); auto ce=[&](V p,int&i,int&j,int&k){i=min(max((int)(p.x/c)+1,0),a-1);j=min(max((int)(p.y/c)+1,0),b-1);k=min(max((int)(p.z/c)+1,0),d-1);};
  for(int i=0;i<N;i++){int q,r,s;ce(X[i],q,r,s);size_t h=((size_t)q*b+r)*d+s;nx[i]=hd[h];hd[h]=i;}
  static vector<int> s2,n2; static vector<V> h2; s2.assign(N+1,0); n2.clear(); h2.clear(); bool old=(int)st.size()==N+1;
  for(int i=0;i<N;i++){s2[i]=n2.size();int q,r,s;ce(X[i],q,r,s);for(int u=max(q-1,0);u<=min(q+1,a-1);u++)for(int v=max(r-1,0);v<=min(r+1,b-1);v++)for(int w=max(s-1,0);w<=min(s+1,d-1);w++)for(int j=hd[((size_t)u*b+v)*d+w];j>=0;j=nx[j])if(j>i){V e=X[j]-X[i];D m=R[i]+R[j]+skin;if(dot(e,e)<m*m){V t{0,0,0};if(old)for(int k=st[i];k<st[i+1];k++)if(nb[k]==j){t=ht[k];break;}n2.push_back(j);h2.push_back(t);}}}
  s2[N]=n2.size(); st.swap(s2); nb.swap(n2); ht.swap(h2); X0=X; }
bool moved(){D m=0.25*skin*skin;for(int i=0;i<N;i++){V e=X[i]-X0[i];if(dot(e,e)>m)return true;}return false;}
static D zeta; // damping ratio
inline void touch(int i,int j,V n,D ov,D ri,D rj,V&h,D mu_,D mur_,D fc,D me,D k,V vj,V wj,V&Fi,V&Ti,V&Fj,V&Tj){   // n from i to j
  V vr=U[i]-vj+cross(W[i]*ri+wj*rj,n); D vn=dot(vr,n); V vt=vr-n*vn; D fe=k*ov, fn=fe-fc+2*zeta*sqrt(k*me)*vn; D fl=max(0.0,fe+max(0.0,2*zeta*sqrt(k*me)*vn)); D kt=0.8*k;
  h=h-n*dot(h,n); h=h+vt*dt; V ft=h*(-kt)-vt*(2*zeta*sqrt(kt*me)*0.5); D l=len(ft),m=mu_*fl; if(l>m){ft=ft*(l>0?m/l:0);h=ft*(-1/kt);}
  V f=ft-n*fn; Fi=Fi+f; Fj=Fj-f; V t=cross(n,ft); Ti=Ti+t*ri; Tj=Tj+t*rj; V wr=W[i]-wj; D wl=len(wr)+1e-3/ (ri+rj)*2; V rr=wr*(-mur_*(ri*rj/(ri+rj))*fl/wl); Ti=Ti+rr; Tj=Tj-rr; }
struct Drill{ Field f; V p,a,e1,e2; D ph,v,om,Om; V Fs,Ts; V tw; bool on=false; void frame(D th){a={cos(th),0,-sin(th)};e1={0,1,0};e2=cross(a,e1);} } dr;
void forces(bool coh){ const D g=9.81; for(int i=0;i<N;i++){F[i]={0,0,-Ms[i]*g};M[i]={0,0,0};}
  for(int i=0;i<N;i++){V Fi{0,0,0},Ti{0,0,0};const V xi=X[i];const D ri=R[i];for(int k=st[i];k<st[i+1];k++){int j=nb[k];V e=X[j]-xi;D s=ri+R[j],q=dot(e,e);if(q>=s*s){ht[k]={0,0,0};continue;}D l=sqrt(q);V n=e*(1/l);D re=2*ri*R[j]/s;D fc=coh?1.05*ST*4*re*re*0.25*1.0:0;
      touch(i,j,n,s-l,ri,R[j],ht[k],mu,mur,fc,Ms[i]*Ms[j]/(Ms[i]+Ms[j]),kn0*re*2,U[j],W[j],Fi,Ti,F[j],M[j]);}F[i]=F[i]+Fi;M[i]=M[i]+Ti;}
  // walls: stiff planes with friction (no memory), the floor too
  for(int i=0;i<N;i++){D r=R[i];auto w=[&](D ov,V n){if(ov<=0)return;D k=kn0*r*2;D vn=dot(U[i],n);D fn=max(0.0,k*ov+2*zeta*sqrt(k*Ms[i])*vn);V vt=U[i]-n*vn+cross(W[i]*r,n);D l=len(vt)+1e-4;V ft=vt*(-mu*fn/l);F[i]=F[i]+ft-n*fn;M[i]=M[i]+cross(n,ft)*r;};
    w(r-X[i].x,{-1,0,0});w(X[i].x+r-LX,{1,0,0});w(r-X[i].y,{0,-1,0});w(X[i].y+r-LY,{0,1,0});w(r-X[i].z,{0,0,-1});}
  if(dr.on){ dr.Fs={0,0,0};dr.Ts={0,0,0};D c=cos(dr.ph),s=sin(dr.ph);for(int i=0;i<N;i++){V e=X[i]-dr.p;D al=dot(e,dr.a);if(al>R[i]||al<-0.075){continue;}D q1=dot(e,dr.e1),q2=dot(e,dr.e2);if(q1*q1+q2*q2>0.0135*0.0135){Td[i]={0,0,0};continue;}D y=c*q1+s*q2,z=-s*q1+c*q2;V nb_;D d=dr.f.at(TIP+al,y,z,nb_);D ov=R[i]-d;if(ov<=0||d>=1){Td[i]={0,0,0};continue;}
      D n1=c*nb_.y-s*nb_.z,n2=s*nb_.y+c*nb_.z;V n=(dr.a*nb_.x+dr.e1*n1+dr.e2*n2)*-1.0;V ct=X[i]+n*(R[i]-0.5*ov);V rl=ct-dr.p;V vs=dr.a*dr.v+cross(dr.a*dr.om+dr.e1*dr.Om,rl);V Fi{0,0,0},Ti{0,0,0},Fj{0,0,0},Tj{0,0,0};
      touch(i,-1,n,ov,R[i],0,Td[i],muD,0.0,coh?1.05*stD*R[i]*R[i]*4*0.5:0,Ms[i],kn0*R[i]*2,vs,{0,0,0},Fi,Ti,Fj,Tj);F[i]=F[i]+Fi;M[i]=M[i]+Ti;dr.Fs=dr.Fs+Fj;dr.Ts=dr.Ts+cross(rl,Fj);}}
}
void step(bool coh,D drag){ if(moved())neighbours(); forces(coh); for(int i=0;i<N;i++){U[i]=(U[i]+F[i]*(dt/Ms[i]))*drag;W[i]=(W[i]+M[i]*(dt/In[i]))*drag;X[i]=X[i]+U[i]*dt;} }
int main(int c,char**v){ for(int i=1;i<c;i++){string s=v[i];size_t e=s.find('=');if(e!=string::npos)A[s.substr(0,e)]=s.substr(e+1);}
  string sdf=pars("sdf","drill.sdf");if(par("cone",0)>0)dr.f.cone();else if(!dr.f.load(sdf.c_str())){dr.f.build(pars("stl","").c_str());dr.f.save(sdf.c_str());printf("field built %d %d %d\n",dr.f.nx,dr.f.ny,dr.f.nz);}
  D ang=par("angle",45),push=par("push",1.25),rpm=par("rpm",100),d1=par("d",3e-3),Tm=par("time",6.6),wall=par("wall",0.080),under=par("under",0.030),Lm=par("lmax",0.0635);int seed=(int)par("seed",1);string out=pars("out","run"),bed=pars("bed","");
  kn0=par("k",2.0e6);mu=par("mu",0.5);mur=par("mur",0.15);zeta=par("zeta",0.35);ST=par("st",0);muD=par("mudrill",0.35);stD=par("stdrill",0.5*ST);D rho=par("rho",2650),mup=par("muprep",0.2),md=par("mdrill",0.13),hand=par("hand",-1);
  D th=ang*PI/180,th1=max(th,par("angle2",ang)*PI/180);D H=max(Lm*sin(th1),0.02)+under; LX=2*wall+Lm*cos(th);LY=2*wall; V ent{wall,LY/2,H};
  mt19937 g(seed);uniform_real_distribution<D> u(0,1); D dm=par("dmid",1.5)*d1,df=par("dfar",2.7)*d1;
  auto dist=[&](V p){V a{cos(th),0,-sin(th)};V e=p-ent;D s=min(max(dot(e,a),-0.0),Lm);D q=len(e-a*s);if(th1>th){V b{cos(th1),0,-sin(th1)};D s2=min(max(dot(e,b),0.0),Lm);q=min(q,len(e-b*s2));}return q;};
  bool loaded=false; if(bed.size()){FILE*q=fopen(bed.c_str(),"rb");if(q){if(fread(&N,4,1,q)==1){X.resize(N);R.resize(N);loaded=fread(X.data(),sizeof(V),N,q)==(size_t)N&&fread(R.data(),8,N,q)==(size_t)N;}fclose(q);}}
  if(!loaded){ D HF=H*1.10+0.004; D v0=LX*LY*HF*par("fill",0.60),vs=0; while(vs<v0){V p{u(g)*LX,u(g)*LY,u(g)*HF};D q=dist(p);D d=q<par("near",0.024)?d1:q<0.042?dm:df;D pa=pow(d1/d,3);if(u(g)>pa)continue;D r=0.5*d*(0.85+0.3*u(g));X.push_back(p);R.push_back(r);vs+=4.18879*r*r*r*1.0/1.0;} N=X.size(); }
  // (the draw above keeps the solid share even everywhere: chance ~ 1/d^3)
  auto order=[&](){vector<pair<long,int>> o(N);D c=2.2*df;for(int i=0;i<N;i++){long a=(long)(X[i].x/c),b=(long)(X[i].y/c),d=(long)(X[i].z/c);if(b&1)a=999-a;o[i]={(d*1000+b)*1000+a,i};}sort(o.begin(),o.end());vector<V> x(N);vector<D> r(N);for(int i=0;i<N;i++){x[i]=X[o[i].second];r[i]=R[o[i].second];}X.swap(x);R.swap(r);};
  auto alloc=[&](){U.assign(N,{0,0,0});W=U;F=U;M=U;Td=U;Ms.resize(N);In.resize(N);rmax=0;rmin=1;for(int i=0;i<N;i++){Ms[i]=rho*4.18879*R[i]*R[i]*R[i];In[i]=0.4*Ms[i]*R[i]*R[i];rmax=max(rmax,R[i]);rmin=min(rmin,R[i]);}skin=0.35*rmin;st.clear();nb.clear();ht.clear();neighbours();
    D mm=rho*4.18879*rmin*rmin*rmin;dt=par("dtf",0.095)*PI*sqrt(0.5*mm/(kn0*rmin*2));}; order(); alloc();
  D muS=mu,murS=mur; if(!loaded){ mu=mup;mur=0.02; for(int k=0;k<2500;k++){if(moved())neighbours();forces(false);for(int i=0;i<N;i++){D l=len(F[i])+1e-12,m=min(0.04*R[i],l/(kn0*R[i]*8));X[i]=X[i]+F[i]*(m/l);U[i]={0,0,0};W[i]={0,0,0};}for(auto&h:ht)h={0,0,0};}
    int n1=(int)(0.22/dt);for(int k=0;k<n1;k++)step(false,1-min(0.5,dt*25)); // settle
    int m=0;for(int i=0;i<N;i++)if(X[i].z<H-0.0*R[i]){X[m]=X[i];R[m]=R[i];m++;}N=m;X.resize(N);R.resize(N);alloc();n1=(int)(0.04/dt);for(int k=0;k<n1;k++)step(false,1-min(0.5,dt*25));
    if(bed.size()){FILE*q=fopen(bed.c_str(),"wb");fwrite(&N,4,1,q);fwrite(X.data(),sizeof(V),N,q);fwrite(R.data(),8,N,q);fclose(q);} }
  mu=muS;mur=murS; {int n1=(int)(0.04/dt);for(int k=0;k<n1;k++)step(true,1-min(0.5,dt*25));}
  D vol=0;for(int i=0;i<N;i++)if(X[i].z<H-0.02)vol+=4.18879*R[i]*R[i]*R[i]; D dens=vol/(LX*LY*(H-0.02))*rho; vector<V> Xb=X;
  int near=0;for(int i=0;i<N;i++)if(R[i]<0.6*d1)near++;
  printf("%s: %d grains (%d fine), dt %.2e, box %.0f x %.0f x %.0f mm, dry density %.0f\n",out.c_str(),N,near,dt,LX*1e3,LY*1e3,H*1e3,dens);fflush(stdout); if(par("bedonly",0)>0)return 0;
  // the drill starts just above the grains, on its own line
  dr.frame(th);dr.p=ent;dr.ph=0;dr.v=0;dr.om=0;dr.Om=0; { D s=0.012; for(;s>-0.03;s-=0.0002){dr.p=ent+dr.a*s;D c2=1;bool hit=false;for(int i=0;i<N&&!hit;i++){V e=X[i]-dr.p;D al=dot(e,dr.a);if(al>R[i]||al<-0.075)continue;V n;D d=dr.f.at(TIP+al,dot(e,dr.e1),dot(e,dr.e2),n);if(d<R[i])hit=true;}(void)c2;if(!hit)break;} }
  dr.on=true; V p0=dr.p; D L=0,turn=0; FILE*q=fopen((out+".csv").c_str(),"w");fprintf(q,"t_s,turns,depth_along_mm,tip_below_ground_mm,torque_Nm,soil_push_back_N,side_force_N,angle_deg,moment_about_tip_Nm\n");
  D vset=par("vset",0);                  // vset > 0: hardness test, the drill is pressed in at this speed whatever it takes
  // steps of standing up: s1=depth along (m) at which the angle goes to a1 (deg) and so on
  D sa[4]={par("s1",9),par("s2",9),par("s3",9),9},aa[4]={par("a1",0),par("a2",0),par("a3",0),0};int ns=0;bool swing=false;D rate=par("swing",20)*PI/180; D Tq=0,Fa=0,Fl=0,Mm=0;int cn=0;D tn=0.05;D tmax=0; long k=0;D t=0;D Lold=0,tOld=0; D Tpk=0; vector<D> hist;
  for(;t<Tm&&L<Lm;k++,t+=dt){ dr.om=hand*rpm*2*PI/60*min(1.0,t/0.05);D now=th; if(!swing&&ns<3&&L>sa[ns]){swing=true;} dr.Om=0; if(swing){D goal=aa[ns]*PI/180;if(th<goal){dr.Om=rate;}else{swing=false;ns++;}}
    if(swing&&par("stopswing",1)>0)dr.om*=0.15; step(true,1.0); D ax=dot(dr.Fs,dr.a);D T=dot(dr.Ts,dr.a);V fl=dr.Fs-dr.a*ax; Tq+=-T*hand;Fa+=-ax;Fl+=fl.z;Mm+=dot(dr.Ts,dr.e1);cn++;
    if(vset>0)dr.v=vset;else{dr.v+=dt/md*(push+ax-0.5*dr.v);if(L<=0&&dr.v<0)dr.v=0;} dr.p=dr.p+dr.a*(dr.v*dt);L+=dr.v*dt;dr.ph+=dr.om*dt;turn+=fabs(dr.om)*dt/(2*PI); if(dr.Om!=0){th=now+dr.Om*dt;dr.frame(th);} 
    if(t>=tn){tn+=0.05;fprintf(q,"%.3f,%.3f,%.2f,%.2f,%.5f,%.3f,%.3f,%.1f,%.4f\n",t,turn,L*1e3,(H-dr.p.z)*1e3,Tq/cn,Fa/cn,Fl/cn,th*180/PI,Mm/cn);fflush(q);tmax=max(tmax,Tq/cn);Tq=Fa=Fl=Mm=0;cn=0;hist.push_back(L);
      if(!isfinite(L)){puts("BLEW UP");break;} size_t w=(size_t)(1.2/0.05*100/max(rpm,20.0));if(par("stopearly",1)>0&&hist.size()>2*w&&t>2.4&&!swing&&L-hist[hist.size()-1-w]<0.0004)break;} }
  // what happened to the soil: grains above the old ground, and grains near the drill that came up
  D up=0,thr=0;int cu=0;for(int i=0;i<N;i++){D vv=4.18879*R[i]*R[i]*R[i];if(X[i].z>H+R[i]&&Xb[i].z<H-R[i])up+=vv;if(dist(Xb[i])<0.008&&Xb[i].z<H-2*R[i]){V e=X[i]-Xb[i];thr+=-dot(e,dr.a);cu++;}}
  fclose(q); FILE*z=fopen(pars("sum","sum.csv").c_str(),"a");fprintf(z,"%s,%.0f,%.2f,%.0f,%.4f,%.2f,%.2f,%.0f,%.2f,%.0f,%.0f,%d,%.2e,%.0f,%d,%.1f,%.1f,%.2f,%.4f,%.2f,%.2f,%s\n",out.c_str(),ang,push,rpm,d1*1e3,mu,mur,ST,muD,stD,kn0,seed,dt,dens,N,L*1e3,(H-dr.p.z)*1e3,turn,tmax,up/0.6*1e6,cu?thr/cu*1e3:0,pars("note","").c_str());fclose(z);
  printf("%s DONE depth along %.1f mm, tip %.1f mm below, %.2f turns, highest torque %.4f N m, soil lifted %.2f cm3, core soil moved back %.2f mm\n",out.c_str(),L*1e3,(H-dr.p.z)*1e3,turn,tmax,up/0.6*1e6,cu?thr/cu*1e3:0);return 0;}
