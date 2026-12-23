"""Small sums and mesh measurements behind ATTACK_DART.md. python sums.py"""
import sys, json, math, numpy as np, trimesh
from multiprocessing import Pool
sys.path.insert(0, 'docs/review/attack_dart/evidence'); import landing as L, hub_ring as H
O = 'kedge/out38/'
def slap(j): v, p, a, q, s = j; return j, L.land(v, p, a, q, slip=s, T=.07)
def beam(_):
    F = 24.7; r = H.run(F, 78., nth=36); k = (r['xc'] > 29) & (r['xc'] < 32)
    return r
if __name__ == '__main__':
    print('1 FLIGHT: angle to the path at the ground, rail 34 deg (flight37.json)')
    f = json.load(open('kedge/phys38/flight37.json'))['cases']
    for k, c in f.items():
        if 'x1.0' in k:
            z = [(e['v_impact'], e['path_deg_down'], e['aoa_impact_deg'], e['body_pitch_at_impact_deg']) for n, e in c.items() if n.startswith('rail 34')]
            print('  ', k, 'speed %.1f, path %.0f, body pitch %.0f to %.0f' % (np.median([a[0] for a in z]), np.median([a[1] for a in z]), min(a[3] for a in z), max(a[3] for a in z)))
    J = [(v, p, a, q, s) for q in (.15, .5) for s in (1e9, .30, .47, .98) for v, p in ((6.1, 47), (7.3, 47)) for a in (-25, -15, -5)]
    with Pool(4) as po: R = po.map(slap, J, chunksize=1)
    print('2 TAIL SLAP: arm moment without a limit, and how far the arm turns on its shaft if the drive holds only s N m an arm')
    for q in (.15, .5):
        for s in (1e9, .30, .47, .98):
            S = [(j[0], j[2], r) for j, r in R if j[3] == q and j[4] == s]
            print('   q %.2f, holds %5s:' % (q, 'any' if s > 1e6 else s), '  '.join('v%.1f a%+d %s' % (v, a, ('%.2f N m' % r['T_arm']) if s > 1e6 else ('%.0f deg' % r['slip_deg'])) for v, a, r in S))
    print('3 CELLS: does the front spring push both cells back to the rear contact? friction = mu x (clamp + saddle) x 2 cells, clamp about 6 N (3 with print error) as V37_PROGRESS says')
    for cl in (3, 6):
        for mu in (.3, .4, .6): print('   clamp %d N, mu %.1f: spring must push more than %.1f N at the open contact' % (cl, mu, mu*(2*cl+.26)*2))
    c1, c2, rp = [trimesh.load(O+n+'.stl').bounds for n in ('cell_1', 'cell_2', 'contacts_rear_plate')]; sp = trimesh.load(O+'contacts_front_spring.stl').bounds
    print('   measured: room for the spring %.2f mm, cell to rear plate %.2f mm drawn' % (c1[0][0]-58.6, rp[0][0]-c2[1][0]))
    print('   braking that opens the contact: (spring 3 to 8 N + friction 4 to 15 N) / 54 g = %.0f to %.0f g' % (7/.054/9.81, 23/.054/9.81))
    print('4 LENS: ray along the axis from the front'); n = trimesh.load(O+'nose.stl'); cam = trimesh.load(O+'camera.stl')
    for y, z in ((0, -2.4), (3, -2.4), (0, 1)):
        h = lambda m: m.ray.intersects_location([[-5, y, z]], [[1, 0, 0]])[0]; a, b = h(n), h(cam); print('   y %g z %g: nose rubber first at x %s, camera at x %s' % (y, z, 'nothing' if not len(a) else round(a[:, 0].min(), 2), round(b[:, 0].min(), 2) if len(b) else None))
    print('5 ROPE POST, 75 N = 12.1 MPa if the thin roof lets it hinge, 7.9 built in (calc37), layers allowed 20:'); print('  ', {N: (round(12.1*N/75, 1), round(7.9*N/75, 1)) for N in (40, 50, 80, 150)})
    print('6 HEAT of a drill motor, all current into heat, nothing leaves it, 13 g x 0.45 J/gK: ', {(ma, s): round(7.4*ma/2/1000*s/(13*.45)) for ma, s in ((420, 15), (420, 90), (470, 150))}, 'K for (pair mA, s)')
    print('7 LEG shaft socket: need 0.14 to 0.15 N m in all, motor stall 0.21; one side alone holds 0.18 (no friction) to 0.38: %.2f to %.2f times the need' % (.18/.153, .38/.153))
    r = H.run(24.7, 78., nth=36); I = math.pi/4*(9.35**4-8.15**4); print('8 RING MODEL check: plain tube bending at x 26 is %.1f MPa, everything above is the ring being squeezed oval' % (24.7*(78-26.17)*9.35/I))
    g = json.load(open('kedge/phys38/calc37.json'))['pod_moment_Nm']; print('   force pair by hand at 50 N pull: F %.1f N, end %.0f N, mouth %.0f N' % (24.7, 24.7*(78-9)/17.2, 24.7*(78-26.2)/17.2))
    print('9 WEDGE on the point: weight on both points before they bite', round(.2517*9.81*(80-20)/(150-20), 2), 'N, need 0.9 to 5 N a drill in moist lawn (SOIL_CHECK 4.3)')
    f = trimesh.load(O+'drill_leg_L_auger.stl'); print('10 HUB mouth: bore radius at 0.05 / 0.4 mm from the bed', [round(float(np.hypot(*(f.section(plane_origin=(x, 0, 0), plane_normal=(1, 0, 0)).vertices[:, 1:].T)).min()), 2) for x in (8.75, 9.1)], 'tube 7.95: no inner bevel')
