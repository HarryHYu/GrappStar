import json,numpy as np
from multiprocessing import Pool
import toysim as T
if __name__=='__main__':
    out={}
    with Pool(4) as P:
        for m,D in ((.36,.05),(1.2,.075),(2.9,.10),(5.0,.12)):
            for k in (0,1):
                for d in (.4,1.0):
                    g=P.map(T.one,[(m,D,k,d,s) for s in range(1,41)])
                    md=lambda x:float(np.median([o[x] for o in g]))
                    out[f'{m}_{D}_{k}_{d}']=r=dict(out=sum(o['out'] for o in g),hole=md('dug'),track=md('track'),back=md('back')/m,fwd=md('fwd')/m,blocked=md('blocked')/m,pressed=sum(o['pressed'] for o in g))
                    print(m,D,k,d,{a:round(b,2) for a,b in r.items()},flush=True)
    json.dump(out,open('match.json','w'))
