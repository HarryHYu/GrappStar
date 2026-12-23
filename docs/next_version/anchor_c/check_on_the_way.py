import sys
import numpy as np
from validate import *
# read off Fig 10 (Wu 2025) and Fig 5 (Sharif 2024) at part of the drag
mid={5:[(.4,500),(.8,1500),(1.2,2400)],6:[(.4,400),(.8,1050),(1.2,1200)],7:[(.4,450),(.8,1500),(1.2,2500),(2.0,3900),(3.2,5400)],8:[(.4,300),(.8,900),(1.2,1600),(2.0,2600),(2.8,3000)],
0:[(.083,9),(.167,17),(.33,23)],3:[(.083,15.5),(.167,18.5),(.33,21.5)]}
al=[]
for j,pts in mid.items():
    o=one((j,PAR));p=np.array(o['pull']);T=np.array(o['T']);s=[(x,m,round(float(np.interp(x,p,T)))) for x,m in pts];al+=[q[2]/q[1] for q in s];print(o['name'],s)
l=np.log(al);print('mean',np.exp(l.mean()),'rms',np.exp(np.sqrt((l**2).mean())))
