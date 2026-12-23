"""Drops the scoop from 1 m in random poses on HARD flat ground, then pulls the line slowly (4 N at most). MuJoCo.
nose = after the drop the nose touches the ground and the blade does not look down.  bite = during 45 cm of pulling it stands on nose and line end, right way up, for 1 cm.
python land.py          the drawn size, two frictions          python land.py scan     what hoop and weights do"""
import sys, mujoco, numpy as np
from multiprocessing import Pool
from scoop_cad import *
def model(p,mu):
    m,g,M,c,W=masses(p); b,a,h=parts(p); I=np.zeros((3,3)); q=m.copy(); q.density=RHO; d=q.center_mass-c; I+=q.moment_inertia+g*((d@d)*np.eye(3)-np.outer(d,d))
    for w,x in W[1:]: d=np.array(x)-c; I+=w*((d@d)*np.eye(3)-np.outer(d,d))
    G=[b]+h; ed=np.linspace(-3,eye(p)[0]+10,5)
    for x0,x1 in zip(ed,ed[1:]):
        k=a.slice_plane([x0,0,0],[1,0,0],cap=True).slice_plane([x1,0,0],[-1,0,0],cap=True)
        if len(k.vertices)>3: G.append(k.convex_hull)
    mesh=''.join(f'<mesh name="m{i}" scale=".001 .001 .001" vertex="{" ".join("%.3f"%v for v in k.convex_hull.vertices.ravel())}"/>' for i,k in enumerate(G))
    geo=''.join(f'<geom type="mesh" mesh="m{i}" friction="{mu} .005 .0005" mass="0" solref=".004 1" condim="4"/>' for i in range(len(G))); I=I*1e-9; c=c/1e3; e=eye(p)/1e3; L=p['L']/1e3
    return mujoco.MjModel.from_xml_string(f'''<mujoco><compiler balanceinertia="true"/><option timestep=".0005" integrator="implicitfast"/><asset>{mesh}</asset><worldbody><geom type="plane" size="20 20 .1" friction="{mu} .005 .0005" solref=".004 1"/>
     <body name="a" pos="0 0 1"><freejoint/><inertial pos="{c[0]} {c[1]} {c[2]}" mass="{M/1e3}" fullinertia="{I[0,0]} {I[1,1]} {I[2,2]} {I[0,1]} {I[0,2]} {I[1,2]}"/>{geo}<site name="eye" pos="{e[0]} 0 {e[2]}"/><site name="tip" pos="{L} 0 0"/></body></worldbody></mujoco>''')
def job(x):
    k,mu,seed,n=x; p=par(**k); m=model(p,mu); rng=np.random.default_rng(seed); o=[]; r_=p['h1']/2000
    for _ in range(n):
        d=mujoco.MjData(m); q=rng.normal(size=4); d.qpos[3:7]=q/np.linalg.norm(q); d.qpos[:3]=[0,0,1.]; d.qvel[3:]=rng.normal(size=3)*2; a=m.body('a').id; e=m.site('eye').id; t=m.site('tip').id
        for _ in range(4400): mujoco.mj_step(m,d)
        up=d.xmat[a].reshape(3,3)[2,2]; nose=d.site_xpos[t][2]<.008 and up>-.1; ey=d.site_xpos[e].copy(); y=d.xmat[a].reshape(3,3)[:,0]; win=np.array([ey[0]+3.,ey[1],.12]); L=np.linalg.norm(win-ey); run=best=0; up0=up
        for i in range(9000):
            L-=.10*.0005; r=win-d.site_xpos[e]; l=np.linalg.norm(r); T=min(max((l-L)*400,0),4.); d.qfrc_applied[:]=0; mujoco.mj_applyFT(m,d,T*r/l,np.zeros(3),d.site_xpos[e],a,d.qfrc_applied); mujoco.mj_step(m,d)
            u=d.xmat[a].reshape(3,3)[2,2]; run=run+1 if u>.25 and d.site_xpos[t][2]<.006 and d.site_xpos[e][2]<r_+.012 else 0
            if run>200: best=1; break
        o.append((nose,best,up0,i*.0005*10))
    return o
def study(K,mu,N=80,pool=None):
    J=[(k,m_,s,N//4) for k in K for m_ in mu for s in range(4)]; R=pool.map(job,J,chunksize=1); i=0
    for k in K:
        s=f'{str(k):60s}'
        for m_ in mu: r=np.array(sum(R[i:i+4],[])); i+=4; b=r[:,1]>0; s+=f' friction {m_}: nose down {100*r[:,0].mean():3.0f} %, bite {100*b.mean():3.0f} % after {np.median(r[b,3]) if b.any() else 0:.0f} cm |'
        print(s,flush=True)
if __name__=='__main__':
    with Pool(4) as pool:
        if 'scan' in sys.argv: study([dict(hoop=44.,lean=l,hoopz=z,nose_g=n) for l in (10.,16.,22.) for z in (91.,110.) for n in (5.,14.)],(.4,.6),40,pool)
        else: study([{},dict(s=.47)],(.3,.4,.5,.6),200,pool)
