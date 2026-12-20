"""v37 audit.json for the viewer and the pack (from check37.json, parts.json, mass_props.json): python3 audit37.py OUT"""
import json, math, sys, numpy as np
from trimesh.transformations import rotation_matrix as RM, translation_matrix as TM
OUT = sys.argv[1]; J = json.load(open(OUT + '/parts.json')); P = J['P']; PP = {p['name']: p for p in J['parts']}
C = json.load(open(OUT + '/check37.json')); M = json.load(open(OUT + '/mass_props.json'))
def world(n, dep):
    chain = []; q = PP[n]
    while True:
        chain.append(q)
        if not q.get('parent'): break
        q = PP[q['parent']]
    T = np.eye(4)
    for i, q in enumerate(chain[::-1]):
        T = T @ (TM(q['pos']) @ RM(math.radians(q.get('sgn', 1) * dep), [0, 1, 0]) if (i == 0 and q.get('axis')) else TM(q['pos']))
    v = np.load(f'{OUT}/{n}.npz')['v']; return (np.c_[v, np.ones(len(v))] @ T.T)[:, :3]
D = P['DEPLOY_DEG']; g = J['ground']
A = dict(clean=C['static'] == {} and C['swing'] == {} and C['stops_ok'] and not any(C['slides'].values()), collisions={**C['static'], **C['swing']},
         kick_range=[0, P['LEG_DEG']], deploy_range=[0, D], kick_steps=int(P['LEG_DEG']) + 2, deploy_steps=int(D) + 2,
         auger_depth_mm={n: round(float(g - world(n, D)[:, 2].min()), 1) for n in ('drill_leg_L_auger', 'drill_leg_R_auger')},
         pod_clear_mm={n: round(float(world(n, D)[:, 2].min() - g), 2) for n in ('drill_leg_L', 'drill_leg_R')},
         motor_end_above_ground_mm=round(float(world('drill_leg_L_motor', D)[:, 2].min() - g), 2), foot_housing_clear_mm=None,
         folded_bbox=C['zones']['folded_bbox'], printed_cm3=round(sum(p['volume_cm3'] for p in J['parts'] if p['printable']), 2),
         printed_g_solid_PLA=M['printed_g'], printed_g_by_material=M['printed_by_material'], hard_stops_mm3=C['stops'], insertion_slides=C['slides'],
         launcher_zones=C['zones'], mass_g=M['totals']['folded']['mass_g'], cg_folded_mm=M['totals']['folded']['cg_mm'],
         note='v37: check37.py (exact meshes: static, pods and leg at 1 deg, hard stops, insertion slides, launcher zones); printed_g_solid_PLA holds the printed mass (PPA-CF / PETG / TPU solid, PLA too: everything at 100 % infill)')
json.dump(A, open(OUT + '/audit.json', 'w'), indent=1); print('clean', A['clean'], A['auger_depth_mm'], A['motor_end_above_ground_mm'])
