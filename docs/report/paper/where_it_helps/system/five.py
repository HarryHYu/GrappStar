"""Today's 6 kg launcher with the five cheap changes, one throw, no test, step by step. CALCULATED FROM GUESSES."""
from chain import *
S=[("as it is",{}),("+ back out",dict(back=True)),("+ alarm",dict(alarm=True)),("+ heavy nosed blade",dict(way="B2",mass=(6.5,6.5))),("+ rope 3 cm over the deck",dict(rope=3)),("+ test and up to 3 throws (it cannot cock itself)",dict(test=True))]
for two in (False,True):
    w=rovers(40000,1,P,two=two); m=dict(M["today"]); print("SET",1+two)
    for n,d in S: m.update(d); t=pc(play(w,P,**m)); print(f"  {n:52s}{good(t):5.1f}  anchor {t['anchor']:4.1f}")
    print("  light launcher, cocked by hand", round(good(pc(play(w,P,**M["light launcher, cocked by hand"]))),1))
