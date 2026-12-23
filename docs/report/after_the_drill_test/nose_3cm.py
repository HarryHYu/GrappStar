"""Copy into docs/next_version/anchor_c (third version) and run there. Needs numba. Result: nose_3cm.txt"""
from landing import *
def j(x):
    who,nm,k,h,d=x; a=ours(SIZES[who]); S,_=draw(nm,k,h); r=pull(a,S,.61,start=start(a,d),stop=100.); return min(r['T'][-1],100)>15,r['T'][-1]
if __name__=='__main__':
    with Pool(4) as p:
        for who in ('middle','large'):
            for h in (1.,2.):
                for d in (.002,.03):
                    R=np.array(p.map(j,[(who,nm,k,h,d) for nm in R5 for k in range(40)],chunksize=5)).reshape(5,40,2)
                    print(who,'hardness x',h,'nose mm',d*1000,'; '.join(f"{nm} {100*q[:,0].mean():.0f} %, middle {np.median(q[:,1]):.0f} N" for nm,q in zip(R5,R)),flush=True)
