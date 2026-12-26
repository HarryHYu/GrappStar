"""Chatterbox Turbo on the processor. import cb; cb.say(text, ref wav (24 kHz mono float), seed) gives 24 kHz mono float."""
import os, numpy as np, onnxruntime as ort
from tokenizers import Tokenizer
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "m"); SR = 24000
START, STOP, SIL = 6561, 6562, 4299
o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get("TH", 4)); o.log_severity_level = 3
S = {k: ort.InferenceSession(f"{M}/{f}.onnx", o, providers=["CPUExecutionProvider"]) for k, f in dict(enc="speech_encoder_q4", emb="embed_tokens_fp16", lm="language_model_q4", dec="conditional_decoder").items()}
T = Tokenizer.from_file(f"{M}/tokenizer.json"); R = {}
FL = {"tensor(float16)": np.float16, "tensor(float)": np.float32}


def ref(name, wav):
    if name not in R: R[name] = S["enc"].run(None, {"audio_values": wav[None].astype(np.float32)})
    return R[name]


def say(text, name, wav, seed=0, temp=0.8, top_p=0.95, rep=1.2, most=600):
    g = np.random.default_rng(seed); cond, ptok, semb, sfeat = ref(name, wav); lm = S["lm"]
    ids = np.array([T.encode(text).ids], np.int64); out = [START]; past = None; pos = None
    for i in range(most):
        e = S["emb"].run(None, {"input_ids": ids})[0]
        if i == 0:
            e = np.concatenate((cond.astype(e.dtype), e), 1); n = e.shape[1]; att = np.ones((1, n), np.int64); pos = np.arange(n, dtype=np.int64)[None]
            past = {q.name: np.zeros((1, 16, 0, 64), FL[q.type]) for q in lm.get_inputs() if "past_key_values" in q.name}
        want = {q.name: q.type for q in lm.get_inputs()}
        r = lm.run(None, dict(inputs_embeds=e.astype(FL[want["inputs_embeds"]]), attention_mask=att, position_ids=pos, **past))
        z = r[0][0, -1].astype(np.float64); u = np.unique(out); z[u] = np.where(z[u] < 0, z[u] * rep, z[u] / rep); z /= temp
        k = np.argsort(-z)[:1000]; p = np.exp(z[k] - z[k[0]]); p /= p.sum(); c = np.cumsum(p); m = max(1, int(np.searchsorted(c, top_p)) + 1); p = p[:m] / p[:m].sum()
        t = int(g.choice(k[:m], p=p)); 
        if t == STOP: break
        out.append(t); ids = np.array([[t]], np.int64); att = np.ones((1, att.shape[1] + 1), np.int64); pos = pos[:, -1:] + 1
        for j, q in enumerate(past): past[q] = r[1 + j]
    else: return None
    s = np.array([[x for x in out[1:] if x < START] + [SIL] * 3], np.int64)
    return S["dec"].run(None, dict(speech_tokens=np.concatenate([ptok, s], 1), speaker_embeddings=semb, speaker_features=sfeat))[0].squeeze().astype(np.float32)
