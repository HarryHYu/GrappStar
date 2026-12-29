// Grain by grain sand (discrete elements): docs/next_version/scoop_grains/grains.cpp, with three things added for the anchor heads: several free bodies at once, each on its own line to one hand; moisture (a constant pull between grains that touch, fading over a small gap); any starting pose.
// g++ -O3 -march=native -fopenmp -ffast-math -o heads heads.cpp     ./heads config.txt        units: m, kg, s, N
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
#include <array>
using namespace std; typedef double D; const D PI=3.14159265358979; const int M=56;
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
int N;vector<V> x,v,w,f,tq,x0;vector<D> r,ms;vector<int> nb,nn;vector<Hist> hi_,hb,hf;vector<char> act,on;D Lx,Ly;bool perx,pery;
D k0,mu,mur,bet,mub,skin,grav;D Kt=.5,Kr=.25;Body B;
void neigh(){static vector<int> onb,onn;static vector<Hist> oh;if(onb.size()!=nb.size()){onb.resize(nb.size());oh.resize(hi_.size());}onb.swap(nb);oh.swap(hi_);onn=nn;D rm=*max_element(r.begin(),r.end()),cs=2*rm*1.0+skin;D zm=0;for(auto&p:x)zm=max(zm,p.z);int cx=max(1,(int)(Lx/cs)),cy=max(1,(int)(Ly/cs)),cz=max(1,(int)(zm/cs)+1);D ax=Lx/cx,ay=Ly/cy;vector<int> head((size_t)cx*cy*cz,-1),nxt(N);
 auto cell=[&](int i,int&a,int&b,int&c){a=min(cx-1,max(0,(int)(x[i].x/ax)));b=min(cy-1,max(0,(int)(x[i].y/ay)));c=min(cz-1,max(0,(int)(x[i].z/cs)));};
 for(int i=N-1;i>=0;i--){int a,b,c;cell(i,a,b,c);size_t q=a+(size_t)cx*(b+(size_t)cy*c);nxt[i]=head[q];head[q]=i;}
 #pragma omp parallel for schedule(dynamic,512)
 for(int i=0;i<N;i++){if(!act[i]){nn[i]=0;continue;}int a,b,c,n=0;cell(i,a,b,c);for(int dc=-1;dc<=1;dc++){int cc=c+dc;if(cc<0||cc>=cz)continue;for(int db=-1;db<=1;db++){int bb=b+db;if(pery){if(cy<3&&db>0&&cy<2)continue;bb=(bb+cy)%cy;}else if(bb<0||bb>=cy)continue;for(int da=-1;da<=1;da++){int aa=a+da;if(perx)aa=(aa+cx)%cx;else if(aa<0||aa>=cx)continue;
   for(int j=head[aa+(size_t)cx*(bb+(size_t)cy*cc)];j>=0;j=nxt[j]){if(j==i)continue;V e=x[i]-x[j];if(pery)e.y-=Ly*rint(e.y/Ly);if(perx)e.x-=Lx*rint(e.x/Lx);D l=r[i]+r[j]+skin;if(dot(e,e)<l*l&&n<M){int s=i*M+n;nb[s]=j;hi_[s]={{0,0,0},{0,0,0}};for(int k=0;k<onn[i];k++)if(onb[i*M+k]==j){hi_[s]=oh[i*M+k];break;}n++;}}}}}nn[i]=n;}
 x0=x;
 #pragma omp parallel for schedule(static)
 for(int i=0;i<N;i++)for(int k=0;k<nn[i];k++)on[i*M+k]=1;}
// one contact seen from grain i. n points to i. vr = speed of i against the other at the contact, wr = rolling speed difference
inline void touch(D dt,D kn,D me,D m_,D mr,D ov,V n,V vr,V wr,D R,Hist&h,V&F,V&T,D stick=0){D vn=dot(vr,n);D Fn=kn*ov-2*bet*sqrt(kn*me)*vn;if(Fn<0)Fn=0;/*moist: friction limit counts the full squeeze Fn, the pull comes off at the end*/V vt=vr-vn*n;h.t=h.t-dot(h.t,n)*n;h.t=h.t+dt*vt;D kt=Kt*kn;V Ft=(-kt)*h.t-(2*bet*sqrt(kt*me))*vt;D l=len(Ft),lim=m_*Fn;if(l>lim){Ft=(lim/l)*Ft;h.t=(-1/kt)*Ft;}
 h.r=h.r-dot(h.r,n)*n;V wt=wr-dot(wr,n)*n;h.r=h.r+dt*wt;D kr=Kr*kn*R*R;V Mr=(-kr)*h.r;l=len(Mr);lim=mr*R*Fn;if(l>lim){D s=l>0?lim/l:0;Mr=s*Mr;h.r=s*h.r;}F=(Fn-stick)*n+Ft;T=Mr;}
