"""Bearing seats (cutters), bosses and bearing models. Units mm.

Seat frame (all seats): axis +Z, seat mouth at z = 0, the bore goes down into -Z. Every cutter also reaches
`extra` (default 1.0) above z = 0 so it cleanly opens the host face. Subtract the cutter from the host.

Model frame (all bearing models): axis +Z, bearing top face at z = 0, body in z = [-B, 0]. A model placed at the
identity drops straight into the matching seat (fully seated, top flush with the mouth).

Press fit with crush ribs: the bore is OD + fits.BRG_RIB_BORE (the race never touches the wall), and n half-round
ribs (radius rib_r) stand out of the wall so their crests sit fits.BRG_RIB_INTERF inside the nominal OD radius. The
ribs crush when the bearing is pressed in. A lead-in cone at the mouth starts the ribs gently.

Bearing numbers (d x D x B):
  608     8 x 22 x 7. Model races: inner race OD 12.4, outer race ID 18.6 (shields between, 0.25 recess).
  CSK20PP 20 x 47 x 14 sprag one-way bearing, 50 N m. Nobody has measured the two in the drawer (D69), so there are two
          possible slots on the outside, 3 x 1.5 (the maker's data sheet) and 6 x 1.5 (assumed before), and two in the
          bore, both 6 wide: 1.6 deep (DIN 6885 sheet 3, the data sheet) and 2.8 (sheet 1). Whatever touches a slot has to
          fit all of them: CSK20_OSLOTS, CSK20_ISLOTS, and the shapes made from them (loose key, inner rib) further down.
          Model races: inner OD 30, outer ID 38 (approximate).
  693ZZ   3 x 8 x 4.
  F693ZZ  3 x 8 x 4 with flange 9.5 x 0.6 (flange is part of the 4 mm width, at the top in the model).
"""
import math

from . import prim, tf
from .fits import BRG_RIB_BORE, BRG_RIB_INTERF, KEY_CLEAR, HOLE_CLEAR

# 608
B608_D, B608_OD, B608_W = 8.0, 22.0, 7.0
B608_INNER_OD = 12.4      # model inner race outer diameter
B608_OUTER_ID = 18.6      # model outer race inner diameter
B608_LIP_D = 14.0         # default seat lip bore: outer race seats on the lip, inner race free

# CSK20PP sprag bearing
CSK20_D, CSK20_OD, CSK20_W = 20.0, 47.0, 14.0
CSK20_OSLOTS = ((3.0, 1.5), (6.0, 1.5))   # D69 outer slot, width x depth from the OD: the maker's data sheet, and the older assumption
CSK20_ISLOTS = ((6.0, 1.6), (6.0, 2.8))   # D69 slot in the bore: DIN 6885 sheet 3 (data sheet), and sheet 1
CSK20_IKEY_W, CSK20_IKEY_D = 6.0, 2.8     # inner keyway of the archived designs (reel, D50 launcher: never printed)
CSK20_OKEY_W, CSK20_OKEY_D = 6.0, 1.5     # outer keyway of the archived designs. The D51 build uses the slots above, not these four
CSK20_INNER_OD = 30.0
CSK20_OUTER_ID = 38.0
CSK20_LIP_D = 34.0
CSK20_KEY_RCLEAR = 0.2    # radial clearance between the printed key crest and the outer keyway floor

# 693 / F693
B693_D, B693_OD, B693_W = 3.0, 8.0, 4.0
F693_FL_D, F693_FL_W = 9.5, 0.6
B693_INNER_OD = 4.6
B693_OUTER_ID = 6.6
B693_LIP_D = 5.6

SHIELD_RECESS = 0.25      # model only: shield face sits this far below the race faces


# ---------------------------------------------------------------- generic helpers

def _ring(ri, ro, z0, z1):
    return prim.cyl(ro, z1 - z0, z=z0) - prim.cyl(ri, z1 - z0 + 2, z=z0 - 1)


def _bearing_body(d, D, B, inner_od, outer_id):
    """Ring d x D x B in z = [-B, 0] with shallow shield recesses on both faces (one shell)."""
    s = SHIELD_RECESS
    pts = [(d / 2, -B), (inner_od / 2, -B), (inner_od / 2, -B + s), (outer_id / 2, -B + s), (outer_id / 2, -B),
           (D / 2, -B), (D / 2, 0), (outer_id / 2, 0), (outer_id / 2, -s), (inner_od / 2, -s), (inner_od / 2, 0),
           (d / 2, 0)]
    return prim.revolve_pts(pts, seg=prim.segs(D / 2))


