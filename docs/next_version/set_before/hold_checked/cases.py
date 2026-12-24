"""Other people's pulls on upright sticks, and both of our formulas on exactly these cases.  python cases.py
high = Brinch Hansen, low = "Broms" as this project wrote it (3 Kp + (3 + z/2w) c), both from kedge/soil/stick.py. e = height of the pull above the ground.
Every number below was read in the paper named, in table or text, except where it says "read off a figure"."""
import os, sys, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, H+'/../../../../kedge/soil'); from stick import stick, shove
KG = 9.81; C = []           # group, name, measured N, L m, w m, c Pa, phi deg, gamma N/m3, e m, mode
# 1. Christensen 1961 (Danish Geotechnical Institute, Bulletin 12): wooden sticks 50 x 50 mm in dry sand, table I. friction = value of plane tests on the same sand. gamma from H and H/(B gamma) of the table
T = '''shd 38.6 6.45 7.96 x|shp 37.8 4.18 5.21|shd 36.4 3.80 4.84|shd 35.5 3.80 4.91|slp 36.2 6.30 8.06|sld 38.4 8.25 10.2|lhp 38.0 26.0 32.4|lhp 37.0 26.8 33.9|lhd 38.5 34.5 42.6|lhd 38.6 32.3 39.9|llp 36.3 35.0 46.0|llp 37.0 39.3 49.6|lld 38.4 44.0 52.0|lld 39.0 44.5 54.6|shp 42.8 9.95 11.6|shd 42.9 10.2 11.9|slp 42.1 13.8 16.0|sld 43.3 16.3 18.9|lhp 42.4 60.0 70.2|lhp 42.5 50.2 58.7|lhd 42.9 59.0 68.6|lhd 42.6 53.5 62.5|llp 42.0 72.0 83.7|llp 42.2 70.5 82.7|lld 42.6 78.3 91.0|lld 42.3 73.4 86.0'''
for r in T.split('|'):
    q = r.split()
    if q[-1] == 'x': continue                                       # test 3: its author threw it out and repeated it twice
    t, ph, h, n = q[0], *map(float, q[1:4]); C.append(('dry sand', f'wood 50 x 50, {250 if t[0] == "s" else 500} deep, line {225 if t[1] == "h" else 50} up, {t}', h*KG, .25 if t[0] == 's' else .5, .05, 0., ph, h*KG/(.05*n*1e-2), .225 if t[1] == 'h' else .05, 'pull'))
