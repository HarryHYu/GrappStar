"""The black plastic plan: every black print, its grams out of the sliced files (sliced/*.xml, made by slice_all.py), and what one 750 g roll still covers when one plate fails.
Read by ../black/card.py, which_black.py and kedge/round11/black_roll.py, so all pages say the same. Tested by docs/build/test_black_roll.py.   python plan.py  shows the table"""
import os, re; H = os.path.dirname(os.path.abspath(__file__))
START, END, ROLL = 3, 10, 750          # GUESSED: the printer's own cleaning at each start (the program does not count it) and the last metres that can not be used. The roll: what the shop calls 0.75 kg
def grams(n): return float(re.search(r'key="weight" value="([\d.]+)"', open(f"{H}/sliced/{n}.xml", encoding="utf-8").read())[1])
def hours(n): return int(re.search(r'key="prediction" value="(\d+)"', open(f"{H}/sliced/{n}.xml", encoding="utf-8").read())[1]) / 3600
# key of the sliced file, words, in the order of printing. "hand": needed before the launcher works by hand with springs
ORDER = [("piece", "First small piece, peel test", "dart"), ("go1", "Dart, go 1: leg and small pieces", "dart"), ("go2", "Dart, go 2: arms, caps, trays", "dart"), ("drills", "Two drills", "dart"), ("drills", "Two more drills, for the bucket test", "dart"), ("body", "Dart, go 3, last: the body", "dart"),
         ("fit", "Launcher's fit test", "hand"), ("sled", "Launcher, sled and small parts", "hand"), ("tall", "Launcher, tall parts", "hand"), ("motor", "Launcher, motor side", "motor"), ("wiper", "Three parts on the wiper motor", "motor")]
AGAIN = ("body", "go1", "drills")          # the dart's reserve: each once more
need = lambda n: grams(n) + START          # one print with its start
use = ROLL - END
def upto(*groups): return sum(need(n) for n, _, g in ORDER if g in groups)
dart, hand, every = upto("dart"), upto("dart", "hand"), upto("dart", "hand", "motor")
reserve = sum(need(n) for n in AGAIN)
def fails(n):
    """grams left when this print fails once, at its very end, nothing of it can be used, and all is there for the launcher by hand. Under 0: short"""
    return use - hand - need(n)
two = use - (hand - need("tall") + need("tall_yoke_sleeve") + need("tall_shaft_collar")) - max(need("tall_yoke_sleeve"), need("tall_shaft_collar"))          # tall parts printed in two goes, the bigger one fails
near_end = use - hand - need("tall_again")          # tall parts stop near the end: collar and sleeve are whole (92 %, launcher_pieces), yoke and winch shaft once more
def fits(n):
    """what one failed print n leaves, in words"""
    l = fails(n)
    if l < 0: return f"launcher by hand is {-l:.0f} g short"
    return f"by hand yes, {l:.0f} g left" + (", motor side too" if l >= need("motor") else ", motor side no")
SHORT = [("The dart, 6 prints", dart), ("+ fit test, sled plate, tall plate: launcher by hand", hand), ("+ motor side", hand + need("motor")), ("+ three parts on the wiper motor", every)]
left = lambda w: f"{use - w:.0f} g left" if w <= use else f"{w - use:.0f} g short"
if __name__ == "__main__":
    s = 0
    for n, w, g in ORDER: s += need(n); print(f"{w:40s} {need(n):6.1f} {s:6.1f} {left(s):12s} | fails once: {fits(n) if g != 'motor' else ''}")
    print(f"dart {dart:.1f}, by hand {hand:.1f}, all {every:.1f}, dart's reserve {reserve:.1f}; tall in two goes and the bigger fails: {two:.1f}; tall stops near the end: {near_end:.1f}; reserve used and tall fails: {use - hand - reserve - need('tall'):.1f}")
