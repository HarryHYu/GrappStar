"""Sums for ATTACK_DART_2.md: crooked inserts, earth in the gaps, cold, force to bend the belly cover. Run from the top folder."""
import sys, math, json, numpy as np, trimesh, manifold3d as m3
sys.path.insert(0, 'docs/review/attack_dart/evidence'); from warp import M, P
print('1 CROOKED INSERT: the screw leans with the insert about its middle (thread play not used). Least overlap in mm3 of the screw with the part it holds,')
print('  when that part may shift by its own play; and the wall left round the leaning insert')
F = M('frame'); scr = M('screws').decompose(); ins = M('inserts').decompose()
bb = lambda m: np.array(m.bounding_box())
for name, part, play, ax in (('hinge cap', 'cap_L', .1, 1), ('tail cover', 'tail_plate', .15, 0), ('leg motor holder', 'leg_carrier', .2, 2)):
    pm = M(part); s = [x for x in scr if (x ^ pm).volume() > 1 or x.min_gap(pm, .6) < .6]; s = s[0]; c = (bb(s)[:3]+bb(s)[3:])/2
    i = min(ins, key=lambda k: np.linalg.norm((bb(k)[:3]+bb(k)[3:])/2-c)); ic = (bb(i)[:3]+bb(i)[3:])/2; lo, hi = bb(i)[:3], bb(i)[3:]; cyl = m3.Manifold.cylinder(5, 2.1, 2.1, 48, True)
    if ax == 0: cyl = cyl.rotate([0, 90, 0])
    if ax == 1: cyl = cyl.rotate([90, 0, 0])
    sc = s.translate(list(-ic)); base = (s ^ pm).volume(); out = []
    for d in (0, 2, 3, 5):
        worst = 0; wall = 9
        for k in range(4):
            r = [0, 0, 0]; o = [a for a in range(3) if a != ax]; r[o[k % 2]] = d*(1 if k < 2 else -1); t = sc.rotate(r).translate(list(ic)); best = 9e9
            for a in np.linspace(-play, play, 5):
                for b in np.linspace(-play, play, 5):
                    v = [0, 0, 0]; v[o[0]] = a; v[o[1]] = b
                    for lift in (0, .1, .2, .3): w = list(v); vv = list(w); vv[ax] += lift*np.sign((bb(s)[ax]+bb(s)[ax+3])/2-ic[ax]); best = min(best, (t.translate([vv[0], vv[1], vv[2]]) ^ pm).volume()-base)
            worst = max(worst, best)
        out.append((d, round(worst, 2)))
    lever = max(abs(bb(s)[ax]-ic[ax]), abs(bb(s)[ax+3]-ic[ax]))-3
    print('  %-17s insert middle to the seat of the head %.1f mm: the screw stands off there by %.2f / %.2f mm at 3 / 5 deg; hole gives 0.20 + part %.2f;  overlap %s' % (name, lever, lever*math.tan(math.radians(3)), lever*math.tan(math.radians(5)), play, out))
print('  walls: the insert end moves %.2f / %.2f mm at 3 / 5 deg; thinnest wall in the tail 1.31 -> %.2f / %.2f' % (2.5*math.tan(math.radians(3)), 2.5*math.tan(math.radians(5)), 1.31-2.5*math.tan(math.radians(3)), 1.31-2.5*math.tan(math.radians(5))))
print('2 WET CLAY in a round gap: moment = stickiness x area x radius (stickiness 5 / 10 / 20 kPa, GUESSED: soft to firm clay)')
def T(r, l, n=1): return [round(n*2*math.pi*r*l*r*1e-9*k*1e3, 4) for k in (5, 10, 20)]
disc = lambda ro, ri, n: [round(n*2*math.pi/3*(ro**3-ri**3)*1e-9*k*1e3, 4) for k in (5, 10, 20)]
print('  drill sleeve full (r 8.05, 17.5 long) + its end face', T(8.05, 17.5), disc(9.35, 7.95, 1), 'N m; the program stops the drills at 0.087, stall 0.13')
print('  only the first 3 mm full', T(8.05, 3)); print('  arm shaft: cap end r 4, 6 long, and body side r 4.5, 7.5 long, two sides', T(4, 6, 2), T(4.5, 7.5, 2), 'arm heads faces r 9.5 two a side', disc(9.5, 4.5, 4), 'N m; motor 0.21, needs 0.10 to 0.12')
print('  leg cheeks, faces r 5.6, four', disc(5.6, 3, 4), 'N m; motor 0.21, lift needs 0.153: spare 0.057')
print('3 SAND: one grain wedged in the sleeve with 10 / 30 N, rubbing 0.4, r 8: %.3f / %.3f N m' % (10*.4*.008, 30*.4*.008)); print('  mouth of the sleeve, gap along the drill: drawn 0.2, across 0.2; medium sand 0.25 to 0.5 mm stays out, fine sand and silt under 0.2 go in')
print('  earth 1 mm thick on the arm stop (lever 14.6): arm %.1f deg short, point %.0f mm off its place' % (math.degrees(1/14.6), 106.6/14.6))
print('4 COLD 5 C against 25 C: copper resistance x %.3f, stall current and force up %.0f %%' % (1-.0039*20, 100/(1-.0039*20)-100)); 
for r in (.15, .3, .6): print('  pack resistance %.2f ohm (warm about 0.15, cold guessed 2 to 4 times): voltage lost at 0.17 A (leg) %.2f, 0.47 A (drills at limit) %.2f, 1.0 A %.2f V' % (r, r*.17, r*.47, r*1.0))
print('  leg: motor 0.21 against 0.153 needed: stiff grease may eat %.0f %%' % (100*(1-.153/.21)))
b = trimesh.load('kedge/out38/cover_belly.stl'); s = b.section(plane_origin=(88, 0, 0), plane_normal=(1, 0, 0)); pl, _ = s.to_2D(); g = pl.polygons_full
from shapely.ops import unary_union
s3 = s.discrete; from shapely.geometry import Polygon; pg = Polygon(s3[0][:, 1:]); A = pg.area; zc = pg.centroid.y; n = 0; 
z = np.linspace(-22, -12, 400); y = np.linspace(-14, 14, 560); from shapely import contains_xy; Y, Z = np.meshgrid(y, z); k = contains_xy(pg, Y.ravel(), Z.ravel()); Iy = ((Z.ravel()[k]-zc)**2).sum()*(y[1]-y[0])*(z[1]-z[0])
print('5 BELLY COVER: area %.1f mm2, I %.0f mm4; force in the middle to bend it by 0.3 / 0.6 mm over 135: %.0f / %.0f N (PETG 2000 MPa)' % (A, Iy, 48*2000*Iy*.3/135**3, 48*2000*Iy*.6/135**3))
