"""5 kg on the line of the hand winch as BOOK 1 mounts it (page 7): front wall against the END of an 18 mm board, two wood screws. CALCULATED; G = GUESSED.  python sums.py > out/sums.txt"""
import math; g = 9.81
R3 = math.sqrt(20**2+3000*1.15/(math.pi*10))                                   # line with 3 m on the drum
for kg in (2, 5):
    F = kg*g; far, mid = F*51/72, F*21/72
    for mu in (.15, .30): T = F*R3+mu*(far*13+mid*9.9); print(f"{kg} kg, rubbing {mu} (G): torque {T/1000:.2f} N m, hand on the long crank (110 mm) {T/110:.0f} N, on the short one (60 mm) {T/60:.0f} N")
    T = F*R3+.15*(far*13+mid*9.9)
    ft = T/19.3
    for nt in (3, 1): s = 6*(ft/nt)*2.5/(5.0*8.4**2)*2; print(f"   collar's teeth, {nt} of 6 carry: {ft/nt:.0f} N each, root across the layers {s:.1f} MPa, factor {15/s:.0f} of 15")
    J = math.pi*19.8**4/32; tau = T*9.9/J; print(f"   shaft 19.8 mm: twist {tau:.1f} MPa across the layers, factor {15/1.73/tau:.0f}; six sides of the crank, 6 edges, press {T/(6*12*4*8.4/2*1.0)/1:.1f} MPa or less")
    M = F*(81.6-37.0); pull = M/(37.0-28.5)/2; print(f"   frame on the board's end: line {81.6-37:.1f} mm above the board's upper edge, screws only {37-28.5:.1f} mm below it: each wood screw is pulled with {pull:.0f} N")
    print(f"   the same frame on the rescue foot (its own two screws 9.5 mm over the deck, line at the BOTTOM of the drum, 14 mm over the deck): {F/2+F*5/90:.0f} N each")
print("wood screw 3 x 20 with 17 mm in END grain of soft wood: holds about 100 to 250 N (G); in the end of chipboard or MDF less, it splits")
print(f"crank: hand pushes {5*g*R3/110:.0f} N at a handle 75 mm outside the hub: it wants to tilt off the six sides, only 12 mm long. Without its screw nothing holds it along the shaft")
print(f"   sideways push that slides it off, all rubbing on the six sides at 5 kg: {.2*5*g*R3/8.9:.0f} N (rubbing 0.2, G); with a slack line: 0")
