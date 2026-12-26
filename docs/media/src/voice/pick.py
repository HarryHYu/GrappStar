"""pick.py VOICE: the best take of every line: right words, fits its place, sounds natural, same depth as the others"""
import sys, json, glob, os, numpy as np, soundfile as sf; sys.path.insert(0,"/home/user/grappstar/docs/media/src/toons"); import say; from score import mos, f0
V=sys.argv[1]; T={}; [T.update(json.load(open(p))) for p in glob.glob(f"takes/{V}/table_*.json")]; C=f"takes/{V}/scores.json"; S=json.load(open(C)) if os.path.exists(C) else {}
import time; t0=time.time()
for n,r in sorted(T.items()):
    if n in S or r["sec"]>90: continue
    x,_=sf.read(f"takes/{V}/{n}.wav",dtype="float32"); q=f0(x); S[n]=[round(mos(x),2),round(float(np.median(q)),1) if len(q)>5 else 0]
    if time.time()-t0>50: break
json.dump(S,open(C,"w")); left=[n for n in T if n not in S and T[n]["sec"]<90]
if left: print(len(left),"takes still to score"); sys.exit()
mid=np.median([s[1] for s in S.values() if s[1]]); P={}; bad=[]
for i,(k,a,d,s) in enumerate(say.SAY):
    c=[]
    for n,r in T.items():
        if int(n[:2])!=i or n not in S: continue
        m,p=S[n]; over=max(0,r["sec"]-d)/d; pts=m-6*max(0,0.97-r["same"])-4*max(0,over-0.02)-(1.2*abs(12*np.log2(p/mid))/4 if p else 0.3)-(0.6 if r["sec"]<0.45*d and len(s.split())>5 else 0); c.append((pts,n))
    b=max(c)[1]; r=T[b]; P[str(i)]=dict(file=f"takes/{V}/{b}.wav",sec=r["sec"],room=d,same=r["same"],natural=S[b][0],pitch=S[b][1])
    if r["same"]<0.97 or r["sec"]>d*1.02 or S[b][0]<3.3: bad.append((i,b,r["sec"],d,r["same"],S[b],s,r["heard"]))
json.dump(P,open(f"pick_{V}.json","w"),indent=0); print(V,"middle pitch %.0f Hz, natural %.2f, "%(mid,np.mean([q["natural"] for q in P.values()])),len(bad),"lines to look at")
for b in bad: print(b)
