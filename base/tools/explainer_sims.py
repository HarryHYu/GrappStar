"""Interactive explainer sims of the D51 base: one self-contained page per mechanism, one for the whole chain.

    GRAPPSTAR_BUILD=D51 python -m tools.explainer_sims [OUT]        (default OUT: base/out/explainer)
    python -m tools.explainer_sims OUT --only reel,motor            (some pages; index.html is always rewritten)

Every page shows only its mechanism's parts (meshes from the D51 Assembly, the rest left out or ghosted faint), posed
by the real kinematics: Assembly.values(S) runs every subsystem kin() (drum, frame, launch, winch), the cock and
the shot use the launch release table (the real tooth contact between the big gear and the rack) through the
launch_gear_deg / launch_travel state keys, the D52 winch collar and drum through the clutch / winch_deg keys, and the
line comes from winch.line_head and Assembly.line. Labels
follow the parts, arrows show which way each moving part turns or slides (taken from the joint tracks), and each page
has play / pause, speed, MOTOR FORWARD / MOTOR BACKWARD, a slider and a plain-language box that follows the step.

parts.html is the parts gallery: every base part (and every KEDGE v35 dart part, from --dart, default kedge/out35)
on its own with an inset of the whole assembly, a plain-language card (material, size, mass, how many, what it
touches: Manifold.min_gap between the posed parts, plus the gear pairs) and previous / next.

The pages are single offline files: three.js r128 and OrbitControls (tools/web/vendor), tools/web/viewer_core.js,
the data and the app are inlined; no external scripts. index.html links them. Rerun this on a rebuilt base: the
part names and S keys it uses are listed in PAGES and the state builders below.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import math
import os
import sys
import time
from fnmatch import fnmatchcase

os.environ.setdefault("GRAPPSTAR_BUILD", "D51")

import numpy as np  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from tools.assembly import Assembly  # noqa: E402
from tools.params import load_params  # noqa: E402
from tools import timeline as TL  # noqa: E402
from tools.render import encode_mesh, encode_tracks, track_box, ground_z, _ground_below, WEB  # noqa: E402

DEFAULT_OUT = os.path.join(BASE, "out", "explainer")


# ================================================================================================ kinematics helpers
class Kin:
    """The D51 forward run from the big gear rest, from the launch module's own functions: big gear angle from the
    wiper angle (drive 26T -> big gear 40T, first tooth bite LAG deg after the rest so the release falls on the spec's
    release_deg), carriage travel from the release table (upper envelope of the real tooth contact)."""

    def __init__(self, P, asm):
        self.P, self.asm = P, asm
        la = asm.modules["launch"]
        self.la = la
        self.rt = la.release_table(P)
        self.stroke = float(la.L(P)["stroke"])
        self.ratio = float(la.K.gears(P)["ratio"])
        self.g0 = float(la.gear_angle_for_travel(P, 0.0))
        shot = P.D51["shot"]
        self.cock_stop = float(shot["cock_stop_deg"])
        self.release = float(shot["release_deg"])
        self.rest = float(shot["cycle_deg"])
        self.th_rel = float(self.rt["theta_release"])
        self.tr_rel = float(self.rt["travel_release"])
        self.lag = self.release - (self.g0 - self.th_rel) * self.ratio
        self.xs = -np.asarray(self.rt["theta"], float)
        self.ys = np.asarray(self.rt["travel"], float)
        self.pitch = float(P.D51["pitch_deg"])
        ck = P.D51["cock_steps"]
        self.clutch_deg = float(ck["clutch_deg"])     # wiper deg for the winch collar to screw fully in or out (D52)
        self.play = float(ck["play_deg"])             # the sleeve hex ring's lost motion
        self.fire_stop = float(shot.get("fire_stop_deg", self.cock_stop))
        self.ratio_drum = float(P.D51["reel"]["rotor_ratio"])
        ax = P.LAYOUT["axes"]["winch_drum"]
        self.drum_c = np.asarray(ax["origin"], float)
        wn = asm.modules["winch"]
        self.wn = wn
        n = wn.N(P)
        self.line_dir = np.asarray(n["u_dir"], float)
        self.drum_top = np.asarray(wn.line_head(P, {})[1], float)
        self.drum_c[1] = float(n["y"]["line"])

    def gear(self, w):
        return self.g0 - max(0.0, w - self.lag) / self.ratio

    def travel(self, gd):
        if gd <= self.th_rel:
            return self.tr_rel
        k = int(np.clip(np.searchsorted(self.xs, -gd), 1, len(self.xs) - 1))
        return float(max(self.ys[k - 1], self.ys[k]))

    def state(self, w, gd=None, tr=None, clutch=0.0, drum=None, sleeve=None, **kw):
        """S for a wiper angle w (forward deg from the big gear rest; the sleeve turns with it unless sleeve is given),
        the winch collar (clutch 1 in the drum's dogs, 0 out) and the drum's own angle (drum, deg)."""
        gd = self.gear(w) if gd is None else gd
        tr = self.travel(gd) if tr is None else tr
        S = dict(wiper_deg=float(w), sleeve_deg=float(w if sleeve is None else sleeve), launch_gear_deg=float(gd),
                 launch_travel=float(tr), clutch=float(clutch), line_out_m=0.0, dart_flight=0.0, dart_return=0.0,
                 anchored=0, fired=0, aim_deg=self.pitch, cock=tr / self.stroke, phase="explainer")
        if drum is not None:
            S["winch_deg"] = float(drum)
        S.update(kw)
        return S


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def seg(dur, n, fn, title, text, dir_=0, tags=None):
    """A piece of a mode: n + 1 states fn(u), u 0..1, over dur seconds of page time, and the step text shown from its
    first state on (dir_: +1 motor forward, -1 backward, 0 off)."""
    return dict(dur=float(dur), n=int(n), fn=fn, title=title, text=text, dir=dir_, tags=tags or {})


def forward_run(K, clutch_from=1.0, with_dart=True, hold_text=None, tags=None):
    """Cock to the cock stop, hold, the fire's first stage to the plateau, the take-up at full draw, then on to the
    release, the throw (slow motion), the dart leaves while the big gear runs on to its rest."""
    tags = tags or {}
    tr_rel = K.tr_rel

    def cl(w):
        return max(0.0, clutch_from - w / K.clutch_deg) if clutch_from > 0 else 0.0

    w_cs, w_fs, w_rel, w_rest = K.cock_stop, K.fire_stop, K.release, K.rest
    gd_rel = K.gear(w_rel)
    gd_fs, tr_fs = K.gear(w_fs), K.travel(K.gear(w_fs))
    out = [
        seg(4.0, 100, lambda u: K.state(w_cs * u, clutch=cl(w_cs * u), drum=0.0),
            f"Cocking: motor forward, 0 to {w_cs:.0f} deg",
            "The drive gear turns the big gear. The big gear's teeth mesh with a rack (a straight row of teeth) under "
            "the carriage, so the turning gear drags the carriage back down the rail and the three springs stretch. The "
            "dart rides on the carriage. (In a real cock this happens in 24 short steps, each followed by a take-up.)",
            1, tags.get("cock")),
        seg(1.6, 8, lambda u: K.state(w_cs, clutch=0.0, drum=0.0),
            f"Cocked and held at {w_cs:.0f} deg (READY)",
            hold_text or "The motor stops with the carriage about 23 cm back and each spring pulling about 40 N. The "
            "backstop and the self-locking worm hold it there with no power. The motor has just run backward for a "
            "moment to wind in the slack line (take-up); the launcher did not move.", 0, tags.get("hold")),
        seg(1.2, 30, lambda u: K.state(w_cs + (w_fs - w_cs) * u, clutch=0.0, drum=0.0),
            "Fire, stage 1: forward to full draw",
            f"The motor runs forward again: the big gear drags the carriage the last centimetre to full draw and on "
            f"along the last tooth's flat top (the plateau) to {w_fs:.1f} deg, short of the release.", 1, tags.get("draw")),
        seg(1.2, 12, lambda u: K.state(w_fs, gd=gd_fs, tr=tr_fs, clutch=min(1.0, 2.0 * u), drum=0.0),
            "Fire, stage 2: a take-up at full draw",
            "A short backward run: the backstop holds the full draw and the reel winds in the line the last draw left "
            "slack, so the line is tight through the pusher hole.", -1, tags.get("hold")),
        seg(0.9, 24, lambda u: K.state(w_fs + (w_rel - w_fs) * u, clutch=max(0.0, 1.0 - 2.0 * u), drum=0.0),
            "Fire, stage 3: forward through the play to the release",
            f"Forward again: the first {K.play:.0f} deg only free the reel (the sleeve's play); then the big gear turns on "
            "the last few degrees to the release.", 1, tags.get("draw")),
        seg(0.9, 30, lambda u: K.state(w_rel, gd=gd_rel - 0.2 * u, tr=tr_rel * (1.0 - u * u), clutch=0.0, drum=0.0),
            "Let go at about 433 deg",
            "The big gear has two layers. The drive gear turns the full layer; the front layer, which meshes with the "
            "rack, has teeth on only part of its edge (27 of 40). At about 433 deg its last tooth slides off the end of "
            "the rack, and nothing holds the carriage any more: the springs throw it up the rail. Slow motion: the "
            "real throw takes about 0.05 s.", 1, tags.get("throw")),
    ]
    if with_dart:
        out.append(seg(2.2, 50, lambda u: K.state(w_rel + (w_rest - w_rel) * u, gd=min(gd_rel - 0.2, K.gear(w_rel + (w_rest - w_rel) * u)),
                                                 tr=0.0, clutch=0.0, drum=0.0, dart_flight=0.05 * u, fired=1),
                       "Carriage stops, dart flies on",
                       "The carriage's spring arms hit the stops (springy printed buffers) and the carriage stops dead. "
                       "The dart is not fixed to it, so it flies on up the shot line. The big gear runs on to its rest, "
                       "ready for the next cock.", 1, tags.get("after")))
    return out


# ================================================================================================ page definitions
SPRINGS = [f"launch_spring_{s}_{i}" for s in "lrm" for i in range(5)]
SPRING_ALL = SPRINGS + [f"launch_spring_{s}_hook_{h}" for s in "lrm" for h in "ac"] + ["launch_anchor_pin_l", "launch_anchor_pin_r", "launch_anchor_pin_m", "launch_spring_bridge", "launch_yoke_peg_m"]
RAIL = ["launch_rail_rear", "launch_rail_mid", "launch_rail_front", "launch_rail_splice_l", "launch_rail_splice_r"]
STOPS = ["launch_stop_frame_l", "launch_stop_frame_r", "launch_stop_spring_l", "launch_stop_spring_r"]

C_FWD, C_BWD = "#15803d", "#1d4ed8"
C_ARROW = "#e11d48"


def page_motor(K):
    fwd = [seg(4.0, 90, lambda u: K.state(180.0 * u), "Motor forward",
               "The wiper motor runs forward. Inside its box a worm (a gear shaped like a screw) turns a big wheel on the "
               "output shaft. The coupler hub is clamped on that shaft, so it turns too.", 1),
           seg(4.0, 90, lambda u: K.state(180.0 + 180.0 * u), "The shear pin carries the turn",
               "The shear pin sits half in the hub and half in the coupler, so the coupler turns with the hub. The "
               "coupler turns the hex main shaft, and the main shaft turns the launcher. Forward is the launcher's "
               "direction: it cocks and fires.", 1)]
    bwd = [seg(4.0, 90, lambda u: K.state(-180.0 * u), "Motor backward",
               "Same parts, opposite way. Backward is the reel's direction: it winds line in. Nothing shifts or clicks "
               "over; the direction alone picks the job (the one-way bearings page shows how).", -1),
           seg(4.0, 90, lambda u: K.state(-180.0 - 180.0 * u), "Stopped means held",
               "When the motor stops, the worm cannot be turned from the wheel side, so the shaft stays locked without "
               "power. That is how a cocked spring or a tight line is held. If something jams, the shear pin snaps "
               "(at about 7 N m) before a gear breaks; spare pins are printed with the parts.", -1)]
    return dict(
        name="motor", title="Motor and Coupler", heading="Motor, coupler and shear pin",
        desc="The one wiper motor, the coupler with its shear pin (the safety fuse) and the main shaft.",
        lead="One 12 V wiper motor turns everything. The coupler joins it to the main shaft, with a shear pin as a fuse.",
        parts=["frame_wiper_motor", "frame_motor_adapter", "frame_wiper_shaft", "drum_coupler_hub", "drum_shear_pin",
               "drum_coupler", "drum_shaft", "drum_drive_ring", "drum_index_lever", "drum_index_block", "drum_magnet_cap",
               "launch_sleeve"],
        ghost={"frame_motor_adapter": 0.14, "drum_coupler": 0.2, "drum_coupler_hub": 0.55, "launch_sleeve": 0.12}, glow=["drum_shear_pin"],
        colors={"drum_coupler_hub": "#f59e0b", "drum_shear_pin": "#e11d48", "drum_coupler": "#3b82f6",
                "drum_shaft": "#475569", "frame_wiper_shaft": "#9ca3af", "drum_drive_ring": "#d97706"},
        labels=[
            dict(t="Wiper motor", sub="12 V, worm gearbox inside", a=dict(part="frame_wiper_motor"), d=[-230, -60]),
            dict(t="Motor output shaft", a=dict(part="frame_wiper_shaft"), d=[-200, 150]),
            dict(t="Coupler hub", sub="clamped on the motor shaft", a=dict(part="drum_coupler_hub"), d=[-120, 210]),
            dict(t="Shear pin", sub="the fuse: snaps at about 7 N m", a=dict(part="drum_shear_pin"), d=[-60, -200], c="red"),
            dict(t="Coupler", sub="see-through here; 30-tooth gear on its rim", a=dict(part="drum_coupler", off=[0, 10, 30]), d=[40, -230], c="blue"),
            dict(t="Turn counter", sub="6 bumps press a switch", a=dict(part="drum_index_lever"), d=[-240, 60], m=1),
            dict(t="Main shaft", sub="hex, to the launcher", a=dict(part="drum_shaft", off=[0, 40, 0]), d=[160, 150]),
            dict(t="Drive ring", sub="bolted to the launch sleeve", a=dict(part="drum_drive_ring"), d=[190, -110]),
        ],
        arrows=[dict(joint="drum_main", r=48, along=24, c=C_ARROW), dict(joint="drum_main", r=20, along=150, c=C_ARROW)],
        cam=dict(az=42, el=20, fit=["drum_coupler", "drum_coupler_hub", "drum_shaft", "frame_wiper_motor", "drum_drive_ring"], margin=0.6, shift=[0, 0, -30]),
        modes=dict(fwd=dict(label="Motor forward", segs=fwd), bwd=dict(label="Motor backward", segs=bwd)),
        info="""<h3>The worm gearbox</h3><svg viewBox="0 0 320 150" role="img" aria-label="Worm and wheel: the worm turns the wheel, the wheel cannot turn the worm">
<circle cx="225" cy="75" r="58" class="sk"/><g class="tt">""" + "".join(
            f'<line x1="{225 + 58 * math.cos(math.radians(a)):.1f}" y1="{75 + 58 * math.sin(math.radians(a)):.1f}" x2="{225 + 66 * math.cos(math.radians(a)):.1f}" y2="{75 + 66 * math.sin(math.radians(a)):.1f}"/>'
            for a in range(0, 360, 15)) + """</g>
<rect x="30" y="2" width="120" height="22" rx="4" class="sk"/>""" + "".join(
            f'<line x1="{40 + 12 * i}" y1="2" x2="{48 + 12 * i}" y2="24" class="tt"/>' for i in range(9)) + """
<text x="20" y="48">worm (on the motor)</text><text x="196" y="80">wheel</text><text x="170" y="146">output shaft</text>
<path d="M60 70 q30 25 0 50" class="ar"/><text x="10" y="140">motor turns the worm</text></svg>
<p>The worm is a screw-shaped gear on the motor. One turn of the worm moves the wheel by just one tooth, so the
output is slow and strong. Pushing on the wheel cannot turn the worm back (the thread is too flat), so the gearbox
is <b>self-locking</b>: it holds its position when the power is off.</p>""",
    )


def page_one_way(K):
    tg_f = {"b1": "LOCKED", "b2": "FREE"}
    tg_b = {"b1": "FREE", "b2": "LOCKED"}
    fwd = [seg(3.0, 70, lambda u: K.state(200.0 * u, clutch=0.0), "Forward: bearing 1 grips",
               "The motor turns the launch sleeve forward. One-way bearing 1 sits between the sleeve and the drive "
               "gear. Turned this way it grips (LOCKED), so the drive gear turns with the sleeve and turns the big gear.",
               1, tg_f),
           seg(3.0, 70, lambda u: K.state(200.0 + (K.cock_stop - 200.0) * u, clutch=0.0), "The backstop lets it pass",
               "One-way bearing 2, the backstop, sits between the big gear and a fixed stub that never turns. The big "
               "gear is turning its allowed way, so the backstop spins freely (FREE) and the carriage is pulled back.",
               1, tg_f)]
    gd_c, tr_c = K.gear(K.cock_stop), K.travel(K.gear(K.cock_stop))
    bwd = [seg(3.0, 70, lambda u: K.state(K.cock_stop - 150.0 * u, gd=gd_c, tr=tr_c, clutch=1.0), "Backward: bearing 1 slips",
               "Now the motor turns the sleeve backward. Bearing 1 spins freely (FREE), so the drive gear does not move. "
               "The motor's turn only goes on to the reel.", -1, tg_b),
           seg(3.0, 70, lambda u: K.state(K.cock_stop - 150.0 - 150.0 * u, gd=gd_c, tr=tr_c, clutch=1.0),
               "The backstop holds the springs",
               "The stretched springs pull the carriage and try to turn the big gear backward. The backstop grips its "
               "fixed stub (LOCKED), so nothing moves: the launcher stays cocked while the reel winds in line.", -1, tg_b)]
    return dict(
        name="one_way_bearings", title="One-Way Bearings", heading="Two one-way bearings",
        desc="Bearing 1 in the drive gear grips only going forward; bearing 2, the backstop, stops the big gear turning back.",
        lead="A one-way bearing grips when it is turned one way and spins freely the other way. Two of them let the "
             "motor's direction choose the job.",
        parts=["launch_sleeve", "drum_drive_ring", "drum_shaft", "launch_drive_gear", "launch_sprag", "launch_big_gear",
               "launch_backstop", "launch_gear_stub", "launch_carriage", "launch_carriage_yoke"],
        ghost={"launch_drive_gear": 0.34, "launch_big_gear": 0.34, "launch_carriage": 0.1, "launch_carriage_yoke": 0.1,
               "drum_shaft": 0.25},
        colors={"launch_sprag": "#16a34a", "launch_backstop": "#c026d3", "launch_gear_stub": "#1f2937",
                "launch_sleeve": "#64748b", "launch_drive_gear": "#2563eb", "launch_big_gear": "#60a5fa"},
        labels=[
            dict(t="Launch sleeve", sub="turns with the motor", a=dict(part="launch_sleeve", off=[0, 30, 0]), d=[150, 150]),
            dict(t="Drive gear", sub="26 teeth", a=dict(part="launch_drive_gear", off=[0, 0, -28]), d=[110, 120]),
            dict(t="One-way bearing 1", sub="inside the drive gear", a=dict(part="launch_sprag"), d=[200, 20], c="green"),
            dict(t="Big gear", sub="40 teeth", a=dict(part="launch_big_gear", off=[30, 0, 30]), d=[-150, -120]),
            dict(t="One-way bearing 2: backstop", sub="inside the big gear", a=dict(part="launch_backstop"), d=[-230, 40], c="purple"),
            dict(t="Fixed stub", sub="never turns", a=dict(part="launch_gear_stub", off=[0, -20, 0]), d=[-180, 150]),
            dict(t="Carriage", sub="the springs pull it", a=dict(part="launch_carriage"), d=[-120, -70]),
        ],
        tags=[dict(id="b1", a=dict(part="launch_sprag"), d=[200, -24]), dict(id="b2", a=dict(part="launch_backstop"), d=[-230, -6])],
        arrows=[dict(joint="launch_sleeve", r=26, along=40, c=C_ARROW), dict(joint="launch_drive", r=40, along=2, c=C_ARROW),
                dict(joint="launch_big_gear", r=58, along=2, c=C_ARROW)],
        cam=dict(az=118, el=20, fit=["launch_big_gear", "launch_drive_gear", "launch_sleeve"], margin=0.74),
        modes=dict(fwd=dict(label="Motor forward", segs=fwd), bwd=dict(label="Motor backward", segs=bwd)),
        info="""<h3>Inside a one-way bearing</h3><svg viewBox="0 0 360 150" role="img" aria-label="One-way bearing: rollers in wedge-shaped pockets">
<circle cx="80" cy="75" r="62" class="sk"/><circle cx="80" cy="75" r="30" class="sk"/>""" + "".join(
            f'<circle cx="{80 + 46 * math.cos(math.radians(a)):.1f}" cy="{75 + 46 * math.sin(math.radians(a)):.1f}" r="9" class="ro"/>'
            for a in range(0, 360, 45)) + """
<text x="160" y="40">One way: the rollers wedge.</text><text x="160" y="58">The rings lock: it GRIPS.</text>
<text x="160" y="100">Other way: the rollers roll.</text><text x="160" y="118">The rings slip: it is FREE.</text></svg>
<p>Small rollers sit in wedge-shaped pockets between an inner and an outer ring. Turned one way they jam into the
narrow end and lock the rings together. Turned the other way they roll into the wide end and the rings slip.</p>""",
    )


def page_cock_fire(K):
    tags = dict(cock={"b2": "FREE"}, hold={"b2": "LOCKED", "st": "COCKED"}, draw={"b2": "FREE"},
                throw={"st": "RELEASED"}, after={})
    fwd = forward_run(K, clutch_from=0.0, tags=tags)
    gd_c, tr_c = K.gear(K.cock_stop), K.travel(K.gear(K.cock_stop))
    bwd = [seg(4.0, 80, lambda u: K.state(K.cock_stop - 300.0 * u, gd=gd_c, tr=tr_c), "Motor backward while cocked",
               "Running backward does nothing here. Bearing 1 lets the sleeve slip inside the drive gear, and the "
               "backstop stops the big gear turning back, so the carriage stays cocked. This is the take-up step: the "
               "backward turn only drives the reel, which winds in the slack line.", -1, {"b2": "LOCKED", "st": "COCKED"})]
    parts = (["launch_sleeve", "launch_drive_gear", "launch_big_gear", "launch_backstop", "launch_gear_stub",
              "launch_carriage", "launch_carriage_yoke", "launch_yoke_peg_l", "launch_yoke_peg_r", "launch_muzzle_roller",
              "launch_dart"] + SPRING_ALL + RAIL + STOPS)
    ghost = {n: 0.1 for n in RAIL}
    ghost.update({"launch_stop_frame_l": 0.12, "launch_stop_frame_r": 0.12, "launch_stop_spring_l": 0.4,
                  "launch_stop_spring_r": 0.4, "launch_sleeve": 0.2, "launch_dart": 0.55})
    colors = {n: "#16a34a" for n in SPRINGS}
    colors.update({"launch_backstop": "#c026d3", "launch_big_gear": "#2563eb", "launch_drive_gear": "#1e40af"})
    rack = rack_local(K)
    return dict(
        name="cock_fire", title="Cock and Fire", heading="Cocking and firing",
        desc="Motor forward: the big gear drags the carriage back to 411 deg, holds, then fires in three stages and lets go at about 433 deg.",
        lead="Motor forward pulls the carriage back against three springs, holds it, then lets it go. There is no "
             "trigger: the big gear simply runs out of teeth.",
        parts=parts, ghost=ghost, colors=colors,
        labels=[
            dict(t="Drive gear", sub="26 teeth, turned by the motor", a=dict(part="launch_drive_gear", off=[0, -10, -25]), d=[120, 150]),
            dict(t="Big gear", sub="2 layers; the rack layer has 27 of 40 teeth", a=dict(part="launch_big_gear", off=[25, -10, -25]), d=[230, 40]),
            dict(t="Rack", sub="row of teeth under the carriage", a=dict(part="launch_carriage", local=rack), d=[-210, 60]),
            dict(t="Carriage", sub="carries the dart", a=dict(part="launch_carriage", off=[60, 0, 40]), d=[-150, -140]),
            dict(t="Spring arms (yoke)", a=dict(part="launch_carriage_yoke"), d=[-210, -40]),
            dict(t="Springs", sub="three: one each side, one over the dart", a=dict(part="launch_spring_r_2"), d=[60, -170], c="green"),
            dict(t="Stops", sub="springy end buffers", a=dict(part="launch_stop_spring_r", off=[-40, 0, -20]), d=[230, -40]),
            dict(t="Rail", sub="fixed at 34 deg", a=dict(part="launch_rail_rear", off=[60, 0, 30]), d=[-150, 120]),
            dict(t="Dart", a=dict(part="launch_dart"), d=[150, -110]),
            dict(t="Backstop", sub="bearing 2", a=dict(part="launch_backstop"), d=[120, 190], c="purple"),
        ],
        tags=[dict(id="b2", a=dict(part="launch_backstop"), d=[215, 190]), dict(id="st", a=dict(part="launch_carriage"), d=[0, -60])],
        arrows=[dict(joint="launch_drive", r=40, along=-22, c=C_ARROW), dict(joint="launch_big_gear", r=60, along=-22, c=C_ARROW),
                dict(joint="launch_sleeve", r=22, along=-60, c="#64748b", modes=["bwd"]),
                dict(kind="slide", joint="launch_carriage", a=dict(part="launch_carriage_yoke"), len=70, off=[0, -70, 0], c=C_ARROW),
                dict(kind="slide", joint="launch_dart", a=dict(part="launch_dart"), len=90, off=[0, -60, 0], c=C_ARROW)],
        cam=dict(az=-80, el=10, fit=["launch_big_gear", "launch_carriage", "launch_stop_frame_r", "launch_rail_rear"], margin=0.64, shift=[30, 0, 30]),
        modes=dict(fwd=dict(label="Motor forward", segs=fwd), bwd=dict(label="Motor backward", segs=bwd)),
        info="""<h3>Why 411, 428.5 and 433 deg?</h3><p>Angles are counted in degrees of the big gear's drive from its rest.
The cock stops at 411 deg (READY), safely short of the release. The fire runs on to 428.5 deg, where the carriage is
at full draw on the last tooth's flat top, winds in the slack line there, and only then turns through the sleeve's
36 deg of play (which frees the reel drum) and the last 4 deg to the release at 432.7 deg. So the line is tight at
the shot and the free drum spins up smoothly with the dart. One whole shot, from rest to rest, is 553.8 deg (one turn
of the big gear).</p>""",
    )


def rack_local(K):
    """Carriage-local point on the rack's middle: the big gear / rack mesh point at half stroke."""
    asm = K.asm
    S = K.state(0.0, gd=K.gear(0.0), tr=K.stroke / 2)
    JW = asm.joint_world(S)
    big = JW["launch_big_gear"]
    piv = big[:3, 3]
    rail_w = np.array([-math.sin(math.radians(K.pitch)), 0.0, math.cos(math.radians(K.pitch))])
    p = np.append(piv + 50.0 * rail_w, 1.0)
    Wc = asm.world(S)["launch_carriage"]
    return [round(float(x), 2) for x in (np.linalg.inv(Wc) @ p)[:3]]


WINCH = ["winch_shaft", "winch_gear", "winch_collar", "winch_drum", "winch_dog_ring", "winch_line_pack", "winch_finger",
         "winch_bushing", "winch_frame"]


def page_reel_drive(K):
    cd, R = K.clutch_deg, K.ratio_drum
    fwd = [seg(5.0, 120, lambda u: K.state(360.0 * u, clutch=max(0.0, 1.0 - 360.0 * u / cd), drum=0.0), "Motor forward",
               "Every gear turns whenever the motor turns. Running forward, the screw on the drum shaft draws the collar out "
               "of the drum's teeth in the first 29 degrees; after that the collar spins with the shaft and the drum stands "
               "still (free).", 1)]
    bwd = [seg(5.0, 120, lambda u: K.state(-360.0 * u, clutch=min(1.0, 360.0 * u / cd),
                                           drum=5.0 - R * max(0.0, 360.0 * u - cd)), "Motor backward: reel in",
               "Running backward, the collar screws into the drum's teeth in the first 29 degrees, then the drum winds. "
               "Follow the turn: the 30-tooth gear on the coupler, the big 76-tooth idler, the 16-tooth drum gear on the "
               "drum shaft. The drum turns 1.875 times for each motor turn.", -1)]
    parts = ["frame_wiper_motor", "frame_wiper_shaft", "drum_coupler_hub", "drum_coupler", "drum_shaft", "winch_idler",
             "winch_idler_axle", "winch_bracket", "launch_rail_rear", "launch_rail_mid"] + WINCH
    ghost = {"frame_wiper_motor": 0.16, "winch_frame": 0.14, "winch_bracket": 0.14, "drum_shaft": 0.3,
             "launch_rail_rear": 0.07, "launch_rail_mid": 0.07, "winch_line_pack": 0.6}
    colors = {"drum_coupler": "#334155", "winch_idler": "#2563eb", "winch_gear": "#7c3aed", "winch_shaft": "#475569",
              "winch_collar": "#ea580c", "winch_drum": "#94a3b8", "winch_dog_ring": "#cbd5e1", "winch_line_pack": "#fdba74"}
    return dict(
        name="reel_drive", title="Reel Drive Gears", heading="The reel drive gear train",
        desc="Three spur gears carry the motor's turn back to the winch drum behind the rail.",
        lead="Three plain spur gears carry the motor's turn about 23 cm back to the winch drum. No corner to turn: the "
             "drum shaft is parallel to the motor shaft.",
        parts=parts, ghost=ghost, colors=colors,
        labels=[
            dict(t="Motor shaft", sub="points sideways", a=dict(part="frame_wiper_shaft"), d=[150, -150]),
            dict(t="1. Bus gear, 30 teeth", sub="on the coupler", a=dict(part="drum_coupler", off=[0, 4, 30]), d=[190, -60]),
            dict(t="2. Idler, 76 teeth", sub="passes the turn on", a=dict(part="winch_idler"), d=[110, 170]),
            dict(t="3. Drum gear, 16 teeth", a=dict(part="winch_gear"), d=[-230, 120]),
            dict(t="Drum shaft", sub="with the screw", a=dict(part="winch_shaft", off=[0, 30, 0]), d=[-200, -60]),
            dict(t="Collar", sub="the clutch", a=dict(part="winch_collar"), d=[-120, -170], c="red"),
            dict(t="Winch drum", sub="the line leaves its top", a=dict(part="winch_drum"), d=[-60, -210]),
        ],
        arrows=[dict(joint="drum_main", r=44, along=44, c=C_ARROW), dict(joint="winch_idler", r=70, along=42, c=C_ARROW),
                dict(joint="winch_shaft", r=24, along=-50, c=C_ARROW), dict(joint="winch_drum", r=36, along=95, c=C_ARROW)],
        cam=dict(az=-140, el=20, fit=["drum_coupler", "winch_idler", "winch_drum", "winch_frame"], margin=0.84),
        modes=dict(fwd=dict(label="Motor forward", segs=fwd), bwd=dict(label="Motor backward", segs=bwd)),
        info="""<h3>Why an idler?</h3><p>The drum must turn the same way as the motor, so that motor backward winds and
motor forward lets go. One gear pair reverses the turn; the idler in the middle reverses it again. It is big (76 teeth)
only to span the 24 cm from the motor shaft to the drum; its size does not change the ratio, which is 30 / 16 = 1.875
drum turns per motor turn.</p>""",
    )


def reel_line(K, ahead=230.0):
    def fn(S):
        spans, top = K.wn.line_head(K.P, S)
        pts = [list(map(float, q)) for q in spans[0][0]]
        out = np.asarray(top, float) + K.line_dir * ahead
        return pts + [list(map(float, out))]
    return fn


def page_reel(K):
    cd, R = K.clutch_deg, K.ratio_drum
    wind = 600.0

    def bwd_state(u):
        w = -wind * u
        return K.state(w, clutch=min(1.0, -w / cd), drum=5.0 - R * max(0.0, -w - cd), line_out_m=0.3 + 0.000 * u)
    fwd = [seg(2.5, 60, lambda u: K.state(60.0 * u, clutch=max(0.0, 1.0 - 60.0 * u / cd), drum=0.0, line_out_m=0.3),
               "Forward: the collar lets go",
               "The motor runs forward. The finger holds the collar, so the turning screw draws it out of the drum's "
               "teeth (OUT). This happens in the first 29 degrees of every forward run, before the launcher moves.", 1,
               {"cl": "FREE"}),
           seg(3.0, 60, lambda u: K.state(60.0 + 240.0 * u, clutch=0.0, drum=0.0, line_out_m=0.3), "The drum is free",
               "The collar spins with the shaft against the middle cheek; the drum does not turn. The drag pad on its rim "
               "holds it lightly, so the line stays tight. Press Shoot to see the line leave.", 1, {"cl": "FREE"})]
    bwd = [seg(2.0, 50, lambda u: bwd_state(u * 60.0 / wind), "Backward: the collar screws in",
               "The motor runs backward. The finger holds the collar, so the screw draws it into the drum's six teeth "
               "(LOCKED).", -1, {"cl": "LOCKED"}),
           seg(6.0, 160, lambda u: bwd_state((60.0 + (wind - 60.0) * u) / wind), "Winding the line on",
               "Now the drum turns with the shaft and winds the line into its groove. This is how the reel takes up "
               "slack, tows the rover and pulls the dart home. The line's pull only screws the collar in harder.", -1,
               {"cl": "LOCKED"})]

    def shoot_state(u):
        lo = 0.3 + 0.6 * u
        return K.state(300.0, clutch=0.0, drum=math.degrees((lo - 0.3) * 1000.0 / 27.0), line_out_m=lo)
    shoot = [seg(4.5, 150, shoot_state, "Shoot: the free drum spins up with the dart",
                 "The dart pulls the line straight off the top of the drum. The line was tight, so the drum starts "
                 "turning at once and spins up with the dart (about 3000 rpm, 8 N on the line at the start); the drag pad "
                 "slows it once the dart lands.", 0, {"cl": "FREE"})]
    parts = WINCH + ["winch_idler", "launch_rail_rear"]
    top = K.drum_top
    return dict(
        name="reel", title="Winch Drum", heading="The winch drum, cut open",
        desc="Cut open: the collar screws into the drum's teeth to wind, and out so the free drum lets the line go at the shot.",
        lead="The line leaves the top of the drum, straight toward the dart. Backward the drum winds; forward it is free.",
        parts=parts, ghost={"winch_frame": 0.14, "winch_idler": 0.05, "launch_rail_rear": 0.06},
        colors={"winch_drum": "#94a3b8", "winch_dog_ring": "#cbd5e1", "winch_line_pack": "#fdba74", "winch_collar": "#ea580c",
                "winch_shaft": "#475569", "winch_finger": "#f59e0b", "winch_gear": "#7c3aed", "winch_bushing": "#334155"},
        clip=dict(parts=["winch_drum", "winch_dog_ring", "winch_collar", "winch_frame", "winch_line_pack", "winch_bushing"],
                  normal=[0, 0, -1], point=[float(K.drum_c[0]), float(K.drum_c[1]), float(K.drum_c[2]) - 0.01]),
        line=dict(color="#f97316", r=0.9, px=2.4),
        labels=[
            dict(t="Drum", sub="12 m of line in a 10 mm groove", a=dict(part="winch_drum", off=[0, 4, -30]), d=[-170, 170]),
            dict(t="Line on the drum", a=dict(part="winch_line_pack", off=[0, 0, -22]), d=[-220, -150]),
            dict(t="Collar", sub="screws in or out", a=dict(part="winch_collar", off=[0, 0, -20]), d=[60, 200], c="red"),
            dict(t="Dog teeth", sub="6 on the drum, 6 on the collar", a=dict(part="winch_dog_ring", off=[0, -4, -19]), d=[150, -170]),
            dict(t="Screw", sub="2 starts, 36 mm lead", a=dict(part="winch_shaft", off=[0, -30, 0]), d=[200, 120]),
            dict(t="Finger and drag pad", a=dict(part="winch_finger"), d=[220, 20]),
            dict(t="Line leaves the top", sub="straight to the dart", a=dict(world=[float(x) for x in top]), d=[150, -60]),
        ],
        tags=[dict(id="cl", a=dict(part="winch_collar"), d=[60, 160])],
        arrows=[dict(joint="winch_drum", r=36, along=95, c=C_ARROW),
                dict(kind="fixed", w0=[float(x) for x in top + K.line_dir * 8.0], w1=[float(x) for x in top + K.line_dir * 60.0],
                     modes=["shoot"], c=C_ARROW)],
        cam=dict(az=-50, el=36, fit=["winch_drum", "winch_collar", "winch_frame"], margin=0.8),
        modes=dict(fwd=dict(label="Motor forward", segs=fwd), bwd=dict(label="Motor backward", segs=bwd),
                   shoot=dict(label="Shoot", segs=shoot, loop=False)),
        buttons=[dict(label="Shoot", mode="shoot")],
        line_fn=reel_line(K),
    )


def page_clutch(K):
    """The self-clutching drum close up (D52), from the CAD: the collar walking along the screw into and out of the
    drum's dog teeth, the drum winding and paying out, the line."""
    cd, R = K.clutch_deg, K.ratio_drum

    def wind(u, w0=0.0):
        w = w0 - 300.0 * u
        return K.state(w, clutch=min(1.0, (w0 - w) / cd), drum=5.0 - R * max(0.0, (w0 - w) - cd), line_out_m=1.0)

    def free(u):
        w = 120.0 * u
        return K.state(w, clutch=max(0.0, 1.0 - w / cd), drum=0.0, line_out_m=1.0)
    bwd = [seg(3.0, 70, lambda u: wind(u * cd / 300.0), "BACKWARD: the collar screws in",
               "The shaft turns backward. The finger rubs the collar, so the collar lags behind the shaft, and the "
               "two-start screw (45 degree flanks, 36 mm per turn) draws it 5.5 mm toward the drum: its six teeth slide "
               "into the six gaps of the drum's teeth (chamfered tips find the gaps).", -1, {"cl": "LOCKED"}),
           seg(5.0, 120, lambda u: wind(cd / 300.0 + (1.0 - cd / 300.0) * u), "The drum winds",
               "Collar and drum turn with the shaft: the drum winds line in. The line pulls back on the drum, which pushes "
               "the collar's teeth, and the screw turns that into a push INTO the drum: the harder the tow, the tighter "
               "the clutch.", -1, {"cl": "LOCKED"})]
    fwd = [seg(3.0, 70, lambda u: free(u * cd / 120.0), "FORWARD: the collar screws out",
               "The shaft turns forward. The collar lags again, so the screw draws it out of the drum's teeth until it "
               "rests on the middle cheek, 29 motor degrees later; the launch sleeve has not moved yet (36 deg of play).",
               1, {"cl": "FREE"}),
           seg(4.0, 90, lambda u: free(cd / 120.0 + (1.0 - cd / 120.0) * u), "The drum is free",
               "The collar spins with the shaft, 1 mm clear of the drum's teeth. The drum stands still, held only by the "
               "light drag pad on its rim, ready to spin up with the dart.", 1, {"cl": "FREE"})]

    def pay(u):
        lo = 1.0 + 0.5 * u
        return K.state(120.0, clutch=0.0, drum=math.degrees((lo - 1.0) * 1000.0 / 25.0), line_out_m=lo)
    shoot = [seg(4.0, 140, pay, "The shot: the free drum pays out",
                 "The dart pulls the tight line off the top of the drum. Drum and line weigh only about 24 g at the drum's "
                 "rim, so the line pulls about 8 N at the start of the 45 ms stroke and the drum reaches about 3000 rpm.",
                 0, {"cl": "FREE"})]
    parts = ["winch_shaft", "winch_gear", "winch_collar", "winch_drum", "winch_dog_ring", "winch_line_pack", "winch_finger",
             "winch_bushing", "winch_frame"]
    return dict(
        name="clutch_drum_cad", title="Self-Clutching Drum", heading="The self-clutching drum, from the CAD",
        desc="Close up, from the real CAD: the screw collar walks into the drum's teeth on BACKWARD and out on FORWARD.",
        lead="A collar on a coarse screw is the whole clutch: motor backward screws it into the drum's teeth (wind), "
             "motor forward screws it out (the drum is free for the shot). No solenoid, no switch.",
        parts=parts, ghost={"winch_frame": 0.12, "winch_bushing": 0.4},
        colors={"winch_shaft": "#475569", "winch_collar": "#ea580c", "winch_drum": "#94a3b8", "winch_dog_ring": "#60a5fa",
                "winch_line_pack": "#fdba74", "winch_finger": "#f59e0b", "winch_gear": "#7c3aed"},
        clip=dict(parts=["winch_collar", "winch_drum", "winch_dog_ring", "winch_line_pack", "winch_frame", "winch_bushing"],
                  normal=[0, 0, -1], point=[float(K.drum_c[0]), float(K.drum_c[1]), float(K.drum_c[2]) - 0.01]),
        line=dict(color="#f97316", r=0.9, px=2.4),
        labels=[
            dict(t="Screw on the drum shaft", sub="2 starts, 45 deg flanks", a=dict(part="winch_shaft", off=[0, -30, 0]), d=[-210, 150]),
            dict(t="Collar", sub="the clutch", a=dict(part="winch_collar", off=[0, 0, -20]), d=[-150, -170], c="red"),
            dict(t="Dog teeth", sub="6 + 6, 5 mm tall", a=dict(part="winch_dog_ring", off=[0, -4, -19]), d=[60, -200], c="blue"),
            dict(t="Drum", a=dict(part="winch_drum", off=[0, 4, -30]), d=[190, -120]),
            dict(t="Finger", sub="makes the collar lag", a=dict(part="winch_finger"), d=[-60, 200]),
            dict(t="Middle cheek", sub="the collar's stop", a=dict(part="winch_frame"), d=[-240, 20], m=1),
        ],
        tags=[dict(id="cl", a=dict(part="winch_collar"), d=[-150, -130])],
        arrows=[dict(joint="winch_shaft", r=16, along=-40, c=C_ARROW), dict(joint="winch_drum", r=36, along=95, c=C_ARROW),
                dict(kind="slide", joint="winch_collar_slide", a=dict(part="winch_collar"), len=20, off=[0, 0, 30], c=C_ARROW)],
        cam=dict(az=-30, el=42, fit=["winch_collar", "winch_dog_ring", "winch_drum"], margin=0.72),
        modes=dict(bwd=dict(label="Motor backward", segs=bwd), fwd=dict(label="Motor forward", segs=fwd),
                   shoot=dict(label="Shoot", segs=shoot, loop=False)),
        buttons=[dict(label="Shoot", mode="shoot")],
        line_fn=reel_line(K, 120.0),
        info="""<h3>Why it cannot let go under load</h3><p>The thread is right handed and the collar sits on the motor
side of the drum. When the motor winds, the line's pull tries to turn the drum back; the drum's teeth push the collar's
teeth, and on this screw that push drives the collar further INTO the drum. Only a forward turn of the motor, with
the line slack or held by the drag pad, screws it out. The collar travels 5.5 mm: 4.5 mm of tooth overlap and 1 mm of
clearance when out.</p>""",
    )


MECH_GROUPS = [
    ("power", "Motor, coupler, main shaft", "#64748b",
     ["frame_wiper_motor", "frame_wiper_shaft", "drum_coupler_hub", "drum_coupler", "drum_shear_pin", "drum_shaft",
      "drum_magnet_cap", "drum_index_lever", "drum_index_block", "drum_drive_ring"]),
    ("gears", "Launch gears and one-way bearings", "#2563eb",
     ["launch_sleeve", "launch_drive_gear", "launch_drive_washer", "launch_sprag", "launch_big_gear", "launch_backstop",
      "launch_gear_stub", "launch_gear_washer", "launch_gear_clip"]),
    ("launcher", "Carriage, springs, stops", "#ea580c",
     ["launch_carriage", "launch_carriage_yoke", "launch_yoke_peg_*", "launch_spring_*", "launch_anchor_pin_*",
      "launch_stop_*", "launch_muzzle_*", "launch_seat_*", "launch_sw_*"]),
    ("reeldrive", "Reel drive gears", "#16a34a", ["winch_idler*", "winch_gear"]),
    ("reel", "Self-clutching winch drum", "#7c3aed",
     ["winch_shaft", "winch_collar", "winch_drum", "winch_dog_ring", "winch_line_pack", "winch_finger", "winch_bushing",
      "winch_frame"]),
    ("elec", "Electronics box and Jetson", "#0891b2", ["frame_ebay*", "frame_pcb_*", "frame_perfboard", "frame_fuse_20a",
                                                       "base_jetson"]),
    ("frame", "Rail and frame (fixed)", "#c4cbd4",
     ["launch_rail_*", "launch_end_block", "launch_strut", "frame_*", "winch_bracket", "base_jetson_tray"]),
]


def mech_of(name):
    for key, _, _, pats in MECH_GROUPS:
        if any(fnmatchcase(name, p) for p in pats):
            return key
    return "frame"


def shade(hex_, k):
    """Alternate the lightness of a group colour so meshing parts of one group stay apart."""
    c = [int(hex_[i:i + 2], 16) for i in (1, 3, 5)]
    f = (0.0, 0.18, -0.16, 0.32, -0.26)[k % 5]
    if f >= 0:
        c = [round(x + (255 - x) * f) for x in c]
    else:
        c = [round(x * (1 + f)) for x in c]
    return "#%02x%02x%02x" % tuple(max(0, min(255, x)) for x in c)


def page_chain(K):
    P = K.P
    mission = TL.timeline(P, 0.05)
    tw = {p["name"]: p for p in TL.phases(P)}
    texts = dict(
        load=("Loaded (motor off)", "The dart sits on the carriage with its tail on the pusher; the line runs straight from the top of the winch drum to the dart's tail.", 0),
        unclutch=("Cock step: the drum lets go (motor forward)", "The first 29 degrees of every forward run screw the winch collar out of the drum's teeth; the launcher has not moved yet (the sleeve's play).", 1),
        cock=("Cock step (motor forward)", "The big gear drags the carriage back one step (about 1 cm); that much line goes slack between the drum and the carriage.", 1),
        clutch_in=("Take-up: the drum locks (motor backward)", "The collar screws back into the drum's teeth. The backstop keeps the launcher cocked.", -1),
        take_up=("Take-up (motor backward)", "The drum winds the slack back in. Twenty-four such steps make the whole cock.", -1),
        fire_arm=("Fire, stage 1 (motor forward)", "The collar screws out again before the launcher moves.", 1),
        fire_draw=("Fire, stage 1: to full draw", "The big gear draws the carriage to full draw and onto the last tooth's flat top, short of the release.", 1),
        fire_clutch=("Fire, stage 2 (motor backward)", "The collar screws in; the backstop holds full draw.", -1),
        fire_take_up=("Fire, stage 2: take-up", "The drum winds in the slack: the line is tight through the pusher hole.", -1),
        fire_unclutch=("Fire, stage 3 (motor forward)", "The sleeve's play: the collar screws out, the drum is free and the drag pad keeps the line tight.", 1),
        fire=("Fire!", "The last tooth leaves the rack, the springs throw the carriage, it hits the stops and the dart flies. The free drum spins up with it on the tight line.", 1),
        flight=("Flight (motor off)", "The dart flies about 6.8 m. The free drum pays out, braked lightly by the drag pad.", 0),
        anchor=("Anchor (motor off)", "The dart lands, plants its foot and screws its two drills into the ground.", 0),
        tow_clutch=("Tow: the drum locks (motor backward)", "The collar screws into the drum's teeth.", -1),
        tow=("Tow (motor backward)", "The drum winds in. The dart is anchored, so the line pulls the rover toward the dart. When the motor stops, the worm holds the line tight.", -1),
        release=("Release (motor off)", "The dart unscrews its drills and lets go.", 0),
        reel_in=("Reel in (motor backward)", "The drum winds the loose dart back toward the base.", -1),
        approach=("Reload (motor backward, slow)", "The line pulls the dart over the lip roller at the front of the carriage, onto the cradle and tail first into the carriage, until the seated switch clicks.", -1),
        re_unclutch=("Re-cock (motor forward)", "The next cock starts. The backstop kept the big gear at its rest through all the backward running.", 1),
        re_cock=("Re-cock (motor forward)", "Another cock step.", 1),
        re_clutch_in=("Re-cock take-up (motor backward)", "The collar screws in.", -1),
        re_take_up=("Re-cock take-up (motor backward)", "The drum winds the slack in.", -1),
    )
    mission_segs = []
    for name in [p["name"] for p in TL.phases(P)]:
        ttl, txt, d = texts.get(name, (name, tw[name]["text"], 0))
        mission_segs.append(dict(phase=name, title=ttl, text=txt, dir=d))
    gd_c, tr_c = K.gear(K.cock_stop), K.travel(K.gear(K.cock_stop))
    fwd = forward_run(K, clutch_from=1.0)
    bwd = [seg(5.0, 120, lambda u: K.state(K.cock_stop - 360.0 * u, gd=gd_c, tr=tr_c, clutch=min(1.0, 360.0 * u / K.clutch_deg),
                                           drum=5.0 - K.ratio_drum * max(0.0, 360.0 * u - K.clutch_deg)),
               "Backward: take-up and reel",
               "The launcher holds still: bearing 1 slips and the backstop holds the big gear, so the carriage stays "
               "cocked. The three reel gears spin, the collar screws into the drum's teeth and the drum winds the line.", -1)]
    parts = None            # every part
    colors, legend = {}, []
    for key, label, col, _ in MECH_GROUPS:
        legend.append(dict(key=key, label=label, color=col))
    return dict(
        name="chain", title="Whole Base Chain", heading="The whole base, all together",
        desc="Everything at once, coloured by mechanism, with the motor toggle and the full mission cycle as buttons.",
        lead="Everything together, coloured by mechanism. One motor: forward cocks and fires (and frees the drum), backward reels.",
        parts=parts, ghost={}, colors=colors, mech=True, legend=legend, ground=True,
        line=dict(color="#e11d48", r=0.6, px=1.6),
        labels=[
            dict(t="Wiper motor", a=dict(part="frame_wiper_motor", off=[0, 0, 40]), d=[160, -60]),
            dict(t="Coupler", sub="shear pin inside", a=dict(part="drum_coupler", off=[0, -10, 10]), d=[200, 40]),
            dict(t="Main shaft", a=dict(world=[0.0, 82.0, 0.0]), d=[190, 120], m=1),
            dict(t="Drive gear + bearing 1", a=dict(part="launch_drive_gear"), d=[150, -150]),
            dict(t="Big gear + backstop", a=dict(part="launch_big_gear", off=[-45, -10, -15]), d=[-220, -60]),
            dict(t="Carriage", a=dict(part="launch_carriage_yoke"), d=[-210, -110]),
            dict(t="Springs", a=dict(part="launch_spring_r_2"), d=[140, -120]),
            dict(t="Stops", a=dict(part="launch_stop_spring_r"), d=[170, -40], m=1),
            dict(t="Reel gears", sub="30, 76 and 16 teeth", a=dict(part="winch_idler"), d=[190, 110]),
            dict(t="Winch drum", sub="self-clutching", a=dict(part="winch_drum"), d=[-150, 60]),
            dict(t="Jetson", a=dict(part="base_jetson"), d=[160, 170], m=1),
            dict(t="Electronics box", a=dict(part="frame_ebay"), d=[200, 150], m=1),
            dict(t="Dart", a=dict(part="launch_dart"), d=[-120, -120], m=1),
        ],
        arrows=[dict(joint="drum_main", r=44, along=44, c=C_ARROW), dict(joint="launch_drive", r=40, along=-22, c=C_ARROW),
                dict(joint="launch_big_gear", r=60, along=-22, c=C_ARROW), dict(joint="winch_drum", r=36, along=95, c=C_ARROW),
                dict(joint="winch_idler", r=70, along=42, c=C_ARROW),
                dict(kind="slide", joint="launch_carriage", a=dict(part="launch_carriage_yoke"), len=70, off=[0, -70, 0], c=C_ARROW)],
        cam=dict(az=-150, el=28, fit=None, margin=0.64, shift=[0, 0, -10]),
        modes=dict(fwd=dict(label="Motor forward", segs=fwd), bwd=dict(label="Motor backward", segs=bwd),
                   mission=dict(label="Whole cycle", mission=mission_segs, states=mission)),
        buttons=[dict(label="Cock step", mode="m:cock"), dict(label="Take-up", mode="m:take_up"), dict(label="Fire", mode="m:fire+flight"),
                 dict(label="Tow", mode="m:tow"), dict(label="Reel in", mode="m:reel_in"), dict(label="Reload", mode="m:approach"),
                 dict(label="Whole cycle", mode="mission")],
        line_fn=lambda S: K.asm.line(S),
    )


PAGE_FUNCS = [page_motor, page_one_way, page_cock_fire, page_reel_drive, page_reel, page_clutch, page_chain]


# ================================================================================================ build
def build_page(K, page, mesh_cache):
    asm = K.asm
    names = [n for n in asm.parts if page["parts"] is None or n in page["parts"]]
    missing = [n for n in (page["parts"] or []) if n not in asm.parts]
    if missing:
        print(f"  {page['name']}: parts not in this assembly (left out): {', '.join(missing)}")
    states, modes, T = [], {}, []
    for key, m in page["modes"].items():
        a = len(states)
        steps = []
        if "segs" in m:
            t0 = 0.0
            for si, sg in enumerate(m["segs"]):
                start = len(states)
                for i in range(0 if si == 0 else 1, sg["n"] + 1):
                    u = i / sg["n"]
                    S = sg["fn"](u)
                    S["t"] = t0 + sg["dur"] * u
                    states.append(S)
                steps.append(dict(s=start - a, title=sg["title"], text=sg["text"], dir=sg["dir"], tags=sg["tags"]))
                t0 += sg["dur"]
            modes[key] = dict(range=[a, len(states) - 1], label=m["label"], loop=m.get("loop", True), steps=steps)
        else:                                             # the mission timeline (tools.timeline)
            ph = [p for p in TL.phases(K.P)]
            for S in m["states"]:
                states.append(dict(S))
            b = len(states) - 1
            tt = [S["t"] for S in m["states"]]
            idx = {}
            for p in ph:
                i0 = a + int(np.searchsorted(tt, p["t0"] - 1e-9))
                i1 = a + min(len(tt) - 1, int(np.searchsorted(tt, p["t1"] - 1e-9)))
                idx[p["name"]] = (i0, i1)
            stp = []
            for ms in m["mission"]:
                i0, i1 = idx[ms["phase"]]
                stp.append(dict(s=i0 - a, title=ms["title"], text=ms["text"], dir=ms["dir"], tags={}, phase=ms["phase"]))
            modes[key] = dict(range=[a, b], label=m["label"], loop=True, steps=stp)
            for ms in m["mission"]:
                i0, i1 = idx[ms["phase"]]
                modes["m:" + ms["phase"]] = dict(range=[i0, i1], label=ms["title"], loop=True,
                                                 steps=[dict(s=0, title=ms["title"], text=ms["text"], dir=ms["dir"], tags={})])
            if "fire" in idx and "flight" in idx:
                fire_ph = [n_ for n_ in ("fire_arm", "fire_draw", "fire_clutch", "fire_take_up", "fire_unclutch", "fire",
                                         "flight") if n_ in idx]
                f0, f1 = idx[fire_ph[0]][0], idx["flight"][1]
                st = []
                for n_ in fire_ph:                         # D52: the fire in three stages, then the flight
                    st += [dict(s=idx[n_][0] - f0, **{k: v for k, v in stp_i.items() if k not in ("s", "phase")})
                           for stp_i in stp if stp_i["phase"] == n_][:1]
                modes["m:fire+flight"] = dict(range=[f0, f1], label="Fire", loop=True, steps=st)
    tracks, assign, worlds = encode_tracks(asm, states)
    # mode-relative times are in S["t"]; the mission keeps its own clock
    tracks["t"] = [round(float(S["t"]), 4) for S in states]
    if page.get("line_fn"):
        cnt, pts = [], []
        for S in states:
            L = np.asarray(page["line_fn"](S) or [], float).reshape(-1, 3)[:65535]
            cnt.append(len(L))
            pts.append(L)
        tracks["line"] = dict(cnt=base64.b64encode(np.asarray(cnt, np.uint16).tobytes()).decode(),
                              p=base64.b64encode(np.concatenate(pts).astype(np.float32).tobytes()).decode())
    else:
        tracks.pop("line", None)
    meshes, parts = {}, []
    for n in names:
        if n not in mesh_cache:
            from cad.lib import prim
            v, f = prim.mesh_of(asm.parts[n].solid)
            mesh_cache[n] = encode_mesh(v, f)
        meshes[n] = mesh_cache[n]
        p = asm.parts[n]
        g, place = assign[n]
        parts.append(dict(name=n, color=p.color, material=p.material, notes=p.notes, subsystem=p.subsystem, joint=p.joint,
                          bought_ref=p.bought_ref, printed=bool(p.printed), qty=p.qty, mass_g=None, step=p.step,
                          group=g, place=np.round(np.asarray(place, float), 9).reshape(-1).tolist()))
    sub_assign = {n: assign[n] for n in names}
    box = track_box(meshes, sub_assign, worlds)
    data = dict(title=page["heading"], subsystems=list(asm.modules), parts=parts, meshes=meshes, tracks=tracks,
                ground_z=_ground_below(ground_z(asm.P), box), box_track=box)
    colors = dict(page.get("colors") or {})
    mech = {}
    if page.get("mech"):
        count = {}
        for n in names:
            key = mech_of(n)
            mech[n] = key
            col = next(c for k, _, c, _ in MECH_GROUPS if k == key)
            if n == "launch_dart":
                colors[n] = "#f8fafc"
                continue
            if n in ("winch_line_pack",):
                colors[n] = "#fde68a"
                continue
            colors[n] = shade(col, count.get(key, 0))
            count[key] = count.get(key, 0) + 1
    expl = dict(name=page["name"], heading=page["heading"], modes=modes, start="fwd",
                labels=page.get("labels", []), tags=page.get("tags", []), arrows=page.get("arrows", []),
                ghost=page.get("ghost", {}), glow=page.get("glow", []), colors=colors, cam=page.get("cam"), clip=page.get("clip"),
                ground=bool(page.get("ground")), line=page.get("line"), buttons=page.get("buttons", []),
                legend=page.get("legend", []), mech=mech)
    return data, expl


def page_html(page, data, expl, scripts):
    t = PAGE_TEMPLATE
    rep = {
        "__TITLE__": html.escape(page["title"]),
        "__HEADING__": html.escape(page["heading"]),
        "__LEAD__": html.escape(page["lead"]),
        "__INFO__": page.get("info", ""),
        "__DESC__": html.escape(page["desc"]),
    }
    for k, v in rep.items():
        t = t.replace(k, v)
    libs = "".join(_script(s) for s in scripts[:2])
    libs += _script("window.CAD_DATA=" + json.dumps(data, separators=(",", ":")) + ";\nwindow.EXPL=" +
                    json.dumps(expl, separators=(",", ":")) + ";")
    libs += "".join(_script(s) for s in scripts[2:])
    return t.replace("<!--LIBS-->", libs)


def _script(c):
    return "<script>\n%s\n</script>\n" % c.replace("</script", "<\\/script")


def viewer_core_patched():
    """tools/web/viewer_core.js with the tether radius and colour read from window.LINE_STYLE and a lighter hatch on
    cut faces (the reel cutaway). Only string replacements: the file itself is unchanged."""
    s = open(os.path.join(WEB, "viewer_core.js")).read()
    reps = [
        ("const rad = Math.max(0.5, 1.3 * pxk * lmid.distanceTo(cam.position));",
         "const LS = window.LINE_STYLE || {}; const rad = Math.max(LS.r || 0.5, (LS.px || 1.3) * pxk * lmid.distanceTo(cam.position));"),
        ("color: new THREE.Color('#ff9a1f').convertSRGBToLinear(), roughness: 0.5, metalness: 0,\n        emissive: new THREE.Color('#ff9a1f')",
         "color: new THREE.Color((window.LINE_STYLE || {}).color || '#ff9a1f').convertSRGBToLinear(), roughness: 0.5, metalness: 0,\n        emissive: new THREE.Color((window.LINE_STYLE || {}).color || '#ff9a1f')"),
        ("gl_FragColor.rgb = mix(gl_FragColor.rgb * 0.62, vec3(0.08), hz < 1.6 ? 0.55 : 0.0);",
         "gl_FragColor.rgb = mix(gl_FragColor.rgb * 0.85, vec3(0.08), hz < 1.3 ? 0.25 : 0.0);"),
    ]
    for a, b in reps:
        if a in s:
            s = s.replace(a, b)
        else:
            print("  note: viewer_core.js changed; patch skipped:", a[:60])
    return s


def write_index(out, pages, extras):
    cards = "".join(
        f'<a class="card" href="{p["name"]}.html"><span class="num">{i + 1}</span><span class="ct">{html.escape(p["heading"])}</span>'
        f'<span class="cd">{html.escape(p["desc"])}</span></a>' for i, p in enumerate(pages))
    pics = "".join(f'<figure><a href="img/{f}"><img src="img/{f}" alt="{html.escape(c)}" loading="lazy"></a><figcaption>{html.escape(c)}</figcaption></figure>'
                   for f, c in extras if os.path.exists(os.path.join(out, "img", f)))
    t = INDEX_TEMPLATE.replace("__CARDS__", cards).replace("__PICS__", pics and ('<h2>Still pictures</h2><div class="pics">' + pics + "</div>"))
    with open(os.path.join(out, "index.html"), "w") as fh:
        fh.write(t)


EXTRA_PICS = [("01_overview.png", "The whole base, main parts named"),
              ("01_xray.png", "See-through view: the drive line from the motor to the launcher and the reel"),
              ("02_motor_coupler.png", "Motor, coupler, turn counter and main shaft"),
              ("02_shear_pin.png", "Cut through the coupler: the shear pin joins the hub to the coupler")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("out", nargs="?", default=DEFAULT_OUT)
    ap.add_argument("--only", default="", help="comma separated page names (motor, one_way_bearings, cock_fire, reel_drive, reel, clutch_drum_cad, chain, parts)")
    ap.add_argument("--cache", default="", help="directory for the built page data (JSON), for --reuse")
    ap.add_argument("--reuse", action="store_true", help="rewrite the pages from --cache only (template and app changes; no CAD)")
    ap.add_argument("--dart", default=os.path.join(os.path.dirname(BASE), "kedge", "out35"),
                    help="KEDGE output folder for the parts gallery's DART tab (parts.json, mass_props.json, <part>.npz)")
    a = ap.parse_args(argv)
    t0 = time.time()
    three = open(os.path.join(WEB, "vendor", "three.min.js")).read()
    orbit = open(os.path.join(WEB, "vendor", "OrbitControls.js")).read()
    scripts = [three, orbit, viewer_core_patched(), APP_JS]
    only = {s for s in a.only.split(",") if s}
    os.makedirs(a.out, exist_ok=True)
    if a.reuse:
        metas = json.load(open(os.path.join(a.cache, "pages.json")))
        for meta in metas:
            if only and meta["name"] not in only:
                continue
            c = json.load(open(os.path.join(a.cache, meta["name"] + ".json")))
            with open(os.path.join(a.out, meta["name"] + ".html"), "w") as fh:
                fh.write(page_html(meta, c["data"], c["expl"], scripts))
            print("  rewrote", meta["name"] + ".html")
        pc = os.path.join(a.cache, "parts_gallery.json")
        if (not only or "parts" in only) and os.path.exists(pc):
            write_parts(a.out, json.load(open(pc)), [three, orbit])
            print("  rewrote parts.html")
        write_index(a.out, metas, EXTRA_PICS)
        return 0
    P = load_params()
    if getattr(P, "BUILD", "") != "D51":
        print("warning: params BUILD is not D51 (set GRAPPSTAR_BUILD=D51)")
    asm = Assembly.load(P)
    print(f"assembly: {len(asm.parts)} parts, {len(asm.joints)} joints ({time.time() - t0:.0f} s)")
    K = Kin(P, asm)
    print(f"kinematics: lag {K.lag:.2f} deg, release at {K.release} deg (gear {K.th_rel}), travel at the cock stop "
          f"{K.travel(K.gear(K.cock_stop)):.1f} of {K.stroke:.1f} mm")
    pages, cache = [], {}
    asm.line(K.state(0.0))                     # warm the launch line caches
    for fn in PAGE_FUNCS:
        page = fn(K)
        pages.append(page)
        if only and page["name"] not in only:
            continue
        ts = time.time()
        data, expl = build_page(K, page, cache)
        dst = os.path.join(a.out, page["name"] + ".html")
        with open(dst, "w") as fh:
            fh.write(page_html(page, data, expl, scripts))
        if a.cache:
            os.makedirs(a.cache, exist_ok=True)
            with open(os.path.join(a.cache, page["name"] + ".json"), "w") as fh:
                json.dump(dict(data=data, expl=expl), fh, separators=(",", ":"))
        print(f"  {page['name']}.html {os.path.getsize(dst) / 1e6:.2f} MB, {len(data['parts'])} parts, "
              f"{data['tracks']['n']} states ({time.time() - ts:.0f} s)")
    if not only or "parts" in only:
        ts = time.time()
        pdata = dict(base=parts_base(K))
        if os.path.exists(os.path.join(a.dart, "parts.json")):
            pdata["dart"] = parts_dart(a.dart)
        else:
            print(f"  parts: no dart outputs at {a.dart}: DART tab left out")
        dst = write_parts(a.out, pdata, [three, orbit])
        print(f"  parts.html {os.path.getsize(dst) / 1e6:.2f} MB, {len(pdata['base']['items'])} base items"
              f"{', %d dart items' % len(pdata['dart']['items']) if 'dart' in pdata else ''} ({time.time() - ts:.0f} s)")
        if a.cache:
            os.makedirs(a.cache, exist_ok=True)
            with open(os.path.join(a.cache, "parts_gallery.json"), "w") as fh:
                json.dump(pdata, fh, separators=(",", ":"))
    write_index(a.out, pages, EXTRA_PICS)
    if a.cache:
        keys = ("name", "title", "heading", "lead", "desc", "info")
        with open(os.path.join(a.cache, "pages.json"), "w") as fh:
            json.dump([{k: p.get(k, "") for k in keys} for p in pages], fh)
    print(f"index.html; done in {time.time() - t0:.0f} s")
    return 0


# ================================================================================================ page templates
PAGE_CSS = r"""
:root{--bg:#f5f6f8;--panel:#ffffff;--ink:#141a22;--muted:#556170;--line:#d8dde4;--scene:#eef1f4;--accent:#c2410c;
--fwd:#15803d;--bwd:#1d4ed8;--off:#6b7280;--lab-bg:rgba(255,255,255,.94);--lab-ink:#111827;--lab-line:#334155;
--lock:#15803d;--free:#6b7280;--out:#c2410c;--btn:#eef1f5;--btn-ink:#1f2937;--sk:#334155;--focus:#2563eb}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#0f1318;--panel:#171c23;--ink:#e6eaef;
--muted:#9aa5b2;--line:#2b323c;--scene:#1a1f26;--accent:#fb923c;--fwd:#22c55e;--bwd:#60a5fa;--off:#9ca3af;
--lab-bg:rgba(20,25,32,.92);--lab-ink:#f1f5f9;--lab-line:#cbd5e1;--lock:#22c55e;--free:#9ca3af;--out:#fb923c;
--btn:#232a33;--btn-ink:#e5e7eb;--sk:#cbd5e1;--focus:#60a5fa}}
:root[data-theme="dark"]{--bg:#0f1318;--panel:#171c23;--ink:#e6eaef;--muted:#9aa5b2;--line:#2b323c;--scene:#1a1f26;
--accent:#fb923c;--fwd:#22c55e;--bwd:#60a5fa;--off:#9ca3af;--lab-bg:rgba(20,25,32,.92);--lab-ink:#f1f5f9;
--lab-line:#cbd5e1;--lock:#22c55e;--free:#9ca3af;--out:#fb923c;--btn:#232a33;--btn-ink:#e5e7eb;--sk:#cbd5e1;--focus:#60a5fa}
*{box-sizing:border-box}
html,body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,Inter,sans-serif}
a{color:var(--focus)}
.wrap{max-width:1280px;margin:0 auto;padding:14px 24px 40px}
header.top{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 16px;margin-bottom:10px}
header.top h1{font-size:24px;margin:0;line-height:1.25}
header.top .back{font-size:14px;text-decoration:none}
header.top p{margin:0;color:var(--muted);flex-basis:100%}
.stage{position:relative;height:min(64vh,680px);min-height:380px;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--scene)}
#view{position:absolute;inset:0}
#ov{position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;overflow:visible}
#labs{position:absolute;inset:0;pointer-events:none;overflow:hidden}
.lab{position:absolute;left:0;top:0;background:var(--lab-bg);color:var(--lab-ink);border:1.5px solid var(--lab-line);border-radius:7px;
padding:3px 9px 4px;font-size:15px;font-weight:650;line-height:1.2;white-space:nowrap;will-change:transform}
.lab small{display:block;font-size:12.5px;font-weight:450;opacity:.85}
.lab.red{border-color:#e11d48}.lab.blue{border-color:#2563eb}.lab.green{border-color:#16a34a}.lab.purple{border-color:#a21caf}
.tag{position:absolute;left:0;top:0;font-size:13px;font-weight:800;letter-spacing:.06em;color:#fff;padding:3px 9px;border-radius:999px;white-space:nowrap}
.tag.lock{background:var(--lock)}.tag.free{background:var(--free)}.tag.out{background:var(--out)}.tag.info{background:#7c3aed}
.chip{position:absolute;left:12px;top:12px;padding:6px 12px;border-radius:999px;font-weight:800;font-size:14px;letter-spacing:.04em;color:#fff;background:var(--off)}
.chip.f{background:var(--fwd)}.chip.b{background:var(--bwd)}
.hint{position:absolute;right:12px;bottom:10px;font-size:12.5px;color:var(--muted);background:var(--lab-bg);padding:2px 8px;border-radius:6px}
.panel{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:16px;margin-top:14px}
.box{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.dir{display:grid;grid-template-columns:1fr 1fr;gap:10px}
button{font:inherit;cursor:pointer;border-radius:9px;border:1.5px solid var(--line);background:var(--btn);color:var(--btn-ink);padding:8px 12px}
button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
.dir button{font-weight:800;letter-spacing:.03em;padding:12px 10px}
.dir button.on.f{background:var(--fwd);border-color:var(--fwd);color:#fff}
.dir button.on.b{background:var(--bwd);border-color:var(--bwd);color:#fff}
.row{display:flex;align-items:center;gap:10px;margin-top:12px;flex-wrap:wrap}
.row input[type=range]{flex:1;min-width:140px;accent-color:var(--accent)}
select{font:inherit;border-radius:8px;border:1.5px solid var(--line);background:var(--btn);color:var(--btn-ink);padding:6px 8px}
.extra button{font-weight:650}
.extra button.on{background:var(--accent);border-color:var(--accent);color:#fff}
.opts{font-size:14px;color:var(--muted)}
.what h2{font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin:0 0 4px}
.what h3{font-size:19px;margin:0 0 6px}
.what p{margin:0}
.legend{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.legend button{display:flex;align-items:center;gap:8px;font-size:14px;padding:6px 10px}
.legend button.on{border-color:var(--ink)}
.sw{width:14px;height:14px;border-radius:4px;display:inline-block;border:1px solid rgba(0,0,0,.2)}
.info{margin-top:14px}
.info h3{margin:0 0 6px;font-size:17px}
.info svg{width:100%;max-width:420px;height:auto;display:block;margin:6px 0}
.info svg text{font-size:12px;fill:var(--ink)}
.info svg .sk{fill:none;stroke:var(--sk);stroke-width:2}
.info svg .tt line,.info svg line.tt{stroke:var(--sk);stroke-width:2}
.info svg .ro{fill:var(--accent);opacity:.85}
.info svg .ar,.info svg .ar2{fill:none;stroke:var(--accent);stroke-width:3;marker-end:url(#none)}
.info svg .ar2{stroke:var(--muted)}
footer{margin-top:22px;font-size:13px;color:var(--muted)}
@media (max-width:820px){.wrap{padding:12px 16px 32px}.panel{grid-template-columns:1fr}.stage{height:58vh;min-height:330px}
header.top h1{font-size:20px}.lab{font-size:12.5px;padding:2px 6px 3px}.lab small{font-size:11px}.hint{display:none}
.tag{font-size:11px}.chip{font-size:12px}}
"""

PAGE_TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<meta name="description" content="__DESC__">
<style>""" + PAGE_CSS + r"""</style></head>
<body><div class="wrap">
<header class="top"><h1>__HEADING__</h1><a class="back" href="index.html">All mechanisms</a><p>__LEAD__</p></header>
<section class="stage" aria-label="3D view">
<div id="view"></div><svg id="ov" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"></svg><div id="labs"></div>
<div class="chip" id="chip">MOTOR</div><div class="hint">Drag to turn, scroll or pinch to zoom</div>
</section>
<div class="panel">
<section class="box controls">
<div class="dir"><button id="dirF" class="f" aria-pressed="false">MOTOR FORWARD</button><button id="dirB" class="b" aria-pressed="false">MOTOR BACKWARD</button></div>
<div class="row"><button id="play">Pause</button><input id="slider" type="range" min="0" max="1000" value="0" aria-label="Position in the motion">
<select id="speed" aria-label="Speed"><option value="0.25">0.25x</option><option value="0.5">0.5x</option><option value="1" selected>1x</option><option value="2">2x</option></select></div>
<div class="row extra" id="extra"></div>
<div class="legend" id="legend"></div>
<div class="row opts"><label><input type="checkbox" id="showLabels" checked> Labels</label><label><input type="checkbox" id="showArrows" checked> Arrows</label><button id="resetView">Reset view</button></div>
</section>
<section class="box what" aria-live="polite"><h2>What's happening</h2><h3 id="stepTitle"></h3><p id="stepText"></p>
<div class="info">__INFO__</div></section>
</div>
<footer>GrappStar D51 base. Shapes and motions come from the D51 CAD and its kinematics; colours are chosen for clarity.</footer>
</div>
<!--LIBS-->
</body></html>
"""

INDEX_TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>How the Base Works</title>
<style>
:root{--bg:#f5f6f8;--panel:#ffffff;--ink:#141a22;--muted:#556170;--line:#d8dde4;--accent:#c2410c;--focus:#2563eb}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#0f1318;--panel:#171c23;--ink:#e6eaef;--muted:#9aa5b2;--line:#2b323c;--accent:#fb923c;--focus:#60a5fa}}
:root[data-theme="dark"]{--bg:#0f1318;--panel:#171c23;--ink:#e6eaef;--muted:#9aa5b2;--line:#2b323c;--accent:#fb923c;--focus:#60a5fa}
*{box-sizing:border-box}
html,body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,Inter,sans-serif}
.wrap{max-width:1100px;margin:0 auto;padding:28px 24px 48px}
h1{font-size:30px;margin:0 0 6px;line-height:1.2}
.lead{color:var(--muted);margin:0 0 22px;max-width:760px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}
.card{display:grid;grid-template-columns:auto 1fr;align-content:start;gap:2px 12px;text-decoration:none;color:inherit;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px}
.card:hover,.card:focus-visible{border-color:var(--accent);outline:none}
.num{grid-row:span 2;width:34px;height:34px;border-radius:50%;background:var(--accent);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:800}
.ct{font-weight:750;font-size:18px}
.card.gallery{margin-top:14px;border-color:var(--accent)}
.cd{color:var(--muted);font-size:15px}
.how{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:0 0 22px}
.how p{margin:0 0 6px}.how p:last-child{margin:0}
h2{font-size:20px;margin:30px 0 10px}
.pics{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}
figure{margin:0;background:var(--panel);border:1px solid var(--line);border-radius:12px;overflow:hidden}
figure img{width:100%;height:auto;display:block;background:#f3f4f6}
figcaption{padding:8px 12px;font-size:14px;color:var(--muted)}
.next{border-left:5px solid var(--accent);background:var(--panel);border-radius:8px;padding:12px 16px;margin-top:26px}
.next h2{margin:0 0 6px;font-size:18px}.next ul{margin:0;padding-left:20px}
@media (max-width:640px){.wrap{padding:20px 16px 36px}h1{font-size:24px}.cards,.pics{grid-template-columns:1fr}}
</style></head>
<body><div class="wrap">
<h1>How the GrappStar base works</h1>
<p class="lead">Seven small interactive models of the D51 base station. Each one shows a single mechanism on its own,
with labels on every part, arrows for the way each part moves, and a switch for the motor direction. Open them in
order; the last one puts everything together. The parts gallery then shows every single part on its own.</p>
<div class="how"><p><b>The big idea:</b> there is one motor. Run it <b>forward</b> and it cocks and fires the launcher.
Run it <b>backward</b> and it winds the reel. Nothing shifts: two one-way bearings make the direction choose the job.</p>
<p><b>Using a model:</b> drag to turn it, scroll or pinch to zoom, press MOTOR FORWARD or MOTOR BACKWARD, and read the
"What's happening" box as it plays.</p></div>
<div class="cards">__CARDS__</div>
<a class="card gallery" href="parts.html"><span class="num">P</span><span class="ct">Parts gallery</span>
<span class="cd">Every single part of the base and the dart on its own: turn it, see where it sits, what it does, its size, material and what it touches.</span></a>
__PICS__
<div class="next"><h2>Now in these models</h2><ul>
<li>Three springs (the third runs over the dart), about 6.4 m of range.</li>
<li>The compact base: smaller reel for 12 m of line, guarded reel gears, electronics box under the rail.</li>
<li>Cocking in 16 small steps, winding the slack back on after each one.</li>
</ul><h2>Proposed, waiting for a decision</h2><ul>
<li>Replace the bevel pair with one printable face gear, so the reel drive has 4 gears instead of 7.</li>
</ul></div>
</div></body></html>
"""

APP_JS = r"""
CADV.boot(function () {
  'use strict';
  const D = window.CAD_DATA, X = window.EXPL, $ = s => document.querySelector(s);
  const root = document.documentElement, T3 = THREE, V3 = T3.Vector3;
  const cssv = n => getComputedStyle(root).getPropertyValue(n).trim();
  const isDark = () => { const a = root.dataset.theme; return a ? a === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches; };
  if (X.line) window.LINE_STYLE = X.line;
  const stage = $('#view');
  const V = CADV.build(stage, D, { hd: true, bg: cssv('--scene') || '#eef1f4', dark: isDark() });
  window.V = V;
  const CAM = V.ctl.object, P = {}, JN = {};
  V.list.forEach(r => { P[r.p.name] = r; });
  V.joints.forEach(j => { JN[j.name] = j; });
  // ---------------------------------------------------------------- colours, ghosts, cut
  function setCol(r, hex) {
    r.mat.color.set(hex).convertSRGBToLinear();
    const c = new T3.Color(hex).convertSRGBToLinear(), h = c.getHSL({}); if (h.l < 0.22) c.setHSL(h.h, h.s, 0.22);
    r.capMat.color.copy(c);
  }
  function setOp(r, op) {
    const g = op < 0.999;
    for (const m of [r.mat, r.capMat]) { m.transparent = g; m.opacity = op; m.needsUpdate = true; }
    r.mat.depthWrite = !g; r.mesh.castShadow = !g;
  }
  for (const [n, c] of Object.entries(X.colors || {})) if (P[n]) setCol(P[n], c);
  const ghostBase = {};
  V.list.forEach(r => { ghostBase[r.p.name] = 1; });
  for (const [n, op] of Object.entries(X.ghost || {})) if (P[n]) { ghostBase[n] = op; setOp(P[n], op); }
  for (const n of (X.glow || [])) if (P[n]) { P[n].mat.emissive.copy(P[n].mat.color); P[n].mat.emissiveIntensity = 0.55; P[n].mat.depthTest = false; P[n].mesh.renderOrder = 5; }
  if (X.clip) {
    const nrm = new V3(...X.clip.normal).normalize(), pl = new T3.Plane(nrm, -nrm.dot(new V3(...X.clip.point)));
    for (const n of X.clip.parts) {
      const r = P[n]; if (!r) continue;
      r.mat.clippingPlanes = [pl]; r.capMat.clippingPlanes = [pl]; r.mat.clipShadows = true;
      r.mat.needsUpdate = true; r.capMat.needsUpdate = true; r.cap.visible = true;
    }
  }
  V.setGround(!!X.ground);
  if (V.showLine) V.showLine(!!X.line);
  // ---------------------------------------------------------------- camera
  function homeView() {
    const c = X.cam || {};
    const box = c.fit ? V.bbox(c.fit.filter(n => P[n])) : V.bbox();
    V.view(c.az == null ? -55 : c.az, c.el == null ? 25 : c.el, c.margin || 0.85, box);
    if (c.shift) { const g = V.camGet(); V.cam([g.t[0] + c.shift[0], g.t[1] + c.shift[1], g.t[2] + c.shift[2]]); }
    dirty = true;
  }
  // ---------------------------------------------------------------- modes and time
  const TT = D.tracks.t;
  let mode = X.start || 'fwd', tm = 0, playing = true, speed = 1, hold = 0, dirty = true, showLab = true, showArr = true;
  const M = () => X.modes[mode];
  const t0Of = m => TT[m.range[0]];
  const spanOf = m => TT[m.range[1]] - TT[m.range[0]];
  function sOf(m, t) {
    const a = m.range[0], b = m.range[1], tt = TT[a] + t;
    if (tt <= TT[a]) return a; if (tt >= TT[b]) return b;
    let lo = a, hi = b; while (hi - lo > 1) { const k = (lo + hi) >> 1; if (TT[k] <= tt) lo = k; else hi = k; }
    return lo + (tt - TT[lo]) / Math.max(1e-9, TT[hi] - TT[lo]);
  }
  function jv(j, s) {
    const a = j.vals; if (!a) return j.c;
    const n = a.length; if (n === 1) return a[0];
    s = Math.max(0, Math.min(n - 1, s)); const i = Math.min(n - 2, Math.floor(s)), f = s - i;
    return a[i] + (a[i + 1] - a[i]) * f;
  }
  function rateOf(j, s, m) {
    const s0 = Math.max(m.range[0], s - 0.6), s1 = Math.min(m.range[1], s + 0.6);
    return s1 - s0 < 1e-6 ? 0 : (jv(j, s1) - jv(j, s0)) / (s1 - s0);
  }
  function stepAt(m, s) {
    const rel = s - m.range[0] + 1e-6; let st = m.steps[0];
    for (const x of m.steps) if (x.s <= rel) st = x; return st;
  }
  // ---------------------------------------------------------------- overlay
  const svg = $('#ov'), labs = $('#labs'), NS = 'http://www.w3.org/2000/svg';
  const SW = () => stage.clientWidth, SH = () => stage.clientHeight;
  const kOff = () => Math.max(0.42, Math.min(1, SW() / 1150));
  function proj(p) {
    const v = (p.isVector3 ? p.clone() : new V3(p[0], p[1], p[2])).project(CAM);
    return [(v.x + 1) / 2 * SW(), (1 - v.y) / 2 * SH(), v.z];
  }
  function anchorW(a) {
    if (!a) return null;
    if (a.world) return new V3(...a.world);
    let w;
    if (a.part) { const r = P[a.part]; if (!r || !r.mesh.visible) return null;
      w = a.local ? new V3(...a.local).applyMatrix4(r.mesh.matrix) : V.bbox([a.part]).getCenter(new V3()); }
    else if (a.parts) w = V.bbox(a.parts.filter(n => P[n])).getCenter(new V3());
    if (w && a.off) w.add(new V3(...a.off));
    return w;
  }
  const labEls = (X.labels || []).map(L => {
    const d = document.createElement('div'); d.className = 'lab' + (L.c ? ' ' + L.c : '');
    d.innerHTML = L.t + (L.sub ? '<small>' + L.sub + '</small>' : ''); labs.appendChild(d); return d;
  });
  const tagEls = (X.tags || []).map(() => { const d = document.createElement('div'); d.className = 'tag'; d.style.display = 'none'; labs.appendChild(d); return d; });
  function el(tag, at) { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); svg.appendChild(e); return e; }
  function pathD(pts) { return pts.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(''); }
  function arrowPath(pts, col, w) {
    if (pts.length < 2) return;
    el('path', { d: pathD(pts), fill: 'none', stroke: '#ffffff', 'stroke-width': w + 4, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', opacity: 0.85 });
    el('path', { d: pathD(pts), fill: 'none', stroke: col, 'stroke-width': w, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' });
    const a = pts[pts.length - 1]; let b = pts[pts.length - 2];
    for (let i = pts.length - 2; i >= 0; i--) { b = pts[i]; if (Math.hypot(a[0] - b[0], a[1] - b[1]) > 6) break; }
    const dx = a[0] - b[0], dy = a[1] - b[1], L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, hs = 7 + w * 1.6;
    const p1 = [a[0] - ux * hs + uy * hs * 0.62, a[1] - uy * hs - ux * hs * 0.62], p2 = [a[0] - ux * hs - uy * hs * 0.62, a[1] - uy * hs + ux * hs * 0.62];
    const tip = [a[0] + ux * 3, a[1] + uy * 3];
    el('path', { d: 'M' + tip.join(',') + 'L' + p1.join(',') + 'L' + p2.join(',') + 'Z', fill: col, stroke: '#ffffff', 'stroke-width': 1.5 });
  }
  function overlay(s) {
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    CAM.updateMatrixWorld();
    const m = M(), st = stepAt(m, s), k = kOff(), W = SW(), H = SH();
    // arrows
    if (showArr) for (const A of (X.arrows || [])) {
      if (A.modes && A.modes.indexOf(mode) < 0) continue;
      const col = A.c || '#e11d48', wdt = A.w || 5;
      if (A.kind === 'fixed') { arrowPath([proj(A.w0), proj(A.w1)], col, wdt); continue; }
      const j = JN[A.joint]; if (!j) continue;
      const rt = rateOf(j, s, m);
      if (Math.abs(rt) < (A.kind === 'slide' ? 0.05 : 0.02)) continue;
      const ax = j.axis.clone().transformDirection(j.world);
      if (A.kind === 'slide') {
        const c = anchorW(A.a); if (!c) continue;
        if (A.off) c.add(new V3(...A.off));
        const d = ax.multiplyScalar(Math.sign(rt) * (A.len || 60));
        const p0 = proj(c), p1 = proj(c.clone().add(d)); if (p0[2] > 1 || p1[2] > 1) continue;
        arrowPath([p0, p1], col, wdt); continue;
      }
      const piv = new V3().setFromMatrixPosition(j.world).addScaledVector(ax, A.along || 0);
      let u = new V3(0, 1, 0).applyQuaternion(CAM.quaternion); u.addScaledVector(ax, -u.dot(ax));
      if (u.lengthSq() < 1e-3) { u = new V3(1, 0, 0).applyQuaternion(CAM.quaternion); u.addScaledVector(ax, -u.dot(ax)); }
      u.normalize(); const v = new V3().crossVectors(ax, u);
      const sw = (A.sweep || 120) * Math.PI / 180, c0 = (A.a0 || 0) * Math.PI / 180, pts = [];
      for (let i = 0; i <= 40; i++) {
        const th = c0 - sw / 2 + sw * i / 40, p = piv.clone().addScaledVector(u, A.r * Math.cos(th)).addScaledVector(v, A.r * Math.sin(th));
        const q = proj(p); if (q[2] > 1) { pts.length = 0; break; } pts.push(q);
      }
      if (rt < 0) pts.reverse();
      arrowPath(pts, col, wdt);
    }
    // labels and tags: preferred spot = anchor + offset, then pushed apart so no two boxes overlap
    const items = [], lc = cssv('--lab-line'), lbg = cssv('--lab-bg') || '#fff', narrow = W < 640;
    (X.labels || []).forEach((L, i) => {
      const d = labEls[i], w = (showLab && !(narrow && L.m)) ? anchorW(L.a) : null;
      if (!w) { d.style.display = 'none'; return; }
      const q = proj(w);
      if (q[2] > 1 || q[0] < -40 || q[0] > W + 40 || q[1] < -40 || q[1] > H + 40) { d.style.display = 'none'; return; }
      d.style.display = '';
      items.push({ d, q, w: d.offsetWidth, h: d.offsetHeight, cx: q[0] + (L.d ? L.d[0] : 0) * k, cy: q[1] + (L.d ? L.d[1] : 0) * k, lab: true });
    });
    (X.tags || []).forEach((G, i) => {
      const d = tagEls[i], txt = st.tags ? st.tags[G.id] : null, w = txt ? anchorW(G.a) : null;
      if (!w) { d.style.display = 'none'; return; }
      const q = proj(w); if (q[2] > 1) { d.style.display = 'none'; return; }
      d.textContent = txt; d.className = 'tag ' + ({ LOCKED: 'lock', FREE: 'free', OUT: 'out', IN: 'free' }[txt] || 'info');
      d.style.display = '';
      items.push({ d, q, w: d.offsetWidth, h: d.offsetHeight, cx: q[0] + (G.d ? G.d[0] : 0) * k, cy: q[1] + (G.d ? G.d[1] : 0) * k });
    });
    for (const fx of [$('#chip'), $('.hint')]) if (fx && fx.offsetWidth)
      items.push({ fixed: true, cx: fx.offsetLeft + fx.offsetWidth / 2, cy: fx.offsetTop + fx.offsetHeight / 2, w: fx.offsetWidth, h: fx.offsetHeight });
    relax(items, W, H);
    for (const it of items) {
      if (it.fixed) continue;
      it.d.style.transform = 'translate(' + (it.cx - it.w / 2).toFixed(1) + 'px,' + (it.cy - it.h / 2).toFixed(1) + 'px)';
      if (!it.lab) continue;
      const q = it.q, dx = q[0] - it.cx, dy = q[1] - it.cy;
      if (Math.abs(dx) > it.w / 2 || Math.abs(dy) > it.h / 2) {
        const kk = Math.min(dx ? (it.w / 2) / Math.abs(dx) : 1e9, dy ? (it.h / 2) / Math.abs(dy) : 1e9);
        el('line', { x1: it.cx + dx * kk, y1: it.cy + dy * kk, x2: q[0], y2: q[1], stroke: lbg, 'stroke-width': 4, opacity: 0.7 });
        el('line', { x1: it.cx + dx * kk, y1: it.cy + dy * kk, x2: q[0], y2: q[1], stroke: lc, 'stroke-width': 1.6 });
      }
      el('circle', { cx: q[0], cy: q[1], r: 4.5, fill: lbg, stroke: lc, 'stroke-width': 2 });
    }
  }
  function relax(items, W, H) {
    const pad = 6;
    const lo = (it, ax) => ax ? it.h / 2 + 4 : it.w / 2 + 4, hi = (it, ax) => ax ? H - it.h / 2 - 4 : W - it.w / 2 - 4;
    const key = ax => ax ? 'cy' : 'cx';
    function shift(it, ax, d) {            // move it by d along ax inside the stage; returns the part of d that was done
      if (it.fixed || !d) return 0;
      const k = key(ax), v = Math.max(lo(it, ax), Math.min(hi(it, ax), it[k] + d)), done = v - it[k]; it[k] = v; return done;
    }
    function push(a, b, ax, sg, need) {    // a goes -sg, b goes +sg; returns what is still missing
      let wa = a.fixed ? 0 : b.fixed ? 1 : 0.5;
      let da = -shift(a, ax, -sg * need * wa) * sg, db = shift(b, ax, sg * (need - da)) * sg;
      const rest = need - da - db;
      if (rest > 0.5) da += -shift(a, ax, -sg * rest) * sg;
      return need - da - db;
    }
    items.forEach(it => { if (!it.fixed) { it.cx = Math.max(lo(it, 0), Math.min(hi(it, 0), it.cx)); it.cy = Math.max(lo(it, 1), Math.min(hi(it, 1), it.cy)); } });
    for (let n = 0; n < 90; n++) {
      let moved = false;
      for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
        const a = items[i], b = items[j]; if (a.fixed && b.fixed) continue;
        const ox = (a.w + b.w) / 2 + pad - Math.abs(a.cx - b.cx), oy = (a.h + b.h) / 2 + pad - Math.abs(a.cy - b.cy);
        if (ox <= 0 || oy <= 0) continue;
        moved = true;
        const sy = a.cy <= b.cy ? 1 : -1, sx = a.cx <= b.cx ? 1 : -1;
        if (oy <= ox * 1.6) { if (push(a, b, 1, sy, oy) > 0.5 && push(a, b, 1, -sy, (a.h + b.h) / 2 + pad - Math.abs(a.cy - b.cy)) > 0.5) push(a, b, 0, sx, ox); }
        else if (push(a, b, 0, sx, ox) > 0.5) push(a, b, 1, sy, oy);
      }
      if (!moved) break;
    }
  }
  // ---------------------------------------------------------------- panel
  let lastStep = null;
  function panel(s) {
    const m = M(), st = stepAt(m, s);
    if (st !== lastStep) {
      lastStep = st;
      $('#stepTitle').textContent = st.title; $('#stepText').textContent = st.text;
      const chip = $('#chip');
      chip.textContent = st.dir > 0 ? 'MOTOR FORWARD' : st.dir < 0 ? 'MOTOR BACKWARD' : 'MOTOR OFF';
      chip.className = 'chip' + (st.dir > 0 ? ' f' : st.dir < 0 ? ' b' : '');
    }
    const span = spanOf(m);
    $('#slider').value = span > 0 ? Math.round(1000 * tm / span) : 0;
  }
  function syncButtons() {
    $('#dirF').classList.toggle('on', mode === 'fwd'); $('#dirB').classList.toggle('on', mode === 'bwd');
    $('#dirF').setAttribute('aria-pressed', mode === 'fwd'); $('#dirB').setAttribute('aria-pressed', mode === 'bwd');
    document.querySelectorAll('#extra button').forEach(b => b.classList.toggle('on', b.dataset.mode === mode));
    $('#play').textContent = playing ? 'Pause' : 'Play';
  }
  function setMode(k) { if (!X.modes[k]) return; mode = k; tm = 0; hold = 0; playing = true; lastStep = null; syncButtons(); dirty = true; }
  $('#dirF').onclick = () => setMode('fwd');
  $('#dirB').onclick = () => setMode('bwd');
  $('#play').onclick = () => { if (!playing && tm >= spanOf(M()) - 1e-6) tm = 0; playing = !playing; hold = 0; syncButtons(); };
  $('#speed').onchange = e => { speed = +e.target.value; };
  $('#slider').oninput = e => { playing = false; tm = spanOf(M()) * (+e.target.value) / 1000; syncButtons(); dirty = true; };
  $('#showLabels').onchange = e => { showLab = e.target.checked; dirty = true; };
  $('#showArrows').onchange = e => { showArr = e.target.checked; dirty = true; };
  $('#resetView').onclick = homeView;
  for (const B of (X.buttons || [])) {
    const b = document.createElement('button'); b.textContent = B.label; b.dataset.mode = B.mode; b.onclick = () => setMode(B.mode); $('#extra').appendChild(b);
  }
  if (!(X.buttons || []).length) $('#extra').style.display = 'none';
  // legend: click a mechanism to show it alone (the rest faint), click again for all
  let solo = null;
  if ((X.legend || []).length) {
    for (const G of X.legend) {
      const b = document.createElement('button'); b.innerHTML = '<span class="sw" style="background:' + G.color + '"></span>' + G.label;
      b.onclick = () => { solo = solo === G.key ? null : G.key;
        document.querySelectorAll('#legend button').forEach(x => x.classList.toggle('on', solo && x === b));
        V.list.forEach(r => setOp(r, !solo || X.mech[r.p.name] === solo ? ghostBase[r.p.name] : 0.08)); dirty = true; };
      $('#legend').appendChild(b);
    }
  } else $('#legend').style.display = 'none';
  CAM.addEventListener && V.ctl.addEventListener('change', () => { dirty = true; });
  window.addEventListener('resize', () => { dirty = true; });
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { V.setTheme(isDark(), cssv('--scene')); dirty = true; });
  // ---------------------------------------------------------------- loop
  let last = performance.now();
  function draw() {
    const m = M(), s = sOf(m, tm);
    V.sample(s); V.render(); overlay(s); panel(s);
  }
  function tick(now) {
    const dt = Math.min(0.1, (now - last) / 1000); last = now;
    if (playing) {
      const span = spanOf(M());
      if (tm >= span) { hold += dt; if (hold > 1.4) { hold = 0; if (M().loop !== false) tm = 0; else { playing = false; syncButtons(); } } }
      else tm = Math.min(span, tm + dt * speed);
      dirty = true;
    }
    if (dirty) { dirty = false; draw(); }
    requestAnimationFrame(tick);
  }
  homeView(); syncButtons(); draw();
  window.EXPLAINER = {
    mode: k => { setMode(k); playing = false; syncButtons(); draw(); },
    seek: f => { playing = false; tm = spanOf(M()) * f; syncButtons(); draw(); },
    play: () => { playing = true; syncButtons(); }, pause: () => { playing = false; syncButtons(); },
    state: () => ({ mode, tm, span: spanOf(M()) }), redraw: draw,
  };
  window.READY = true;
  requestAnimationFrame(tick);
});
"""


# ================================================================================================ parts gallery
# Every part on its own (parts.html): the D51 base from the Assembly (posed at the big gear rest) and the KEDGE v35
# dart from kedge/out35 (parts.json, mass_props.json, <part>.npz, folded pose). Plain names and descriptions below
# are matched to the CAD part names by fnmatch patterns (first match wins); a part no pattern names keeps its CAD name
# and the first clause of its CAD note, and is listed under the group of its subsystem, so a rebuilt base still works.

BASE_GROUPS = [("motor", "Motor and coupler"), ("cock", "Cock and fire"), ("reeldrive", "Reel drive"), ("reel", "Reel"),
               ("frame", "Frame and deck"), ("elec", "Electronics and switches")]
DART_GROUPS = [("hull", "Hull"), ("nose", "Nose"), ("tray", "Tray"), ("pods", "Pods and augers"), ("leg", "Righting leg"),
               ("couplers", "Couplers"), ("elec", "Electronics")]

# merged gallery items: one bought spring is drawn as 5 coil segments and 2 hooks, the line on the rail as 10 pieces
BASE_MERGE = [("launch_spring_l", "launch_spring_l_*"), ("launch_spring_r", "launch_spring_r_*"), ("launch_spring_m", "launch_spring_m_*"), ("launch_line", "launch_line_*")]

# (pattern, group, plain name, what it does)
BASE_PLAIN = [
    ("frame_wiper_motor", "motor", "Wiper motor", "The one motor that drives everything: a 12 V car windscreen wiper motor. Its worm gearbox is self-locking, so it holds still when the power is off. The shape here is an outline, as the real motor is not measured yet."),
    ("frame_wiper_shaft", "motor", "Motor output shaft", "The 10 mm steel shaft that comes out of the wiper motor's gearbox. The coupler hub clamps onto its flats."),
    ("frame_motor_adapter", "motor", "Motor mounting puck", "A round adapter that bolts the wiper motor to the motor plate. Its slotted holes fit the motor's bolts; reprint it once the motor is measured."),
    ("drum_coupler_hub", "motor", "Coupler hub", "The inner part of the coupler, clamped onto the motor shaft with an M8 nut. The shear pin joins it to the outer coupler."),
    ("drum_shear_pin", "motor", "Shear pin (the fuse)", "A small printed pin that joins the coupler hub to the coupler. If something jams, it snaps at about 7 N m before a gear can break. Print 6: five are spares."),
    ("drum_coupler", "motor", "Coupler", "Joins the motor to the main shaft. Its rim is the 30-tooth gear that drives the reel, and it has six bumps for the turn counter."),
    ("drum_shaft", "motor", "Main shaft", "A hex shaft from the coupler to the launcher. Through the drive ring it turns the launch sleeve, both ways."),
    ("drum_drive_ring", "motor", "Drive ring", "A ring with a hex hole that slides on the main shaft and bolts to the launch sleeve, so the shaft turns the sleeve."),
    ("drum_magnet_cap", "motor", "Shaft end cap", "A cap on the far end of the main shaft that stops it sliding out of the launch sleeve."),
    ("launch_sleeve", "cock", "Launch sleeve", "A tube on the main axis that turns with the motor. Its hex ring has 36 degrees of play on the shaft, so every forward run frees the winch drum first. One-way bearing 1 sits on it, inside the drive gear."),
    ("launch_sprag", "cock", "One-way bearing 1", "A bought one-way bearing inside the drive gear. It grips when the motor runs forward, so the gear cocks and fires, and slips when it runs backward."),
    ("launch_drive_gear", "cock", "Drive gear", "A 26-tooth gear on the launch sleeve. Driven through one-way bearing 1, it turns the big gear."),
    ("launch_drive_washer", "cock", "Drive gear spacer", "A thin printed washer that keeps the drive gear off the rail's side wall."),
    ("launch_big_gear", "cock", "Big gear", "A two-layer gear. The drive gear turns its full 40-tooth layer; the other layer has teeth on only 27 of its 40 places, which drag the carriage back by its rack and then let it go."),
    ("launch_backstop", "cock", "Backstop (one-way bearing 2)", "A bought one-way bearing inside the big gear, on a stub that never turns. The big gear can only turn forward, so running the motor backward never lets the springs unwind."),
    ("launch_gear_stub", "cock", "Big gear stub", "The fixed axle the big gear turns on. It is keyed into the rail so it cannot turn, which is what lets the backstop hold."),
    ("launch_gear_washer", "cock", "Big gear spacer", "A thin printed washer between the big gear and the rail wall."),
    ("launch_gear_clip", "cock", "Big gear clip", "A printed C clip that stops the big gear's stub sliding out."),
    ("launch_carriage", "cock", "Carriage", "The sled that runs along the rail and carries the dart. Its underside is a rack (a straight row of teeth) that the big gear drags."),
    ("launch_carriage_yoke", "cock", "Carriage yoke (spring arms)", "Bolted across the back of the carriage. Its two arms hold the spring pegs and hit the stops at the end of the shot."),
    ("launch_yoke_peg_l", "cock", "Spring peg, left", "A short 8 mm steel rod pressed into the yoke arm. The back end of the left launch spring hooks over it."),
    ("launch_yoke_peg_r", "cock", "Spring peg, right", "A short 8 mm steel rod pressed into the yoke arm. The back end of the right launch spring hooks over it."),
    ("launch_spring_l", "cock", "Launch spring, left", "One of the three bought extension springs that throw the carriage. Cocking stretches each one to about 40 N."),
    ("launch_spring_r", "cock", "Launch spring, right", "One of the three bought extension springs that throw the carriage. Cocking stretches each one to about 40 N."),
    ("launch_spring_m", "cock", "Launch spring, middle", "The third bought extension spring, on the centreline about 10 mm over the dart, from the post on the carriage yoke to the bridge at the front. Same stretch as the outer two."),
    ("launch_spring_bridge", "cock", "Spring bridge", "A printed bridge across the front spring posts that anchors the middle spring over the dart. The dart passes under it with about 10 mm to spare."),
    ("launch_anchor_pin_l", "cock", "Spring anchor pin, left", "An 8 mm steel rod through a post at the front of the rail. The front end of the left spring hooks onto it."),
    ("launch_anchor_pin_r", "cock", "Spring anchor pin, right", "An 8 mm steel rod through a post at the front of the rail. The front end of the right spring hooks onto it."),
    ("launch_stop_spring_l", "cock", "Stop buffer, left", "A springy printed zigzag that the carriage's arm hits at the end of the shot. It soaks up the carriage's energy so the dart flies on."),
    ("launch_stop_spring_r", "cock", "Stop buffer, right", "A springy printed zigzag that the carriage's arm hits at the end of the shot. It soaks up the carriage's energy so the dart flies on."),
    ("launch_stop_frame_l", "cock", "Stop frame, left", "Holds the left stop buffer on the rail and sets how hard it is pre-squeezed, with two screws."),
    ("launch_stop_frame_r", "cock", "Stop frame, right", "Holds the right stop buffer on the rail and sets how hard it is pre-squeezed, with two screws."),
    ("launch_rail_rear", "cock", "Rail, rear piece", "The back of the launch rail, where the carriage sits when cocked. The winch drum's frame bolts to the block at its end."),
    ("launch_rail_mid", "cock", "Rail, middle piece", "The middle of the rail. It sits on the launch sleeve and carries the big gear's stub."),
    ("launch_rail_front", "cock", "Rail, front piece", "The front of the rail, with the posts the launch springs are anchored to."),
    ("launch_rail_splice_*", "cock", "Rail splice strap", "A strap screwed over the joint between the rail's front and middle pieces."),
    ("launch_muzzle_roller", "cock", "Lip roller", "A small grooved wheel at the front of the carriage. When the dart is out on the ground the line bends down over it instead of rubbing."),
    ("launch_muzzle_roller_brg", "cock", "Lip roller bearing", "A small bought ball bearing inside the lip roller."),
    ("launch_muzzle_roller_axle", "cock", "Lip roller axle", "An M3 screw and nut that the lip roller turns on."),
    ("launch_muzzle_washer_*", "cock", "Lip roller washer", "A thin printed washer beside the lip roller so it spins freely."),
    ("launch_dart", "cock", "The dart (KEDGE v35)", "The dart, folded and lying on the carriage with its tail on the pusher. Open the DART tab to see its own parts."),
    ("launch_line", "reel", "Tether line (on the rail)", "The 1 mm Dyneema line: from the top of the winch drum straight along the rail, through the carriage, to the dart's tail."),
    ("winch_bracket", "reeldrive", "Drive bracket", "Stands on the deck in front of the electronics box: holds the idler's axle pin and the turn counter switch."),
    ("winch_idler", "reeldrive", "Idler, 76 teeth", "A big spoked gear between the coupler's 30-tooth gear and the drum gear, so the drum turns the same way as the motor. Its size only spans the distance; the ratio is 30 to 16."),
    ("winch_idler_axle", "reeldrive", "Idler axle pin", "A fat printed pin (16 mm) pressed into the drive bracket; the idler turns on it."),
    ("winch_gear", "reeldrive", "Drum gear, 16 teeth", "On the flat end of the drum shaft. It turns the drum shaft 1.875 times for each motor turn."),
    ("winch_shaft", "reel", "Drum shaft with the screw", "A thick printed shaft (24 mm, solid) with a coarse two-start screw under the collar. It runs in three printed bushings in the drum frame."),
    ("winch_collar", "reel", "Screw collar (the clutch)", "Runs on the shaft's screw. A finger makes it lag, so motor backward screws it into the drum's teeth (wind) and motor forward screws it out (the drum is free)."),
    ("winch_drum", "reel", "Winch drum", "Holds the 12 m of line in a narrow 10 mm groove. The line leaves its top, straight toward the dart. Light, so it spins up gently at the shot."),
    ("winch_dog_ring", "reel", "Drum dog ring", "The drum's near flange with six chunky teeth (5 mm tall) that the collar's teeth lock into. Glued onto the drum's hex hub."),
    ("winch_line_pack", "reel", "Line on the drum", "The 1 mm Dyneema line wound in the drum's groove, shown half full."),
    ("winch_finger", "reel", "Finger and drag pad", "One printed part with two springy leaves: one rubs the collar so it lags the shaft, the other rubs the drum's rim as a light brake."),
    ("winch_bushing", "reel", "Far bushing ring", "A printed ring in the far cheek that carries the end of the drum shaft. It goes in after the shaft."),
    ("winch_frame", "reel", "Drum frame", "Bolted to the block at the rail's back end: a rear plate and three cheeks that carry the drum shaft, the stop for the collar and the finger's bar."),
    ("base_jetson_tray", "frame", "Jetson tray", "Holds the Jetson on the deck front with its plugs at the deck edge, easy to reach."),
    ("base_jetson", "elec", "Jetson Orin Nano", "The rover's onboard computer, on the deck front. A USB lead goes to the controller in the electronics box."),
    ("frame_deck_1", "frame", "Deck plate 1", "One of the two flat plates everything stands on. It bolts to the rover and is its own drilling template."),
    ("frame_deck_2", "frame", "Deck plate 2", "One of the two flat plates everything stands on. It bolts to the rover and is its own drilling template."),
    ("frame_cheek_r", "frame", "Motor plate", "The upright plate the motor hangs on. It holds the mounting puck and is braced by the motor leg."),
    ("frame_motor_leg", "frame", "Motor support leg", "A leg from the deck to the back of the motor plate, so the motor's weight and twist go into the deck."),
    ("frame_can_stay", "frame", "Motor can stay", "A small post on the motor plate. A cable tie or hose clamp goes round the motor's round can through it, so the motor cannot rock."),
    ("launch_end_block", "frame", "End block", "Bolted to the deck at the far end of the main axis. It holds the end of the launch sleeve and the foot of the strut."),
    ("launch_strut", "frame", "Rail strut", "A straight brace from the end block to the rail. It fixes the rail at 34 degrees."),
    ("frame_ebay", "elec", "Electronics box", "The box under the rail that holds the controller board, the motor driver, the fuse and the wiring."),
    ("frame_ebay_lid", "elec", "Electronics box lid", "The lid of the electronics box, with a grille over the motor driver for cooling."),
    ("frame_ebay_esp_clamp", "elec", "Controller clamp", "Holds the controller board down in its cradle."),
    ("frame_pcb_esp32", "elec", "Controller board (ESP32-S3)", "The small computer that runs the base. It reads the switches and tells the motor driver which way to turn."),
    ("frame_pcb_bts7960", "elec", "Motor driver (BTS7960)", "The power board that switches 12 V to the motor, forward or backward, and reports how much current the motor draws."),
    ("frame_perfboard", "elec", "Wiring board", "A small perfboard with the voltage dividers and power rails for the switches."),
    ("frame_fuse_20a", "elec", "20 A fuse", "An inline fuse in the battery lead that protects the wiring."),
    ("drum_index_lever", "elec", "Turn counter lever", "A springy lever that rides on the coupler's six bumps. Each bump closes a switch, so the controller can count the motor's turns."),
    ("drum_index_block", "elec", "Turn counter switch block", "Holds the turn counter's contact: a screw and nut that the lever touches on every bump."),
    ("launch_sw_home", "elec", "Home switch lever", "A springy printed lever on the rail. The carriage presses it when it is fully forward, so the controller knows it is home."),
    ("launch_sw_seated", "elec", "Dart seated switch lever", "A springy printed lever that is pressed when the dart's tail sits on the pusher."),
    ("launch_sw_*_screw", "elec", "Switch contact screw", "The screw on a switch lever that touches the nut when the lever is pressed."),
    ("launch_sw_*_nut", "elec", "Switch contact nut", "The fixed contact of a switch, with its wire under it."),
    ("launch_seat_plunger", "elec", "Seated switch plunger", "Pushed down by the dart's tail; it presses the seated switch."),
    ("launch_seat_pushrod", "elec", "Seated switch pushrod", "Passes the plunger's push through the yoke to the seated switch lever."),
    ("launch_seat_clip", "elec", "Plunger cap", "A cap on top of the plunger pin that stops it dropping out."),
]

DART_PLAIN = [
    ("hull_top", "hull", "Hull top half", "The upper half of the dart's body shell. The righting leg lies flush in a groove along its top."),
    ("hull_bottom", "hull", "Hull bottom half", "The lower half of the body shell. Its round belly rests on the launcher, and the tether ties through two holes in its tail wall."),
    ("leg_plug_L", "hull", "Skin plug, left", "A small button pressed into the hull over the righting leg's coupler. It holds the coupler in and can be pried out for service."),
    ("leg_plug_R", "hull", "Skin plug, right", "A small button pressed into the hull over the righting leg's coupler. It holds the coupler in and can be pried out for service."),
    ("screws_radial", "hull", "Hull screws (8)", "Eight small countersunk screws that hold the two hull halves to the tray."),
    ("nose", "nose", "Nose", "The blunt front of the dart. It holds the camera and a pocket of ballast putty."),
    ("camera", "nose", "Camera", "A tiny camera that looks out through the hole in the nose."),
    ("ballast", "nose", "Ballast putty", "14.6 g of heavy putty in the nose. It moves the balance point forward so the dart flies straight."),
    ("tray", "tray", "Tray (spine)", "The one-piece inner frame. It holds the batteries, the boards and both small motors, and the hull halves screw onto it."),
    ("drill_leg_L", "pods", "Drill pod arm, left", "The arm that swings out from the side of the hull and carries a drill. It folds flat for the launch."),
    ("drill_leg_R", "pods", "Drill pod arm, right", "The arm that swings out from the side of the hull and carries a drill. It folds flat for the launch."),
    ("drill_leg_L_auger", "pods", "Drill auger, left", "A tapered screw that drills into the ground to anchor the dart. The left one is a left-hand screw."),
    ("drill_leg_R_auger", "pods", "Drill auger, right", "A tapered screw that drills into the ground to anchor the dart. The right one is a right-hand screw."),
    ("drill_leg_*_motor", "pods", "Drill motor", "A small gearmotor inside the auger that spins it."),
    ("drill_leg_*_shaft", "pods", "Drill shaft", "The drill motor's M3 threaded shaft, which is the auger's steel core."),
    ("drill_leg_*_nut", "pods", "Drill nut", "An M3 nut pressed into the auger that grips the motor shaft."),
    ("n20_deploy", "pods", "Pod deploy motor", "A small worm gearmotor that swings both drill pods out together."),
    ("righting_leg", "leg", "Righting leg", "A blade on the dart's back. After landing it swings out to roll the dart upright."),
    ("n20_leg", "leg", "Righting leg motor", "A small worm gearmotor that swings the righting leg."),
    ("leg_shaft", "leg", "Leg motor shaft", "The output shaft of the leg motor; it is the leg's hinge."),
    ("leg_coupler_L", "couplers", "Leg coupler, left", "A short D-shaped pin that joins the leg motor's shaft to the righting leg."),
    ("leg_coupler_R", "couplers", "Leg coupler, right", "A short D-shaped pin that joins the leg motor's shaft to the righting leg."),
    ("coupler_L", "couplers", "Pod coupler, left", "A short D-shaped axle that joins the deploy motor's shaft to the left drill pod."),
    ("coupler_R", "couplers", "Pod coupler, right", "A short D-shaped axle that joins the deploy motor's shaft to the right drill pod."),
    ("pod_cap_*", "couplers", "Pod cap", "A small printed cap on the end of a pod coupler that stops the pod sliding off."),
    ("coupler_*_screw", "couplers", "Pod cap screw", "An M3 screw through the pod cap into the coupler."),
    ("deploy_shaft", "couplers", "Deploy motor shaft", "The output shaft of the deploy motor; both pod couplers sit on it."),
    ("cell_*", "elec", "Battery cell", "One of two 18350 lithium cells in a row along the belly. Together they power the dart."),
    ("contacts_front_spring", "elec", "Battery spring contact", "The spring at the front of the battery pair (the minus end)."),
    ("contacts_mid_strip", "elec", "Battery middle tab", "A nickel strip between the two cells, so the battery protection board can watch each cell."),
    ("contacts_rear_plate", "elec", "Battery rear contact", "The plate at the back of the battery pair (the plus end)."),
    ("bms_2s", "elec", "Battery protection board", "Protects the two cells from over-charging, over-draining and short circuits."),
    ("xiao", "elec", "Controller board (XIAO)", "The dart's small computer. It talks to the base by radio and runs the motors."),
    ("xiao_antenna", "elec", "Controller antenna", "A flat 2.4 GHz antenna for the controller's radio, stuck inside the hull."),
    ("drv8833_*", "elec", "Motor driver", "A small board that runs two of the dart's motors, forward or backward."),
    ("ina219", "elec", "Current sensor", "Measures the battery current, so the dart can tell when a drill is working hard."),
    ("bno085", "elec", "Motion sensor", "Senses which way is up and how the dart is moving."),
    ("mp1584", "elec", "5 V power board", "Turns the battery voltage into 5 V for the electronics."),
    ("capacitor", "elec", "Capacitor", "Smooths the 5 V supply."),
    ("vtx", "elec", "Video transmitter", "Sends the camera's picture back by radio."),
    ("antenna", "elec", "Video antenna", "The 5.8 GHz antenna for the video transmitter."),
    ("jst_loop", "elec", "Power plug socket", "Plugging the shorting plug in here turns the dart on."),
    ("jst_charge", "elec", "Charge socket", "Used on the bench to charge the cells."),
]

SUBSYS_GROUP = {"frame": "frame", "drum": "motor", "launch": "cock", "winch": "reel"}
# gear pairs that mesh (besides Assembly.meshes): shown as "meshes with"
MESH_PAIRS = [("launch_drive_gear", "launch_big_gear"), ("launch_big_gear", "launch_carriage"),
              ("drum_coupler", "winch_idler"), ("winch_idler", "winch_gear"), ("winch_collar", "winch_dog_ring")]


def _plain(table, item_id, note, default_group):
    for pat, g, name, desc in table:
        if fnmatchcase(item_id, pat):
            return g, name, desc
    first = (note or item_id).split(":")[0].split(";")[0].strip()
    return default_group, item_id.replace("_", " "), (first[:1].upper() + first[1:] + ".") if first else ""


def _touching(solids, boxes, tol=0.5):
    """Pairs (i, j) of posed Manifolds closer than tol mm (min_gap), pre-filtered by world boxes."""
    n, out = len(solids), set()
    for i in range(n):
        for j in range(i + 1, n):
            a, b = boxes[i], boxes[j]
            if np.any(a[0] - tol > b[1]) or np.any(b[0] - tol > a[1]):
                continue
            si, sj = solids[i], solids[j]
            if si is None or sj is None:
                continue
            try:
                g = si.min_gap(sj, tol + 0.1)
            except Exception:              # noqa: BLE001 (a mesh manifold3d cannot take)
                continue
            if g < tol:
                out.add((i, j))
    return out


def _item_record(iid, members_v, members_f, frame_inv, color, group, name, desc, mat, mat_text, mass, count, cad):
    v = np.concatenate(members_v)
    off, fs = 0, []
    for vv, ff in zip(members_v, members_f):
        fs.append(np.asarray(ff, np.int64) + off)
        off += len(vv)
    f = np.concatenate(fs)
    loc = (np.c_[v, np.ones(len(v))] @ frame_inv.T)[:, :3]
    size = [round(float(x), 1) for x in (loc.max(0) - loc.min(0))]
    return dict(id=iid, cad=cad, group=group, name=name, desc=desc, color=color, mat=mat, matText=mat_text,
                size=size, mass=None if mass is None else round(float(mass), 1), count=count, touch=[], gears=[],
                m=encode_mesh(v, f))


def parts_base(K):
    from cad.lib import prim
    asm = K.asm
    S0 = K.state(0.0)
    W = asm.world(S0)
    names = list(asm.parts)
    item_of = {}
    for n in names:
        iid = next((mid for mid, pat in BASE_MERGE if fnmatchcase(n, pat)), n)
        item_of[n] = iid
    order = []
    for n in names:
        if item_of[n] not in order:
            order.append(item_of[n])
    members = {iid: [n for n in names if item_of[n] == iid] for iid in order}
    # posed solids and meshes per part
    meshes, solids, boxes = {}, [], []
    for n in names:
        p = asm.parts[n]
        v, f = prim.mesh_of(p.solid)
        vw = (np.c_[v, np.ones(len(v))] @ W[n].T)[:, :3]
        meshes[n] = (vw, f)
        boxes.append((vw.min(0), vw.max(0)))
        try:
            solids.append(prim.place(p.solid, W[n]))
        except Exception:                  # noqa: BLE001
            solids.append(None)
    t0 = time.time()
    pairs = _touching(solids, boxes)
    print(f"  parts: base contacts {len(pairs)} pairs ({time.time() - t0:.0f} s)")
    items = {}
    for iid in order:
        ms = members[iid]
        p0 = asm.parts[ms[0]]
        g, name, desc = _plain(BASE_PLAIN, iid, p0.notes, SUBSYS_GROUP.get(p0.subsystem, "frame"))
        printed = all(asm.parts[m].printed for m in ms)
        mat = p0.material if printed and p0.material in ("PLA", "PPA-CF") else ("bought" if not printed else p0.material)
        ref = next((asm.parts[m].bought_ref for m in ms if asm.parts[m].bought_ref), "")
        if printed:
            mat_text = p0.material
            q = p0.qty
            count = f"Print {q}" + (f" ({q - 1} spare{'s' if q > 2 else ''})" if q > 1 and "spare" in (p0.notes or "") else "")
        else:
            mat_text = "steel rod (bought)" if p0.material == "steel" else "bought"
            count = "Bought" + (f": {ref}" if ref else "")
        masses = [asm.parts[m].mass_g() for m in ms]
        mass = sum(x for x in masses if x is not None) if any(x is not None for x in masses) else None
        frame_inv = np.linalg.inv(W[ms[0]])
        items[iid] = _item_record(iid, [meshes[m][0] for m in ms], [meshes[m][1] for m in ms], frame_inv, p0.color, g,
                                  name, desc, mat, mat_text, mass, count, ms)
    idx = {n: i for i, n in enumerate(names)}
    for i, j in pairs:
        a, b = item_of[names[i]], item_of[names[j]]
        if a != b:
            if b not in items[a]["touch"]:
                items[a]["touch"].append(b)
            if a not in items[b]["touch"]:
                items[b]["touch"].append(a)
    gear_pairs = [(m.gear_a, m.gear_b) for m in getattr(asm, "meshes", [])] + MESH_PAIRS
    for a, b in gear_pairs:
        if a in idx and b in idx:
            ia, ib = item_of[a], item_of[b]
            if ib not in items[ia]["gears"]:
                items[ia]["gears"].append(ib)
            if ia not in items[ib]["gears"]:
                items[ib]["gears"].append(ia)
    return _order_items(items, BASE_GROUPS, BASE_PLAIN)


def parts_dart(dart_dir):
    from cad.lib import prim
    J = json.load(open(os.path.join(dart_dir, "parts.json")))
    try:
        MP = json.load(open(os.path.join(dart_dir, "mass_props.json")))["parts"]
    except (OSError, KeyError, ValueError):
        MP = {}
    plist = J["parts"]
    by = {p["name"]: p for p in plist}

    def world_pos(p):
        pos, k = np.zeros(3), p
        guard = 0
        while k is not None and guard < 20:
            pos += np.asarray(k.get("pos", [0, 0, 0]), float)
            k = by.get(k.get("parent")) if k.get("parent") else None
            guard += 1
        return pos

    items, solids, boxes, names = {}, [], [], []
    for p in plist:
        n = p["name"]
        fn = os.path.join(dart_dir, n + ".npz")
        if not os.path.exists(fn):
            continue
        z = np.load(fn)
        v, f = np.asarray(z["v"], float), np.asarray(z["f"], np.int64)
        off = world_pos(p)
        vw = v + off
        names.append(n)
        boxes.append((vw.min(0), vw.max(0)))
        try:
            solids.append(prim.from_mesh(vw.astype(np.float32), f.astype(np.uint32)))
        except Exception:                  # noqa: BLE001
            solids.append(None)
        printable = bool(p.get("printable"))
        head = (p.get("orient") or "") + " " + (p.get("note") or "")[:60]
        mat = ("PPA-CF" if "PPA-CF" in head else "PLA") if printable else "bought"
        mp = MP.get(n, {})
        mass = mp.get("printed_g", mp.get("bought_g"))
        if mass is None and p.get("mass_g") is not None:
            mass = p["mass_g"]
        g, name, desc = _plain(DART_PLAIN, n, p.get("note"), "elec" if not printable else "hull")
        count = "Print 1" if printable else "Bought"
        mat_text = mat if printable else ("putty (bought)" if n == "ballast" else "bought")
        dims = p.get("dims")
        rec = _item_record(n, [vw], [f], np.eye(4), p.get("color") or "#c8ccd2", g, name, desc, mat, mat_text, mass, count, [n])
        if dims:
            rec["size"] = [round(float(x), 1) for x in dims]
        items[n] = rec
    t0 = time.time()
    for i, j in _touching(solids, boxes):
        a, b = names[i], names[j]
        items[a]["touch"].append(b)
        items[b]["touch"].append(a)
    print(f"  parts: dart {len(items)} parts, contacts ({time.time() - t0:.0f} s)")
    return _order_items(items, DART_GROUPS, DART_PLAIN)


def _order_items(items, groups, table):
    gi = {g: k for k, (g, _) in enumerate(groups)}

    def rank(it):
        pi = next((k for k, row in enumerate(table) if fnmatchcase(it["id"], row[0])), len(table))
        return (gi.get(it["group"], len(groups)), pi, it["id"])
    lst = sorted(items.values(), key=rank)
    known = {it["id"] for it in lst}
    for it in lst:
        it["touch"] = sorted((t for t in it["touch"] if t in known and t not in it["gears"]), key=lambda t: rank(items[t]))
        it["gears"] = [t for t in it["gears"] if t in known]
    return dict(groups=[dict(id=g, label=l) for g, l in groups if any(it["group"] == g for it in lst)], items=lst)


def write_parts(out, data, scripts):
    """parts.html from the gallery data {base: {...}, dart: {...}}; scripts = [three, orbit]."""
    t = PARTS_TEMPLATE
    libs = "".join(_script(s) for s in scripts) + _script("window.PG=" + json.dumps(data, separators=(",", ":")) + ";")
    libs += _script(PARTS_APP)
    dst = os.path.join(out, "parts.html")
    with open(dst, "w") as fh:
        fh.write(t.replace("<!--LIBS-->", libs))
    return dst


PARTS_TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Parts Gallery</title>
<meta name="description" content="Every part of the GrappStar D51 base and the KEDGE v35 dart, one at a time, with what it does.">
<style>
:root{--bg:#f5f6f8;--panel:#ffffff;--ink:#141a22;--muted:#556170;--line:#d8dde4;--scene:#eef1f4;--inset:#e3e7ec;
--accent:#c2410c;--focus:#2563eb;--sel:#fff1e8;--chip-pla:#e0ecff;--chip-pla-ink:#1e3a8a;--chip-ppa:#ece4ff;--chip-ppa-ink:#4c1d95;
--chip-buy:#eceff3;--chip-buy-ink:#374151;--btn:#eef1f5;--btn-ink:#1f2937}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#0f1318;--panel:#171c23;--ink:#e6eaef;--muted:#9aa5b2;
--line:#2b323c;--scene:#1a1f26;--inset:#232a33;--accent:#fb923c;--focus:#60a5fa;--sel:#2a2119;--chip-pla:#1e2b45;--chip-pla-ink:#bcd3ff;
--chip-ppa:#2a2145;--chip-ppa-ink:#d8c8ff;--chip-buy:#262c34;--chip-buy-ink:#cbd2da;--btn:#232a33;--btn-ink:#e5e7eb}}
:root[data-theme="dark"]{--bg:#0f1318;--panel:#171c23;--ink:#e6eaef;--muted:#9aa5b2;--line:#2b323c;--scene:#1a1f26;--inset:#232a33;
--accent:#fb923c;--focus:#60a5fa;--sel:#2a2119;--chip-pla:#1e2b45;--chip-pla-ink:#bcd3ff;--chip-ppa:#2a2145;--chip-ppa-ink:#d8c8ff;
--chip-buy:#262c34;--chip-buy-ink:#cbd2da;--btn:#232a33;--btn-ink:#e5e7eb}
*{box-sizing:border-box}
html,body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,Inter,sans-serif}
a{color:var(--focus)}
.wrap{max-width:1360px;margin:0 auto;padding:14px 24px 32px}
header{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 16px;margin-bottom:10px}
header h1{font-size:24px;margin:0}
header p{margin:0;color:var(--muted);flex-basis:100%}
.tabs{display:flex;gap:8px;margin:6px 0 12px}
.tabs button{font:inherit;font-weight:750;letter-spacing:.03em;padding:9px 16px;border-radius:10px;border:1.5px solid var(--line);background:var(--btn);color:var(--btn-ink);cursor:pointer}
.tabs button[aria-selected="true"]{background:var(--accent);border-color:var(--accent);color:#fff}
button:focus-visible,input:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
.layout{display:grid;grid-template-columns:310px minmax(0,1fr);gap:16px;align-items:start}
.side{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:10px;position:sticky;top:10px;max-height:calc(100vh - 20px);display:flex;flex-direction:column}
.side input{font:inherit;width:100%;padding:8px 10px;border-radius:8px;border:1.5px solid var(--line);background:var(--bg);color:var(--ink)}
.count{font-size:13px;color:var(--muted);margin:6px 2px}
.list{overflow:auto;flex:1;min-height:0}
.grp{margin:10px 2px 4px;font-size:12.5px;font-weight:800;letter-spacing:.07em;text-transform:uppercase;color:var(--muted)}
.it{display:flex;align-items:center;gap:8px;width:100%;text-align:left;font:inherit;background:none;border:0;border-radius:8px;padding:6px 6px;color:var(--ink);cursor:pointer}
.it:hover{background:var(--btn)}
.it[aria-current="true"]{background:var(--sel);box-shadow:inset 3px 0 0 var(--accent)}
.it .nm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.dot{width:14px;height:14px;border-radius:4px;flex:none;border:1px solid rgba(0,0,0,.25)}
.mt{font-size:11.5px;font-weight:750;padding:1px 7px;border-radius:999px;flex:none}
.mt.PLA{background:var(--chip-pla);color:var(--chip-pla-ink)}.mt.PPA-CF{background:var(--chip-ppa);color:var(--chip-ppa-ink)}.mt.bought{background:var(--chip-buy);color:var(--chip-buy-ink)}
.main{min-width:0}
.stage{position:relative;height:min(60vh,620px);min-height:340px;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--scene)}
#view{position:absolute;inset:0}
.insetbox{position:absolute;right:10px;top:10px;border:1.5px solid var(--line);border-radius:10px;pointer-events:none;overflow:hidden}
.ring{position:absolute;width:26px;height:26px;margin:-13px 0 0 -13px;border:2.5px solid var(--accent);border-radius:50%;box-shadow:0 0 0 2px rgba(255,255,255,.6)}
.insetlab{position:absolute;right:16px;font-size:12px;font-weight:700;color:var(--muted)}
.hint{position:absolute;left:12px;bottom:10px;font-size:12.5px;color:var(--muted)}
.nav{display:flex;align-items:center;gap:10px;margin:12px 0}
.nav button{font:inherit;font-weight:700;padding:9px 14px;border-radius:9px;border:1.5px solid var(--line);background:var(--btn);color:var(--btn-ink);cursor:pointer}
.nav .pos{color:var(--muted);font-size:14px;flex:1;text-align:center}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.card h2{margin:0;font-size:22px;line-height:1.25}
.card .cad{font:13px ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--muted);margin:2px 0 8px;word-break:break-all}
.card p.d{margin:0 0 12px;font-size:16px}
.facts{display:grid;grid-template-columns:auto 1fr;gap:6px 16px;margin:0}
.facts dt{color:var(--muted);font-weight:650}
.facts dd{margin:0}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chips button{font:inherit;font-size:13.5px;padding:3px 9px;border-radius:999px;border:1.5px solid var(--line);background:var(--btn);color:var(--btn-ink);cursor:pointer;display:inline-flex;align-items:center;gap:6px}
.chips .dot{width:10px;height:10px}
footer{margin-top:18px;font-size:13px;color:var(--muted)}
@media (max-width:860px){.wrap{padding:12px 16px 28px}.layout{grid-template-columns:1fr}.side{position:static;max-height:none;order:2}
.list{max-height:60vh}.main{order:1}.stage{height:52vh;min-height:300px}header h1{font-size:20px}.hint{display:none}}
</style></head>
<body><div class="wrap">
<header><h1>Parts gallery</h1><a href="index.html">All mechanisms</a>
<p>Every part on its own. Pick one from the list (or step with Previous and Next); the small view shows where it sits.</p></header>
<div class="tabs" role="tablist"><button role="tab" id="tab-base" data-tab="base" aria-selected="true">BASE (D51)</button><button role="tab" id="tab-dart" data-tab="dart" aria-selected="false">DART (KEDGE v35)</button></div>
<div class="layout">
<aside class="side" aria-label="Parts list"><input id="q" type="search" placeholder="Search parts" aria-label="Search parts"><div class="count" id="count"></div><div class="list" id="list"></div></aside>
<div class="main">
<section class="stage" aria-label="3D view of the selected part"><div id="view"></div><div class="insetbox" id="insetbox"><div class="ring" id="ring"></div></div><div class="insetlab" id="insetlab">Where it sits</div><div class="hint">Drag to turn, scroll or pinch to zoom</div></section>
<div class="nav"><button id="prev">Previous</button><span class="pos" id="pos"></span><button id="next">Next</button></div>
<section class="card" aria-live="polite"><h2 id="pname"></h2><div class="cad" id="pcad"></div><p class="d" id="pdesc"></p>
<dl class="facts"><dt>Material</dt><dd id="pmat"></dd><dt>Size</dt><dd id="psize"></dd><dt>Mass</dt><dd id="pmass"></dd><dt>How many</dt><dd id="pcount"></dd>
<dt id="gl">Meshes with</dt><dd id="pgears" class="chips"></dd><dt>Touches</dt><dd id="ptouch" class="chips"></dd></dl></section>
</div></div>
<footer>Shapes, sizes and masses come from the D51 CAD and the KEDGE v35 outputs. Size is along the part's own axes. "Touches" lists the parts whose surfaces come within 0.5 mm of it in the assembly.</footer>
</div>
<!--LIBS-->
</body></html>
"""

PARTS_APP = r"""
(function () {
  'use strict';
  const D = window.PG, $ = s => document.querySelector(s), T = THREE, V3 = T.Vector3;
  const root = document.documentElement;
  const cssv = n => getComputedStyle(root).getPropertyValue(n).trim();
  const D2R = Math.PI / 180;
  function b64(s, Ty) { const bin = atob(s), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); return new Ty(u.buffer); }
  function geom(md) {             // encoded mesh -> non-indexed geometry with creased normals (smooth below 32 deg)
    const q = b64(md.v, Int16Array), s = md.q[3], pos = new Float32Array(q.length);
    for (let i = 0; i < q.length; i += 3) { pos[i] = md.q[0] + q[i] * s; pos[i + 1] = md.q[1] + q[i + 1] * s; pos[i + 2] = md.q[2] + q[i + 2] * s; }
    const idx = b64(md.f, md.wide ? Uint32Array : Uint16Array), nf = idx.length / 3, nv = pos.length / 3, cosT = Math.cos(32 * D2R);
    const fn = new Float32Array(nf * 3), fa = new Float32Array(nf);
    for (let f = 0; f < nf; f++) {
      const a = idx[3 * f] * 3, b = idx[3 * f + 1] * 3, c = idx[3 * f + 2] * 3;
      const ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2], vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2];
      let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; fa[f] = l;
      fn[3 * f] = nx / l; fn[3 * f + 1] = ny / l; fn[3 * f + 2] = nz / l;
    }
    const cnt = new Uint32Array(nv + 1); for (let i = 0; i < idx.length; i++) cnt[idx[i] + 1]++; for (let i = 0; i < nv; i++) cnt[i + 1] += cnt[i];
    const adj = new Uint32Array(idx.length), fill = cnt.slice(0, nv); for (let i = 0; i < idx.length; i++) adj[fill[idx[i]]++] = (i / 3) | 0;
    const P = new Float32Array(nf * 9), N = new Float32Array(nf * 9);
    for (let f = 0; f < nf; f++) {
      const fx = fn[3 * f], fy = fn[3 * f + 1], fz = fn[3 * f + 2];
      for (let k = 0; k < 3; k++) {
        const v = idx[3 * f + k], o = 9 * f + 3 * k; P[o] = pos[3 * v]; P[o + 1] = pos[3 * v + 1]; P[o + 2] = pos[3 * v + 2];
        let sx = 0, sy = 0, sz = 0;
        for (let j = cnt[v]; j < cnt[v + 1]; j++) { const g = adj[j], gx = fn[3 * g], gy = fn[3 * g + 1], gz = fn[3 * g + 2]; if (gx * fx + gy * fy + gz * fz >= cosT) { const w = fa[g]; sx += gx * w; sy += gy * w; sz += gz * w; } }
        const l = Math.hypot(sx, sy, sz) || 1; N[o] = sx / l; N[o + 1] = sy / l; N[o + 2] = sz / l;
      }
    }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 3));
    g.computeBoundingBox(); g.computeBoundingSphere(); return g;
  }
  // ---------------------------------------------------------------- renderer, scene
  const host = $('#view');
  const R = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  R.setPixelRatio(Math.min(2, window.devicePixelRatio || 1)); R.outputEncoding = T.sRGBEncoding;
  R.toneMapping = T.ACESFilmicToneMapping; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap; R.shadowMap.autoUpdate = false;
  host.appendChild(R.domElement);
  const scene = new T.Scene();
  const hemi = new T.HemisphereLight(0xffffff, 0x8a94a0, 0.75); scene.add(hemi);
  const key = new T.DirectionalLight(0xffffff, 0.85); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02;
  scene.add(key); scene.add(key.target);
  const fill = new T.DirectionalLight(0xffffff, 0.35); scene.add(fill);
  const groundMat = new T.ShadowMaterial({ opacity: 0.25 });
  const ground = new T.Mesh(new T.PlaneGeometry(1, 1), groundMat); ground.receiveShadow = true; scene.add(ground);
  const cam = new T.PerspectiveCamera(32, 1, 0.1, 1e5); cam.up.set(0, 0, 1);
  const icam = new T.PerspectiveCamera(30, 4 / 3, 0.1, 1e5); icam.up.set(0, 0, 1);
  const ctl = new T.OrbitControls(cam, R.domElement); ctl.enableDamping = false; ctl.screenSpacePanning = true;
  const ghost = new T.MeshStandardMaterial({ color: 0x8b95a1, transparent: true, opacity: 0.34, depthWrite: false, roughness: 0.8 });
  const hiMat = new T.MeshStandardMaterial({ color: new T.Color('#f97316').convertSRGBToLinear(), emissive: new T.Color('#f97316').convertSRGBToLinear(), emissiveIntensity: 0.45, roughness: 0.5 });
  const tabs = {};
  function buildTab(name) {
    if (tabs[name]) return tabs[name];
    const src = D[name], grp = new T.Group(), list = [];
    const box = new T.Box3();
    for (const it of src.items) {
      const g = geom(it.m), metal = it.mat === 'bought' && /steel|bearing|screw|nut|shaft|rod|axle|608|693|pin/i.test(it.matText + ' ' + it.name);
      const mat = new T.MeshStandardMaterial({ color: new T.Color(it.color).convertSRGBToLinear(), roughness: metal ? 0.38 : 0.62, metalness: metal ? 0.5 : 0.04 });
      const mesh = new T.Mesh(g, mat); mesh.castShadow = true; mesh.visible = false; grp.add(mesh);
      list.push({ it, mesh, mat }); box.union(g.boundingBox);
    }
    scene.add(grp);
    return (tabs[name] = { src, grp, list, box, byId: Object.fromEntries(list.map((x, i) => [x.it.id, i])) });
  }
  // ---------------------------------------------------------------- state
  let tab = 'base', sel = 0, shadowDirty = true, dir = new V3(Math.cos(-55 * D2R) * Math.cos(25 * D2R), Math.sin(-55 * D2R) * Math.cos(25 * D2R), Math.sin(25 * D2R));
  const cur = () => tabs[tab];
  function fit(keepDir) {
    const t = cur(), m = t.list[sel].mesh, b = m.geometry.boundingBox, c = b.getCenter(new V3()), r = Math.max(2, b.getSize(new V3()).length() / 2);
    if (keepDir) { const d = cam.position.clone().sub(ctl.target); if (d.lengthSq() > 0) dir = d.normalize(); }
    const asp = Math.max(0.3, host.clientWidth / Math.max(1, host.clientHeight)), vf = cam.fov * D2R / 2, hf = Math.atan(Math.tan(vf) * asp);
    const dist = r / Math.sin(Math.min(vf, hf)) * 1.08;
    ctl.target.copy(c); cam.position.copy(c).addScaledVector(dir, dist); cam.near = dist / 100; cam.far = dist * 40; cam.updateProjectionMatrix(); ctl.update();
    ground.position.set(c.x, c.y, b.min.z - Math.max(0.05, r * 0.01)); ground.scale.set(r * 10, r * 10, 1);
    key.position.set(c.x + r * 1.1, c.y - r * 1.4, c.z + r * 3.2); key.target.position.copy(c);
    const sc = key.shadow.camera; sc.left = sc.bottom = -r * 2.2; sc.right = sc.top = r * 2.2; sc.near = r * 0.2; sc.far = r * 9; sc.updateProjectionMatrix();
    fill.position.set(c.x - r * 2, c.y + r * 1.5, c.z + r);
    shadowDirty = true;
  }
  function render() {
    const t = cur(); if (!t) return;
    const W = host.clientWidth, H = host.clientHeight;
    R.setSize(W, H, false); R.domElement.style.width = W + 'px'; R.domElement.style.height = H + 'px';
    cam.aspect = W / Math.max(1, H); cam.updateProjectionMatrix();
    const dark = matchMedia('(prefers-color-scheme: dark)').matches && root.dataset.theme !== 'light' || root.dataset.theme === 'dark';
    hemi.groundColor.set(dark ? 0x30343a : 0x8a94a0); groundMat.opacity = dark ? 0.45 : 0.25;
    R.setScissorTest(true);
    // main: the part on its own
    for (const [k, tb] of Object.entries(tabs)) tb.grp.visible = k === tab;
    t.list.forEach((x, i) => { x.mesh.visible = i === sel; x.mesh.material = x.mat; x.mesh.castShadow = true; });
    ground.visible = true; scene.background = new T.Color(cssv('--scene') || '#eef1f4');
    R.setViewport(0, 0, W, H); R.setScissor(0, 0, W, H);
    if (shadowDirty) { R.shadowMap.needsUpdate = true; shadowDirty = false; }
    R.render(scene, cam);
    // inset: the whole assembly, this part highlighted, seen from the same direction
    const iw = Math.round(Math.min(260, W * 0.36)), ih = Math.round(iw * 0.72), ix = W - iw - 10, iy = H - ih - 10;
    const ib = $('#insetbox'); ib.style.width = iw + 'px'; ib.style.height = ih + 'px';
    $('#insetlab').style.top = (10 + ih + 4) + 'px';
    t.list.forEach((x, i) => { x.mesh.visible = true; x.mesh.material = i === sel ? hiMat : ghost; x.mesh.castShadow = false; });
    ground.visible = false; scene.background = new T.Color(cssv('--inset') || '#e3e7ec');
    const bc = t.box.getCenter(new V3());
    const d = cam.position.clone().sub(ctl.target).normalize();
    icam.aspect = iw / ih; const tv = Math.tan(icam.fov * D2R / 2), th = tv * icam.aspect;
    // fit the box corners: camera on the line bc + d * dist, looking at bc
    icam.position.copy(bc).addScaledVector(d, 1); icam.lookAt(bc); icam.updateMatrixWorld();
    const inv = icam.matrixWorldInverse; let dist = 0;
    for (let k = 0; k < 8; k++) {
      const q = new V3(k & 1 ? t.box.max.x : t.box.min.x, k & 2 ? t.box.max.y : t.box.min.y, k & 4 ? t.box.max.z : t.box.min.z).applyMatrix4(inv);
      const dz = -q.z - 1;                                         // depth of the corner beyond bc (nearer the camera < 0)
      dist = Math.max(dist, Math.abs(q.x) / th - dz, Math.abs(q.y) / tv - dz);
    }
    dist *= 1.08;
    icam.position.copy(bc).addScaledVector(d, dist); icam.near = dist / 50; icam.far = dist * 10; icam.lookAt(bc); icam.updateProjectionMatrix(); icam.updateMatrixWorld();
    const pc = t.list[sel].mesh.geometry.boundingBox.getCenter(new V3()).project(icam), ring = $('#ring');
    ring.style.left = ((pc.x + 1) / 2 * iw) + 'px'; ring.style.top = ((1 - pc.y) / 2 * ih) + 'px';
    R.setViewport(ix, iy, iw, ih); R.setScissor(ix, iy, iw, ih);
    R.render(scene, icam);
    R.setScissorTest(false);
    t.list.forEach((x, i) => { x.mesh.visible = i === sel; x.mesh.material = x.mat; });
  }
  let pending = false;
  const req = () => { if (!pending) { pending = true; requestAnimationFrame(() => { pending = false; render(); }); } };
  ctl.addEventListener('change', req);
  window.addEventListener('resize', () => { fit(true); req(); });
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', req);
  // ---------------------------------------------------------------- list, card
  const fmtMass = g => g == null ? 'not listed' : g === 0 ? 'counted with the part it belongs to' : g < 1 ? g.toFixed(2) + ' g' : g < 100 ? g.toFixed(1) + ' g' : Math.round(g) + ' g';
  function chip(id) {
    const t = cur(), x = t.list[t.byId[id]]; if (!x) return null;
    const b = document.createElement('button'); b.innerHTML = '<span class="dot" style="background:' + x.it.color + '"></span>'; b.appendChild(document.createTextNode(x.it.name));
    b.onclick = () => select(t.byId[id], true); return b;
  }
  function card() {
    const t = cur(), it = t.list[sel].it;
    $('#pname').textContent = it.name; $('#pcad').textContent = it.cad.length > 1 ? it.id + '_* (' + it.cad.length + ' pieces in the CAD)' : it.cad[0];
    $('#pdesc').textContent = it.desc; $('#pmat').textContent = it.matText;
    $('#psize').textContent = it.size.map(v => v < 10 ? v.toFixed(1) : Math.round(v)).join(' \u00d7 ') + ' mm';
    $('#pmass').textContent = fmtMass(it.mass); $('#pcount').textContent = it.count;
    const pg = $('#pgears'), pt = $('#ptouch'); pg.innerHTML = ''; pt.innerHTML = '';
    for (const id of it.gears) { const c = chip(id); if (c) pg.appendChild(c); }
    for (const id of it.touch) { const c = chip(id); if (c) pt.appendChild(c); }
    $('#gl').style.display = pg.style.display = it.gears.length ? '' : 'none';
    if (!it.touch.length) pt.textContent = 'nothing else (it stands apart)';
    $('#pos').textContent = (sel + 1) + ' of ' + t.list.length;
    document.querySelectorAll('#list .it').forEach(e => e.setAttribute('aria-current', +e.dataset.i === sel ? 'true' : 'false'));
  }
  function buildList() {
    const t = cur(), L = $('#list'); L.innerHTML = '';
    for (const g of t.src.groups) {
      const h = document.createElement('div'); h.className = 'grp'; h.textContent = g.label; h.dataset.g = g.id; L.appendChild(h);
      t.list.forEach((x, i) => {
        if (x.it.group !== g.id) return;
        const b = document.createElement('button'); b.className = 'it'; b.dataset.i = i; b.dataset.g = g.id;
        b.dataset.s = (x.it.name + ' ' + x.it.cad.join(' ') + ' ' + x.it.desc + ' ' + x.it.matText).toLowerCase();
        b.innerHTML = '<span class="dot" style="background:' + x.it.color + '"></span><span class="nm"></span><span class="mt ' + x.it.mat + '">' + x.it.mat + '</span>';
        b.querySelector('.nm').textContent = x.it.name; b.title = x.it.name + ' (' + x.it.cad[0] + ')';
        b.onclick = () => select(i, true); L.appendChild(b);
      });
    }
    filter();
  }
  function filter() {
    const q = $('#q').value.trim().toLowerCase(), t = cur(); let n = 0;
    const shown = {};
    document.querySelectorAll('#list .it').forEach(e => { const ok = !q || e.dataset.s.includes(q); e.style.display = ok ? '' : 'none'; if (ok) { n++; shown[e.dataset.g] = 1; } });
    document.querySelectorAll('#list .grp').forEach(e => { e.style.display = shown[e.dataset.g] ? '' : 'none'; });
    $('#count').textContent = q ? n + ' of ' + t.list.length + ' parts' : t.list.length + ' parts';
  }
  $('#q').addEventListener('input', filter);
  function select(i, keepDir) {
    const t = cur(); sel = (i + t.list.length) % t.list.length; fit(keepDir); card(); req();
    const e = document.querySelector('#list .it[data-i="' + sel + '"]'); if (e && e.style.display !== 'none') e.scrollIntoView({ block: 'nearest' });
    try { history.replaceState(null, '', '#' + tab + '/' + t.list[sel].it.id); } catch (e2) { /* file: or sandbox */ }
  }
  function setTab(name, id) {
    tab = name; buildTab(name);
    document.querySelectorAll('.tabs button').forEach(b => b.setAttribute('aria-selected', b.dataset.tab === name ? 'true' : 'false'));
    buildList(); const t = cur(); select(id != null && t.byId[id] != null ? t.byId[id] : 0, false);
  }
  document.querySelectorAll('.tabs button').forEach(b => b.onclick = () => setTab(b.dataset.tab));
  $('#prev').onclick = () => select(sel - 1, true); $('#next').onclick = () => select(sel + 1, true);
  document.addEventListener('keydown', e => {
    if (e.target.tagName === 'INPUT') return;
    if (e.key === 'ArrowRight') { select(sel + 1, true); e.preventDefault(); } if (e.key === 'ArrowLeft') { select(sel - 1, true); e.preventDefault(); }
  });
  const h = (location.hash || '').slice(1).split('/');
  setTab(D[h[0]] ? h[0] : 'base', h[1]);
  window.GALLERY = { tab: setTab, select: i => select(i, false), find: id => cur().byId[id], count: () => cur().list.length, render };
  window.READY = true;
})();
"""


if __name__ == "__main__":
    sys.exit(main())
