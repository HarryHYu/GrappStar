"""which take for which line of the shorter script: unchanged lines keep their old sound, new ones come from takes/new (the choice in NEW)"""
import json,re,subprocess,sys,numpy as np,soundfile as sf,parselmouth as pm; sys.path.insert(0,"/home/user/grappstar/docs/media/src/toons"); import say
H="/tmp/claude-0/s/393167444950/scratchpad/voice/"; old=json.load(open(H+"pick4_v3film.json")); src=subprocess.run(["git","-C","/home/user/grappstar","show","109218233:docs/media/src/toons/say.py"],capture_output=True,text=True).stdout; g={"__name__":"old"}; exec(src,g); O={s:old[str(i)] for i,(_,_,_,s) in enumerate(g["SAY"])}
K={"It could do more than get unstuck.":"more","Down into craters, up hills, or pull out a friend.":"uses","Now to the Moon.":"moon","In real life, nobody's there to throw it anyways...":"throw","Now to Mars.":"mars","Years of work.":"years","Then winter came.":"winter","It's still up there.":"still","So the rope will slow it down in little tugs.":"tugs","Ready for the next go.":"ready","It'll scan the ground ahead.":"scan","The rover can't see everything, so the dart will look too.":"look","The arms push down, it stands up on its drills, and they bite.":"arms"}
NEW=dict(q.split("=") for q in sys.argv[1:]); P={}
for i,(k,a,d,s) in enumerate(say.SAY):
    if s in O: P[str(i)]=O[s]; continue
    f=H+"takes/new/%s_%s.wav"%(K[s],NEW[K[s]]); x,sr=sf.read(f); q=pm.Sound(x,sr).to_pitch_ac(.01,55,pitch_ceiling=260).selected_array["frequency"]; P[str(i)]=dict(file=f,pitch=float(np.median(q[q>0])),sec=len(x)/sr); print("%-60s %s %.2f s of %.1f, pitch %.0f"%(s,f[-12:],len(x)/sr,d,P[str(i)]["pitch"]))
json.dump(P,open(H+"pick4.json","w")); print(len(P),"lines,",sum(s in O for _,_,_,s in say.SAY),"unchanged")
