import sys,re,difflib; sys.path.insert(0,"/home/user/grappstar/docs/media/src/toons"); import say, timeline as TL, soundfile as sf, numpy as np; from scipy.signal import resample_poly; from faster_whisper import WhisperModel
W=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=2,download_root="m/w",local_files_only=True); x,sr=sf.read(sys.argv[1],dtype="float32"); x=resample_poly(x.mean(1),1,3).astype(np.float32); ST=[TL.start(k)+a for k,a,d,_ in say.SAY]+[346]
N=lambda s: re.findall(r"[a-z0-9]+",s.lower().replace("thirty four","34").replace("thirty two","32").replace("three months","3 months").replace("fourteen","14").replace("fifty k's","50 ks").replace("forty eight","48").replace("metres","meters").replace("centimetres","centimeters"))
a,b=int(sys.argv[2]),int(sys.argv[3])
for i in range(a,b):
    t=ST[i]; e=min(ST[i+1]-0.05,t+say.SAY[i][2]+1.2); y=np.concatenate([np.zeros(4000,np.float32),x[int((t-0.1)*16000):int(e*16000)],np.zeros(8000,np.float32)]); h=" ".join(g.text.strip() for g in W.transcribe(y,language="en",beam_size=3,initial_prompt="GrappStar, kedging, Spirit, dart.")[0]); r=difflib.SequenceMatcher(None,N(say.SAY[i][3]),N(h)).ratio()
    if r<0.9: print(i,"%.2f"%r,"|",say.SAY[i][3],"|",h,flush=True)
print("checked",a,b)
