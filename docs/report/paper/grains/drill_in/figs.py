"""the figures of RESULT.md, from runs/*.csv.   python figs.py RUNS OUT"""
import sys,os,numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R,O=sys.argv[1],sys.argv[2]; C=['#1b6ca8','#d1495b','#2e933c','#edae49','#6a4c93','#555555','#00a6a6']
def g(n):
    p=f'{R}/{n}.csv'; return np.genfromtxt(p,delimiter=',',names=True) if os.path.exists(p) and sum(1 for _ in open(p))>9 else None
def panel(ax,L,title,q='depth_along_mm',ylab='drilled in, along the drill (mm)',k=1):
    for (n,lab),c in zip([x for x in L if g(x[0]) is not None and g(x[0]).size>3],C*2): a=g(n); x=a['turns'] if a['turns'][-1]>.1 else a['t_s']/.6; ax.plot(x,a[q]*k,label=lab+('' if a['turns'][-1]>.1 else ' (time as if turning)'),color=c,lw=1.8)
    ax.set_title(title,fontsize=10,loc='left',fontweight='bold'); ax.set_xlabel('turns'); ax.set_ylabel(ylab); ax.grid(alpha=.3); ax.legend(fontsize=7,frameon=False,loc='best')
def top(ax): ax.axhline(63.5,color='k',lw=.8,ls=':'); ax.text(.1,64.3,'whole thread in the ground',fontsize=7); ax.set_ylim(-1,70)
f,a=plt.subplots(1,2,figsize=(10,4.2),sharey=True)
panel(a[0],[('moist_45_p0','0 N'),('moist_45_p0.25','0.25 N'),('moist_45_p1.25','1.25 N'),('moist_45_p1.25_noturn','1.25 N, not turning')],'Very loose moist soil (cone 0.02 MPa), 45 degrees'); panel(a[1],[('bed_45_p0.25','0.25 N'),('bed_45_p0.65','0.65 N'),('bed_45_p1.25','1.25 N'),('bed_45_p1.75','1.75 N'),('bed_45_p2.75','2.75 N'),('bed_45_p3.75','3.75 N'),('bed_45_p1.25_noturn','1.25 N, not turning')],'Soft dug bed (cone 0.12 MPa), 45 degrees'); [top(x) for x in a]; f.suptitle('Simulated: how deep one drill gets, by push along the drill',fontsize=11); f.tight_layout(); f.savefig(O+'/push.png',dpi=95); plt.close(f)
f,a=plt.subplots(1,2,figsize=(10,4.2),sharey=True)
panel(a[0],[('set_%d_p1.25'%q,'%d degrees'%q) for q in (27,35,45,50,70,90)]+[('set_steps_p1.25','27, 35, 45 in steps')],'Moist soil, settled stickiness (cone 0.03 MPa), 1.25 N'); panel(a[1],[(n,l) for n,l in (('bed_27_p0.65','27 degrees, 0.65 N'),('bed_45_p0.65','45 degrees, 0.65 N'),('bed_steps_p1.0','27, 35, 45 in steps, 1 N'),('bed_45_p1.25','45 degrees, 1.25 N'))],'Soft dug bed: start angle and steps'); [top(x) for x in a]; f.suptitle('Simulated: by angle to the ground',fontsize=11); f.tight_layout(); f.savefig(O+'/angle.png',dpi=95); plt.close(f)
f,a=plt.subplots(1,2,figsize=(10,4.2)); L=[('dry_45_p0.25','dry loose sand, 0.25 N'),('moist_45_p1.25','very loose moist, 1.25 N'),('bed_45_p1.25','soft bed, 1.25 N'),('bed_45_p2.75','soft bed, 2.75 N'),('firm_45_p1.25','middle bed, 1.25 N'),('firm_45_p2.75','middle bed, 2.75 N')]
for (n,lab),c in zip(L,C):
    x=g(n)
    if x is None or x.size<9: continue
    a[0].plot(x['depth_along_mm'],np.convolve(np.pad(x['torque_Nm'],3,mode='edge'),np.ones(7)/7,'valid')*1e3,color=c,label=lab,lw=1.6)
a[0].axhline(87,color='k',ls='--',lw=1); a[0].text(1,89,'here the dart stops its drill motor',fontsize=7.5); a[0].set_ylim(0,130); a[0].set_xlim(0,105); a[0].set_xlabel('drilled in, along the drill (mm)'); a[0].set_ylabel('torque (N mm)'); a[0].set_title('Simulated: torque of one drill',fontsize=10,loc='left',fontweight='bold'); a[0].legend(fontsize=7.5,frameon=False); a[0].grid(alpha=.3)
panel(a[1],[('set_45_p1.25','settled stickiness, 1.25 N'),('set_45_p1.25_seed2','the same, other bed'),('set_45_p1.25_wall3D','the same, walls nearer'),('set_45_p1.25_200rpm','the same, 200 turns a minute'),('set_45_p1.25_50rpm','the same, 50 turns a minute'),('set_45_p1.25_noturn','the same, not turning')],'Simulated checks: speed, walls, chance'); a[1].legend(fontsize=7,frameon=False,loc=(.5,.42)); f.tight_layout(); f.savefig(O+'/torque_check.png',dpi=95); plt.close(f)

f,a=plt.subplots(1,2,figsize=(10,4.2))
for (n,l),c in zip([('need_set','moist, settled stickiness (0.03 MPa)'),('need_bed_slow','soft bed 0.12 MPa, 2.4 mm a turn'),('need_bed','soft bed 0.12 MPa, 6 mm a turn'),('need_bed_fine','the same, finer grains'),('need_firm','middle bed 0.23 MPa, 6 mm a turn')],C):
    x=g(n)
    if x is None or x.size<9: continue
    a[0].plot(x['depth_along_mm'],np.convolve(np.pad(x['soil_push_back_N'],4,mode='edge'),np.ones(9)/9,'valid'),color=c,label=l,lw=1.7)
a[0].axhline(0,color='k',lw=.8); a[0].text(63,-1.85,'below 0: the thread pulls itself in',fontsize=7.5,ha='right'); a[0].set_ylim(-2,7); a[0].set_xlabel('drilled in, along the drill (mm)'); a[0].set_ylabel('push one drill needs (N)'); a[0].set_title('Simulated: the push is needed only at the start',fontsize=10,loc='left',fontweight='bold'); a[0].legend(fontsize=7.5,frameon=False); a[0].grid(alpha=.3)
import json
J=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'rope.json')))
for (k,d),c in zip(J.items(),C): a[1].plot(d['pull'][:-1],d['along'][:-1],color=c,lw=1.8,label='%s degrees, tips back at %.1f N'%('50' if k=='49.5' else k,d['tips_back_N'])); a[1].plot(d['pull'][-2],d['along'][-2],'x',color=c,ms=9,mew=2.5)
a[1].axvspan(1.1,1.7,color='#d1495b',alpha=.15); a[1].text(1.14,.06,'slides if the\npoints hold\nnothing',fontsize=7); a[1].set_xlim(0,7.5); a[1].set_ylim(0,3.2); a[1].set_xlabel('pull on the rope (N)'); a[1].set_ylabel('push along one drill (N)'); a[1].set_title('Calculated: what the rope gives',fontsize=10,loc='left',fontweight='bold'); a[1].legend(fontsize=7.5,frameon=False); a[1].grid(alpha=.3); f.tight_layout(); f.savefig(O+'/rope.png',dpi=95); plt.close(f)