# 2. Jugdernamjil and others 2021: steel pipe 16 mm, 40 mm line height, dry sand, read off figure 7 at 3.2 mm of movement. Not yet the highest pull. friction from triaxial tests
for L, a, b in ((.144, 7.5, 18.5), (.216, 24, 41)): C += [('dry sand, pipe', f'pipe 16 mm, {L*1e3:.0f} deep, medium dense', a, L, .016, 0., 35.8, 14.2e3, .04, 'pull'), ('dry sand, pipe', f'pipe 16 mm, {L*1e3:.0f} deep, dense', b, L, .016, 0., 41.1, 15.2e3, .04, 'pull')]
# 3. Swick 1984 (Virginia Tech), table 1: flat upright tines pushed along without turning, soil of sand, clay and oil: c 2.19 kPa, 36.3 degrees, 18.2 kN/m3. 90 degree tools only, mean of two tests
for w, D, v, f in ((25, 51, 123, (150.5, 152.3)), (25, 102, 69, (263.5, 271.9)), (25, 152, 5, (417.6, 466.2)), (51, 51, 5, (118.3, 101.9)), (51, 102, 121, (500.3, 470.1)), (76, 152, 33, (933.0, 839.9)), (102, 102, 5, (533.0, 499.2))): C.append(('sticky and rubbing', f'tine {w} mm wide, {D} deep, {v} cm/s', sum(f)/2, D/1e3, w/1e3, 2190., 36.3, 18.2e3, 0., 'shove'))
# 4. Druery and Ferguson 1969, as printed in Padmavathi and others 2008, table 2: brass rods 6.35 mm in kaolin clay, cu 38.8 kPa
for L, e, f in ((.146, .01905, 112), (.1397, .0254, 112), (.1321, .03378, 94)): C.append(('soaked clay, pulled fast', f'rod 6.35 mm, {L*1e3:.0f} deep, line {e*1e3:.0f} up', f, L, .00635, 38800., 0., 17e3, e, 'pull'))
# 5. from kedge/soil/stick.py (read earlier by another machine): 20 concrete shafts in five soils that stick and rub, Helmers 1997
i, lb, psf, pcf = .0254, 4.4482, 47.88, 157.09
for s, w, g, ph, c, m in (('elastic silt', 8, 110, 31, 400, 3900), ('sandy lean clay', 8, 127, 34, 350, 4600), ('sandy silt to clay', 8, 122, 31, 350, 4500), ('silt to fat clay', 9, 114, 30, 200, 3700), ('sandy silt', 9, 110, 40, 150, 4650)): C.append(('sticky and rubbing', f'shaft {w*25.4:.0f} mm, 1219 deep, {s}, mean of 4', m*lb, 48*i, w*i, c*psf, ph, g*pcf, 48*i, 'pull'))
def both(k): f = (lambda q: shove(k[3], k[4], k[5], k[6], k[7], q)) if k[9] == 'shove' else (lambda q: stick(k[3], k[4], k[5], k[6], k[7], q, k[8], 80)); return f('hansen'), f('broms')
if __name__ == '__main__':
    R = {}; print('measured / formula, over 1 = the formula is too low'); print(f"{'':68s}measured   high    low   m/high  m/low")
    for k in C: h, b = both(k); R.setdefault(k[0], []).append((k[2]/h, k[2]/b)); print(f'  {k[0]:24s} {k[1]:42s}{k[2]:8.0f} {h:7.0f} {b:6.0f}   {k[2]/h:5.2f}  {k[2]/b:5.2f}')
    print('\nGROUP: number, middle of measured/high (scatter as factor), measured/low (scatter)')
    for g, v in R.items(): v = np.log(np.array(v)); print(f'  {g:26s} {len(v):2d}   high {math.exp(v[:,0].mean()):.2f} (x/ {math.exp(v[:,0].std(ddof=1)):.2f})   low {math.exp(v[:,1].mean()):.2f} (x/ {math.exp(v[:,1].std(ddof=1)):.2f})')
    q = [x for g in ('sticky and rubbing',) for x in R[g]]; print('  tines alone:', [round(x[0], 2) for x in q[:7]], 'low', [round(x[1], 2) for x in q[:7]])
    print('\nLINE HIGH AGAINST LOW, Christensen, 250 mm deep, 225 against 50 mm up, same sand to 0.7 degrees: measured', round((9.95+10.2)/(13.8+16.3), 2), '; plain lever sum (high formula):', round(stick(.25, .05, 0, 42.8, 17e3, 'hansen', .225)/stick(.25, .05, 0, 42.8, 17e3, 'hansen', .05), 2))
    print('SPIRAL AGAINST PIPE of the same outside width (Jugdernamjil, figure 7):', [round(a/b, 2) for a, b in ((5, 7.5), (13, 24), (17, 18.5), (22, 41))])
    print('STAKE 35 x 22 mm, 300 deep, dry sandy clay loam, pulled 45 degrees up: 2390 N, so 1690 N level. High formula, 35 wide, 30 degrees, line 0 to 100 up, needs c of', [next(c for c in range(1, 200) if stick(.3, .035, c*1e3, 30, 16e3, 'hansen', e) >= 1690) for e in (0, .1)], 'kPa; low formula', [next(c for c in range(1, 900) if stick(.3, .035, c*1e3, 30, 16e3, 'broms', e) >= 1690) for e in (0, .1)])
