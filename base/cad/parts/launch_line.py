"""Tether path on the rail (DECISIONS D14, D50), worker cad-launch.

D50: the tether leaves the dart tail through the pusher hole on the rail axis and runs straight back along the axis to
ONE pulley on a fork at the rail's rear end. The line runs UNDER that pulley (its bottom is on the dart axis): at the
6 deg tow pitch the line from cad-reel's capstan eyelet behind the launcher is straight (no bend); as the rail aims up
its rear end drops and the line wraps round the back of the pulley up to the eyelet (about 121 deg at 47 deg). No
other pulley: the old bottom and pivot pulleys and the run under the rail are gone.
Pulley: printed PLA, 693ZZ bearing (3 x 8 x 4, the builder has them), M3 screw axle with nut.

Rail frame (u, y, w) as in launch.py.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from cad.lib import Part, Joint, Allow, prim, tf   # noqa: E402

R_PUL = 7.0          # pulley outer radius
R_GROOVE = 6.0       # groove bottom
LINE_D = 1.0
R_PATH = R_GROOVE + LINE_D / 2
PUL_W = 5.0
N_A = 9              # telescoping segments of the pusher -> top pulley run


def geom(n):
    """Pulley centres and line points from the launch.L(P) dict."""
    w_line = n["w_dart"] - 0.4                       # tail hole centre height (dart rests 0.4 low on the cradle)
    u_t = n["u_track0"] - 22.6                        # top / bottom pulley u (behind the cocked SW_SEATED body)
    if n.get("d51"):
        # D51 (D51g, in line; D52 winch drum): the line leaves the top of the drum behind the rail's rear end, on the
        # line axis, straight to the pusher. No rail-rear pulley. "eye" is the drum's tangent point (mid pack radius).
        # the reel axis is the LINE's own axis: parallel to the dart axis through the tail knot (the v35 tie holes sit
        # 3.5 left and 2.4 low of the dart centre line), so eye, pusher hole and knot are collinear in every carriage
        # position
        k = tie(n)["knot"]
        eye = (n["u_track0"] - D51_EYE_DU, float(k[1]), float(k[2]))
        return dict(w_line=float(k[2]), y_line=float(k[1]), w_dart_axis=w_line, eye=eye, p_top_front=eye)
    top = (u_t, 0.0, w_line + R_PATH)                # D50: the line runs under the pulley (hold-down)
    return dict(w_line=w_line, y_line=0.0, top=top, p_top_front=(u_t, 0.0, w_line))


D51_EYE_DU = 57.73           # D52: the line leaves the drum top this far behind the rail rear end (winch.U_D -236;
                             # the cocked yoke reaches 24.0 behind it)
D51_BLOCK = (12.0, 28.0, 24.0, 58.0)   # D51 reel mount block behind the rear end: depth u, half width y, w 24..58
D51_SCREWS = ((-10.0, 40.0), (10.0, 40.0), (-10.0, 54.0), (10.0, 54.0))   # (y, w): 4 x M3 x 20 into the winch frame plate


def tie(n):
    """v34 simple tail tie in the rail frame (u, y, w) at HOME, from launch_dart_v34.json: the knot sits about 2 mm
    behind the tail face, off the axis (y -3.5, w -2.4 from the line axis), inside the pusher's d14 hole; the line runs
    straight back from it through the hole. Dart frame -> rail: u = u_tail_home + L - x, y = -y, w = w_dart - 0.4 + z."""
    if n.get("d51"):                                 # D54: the v37 dart
        import launch_d54 as D54
        return D54.dart_tie(n["P"])
    import json
    J = json.load(open(os.path.join(_HERE, "launch_dart_v34.json")))
    T = J["TIE"]

    def rail(p):
        return (n["u_tail_home"] + J["L"] - p[0], -p[1], n["w_dart"] - 0.4 + p[2])
    return dict(knot=rail(T["knot"]), holes=[rail(h) for h in T["holes"]], knot_r=T["knot_r"], line_d=T["line_d"])


def rail_add(n):
    """Solids to union into the rail: D50 the pulley fork behind the rear end; D51 the reel mount block."""
    g = geom(n)
    u0 = n["u_track0"]
    s = []
    if n.get("d51"):
        # D51 reel mount block behind the rear end (under the cocked yoke, w <= 58): the winch frame's rear plate bolts to its
        # rear face, 4 x M3 x 20 from its front face inside the channel
        du, hy, w0, w1 = D51_BLOCK
        return prim.box(u0 - du, u0 + 0.5, -hy, hy, w0, w1)
    u_t = g["top"][0]
    # cross plate behind the rear tie, then the fork plates
    s.append(prim.box(u_t + R_PUL + 1.5, u0 + 0.01, -n["y_wall1"], n["y_wall1"], n["w_floor0"] - 6.0, n["w_floor0"] + 4.0))
    for sg in (1, -1):
        y0, y1 = (PUL_W / 2 + 1.0, PUL_W / 2 + 5.0) if sg > 0 else (-PUL_W / 2 - 5.0, -PUL_W / 2 - 1.0)
        # D50: low part forward to the rear tie, the tall part round the pulley stays behind the cocked carriage group
        s.append(prim.box(u_t - 10.0, u0 - 1.0, y0, y1, n["w_floor0"] - 6.0, g["w_line"] - 7.0))
        s.append(prim.box(u_t - 10.0, u_t + R_PUL + 2.0, y0, y1, n["w_floor0"] - 6.0, g["top"][2] + 9.0))
    return prim.union(s)


def rail_cut(n):
    g = geom(n)
    c = []
    if n.get("d51"):
        u0 = n["u_track0"]
        for (y, w) in D51_SCREWS:
            c.append(prim.cylX(1.7, u0 - D51_BLOCK[0] - 1.0, u0 + 1.0, y=y, z=w))
        return prim.union(c)
    p = g["top"]
    c.append(prim.cylY(1.7, -PUL_W / 2 - 6.0, PUL_W / 2 + 6.0, x=p[0], z=p[2]))
    return prim.union(c)


def pulley_solid():
    p = prim.cyl(R_PUL, PUL_W, z=-PUL_W / 2)
    groove = prim.revolve_pts([(R_GROOVE, -0.7), (R_PUL + 1, -1.8), (R_PUL + 1, 1.8), (R_GROOVE, 0.7)])
    p = p - groove
    p = p - prim.cyl(4.0 - 0.05, PUL_W + 2, z=-PUL_W / 2 - 1)
    # hub faces recessed 0.6 inside r 4.6 so bosses and the screw head bear on the bearing only (review 3)
    return p - prim.tube(4.6, 3.0, 0.6, z=PUL_W / 2 - 0.6) - prim.tube(4.6, 3.0, 0.6, z=-PUL_W / 2)


def bearing_solid():
    return prim.tube(4.0, 1.5, 4.0, z=-2.0)


def washer_solid():
    """Printed top-hat thrust washer for the fork pulleys: hub r 2.4 x 0.5 on the 693ZZ inner race, flange r 4.4 x 1.0
    on the fork plate (local z from 0 at the race to 1.5 at the plate)."""
    return prim.cyl(2.4, 0.51) + prim.cyl(4.4, 1.0, z=0.5) - prim.cyl(1.65, 3.0, z=-1.0)


def axle_solid(length):
    """M3 screw along z from z = 0 (under the head) to z = length, head below z = 0."""
    return prim.cyl(1.5, length) + prim.cyl(2.75, 3.0, z=-3.0)


def seg(p0, p1, r=LINE_D / 2):
    """Line segment between two points (rail frame) as a thin cylinder."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
        # noqa
    L = float(np.linalg.norm(d))
    c = prim.cyl(r, L, seg=12)
    z = np.array([0.0, 0.0, 1.0])
    v = d / L
    ax = np.cross(z, v)
    s = np.linalg.norm(ax)
    if s < 1e-9:
        M = tf.I4 if v[2] > 0 else tf.Rx(180)
    else:
        M = tf.R(ax / s, math.degrees(math.atan2(s, float(z @ v))))
    return prim.place(c, tf.mul(tf.T(*p0), M))


