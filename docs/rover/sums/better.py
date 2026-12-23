"""How much does each change help? Rover 5 kg, wheel base and track 300, deck 15 cm up, dart 4 m."""
import json, math, numpy as np
from model import *
import pull as PU
G0 = 9.81; F = {"firm": .1, "loose sand": .3, "half dug in": .6}
def state(mr=5., ballast=0., stick=0., wb=300., light=0., bat=True, **kw):
    s = PU.setup(mr, wb=wb, mbase=mb0 - light, **kw); c, m = s["c"], s["m"]
    if bat: c = (c * m + .343 * np.array([s["xf"] - wb + 20, c[1], DECK_BOT - 10])) / (m + .343); m += .343      # battery over the rear wheels
    if ballast: c = (c * m + ballast * np.array([s["xf"] - wb, c[1], DECK_BOT + 60])) / (m + ballast); m += ballast
    return dict(s, m=m, c=c, stick=stick)
def tip(s, d, sl=0.):
    g = PU.grav(sl) * s["m"] * G0; t = PU.rope_dir(s, d, 0); c, R = s["c"].copy(), PU.ROPE.copy(); c[1] = R[1] = 0; g[1] = t[1] = 0
    p = np.array([s["xf"] + s["stick"], 0, s["zg"] + (20 if s["stick"] else 0)]); return float(-np.cross(c - p, g)[1] / np.cross(R - p, t)[1])
mb0 = PU.mb
L = {"deck in the middle of the wheels": {}, "front wheels 90 mm ahead of the deck": dict(front=90.), "the same, plate 10 cm high": dict(front=90., H=100.), "the same, and 1 kg over the rear wheels": dict(front=90., H=100., ballast=1.),
     "middle, with two sticks 200 mm ahead": dict(stick=200.), "middle, launcher 0.7 kg lighter": dict(light=.7), "middle, wheel base 200": dict(wb=200.), "middle, wheel base 400": dict(wb=400.)}
out = {}
for nm, kw in L.items():
    s = state(**kw); r = dict(kg=round(s["m"], 1), tip=[round(tip(s, 4., x)) for x in (0, 10, 20)])
    r["drag at which it tips before it moves"] = {sl: [next((x / 100 for x in range(0, 300) if k * PU.need(s, 4., x / 100, sl) > tip(s, 4., sl)), None) for k in (1, .6)] for sl in (0, 10, 20)}
    r["needs dead"] = {k: round(PU.need(s, 4., f, 0)) for k, f in F.items()}; out[nm] = r; print(f"{nm:42s} {r['kg']:5.1f} kg tips at (0/10/20 deg) {r['tip']} | tips before it moves from drag [dead, turning]", r["drag at which it tips before it moves"], "| needs", r["needs dead"])
print("\nheaviest thing (rover and launcher together, kg) the dart can move, no tipping counted: dead / wheels turning")
for g, h in {"settled moist soil": 38, "dug bed": 17, "dry sand": 6}.items():
    out["mass_" + g] = {sl: {k: [round(h * q / G0 * (math.cos(.13) - f * math.sin(.13)) / (math.sin(math.radians(sl)) + f * math.cos(math.radians(sl))), 1) for q in (1, 1 / .6)] for k, f in F.items()} for sl in (0, 10, 20, 30)}; print("  ", g, h, "N", out["mass_" + g])
json.dump(out, open(H + "/better.json", "w"), indent=1)
