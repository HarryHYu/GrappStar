"""the force one drill needs to go in at half its thread speed (6 mm a turn), against depth; and the rope pull that gives it. python need.py RUNS rope.json"""
import sys,os,json,numpy as np
R=sys.argv[1]; J=json.load(open(sys.argv[2])); G=[('need_medium','dry sand, medium'),('need_dense','dry sand, dense'),('need_dug','moist, dug-bed stickiness'),('need_set','moist, settled stickiness'),('need_bed','soft bed 0.12 MPa'),('need_bed_slow','the same, 2.4 mm a turn'),('need_bed_fine','the same as need_bed, finer grains'),('need_firm','middle bed 0.23 MPa')]
def curve(n):
    a=np.genfromtxt(f'{R}/{n}.csv',delimiter=',',names=True); return a['depth_along_mm'],a['soil_push_back_N'],a['torque_Nm']*1e3
def pull(F,k):
    d=J[k]; al=np.array(d['along'])[:-1]; p=np.array(d['pull'])[:-1]
    return 0. if F<=al[0] else (None if F>al.max() else float(np.interp(F,al,p)))
if __name__=='__main__':
    for n,l in G:
        if not os.path.exists(f'{R}/{n}.csv'): continue
        try: L,F,T=curve(n)
        except Exception: continue
        if L.size<5: continue
        print(l,'| to',round(L[-1]),'mm')
        for x in (5,15,30,50):
            m=(L>x-3)&(L<x+3)
            if L[-1]<x: continue
            f=F[m].mean(); print('   %2d mm: push %.2f N (%.2f to %.2f), torque %.0f; rope at 27/35/45/50 deg:'%(x,f,F[m].min(),F[m].max(),T[m].mean()),[ 'tips first' if q is None else round(q,1) for q in (pull(f,k) for k in J)])
