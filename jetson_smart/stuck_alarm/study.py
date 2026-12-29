"""Makes the drives, trains the learned detector, compares, writes results.json, model.json and the figures.
    python3 study.py                 (about 5 minutes on 4 cores; SIMULATED)"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim  # noqa: E402
import stuck_alarm as A  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = 50                                              # a rover stuck in its first 5 s never drove: left out


def drives(n, soils, seed, **cam):
    d = sim.simulate(n, soils, seed, **cam)
    keep = (d["ponr"] < 0) | (d["ponr"] >= SKIP)
    d = {k: (v[keep] if np.ndim(v) else v) for k, v in d.items()}
    f, F = A.Features(int(keep.sum())), []
    for t in range(sim.T):
        F.append(f.step(*(d[k][:, t].astype(float) for k in ("current", "wheel", "camera", "pitch", "cmd"))))
    d["F"] = np.stack(F, 1).astype(np.float32)
    return d


def labels(d):
    n, T = d["cmd"].shape
    t = np.arange(T)[None]
    p = d["ponr"][:, None]
    y = (p >= 0) & (t >= p - 40)                                       # no way back now, or within 4 s
    use = (d["cmd"] > 0) & (t >= 20) & (y | (p < 0) | (t < p - 100))
    use &= ~((p >= 0) & (t > p + 50))
    return y, use


def train(d, use_cols, seed=0, steps=2500):
    """a small net by hand (Adam), so that the rover needs nothing but numpy"""
    r = np.random.default_rng(seed)
    y, use = labels(d)
    X, Y = d["F"][use][:, use_cols].astype(float), y[use].astype(float)
    mean, std = X.mean(0), X.std(0) + 1e-6
    X = (X - mean) / std
    w = [r.normal(0, .4, (len(use_cols), 8)), np.zeros(8), r.normal(0, .4, 8), np.array(0.0)]
    m = [np.zeros_like(a) for a in w]
    v = [np.zeros_like(a) for a in w]
    for k in range(1, steps + 1):
        i = r.integers(len(X), size=1024)
        x = X[i]
        h = np.tanh(x @ w[0] + w[1])
        p = 1 / (1 + np.exp(-(h @ w[2] + w[3])))
        e = (p - Y[i]) / len(i)
        eh = np.outer(e, w[2]) * (1 - h ** 2)
        g = [x.T @ eh + 1e-4 * w[0], eh.sum(0), h.T @ e + 1e-4 * w[2], np.array(e.sum())]
        for j in range(4):
            m[j] = .9 * m[j] + .1 * g[j]
            v[j] = .999 * v[j] + .001 * g[j] ** 2
            w[j] = w[j] - .01 * (m[j] / (1 - .9 ** k)) / (np.sqrt(v[j] / (1 - .999 ** k)) + 1e-8)
    return {"use": list(use_cols), "mean": mean.tolist(), "std": std.tolist(), "W1": w[0].tolist(), "b1": w[1].tolist(), "W2": w[2].tolist(), "b2": float(w[3]), "warn_at": .5, "stop_at": .8}


def states(d, det):
    """0 / 1 / 2 for every drive and moment, with the same 0.3 s hold as check()"""
    n, T = d["cmd"].shape
    S = det(d["F"].reshape(n * T, -1)).reshape(n, T)
    out, held = np.zeros_like(S), np.zeros(n, int)
    for t in range(T):
        held = np.where(S[:, t] > 0, held + 1, 0)
        out[:, t] = np.where((held >= 3) & (t >= 20), S[:, t], 0)
    return out


def measure(d, S, level=1):
    """caught, warning time in wheel turns and seconds, false alarms per hour of driving"""
    n, T = S.shape
    on = (S >= level) & (d["cmd"] > 0)
    ponr, turns = d["ponr"], d["turns"]
    onset = np.zeros_like(on)
    quiet = np.full(n, 99)
    for t in range(T):                                                  # a new alarm after 5 s of quiet
        onset[:, t] = on[:, t] & (quiet >= 50)
        quiet = np.where(on[:, t], 0, quiet + 1)
    t = np.arange(T)[None]
    early = np.where(ponr[:, None] < 0, True, t < ponr[:, None] - 150)          # more than 15 s before no return (or never)
    hours = float(((d["cmd"] > 0) & early & (t >= 20)).sum()) / sim.HZ / 3600
    false = onset & early
    slipping = float((d["slip"][false] > .5).mean()) if false.any() else 0.0
    lead_t, lead_s, E = [], [], np.where(ponr >= 0)[0]
    for i in E:
        a = max(0, ponr[i] - 150)
        hit = np.where(on[i, a:ponr[i] + 1])[0]
        if len(hit):
            k = a + hit[0]
            lead_t.append(float(turns[i, ponr[i]] - turns[i, k]))
            lead_s.append((ponr[i] - k) / sim.HZ)
    lead_t, lead_s = np.array(lead_t), np.array(lead_s)
    E_n = max(1, len(E))
    return dict(events=int(len(E)), hours=round(hours, 2), false_per_hour=round(float(false.sum()) / hours, 1), of_these_really_slipping=round(slipping, 2), no_trouble_per_hour=round(float(false.sum()) * (1 - slipping) / hours, 1),
                before=round(len(lead_t) / E_n, 3), turns_median=round(float(np.median(lead_t)), 2) if len(lead_t) else 0,
                seconds_median=round(float(np.median(lead_s)), 1) if len(lead_s) else 0,
                one_turn_ahead=round(float((lead_t >= 1).sum()) / E_n, 3), half_turn_ahead=round(float((lead_t >= .5).sum()) / E_n, 3))


def tune_learned(val, model, target):
    """the warning level that gives `target` false alarms an hour on the validation drives (trained soils)"""
    lo, hi = .02, .995
    for _ in range(11):
        model["warn_at"] = (lo + hi) / 2
        model["stop_at"] = 1.1
        f = measure(val, states(val, lambda F: A.learned(F, model)))["false_per_hour"]
        lo, hi = (model["warn_at"], hi) if f > target else (lo, model["warn_at"])
    model["warn_at"] = hi
    model["stop_at"] = hi + (1 - hi) * .6
    return model


def tune_rule(val, target):
    best = None
    for lost in (.5, .6, .7, .8, .9, .97):
        for amps in (.05, .15, .3, .6, 1.2, 2.0):
            for spun in (.05, .15, .3, .6, 1.0, 1.8, 2.5, 2.9):
                par = dict(lost=lost, amps=amps, spun=spun)
                m = measure(val, states(val, lambda F: A.simple_rule(F, **par)))
                if m["false_per_hour"] <= target and (best is None or m["before"] > best[0]):
                    best = (m["before"], par)
    if best is None:
        raise SystemExit(f"no rule reaches {target} false alarms an hour")
    return best[1]


def decide(d, S, level, delay=5, seed=5):
    """what happens to the rovers that would get stuck, if the wheels are stopped at the alarm (0.5 s later)"""
    r = np.random.default_rng(seed)
    E = np.where(d["ponr"] >= 0)[0]
    W = d["mass"][E] * sim.G
    anchor = r.uniform(10, 38, len(E)) / W * (r.random(len(E)) < .7)          # GUESS: catches in 7 of 10, holds 10 to 38 N (38 N: our sum for good soil, drills all the way in)
    ti = np.full(len(E), -1)
    for k, i in enumerate(E):
        a = max(0, d["ponr"][i] - 150)
        hit = np.where((S[i, a:] >= level) & (d["cmd"][i, a:] > 0))[0]
        if len(hit):
            ti[k] = min(sim.T - 1, a + hit[0] + delay)
    has = ti >= 0
    m = d["margin"][E, np.maximum(ti, 0)]
    rev = has & (m >= 0)
    both = has & (m + anchor >= 0)
    n = max(1, len(E))
    return dict(reverse_frees=round(float(rev.sum()) / n, 3), reverse_then_anchor=round(float(both.sum()) / n, 3),
                anchor_needed=round(float((both & ~rev).sum()) / n, 3))


def main():
    os.makedirs(os.path.join(HERE, "figures"), exist_ok=True)
    print("drives ...", flush=True)
    tr = drives(5000, sim.TRAIN_SOILS, 1)
    val = drives(2000, sim.TRAIN_SOILS, 2)
    test = drives(2500, sim.TRAIN_SOILS, 3)
    new = drives(3000, sim.NEW_SOILS, 4)
    R = {"drives": {k: int(len(v["ponr"])) for k, v in (("train", tr), ("tune", val), ("test", test), ("new_soils", new))},
         "stuck_share": {k: round(float((v["ponr"] >= 0).mean()), 2) for k, v in (("test", test), ("new_soils", new))}}
    allc = list(range(7))
    print("training ...", flush=True)
    model = train(tr, allc)
    R["half_lost"] = {"test": measure(test, states(test, A.simple_rule)), "new_soils": measure(new, states(new, A.simple_rule))}
    print("half lost", json.dumps(R["half_lost"]), flush=True)
    R["at"] = {}
    for target in (20, 40, 70):
        par = tune_rule(val, target)
        mod = tune_learned(val, dict(model), target)
        row = R["at"][str(target)] = {"rule_thresholds": par, "warn_at": round(mod["warn_at"], 3)}
        for name, d in (("test", test), ("new_soils", new)):
            row[name] = {"rule": measure(d, states(d, lambda F: A.simple_rule(F, **par))), "learned": measure(d, states(d, lambda F: A.learned(F, mod)))}
        print(target, json.dumps(row), flush=True)
    model = tune_learned(val, model, 40)
    with open(os.path.join(HERE, "model.json"), "w") as f:
        json.dump(model, f)
    par = R["at"]["40"]["rule_thresholds"]

    bad = drives(3000, sim.NEW_SOILS, 4, cam_noise=.35, seen_for=12)     # blind half of the time, three times the scatter
    R["bad_camera"] = {"blind_share": round(float(np.isnan(bad["camera"]).mean()), 2), "usual_blind_share": round(float(np.isnan(new["camera"]).mean()), 2),
                       "rule": measure(bad, states(bad, lambda F: A.simple_rule(F, **par))), "learned": measure(bad, states(bad, lambda F: A.learned(F, model)))}
    print("bad camera", json.dumps(R["bad_camera"]), flush=True)

    print("signals ...", flush=True)
    R["signals"] = {}
    for sig in ("camera", "wheel", "current", "pitch"):
        without = [c for c in allc if c not in A.USES[sig]]
        alone = list(A.USES[sig])
        row = R["signals"][sig] = {}
        for what, cols in (("without", without), ("alone", alone)):
            m = tune_learned(val, train(tr, cols, steps=1800), 40)
            row[what] = measure(new, states(new, lambda F: A.learned(F, m)))
        print(sig, row["without"]["before"], row["without"]["half_turn_ahead"], row["alone"]["before"], row["alone"]["half_turn_ahead"], flush=True)

    print("decision ...", flush=True)
    late = lambda F: np.where((F[:, 0] > .9) & (F[:, 1] > .8), 1, 0)            # no alarm: a person who sees it stand
    R["decision"] = {}
    for name, d in (("test", test), ("new_soils", new)):
        person = states(d, late)
        row = R["decision"][name] = {"person_alone": decide(d, person, 1, delay=15)}           # reacts 1.5 s after it stands
        for what, det, level in (("with_rule", lambda F: A.simple_rule(F, **par), 1), ("with_learned", lambda F: A.learned(F, model), 1), ("with_half_lost", A.simple_rule, 1)):
            S = states(d, det)
            row[what] = decide(d, np.where(S >= level, 1, person), 1)          # the alarm stops the wheels; if it misses, the person does
        m = d["margin"][d["ponr"] >= 0]
        row["freed_if_never_stopped"] = 0.0
    print(json.dumps(R["decision"]), flush=True)
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(R, f, indent=1)
    figures(R, test, new, model, par)


def figures(R, test, new, model, par):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9})
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.2), sharey=True)
    xs = [int(k) for k in R["at"]]
    for a, name, title in ((ax[0], "test", "soils it was trained on"), (ax[1], "new_soils", "soils it never saw")):
        for det, c in (("rule", "tab:orange"), ("learned", "tab:blue")):
            a.plot([R["at"][str(x)][name][det]["false_per_hour"] for x in xs], [100 * R["at"][str(x)][name][det]["half_turn_ahead"] for x in xs], "o-", color=c, label=det)
        a.set_title("SIMULATED: " + title)
        a.set_xlabel("alarms per hour that led nowhere")
        a.grid(alpha=.3)
    for a, name in ((ax[0], "test"), (ax[1], "new_soils")):
        h = R["half_lost"][name]
        a.plot([h["false_per_hour"]], [100 * h["half_turn_ahead"]], "s", color="black", label="half the way lost")
    ax[0].set_ylabel("warned at least half a turn ahead, %")
    ax[0].legend()
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "figures", "warning_vs_false.png"), dpi=110)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 2.8))
    names = list(R["signals"])
    x = np.arange(len(names))
    full = R["at"]["40"]["new_soils"]["learned"]["half_turn_ahead"]
    ax.bar(x - .2, [100 * R["signals"][n]["without"]["half_turn_ahead"] for n in names], .4, label="all but this one")
    ax.bar(x + .2, [100 * R["signals"][n]["alone"]["half_turn_ahead"] for n in names], .4, label="only this one")
    ax.axhline(100 * full, color="k", lw=1, ls="--", label="all four")
    ax.set_xticks(x, names)
    ax.set_ylabel("warned half a turn ahead, %")
    ax.set_title("SIMULATED, new soils: which signal matters")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "figures", "signals.png"), dpi=110)
    plt.close(fig)

    S = states(new, A.simple_rule)
    i = next(i for i in range(len(S)) if 200 < new["ponr"][i] < 500 and (S[i, :new["ponr"][i] - 60] == 0).mean() > .85 and S[i, new["ponr"][i]] > 0)
    t = np.arange(sim.T) / sim.HZ
    p = new["ponr"][i] / sim.HZ
    fig, ax = plt.subplots(4, 1, figsize=(7, 5.2), sharex=True)
    ax[0].plot(t, new["wheel"][i], label="wheel rim")
    ax[0].plot(t, new["camera"][i], label="camera (gaps: cannot say)")
    ax[0].set_ylabel("m/s")
    ax[0].legend(fontsize=7)
    ax[1].plot(t, new["current"][i])
    ax[1].set_ylabel("current")
    ax[2].plot(t, new["depth"][i])
    ax[2].set_ylabel("pit / radius")
    ax[3].step(t, S[i])
    ax[3].set_yticks([0, 1, 2], ["ok", "warning", "stop"])
    ax[3].set_xlabel("seconds")
    for a in ax:
        a.axvline(p, color="red", lw=1)
        a.set_xlim(max(0, p - 15), min(60, p + 5))
    ax[0].set_title("SIMULATED drive, a soil never seen (%s). Red: no way back" % new["soil"][i])
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "figures", "one_drive.png"), dpi=100)
    plt.close(fig)


if __name__ == "__main__":
    main()
