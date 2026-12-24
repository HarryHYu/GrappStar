"""Does the new wheel rule (../wheels_first) move 58 none / 32 scoop / 10 screw?   python wheels_new_fit.py > wheels_new_fit.txt   (about a minute)
The sum of one_rule.py starts with a rover that IS dug in. How often that happens (0, 1, 11 or 53 of 100 crossings) is not one of its inputs, so that number can not move it.
What can: how hard the wheels still push by themselves, `own` in tree.py, 0.09 to 0.35 of the weight for any wheel. Here once for each wheel, 8 of 10 cases of the new rule, never under 0."""
import json, os, sys
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../wheels_first")]
from one_rule import rule, line
import wheels_first as F
C = F.fit(F.NEW, "log"); out = {}
if __name__ == "__main__":
    print("of 100 places where a 3 kg rover is dug in, settled soil and sand as in one_rule.py: screw / thrown scoop / laid out by hand / no machine")
    y = rule(3)[0]; out["any wheel"] = y; print(f"  any wheel, own push 0.09 to 0.35 (the page)      {line(y)}")
    print("\nwheel, own push | ends | help needed, of 100 crossings | of 100 crossings: stuck AND one of our machines is the answer")
    for w in F.WH:
        D, b, rib = F.W.WHEELS[w]; p = F.push(C, "log", D, b, rib, 7.36); q = F.share(F.W, w, 3, p, F.OLD); lo, hi = max(0., q["push"][1]), max(.02, q["push"][2]); y = rule(3, own=(lo, hi))[0]
        out[w] = dict(own=(lo, hi), ends=y, help=q["help"], both=q["help"] * (100 - y[3]) / 100); print(f"  {w:24s} {lo:.2f} to {hi:.2f} | {line(y)} | {q['help']:5.1f} | {out[w]['both']:4.1f}")
    json.dump(out, open(H + "/wheels_new_fit.json", "w"), indent=0)