def ribbed_seat(od, depth, n_ribs=8, rib_r=0.6, lead=0.6, bottom="lip", lip_d=None, below=10.0, extra=1.0,
                rib_phase_deg=None, bore_allow=BRG_RIB_BORE, interf=BRG_RIB_INTERF):
    """Generic crush-rib press-fit seat cutter for a bearing of outer diameter od (mm).

    Frame: axis +Z, mouth at z = 0, seat floor at z = -depth, cutter reaches z = +extra.
    bore = od + bore_allow; n_ribs half-round ribs (radius rib_r) with crests at od/2 - interf.
    Ribs sit at angles (k + 0.5) * 360 / n_ribs + rib_phase_deg (default phase 0, so no rib on +X).
    lead: radial size of the 45 deg lead-in cone at the mouth (it also tapers the rib tops).
    bottom: "lip"     a shoulder at z = -depth with a hole of lip_d going `below` further down (outer race seats,
                      inner race free),
            "through" the ribbed bore continues `below` further down,
            "blind"   flat floor at z = -depth with a 0.6 deep relief of lip_d so the inner race stays free.
    """
    if bottom not in ("lip", "through", "blind"):
        raise ValueError("bottom must be lip, through or blind")
    R = (od + bore_allow) / 2
    r_crest = od / 2 - interf
    rc = r_crest + rib_r
    z_bot = -depth - (below if bottom == "through" else 0.0)
    h = extra - z_bot
    bore = prim.cyl(R, h, z=z_bot)
    if n_ribs:
        ph = 0.0 if rib_phase_deg is None else rib_phase_deg
        ribs = []
        for k in range(n_ribs):
            a = math.radians((k + 0.5) * 360.0 / n_ribs + ph)
            ribs.append(prim.cyl(rib_r, h + 2, x=rc * math.cos(a), y=rc * math.sin(a), z=z_bot - 1, seg=24))
        bore = bore - prim.union(ribs)
    r_top = R + lead
    r_bot = r_crest - 0.05
    zc = -(r_top - r_bot)
    cone = prim.revolve_pts([(0, extra), (r_top, extra), (r_top, 0), (r_bot, zc), (0, zc)], seg=prim.segs(r_top))
    parts = [bore, cone]
    if bottom == "lip":
        if lip_d is None:
            raise ValueError("lip_d needed for bottom='lip'")
        parts.append(prim.cyl(lip_d / 2, below + 1.0, z=-depth - below))
    elif bottom == "blind" and lip_d:
        parts.append(prim.cyl(lip_d / 2, 0.6 + 0.5, z=-depth - 0.6))
    return prim.union(parts)


def seat_boss(od, depth, wall=3.0, floor=2.0, bore_allow=BRG_RIB_BORE):
    """Positive cylinder of material around a seat: radius (od + bore_allow) / 2 + wall, z = [-(depth + floor), 0]."""
    r = (od + bore_allow) / 2 + wall
    return prim.cyl(r, depth + floor, z=-(depth + floor))


# ---------------------------------------------------------------- 608

def seat_608(depth=B608_W, bottom="lip", lip_d=B608_LIP_D, below=10.0, n_ribs=8, rib_r=0.6, lead=0.6, extra=1.0):
    """608 (8 x 22 x 7) PLA crush-rib press-fit seat cutter.

    Frame: axis +Z, mouth z = 0, seat floor z = -depth (default 7, bearing flush). Bore 22 + BRG_RIB_BORE = 22.30,
    8 ribs r 0.6 with crests 0.15 inside the 22 mm OD, 0.6 lead-in. Default bottom "lip": 14 mm hole below the floor
    so the outer race seats and the inner race is free. See ribbed_seat for bottom, below, extra.
    """
    return ribbed_seat(B608_OD, depth, n_ribs, rib_r, lead, bottom, lip_d, below, extra)


