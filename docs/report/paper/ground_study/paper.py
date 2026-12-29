"""Makes paper.html and curve.svg with every measured number read from the result files.  python paper.py && node make.js"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); EYE = os.path.join(HERE, "..", "..", "..", "..", "jetson_smart", "ground_eye", "results")
def load(*p): return json.load(open(os.path.join(*p)))
N, R, S, C, K = load(EYE, "numbers.json"), load(EYE, "numbers_by_robot.json"), load(HERE, "spots.json"), load(HERE, "compare.json"), load(HERE, "curve.json")
P = {"everyday": N["coco"], "car": N["goose"], "robot": R["spot"], "excavator": R["excavator"]}
NAME = {"everyday": "Everyday photos", "car": "Off-road, from a car", "robot": "From a walking robot", "excavator": "From an excavator"}
pct = lambda v: f"{100 * v:.0f} %"
def table(head, rows, first=1):
    cell = lambda t, v, i: f"<{t}{' class=n' if i >= first else ''}>{v}</{t}>"
    return "<table><tr>" + "".join(cell("th", v, i) for i, v in enumerate(head)) + "</tr>" + "".join("<tr>" + "".join(cell("td", v, i) for i, v in enumerate(r)) + "</tr>" for r in rows) + "</table>"

sets = table(["Test set", "Source", "Licence", "Pictures", "of them soft, by the marks"], [
    [NAME["everyday"], "COCO val2017 photos, COCO-Stuff marks [1, 2]", "marks CC BY 4.0; only photos under CC BY, BY-SA, no known restrictions, US government", P["everyday"]["pictures"], pct(P["everyday"]["share_of_each_class"][0])],
    [NAME["car"], "GOOSE 2D validation [3]", "CC BY-SA 4.0", P["car"]["pictures"], pct(P["car"]["share_of_each_class"][0])],
    [NAME["robot"], "GOOSE-Ex validation, Spot [4]", "CC BY-SA 4.0", P["robot"]["pictures"], pct(P["robot"]["share_of_each_class"][0])],
    [NAME["excavator"], "GOOSE-Ex validation, ALICE [4]", "CC BY-SA 4.0", P["excavator"]["pictures"], pct(P["excavator"]["share_of_each_class"][0])]], first=3)
hidden = table(["Test set", "Pixels right", "Stone or hard called soft", "Soft pixels found", "Pictures with a good spot (by the marks)", "Spots given", "given spots that were soft", "given spots with stone near"], [
    [NAME[k], pct(P[k]["pixel_accuracy"]), pct(P[k]["confusion_rows_truth_percent"][2][0] / 100), pct(P[k]["found_of_each_class"][0]), S[k]["had_a_spot"], S[k]["given"], S[k]["given_really_soft"], S[k]["given_near_stone"]] for k in P])
conf = table(["Marked by people as (robot and excavator together)", "soft", "grass", "stones/hard", "unknown"], [
    [n] + [f"{v:.0f}" for v in N["low"]["confusion_rows_truth_percent"][i]] for i, n in enumerate(["soft soil or sand", "grass", "stones or hard ground", "unknown"])])
JN = ["small judge", "small judge, --fine", "our network, square only", "our network, whole photo"]
def cmp_row(j):
    out = [j]
    for s in ("gooseex", "coco_val"):
        t = C[s]["judges"][j]; n = C[s]["squares"]
        hard = ("stones or gravel", "hard floor or road")
        out += [f'{t["earth or sand"]["soft"]} of {n["earth or sand"]}', f'{sum(t[h]["soft"] for h in hard)} of {sum(n[h] for h in hard)}',
                f'{sum(v["do_not_know"] for v in t.values())} of {sum(n.values())}']
    return out
compare = table(["Who answers", "excavator: earth called soft", "stone or hard called soft", "do not know", "everyday: earth called soft", "stone or hard called soft", "do not know"], [cmp_row(j) for j in JN])
curve = table(["Low-view training pictures added", "robot: pixels right", "stone/hard called soft", "soft found", "excavator: pixels right", "stone/hard called soft", "soft found"], [
    [label] + [pct(K[k][s][m]) for s in ("robot", "excavator") for m in ("pixel_accuracy", "hard_called_soft", "soft_found")]
    for k, label in (("first", "none (first network, as it was)"), ("0", "0, six more minutes"), ("60", "60"), ("170", "170"), ("510", "510"), ("final", "510, forty minutes (the network used)"))])
def figure():
    W, H, xs = 660, 200, {"0": 50, "60": 190, "170": 330, "510": 590}
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Arial" font-size="10">']
    y = lambda v: 165 - v * 150
    for v in (0, .25, .5, .75, 1):
        s.append(f'<line x1="40" y1="{y(v)}" x2="610" y2="{y(v)}" stroke="#ddd"/><text x="34" y="{y(v) + 3}" text-anchor="end">{int(v * 100)} %</text>')
    for k, x in xs.items(): s.append(f'<text x="{x}" y="180" text-anchor="middle">{k}</text>')
    for cam, dash in (("robot", ""), ("excavator", ' stroke-dasharray="5 3"')):
        for m, col in (("pixel_accuracy", "#1f4e79"), ("hard_called_soft", "#c0392b")):
            pts = " ".join(f"{x},{y(K[k][cam][m]):.1f}" for k, x in xs.items())
            s.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2"{dash}/>')
    s.append('<text x="40" y="196">low-view pictures added. Blue: pixels right. Red: stone or hard called soft. Full line: walking robot. Broken: excavator.</text></svg>')
    open(os.path.join(HERE, "curve.svg"), "w").write("".join(s))
figure()
rob, exc, eve = S["robot"], S["excavator"], S["everyday"]
TEXT = open(os.path.join(HERE, "text.html"), encoding="utf-8").read()
vals = dict(sets=sets, hidden=hidden, conf=conf, compare=compare, curve=curve, eve_px=pct(P["everyday"]["pixel_accuracy"]), rob_px=pct(P["robot"]["pixel_accuracy"]),
            rob_had=rob["had_a_spot"], rob_n=rob["pictures"], rob_given=rob["given"], rob_good=rob["given_really_soft"], exc_had=exc["had_a_spot"], exc_given=exc["given"], exc_good=exc["given_really_soft"],
            eve_given=eve["given"], eve_good=eve["given_really_soft"], eve_had=eve["had_a_spot"], ms4=N["speed"]["this_machine_ms"], ms1=N["speed"]["one_core_ms"])
vals.update({n: pct(K[k][c][m]) for n, k, c, m in (("e0", "0", "excavator", "pixel_accuracy"), ("e60", "60", "excavator", "pixel_accuracy"), ("e510", "510", "excavator", "pixel_accuracy"),
                                              ("r0", "0", "robot", "pixel_accuracy"), ("r510", "510", "robot", "pixel_accuracy"), ("rh0", "0", "robot", "hard_called_soft"), ("rh510", "510", "robot", "hard_called_soft"))})
vals["curvetext"] = open(os.path.join(HERE, "curve_text.html"), encoding="utf-8").read().strip()
for k, v in sorted(vals.items(), key=lambda kv: kv[0] != "curvetext"): TEXT = TEXT.replace("{" + k + "}", str(v))
open(os.path.join(HERE, "paper.html"), "w", encoding="utf-8").write(TEXT)
