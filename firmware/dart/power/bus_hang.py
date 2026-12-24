#!/usr/bin/env python3
"""What the dart's program does when the sensor wires (I2C) hang: the real sketch on the PC, with a pretended hang.

    python3 bus_hang.py [--runs 5]

Builds a COPY of ../sim in a temporary folder and adds one knob to the copy: bus_stuck_ms=<n>, "every transfer times out
after 20 ms, for the next n ms". Nothing in ../sim or ../kedge_dart is changed. PRETENDED: a real ESP32 may take another
time per failed transfer, and a real hang may need the 9 clock pulses or never end.
"""
import argparse, collections, concurrent.futures as cf, json, os, shutil, socket, subprocess, sys, tempfile, time
import urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DART = os.path.dirname(HERE)
FOREVER = 600000


def build(tmp):
    d = os.path.join(tmp, "dart")
    os.makedirs(d)
    for n in ("sim", "kedge_dart"):
        shutil.copytree(os.path.join(DART, n), os.path.join(d, n), ignore=shutil.ignore_patterns("build", "kedge_sim"))
    p = os.path.join(d, "sim", "sim_world.cpp")
    s = open(p).read()
    for old, new in (
        ("bool busStuck() { Lock l(mu); return K.busStuck; }",
         "bool busStuck() { Lock l(mu); return K.busStuck || std::chrono::steady_clock::now() < hangEnd; }"),
        ("bool imuAcks() { Lock l(mu); return bnoPresent && !K.imuGone && !K.busStuck; }",
         "std::chrono::steady_clock::time_point hangEnd;\n"
         "bool imuAcks() { Lock l(mu); return bnoPresent && !K.imuGone && !K.busStuck && std::chrono::steady_clock::now() >= hangEnd; }"),
        ('  if (key == "bus_stuck") {',
         '  if (key == "bus_stuck_ms") { hangEnd = std::chrono::steady_clock::now() + std::chrono::milliseconds((long)x); return true; }\n'
         '  if (key == "bus_stuck") {')):
        if s.count(old) != 1:
            sys.exit("the simulator has changed, repair bus_hang.py: " + old)
        s = s.replace(old, new)
    s = s.replace("namespace sim {\n", "#include <chrono>\nnamespace sim {\nextern std::chrono::steady_clock::time_point hangEnd;\n", 1)
    open(p, "w").write(s)
    subprocess.run(["make", "-s", "-j4", "-C", os.path.join(d, "sim")], check=True, stdout=subprocess.DEVNULL)
    return os.path.join(d, "sim", "kedge_sim")


class Dart:
    def __init__(self, exe):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0)); self.port = s.getsockname()[1]
        self.p = subprocess.Popen([exe, "--port", str(self.port)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        t = time.time()
        while True:
            try: self.st(); break
            except OSError:
                if time.time() - t > 10: raise
                time.sleep(0.05)
        time.sleep(1.5)

    def get(self, path):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=8) as r: return r.status, r.read().decode()
        except urllib.error.HTTPError as e: return e.code, e.read().decode()

    def st(self): return json.loads(self.get("/status")[1])
    def sim(self): return json.loads(self.get("/sim/state")[1])
    def set(self, **k): self.get("/sim/set?" + "&".join(f"{a}={b}" for a, b in k.items()))

    def until(self, f, limit):
        t = time.time()
        while time.time() - t < limit:
            s = self.st()
            if f(s): return s
            time.sleep(0.03)
        return None


def moving(s): return any(s["motors"].values())


def case(exe, what, ms):
    """one run; returns (words for the table, seconds until the motors were off or None, slowest answer, watchdog trips)"""
    d = Dart(exe)
    try:
        key = None
        if what == "idle": pass
        elif what == "key held": key = "3"
        elif what == "anchor":
            d.set(soil_at=600); d.get("/auto"); d.until(lambda s: s["seq"].startswith("deploy") and moving(s), 5); time.sleep(1.5)
        elif what == "righting":
            d.set(pose=175); time.sleep(0.5); d.get("/auto"); d.until(lambda s: s["motors"]["kick"] != 0, 6); time.sleep(1.0)
        elif what == "release":
            d.get("/auto"); d.until(lambda s: s["phase"] == "ANCHORED", 60); d.get("/release"); d.until(moving, 5); time.sleep(0.5)
        elif what in ("in flight", "armed"):
            d.get("/arm"); time.sleep(0.5)
            if what == "in flight": d.get("/sim/launch"); time.sleep(0.35)
        if key:
            for _ in range(5): d.get(f"/key?c={key}&ms=350"); time.sleep(0.12)
        d.set(bus_stuck_ms=ms)
        t0 = time.time(); off = None; slow = 0; faults = []; stuck_seen = False
        watch = min(ms / 1000, 6) + 4
        while time.time() - t0 < watch:
            t = time.time()
            if key: d.get(f"/key?c={key}&ms=350")
            s = d.st(); slow = max(slow, time.time() - t)
            if off is None and not moving(s): off = time.time() - t0
            if s["fault"] and s["fault"] not in faults: faults.append(s["fault"])
            stuck_seen |= not s["ina_ok"]
            time.sleep(0.05)
        t = time.time(); s = d.st()
        end = s["phase"] + (" " + s["seq"] if s["phase"] not in ("FAULT",) else "")
        both = "both back" if s["ina_ok"] and s["imu_ok"] else "not back"
        if what in ("in flight", "armed"):
            if what == "armed": d.get("/sim/launch"); time.sleep(4); s = d.st(); end = s["phase"]
            end += ", landing seen" if s["landed"] else ", landing NOT seen"
        code, again = 0, ""
        if faults or (what in ("in flight", "armed") and not s["landed"]):
            code, a = d.get("/auto" if what != "release" else "/release"); again = "sent again: " + ("starts" if code == 200 else "refused (" + a.strip()[:40] + ")")
        t = time.time(); d.get("/stop"); stop = time.time() - t
        slow = max(slow, stop)
        return (faults[0] if faults else "none", end, both if stuck_seen or ms >= 1000 else "never missed", again), off, slow, d.sim()["wdt_trips"]
    finally:
        d.p.terminate(); d.p.wait()


CASES = ("idle", "key held", "anchor", "righting", "release", "armed", "in flight")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--runs", type=int, default=5); ap.add_argument("--only"); a = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        exe = build(tmp)
        jobs = [(w, ms) for w in CASES for ms in (50, 1000, FOREVER) if not a.only or w == a.only]
        with cf.ThreadPoolExecutor(6) as ex:
            fut = {j: [ex.submit(case, exe, *j) for _ in range(a.runs)] for j in jobs}
            print("| Dart is | Bus hangs | Fault | Then | Sensors | Same order again | Motors off after | Slowest answer | Restarts |\n|---|---|---|---|---|---|---|---|---|")
            for (w, ms), fs in fut.items():
                R = [f.result() for f in fs]
                for words, n in collections.Counter(r[0] for r in R).most_common():
                    q = [r for r in R if r[0] == words]; offs = [r[1] for r in q if r[1] is not None]
                    off = "-" if w in ("idle", "armed", "in flight") or not offs else f"{min(offs):.2f} to {max(offs):.2f} s"
                    print(f"| {w} | {'for ever' if ms == FOREVER else f'{ms} ms'} | {words[0]} ({n} of {a.runs}) | {words[1]} | {words[2]} | {words[3] or '-'} | {off} | {max(r[2] for r in q):.2f} s | {max(r[3] for r in q)} |", flush=True)


if __name__ == "__main__":
    main()
