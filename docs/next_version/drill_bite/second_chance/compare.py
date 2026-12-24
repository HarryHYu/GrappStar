"""Comparison with the first team, written AFTER chance.txt was fixed (commit c030cdd1): 1. my sum with THEIR hardness, 2. which test by hand tells most.   python compare.py > compare.txt (a minute)"""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H+'/../tricks']
import more_push as M, expect as E, life, numpy as np, turned as t
import chance as C
for g in ('settled loam','dug bed','firm lawn'):
    for s in (0,1):
        q=np.array([float(life.q_at(so,np.array([.01]))[0])/1e6 for so,*_ in E.draws(g,s)]); 
        r=np.random.default_rng(0).choice(q,40000); print(g,s,'their q at 1 cm, MPa 10/50/90 %',np.percentile(q,(10,50,90)).round(2),'| my sum with their hardness: 26 g %.0f, 47 g %.0f, 87 g %.0f; if cuts 47 g %.0f; all in %.1f'%(*[C.pct(C.run('ordinary, moist and dry mixed',G,q=r)[0]) for G in (26,47,87)],C.pct(C.run('ordinary, moist and dry mixed',47,q=r,cuts=True)[0]),C.pct(C.run('ordinary, moist and dry mixed',47,q=r,to=90.)[0])))
# which hand measurement tells most: a garden = all inputs; each spot in it scatters by 25 %
G0='ordinary, moist and dry mixed'; rng=np.random.default_rng(3); n=20000
def spot(G,seed,lean=None,to=20.):
    r=np.random.default_rng(1); d=C.draw(n,r,G0); q=d['q']*np.exp(.25*np.random.default_rng(seed).standard_normal(n)); k={} 
    if lean: k['lean']=lean
    kw={a:d[a] for a in ('turn','nk','cover','crumb','rub')}
    out,_=C.run(G0,G,n=n,seed=1,q=q,to=to,**k); return out
truth=np.mean([spot(47,s) for s in range(10,30)],0); base=truth.var()
d=C.draw(n,np.random.default_rng(1),G0)
def left(x,bins):
    v=0
    for b in np.unique(bins): m=bins==b; v+=m.mean()*truth[m].var()
    return v
lq=np.log(d['q'])+.2*rng.standard_normal(n); a=np.digitize(lq,np.percentile(lq,range(5,100,5)))
b=sum(spot(150,40+i,lean=45.).astype(int) for i in range(3)); c=sum(spot(50,60+i,lean=20.).astype(int) for i in range(10)); b10=sum(spot(150,80+i,lean=45.).astype(int) for i in range(10))
print('share of the doubt taken away: hardness of the ground %.0f %%, 3 tries leaning 150 g %.0f %%, 10 tries leaning 150 g %.0f %%, 10 flat with 50 g %.0f %%'%tuple(100*(1-left(None,x)/base) for x in (a,b,b10,c)))
for k in (0,1,3): m=b==k; print('150 g: %d of 3 yes in %.0f of 100 gardens; there the dart gets past 2 cm in %.0f of 100'%(k,100*m.mean(),100*truth[m].mean()))
m=c>=5; print('50 g flat: 5 or more of 10 in %.0f of 100 gardens; there the dart %.0f, else %.1f'%(100*m.mean(),100*truth[m].mean(),100*truth[~m].mean()))
