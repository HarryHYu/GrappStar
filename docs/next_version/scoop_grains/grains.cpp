// Grain by grain sand (discrete elements), balls with sliding and rolling friction, one stiff body from an STL (free on a line, or moved).
// g++ -O3 -march=native -fopenmp -ffast-math -o grains grains.cpp     ./grains config.txt        units: m, kg, s, N
// Contact: linear spring + damper, sliding spring with Coulomb limit, rolling spring with limit mur*r*Fn. Every pair is worked out from both sides, so no thread waits for another.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <map>
#include <string>
#include <fstream>
#include <sstream>
#include <algorithm>
#include <omp.h>
#include <cstring>
#include <random>
using namespace std; typedef double D; const D PI=3.14159265358979; const int M=26;
struct V{D x,y,z;}; inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};} inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};} inline V operator*(D s,V a){return{s*a.x,s*a.y,s*a.z};}
inline D dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} inline V cr(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} inline D len(V a){return sqrt(dot(a,a));}
map<string,string> C; D num(string k,D d){return C.count(k)?atof(C[k].c_str()):d;} string str(string k,string d){return C.count(k)?C[k]:d;}
struct Hist{V t,r;};
struct Mat{D a[9]; V operator*(V v)const{return{a[0]*v.x+a[1]*v.y+a[2]*v.z,a[3]*v.x+a[4]*v.y+a[5]*v.z,a[6]*v.x+a[7]*v.y+a[8]*v.z};} V T(V v)const{return{a[0]*v.x+a[3]*v.y+a[6]*v.z,a[1]*v.x+a[4]*v.y+a[7]*v.z,a[2]*v.x+a[5]*v.y+a[8]*v.z};}};
struct Q{D w,x,y,z;}; Mat rot(Q q){return{{1-2*(q.y*q.y+q.z*q.z),2*(q.x*q.y-q.w*q.z),2*(q.x*q.z+q.w*q.y),2*(q.x*q.y+q.w*q.z),1-2*(q.x*q.x+q.z*q.z),2*(q.y*q.z-q.w*q.x),2*(q.x*q.z-q.w*q.y),2*(q.y*q.z+q.w*q.x),1-2*(q.x*q.x+q.y*q.y)}};}
// --- distance from a triangle mesh on a grid, body frame
D tri(V p,V a,V b,V c){V ab=b-a,ac=c-a,ap=p-a;D d1=dot(ab,ap),d2=dot(ac,ap);if(d1<=0&&d2<=0)return len(ap);V bp=p-b;D d3=dot(ab,bp),d4=dot(ac,bp);if(d3>=0&&d4<=d3)return len(bp);D vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0)return len(ap-(d1/(d1-d3))*ab);V cp=p-c;D d5=dot(ab,cp),d6=dot(ac,cp);if(d6>=0&&d5<=d6)return len(cp);D vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0)return len(ap-(d2/(d2-d6))*ac);D va=d3*d6-d5*d4;if(va<=0&&(d4-d3)>=0&&(d5-d6)>=0)return len(bp-((d4-d3)/((d4-d3)+(d5-d6)))*(c-b));D s=1/(va+vb+vc);return len(ap-(vb*s)*ab-(vc*s)*ac);}
struct Body{vector<float> g;int nx=0,ny,nz;D h;V o;bool on=false;
 void load(string f,D rmax,D hh){ifstream s(f,ios::binary);char hd[80];s.read(hd,80);unsigned n;s.read((char*)&n,4);vector<V> t;V lo{1e9,1e9,1e9},hi{-1e9,-1e9,-1e9};for(unsigned i=0;i<n;i++){float q[12];unsigned short u;s.read((char*)q,48);s.read((char*)&u,2);for(int k=1;k<4;k++){V v{q[3*k]*1e-3,q[3*k+1]*1e-3,q[3*k+2]*1e-3};t.push_back(v);lo={min(lo.x,v.x),min(lo.y,v.y),min(lo.z,v.z)};hi={max(hi.x,v.x),max(hi.y,v.y),max(hi.z,v.z)};}}
  h=hh;D m=2.2*rmax;o=lo-V{m,m,m};nx=(hi.x-lo.x+2*m)/h+2;ny=(hi.y-lo.y+2*m)/h+2;nz=(hi.z-lo.z+2*m)/h+2;g.assign((size_t)nx*ny*nz,1.f);
  vector<V> c;vector<D> R;for(size_t i=0;i<t.size();i+=3){V q=(1./3)*(t[i]+t[i+1]+t[i+2]);c.push_back(q);R.push_back(max(len(t[i]-q),max(len(t[i+1]-q),len(t[i+2]-q))));}
  #pragma omp parallel for schedule(dynamic)
  for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){V p=o+V{i*h,j*h,k*h};D b=2.2*rmax;for(size_t q=0;q<c.size();q++){V w=p-c[q];D l=b+R[q];if(dot(w,w)<l*l)b=min(b,tri(p,t[3*q],t[3*q+1],t[3*q+2]));}g[i+(size_t)nx*(j+(size_t)ny*k)]=b;}
  on=true;}
 inline bool get(V p,D r,D&d,V&n)const{D a=(p.x-o.x)/h,b=(p.y-o.y)/h,c=(p.z-o.z)/h;if(a<0||b<0||c<0||a>=nx-1||b>=ny-1||c>=nz-1)return false;int i=a,j=b,k=c;a-=i;b-=j;c-=k;const float*q=&g[i+(size_t)nx*(j+(size_t)ny*k)];size_t Y=nx,Z=(size_t)nx*ny;D c00=q[0]*(1-a)+q[1]*a,c10=q[Y]*(1-a)+q[Y+1]*a,c01=q[Z]*(1-a)+q[Z+1]*a,c11=q[Z+Y]*(1-a)+q[Z+Y+1]*a;d=(c00*(1-b)+c10*b)*(1-c)+(c01*(1-b)+c11*b)*c;if(d>=r)return false;
  n.x=((q[1]-q[0])*(1-b)+(q[Y+1]-q[Y])*b)*(1-c)+((q[Z+1]-q[Z])*(1-b)+(q[Z+Y+1]-q[Z+Y])*b)*c;n.y=(c10-c00)*(1-c)+(c11-c01)*c;n.z=(c01*(1-b)+c11*b)-(c00*(1-b)+c10*b);D l=len(n);if(l<1e-12)return false;n=(1/l)*n;return true;}};
