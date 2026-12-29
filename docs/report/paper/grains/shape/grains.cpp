// Soft spheres (linear spring and dashpot, friction with a tangential spring, rolling resistance, optional cohesion) and one rigid drill given as a distance table.
// g++ -O3 -march=native -ffast-math -o grains grains.cpp
//   grains bed  out.bed  dfine=2.0 seed=1            lets a bed settle
//   grains drill in.bed table.sdf out_prefix key=value ...   turns the drill in at 45 degrees with a set push, then pulls it horizontally
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <map>
#include <algorithm>
#include <cstdint>
struct V{double x,y,z;}; static inline V operator+(V a,V b){return {a.x+b.x,a.y+b.y,a.z+b.z};} static inline V operator-(V a,V b){return {a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V operator*(double s,V a){return {s*a.x,s*a.y,s*a.z};} static inline double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} static inline double nrm(V a){return std::sqrt(dot(a,a));}
std::map<std::string,double> P={{"kn",600},{"kt",420},{"mu",0.6},{"muw",0.4},{"mur",0.2},{"rest",0.3},{"rho",2600},{"coh",0},{"dt",2.2e-5},{"g",9.81},
 {"R",0.09},{"H",0.065},{"dfine",2.0e-3},{"seed",1},{"rpm",100},{"push",1.3},{"turns",6},{"maxdepth",45e-3},{"vpull",0.01},{"pull",7e-3},{"weight",1.2},{"meff",0.03},{"cdamp",1.0},{"lean",45},{"tstall",0.087},{"dirn",1}};
struct Sys{
  int n=0; std::vector<V> x,v,w,f,t,x0; std::vector<double> r,m;
  std::vector<int> start,nb; std::vector<V> xi; double skin=0.7e-3,time=0; int builds=0;
  void forces_zero(){ double g=P["g"]; for(int i=0;i<n;i++){f[i]={0,0,-m[i]*g}; t[i]={0,0,0};} }
  void build(){
    double rmin=1e9,rmax=0; for(double q:r){rmin=std::min(rmin,q); rmax=std::max(rmax,q);}
    double cs=2.0*rmin+skin; V lo={1e9,1e9,1e9},hi={-1e9,-1e9,-1e9};
    for(auto&p:x){lo.x=std::min(lo.x,p.x);lo.y=std::min(lo.y,p.y);lo.z=std::min(lo.z,p.z);hi.x=std::max(hi.x,p.x);hi.y=std::max(hi.y,p.y);hi.z=std::max(hi.z,p.z);}
    int nx=int((hi.x-lo.x)/cs)+1,ny=int((hi.y-lo.y)/cs)+1,nz=int((hi.z-lo.z)/cs)+1;
    std::vector<int> head((size_t)nx*ny*nz,-1),next(n);
    for(int i=0;i<n;i++){size_t c=(size_t(int((x[i].x-lo.x)/cs))*ny+int((x[i].y-lo.y)/cs))*nz+int((x[i].z-lo.z)/cs); next[i]=head[c]; head[c]=i;}
    static std::vector<int> ostart,onb; static std::vector<V> oxi; bool had=!start.empty(); if(had){ ostart.swap(start); onb.swap(nb); oxi.swap(xi); }
    start.assign(n+1,0); nb.clear(); xi.clear();
    for(int i=0;i<n;i++){                       // a pair is found by its larger grain
      double reach=2*r[i]+skin; int ax=int((x[i].x-lo.x)/cs),ay=int((x[i].y-lo.y)/cs),az=int((x[i].z-lo.z)/cs),k=int(reach/cs)+1;
      for(int a=std::max(0,ax-k);a<=std::min(nx-1,ax+k);a++) for(int b=std::max(0,ay-k);b<=std::min(ny-1,ay+k);b++) for(int c=std::max(0,az-k);c<=std::min(nz-1,az+k);c++)
        for(int j=head[((size_t)a*ny+b)*nz+c];j>=0;j=next[j]){ if(j==i||r[j]>r[i]||(r[j]==r[i]&&j>i))continue; V d=x[i]-x[j]; double R=r[i]+r[j]+skin; if(dot(d,d)<R*R){ V h={0,0,0}; if(had) for(int q=ostart[i];q<ostart[i+1];q++) if(onb[q]==j){h=oxi[q];break;} nb.push_back(j); xi.push_back(h);} }
      start[i+1]=nb.size(); }
    x0=x; builds++;
  }
  bool stale(){ double lim=skin*skin/4; for(int i=0;i<n;i++){V d=x[i]-x0[i]; if(dot(d,d)>lim) return true;} return false; }
  // one contact: overlap ov>0, normal nn from the other body to grain i, relative velocity at the contact vr (i minus other)
  static inline V contact(double ov,V nn,V vr,V&s,double meff,double mu,double kn,double kt,double zeta,double dt,double coh){
    double vn=dot(vr,nn); double cn=zeta*2*std::sqrt(kn*meff); double fn=kn*ov-cn*vn; if(fn<0) fn=0;
    V vt=vr-vn*nn; s=s+dt*vt; s=s-dot(s,nn)*nn; V ft=(-kt)*s-(0.5*cn)*vt; double F=nrm(ft),lim=mu*fn;
    if(F>lim){ if(F>1e-12){ft=(lim/F)*ft; s=(-1/kt)*ft;} else ft={0,0,0}; }
    return (fn-coh)*nn+ft; }
  void pairs(){
    double kn=P["kn"],kt=P["kt"],mu=P["mu"],mur=P["mur"],dt=P["dt"],coh=P["coh"]; double le=std::log(P["rest"]); double zeta=-le/std::sqrt(M_PI*M_PI+le*le);
    for(int i=0;i<n;i++) for(int k=start[i];k<start[i+1];k++){ int j=nb[k]; V d=x[i]-x[j]; double R=r[i]+r[j],d2=dot(d,d); if(d2>=R*R){xi[k]={0,0,0};continue;}
      double dist=std::sqrt(d2); V nn=(1/dist)*d; double ov=R-dist; V vr=v[i]-v[j]-cross(r[i]*w[i]+r[j]*w[j],nn); double me=m[i]*m[j]/(m[i]+m[j]);
      V F=contact(ov,nn,vr,xi[k],me,mu,kn,kt,zeta,dt,coh); f[i]=f[i]+F; f[j]=f[j]-F; V tq=cross(nn,F); t[i]=t[i]-r[i]*tq; t[j]=t[j]-r[j]*tq;
      V wr=w[i]-w[j]; double W=nrm(wr); if(W>1e-6){ double re=r[i]*r[j]/R; double fn=std::max(0.0,kn*ov); V roll=(-mur*fn*re*std::min(1.0,W/0.5)/W)*wr; t[i]=t[i]+roll; t[j]=t[j]-roll; } } }
  std::vector<V> sw,sb,sd;
  void walls(){
    double kn=P["kn"],kt=P["kt"],mu=P["mu"],dt=P["dt"],R=P["R"]; double le=std::log(P["rest"]); double zeta=-le/std::sqrt(M_PI*M_PI+le*le);
    for(int i=0;i<n;i++){ double ov=r[i]-x[i].z; if(ov>0){ V nn={0,0,1}; V F=contact(ov,nn,v[i]-cross(r[i]*w[i],nn),sb[i],m[i],mu,kn,kt,zeta,dt,0); f[i]=f[i]+F; t[i]=t[i]-r[i]*cross(nn,F);} else sb[i]={0,0,0};
      double rr=std::hypot(x[i].x,x[i].y); ov=rr+r[i]-R; if(ov>0){ V nn={-x[i].x/rr,-x[i].y/rr,0}; V F=contact(ov,nn,v[i]-cross(r[i]*w[i],nn),sw[i],m[i],mu,kn,kt,zeta,dt,0); f[i]=f[i]+F; t[i]=t[i]-r[i]*cross(nn,F);} else sw[i]={0,0,0}; } }
  void step(double damp){
    double dt=P["dt"]; for(int i=0;i<n;i++){ v[i]=(1-damp)*(v[i]+(dt/m[i])*f[i]); double I=0.4*m[i]*r[i]*r[i]; w[i]=(1-damp)*(w[i]+(dt/I)*t[i]); x[i]=x[i]+dt*v[i]; } time+=dt; }
  void init(){ n=x.size(); v.assign(n,{0,0,0}); w=v; f=v; t=v; sw=v; sb=v; sd=v; m.resize(n); for(int i=0;i<n;i++) m[i]=P["rho"]*4.0/3*M_PI*r[i]*r[i]*r[i]; start.clear(); build(); }
  void save(const char*fn){ FILE*F=fopen(fn,"wb"); fwrite(&n,4,1,F); fwrite(x.data(),24,n,F); fwrite(r.data(),8,n,F); fclose(F); }
  void load(const char*fn){ FILE*F=fopen(fn,"rb"); if(!F){perror(fn);exit(1);} if(fread(&n,4,1,F)!=1)exit(1); x.resize(n); r.resize(n); if(fread(x.data(),24,n,F)!=(size_t)n||fread(r.data(),8,n,F)!=(size_t)n)exit(1); fclose(F); init(); }
};
struct SDF{ int nx,ns; float h,x0,s0; std::vector<float> d;
  void load(const char*fn){ FILE*F=fopen(fn,"rb"); if(!F){perror(fn);exit(1);} int a[2]; float b[3]; if(fread(a,4,2,F)!=2||fread(b,4,3,F)!=3)exit(1); nx=a[0];ns=a[1];h=b[0]*1e-3f;x0=b[1]*1e-3f;s0=b[2]*1e-3f; d.resize((size_t)nx*nx*ns); if(fread(d.data(),4,d.size(),F)!=d.size())exit(1); fclose(F); for(auto&q:d) q*=1e-3f; }
  bool get(double x,double y,double s,double&val,V&g)const{ double u=(x-x0)/h,v=(y-x0)/h,w=(s-s0)/h; int i=int(std::floor(u)),j=int(std::floor(v)),k=int(std::floor(w)); if(i<0||j<0||k<0||i>=nx-1||j>=nx-1||k>=ns-1) return false;
    double a=u-i,b=v-j,c=w-k; auto at=[&](int I,int J,int K){return (double)d[((size_t)I*nx+J)*ns+K];};
    double c000=at(i,j,k),c100=at(i+1,j,k),c010=at(i,j+1,k),c110=at(i+1,j+1,k),c001=at(i,j,k+1),c101=at(i+1,j,k+1),c011=at(i,j+1,k+1),c111=at(i+1,j+1,k+1);
    val=(1-c)*((1-b)*((1-a)*c000+a*c100)+b*((1-a)*c010+a*c110))+c*((1-b)*((1-a)*c001+a*c101)+b*((1-a)*c011+a*c111));
    g={ (1-c)*((1-b)*(c100-c000)+b*(c110-c010))+c*((1-b)*(c101-c001)+b*(c111-c011)), (1-c)*((1-a)*(c010-c000)+a*(c110-c100))+c*((1-a)*(c011-c001)+a*(c111-c101)), (1-b)*((1-a)*(c001-c000)+a*(c101-c100))+b*((1-a)*(c011-c010)+a*(c111-c110)) };
    double L=nrm(g); if(L<1e-12) return false; g=(1/L)*g; return true; } };

void make_bed(const char*out){
  Sys S; double R=P["R"],H=P["H"],df=P["dfine"]; unsigned s=(unsigned)P["seed"]; auto rnd=[&](){ s=s*1664525u+1013904223u; return (s>>8)/16777216.0; };
  // the drill's way: from (0,0,top) down and along +x at 45 degrees. Fine grains near it, coarser ones farther away
  auto dist=[&](V p){ V a={0,0,0.050},d={0.7071,0,-0.7071}; V q=p-a; double u=std::max(0.0,std::min(0.045,dot(q,d))); return nrm(q-u*d); };
  struct G{double d,lo,hi;}; G zones[3]={{df,0,0.017},{3.6e-3,0.017,0.032},{6.2e-3,0.032,9}};
  std::map<long,std::vector<int>> grid; const double C=0.0070; auto key=[&](int a,int b,int c){return ((long)(a+100)*1000+(b+100))*1000+(c+100);};
  for(int zi=2;zi>=0;zi--){ G z=zones[zi]; double sp=1.02*z.d*1.12; for(double zz=z.d;zz<H*1.45;zz+=sp) for(double xx=-R;xx<R;xx+=sp) for(double yy=-R;yy<R;yy+=sp){
        V p={xx+(rnd()-0.5)*0.1*z.d,yy+(rnd()-0.5)*0.1*z.d,zz}; double rad=0.5*z.d*(0.85+0.3*rnd()); if(std::hypot(p.x,p.y)>R-rad-1e-4) continue;
        V q={p.x,p.y,p.z/1.3}; double dd=dist(q); if(dd<z.lo||dd>=z.hi) continue;
        int a=int(std::floor(p.x/C)),b=int(std::floor(p.y/C)),c=int(std::floor(p.z/C)); bool hit=false;               // no two grains may start inside one another
        for(int i=a-1;i<=a+1&&!hit;i++) for(int j=b-1;j<=b+1&&!hit;j++) for(int k=c-1;k<=c+1&&!hit;k++){ auto it=grid.find(key(i,j,k)); if(it==grid.end())continue; for(int n:it->second){ V d=S.x[n]-p; double m=S.r[n]+rad; if(dot(d,d)<m*m){hit=true;break;} } }
        if(hit) continue; grid[key(a,b,c)].push_back(S.x.size()); S.x.push_back(p); S.r.push_back(rad); } }
  S.init(); for(auto&v:S.v) v={0,0,-0.15};
  int steps=int(0.40/P["dt"]); for(int k=0;k<steps;k++){ if(k%20==0&&S.stale()) S.build(); S.forces_zero(); S.pairs(); S.walls(); S.step(k<steps*0.8?0.0015:0.006); }
  std::vector<double> hh; for(int i=0;i<S.n;i++) if(std::hypot(S.x[i].x,S.x[i].y)<0.015) hh.push_back(S.x[i].z+S.r[i]); std::sort(hh.begin(),hh.end()); double top=hh[(size_t)(hh.size()*0.97)]; int c=0;
  double vol=0; for(int i=0;i<S.n;i++) if(std::hypot(S.x[i].x,S.x[i].y)<0.05&&S.x[i].z<top-0.01&&S.x[i].z>0.005){vol+=4.0/3*M_PI*pow(S.r[i],3);c++;}
  printf("grains %d top %.1f mm packing %.3f\n",S.n,top*1000,vol/(M_PI*0.05*0.05*(top-0.015))); S.save(out);
}

void drill(const char*bed,const char*sdf,const std::string&out){
  Sys S; S.load(bed); SDF T; T.load(sdf);
  // the surface where the drill goes in
  std::vector<double> h; for(int i=0;i<S.n;i++) if(std::hypot(S.x[i].x,S.x[i].y)<0.010) h.push_back(S.x[i].z+S.r[i]); std::sort(h.begin(),h.end()); double top=h[(size_t)(h.size()*0.97)];
  double lean=P["lean"]*M_PI/180; V a={std::sin(lean),0,-std::cos(lean)}, e1={std::cos(lean),0,std::sin(lean)}, e2={0,1,0};   // a: towards the point
  V entry={0,0,top}; V tip=entry-0.0015*a; double depth=-0.0015,va=0,phi=0; double om=-P["dirn"]*P["rpm"]*2*M_PI/60, dt=P["dt"];
  double kn=P["kn"],kt=P["kt"],muw=P["muw"]; double le=std::log(P["rest"]); double zeta=-le/std::sqrt(M_PI*M_PI+le*le);
  FILE*ts=fopen((out+"_t.csv").c_str(),"w"); fprintf(ts,"phase,time_s,turns,depth_mm,axial_grain_N,torque_Nm,pull_mm,pull_N,vertical_N\n");
  V Fd; double Tq=0; std::vector<int> cand; V vt={0,0,0};
  auto drill_forces=[&](V vtr,double omg){ Fd={0,0,0}; Tq=0; V b1=std::cos(phi)*e1+std::sin(phi)*e2, b2=(-std::sin(phi))*e1+std::cos(phi)*e2;
    // (a,e1,e2) : the angle about the drill is counted from e1 towards e2
    for(int i:cand){ V q=S.x[i]-tip; double s=-dot(q,a); double u=dot(q,b1),w=dot(q,b2); if(std::fabs(u)>0.012+S.r[i]||std::fabs(w)>0.012+S.r[i]) continue; double val; V g; if(!T.get(u,w,s,val,g)) continue; double ov=S.r[i]-val; if(ov<=0){S.sd[i]={0,0,0};continue;}
      V nn=g.x*b1+g.y*b2+(-g.z)*a; V pc=S.x[i]-(val)*nn; V qc=pc-tip; V rad=qc-dot(qc,a)*a; V vs=vtr+omg*cross((-1.0)*a,rad);   // turning about the axis that points out of the ground
      V vr=S.v[i]-cross(S.r[i]*S.w[i],nn)-vs; V F=Sys::contact(std::min(ov,S.r[i]),nn,vr,S.sd[i],S.m[i],muw,kn*1.5,kt*1.5,zeta,dt,0); S.f[i]=S.f[i]+F; S.t[i]=S.t[i]-S.r[i]*cross(nn,F); Fd=Fd-F; Tq+=dot(cross(rad,(-1.0)*F),(-1.0)*a); } };
  auto candidates=[&](){ cand.clear(); for(int i=0;i<S.n;i++){ V q=S.x[i]-tip; double s=-dot(q,a); V rad=q+s*a; if(s>-0.006&&s<0.072&&nrm(rad)<0.013+S.r[i]) cand.push_back(i);} };
  double t0=0, turns=P["turns"], T_end=turns*60/P["rpm"], maxd=P["maxdepth"]; double sumT=0,sumF=0,peakT=0; long nT=0; double d_at[4]={-1,-1,-1,-1},t20=-1,t40=-1,d1=0; int k=0; double fT=0,fF=0;
  for(;S.time<T_end&&depth<maxd;k++){ if(k%20==0){ if(S.stale()) S.build(); candidates(); }
    S.forces_zero(); S.pairs(); S.walls(); drill_forces(va*a,om);
    double Fax=dot(Fd,a); va+=dt*(P["push"]+Fax-P["cdamp"]*va)/P["meff"]; va=std::max(-0.05,std::min(0.05,va)); tip=tip+(va*dt)*a; depth+=va*dt; phi+=om*dt; S.step(2e-5);
    fT+=(std::fabs(Tq)-fT)*dt/0.03; fF+=(Fax-fF)*dt/0.03; if(S.time>0.1){ sumT+=std::fabs(Tq); sumF+=-Fax; nT++; peakT=std::max(peakT,fT); }
    double tr=S.time*P["rpm"]/60; for(int q=0;q<4;q++){ double at=(q==0?1:q==1?2:q==2?4:6); if(d_at[q]<0&&tr>=at) d_at[q]=depth; }
    if(t20<0&&depth>=0.020) t20=S.time; if(t40<0&&depth>=0.040) t40=S.time;
    if(k%600==0){ fprintf(ts,"in,%.3f,%.3f,%.3f,%.4f,%.5f,0,0,0\n",S.time,tr,depth*1000,fF,fT); fflush(ts);} }
  double depth_in=depth, t_in=S.time, turns_in=S.time*P["rpm"]/60; for(int q=0;q<4;q++) if(d_at[q]<0) d_at[q]=depth;
  // rest, then pull horizontally towards +x (the rover), the drill held at its angle, free up and down, the dart's share of weight on it
  va=0; double vz=0; for(int j=0;j<int(0.05/dt);j++){ if(j%20==0){ if(S.stale()) S.build(); candidates(); } S.forces_zero(); S.pairs(); S.walls(); drill_forces({0,0,0},0); S.step(2e-4); }
  double pulled=0,peak=0,at3=0,fx=0,fz=0; double vp=P["vpull"]; int j=0; double peakmm=0;
  for(;pulled<P["pull"];j++){ if(j%20==0){ if(S.stale()) S.build(); candidates(); }
    S.forces_zero(); S.pairs(); S.walls(); drill_forces({vp,0,vz},0);
    vz+=dt*(Fd.z-P["weight"]-3.0*vz)/P["meff"]; vz=std::max(-0.03,std::min(0.03,vz)); tip.x+=vp*dt; tip.z+=vz*dt; pulled+=vp*dt; S.step(2e-5);
    fx+=(-Fd.x-fx)*dt/0.03; fz+=(Fd.z-fz)*dt/0.03; if(pulled>0.001&&fx>peak){peak=fx;peakmm=pulled;} if(at3==0&&pulled>=0.003) at3=fx;
    if(j%300==0){ fprintf(ts,"pull,%.3f,%.3f,%.3f,0,0,%.3f,%.4f,%.4f\n",S.time,turns_in,depth_in*1000,pulled*1000,fx,fz); } }
  fclose(ts);
  FILE*res=fopen((out+"_r.csv").c_str(),"w"); std::string hd="top_mm,depth_1turn_mm,depth_2turn_mm,depth_4turn_mm,depth_6turn_mm,depth_end_mm,turns_end,time_20mm_s,time_40mm_s,torque_mean_Nm,torque_peak_Nm,axial_grain_mean_N,hold_3mm_N,hold_peak_N,hold_peak_at_mm,grains,builds"; std::string vl;
  char b[600]; snprintf(b,sizeof b,"%.1f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.5f,%.5f,%.3f,%.3f,%.3f,%.2f,%d,%d",top*1000,d_at[0]*1000,d_at[1]*1000,d_at[2]*1000,d_at[3]*1000,depth_in*1000,turns_in,t20,t40,nT?sumT/nT:0,peakT,nT?sumF/nT:0,at3,peak,peakmm*1000,S.n,S.builds); vl=b;
  for(auto&q:P){ hd+=","+q.first; snprintf(b,sizeof b,",%g",q.second); vl+=b; } fprintf(res,"%s\n%s\n",hd.c_str(),vl.c_str()); fclose(res);
}
int main(int argc,char**argv){
  if(argc<3){fprintf(stderr,"see the head of the file\n");return 1;}
  std::string mode=argv[1]; for(int i=2;i<argc;i++){ char*e=strchr(argv[i],'='); if(e){ std::string k(argv[i],e-argv[i]); if(!P.count(k)){fprintf(stderr,"unknown %s\n",k.c_str());return 1;} P[k]=atof(e+1);} }
  if(mode=="bed") make_bed(argv[2]); else drill(argv[2],argv[3],argv[4]); return 0;
}
