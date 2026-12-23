"""Does it break? Hand sums: motor's strongest turn and a sideways push on the end. PLA printed standing up: layers part at about 25 to 30 MPa (from memory, half of flat prints). Run: python breaks.py"""
import math
T = 87.; Tmax = 182.                                             # N mm: where the program stops, and the motor's stall (SOIL_CHECK.md)
tw = lambda D, d=0: 16 * D / math.pi / (D ** 4 - d ** 4); be = lambda D, d=0: 32 * D / math.pi / (D ** 4 - d ** 4)
F = 3.                                                           # N sideways on the end, one drill (the dart weighs 2.5 N, plus a gentle pull)
for n, D, d, arm in (("today, 10 mm behind the point", 4.5, 0, 10), ("c, 8 mm behind the point", 2.55, 0, 8), ("c, d, e, thinnest place round the steel shaft", 4.9, 3.14, 15), ("d, core behind the edges", 3.6, 0, 7), ("e, at the wire hole (hole taken off)", 3.4, 0, 1.5)):
    print(f"{n:48s} twist {T*tw(D,d):5.1f} MPa at the program's stop, {Tmax*tw(D,d):5.1f} at stall; sideways {F:.0f} N: {F*arm*be(D,d):5.1f} MPa")
Z = math.pi / 32; print(f"e, two wires 1 mm: all the motor's turn on them {T/2/Z:.0f} MPa at the program's stop (jammed on a stone: they bend); in settled loam they carry about 4 N mm each: {4/Z:.0f} MPa; sideways {F:.0f} N shared, 10 mm out: {F/2*10/Z:.0f} MPa. Soft wire bends from about 250, spring wire from about 1500 (from memory)")
