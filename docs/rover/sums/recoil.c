/* Kick of the shot on a rover: one stiff body (rover + launcher) on four springy wheels (or four deck corners), full 3-D
   turning, dry friction. The sled is a second body that runs on the rail, hits the soft rings and bounces until it rests.
   stdin: one line per case, stdout: one line per result. Build: gcc -O2 -o recoil recoil.c -lm */
#include <stdio.h>
#include <math.h>
#include <string.h>
#include <stdlib.h>
#define G 9.81
typedef double V3[3];
static void cross(const V3 a,const V3 b,V3 c){c[0]=a[1]*b[2]-a[2]*b[1];c[1]=a[2]*b[0]-a[0]*b[2];c[2]=a[0]*b[1]-a[1]*b[0];}
static void mv(double R[3][3],const V3 a,V3 b){for(int i=0;i<3;i++)b[i]=R[i][0]*a[0]+R[i][1]*a[1]+R[i][2]*a[2];}
static void mtv(double R[3][3],const V3 a,V3 b){for(int i=0;i<3;i++)b[i]=R[0][i]*a[0]+R[1][i]*a[1]+R[2][i]*a[2];}
static void inv3(double A[3][3],double B[3][3]){double d=A[0][0]*(A[1][1]*A[2][2]-A[1][2]*A[2][1])-A[0][1]*(A[1][0]*A[2][2]-A[1][2]*A[2][0])+A[0][2]*(A[1][0]*A[2][1]-A[1][1]*A[2][0]);
 B[0][0]=(A[1][1]*A[2][2]-A[1][2]*A[2][1])/d;B[0][1]=(A[0][2]*A[2][1]-A[0][1]*A[2][2])/d;B[0][2]=(A[0][1]*A[1][2]-A[0][2]*A[1][1])/d;
 B[1][0]=(A[1][2]*A[2][0]-A[1][0]*A[2][2])/d;B[1][1]=(A[0][0]*A[2][2]-A[0][2]*A[2][0])/d;B[1][2]=(A[0][2]*A[1][0]-A[0][0]*A[1][2])/d;
 B[2][0]=(A[1][0]*A[2][1]-A[1][1]*A[2][0])/d;B[2][1]=(A[0][1]*A[2][0]-A[0][0]*A[2][1])/d;B[2][2]=(A[0][0]*A[1][1]-A[0][1]*A[1][0])/d;}