def parts_line(n, bed, d51=False):
    g = geom(n)
    out = []
    Ry = tf.Rx(-90)                                  # part +z -> rail +y
    if False:
        for nm in ("top", "bottom"):
            p = g[nm]
            ps = pulley_solid()
            out.append(Part(f"launch_pulley_{nm}", ps, "PLA", joint=f"launch_pulley_{nm}", place=Ry, print_tf=bed(ps),
                            color="#e0c060", notes=f"Rail-rear {nm} tether pulley (D51, D36 position: the line runs "
                                                   f"{'over' if nm == 'top' else 'round the back of'} it), groove r {R_GROOVE:g}, 693ZZ inside"))
            out.append(Part(f"launch_pulley_{nm}_brg", bearing_solid(), "bought", joint=f"launch_pulley_{nm}", place=Ry,
                            color="#777c84", bought_ref="693ZZ 3x8x4", notes="Pulley bearing"))
            ax = tf.mul(tf.T(p[0], PUL_W / 2 - 0.5, p[2]), tf.Rx(90))
            out.append(Part(f"launch_pulley_{nm}_axle", axle_solid(10.0), "bought", joint="launch_rail", place=ax,
                            color="#444444", bought_ref="M3x10 SHCS",
                            notes="Pulley axle: head on the bearing inner race inside the +y plate hole, tapped into the -y plate boss"))
    for nm, p, yc in ((("top", g["top"], 0.0),) if not d51 else ()):
        Mp = tf.mul(tf.T(p[0], yc, p[2]), Ry)
        ps = pulley_solid()
        out.append(Part(f"launch_pulley_{nm}", ps, "PLA", joint=f"launch_pulley_{nm}", place=Ry, print_tf=bed(ps),
                        color="#e0c060", notes=f"Rail-rear tether pulley (D50, the line runs under it), groove r {R_GROOVE:g}, 693ZZ inside"))
        out.append(Part(f"launch_pulley_{nm}_brg", bearing_solid(), "bought", joint=f"launch_pulley_{nm}", place=Ry,
                        color="#777c84", bought_ref="693ZZ 3x8x4", notes="Pulley bearing"))
        if nm == "piv":
            # head outside on the bearing inner race (clear of cad-drum's dog post), nyloc on the cheek inner face
            ax = tf.mul(tf.T(p[0], p[1] - 2.0, p[2]), tf.Rx(-90))
            out.append(Part("launch_pulley_piv_axle", axle_solid(20.0), "bought", joint="launch_rail", place=ax,
                            color="#444444", bought_ref="M3x20 SHCS + nyloc nut", notes="Pivot pulley axle"))
        else:
            ax = tf.mul(tf.T(p[0], -PUL_W / 2 - 5.0, p[2]), tf.Rx(-90))
            out.append(Part(f"launch_pulley_{nm}_axle", axle_solid(20.0), "bought", joint="launch_rail",
                            place=ax, color="#444444", bought_ref="M3x20 SHCS + nyloc nut", notes="Pulley axle"))
            ws = washer_solid()
            for sg in (1, -1):
                Mw = tf.mul(tf.T(p[0], sg * 2.0, p[2]), tf.Rx(-90 if sg > 0 else 90))
                out.append(Part(f"launch_pulley_{nm}_washer_{'l' if sg > 0 else 'r'}", ws, "PLA", joint="launch_rail",
                                place=Mw, print_tf=bed(ws, tf.Rx(180)), color="#e0c060",
                                notes="Printed top-hat thrust washer between fork plate and 693ZZ inner race"))
    # line: pusher -> top pulley, telescoped: N_A segments of the cocked length, spread evenly between the pulley
    # tangent and the pusher (segment k slides back by k/(N_A-1) of the carriage travel), so none passes either end
    back = 15.0 if d51 else 0.0                      # D54: the yoke plate's rear face
    L_home = n["u_c_home"] - back - g["p_top_front"][0]
    ls = L_home - n["stroke"] - 0.05
    for k in range(N_A):
        a0 = g["p_top_front"][0] + k * (L_home - ls) / (N_A - 1)
        out.append(Part(f"launch_line_a{k}", seg((a0, g["y_line"], g["w_line"]), (a0 + ls, g["y_line"], g["w_line"])), "bought",
                        joint=f"launch_line_a{k}", color="#f0f0f0",
                        bought_ref="Dyneema braid 1 mm (LINE)",
                        notes=("Tether, reel eye to the pusher on the dart axis" if d51 else "Tether, pusher to top pulley")
                        + " (telescoped in the model)"))
    tk = tie(n)
    k = tk["knot"]
    lp = seg((n["u_c_home"] - back - 0.01, g["y_line"], g["w_line"]), k) + prim.place(prim.cyl(tk["knot_r"] - 0.3, 2 * (tk["knot_r"] - 0.3), z=-(tk["knot_r"] - 0.3), seg=16), tf.T(*k))
    out.append(Part("launch_line_p", lp, "bought", joint="launch_carriage", color="#f0f0f0",
                    notes="Tether from the tail knot (tied through the two tail holes) straight back through the pusher hole"))
    return out


def joints_line(n, d51=False):
    g = geom(n)
    out = []
    for nm, p, yc in ((("top", g["top"], 0.0),) if not d51 else ()):
        out.append(Joint(f"launch_pulley_{nm}", "launch_rail", "rev", (p[0], yc, p[2]), (0, 1, 0)))
    for k in range(N_A):
        out.append(Joint(f"launch_line_a{k}", "launch_rail", "slide", (0, 0, 0), (-1, 0, 0),
                         gear=("launch_carriage", k / (N_A - 1), 0.0)))
    return out


def allowed_line():
    return [Allow("launch_line_a*", "launch_line_a*", "telescoped model of one straight line"),
            Allow("launch_pulley_*_brg", "launch_pulley_*", "693ZZ pressed in the pulley"),
            Allow("launch_pulley_*_axle", "launch_pulley_*_brg", "M3 axle through the bearing bore"),
            Allow("launch_line_*", "launch_pulley_*", "line in the groove"),
            Allow("launch_line_p", "launch_carriage", "line through the pusher hole"),
            Allow("launch_line_p", "launch_dart", "line enters the tail cap hole"),
            Allow("launch_line_a*", "launch_line_p", "same line")]
