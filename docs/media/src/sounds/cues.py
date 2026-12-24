"""When does what move? Read out of the recipes (films.py, cut15.py, cut60.py) and the same frame data as the pictures, so a sound cannot slip away from
its picture: nothing here is a time typed in by hand. No Blender needed; the recipes are read as text, not run."""
import ast, json, math, os, re, sys, types
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); REPO = os.environ.get("GS_REPO") or os.path.abspath(os.path.join(SRC, "..", "..", "..")); sys.path.insert(0, SRC); sys.dont_write_bytecode = True
from mission import Mission, Flight                                # noqa: E402  (the pictures use the same two)
import build_plan as BP                                            # noqa: E402
FPS = 24
_tree = lambda f: ast.parse(open(os.path.join(SRC, f), encoding="utf-8").read())
_FILMS = {n.name: n for n in _tree("films.py").body if isinstance(n, ast.FunctionDef) and any(isinstance(d, ast.Call) and getattr(d.func, "id", "") == "film" for d in n.decorator_list)}
NEAR = float(re.search(r"^NEAR = ([\d.]+)", open(os.path.join(SRC, "shots.py"), encoding="utf-8").read(), re.M).group(1)); GZ = -173.0


def constants(f, names):
    """the values of plain assignments in a recipe (CUTS, END, FADE ...)"""
    out = {}
    for n in ast.walk(_tree(f)):
        if isinstance(n, ast.Assign):
            for t in n.targets:
                L = list(zip(t.elts, n.value.elts)) if isinstance(t, ast.Tuple) and isinstance(n.value, ast.Tuple) else [(t, n.value)]
                for a, v in L:
                    if getattr(a, "id", "") in names and a.id not in out:
                        try: out[a.id] = eval(compile(ast.Expression(v), f, "eval"), {"__builtins__": {}})
                        except Exception: pass
    miss = [q for q in names if q not in out]
    if miss: raise SystemExit(f"{f} has no {', '.join(miss)} any more: sounds/cues.py has to be looked at")
    return out


def first_of(name): return name[:-1] if name[-1:] in "23" and name[:-1] in _FILMS else name                  # f_pull2 is the second version of f_pull, g_home3 the third of g_home
def _recipe(name):
    """a second version has its own recipe in films.py, or else that of the first one"""
    if name not in _FILMS and first_of(name) not in _FILMS: raise SystemExit(f"films.py has no {name}")
    return _FILMS.get(name) or _FILMS[first_of(name)]


def frames(name): return int(round(float(ast.literal_eval(next(d for d in _recipe(name).decorator_list if getattr(d.func, "id", "") == "film").args[0])) * FPS))
def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)


def _higher():
    """the class Higher out of outside2.py (the way home with the launcher on the rover), without the rest of that file, which needs Blender"""
    want = ("DECK", "SINK", "LIFT", "Higher"); env = dict(np=np, math=math)
    for n in _tree("outside2.py").body:
        if getattr(n, "name", "") in want or isinstance(n, ast.Assign) and any(getattr(a, "id", "") in want for t in n.targets for a in ast.walk(t)): exec(compile(ast.Module([n], []), "outside2.py", "exec"), env)
    return env["Higher"]


def _follow(fn, env):
    """works out the plain assignments of a recipe one after the other (times, ways, the camera's place); what needs Blender is left out"""
    for n in fn.body:
        if isinstance(n, (ast.Assign, ast.AugAssign)):
            try: exec(compile(ast.Module([n], []), fn.name, "exec"), env)
            except Exception: pass
    return env