def boss_608(depth=B608_W, wall=3.0, floor=2.0):
    """Material around a 608 seat: cylinder r 11.15 + wall, z = [-(depth + floor), 0]."""
    return seat_boss(B608_OD, depth, wall, floor)


def bearing_608():
    """608 model: ring 8 x 22 x 7, z = [-7, 0], shield recesses 0.25 between r 6.2 and r 9.3."""
    return _bearing_body(B608_D, B608_OD, B608_W, B608_INNER_OD, B608_OUTER_ID)


def bearing_608_inner_race():
    """Inner race envelope only (r 4 to 6.2, z = [-7, 0]): use it to check that a host leaves the inner race free."""
    return _ring(B608_D / 2, B608_INNER_OD / 2, -B608_W, 0.0)


# ---------------------------------------------------------------- CSK20PP

def seat_csk20(depth=CSK20_W, bottom="lip", lip_d=CSK20_LIP_D, below=10.0, key_deg=0.0, n_ribs=10, rib_r=0.6,
               lead=0.8, extra=1.0):
    """CSK20PP (20 x 47 x 14) seat cutter with crush ribs and a printed anti-rotation key.

    Frame: axis +Z, mouth z = 0, floor z = -depth (default 14). Bore 47 + BRG_RIB_BORE = 47.30, 10 ribs placed
    between keys. The host keeps a key rib on angle key_deg (default +X): width 6 - 2 * KEY_CLEAR = 5.6, crest at
    r = 23.5 - (CSK20_OKEY_D - CSK20_KEY_RCLEAR) = 22.2, running the full seat depth, that engages the 6 mm outer
    keyway of the bearing so the outer race cannot turn. Default bottom "lip" with a 34 mm hole (inner race free).
    """
    cut = ribbed_seat(CSK20_OD, depth, n_ribs, rib_r, lead, bottom, lip_d, below, extra, rib_phase_deg=key_deg)
    R = (CSK20_OD + BRG_RIB_BORE) / 2
    w = CSK20_OKEY_W - 2 * KEY_CLEAR
    r_in = CSK20_OD / 2 - (CSK20_OKEY_D - CSK20_KEY_RCLEAR)
    zb = -depth - (below if bottom == "through" else 0.0) - 0.01
    key = prim.box(r_in, R + 1.0, -w / 2, w / 2, zb - 1, 0.0)
    key = prim.place(key, tf.Rz(key_deg))
    return cut - key


def boss_csk20(depth=CSK20_W, wall=4.0, floor=2.0):
    """Material around a CSK20PP seat: cylinder r 23.65 + wall, z = [-(depth + floor), 0]."""
    return seat_boss(CSK20_OD, depth, wall, floor)


def bearing_csk20(okey_deg=0.0, ikey_deg=0.0):
    """CSK20PP model: 20 x 47 x 14, z = [-14, 0], outer keyway 6 x CSK20_OKEY_D on angle okey_deg, inner keyway
    6 x 2.8 (from the 20 mm bore) on angle ikey_deg. Real parts have both keyways; their relative angle is free."""
    b = _bearing_body(CSK20_D, CSK20_OD, CSK20_W, CSK20_INNER_OD, CSK20_OUTER_ID)
    ok = prim.box(CSK20_OD / 2 - CSK20_OKEY_D, CSK20_OD / 2 + 1, -CSK20_OKEY_W / 2, CSK20_OKEY_W / 2,
                  -CSK20_W - 1, 1)
    ik = prim.box(0, CSK20_D / 2 + CSK20_IKEY_D, -CSK20_IKEY_W / 2, CSK20_IKEY_W / 2, -CSK20_W - 1, 1)
    return b - prim.place(ok, tf.Rz(okey_deg)) - prim.place(ik, tf.Rz(ikey_deg))


# ---- D69: one loose key and one rib that fit every slot of CSK20_OSLOTS / CSK20_ISLOTS
PRINT_ERR = 0.2                           # printing error a side the shapes below are made for
SLOT_TOL = 0.05                           # a slot of the steel may be this much narrower in all
KEY_N = tuple(w - 2 * PRINT_ERR - SLOT_TOL for w, _ in CSK20_OSLOTS)     # widths of the key's two noses: 2.55 and 5.55
KEY_CREST = CSK20_OD / 2 - min(d for _, d in CSK20_OSLOTS) + 0.3         # r of the nose's tip, 0.3 over the slot's floor
KEY_R = (23.85, 26.05)                    # r of the key's wide middle: just outside the bearing, and its back
KEY_W, KEY_L, KEY_GAP = 10.0, 13.6, 0.4   # middle's width, length along the axis, free length in the pocket
KEY_BACK = 0.45                           # radial room behind the key
KEY_RIDGE = 0.45                          # two small ridges in the pocket reach this far into the key's back: they push the nose down to 0.15 above the slot's
                                          # floor or right onto it, and get squashed when the key is printed too fat
