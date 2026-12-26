import numpy as np, onnxruntime as ort, soundfile as sf
from kokoro_onnx.tokenizer import Tokenizer; from scipy.signal import resample_poly
tk=Tokenizer(); s=ort.InferenceSession("m/kokoro.onnx",providers=["CPUExecutionProvider"])
TX=["Oh man, you won't believe this one!","So, my mate had this idea, right? Instead of pushing the thing out... you throw something ahead, and you PULL!","Sounds silly? Yeah! But honestly... it works!","Well, most of the time."]
S=lambda v: np.fromfile(f"m/{v}.bin",np.float32).reshape(-1,1,256)
for name,st,num in [("man1",0.5*S("am_fenrir")+0.5*S("am_puck"),108),("man2",S("am_fenrir"),114),("man3",0.6*S("am_puck")+0.4*S("am_adam"),106)]:
    out=[]
    for t in TX:
        ids=tk.tokenize(tk.phonemize(t,"en-us")); x=s.run(None,{"input_ids":np.array([[0,*ids,0]],np.int64),"style":st[len(ids)],"speed":np.array([num/100],np.float32)})[0].squeeze(); out+=[resample_poly(x,num,100).astype(np.float32),np.zeros(4300,np.float32)]
    x=np.concatenate(out); sf.write(f"ref/{name}.wav",x/np.abs(x).max()*0.7,24000)