int N;vector<V> x,v,w,f,tq,x0;vector<D> r,ms;vector<int> nb,nn;vector<Hist> hi_,hb,hf;vector<char> act;D Lx,Ly;bool perx,pery;
D k0,mu,mur,bet,mub,skin,grav;D Kt=.5,Kr=.25;Body B;
void neigh(){static vector<int> onb,onn;static vector<Hist> oh;onb=nb;onn=nn;oh=hi_;D rm=*max_element(r.begin(),r.end()),cs=2*rm*1.0+skin;D zm=0;for(auto&p:x)zm=max(zm,p.z);int cx=max(1,(int)(Lx/cs)),cy=max(1,(int)(Ly/cs)),cz=max(1,(int)(zm/cs)+1);D ax=Lx/cx,ay=Ly/cy;vector<int> head((size_t)cx*cy*cz,-1),nxt(N);
 auto cell=[&](int i,int&a,int&b,int&c){a=min(cx-1,max(0,(int)(x[i].x/ax)));b=min(cy-1,max(0,(int)(x[i].y/ay)));c=min(cz-1,max(0,(int)(x[i].z/cs)));};
 for(int i=N-1;i>=0;i--){int a,b,c;cell(i,a,b,c);size_t q=a+(size_t)cx*(b+(size_t)cy*c);nxt[i]=head[q];head[q]=i;}
 #pragma omp parallel for schedule(dynamic,512)
 for(int i=0;i<N;i++){int a,b,c,n=0;cell(i,a,b,c);for(int dc=-1;dc<=1;dc++){int cc=c+dc;if(cc<0||cc>=cz)continue;for(int db=-1;db<=1;db++){int bb=b+db;if(pery){if(cy<3&&db>0&&cy<2)continue;bb=(bb+cy)%cy;}else if(bb<0||bb>=cy)continue;for(int da=-1;da<=1;da++){int aa=a+da;if(perx)aa=(aa+cx)%cx;else if(aa<0||aa>=cx)continue;
   for(int j=head[aa+(size_t)cx*(bb+(size_t)cy*cc)];j>=0;j=nxt[j]){if(j==i)continue;V e=x[i]-x[j];if(pery)e.y-=Ly*rint(e.y/Ly);if(perx)e.x-=Lx*rint(e.x/Lx);D l=r[i]+r[j]+skin;if(dot(e,e)<l*l&&n<M){int s=i*M+n;nb[s]=j;hi_[s]={{0,0,0},{0,0,0}};for(int k=0;k<onn[i];k++)if(onb[i*M+k]==j){hi_[s]=oh[i*M+k];break;}n++;}}}}}nn[i]=n;}
 x0=x;}