KEY_LEAD = 0.5                            # slope at both ends: lead in, and room for a squashed first layer
RIB_CREST = CSK20_D / 2 + min(d for _, d in CSK20_ISLOTS) - 0.25         # r 11.35: 0.05 of air left when it prints 0.2 too high
RIB_W = min(w for w, _ in CSK20_ISLOTS) - 2 * PRINT_ERR - SLOT_TOL       # 5.55


def _bar(x0, x1, w, l, lead, tip=0.0):
    """Box x0..x1, |y| <= w/2, z 0..l, every edge at both ends sloped by lead; tip: slope along the two edges at x1 (or x0 when negative)."""
    a, t = w / 2, abs(tip)
    pts = []
    for z, d in ((0.0, lead), (lead, 0.0), (l - lead, 0.0), (l, lead)):
        lo, hi, b = x0 + d, x1 - d, a - d
        for sy in (1, -1):
            pts += [(lo, sy * (b - (t if tip < 0 else 0)), z), (lo + (t if tip < 0 else 0), sy * b, z),
                    (hi, sy * (b - (t if tip > 0 else 0)), z), (hi - (t if tip > 0 else 0), sy * b, z)]
    from manifold3d import Manifold
    return Manifold.hull_points(pts)


def csk20_key(narrow=True):
    """The loose key between a gear and the bearing's outer ring, z = 0..KEY_L, in its place on +X: a wide middle that sits in the gear's
    pocket and a nose on both sides, one for a 3 mm slot, one for a 6 mm slot. narrow: which of them looks at the bearing. Prints standing."""
    l_n = KEY_R[0] - KEY_CREST
    s = _bar(KEY_R[0], KEY_R[1], KEY_W, KEY_L, KEY_LEAD)
    inn, out = KEY_N if narrow else KEY_N[::-1]
    s = s + _bar(KEY_CREST, KEY_R[0] + 1.3, inn, KEY_L, KEY_LEAD, -0.35)
    return s + _bar(KEY_R[1] - 1.3, KEY_R[1] + l_n, out, KEY_L, KEY_LEAD, 0.35)


def csk20_pocket(z0, z_mouth, up=True, clear=KEY_CLEAR):
    """Cutter for the key's pocket in a gear, on +X, z = z0 .. z0 + KEY_L + KEY_GAP (z0: its floor, the side away from the mouth; up=False: the
    mouth lies on the -z side and the pocket goes from z0 downwards). Closed towards the mouth, so the key goes in from inside the empty
    seat and the bearing then keeps it there. The lip over it stands back 0.6 from the seat: a bridge that sags cannot touch the bearing."""
    h, sg = KEY_L + KEY_GAP, 1 if up else -1
    zz = lambda a, b: (min(z0 + sg * a, z0 + sg * b), max(z0 + sg * a, z0 + sg * b))
    l_n = KEY_R[0] - KEY_CREST
    c = prim.box(20.0, KEY_R[1] + KEY_BACK, -KEY_W / 2 - clear, KEY_W / 2 + clear, *zz(0, h))
    c = c + prim.box(KEY_R[1], KEY_R[1] + l_n + KEY_BACK, -max(KEY_N) / 2 - clear - 0.1, max(KEY_N) / 2 + clear + 0.1, *zz(0, h))
    from manifold3d import Manifold
    xb = KEY_R[1] + KEY_BACK
    for y in (-4.1, 4.1):                                                 # the ridges: 3.4 long at the foot, sloped all round
        t = KEY_BACK + KEY_RIDGE
        zc, q = z0 + sg * h / 2, []
        for x, b, l in ((xb + 0.05, 0.55, 1.7), (xb - t, 0.15, 1.7 - t)):
            q += [(x, y + i * b, zc + j * l) for i in (1, -1) for j in (1, -1)]
        c = c - Manifold.hull_points(q)
    m0, m1 = sorted((z0 + sg * (h - 0.5), z_mouth + sg * 1.0))
    return c + prim.box(20.0, CSK20_OD / 2 + 0.75, -KEY_W / 2 - clear, KEY_W / 2 + clear, m0, m1)


