"""Anchor C as drawn (middle and large) with the published hardness of garden soils.  python old_c.py"""
from shape import *
def q(x): w,nm,i=x; a=design.ours(cad.SIZES[w]); r=design.pull(a,soilC(nm,i),1.2,stop=150.); return min(r['T'][r['pull']>=.6].max(),150)
if __name__=='__main__':
    with Pool(4) as p:
        for w in ('middle','large'):
            for nm in ('dry sand','damp sand','dug bed','settled loam','firm lawn'): v=np.array(p.map(q,[(w,nm,i) for i in range(80)],chunksize=4)); print(w,nm,'middle %.0f N, digs in %.0f %%'%(np.median(v),100*np.mean(v>15)))
