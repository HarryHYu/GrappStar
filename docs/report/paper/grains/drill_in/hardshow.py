import os; from show import ts; import numpy as np
for n in ["hard_dry","hard_3k","hard_10k","hard_30k","hard_30k_stiff","cone_dry","cone_3k","cone_10k","cone_30k","cone_100k","conef_dry","conef_30k","conef_100k","conef_300k"]:
    if not os.path.exists(f'r/{n}.csv'): continue
    a=ts(n)
    if a.size<3: continue
    L=a['depth_along_mm']; F=a['soil_push_back_N']; m=lambda k:F[(L>k-3)&(L<k+3)].mean()
    print(n,{k:(round(float(m(k)),2) if n[0]=='h' else '%.2f N = %.3f MPa'%(m(k),m(k)/100)) for k in (10,15,20,25,30,35,40) if L[-1]>=k})