// one contact seen from grain i. n points to i. vr = speed of i against the other at the contact, wr = rolling speed difference
inline void touch(D dt,D kn,D me,D m_,D mr,D ov,V n,V vr,V wr,D R,Hist&h,V&F,V&T){D vn=dot(vr,n);D Fn=kn*ov-2*bet*sqrt(kn*me)*vn;if(Fn<0)Fn=0;V vt=vr-vn*n;h.t=h.t-dot(h.t,n)*n;h.t=h.t+dt*vt;D kt=Kt*kn;V Ft=(-kt)*h.t-(2*bet*sqrt(kt*me))*vt;D l=len(Ft),lim=m_*Fn;if(l>lim){Ft=(lim/l)*Ft;h.t=(-1/kt)*Ft;}
 h.r=h.r-dot(h.r,n)*n;V wt=wr-dot(wr,n)*n;h.r=h.r+dt*wt;D kr=Kr*kn*R*R;V Mr=(-kr)*h.r;l=len(Mr);lim=mr*R*Fn;if(l>lim){D s=l>0?lim/l:0;Mr=s*Mr;h.r=s*h.r;}F=Fn*n+Ft;T=Mr;}
int main(int ac,char**av){ifstream s(av[1]);string l;while(getline(s,l)){stringstream q(l);string a,b;if(q>>a>>b)C[a]=b;}
 k0=num("k",6e6);mu=num("mu",.5);mur=num("mur",.1);mub=num("mu_body",.3);bet=num("beta",.3);D dt=num("dt",1e-5),T=num("T",1),rho=num("rho",2600);grav=num("g",9.81);perx=num("perx",0);pery=num("pery",1);Lx=num("Lx",.2);Ly=num("Ly",.2);D visc=num("visc",0);skin=num("skin",0);string out=str("out","run");
 if(C.count("in")){ifstream q(str("in",""));q>>N;D a,b;q>>a>>b;x.resize(N);r.resize(N);for(int i=0;i<N;i++)q>>x[i].x>>x[i].y>>x[i].z>>r[i];}
 else{D d=num("d",.003),sp=num("spread",.1),H=num("H",.1);mt19937 g(num("seed",1));uniform_real_distribution<D> u(-1,1);D a=d*(1+sp)*1.03;int nx=Lx/a,ny=Ly/a;D ax=Lx/nx,ay=Ly/ny;D vol=0,need=num("solid",.6)*Lx*Ly*H;for(int k=0;vol<need;k++)for(int j=0;j<ny&&vol<need;j++)for(int i=0;i<nx&&vol<need;i++){D q=d/2*(1+sp*u(g));r.push_back(q);x.push_back({(i+.5+.01*u(g))*ax,(j+.5+.01*u(g))*ay,(k+.55)*a+.01*a*u(g)});vol+=4./3*PI*q*q*q;}N=x.size();}
 v.assign(N,{0,0,0});if(!C.count("in")){mt19937 g(5);uniform_real_distribution<D> u(-.3,.3);for(auto&p:v)p={u(g),u(g),u(g)};}
 w.assign(N,{0,0,0});f=tq=w;ms.resize(N);D rmax=0,rmin=1;for(int i=0;i<N;i++){ms[i]=rho*4/3*PI*r[i]*r[i]*r[i];rmax=max(rmax,r[i]);rmin=min(rmin,r[i]);}if(skin==0)skin=.25*rmax;nb.assign((size_t)N*M,0);hi_.assign((size_t)N*M,{});nn.assign(N,0);hb.assign(N,{});hf.assign(N,{});act.assign(N,1);
 // body
 V X{num("bx",0),num("by",Ly/2),num("bz",0)},U{num("vx",0),num("vy",0),num("vz",0)},W{0,0,0},L{0,0,0};D pit=num("pitch",0)*PI/180;Q q{cos(pit/2),0,sin(pit/2),0};bool freeb=num("free",0);D bm=num("mass",.14);D In[9]={0};if(C.count("stl")){B.load(str("stl",""),rmax,num("sdf",.001));if(freeb){stringstream z(str("inertia",""));string t;int i=0;while(getline(z,t,','))In[i++]=atof(t.c_str());}}
 Mat I{},Ii{};if(freeb){for(int i=0;i<9;i++)I.a[i]=In[i];D*a=I.a;D det=a[0]*(a[4]*a[8]-a[5]*a[7])-a[1]*(a[3]*a[8]-a[5]*a[6])+a[2]*(a[3]*a[7]-a[4]*a[6]);Ii={{(a[4]*a[8]-a[5]*a[7])/det,(a[2]*a[7]-a[1]*a[8])/det,(a[1]*a[5]-a[2]*a[4])/det,(a[5]*a[6]-a[3]*a[8])/det,(a[0]*a[8]-a[2]*a[6])/det,(a[2]*a[3]-a[0]*a[5])/det,(a[3]*a[7]-a[4]*a[6])/det,(a[1]*a[6]-a[0]*a[7])/det,(a[0]*a[4]-a[1]*a[3])/det}};}
 if(num("carve",0)>0&&B.on){Mat R0=rot(q);int k=0;for(int i=0;i<N;i++){D ds;V n;if(B.get(R0.T(x[i]-X),r[i]*.95,ds,n))continue;x[k]=x[i];r[k]=r[i];ms[k]=ms[i];v[k]=v[i];k++;}printf("carved %d\n",N-k);N=k;x.resize(N);r.resize(N);v.resize(N);w.resize(N);f.resize(N);tq.resize(N);ms.resize(N);}
 V eye{num("ex",0),num("ey",0),num("ez",0)};V hand{num("hx",1),num("hy",Ly/2),num("hz",.05)};D hv=num("hv",0),kl=num("kline",3000),L0=0,t0=num("wait",.0);bool haveL=false;D ahead=num("ahead",9),behind=num("behind",9),bstop=num("travel",9);
 D ta=num("tilt",0),tr=num("tilt_rate",0),tup=num("tilt_up",99);
 bool turn=num("norot",0)<1;/*norot 1: balls slide but do not turn, as in the published glass model*/D every=num("every",.01),next=0,snapd=num("snap",0),sn=0;FILE*o=fopen((out+".csv").c_str(),"w");fprintf(o,"t,x,y,z,pitch,Fx,Fy,Fz,line,ekin,ztop\n");D aFx=0,aFy=0,aFz=0,aL=0;long cnt=0;neigh();long reb=0;D wall=omp_get_wtime();long st=0,nst=T/dt;D xs=X.x;
 auto save=[&](string n){FILE*p=fopen(n.c_str(),"w");fprintf(p,"%d %g %g\n",N,Lx,Ly);for(int i=0;i<N;i++)fprintf(p,"%.6g %.6g %.6g %.5g\n",x[i].x,x[i].y,x[i].z,r[i]);fclose(p);};int sk=0;
 for(;st<nst;st++){D t=st*dt;Mat Rm=rot(q);D Fx=0,Fy=0,Fz=0,Tx=0,Ty=0,Tz=0,ek=0,mv=0;bool wn=ahead<9;D th=t<tup?ta+tr*t:ta+tr*tup-tr*(t-tup);th*=PI/180;D gx=grav*sin(th),gz=grav*cos(th);
  #pragma omp parallel for schedule(dynamic,2048) reduction(+:Fx,Fy,Fz,Tx,Ty,Tz)
  for(int i=0;i<N;i++){if(!act[i])continue;V F{ms[i]*gx,0,-ms[i]*gz},T_{0,0,0};if(visc>0)F=F-(visc*ms[i])*v[i];
   for(int k=0,e=nn[i];k<e;k++){int s=i*M+k,j=nb[s];V d=x[i]-x[j];if(pery)d.y-=Ly*rint(d.y/Ly);if(perx)d.x-=Lx*rint(d.x/Lx);D R=r[i]+r[j],q2=dot(d,d);if(q2>=R*R){hi_[s]={{0,0,0},{0,0,0}};continue;}D l=sqrt(q2);V n=(1/l)*d;D ov=R-l;V vr=v[i]-v[j]-cr((r[i]-ov/2)*w[i]+(r[j]-ov/2)*w[j],n);D me=ms[i]*ms[j]/(ms[i]+ms[j]),Re=r[i]*r[j]/R;V a,b;touch(dt,k0*R,me,mu,mur,ov,n,vr,w[i]-w[j],Re,hi_[s],a,b);F=F+a;T_=T_-(r[i]-ov/2)*cr(n,a)+b;}
   if(x[i].z<r[i]){V n{0,0,1},a,b;D ov=r[i]-x[i].z;V vr=v[i]-(r[i]-ov)*cr(w[i],n);touch(dt,2*k0*r[i],ms[i],mu,mur,ov,n,vr,w[i],r[i],hf[i],a,b);F=F+a;T_=T_-(r[i]-ov)*cr(n,a)+b;}else hf[i]={{0,0,0},{0,0,0}};
   if(!perx){D o1=r[i]-x[i].x,o2=x[i].x+r[i]-Lx;if(o1>0)F.x+=2*k0*r[i]*o1-.3*sqrt(2*k0*r[i]*ms[i])*v[i].x;if(o2>0)F.x-=2*k0*r[i]*o2+.3*sqrt(2*k0*r[i]*ms[i])*v[i].x;}
   if(!pery){D o1=r[i]-x[i].y,o2=x[i].y+r[i]-Ly;if(o1>0)F.y+=2*k0*r[i]*o1-.3*sqrt(2*k0*r[i]*ms[i])*v[i].y;if(o2>0)F.y-=2*k0*r[i]*o2+.3*sqrt(2*k0*r[i]*ms[i])*v[i].y;}
   if(B.on){V d=x[i]-X;if(pery)d.y-=Ly*rint(d.y/Ly);D ds;V n;if(B.get(Rm.T(d),r[i],ds,n)){n=Rm*n;D ov=r[i]-ds;V c=d-ds*n;V vb=U+cr(W,c);V vs=v[i]-cr((r[i]-ov)*w[i],n)-vb;V a,b;touch(dt,2*k0*r[i],ms[i],mub,mur,ov,n,vs,w[i]-W,r[i],hb[i],a,b);F=F+a;T_=T_-(r[i]-ov)*cr(n,a)+b;Fx-=a.x;Fy-=a.y;Fz-=a.z;V m=cr(c,a);Tx-=m.x+b.x;Ty-=m.y+b.y;Tz-=m.z+b.z;}else hb[i]={{0,0,0},{0,0,0}};}
   f[i]=F;tq[i]=T_;}
  // line
  V Fl{0,0,0};if(hv!=0){V e=Rm*eye;V p=X+e;hand.x+=dt*(t>t0?hv:0);V d=hand-p;D l=len(d);if(!haveL){L0=l;haveL=true;}if(l>L0){V n=(1/l)*d;V ve=U+cr(W,e);D F=kl*(l-L0)-2*.3*sqrt(kl*bm)*dot(ve-V{hv,0,0},n);if(F<0)F=0;Fl=F*n;V m=cr(e,Fl);Tx+=m.x;Ty+=m.y;Tz+=m.z;}}
  if(freeb){V A=(1/bm)*(V{Fx,Fy,Fz}+Fl);A.z-=grav;U=U+dt*A;X=X+dt*U;L=L+dt*V{Tx,Ty,Tz};W=Rm*(Ii*Rm.T(L));}else X=X+dt*U;
  if(freeb){Q p=q;q.w+=dt*.5*(-W.x*p.x-W.y*p.y-W.z*p.z);q.x+=dt*.5*(W.x*p.w+W.y*p.z-W.z*p.y);q.y+=dt*.5*(W.y*p.w+W.z*p.x-W.x*p.z);q.z+=dt*.5*(W.z*p.w+W.x*p.y-W.y*p.x);D l=sqrt(q.w*q.w+q.x*q.x+q.y*q.y+q.z*q.z);q={q.w/l,q.x/l,q.y/l,q.z/l};}
  #pragma omp parallel for schedule(static) reduction(+:ek) reduction(max:mv)
  for(int i=0;i<N;i++){if(!act[i])continue;v[i]=v[i]+(dt/ms[i])*f[i];if(turn)w[i]=w[i]+(dt/(.4*ms[i]*r[i]*r[i]))*tq[i];x[i]=x[i]+dt*v[i];V d=x[i]-x0[i];mv=max(mv,dot(d,d));ek+=.5*ms[i]*dot(v[i],v[i]);}
  aFx+=Fx;aFy+=Fy;aFz+=Fz;aL+=len(Fl);cnt++;
  if(mv>skin*skin*.25){if(perx||pery)for(int i=0;i<N;i++){if(perx)x[i].x-=Lx*floor(x[i].x/Lx);if(pery)x[i].y-=Ly*floor(x[i].y/Ly);}neigh();reb++;if(wn)for(int i=0;i<N;i++){bool a=x[i].x<X.x+ahead&&x[i].x>X.x-behind;if(!a){v[i]=w[i]={0,0,0};}act[i]=a;}}
  else if(wn&&st%2000==0)for(int i=0;i<N;i++){bool a=x[i].x<X.x+ahead&&x[i].x>X.x-behind;if(!a){v[i]=w[i]={0,0,0};}act[i]=a;}
  if(t>=next){next+=every;D zt=0;for(int i=0;i<N;i+=7)zt+=x[i].z;V a=rot(q)*V{1,0,0};fprintf(o,"%.4f,%.5f,%.5f,%.5f,%.3f,%.4f,%.4f,%.4f,%.4f,%.3g,%.5f\n",t,X.x,X.y,X.z,-asin(max(-1.,min(1.,a.z)))*180/PI*-1,aFx/cnt,aFy/cnt,aFz/cnt,aL/cnt,ek,zt/(N/7));fflush(o);aFx=aFy=aFz=aL=0;cnt=0;if(num("quiet",0)>0&&t>.05&&ek<num("quiet",0))break;if(X.x-xs>bstop)break;}
  if(snapd>0&&X.x-xs>=sn){char z[200];snprintf(z,200,"%s_%03d.txt",out.c_str(),sk++);save(z);FILE*p=fopen((string(z)+".pose").c_str(),"w");fprintf(p,"%g %g %g %g %g %g %g\n",X.x,X.y,X.z,q.w,q.x,q.y,q.z);fclose(p);sn+=snapd;}
 }
 if(C.count("save"))save(str("save",""));D vol=0;for(int i=0;i<N;i++)vol+=4./3*PI*r[i]*r[i]*r[i];D zz=0;vector<D> a;for(auto&p:x)a.push_back(p.z);sort(a.begin(),a.end());zz=a[(size_t)(.995*a.size())];wall=omp_get_wtime()-wall;printf("%s: %d grains, %ld steps, %.0f s, %.1f million grain steps a second, %ld lists, top %.4f, solid %.3f\n",out.c_str(),N,st,wall,N*(double)st/wall/1e6,reb,zz,vol/(Lx*Ly*(zz+rmax*.5)));}
