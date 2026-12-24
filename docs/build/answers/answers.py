"""The student sends one sentence. python3 answers.py "drill did not go in"      shows the three lines of ANSWERS.md that fit best. No network.
Plain word matching: rare words count more, endings are cut, one wrong letter is forgiven, words of one group count as the same. Danger comes first."""
import math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from rows import ROWS
STOP = set("a an the it its is are am was were i we you he she my your our to of on in at and or but so as if be been that this these those there then than them they have has had just really like lol omg wtf shit fuck fucking damn crap ffs bloody hell bugger mate bro dude yeah yes ok okay hey hi sorry pls please u me im ive id with for by what when wen now again very got get gets did do does all from up out some one thing things stuff bit".split())
SAME = [l.split() for l in """drill auger
screw thread
scoop scooper shovel spoon
cart car wagon trolley truck pram buggy
small little tiny mini red
big large huge fat thick
clip paperclip
weigh weight heavy light scales
same equal identical no difference
plate square flat board
ground dirt soil lawn grass earth garden
good nice sick great awesome works fine
bad rubbish useless crappy
hold held holds
handle key crank
tip point end nose spike
easy straight
wheel tyre
stick peg pole rod
string cord line rope
battery batterys battry lipo cell
broke broken snapped cracked split bent craked snaped
slide slid skate skid slip surface
stuck jammed stays
scratch scrape
kilo kg kilos kilogram
gram g
stone rock pebble root
plough plow
photo foto picture pic
hot burn smoke smell smells fire
hurt bleed bleeding blood cut finger
turn spin rotate
key hex
winch drum crank collar
dart body lid leg arm tray
light easy easily weak
deep depth deeper cm mm
hard tough concrete stiff
flipped tipped tilted
sand beach
salt sugar tin kitchen
nothing zero never none
print printer
insert brass
bearing ring""".split("\n")]
def stem(w):
    for e in ("ing", "ed", "es", "s", "ly"):
        if w.endswith(e) and len(w) - len(e) >= 3 and not w.endswith("ss"): w = w[:-len(e)]; break
    return w[:-1] if len(w) > 3 and w[-1] == w[-2] else w
def words(t):
    t = re.sub(r"['\u2019]", "", t.lower()); W = [stem(w) for w in re.findall(r"\d+(?:\.\d+)?|[a-z]+", t) if w not in STOP]
    return W + signs(t)
def signs(t):
    """what the numbers say. The sheets measure the drill in mm after 10, 20 and 40 turns, the small screw in cm, pulls in kg, cups in g"""
    o = []; N = lambda u: [float(x) for x in re.findall(rf"(\d+(?:\.\d+)?)\s*(?:{u})\b", t)]; mm = N(r"mm|millimet\w*|mil"); cm = N(r"cm|centimet\w*")
    if re.search(r"\b(10|20|25|30|40|90) turns", t): o += ["#drill"]; last = re.findall(r"\d+(?:\.\d+)?", t); mm = mm and [max(mm + [float(last[-1])])] if len(last) > 2 else mm
    if mm: o += ["#drill", "#deep" if max(mm) >= 20 else "#between" if max(mm) >= 10 else "#shallow"]
    if cm: o += ["#cm"]
    if N("kg|kilos?|kgs"): o += ["#kg"]
    if N("g|grams?"): o += ["#g"]
    return o
def near(a, b):
    if a == b: return 1.0
    if a[0] in "0123456789#" or b[0] in "0123456789#" or min(len(a), len(b)) < 4 or abs(len(a) - len(b)) > 1: return 0
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]: i += 1
    j = 0
    while j < min(len(a), len(b)) - i and a[-1 - j] == b[-1 - j]: j += 1
    if len(a) == len(b) < 5 and i == 0: return 0          # burn is not turn
    return .75 if max(len(a), len(b)) - i - j <= 1 or (len(a) == len(b) and len(a) - i - j == 2 and a[i] == b[i + 1] and a[i + 1] == b[i]) else 0
GROUP = {}
for g in SAME:
    for w in g: GROUP.setdefault(stem(w), set()).update(stem(x) for x in g)
