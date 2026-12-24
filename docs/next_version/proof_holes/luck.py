"""How often luck alone passes our rules.  python3 luck.py > luck.txt"""
from math import comb,sqrt,exp,erf,log
B=lambda n,k,p:sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))
print("2 of 3 passes, if the true share is 0.2 / 0.3 / 0.4 / 0.5:",[round(100*B(3,2,p)) for p in (.2,.3,.4,.5)],"of 100")
print("with a second chance (long point), same share:",[round(100*(1-(1-B(3,2,p))**2)) for p in (.2,.3,.4,.5)],"; second chance needs 3 of 3:",[round(100*(1-(1-B(3,2,p))*(1-p**3))) for p in (.2,.3,.4,.5)])
print("one try says yes:",[round(100*p) for p in (.2,.3,.4,.5)])
print("8 of 10 AND 9 of 10 AND 9 of 10, true shares all 0.8 / 0.9 / 0.95:",[round(100*B(10,8,p)*B(10,9,p)**2) for p in (.8,.9,.95)],"of 100")
print("3 of 3 'screw wins' by luck alone:",round(100*.5**3,1),"of 100")
for s in (.2,.28):
    e=s*sqrt(2)/sqrt(12); print(f"12 rounds, scatter {s:.0%} a pull: the ratio screw / stick is known to a factor of {exp(1.96*e):.2f} up and down; core only (0.83) told from full thread (1.0) in {100*(.5+.5*erf((abs(log(.83))/e-1.96)/sqrt(2))):.0f} of 100")
print("three numbers thrown away at will: best 9 of 12 rounds, true ratio 1, scatter 20 %:"); import random; random.seed(1)
r=[]
for _ in range(20000): x=sorted(random.gauss(0,.2*sqrt(2)) for _ in range(12)); r.append(sum(x[3:])/9)
print("   middle ratio becomes",round(exp(sum(r)/len(r)),2))
