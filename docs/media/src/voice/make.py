"""make.py VOICE TAKES [from to]: every line of say.py in several takes; keeps takes/VOICE/NN_s.wav and a table with length, words heard, pitch movement."""
import os, sys, json, re, difflib, time, numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, "/home/user/grappstar/docs/media/src/toons")
import cb, say
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
V, N = sys.argv[1], int(sys.argv[2]); a, b = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, len(say.SAY))
D = f"{H}/takes/{V}"; os.makedirs(D, exist_ok=True); W = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=2, download_root=f"{H}/m/w")
wav, sr = sf.read(f"{H}/ref/{V}.wav", dtype="float32"); assert sr == 24000
SPOKEN = {"kedging": "kejjing", "k's.": "kays.", "GrappStar.": "Grapp Star.", "thirty four": "thirty-four", "NASA": "Nasa"}
def spoken(s):
    for x, y in SPOKEN.items(): s = s.replace(x, y)
    return s
NUM = {"3": "three", "5": "five", "34": "thirtyfour", "14": "fourteen", "32": "thirtytwo", "48": "fortyeight", "50": "fifty", "2004": "2004", "1": "one", "2": "two", "6th": "sixth", "k's": "kays", "ks": "kays", "centimeters": "centimetres", "meters": "metres", "center": "centre"}
def norm(s):
    s = s.lower().replace("-", "").replace("thirty four", "thirtyfour").replace("thirty two", "thirtytwo").replace("forty eight", "fortyeight").replace("one sixth", "onesixth").replace("1/6", "onesixth").replace("1:48", "one fortyeight").replace("148", "one fortyeight")
    return [NUM.get(w, w) for w in re.findall(r"[a-z0-9']+", s)]
def trim(x):
    e = np.convolve(np.abs(x), np.ones(480) / 480, "same"); k = np.where(e > 0.012 * max(e.max() / 0.2, 0.3))[0]
    if len(k) == 0: return x[:1]
    return x[max(0, k[0] - 960):k[-1] + 2400]
P = f"{D}/table_{a}.json"; tab = json.load(open(P)) if os.path.exists(P) else {}
for i in range(a, b):
    k, t, room, s = say.SAY[i]
    for q in range(N):
        n = f"{i:02d}_{q}"
        if n in tab: continue
        t0 = time.time(); x = cb.say(spoken(s), V, wav, seed=1000 * q + i)
        if x is None: tab[n] = dict(sec=99, same=0, heard="never ended"); continue
        x = trim(x); sf.write(f"{D}/{n}.wav", x, 24000); sec = len(x) / 24000
        heard = " ".join(g.text for g in W.transcribe(resample_poly(x, 2, 3).astype(np.float32), language="en", beam_size=3, initial_prompt="GrappStar, kedging, Spirit, dart.")[0]).strip()
        r = difflib.SequenceMatcher(None, norm(s), norm(heard)).ratio(); tab[n] = dict(sec=round(sec, 2), room=room, same=round(r, 2), heard=heard, took=round(time.time() - t0, 1))
        print(n, "%.1f of %.1f s" % (sec, room), "LONG" if sec > room else "", "%.2f" % r, "" if r > 0.97 else heard, "took %.0f" % (time.time() - t0), flush=True)
    json.dump(tab, open(P, "w"), indent=0)
print("DONE", V)