IDX = [(r, [words(s) for s in r["say"]], set(words(" ".join(r["say"]) + " " + r["words"]))) for r in ROWS]
DF = {}
for _, _, W in IDX:
    for w in W: DF[w] = DF.get(w, 0) + 1
def best(q, W):
    return max((max(near(q, w), .7 if w in GROUP.get(q, ()) else 0) for w in W), default=0)
VAGUE = (("first_no", "nah nope no not didnt doesnt dont wont work worked go went going fail failed"), ("first_must", "even need needed needs necessary must bother bothered cant tired why worth point still"), ("first_film", "film filmed video vid clip mov here heres attached"))          # words without a thing in them
def no(raw): return set(raw.split()) & set("nah nope no not didnt doesnt dont wont isnt fail failed nothing".split())
GO_IN = re.compile(r"\b(go|goes|went|going|gone) in\b")
def vague(raw):
    """nah didnt go / is all this even needed / filmed it / not going in: nothing in it but yes, no or a film. The table would only match by chance"""
    W = {w for w in raw.split() if w not in STOP}; n = no(raw); k = {r["id"]: r for r in ROWS}; small = W <= set(" ".join(v for _, v in VAGUE).split()) | {"gone", "works", "easy"}
    if set(raw.split()) <= set("hi hey yo hello im i am back again sorry was were been away busy sick so what whats now next do we where up to today the long time".split()) and re.search(r"\b(whats|what|next|back|where)\b", raw): return k["whats_next"]          # after a silence
    if not W and not GO_IN.search(raw) or not small: return None
    if GO_IN.search(raw): return k["drill_no" if n else "first_page4"]
    if not n and W <= {"worked", "works", "work"}: return k["first_page4"]
    return next((k[i] for i, v in VAGUE if W <= set(v.split()) and (i != "first_no" or n)), None)
def find(text, n=3):
    raw = " ".join(re.findall(r"[a-z0-9]+", re.sub(r"['\u2019]", "", text.lower())))
    for r in ROWS:
        if raw and raw in [" ".join(re.findall(r"[a-z0-9]+", x.lower().replace("'", ""))) for x in r["say"]]: first = r; break
    else: first = vague(raw)
    Q = words(text); out = []
    for k, (r, S, W) in enumerate(IDX):
        p = 0
        for q in Q:
            h = best(q, W)
            if h: p += h * math.log(1 + len(IDX) / min(DF.get(w, 1) for w in W if max(near(q, w), .7 if w in GROUP.get(q, ()) else 0) == h))
        if r["id"] == "first_no" and not no(raw): p = 0; Q_ = []
        else: Q_ = Q
        if Q_: p += 2.5 * max(sum(best(w, Q) for w in s) / max(len(s), len(Q)) for s in S if s)
        if p and r["id"].startswith("danger") and any(best(q, W) >= .7 for q in Q): p *= 1.15
        out.append((p, -k, r))
    if not first and re.search(r"\b(bleed\w*|blood|burnt? my|burned my|(my|his|her|the|their) eyes?|(my|his|her) (foot|toe|hand|thumb|finger) (is|hurts)|hurts)\b", text.lower()): out = [(p + 99 if r["id"] == "danger_hurt" else p, k, r) for p, k, r in out]          # somebody is hurt: that comes first, whatever else is said
    o = [(p, r) for p, _, r in sorted(out, key=lambda x: x[:2], reverse=True) if p > .8]
    if first and first["id"].startswith("first_") and first["id"] != "first_page4": return [(99, first)]          # two or three words: the others would only match by chance
    return ([(99, first)] + [x for x in o if x[1] is not first] if first else o)[:n]          # word for word as in the table
def show(r):
    o = [f"[{r['id']}] {r['means']}"]
    if r["ask"]: o.append("  ASK BACK: " + r["ask"])
    o += ["  NEXT:     " + r["nxt"], "  SEND:     " + ", ".join(r["files"])]
    if r["fills"]: o.append("  FILLS:    " + ", ".join(r["fills"]))
    return "\n".join(o + ["  NOT:      " + r["not_"]])
if __name__ == "__main__":
    t = " ".join(sys.argv[1:]) or sys.stdin.read(); R = find(t)
    print("\n\n".join(show(r) for _, r in R) if R else "Nothing fits. Ask back: which test, what did you do, what did you see? A photo helps.")
