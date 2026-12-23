"""Would a sharper or heavier nose bite? Share of 24 random soils in which the large anchor holds 38 N after 60 cm, hardness as anchor B.
Also: highest force between 60 and 120 cm in dry sand, ours against the model of the rival. Run: python bite.py"""
from compare import *
def b(x):
    kw,nm,k=x; a=ours(SIZES['large'],kw.get('ballast'),**{q:v for q,v in kw.items() if q!='ballast'}); S,_=draw(nm,k,1.)
    r=pull(a,S,.61,start=on_ground(a),stop=100.); return min(r['T'][-1],100)>=38
def pk(x):
    n,s=x; a=rival() if n=='rival' else ours(SIZES[n]); r=pull(a,SOILS[s],1.2); return r['T'][r['pull']>=.6].max()
if __name__=='__main__':
    V=[('first drawing: edge 1.5 mm, nose 19 mm wide',dict(edge=.0015,tip=.12,mid=None)),('as drawn now: edge 0.5 mm, nose 4 mm wide',{}),('the same, worn to 1 mm',dict(edge=.001)),('edge 0.2 mm (filed, or steel)',dict(edge=.0002)),
       ('as drawn, 60 g on the nose',dict(ballast=.06)),('as drawn, no coins',dict(ballast=0.))]
    with Pool(4) as p:
        print(list(R5))
        for n,kw in V: r=np.array(p.map(b,[(kw,nm,k) for nm in R5 for k in range(24)],chunksize=4)).reshape(5,24); print(f'{n:48s}',np.round(100*r.mean(1)).astype(int),'%')
        ds=['dry sand, loose','dry sand, middle','dry sand, firm']
        for n in ('rival','small','middle','large'): print(n,'peak 60 to 120 cm',np.round(p.map(pk,[(n,s) for s in ds])).astype(int))