class Film:
    """one film: tm(film seconds) -> mission seconds, cam: place, target, lens of the camera"""
    def __init__(s, name):
        one = first_of(name); s.name, s.n = name, frames(name); s.sec = s.n / FPS; s.m = Mission(near=NEAR if one in ("e_drills", "f_pull", "g_home") else 0.0); s.e = s.m.ev; s.F = Flight(s.m) if one == "c_flight" else None; s.pts = s.cam = None; got = []; safe = {k: __builtins__[k] if isinstance(__builtins__, dict) else getattr(__builtins__, k) for k in "float int abs min max sum len range round sorted tuple list dict zip enumerate map".split()}
        def tmap(p): a = np.array(p, float); got.append(a); return lambda t: float(np.interp(t, a[:, 0], a[:, 1]))          # a recipe may have more than one (m_glass_launcher)
        def fresh(): return dict(e=s.e, F=s.F, tmap=tmap, np=np, math=math, ease=ease, FPS=FPS, OPT={}, O2=types.SimpleNamespace(Higher=lambda m: _higher()(m)), S=types.SimpleNamespace(NEAR=NEAR, GZ=GZ), Mission=lambda near=0.0: s.m, Flight=lambda *a, **k: Flight(*a, **k), FILMS={k: (None, frames(k)) for k in _FILMS}, __builtins__=safe)
        for q in dict.fromkeys((name if name in _FILMS else one, one)):                                                    # a second version that only says what is different takes the rest from the first one
            fn = _FILMS[q]; got.clear(); env = _follow(fn, fresh())
            for n in ast.walk(fn):
                if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "tmap" and not got: got.append(np.array(eval(compile(ast.Expression(n.args[0]), q, "eval"), env), float))
                if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "camera" and s.cam is None:
                    try: s.cam = [eval(compile(ast.Expression(a), q, "eval"), env) for a in n.args[:3]]
                    except Exception: pass
            if not hasattr(s, "env") or got and s.pts is None: s.env, s.fn = env, fn
            if got and s.pts is None: s.pts = got[0]; s.F = env["F"]
        if s.pts is None and not one.startswith(("turn", "h_", "i_", "k_")): raise SystemExit(f"films.py: no tmap in {name} any more")

    def inner(s, names, t):
        """values that the recipe works out for every picture itself (k_glass: how far the leg, the arms, the drills are; m_glass_launcher: J["winch_drum"] and so on), at film seconds t:
        name -> row. The part of the recipe that is done for every picture is followed line by line; lines that need Blender are left out"""
        fr = next(q for q in s.fn.body if isinstance(q, ast.FunctionDef) and q.name == "fr"); todo = [compile(ast.Module([q], []), s.name, "exec") for q in fr.body]; ask = {k: compile(k, s.name, "eval") for k in names}; out = {k: np.zeros(len(t)) for k in names}
        for i, v in enumerate(t):
            env = dict(s.env, i=float(v) * FPS, piv=types.SimpleNamespace())
            for c in list(todo):
                try: exec(c, env)
                except Exception:
                    if i: raise
                    todo.remove(c)
            for k, c in ask.items():
                try: out[k][i] = eval(c, env)
                except Exception: raise SystemExit(f"films.py: {s.name} has no {k} any more")
        return out

    def rover(s, t):
        """where the launcher stands (mm along the field)"""
        x, v = s.J("rover", t), s.env
        try: return x + float(v["end"] - v["way"] - v["gx"][0])                                                           # f_pull2 shows the last piece of the way only
        except (KeyError, TypeError, IndexError): return x

    def rate(s, t):
        """seconds of the calculation for one second of film"""
        return np.gradient(s.tm(t), t)

    def tm(s, t): return np.interp(t, s.pts[:, 0], s.pts[:, 1])
    def at(s, mission_t): return float(np.interp(mission_t, s.pts[:, 1], s.pts[:, 0]))             # film second of a moment of the mission
    def J(s, k, t):
        """a joint at film seconds t"""
        if not s.env.get("CAMS") or "H" not in s.env: return np.interp(s.tm(t), s.m.t, s.m.J[k])
        H, c = s.env["H"], s.env["c"]                                                             # g_home3: the winch turns more, because the launcher stands higher; and where the film jumps in time (a new camera), nothing has turned
        if not hasattr(s, "_j"): T = s.m.t[(s.m.t >= s.pts[0, 1] - 1) & (s.m.t <= s.pts[-1, 1] + 1)]; s._j = T, [H.joints(float(q)) for q in T]
        f = lambda q: np.interp(s.tm(q), s._j[0], [j[k] for j in s._j[1]]); t = np.asarray(t, float); x = f(np.where((t > c - 1e-4) & (t < c), c - 1e-4, t)); return np.where(t >= c, x - float(f(c) - f(c - 1e-4)), x)
    def S(s, k, t): return np.interp(s.tm(t), s.m.t, s.m.states[k])

    def pan(s, p, at=0.0):
        """a point of the scene (metres) -> -1 left edge .. 1 right edge of the picture, and its distance. at: film second, for a film with two cameras"""
        cam = s.env["CAMS"][int(at >= s.env["c"])] if s.env.get("CAMS") else s.cam; l, t, lens = np.array(cam[0], float), np.array(cam[1], float), float(cam[2]); f = t - l; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r); q = np.asarray(p, float) - l; z = max(q @ f, 0.05); return float(q @ r / z * lens / 18.0), float(np.linalg.norm(q))


