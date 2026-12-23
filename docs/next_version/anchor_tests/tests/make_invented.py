"""Makes tests/INVENTED_pulls.csv. The numbers are dice, not measurements: only for testing the program."""
import json, os, random
H = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(H + "/../prediction.json")); r = random.Random(7)
L = ["# INVENTED NUMBERS, made by dice (tests/make_invented.py). NOT A MEASUREMENT. Only for testing analyse.py", "soil,round,piece,kg,end,note"]
for soil, k, f in (("dug bed", "bed_dug", 1.0), ("settled soil", "loam_settled", .9)):
    for i in range(1, 11):
        o = [("thick stick", 15), ("long screw", 15), ("wide screw", 15), ("thin stick", 8), ("dart's drill", 5)] + ([("plate", 15)] if i <= 6 else []); r.shuffle(o); spot = r.gauss(0, .12)
        for n, lim in o:
            import math; kg = P["pieces"][n.replace("'s", "").replace(" ", "_")][k]["best"] / 9.81 * f * math.exp(spot + r.gauss(0, .15)); kg *= .2 if n == "dart's drill" and k == "bed_dug" else 1
            end = "limit" if kg >= lim else "out"
            if (soil, i, n) == ("dug bed", 4, "thin stick"): L.append(f"{soil},{i},{n},,stone,invented"); continue
            L.append(f"{soil},{i},{n},{min(kg, lim):.2f},{end},invented")
open(H + "/INVENTED_pulls.csv", "w").write("\n".join(L) + "\n")