int main(int ac,char**av){ifstream s(av[1]);string l;while(getline(s,l)){stringstream q(l);string a,b;if(q>>a>>b)C[a]=b;}
 k0=num("k",6e6);mu=num("mu",.5);mur=num("mur",.1);mub=num("mu_body",.3);bet=num("beta",.3);D dt=num("dt",1e-5),T=num("T",1),rho=num("rho",2600);grav=num("g",9.81);perx=num("perx",0);pery=num("pery",1);Lx=num("Lx",.2);Ly=num("Ly",.2);D visc=num("visc",0);skin=num("skin",0);string out=str("out","run");
 if(C.count("in")){ifstream q(str("in",""));q>>N;D a,b;q>>a>>b;Lx=a;Ly=b;x.resize(N);r.resize(N);for(int i=0;i<N;i++)q>>x[i].x>>x[i].y>>x[i].z>>r[i];D c=.02;vector<pair<long,int>> o(N);for(int i=0;i<N;i++){long a=x[i].x/c,b=x[i].y/c,e=x[i].z/c;o[i]={((a*1000+b)*100+e),i};}sort(o.begin(),o.end());vector<V> y=x;vector<D> z=r;for(int i=0;i<N;i++){x[i]=y[o[i].second];r[i]=z[o[i].second];}}
 else{D d=num("d",.003),sp=num("spread",.1),H=num("H",.1);mt19937 g(num("seed",1));uniform_real_distribution<D> u(-1,1);D a=d*(1+sp)*1.03;int nx=Lx/a,ny=Ly/a;D ax=Lx/nx,ay=Ly/ny;D vol=0,need=num("solid",.6)*Lx*Ly*H;for(int k=0;vol<need;k++)for(int j=0;j<ny&&vol<need;j++)for(int i=0;i<nx&&vol<need;i++){D q=d/2*(1+sp*u(g));r.push_back(q);x.push_back({(i+.5+.01*u(g))*ax,(j+.5+.01*u(g))*ay,(k+.55)*a+.01*a*u(g)});vol+=4./3*PI*q*q*q;}N=x.size();}
 v.assign(N,{0,0,0});if(!C.count("in")){mt19937 g(5);uniform_real_distribution<D> u(-.3,.3);for(auto&p:v)p={u(g),u(g),u(g)};}
 w.assign(N,{0,0,0});f=tq=w;ms.resize(N);D rmax=0,rmin=1;for(int i=0;i<N;i++){ms[i]=rho*4/3*PI*r[i]*r[i]*r[i];rmax=max(rmax,r[i]);rmin=min(rmin,r[i]);}if(skin==0)skin=.25*rmax;nb.assign((size_t)N*M,0);on.assign((size_t)N*M,1);hi_.assign((size_t)N*M,{});nn.assign(N,0);hb.assign(N,{});hf.assign(N,{});act.assign(N,1);
 // bodies: number n; per body b0_stl, b0_x .. b0_z (centre of mass), b0_roll/pitch/yaw (degrees), b0_mass, b0_inertia, b0_eye (x,y,z)
 int nB=num("bodies",0);struct Bd{Body B;V X,U{0,0,0},W{0,0,0},L{0,0,0},eye;Q q;Mat I,Ii;D m,L0=0,F=0,sF=0;vector<Hist> hb;vector<char> near;D R2=0;V hand;};vector<Bd> A(nB);
 auto nums=[&](string k){vector<D> r;stringstream z(str(k,""));string t;while(getline(z,t,','))r.push_back(atof(t.c_str()));return r;};auto mul=[](Q a,Q b){return Q{a.w*b.w-a.x*b.x-a.y*b.y-a.z*b.z,a.w*b.x+a.x*b.w+a.y*b.z-a.z*b.y,a.w*b.y-a.x*b.z+a.y*b.w+a.z*b.x,a.w*b.z+a.x*b.y-a.y*b.x+a.z*b.w};};
 for(int b=0;b<nB;b++){Bd&o=A[b];string p="b"+to_string(b)+"_";o.B.load(str(p+"stl",""),rmax,num("sdf",.0015));o.X={num(p+"x",0),num(p+"y",Ly/2),num(p+"z",0)};D c=PI/360;D ro=c*num(p+"roll",0),pi_=c*num(p+"pitch",0),ya=c*num(p+"yaw",0);o.q=mul(mul(Q{cos(ya),0,0,sin(ya)},Q{cos(pi_),0,sin(pi_),0}),Q{cos(ro),sin(ro),0,0});o.m=num(p+"mass",.08);auto in=nums(p+"inertia"),ey=nums(p+"eye");for(int i=0;i<9;i++)o.I.a[i]=in[i];o.eye={ey[0],ey[1],ey[2]};
  D*a=o.I.a;D det=a[0]*(a[4]*a[8]-a[5]*a[7])-a[1]*(a[3]*a[8]-a[5]*a[6])+a[2]*(a[3]*a[7]-a[4]*a[6]);o.Ii={{(a[4]*a[8]-a[5]*a[7])/det,(a[2]*a[7]-a[1]*a[8])/det,(a[1]*a[5]-a[2]*a[4])/det,(a[5]*a[6]-a[3]*a[8])/det,(a[0]*a[8]-a[2]*a[6])/det,(a[2]*a[3]-a[0]*a[5])/det,(a[3]*a[7]-a[4]*a[6])/det,(a[1]*a[6]-a[0]*a[7])/det,(a[0]*a[4]-a[1]*a[3])/det}};}
 if(nB){int k=0;for(int i=0;i<N;i++){bool hit=false;for(auto&o:A){D ds;V n;if(o.B.get(rot(o.q).T(x[i]-o.X),r[i]*.92,ds,n))hit=true;}if(hit)continue;x[k]=x[i];r[k]=r[i];ms[k]=ms[i];v[k]=v[i];k++;}printf("carved %d\n",N-k);N=k;x.resize(N);r.resize(N);v.resize(N);w.resize(N);f.resize(N);tq.resize(N);ms.resize(N);}
 for(auto&o:A){o.hb.assign(N,{});o.near.assign(N,0);D a=max(fabs(o.B.o.x),fabs(o.B.o.x+o.B.nx*o.B.h)),b=max(fabs(o.B.o.y),fabs(o.B.o.y+o.B.ny*o.B.h)),c=max(fabs(o.B.o.z),fabs(o.B.o.z+o.B.nz*o.B.h));o.R2=a*a+b*b+c*c;}
 D coh=num("bond",0),gap=num("gap",.03);/*bond: pull between two touching grains, N, for grains of the size d; goes with radius squared so that the cohesion of the soil stays the same; gap: fades to nothing over this part of a radius*/D dref=num("d",.008);auto stick=[&](D ra,D rb,D ov){if(coh<=0)return 0.;D R=2*ra*rb/(ra+rb);D q=R/(dref/2);D F=coh*q*q;D g=gap*R;return ov>=0?F:(ov>-g?F*(1+ov/g):0.);};D cohb=num("bond_body",0.3);/*soil sticks to plastic with this share*/
 bool plane=num("plane",0)>0;/*may only pitch: cannot tip over or swing aside, like a head with a roll bar and two lines*/
 D ang=num("rope",7)*PI/180,rl=num("rope_len",1.2),hv=num("hv",0),kl=num("kline",3000),t0=num("wait",.2),bstop=num("travel",9),ahead=num("ahead",9),behind=num("behind",9),aside=num("aside",9);
 D ta=0,tr=0,tup=99;
 bool turn=num("norot",0)<1;/*norot 1: balls slide but do not turn, as in the published glass model*/D every=num("every",.01),next=0,snapd=num("snap",0),sn=0;FILE*o=fopen((out+".csv").c_str(),"w");fprintf(o,"t");for(int b=0;b<nB;b++)fprintf(o,",x%d,y%d,z%d,ex%d,ez%d,pitch%d,roll%d,line%d",b,b,b,b,b,b,b,b);fprintf(o,",ekin\n");long cnt=0;neigh();long reb=0;D wall=omp_get_wtime();long st=0,nst=T/dt;D xs=0;for(auto&o:A)xs+=o.X.x/nB;D mx=xs;
 auto save=[&](string n){FILE*p=fopen(n.c_str(),"w");fprintf(p,"%d %g %g\n",N,Lx,Ly);for(int i=0;i<N;i++)fprintf(p,"%.6g %.6g %.6g %.5g\n",x[i].x,x[i].y,x[i].z,r[i]);fclose(p);};int sk=0;
 if(num("frozen",0)>0){}
 vector<array<D,6>> sum(nB);
 for(;st<nst;st++){D t=st*dt;D ek=0,mv=0;bool wn=ahead<9;vector<Mat> Rm(nB);for(int b=0;b<nB;b++)Rm[b]=rot(A[b].q);D S[24]={0};
  #pragma omp parallel for schedule(dynamic,2048) reduction(+:S[:24])
  for(int i=0;i<N;i++){if(!act[i])continue;V F{0,0,-ms[i]*grav},T_{0,0,0};if(visc>0)F=F-(visc*ms[i])*v[i];
   for(int k=0,e=nn[i];k<e;k++){int s=i*M+k,j=nb[s];V d=x[i]-x[j];if(pery)d.y-=Ly*rint(d.y/Ly);if(perx)d.x-=Lx*rint(d.x/Lx);D R=r[i]+r[j],q2=dot(d,d);if(q2>=R*R){if(on[s]){hi_[s]={{0,0,0},{0,0,0}};on[s]=0;}if(coh>0){D l=sqrt(q2),f_=stick(r[i],r[j],R-l);if(f_>0)F=F-(f_/l)*d;}continue;}D l=sqrt(q2);on[s]=1;V n=(1/l)*d;D ov=R-l;V vr=v[i]-v[j]-cr((r[i]-ov/2)*w[i]+(r[j]-ov/2)*w[j],n);D me=ms[i]*ms[j]/(ms[i]+ms[j]),Re=r[i]*r[j]/R;V a,b;touch(dt,k0*R,me,mu,mur,ov,n,vr,w[i]-w[j],Re,hi_[s],a,b,stick(r[i],r[j],ov));F=F+a;T_=T_-(r[i]-ov/2)*cr(n,a)+b;}
   if(x[i].z<r[i]){V n{0,0,1},a,b;D ov=r[i]-x[i].z;V vr=v[i]-(r[i]-ov)*cr(w[i],n);touch(dt,2*k0*r[i],ms[i],mu,mur,ov,n,vr,w[i],r[i],hf[i],a,b);F=F+a;T_=T_-(r[i]-ov)*cr(n,a)+b;}
   if(!perx){D o1=r[i]-x[i].x,o2=x[i].x+r[i]-Lx;if(o1>0)F.x+=2*k0*r[i]*o1-.3*sqrt(2*k0*r[i]*ms[i])*v[i].x;if(o2>0)F.x-=2*k0*r[i]*o2+.3*sqrt(2*k0*r[i]*ms[i])*v[i].x;}
   if(!pery){D o1=r[i]-x[i].y,o2=x[i].y+r[i]-Ly;if(o1>0)F.y+=2*k0*r[i]*o1-.3*sqrt(2*k0*r[i]*ms[i])*v[i].y;if(o2>0)F.y-=2*k0*r[i]*o2+.3*sqrt(2*k0*r[i]*ms[i])*v[i].y;}
   for(int c_=0;c_<nB;c_++){Bd&o=A[c_];V d=x[i]-o.X;D ds;V n;if(dot(d,d)<o.R2&&o.B.get(Rm[c_].T(d),r[i],ds,n)){n=Rm[c_]*n;o.near[i]=1;D ov=r[i]-ds;V c=d-ds*n;V vb=o.U+cr(o.W,c);V vs=v[i]-cr((r[i]-ov)*w[i],n)-vb;V a,b;touch(dt,2*k0*r[i],ms[i],mub,mur,ov,n,vs,w[i]-o.W,r[i],o.hb[i],a,b,cohb*stick(r[i],r[i],ov));F=F+a;T_=T_-(r[i]-ov)*cr(n,a)+b;D*s=S+6*c_;s[0]-=a.x;s[1]-=a.y;s[2]-=a.z;V m_=cr(c,a);s[3]-=m_.x+b.x;s[4]-=m_.y+b.y;s[5]-=m_.z+b.z;}else if(o.near[i]){o.hb[i]={{0,0,0},{0,0,0}};o.near[i]=0;}}
   f[i]=F;tq[i]=T_;}
  // lines and bodies: every eye has its own line to one hand, far ahead, so that the line rises by the angle `rope`
  mx=0;for(int b=0;b<nB;b++){Bd&o=A[b];D*s=S+6*b;V e=Rm[b]*o.eye;V p=o.X+e;if(st==0){o.hand=p+V{rl*cos(ang),0,rl*sin(ang)};o.L0=rl;}if(t>t0)o.hand.x+=dt*hv*min(1.,(t-t0)/.05);V d=o.hand-p;D l=len(d);V Fl{0,0,0};D F=0;if(l>o.L0&&t>t0){V n=(1/l)*d;V ve=o.U+cr(o.W,e);F=kl*(l-o.L0)-2*.3*sqrt(kl*o.m)*dot(ve-V{hv,0,0},n);if(F<0)F=0;Fl=F*n;}o.F=F;o.sF+=F;V m=cr(e,Fl);
   V a_=(1/o.m)*(V{s[0],s[1],s[2]}+Fl);a_.z-=grav;o.U=o.U+dt*a_;o.X=o.X+dt*o.U;o.L=o.L+dt*(V{s[3],s[4],s[5]}+m);if(plane){o.L.x=o.L.z=0;o.U.y=0;}o.W=Rm[b]*(o.Ii*Rm[b].T(o.L));V W=o.W;Q p_=o.q,&q=o.q;q.w+=dt*.5*(-W.x*p_.x-W.y*p_.y-W.z*p_.z);q.x+=dt*.5*(W.x*p_.w+W.y*p_.z-W.z*p_.y);q.y+=dt*.5*(W.y*p_.w+W.z*p_.x-W.x*p_.z);q.z+=dt*.5*(W.z*p_.w+W.x*p_.y-W.y*p_.x);D k=sqrt(q.w*q.w+q.x*q.x+q.y*q.y+q.z*q.z);q={q.w/k,q.x/k,q.y/k,q.z/k};mx+=o.X.x/nB;}
  #pragma omp parallel for schedule(static) reduction(+:ek) reduction(max:mv)
  for(int i=0;i<N;i++){if(!act[i])continue;v[i]=v[i]+(dt/ms[i])*f[i];if(turn)w[i]=w[i]+(dt/(.4*ms[i]*r[i]*r[i]))*tq[i];x[i]=x[i]+dt*v[i];V d=x[i]-x0[i];mv=max(mv,dot(d,d));ek+=.5*ms[i]*dot(v[i],v[i]);}
  cnt++;
  bool far_=wn&&st%1500==0;if(mv>skin*skin*.25||far_){if(perx||pery)for(int i=0;i<N;i++){if(perx)x[i].x-=Lx*floor(x[i].x/Lx);if(pery)x[i].y-=Ly*floor(x[i].y/Ly);}
   if(wn){
   #pragma omp parallel for schedule(static)
   for(int i=0;i<N;i++){bool a=x[i].x<mx+ahead&&x[i].x>mx-behind&&fabs(x[i].y-Ly/2)<aside;if(!a)v[i]=w[i]={0,0,0};act[i]=a;}}
   neigh();reb++;}
  if(t>=next){next+=every;fprintf(o,"%.4f",t);for(int b=0;b<nB;b++){Bd&q=A[b];Mat R=rot(q.q);V a=R*V{1,0,0},u=R*V{0,1,0},c=R*V{0,0,1},e=q.X+R*q.eye;fprintf(o,",%.5f,%.5f,%.5f,%.5f,%.5f,%.2f,%.2f,%.4f",q.X.x,q.X.y,q.X.z,e.x,e.z,-asin(max(-1.,min(1.,a.z)))*180/PI,atan2(u.z,c.z)*180/PI,q.sF/cnt);q.sF=0;}fprintf(o,",%.3g\n",ek);fflush(o);cnt=0;if(num("quiet",0)>0&&t>.05&&ek<num("quiet",0))break;if(nB&&mx-xs>bstop)break;}
  if(snapd>0&&mx-xs>=sn){char z[300];snprintf(z,300,"%s_%03d.txt",out.c_str(),sk++);save(z);FILE*p=fopen((string(z)+".pose").c_str(),"w");for(auto&o:A)fprintf(p,"%g %g %g %g %g %g %g\n",o.X.x,o.X.y,o.X.z,o.q.w,o.q.x,o.q.y,o.q.z);fclose(p);sn+=snapd;}
 }
 if(C.count("save"))save(str("save",""));D vol=0;for(int i=0;i<N;i++)vol+=4./3*PI*r[i]*r[i]*r[i];D zz=0;vector<D> a;for(auto&p:x)a.push_back(p.z);sort(a.begin(),a.end());zz=a[(size_t)(.995*a.size())];wall=omp_get_wtime()-wall;printf("%s: %d grains, %ld steps, %.0f s, %.1f million grain steps a second (all grains counted), %ld lists, top %.4f, solid %.3f\n",out.c_str(),N,st,wall,N*(double)st/wall/1e6,reb,zz,vol/(Lx*Ly*(zz+rmax*.5)));}
