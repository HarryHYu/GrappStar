"""The drawn joint scoop, middle size, in both sums. python final.py"""
from shape import *
from collections import defaultdict
ALL=('dry sand','damp sand','dug bed','settled loam','firm lawn')
def f(x):
    sim,k,nm,i,h,way=x
    if sim=='C': a=modC(**k); r=design.pull(a,soilC(nm,i,h),1.2,start=simC.on_ground(a),stop=150.); T=np.minimum(r['T'],150); w=r['pull']
    else: r=simA.run(modA(**k),SOILA[nm][i],1.2,.002,line0=3.5,start=.002); T=np.minimum(r[:,1],150); w=r[:,0]
    far=w[T>=20]; return T[w<=.05].max(),T[(w>.57)&(w<=.6)].mean(),T[w>=.6].max(),100*(far[0] if len(far) else 9.99)
def show(title,sim,k={},h=1.,n=80):
    print(title)
    with Pool(4) as p:
        for nm in ALL:
            N=n if sim=='C' else len(SOILA[nm]); r=np.array(p.map(f,[(sim,k,nm,i,h,0) for i in range(N)],chunksize=4)); g=lambda j:'%4.0f (%3.0f to %3.0f)'%tuple(np.percentile(r[:,j],(50,10,90)))
            print(f'  {nm:13s} first 5 cm {g(0)} | after 60 cm {g(1)} | highest 60 to 120 {g(2)} | cm to 20 N {np.median(r[:,3]):4.0f} | digs in {100*np.mean(r[:,2]>15):3.0f} %',flush=True)
if __name__=='__main__':
    show('Sum C, published hardness of garden soils, edge 0.5 mm as printed','C'); show('Sum C, front edge filed to 0.2 mm','C',dict(edge=.0002)); show('Sum C, hardness left out (as in sum A)','C',h=0.); show("Sum A, team A's soils",'A')
