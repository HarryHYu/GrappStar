"""The careful line: what changes when a rover with wheels that turn slowly needs 0.6 of its weight and not 0.3?   python careful.py > careful.txt   (one to two minutes)
0.3 = middle of our guess (0 to 0.8). 0.57 and 0.6 = two numbers of others, ../../report/PULL_TO_WEIGHT.md. The same programs as in the papers, only the share is new. All CALCULATED from GUESSED numbers."""
import os, sys, subprocess
H = os.path.dirname(os.path.abspath(__file__)); N = os.path.join(H, "..")
def run(folder, code): return subprocess.run([sys.executable, "-B", "-c", code], cwd=os.path.join(N, folder), capture_output=True, text=True, check=True).stdout
print("1. HEAVIEST MASS IN ALL that a pull frees, level: at 0.3 / 0.6 / 0.8 of the weight, kg")
for p in (21, 30, 40, 55, 75): print(f"  {p} N: "+" / ".join(f"{p/9.81/s:.1f}" for s in (.3, .6, .8)))
print("\n2. SYSTEM_SUM: heaviest things on top, hold 30 N with 1.5 in reserve, level, wheel share 0.3 / 0.5 / 0.6 / 0.7"); print(run("system_sum", "import system as S\nfor m in S.ROV: print(f'  {m} kg:', ' / '.join(f'{30/1.5/9.81/s-m:.1f}' for s in (.3,.5,.6,.7)))"), end="")
print("\n3. HOW_FAR, second table (how_far_check.py), of 100 sands and throws, in brackets scoop a quarter weaker"); print(run("system_sum", """import re
t=open('how_far_check.py').read().replace('for sh in (.3, .5, .8):','for sh in (.3, .5, .6):').split("    print('TIPPING")[0]
open('_c.py','w').write(t)
import subprocess,sys,os
print(subprocess.run([sys.executable,'-B','_c.py'],capture_output=True,text=True,check=True).stdout,end=''); os.remove('_c.py')"""), end="")
print("\n4. MACHINE: need at 0.3 / 0.6, and share of 480 cases that hold 1.5 times the need, long point"); print(run("set_before/machine", """from holds import *
if __name__ == '__main__':
    for nm in NAMES:
        for m in ROV:
            o=sum([go((nm,68,round(lift(m)*2/3,2),STOP,.01145,.3,w))[1] for w in (0,1)],[]); hi=show(o,0)[2]
            print(f"  {NAMES[nm]:20s} {m} kg: "+' / '.join(f"{100*np.mean(hi >= f*(m+EXTRA)*G*1.5):.0f}" for f in (.3,.5,.6))+f" of 100 at 0.3 / 0.5 / 0.6; need {.3*(m+EXTRA)*G:.0f} / {.5*(m+EXTRA)*G:.0f} / {.6*(m+EXTRA)*G:.0f} N")"""), end="")
