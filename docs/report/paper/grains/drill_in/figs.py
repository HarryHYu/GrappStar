"""the figures of RESULT.md, from runs/*.csv.   python figs.py RUNS OUT"""
import sys,os,numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R,O=sys.argv[1],sys.argv[2]; C=['#1b6ca8','#d1495b','#2e933c','#edae49','#6a4c93','#555555','#00a6a6']
def g(n):
    p=f'{R}/{n}.csv'; return np.genfromtxt(p,delimiter=',',names=True) if os.path.exists(p) else None
def panel(ax,L,title,q='depth_along_mm',ylab='drilled in, along the drill (mm)',k=1):
    for (n,lab),c in zip([x for x in L if g(x[0]) is not None and g(x[0]).size>3],C*2): a=g(n); x=a['turns'] if a['turns'][-1]>.1 else a['t_s']/.6; ax.plot(x,a[q]*k,label=lab+('' if a['turns'][-1]>.1 else ' (time as if turning)'),color=c,lw=1.8)
    ax.set_title(title,fontsize=10,loc='left',fontweight='bold'); ax.set_xlabel('turns'); ax.set_ylabel(ylab); ax.grid(alpha=.3); ax.legend(fontsize=7.5,frameon=False)
def top(ax): ax.axhline(63.5,color='k',lw=.8,ls=':'); ax.text(.1,64.3,'whole thread in the ground',fontsize=7); ax.set_ylim(-1,70)
f,a=plt.subplots(1,2,figsize=(10,4.2),sharey=True)
panel(a[0],[('moist_45_p0','0 N'),('moist_45_p0.25','0.25 N'),('moist_45_p1.25','1.25 N'),('moist_45_p1.25_noturn','1.25 N, not turning')],'Very loose moist soil (cone 0.02 MPa), 45 degrees'); panel(a[1],[('bed_45_p0.25','0.25 N'),('bed_45_p0.65','0.65 N'),('bed_45_p1.25','1.25 N'),('bed_45_p1.75','1.75 N'),('bed_45_p2.75','2.75 N'),('bed_45_p3.75','3.75 N'),('bed_45_p1.25_noturn','1.25 N, not turning')],'Soft dug bed (cone 0.12 MPa), 45 degrees'); [top(x) for x in a]; f.suptitle('Simulated: how deep one drill gets, by push along the drill',fontsize=11); f.tight_layout(); f.savefig(O+'/push.png',dpi=95); plt.close(f)
f,a=plt.subplots(1,2,figsize=(10,4.2),sharey=True)
panel(a[0],[('moist_%d_p1.25'%q,'%d degrees'%q) for q in (27,35,45,50,70,90)],'Very loose moist soil, 1.25 N'); panel(a[1],[('bed_%d_p1.25'%q,'%d degrees'%q) for q in (27,45,70,90)]+[('bed_steps_p1.25','27, 35, 45 in steps')],'Soft dug bed, 1.25 N'); [top(x) for x in a]; f.suptitle('Simulated: by angle to the ground',fontsize=11); f.tight_layout(); f.savefig(O+'/angle.png',dpi=95); plt.close(f)
f,a=plt.subplots(1,2,figsize=(10,4.2)); L=[('dry_45_p0.25','dry loose sand, 0.25 N'),('moist_45_p1.25','very loose moist, 1.25 N'),('bed_45_p1.25','soft bed, 1.25 N'),('bed_45_p2.75','soft bed, 2.75 N'),('firm_45_p1.25','middle bed, 1.25 N'),('firm_45_p2.75','middle bed, 2.75 N')]
for (n,lab),c in zip(L,C):
    x=g(n)
    if x is None or x.size<9: continue
    a[0].plot(x['depth_along_mm'],np.convolve(np.pad(x['torque_Nm'],3,mode='edge'),np.ones(7)/7,'valid')*1e3,color=c,label=lab,lw=1.6)
a[0].axhline(87,color='k',ls='--',lw=1); a[0].text(1,89,'here the dart stops its drill motor',fontsize=7.5); a[0].set_ylim(0,100); a[0].set_xlabel('drilled in, along the drill (mm)'); a[0].set_ylabel('torque (N mm)'); a[0].set_title('Torque of one drill',fontsize=10,loc='left',fontweight='bold'); a[0].legend(fontsize=7.5,frameon=False); a[0].grid(alpha=.3)
panel(a[1],[('moist_45_p1.25','3 mm grains, 1.25 N'),('moist_45_p1.25_fine','2.2 mm grains, 1.25 N'),('moist_45_p0.25','3 mm, 0.25 N'),('moist_45_p0.25_fine','2.2 mm, 0.25 N'),('moist_45_p1.25_seed2','3 mm, other bed, 1.25 N'),('moist_45_p1.25_wall3D','3 mm, walls nearer, 1.25 N')],'Is the answer steady? Very loose moist soil'); f.tight_layout(); f.savefig(O+'/torque_check.png',dpi=95); plt.close(f)
