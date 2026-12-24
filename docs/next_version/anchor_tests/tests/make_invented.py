"""Makes tests/INVENTED_pulls.csv. The numbers are dice, not measurements: only for testing the program."""
import json, math, os, random
H = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(H + "/../prediction.json")); r = random.Random(7)
L = ["# INVENTED NUMBERS, made by dice (tests/make_invented.py). NOT A MEASUREMENT. Only for testing analyse.py", "soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note"]
for soil, k, f in (("dug bed", "bed_dug", 1.0), ("settled soil", "loam_settled", .9)):
    for i in range(1, 11):
        o = [("thick stick", 15), ("long screw", 15), ("wide screw", 15), ("middle stick", 15), ("thin stick", 8), ("dart's drill", 5)] + ([("plate", 15)] if i <= 6 else []); r.shuffle(o); spot = r.gauss(0, .12)
        for n, lim in o:
            kg = P["pieces"][n.replace("'s", "").replace(" ", "_")][k]["best"] / 9.81 * f * math.exp(spot + r.gauss(0, .15)); kg *= .2 if n == "dart's drill" and k == "bed_dug" else 1
            end = "limit" if kg >= lim else "out"
            if (soil, i, n) == ("dug bed", 4, "thin stick"): L.append(f"{soil},{i},{n},,,stone,invented"); continue
            L.append(f"{soil},{i},{n},{min(kg, lim):.2f},{'0' if end == 'out' else ''},{end},invented")
for i in range(1, 7):
    for n in ("flat plough", "folded plough"):
        kg = P["pieces"][n.replace(" ", "_")]["bed_dug"]["best"] / 9.81 * math.exp(r.gauss(0, .25)); L.append(f"dug bed,{i},{n},{kg * .4:.2f},{kg:.2f},out,invented")
open(H + "/INVENTED_pulls.csv", "w").write("\n".join(L) + "\n")