def crossings(t, x, at):
    """moments where x passes one of the values at (up or down): (time, direction)"""
    k = np.searchsorted(np.asarray(at), x); i = np.nonzero(np.diff(k))[0]; return [(float(t[j]), int(np.sign(x[j + 1] - x[j]))) for j in i]


def runs(t, v, lim, gap=0.0):
    """stretches in which |v| is over lim: (from, to, sign)"""
    on = np.abs(v) > lim; d = np.diff(np.r_[0, on.astype(int), 0]); a, b = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]; out = []
    for i, j in zip(a, b):
        sg = float(np.sign(v[(i + j) // 2]))
        if out and t[i] - out[-1][1] <= gap and out[-1][2] == sg: out[-1][1] = float(t[j - 1])
        else: out.append([float(t[i]), float(t[j - 1]), sg])
    return out


# ------------------------------------------------------------------------------------------------ the landing on the back (d_righting)
class Landing:
    """the same computed landing as in the picture: height and speed of the hull's two ends, how hard the ground pushes, the angles"""
    def __init__(s, file=None):
        """file: the landing of d_righting2, written by export_landing.mjs"""
        d = json.load(open(file or os.path.join(REPO, "base/out/system/landing/sim_pick_d51_cap.json"))); c = {k: i for i, k in enumerate(d["cols"])}; a = np.array([[r[c[k]] for k in ("t", "px", "py", "pz", "qw", "qx", "qy", "qz", "vx", "vy", "vz", "wx", "wy", "wz", "leg_deg", "podL_deg", "tilt")] for r in d["rows"] if r[0] < (10.5 if file else 10)], float); H = d["meta"]["hull"]
        if file: q = np.arange(a[0, 0], a[-1, 0], 0.002); a = np.stack([q] + [np.interp(q, a[:, 0], k) for k in a.T[1:]], -1)          # even steps of time, as in the first one
        s.t = a[:, 0]; w, x, y, z = a[:, 4:8].T; X = np.c_[1 - 2 * (y * y + z * z), 2 * (x * y + w * z), 2 * (x * z - w * y)]; s.leg, s.pod, s.tilt = a[:, 14], a[:, 15], a[:, 16]; v, om = a[:, 8:11], a[:, 11:14]; ends = {"nose": H["cgX"] - H["nose"], "tail": H["cgX"] - H["len"]}; s.h, s.slip = {}, {}
        for k, l in ends.items(): r = X * l / 1000; r[:, 1] -= H["r"] / 1000; q = v + np.cross(om, r); s.h[k] = a[:, 2] + r[:, 1]; s.slip[k] = np.hypot(q[:, 0], q[:, 2])
        g = np.gradient(v, s.t, axis=0); g[:, 1] += 9.81; s.push = np.linalg.norm(g, axis=1); s.v = np.linalg.norm(v, axis=1); s.w = np.linalg.norm(om, axis=1)


# ------------------------------------------------------------------------------------------------ the building films
def shapes(name=""):
    """the folder with the shapes of a film; farm.sh says which films do not take the first ones"""
    d = os.path.join(SRC, "data"); sh = next((q for q in open(os.path.join(SRC, "farm.sh"), encoding="utf-8") if "export GS_DATA=" in q), "")
    for q in sh.split(";;"):
        w = re.search(r"data/(\w+)/base\.json", q)
        if w and name in re.findall(r'" (\w+) "', q) and os.path.exists(os.path.join(d, w.group(1), "base.json")): return os.path.join(d, w.group(1))
    return d


def arrivals(name):
    """every group of parts: the moment it is home (nearer than about two dots of the picture), its parts, how far the last bit was, turns of a screw"""
    BP.DATA = shapes(name); call = next((n for n in ast.walk(_recipe(name)) if isinstance(n, ast.Call) and re.search(r"_plan\d*$", getattr(n.func, "attr", ""))), None)
    pl = eval(compile(ast.Expression(call), name, "eval"), dict(BP=BP, OPT={}, float=float, int=int)) if call else BP.dart_plan() if name.startswith("h") else BP.launcher_plan(); lim = 0.35 if name.startswith("h") else 1.0; out = []
    for e in pl.ev:
        t = np.linspace(e.t0, e.t0 + e.dur, 400); d = np.array([np.linalg.norm(e.at(q)) for q in t]); far = np.nonzero(d > lim)[0]; out.append(dict(t=float(t[min(far[-1] + 1, 399)]) if len(far) else e.t0, t0=e.t0, end=e.t0 + e.dur, ids=e.ids, turns=e.turns, way=float(d[0]), last=float(np.linalg.norm(e.pts[-2] - e.pts[-1]))))
    return pl, sorted(out, key=lambda q: q["t"])


def sizes(name=""):
    """length, width, thickness (mm, large to small) and material of every part of both machines"""
    out = {}; P = json.load(open(os.path.join(REPO, "kedge/out37/parts.json")))
    for p in P["parts"]: out["d:" + p["name"]] = (sorted((float(v) for v in p["dims"]), reverse=True) if p.get("dims") else [10.0, 6.0, 4.0], p.get("material") or "bought")
    B = json.load(open(os.path.join(shapes(name), "base.json"))); z = np.load(os.path.join(shapes(name), "base_mesh.npz"))
    for k, p in B["parts"].items():
        if k + "|v" in z.files: v = z[k + "|v"]; out[k] = (sorted((float(q) for q in v.max(0) - v.min(0)), reverse=True), p.get("material") or "bought")
    return out


def places(name=""):
    """middle of every part in the machine's own frame (mm)"""
    out = {k: v for k, v in json.load(open(os.path.join(shapes(name), "build.json")))["mid"].items()}; B = json.load(open(os.path.join(shapes(name), "base.json"))); z = np.load(os.path.join(shapes(name), "base_mesh.npz"))
    for k, p in B["parts"].items():
        if k + "|v" in z.files: v = z[k + "|v"]; m = np.array(p["m"], float).reshape(3, 4); out[k] = list(m[:, :3] @ ((v.min(0) + v.max(0)) / 2) + m[:, 3])
    return out


# ------------------------------------------------------------------------------------------------ the two cuts
def cut(name):
    """[(film or picture, first frame, frames, frames of the fade into the next one)], frames in all: the same sums as in cut15.py and cut60.py"""
    if name == "cut15": c = constants("cut15.py", ("CUTS", "END", "FADE")); L = [(a, b, n, 0) for a, b, n in c["CUTS"]]; L[-1] = L[-1][:3] + (c["FADE"],); return L + [("end", 0, c["END"], 0)], sum(q[2] for q in L) + c["END"] - c["FADE"]
    if name == "cut60":
        c = constants("cut60.py", ("CUTS", "END", "FADE", "TOTAL")); C, F = c["CUTS"], c["FADE"]; want = c["TOTAL"] - c["END"] + F * len(C); k = want / sum(q[2] for q in C); n = [int(round(q[2] * k)) for q in C]; n[-1] += want - sum(n)
        return [(q[0], 0 if q[0].endswith(".jpg") else max(0, min(q[1], frames(q[0]) - m)), m, F) for q, m in zip(C, n)] + [("end", 0, c["END"], 0)], c["TOTAL"]
    if name == "loop_shot":
        t = open(os.path.join(SRC, "loop.py"), encoding="utf-8").read(); LEN, X = (int(v) for v in re.search(r"LEN, X = (\d+), (\d+)", t).groups()); A = int(re.search(r"A, B = (\d+)", t).group(1)); s0 = int(re.search(r"start_frame=(\d+):end_frame=\{\d+ \+ A\}", t).group(1)); return [("b_shot2", s0, A, 0), ("c_flight2", 0, LEN + X - A, 0)], LEN, X
    raise SystemExit(name)


if __name__ == "__main__":
    for f in _FILMS: q = Film(f); print(f, q.n, "frames", "" if q.pts is None else np.round(q.pts, 3).tolist(), "camera", q.cam)
    for c in ("cut15", "cut60", "loop_shot"): print(c, cut(c))
    for k in ("h_build_dart", "i_build_launcher"): print(k, [(round(a["t"] * FPS, 1), a["ids"][0]) for a in arrivals(k)[1]])