int main(){
 char id[64]; double m,I[3][3],W[4][3],kz,cz,mu,crr,slope,P0[3],e[3],mmov,msl,F0,Fp,S,gain,kb; int nw; double ww[8][4];
 /* line: id  m Ixx Iyy Izz Ixy Ixz Iyz  4x(x y z contact, from the centre)  kz cz mu crr slope(deg)  P0(3: point on the push line) e(3)  mmov msl F0 Fp S gain kb  nw  nw x (x y z kg) */
 while(scanf("%63s %lf %lf %lf %lf %lf %lf %lf",id,&m,&I[0][0],&I[1][1],&I[2][2],&I[0][1],&I[0][2],&I[1][2])==8){
  I[1][0]=I[0][1];I[2][0]=I[0][2];I[2][1]=I[1][2];
  for(int i=0;i<4;i++)for(int j=0;j<3;j++)if(scanf("%lf",&W[i][j])!=1)return 1;
  if(scanf("%lf %lf %lf %lf %lf",&kz,&cz,&mu,&crr,&slope)!=5)return 1;
  for(int j=0;j<3;j++)if(scanf("%lf",&P0[j])!=1)return 1; for(int j=0;j<3;j++)if(scanf("%lf",&e[j])!=1)return 1;
  if(scanf("%lf %lf %lf %lf %lf %lf %lf %d",&mmov,&msl,&F0,&Fp,&S,&gain,&kb,&nw)!=8)return 1;
  for(int i=0;i<nw;i++)for(int j=0;j<4;j++)if(scanf("%lf",&ww[i][j])!=1)return 1;
  double Ii[3][3];inv3(I,Ii);
  double R[3][3]={{1,0,0},{0,1,0},{0,0,1}},x[3]={0,0,0},v[3]={0,0,0},w[3]={0,0,0};
  double b=slope*M_PI/180,g[3]={-G*sin(b),0,-G*cos(b)};                 /* nose up the slope: the ground plane stays z = const */
  double wz[8]={0},wv[8]={0},wx[8]={0},wvx[8]={0};
  double s=0,vs=0,dt=1e-5,hop[4]={0},pit=0,pmax=0,pmin=0,rmax=0,xb=0,xm=0,p_leave=0,vmax=0,fmaxz=0;int left=0;double t_leave=0,vleave=0;double off[4]={0};
  double ax[4]={0},ay[4]={0};int st[4]={0,0,0,0};
  /* rest: let it settle 0.4 s, then shoot */
  double t=-0.4;double x0=0,yaw0=0,y0=0;int shot=0;double hz0[4];
  while(t<1.6){
   double F[3]={m*g[0],m*g[1],m*g[2]},T[3]={0,0,0};
   if(t>=0){
    if(!shot){shot=1;x0=x[0];y0=x[1];yaw0=atan2(R[1][0],R[0][0]);for(int i=0;i<4;i++){V3 r;mv(R,W[i],r);hz0[i]=x[2]+r[2];}pit=asin(-R[2][0]);}
    double f;                                                             /* force on the body along +e */
    double Fs=(F0+(Fp-F0)*s/S); 
    if(!left){double a=Fs*gain/mmov;vs+=a*dt;s+=vs*dt;f=-Fs*gain;if(s>=S){left=1;t_leave=t;vleave=vs;p_leave=(asin(-R[2][0])-pit);}}
    else{double fb=0;if(s>S){fb=kb*(s-S)*(vs>0?1.0:0.45);}double fr=(vs>0?1:-1)*0.05*Fs;double a=(Fs-fb-fr)/msl;
      double x_=s>S?s-S:0;if(fabs(vs)<0.05&&s>S-0.002&&0.45*kb*x_<=Fs*1.05&&kb*x_>=Fs*0.95){f=msl*vs/dt;a=0;vs=0;}else{vs+=a*dt;s+=vs*dt;f=-msl*a;}}
    V3 E,P,r;mv(R,e,E);for(int j=0;j<3;j++)P[j]=P0[j];mv(R,P,r);
    V3 Fv={f*E[0],f*E[1],f*E[2]},M;cross(r,Fv,M);for(int j=0;j<3;j++){F[j]+=Fv[j];T[j]+=M[j];}
   }
   for(int i=0;i<4;i++){
    V3 r,wr;mv(R,W[i],r);cross(w,r,wr);double z=x[2]+r[2]-W[i][2],vz=v[2]+wr[2];          /* z=0 : just touching */
    if(t>=0){double h=x[2]+r[2]-hz0[i];if(h>hop[i])hop[i]=h;}
    if(z<0){double N=-kz*z-cz*vz;if(N<0)N=0;if(t>=0&&N>fmaxz)fmaxz=N;
     double vx=v[0]+wr[0],vy=v[1]+wr[1];
     double lx=(crr>=0&&t>=0)?crr:mu;                                       /* rolling wheels: little grip along, full grip across */
     double hx=R[0][0],hy=R[1][0],n=hypot(hx,hy);hx/=n;hy/=n;double a=vx*hx+vy*hy,c=-vx*hy+vy*hx;
     /* stick-slip with a stiff spring */
     if(!st[i]){st[i]=1;ax[i]=0;ay[i]=0;}
     ax[i]+=a*dt;ay[i]+=c*dt;double kt=2e5,ct=60;double fa=-kt*ax[i]-ct*a,fc=-kt*ay[i]-ct*c;
     if(fabs(fa)>lx*N){fa=(fa>0?1:-1)*lx*N;ax[i]=-(fa)/kt;}
     double lim=sqrt(fmax(0,mu*mu*N*N-fa*fa));if(fabs(fc)>lim){fc=(fc>0?1:-1)*lim;ay[i]=-(fc)/kt;}
     V3 f={fa*hx-fc*hy,fa*hy+fc*hx,N},M;r[2]=r[2];cross(r,f,M);for(int j=0;j<3;j++){F[j]+=f[j];T[j]+=M[j];}
    }else st[i]=0;
   }
   for(int i=0;i<nw;i++){                                                  /* loose weights on the deck */
    V3 q={ww[i][0],ww[i][1],ww[i][2]},r,wr;mv(R,q,r);cross(w,r,wr);double gap=wz[i]-(x[2]+r[2]-q[2]),dv=wv[i]-(v[2]+wr[2]);double N=0,Tq=0;
    if(gap<0){N=-2e5*gap-150*dv;if(N<0)N=0;Tq=-0.3*N*tanh((wvx[i]-(v[0]+wr[0]))/2e-3);}
    wv[i]+=(N/ww[i][3]-G)*dt;wz[i]+=wv[i]*dt;wvx[i]+=Tq/ww[i][3]*dt;wx[i]+=wvx[i]*dt;
    V3 f={-Tq,0,-N},M;cross(r,f,M);for(int j=0;j<3;j++){F[j]+=f[j];T[j]+=M[j];}
   }
   for(int j=0;j<3;j++){v[j]+=F[j]/m*dt;x[j]+=v[j]*dt;}
   V3 Tb,wb,Lw,c,wd;mtv(R,T,Tb);mtv(R,w,wb);mv(I,wb,Lw);cross(wb,Lw,c);for(int j=0;j<3;j++)c[j]=Tb[j]-c[j];mv(Ii,c,wd);for(int j=0;j<3;j++)wb[j]+=wd[j]*dt;mv(R,wb,w);
   /* turn R by w dt */
   double dR[3][3]={{0,-w[2],w[1]},{w[2],0,-w[0]},{-w[1],w[0],0}},N2[3][3];
   for(int i=0;i<3;i++)for(int j=0;j<3;j++){N2[i][j]=R[i][j];for(int k=0;k<3;k++)N2[i][j]+=dR[i][k]*R[k][j]*dt;}
   for(int i=0;i<3;i++){double n=0;for(int k=0;k<3;k++)n+=N2[i][k]*N2[i][k];n=sqrt(n);for(int k=0;k<3;k++)R[i][k]=N2[i][k]/n;}
   if(t>=0){double p=asin(-R[2][0])-pit,ro=atan2(R[2][1],R[2][2]);if(p>pmax)pmax=p;if(p<pmin)pmin=p;if(fabs(ro)>rmax)rmax=fabs(ro);if(x[0]-x0<xb)xb=x[0]-x0;if(x[0]-x0>xm)xm=x[0]-x0;
     if(fabs(p)>0.9||rmax>0.9)break;}
   t+=dt;
  }
  double yaw=atan2(R[1][0],R[0][0])-yaw0;
  /* hops rr rl fr fl (mm), slide back max, slide end, side, yaw end, nose up max, nose down max, roll max (deg), nose angle when the dart leaves, speed, stroke time, end time */
  printf("%s %.1f %.1f %.1f %.1f %.1f %.1f %.1f %.2f %.2f %.2f %.2f %.3f %.2f %.4f %.2f %.0f\n",id,1e3*hop[0],1e3*hop[1],1e3*hop[2],1e3*hop[3],1e3*xb,1e3*(x[0]-x0),1e3*(x[1]-y0),yaw*180/M_PI,-pmin*180/M_PI,pmax*180/M_PI,rmax*180/M_PI,-p_leave*180/M_PI,vleave,t_leave,t,fmaxz);
 }
 return 0;}
