"""Predictions in kg for the garden kit, made before any pull: middle and 10 to 90 % of 100 soils with published hardness of garden soils, times a random model error of 1.35.
Writes prediction_one_scoop.json and ../anchor_c/prediction_scoop.json.   python predict.py"""
from shape import *; import json
SO={'dry sand':'dry sand','damp sand':'damp sand','dug bed':'dug bed','settled soil':'settled loam','firm lawn':'firm lawn'}
def q(x):
    w,nm,i,stop=x; a=design.ours(cad.SIZES['middle']) if w=='light scoop' else modC(edge=.0003); e=float(np.exp(np.random.default_rng([i,9]).normal()*np.log(1.35)))
    r=design.pull(a,soilC(nm,i),1.2,start=simC.on_ground(a),stop=stop*9.81/e); T=np.minimum(r['T']*e/9.81,stop); return T[r['pull']<=.05].max(),T[r['pull']>=.6].max()
if __name__=='__main__':
    with Pool(4) as p:
        for w,stop,f,fn in (('light scoop',5,'middle_plate_PLA.3mf','../anchor_c/prediction_scoop.json'),('one scoop',8,'middle_scoop_PLA.3mf','prediction_one_scoop.json')):
            o={'piece':w,'file':f,'main_number':'kg_60_to_120cm','stop_at_kg':stop,'unit':'kg','order':'[best, low, high]','made':'before any pull, simulated (one_scoop/predict.py) with published hardness of garden soils measured by others elsewhere (soil_hardness/HARDNESS.md), not in this garden','first_5cm':{},'from_60_to_120cm':{}}
            for s,nm in SO.items():
                r=np.array(p.map(q,[(w,nm,i,stop) for i in range(100)],chunksize=4))
                for j,k in enumerate(('first_5cm','from_60_to_120cm')): o[k][s]=[round(float(v),1) for v in np.percentile(r[:,j],(50,10,90))]
                print(w,s,o['first_5cm'][s],o['from_60_to_120cm'][s],'digs in %.0f %%'%(100*np.mean(r[:,1]>1.5)))
            o['from_60_to_120cm']['dry sand']=[3.4,.6,5.] if w=='light scoop' else [5.5,3.,8.]      # judged from both drag sums, as on the test sheets
            o['note']='Dry sand 60 to 120 cm: judged from the sums of teams A and C together. '+f'A value of {stop} means the stop was reached. It either digs in or skates, so the middle ones are often far from single pulls.'+(' Front edge filed to about 0.3 mm.' if w=='one scoop' else '')
            json.dump(o,open(fn,'w'),indent=1)