KEY_POCKET_R = KEY_R[1] + (KEY_R[0] - KEY_CREST) + KEY_BACK              # the pocket's deepest place


def csk20_inner_rib(z0, z1, r0, lead_top=1.0):
    """Rib for the slot in the bearing's bore, on +X, z0..z1, sloped at its upper end (that end goes in first) and along its two outer edges."""
    a, e, f = RIB_W / 2, 0.45, 0.6
    pts = []
    for z, dx, dy in ((z0, 0.0, 0.0), (z1 - lead_top, 0.0, 0.0), (z1, lead_top, f)):
        x = RIB_CREST - dx
        for sy in (1, -1):
            pts += [(r0, sy * (a - dy), z), (x - e, sy * (a - dy), z), (x, sy * (a - dy - e), z)]
    from manifold3d import Manifold
    return Manifold.hull_points(pts)


def bearing_csk20_inner_race():
    """Inner race envelope (r 10 to 15, z = [-14, 0]) for free-race checks."""
    return _ring(CSK20_D / 2, CSK20_INNER_OD / 2, -CSK20_W, 0.0)


# ---------------------------------------------------------------- 693 / F693

def seat_693(depth=B693_W, bottom="lip", lip_d=B693_LIP_D, below=6.0, n_ribs=6, rib_r=0.4, lead=0.4, extra=1.0):
    """693ZZ (3 x 8 x 4) crush-rib seat cutter. Frame: axis +Z, mouth z = 0, floor z = -depth (default 4).
    Bore 8.30, 6 ribs r 0.4 crests 0.15 inside the OD, lip hole 5.6 below by default."""
    return ribbed_seat(B693_OD, depth, n_ribs, rib_r, lead, bottom, lip_d, below, extra)


def seat_f693(flange_recess=True, bottom="lip", lip_d=B693_LIP_D, below=6.0, n_ribs=6, rib_r=0.4, lead=0.3,
              extra=1.0):
    """F693ZZ (3 x 8 x 4, flange 9.5 x 0.6) seat cutter. Frame: axis +Z, mouth z = 0.

    flange_recess=True: a 9.5 + HOLE_CLEAR counterbore 0.6 + 0.05 deep takes the flange, so the bearing top is
    flush with z = 0 (place bearing_f693() at the identity); the ribbed 8 mm bore reaches z = -4.
    flange_recess=False: the flange sits on the host face; the ribbed bore is 3.4 deep (place the model at z = +0.6).
    """
    if flange_recess:
        cut = ribbed_seat(B693_OD, B693_W, n_ribs, rib_r, lead, bottom, lip_d, below, extra)
        cb = prim.cyl((F693_FL_D + HOLE_CLEAR) / 2, F693_FL_W + 0.05 + extra, z=-(F693_FL_W + 0.05))
        return cut + cb
    return ribbed_seat(B693_OD, B693_W - F693_FL_W, n_ribs, rib_r, lead, bottom, lip_d, below, extra)


def boss_693(depth=B693_W, wall=2.5, floor=1.5):
    """Material around a 693 / F693 seat: cylinder r 4.15 + wall, z = [-(depth + floor), 0]."""
    return seat_boss(B693_OD, depth, wall, floor)


def bearing_693():
    """693ZZ model: 3 x 8 x 4, z = [-4, 0]."""
    return _bearing_body(B693_D, B693_OD, B693_W, B693_INNER_OD, B693_OUTER_ID)


def bearing_f693():
    """F693ZZ model: 3 x 8 x 4 body z = [-4, 0], flange 9.5 x 0.6 at the top, z = [-0.6, 0]."""
    body = _bearing_body(B693_D, B693_OD, B693_W, B693_INNER_OD, B693_OUTER_ID)
    fl = _ring(B693_OUTER_ID / 2 + 0.3, F693_FL_D / 2, -F693_FL_W, 0.0)
    return body + fl
