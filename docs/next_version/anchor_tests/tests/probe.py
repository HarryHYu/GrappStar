"""python probe.py: throws the same values at every reader and prints who takes what. test_limits.py wants every line to agree with limits.json"""
import readers as X, number_limits as M
ODD = ["", "abc", "1e1", "nan", "-1", "0", "0,35", ".35", "0.35", "5", "5,5", "5.", "+5"]


def values(c):
    s = 1 if c.get("whole") else .5 if c["max"] <= 30 else 1; f = lambda x: f"{x:g}"
    return list(dict.fromkeys([*ODD, f(c["min"]), f(c["max"]), f(c["max"] + s), f(c["max"] * 10), "-0.5", f((c["min"] + c["max"]) / 2), f(c["min"] - s)]))


def asks():
    """{number: {reader: [taken or not for each value]}}"""
    q = X.q; g = lambda t, r="1", p="thick stick": f"settled soil,{r},{p},{q(t)},,out,"; J, D = [], {}
    def js(key, name, L): D.setdefault(key, {})[name] = (len(J), len(L)); J.extend(L)
    def py(key, name, f): D.setdefault(key, {})[name] = [f(t) for t in values(M.EVERY[key])]
    V = lambda k: values(M.EVERY[k]); gj = lambda t, r="1": ["garden", dict(soil="settled soil", round=r, piece="thick stick", kg_first_5cm=t, end="out")]
    js("garden_kg", "phone", [gj(t) for t in V("garden_kg")]); py("garden_kg", "laptop", lambda t: X.laptop(g(t))); py("garden_kg", "from_phone", lambda t: X.table(g(t)))
    js("round", "phone", [gj("5", t) for t in V("round")]); py("round", "laptop", lambda t: X.laptop(g("5", q(t)))); py("round", "from_phone", lambda t: X.table(g("5", q(t))))
    js("sand_kg", "phone", [["sand", dict(round="1", piece="cart locked", kg_first_5cm=t, end="out")] for t in V("sand_kg")]); py("sand_kg", "sand_short", lambda t: X.sand(f"dry sand,1,cart locked,{q(t)},,out,"))
    js("scoop_kg", "phone", [["sand", dict(round="7", piece="one scoop", kg_60_to_120cm=t, end="out")] for t in V("scoop_kg")]); py("scoop_kg", "sand_short", lambda t: X.sand(f"dry sand,7,one scoop,,{q(t)},out,")); py("scoop_kg", "paper", lambda t: X.paper("scoop_pulls", f"1,{q(t)},out,") if t else False)
    js("helper_push", "phone", [["push", dict(t=t)] for t in V("helper_push") if t]); D["helper_push"]["sand_short"] = [X.sand("dry sand,1,cart locked,5,,out,", f"# helper_push_kg={t}\n") for t in V("helper_push") if t]
    for key, (w, col, kind, line) in KIT.items():
        x = [[w, {"_col": col, col: t, "part": "first"}] for t in V(key) if t]; js(key, "kit phone", x); D[key]["kit laptop"] = X.kit(x)
        if line: py(key, "paper", lambda t: X.paper(kind, line.format(q(t))) if t else None)
    for key, (w, col, extra) in LATER_KIT.items():
        x = [[w, {"_col": col, col: t, **extra}] for t in V(key) if t]; js(key, "kit phone", x); D[key]["kit laptop"] = X.kit(x)
    one = lambda key, name, f: py(key, name, lambda t: f(t) if t else None)
    one("motor_ma", "after", X.motor); one("table_g", "score", X.table_check); one("rover_kg", "club", lambda t: X.club(mass=t))
    for key, c in (("eye_cm", "came_cm"), ("eye_seconds", "seconds"), ("eye_saw", "saw_percent"), ("eye_light", "light")): one(key, "eye_read", lambda t: X.eye(**{c: t}))
    for key, c in (("slip_came_cm", "came_cm"), ("slip_ruler_cm", "ruler_cm")): one(key, "slip_read", lambda t: X.slip(**{c: t}))
    one("slip_turn_cm", "typed", lambda t: X.typed("slip", "--turn=" + t)); one("lens_m", "typed", lambda t: X.typed("ruler", "--height=" + t))
    for key, i in (("rover_kg", "m"), ("wheel_high_cm", "d"), ("wheel_wide_cm", "w")): D.setdefault(key, {})["wheel page"] = X.wheel_page([{**dict(d="10", w="4", m="4", k="4"), i: t} for t in V(key) if t])
    py("drill_pull_kg", "after", lambda t: X.after("drill", f"ordinary,150,45,right,5,10,15,,{q(t)},") if t else False)
    py("wheel_cup_g", "after", lambda t: X.after("wheel", f"table,1,{q(t)},100,240,") if t else False); a = X.phone(J)
    D = {k: {n: (a[v[0]:v[0] + v[1]] if isinstance(v, tuple) else v) for n, v in d.items()} for k, d in D.items()}
    return {k: {n: [x for x, t in zip(v, V(k), strict=True) if t] if k in {**KIT, **M.LATER} and len(v) == len(V(k)) else v for n, v in d.items()} for k, d in D.items()}


KIT = dict(drill_push_g=("S2", "push_g", "drill", "ordinary,{},45,right,5,10,15,no,"), drill_lean=("S2", "lean_deg", "drill", "ordinary,150,{},right,5,10,15,no,"), drill_mm=("S2", "mm40", "drill", "ordinary,150,45,right,0,0,{},yes,"), drill_pull_kg=("S2", "pull_kg", "", ""),
           hour_push_kg=("S5", "press_kg", "first_hour", "1,{},no,3,100,loose,off,1,"), hour_depth_cm=("S5", "depth_cm", "first_hour", "1,0.9,no,{},100,loose,off,1,"), hour_turn_g=("S5", "turning_g", "first_hour", "1,0.9,no,3,{},loose,off,1,"), hour_kg=("S5", "peak_kg", "first_hour", "1,0.9,no,3,100,loose,off,{},"),
           wheel_cup_g=("S7", "cup_g", "wheel", "table,1,{},100,240,"))
LATER_KIT = dict(t1_lean=("T1", "lean_deg", {"part": "hand"}), t1_push_g=("T1", "push_g", {"part": "hand"}), t1_pull_g=("T1", "pull_g", {"part": "dart"}), t1_seconds=("T1", "seconds", {"part": "hand"}), t1_depth_mm=("T1", "depth_mm", {"part": "hand"}), t1_creep_mm=("T1", "creep_mm", {"part": "dart"}),
                 winch_kg=("S4", "peak_kg", {}), winch_cm=("S4", "cart_cm", {}), winch_slip_cm=("S4", "slip_cm", {}), ribs_cm=("S8", "way_cm", {}), spring_kg=("T8", "kg1", {}), spring_free_mm=("T8", "free_mm", {}), spring_mm=("T8", "mm1", {}))
def want(key):
    V = [t for t in values(M.EVERY[key]) if t or key != "helper_push" and key not in {**KIT, **M.LATER}]; z = key in ("garden_kg", "sand_kg")          # a stick or a cart that is pulled never holds 0
    return V, [not M.why(key, t) and not (z and M.number(t) == 0) for t in V]


if __name__ == "__main__":
    n = 0
    for k, d in asks().items():
        V, w = want(k)
        for r, a in d.items():
            bad = [f"{'takes' if y else 'refuses'} '{t}'" for t, x, y in zip(V, w, a, strict=True) if x != y]; n += len(bad); print(f"{k:14s} {r:11s} {'the same' if not bad else ', '.join(bad)}")
    print(n, "differences")
