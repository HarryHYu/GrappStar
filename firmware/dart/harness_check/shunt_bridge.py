"""A bridge between VIN- and VIN+ of the current sensor, or wire 9 on VIN-: what does the dart's own, unchanged program do?   python3 shunt_bridge.py
It builds firmware/dart/sim in a temporary folder, lets the pretended sensor read only a part of the real current, and holds the keys. About 1 minute.
Part = bridge / (bridge + 0.1 ohm): a solder drop of 0.005 ohm leaves 5 %, a hair 3.5 mm long and 0.1 mm thick (0.06 ohm, calculated) leaves 39 %."""
import json, os, re, shutil, socket, subprocess, tempfile, time, urllib.parse, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(H)
def build():
    T = tempfile.mkdtemp(); [shutil.copytree(f"{D}/{x}", f"{T}/{x}", ignore=shutil.ignore_patterns("build", "kedge_sim")) for x in ("sim", "kedge_dart")]
    p = T + "/sim/sim_world.cpp"; s = open(p, encoding="utf-8").read(); a = "  double ma = totalMa();\n  double rangeMv"
    assert s.count(a) == 1; s = s.replace(a, '  static const double part = getenv("PART") ? atof(getenv("PART")) : 1; double ma = totalMa() * part;\n  double rangeMv').replace("#include <math.h>", "#include <math.h>\n#include <stdlib.h>", 1)
    open(p, "w", encoding="utf-8").write(s); subprocess.run(["make", "-s", "-j4", "-C", T + "/sim"], check=True, capture_output=True); return T
def one(exe, part, key, motor, jam, secs):
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    p = subprocess.Popen([exe, "--port", str(port)], env={**os.environ, "PART": str(part)}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    def get(q):
        try: return urllib.request.urlopen(f"http://127.0.0.1:{port}{q}", timeout=3).read().decode()
        except urllib.error.HTTPError as e: return e.read().decode()
    try:
        for _ in range(100):
            try: get("/status"); break
            except OSError: time.sleep(.1)
        time.sleep(1.5); get("/sim/set?rail_v=8" if motor == "drills" else f"/sim/set?{motor}_pos={300 if motor == 'kick' else 0}")
        if jam: get(f"/sim/set?{jam}=1")
        t0 = time.time(); most = 0; sent = 0; stop = None; ev = ""; ran = False
        while time.time() - t0 < secs:
            if time.time() - sent > .15: get(f"/key?c={urllib.parse.quote(key)}&ms=350"); sent = time.time()
            q = json.loads(get("/status")); on = q["motors"][motor] != 0; ran |= on
            if on: most = max(most, abs(q["current_mA"]))
            if ran and not on: stop = time.time() - t0; ev = q["event"]; break
            time.sleep(.03)
        return most, stop, ev or json.loads(get("/status"))["event"]
    finally: p.kill(); p.wait()
if __name__ == "__main__":
    T = build(); exe = T + "/sim/kedge_sim"
    for part, what in ((1, "good"), (0, "wire 9 on VIN-"), (.05, "drop, 0.005 ohm"), (.39, "hair, 0.06 ohm"), (.6, "0.15 ohm"), (-1, "the two wires exchanged")):
        for key, motor, jam in (("1", "deploy", None), ("2", "kick", None), ("3", "drills", None), ("1", "deploy", "deploy_jam")):
            mA, stop, ev = one(exe, part, key, motor, jam, 9.5 if jam else 1.3)
            print(f"{what:24} key {key} {'BLOCKED' if jam else 'free   '}  page shows at most {mA:4.0f} mA   " + (f"stops by itself after {stop:.1f} s: {ev}" if stop else "runs on: " + str(ev)), flush=True)
    shutil.rmtree(T)
