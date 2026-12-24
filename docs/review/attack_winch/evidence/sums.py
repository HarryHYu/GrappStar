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
print(f"crank: hand pushes {5*g*R3/110:.0f} N at a handle 75 mm outside the hub: it wants to tilt off the six sides, only 12 mm long. The tongue holds it along the shaft, the screw too")

print()
print("THE CRANK'S TONGUE (D70), 2.2 x 12 mm, PLA along the layers, stiffness 3,000 MPa (G)")
L_, h, w = 18.5, 2.2, 12.0; k = 3*3000*w*h**3/12/L_**3
for d, n in ((.85, "over the edge of the six sides"), (1.15, "the same, crank pushed to the other side"), (.95, "for as long as it sits on the launcher's extension")): print(f"   nose out by {d}: {k*d:.0f} N, bending {1.5*3000*d*h/L_**2:.0f} MPa of 40; pushing it on takes about {k*d*(math.tan(math.radians(51))+.3)/(1-.3*math.tan(math.radians(51))):.0f} N")
print("   pulled off without lifting the tongue: the nose stands behind an edge 0.85 mm high (0.55 at worst), 5 mm wide; it shears at about", round(5*2.7*20), "N, or the edge slips off earlier (G)")
D_ = 14.5; print(f"   shaft at the groove, 14.5 mm thick: twist at 5 kg {16*1200/(math.pi*D_**3):.1f} MPa, with a sharp edge x 1.5: {1.5*1.73*16*1200/(math.pi*D_**3):.1f} of 15 across the layers, factor {15/(1.5*1.73*16*1200/(math.pi*D_**3)):.1f}")
print("   coarse screw: 10 mm of the collar in it when it is out (was 18), 15 when it winds (was 18): pressure on the flanks x 1.2, factor stays over 20")
print()
print("STICK, WINCH OR HAND, 5 kg on the line, 40 cm of way (times G)")
for nm, lever, r, t_ in (("winch, long crank", 110, 22.6, "11 h of printing + 1 h building"), ("winch on the cart, short crank", 60, 22.6, "11 h + 2 h, and the cart 8 h"), ("stick 25 mm thick standing upright, line round it, second stick 30 cm as lever", 300, 13, "0, two sticks from the garden"), ("hand on the luggage scale", 1, 1, "0")):
    print(f"   {nm:82s} hand {49*r/lever*(1.1 if lever > 1 else 1):5.0f} N, turns for 40 cm {'' if lever == 1 else round(400/(2*math.pi*r), 1)}, printing {t_}")
