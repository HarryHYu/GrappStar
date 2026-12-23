"""Emergency shot by hand, motor side on, filament out: is the drum free at the moment of the shot? Follows sleeve, main shaft and collar degree by degree.
Stops: READY positions of the real program in the repository's simulation (jam.cpp stops): degrees that are left to the shot."""
PLAY, COLLAR = 36.0, 29.33 * 4.5 / 5.5           # after 24 deg the collar's teeth (4.5 deep in) are out of the drum's
FULL = 29.33
LEFT = {1: (112, 229), 2: (44, 129), 3: (31, 96)}
class G:
    def __init__(s, left): s.left, s.lead, s.col = float(left), 0.0, FULL      # lead: main shaft ahead of the sleeve (0 = the sleeve pushes it on at once); col: deg the collar still has to turn to be fully out
    def main(s, d):
        if d > 0: s.col = max(0.0, s.col - d)
        else: s.col = min(FULL, s.col - d)
    def fwd(s, deg):                              # sleeve forward; True, drum free? when it shoots
        for _ in range(int(deg * 2)):
            if s.lead > 0: s.lead -= .5
            else: s.main(.5)
            s.left -= .5
            if s.left <= 0: return True
        return False
    def back(s, deg):
        for _ in range(int(deg * 2)):
            if s.lead < PLAY: s.lead += .5
            else: s.main(-.5)
    def free(s): return s.col <= FULL - COLLAR
def run(left, way, push=90):
    g = G(left)
    if way == "sheet": g.back(60)                 # the handle is somewhere: brought to the front the free way
    if way == "quarter": g.main(PLAY); g.lead = PLAY
    while True:
        if g.fwd(push): return g.free()
        if way in ("sheet", "put on straight"): g.back(push)
W = {"sheet": "as the sheet says", "put on straight": "crank put on pointing to the front, then as the sheet says", "replace": "crank never turned back: pulled off and put on again", "quarter": "small gear a quarter turn first, crank never turned back"}
for w, t in W.items():
    print(t)
    for n, (a, b) in LEFT.items():
        r = [run(x, w) for x in range(a, b + 1)]; bad = [x for x, q in zip(range(a, b + 1), r) if not q]
        print(f"   {n} spring(s), {a} to {b} deg left: drum still in at the shot in {len(bad)/len(r):4.0%} of the stops")
    print("   any place from 1 to 420 deg:", f"{sum(not run(x, w) for x in range(1, 421))/420:.0%}", "| nominal READY, 21 deg left:", "drum free" if run(21, w) else "drum still in")
