"""the shorter lines cut out of the approved recordings, at the quietest place between two words"""
import numpy as np,soundfile as sf; from faster_whisper import WhisperModel; from scipy.signal import resample_poly
W=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=2,download_root="m/w",local_files_only=True)
hear=lambda x:[q for g in W.transcribe(resample_poly(x,2,3).astype(np.float32),language="en",word_timestamps=True)[0] for q in g.words]
J=[("years","01",None,"work"),("winter","08",None,"came"),("still","09",None,"there"),("scan","31",None,"ahead"),("look","34",None,"too"),("tugs","35",None,"tugs"),("arms","37","important bit",None),("ready","42","in",None)]
for k,f,a,b in J[4:]:
    x,sr=sf.read(f"mm/{f}.wav",dtype="float32"); w=hear(x); c=[q.word.strip().lower().strip(".,") for q in w]; e=np.sqrt(np.convolve(x**2,np.ones(360)/360,"same"))
    i=c.index(b) if b else max(j for j,q in enumerate(c) if q==a.split()[-1]); s,t=w[i].end-.10,w[i+1].start+.12; t=max(t,s+.08); m=int(s*sr)+int(np.argmin(e[int(s*sr):int(t*sr)]))
    y=x[:m].copy() if b else x[m:].copy()
    if b: y[-600:]*=np.linspace(1,0,600); y=np.concatenate([y,np.zeros(1800,np.float32)])
    else: y[:360]*=np.linspace(0,1,360)
    sf.write(f"takes/new/{k}_cut.wav",y,sr); print("%-7s %.2f s, level at the cut %.4f of %.2f |"%(k,len(y)/sr,e[m],e.max())," ".join(q.word.strip() for q in hear(y)),flush=True)
