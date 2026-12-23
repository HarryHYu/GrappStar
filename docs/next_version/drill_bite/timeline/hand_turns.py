"""The hand test's row "Long turn" (150 g, upright) again. 40 turns for 20 mm is already a rim way of 100 times the advance, 90 turns 226. The old prediction took 13 and 47. Run: python hand_turns.py > hand_turns.txt"""
import os, sys, math; os.environ["DART"] = "out37"; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../tricks"))
import tricks as T
for s in T.SO: print(f"{s:22s} second team, one drill past 20 mm: " + ", ".join(f"{n} turns {T.w2('test row: upright, 150 g', s, math.pi * 16 * n / 20 / 13):.0f} %" for n in (40, 90)) + f"   (old: {T.w2('test row: upright, 150 g', s):.0f} and {T.w2('test row: upright, 150 g', s, 3.6):.0f})")
