"""The push sum of docs/next_version/drill_bite/tricks/more_push.py once more with the ROUND 11 shape (kedge/out39, drills 4 mm longer). Its own numbers, 26 and 47 g, belong to the plastic dart (out37).
The turned leg keeps the place and the 4.9 g of the plastic dart. CALCULATED.  python3 kedge/round11/push_round11.py > kedge/round11/checks/push_round11.json"""
import json, os, sys
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../docs/next_version/drill_bite/tricks/more_push.py"); sys.dont_write_bytecode = True
src = open(T, encoding="utf-8").read().split('if __name__ == "__main__"')[0]; new = src.replace('os.environ["DART"] = "out37"', 'os.environ["DART"] = "out39"'); assert new != src
g = {"__name__": "push", "__file__": os.path.abspath(T)}; exec(compile(new, T, "exec"), g)
print(json.dumps({w["key"]: dict(mean=round(w["mean"], 1), at=[round(x, 1) for x in w["at"]]) for w in g["WAYS"] if w["key"] in ("now, slack rope", "rope 1 N", "leg out in front of the nose", "leg out, rope 1 N")}, indent=1))
