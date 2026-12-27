"""the lines that are new or end earlier now, in the same voice"""
import os,sys,time,numpy as np,soundfile as sf; H="/tmp/claude-0/s/393167444950/scratchpad/voice"; sys.path[:0]=[H+"/hm",H]
import cbq as cb
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
W=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=2,download_root=H+"/m/w",local_files_only=True); wav,sr=sf.read(H+"/mm/sample.wav",dtype="float32"); assert sr==24000
L=dict(moon="Now to the Moon.",throw="In real life, nobody's there to throw it anyways...",mars="Now to Mars.",years="Years of work.",winter="Then winter came.",still="It's still up there.",tugs="So the rope will slow it down in little tugs.",ready="Ready for the next go.",scan="It'll scan the ground ahead.",look="The rover can't see everything, so the dart will look too.",arms="The arms push down, it stands up on its drills, and they bite.")
os.makedirs(H+"/takes/new",exist_ok=True)
for q in range(4,14):
    for k,s in L.items():
        if k not in ("moon","throw"): continue
        t0=time.time(); x=cb.say(s,"man2",wav,seed=100*q+7)
        if x is None: print(k,q,"never ended",flush=True); continue
        e=np.convolve(np.abs(x),np.ones(480)/480,"same"); i=np.where(e>.012*max(e.max()/.2,.3))[0]
        if len(i)==0: continue
        x=x[max(0,i[0]-960):i[-1]+2400]; sf.write(f"{H}/takes/new/{k}_{q}.wav",x,24000); h=" ".join(g.text for g in W.transcribe(resample_poly(x,2,3).astype(np.float32),language="en",beam_size=3)[0]).strip(); print(k,q,"%.2f s |"%(len(x)/24000),h,"| took %.0f"%(time.time()-t0),flush=True)
print("NEW LINES DONE",flush=True)
