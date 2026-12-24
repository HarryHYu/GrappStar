"""The steps of the 3D building page (tools/build3d.py): words, which parts are new, the way they go in, from where one looks.

A step: t title, x words (a little HTML), new = groups that slide in one after the other, only = show just these (work on the table),
off = parts that are gone from here on, shift = parts drawn apart, v = [azimuth, height, closeness], look = parts to frame, k = build,
test or stop, anim = the machine moving. Left, right, front and rear: standing behind the launcher, looking the way the dart flies."""
from __future__ import annotations

import math

import numpy as np

from cad.lib import tf


def step(t, x, new=(), **kw):
    return dict(t=t, x=x, new=list(new), **{k: v for k, v in kw.items() if v is not None})


def chapters(L, T, St, grp, mat):
    A, D, W, P, R, r, S = (L[k] for k in ("A", "D", "W", "P", "R", "r", "S"))
    W0 = L["W0"]

    def frames(states, crank=None, extra=None):
        """Matrices of everything that moves over the states."""
        raw = {}
        s0 = None
        for i, s in enumerate(states):
            w = A.world(s)
            m = {k: w[k] for k in St.items if k in w}
            if crank:
                if s0 is None:
                    s0 = tf.inv(w[crank["with"]])
                turn = tf.mul(w[crank["with"]], s0)
                for k, M in crank["parts"].items():
                    m[k] = tf.mul(turn, M)
            if extra:
                m.update(extra(i, s, w))
            for k, M in m.items():
                raw.setdefault(k, []).append([round(float(x), 3) for x in np.asarray(M)[:3, :4].reshape(-1)])
        return {k: v for k, v in raw.items() if any(q != v[0] for q in v)}

    # ---- the motion of a draw and a shot by hand (cock and sleeve angles as in params.TIMELINE)
    tl = [x for x in P.TIMELINE]
    cock = [(0.0, 0.0)] + [(x[3]["cock"], x[3]["sleeve_deg"]) for x in tl if x[0] == "cock"]
    cs, ss = [c for c, _ in cock], [s for _, s in cock]
    n_draw = 60
    draw = []
    for i in range(n_draw + 1):
        c = cs[-1] * i / n_draw
        sl = float(np.interp(c, cs, ss))
        draw.append(dict(cock=c, sleeve_deg=sl, wiper_deg=sl + 36.0, clutch=0.0, winch_deg=0.0))
    s_end = ss[-1]
    cf = cs[-1]
    fire = []
    for i in range(1, 13):                                           # the last bit of the draw and the release
        c = cf - (cf - 0.42 * cf) * i / 12.0
        fire.append(dict(phase="fire", cock=c, sleeve_deg=s_end + 24.0 * i / 12.0, wiper_deg=s_end + 24.0 * i / 12.0 + 36.0, clutch=0.0, winch_deg=0.0))
    for i in range(1, 7):                                            # the sled flies
        fire.append(dict(phase="fire", cock=0.42 * cf * (1 - i / 6.0), sleeve_deg=s_end + 24.0 + i, wiper_deg=s_end + 60.0 + i, clutch=0.0, winch_deg=0.0))
    hand = dict(crank={"with": "launch_sleeve", "parts": {"crank": L["CR"](L["th0"]), "ext": L["EX"](0.0)}})
    PINS = [k for k in St.items if k.startswith("launch_pin")]
    shot = draw + fire
    # the dart (or dummy) rides on the sled, then flies on along the rail
    lead = tf.inv(A.world(shot[0])["launch_carriage"])

    def rides(ids):
        base = {k: np.asarray(St.items[k]["m"]).reshape(3, 4) for k in ids}
        base = {k: np.vstack([m, [0, 0, 0, 1]]) for k, m in base.items()}

        def f(i, s, w):
            over = max(0, i - (len(shot) - 1))
            M = tf.mul(w["launch_carriage"], lead)
            u = np.array(r(1, 0, 0)) * 52.0 * over - np.array([0, 0, 0.35 * over ** 2])
            return {k: tf.mul(tf.T(*u), M, m) for k, m in base.items()}
        return f
    fly = shot + [shot[-1]] * 16

    # ---- the winch: collar in and out
    ph = W.phases(P)["s"]
    turn = 360.0 * W.TRAVEL / W.LEAD
    win = []
    c0 = ph - turn                                                    # the collar's angle while it only slides: shaft angle + 360 slide / LEAD
    wst = lambda cl, sh: dict(clutch=cl, wiper_deg=sh / W.RATIO)
    for i in range(16):                                               # in: the shaft screws the collar into the drum's teeth
        win.append(wst(i / 15.0, -turn * i / 15.0))
    ang = -turn
    for i in range(1, 31):                                            # the drum turns along
        win.append(wst(1.0, ang - 8.0 * i))
    ang -= 240.0
    end = ang
    for i in range(1, 16):                                            # back: the collar walks out
        win.append(wst(1.0 - i / 15.0, end + turn * i / 15.0))
    for i in range(1, 16):                                            # the shaft turns on, the drum stands
        win.append(wst(0.0, end + turn + 8.0 * i))
    # winch frame flat on the table: rail frame. The drum follows the collar only while the teeth hold it
    IR = tf.inv(R)
    drum_out = {}
    held, wrow = None, []
    for s in win:
        w = A.world(s)
        M = w["winch_collar"] if s["clutch"] > W.ENGAGE_FROM else None
        if M is None:
            Md = held if held is not None else A.world(dict(s, clutch=1.0))["winch_drum"]
        else:
            Md = w["winch_drum"]
        held = Md
        wrow.append((w, Md))
    WP = ["winch_frame", "winch_finger_drum", "winch_finger_collar", "winch_collar", "winch_drum", "winch_shaft", "winch_bushing"]
    flat = {}
    for k in WP:
        flat[k] = tf.mul(IR, wrow[0][1] if k == "winch_drum" else W0[k])
    s0 = tf.inv(wrow[0][0]["winch_shaft"])
    wm = {k: [] for k in ("winch_collar", "winch_drum", "winch_shaft", "crank_w")}
    crw = np.vstack([np.asarray(St.items["crank_w"]["m"]).reshape(3, 4), [0, 0, 0, 1]])
    for w, Md in wrow:
        for k in wm:
            M = Md if k == "winch_drum" else tf.mul(w["winch_shaft"], s0, crw) if k == "crank_w" else w[k]
            wm[k].append([round(float(x), 3) for x in np.asarray(tf.mul(IR, M))[:3, :4].reshape(-1)])

    def frame_of(ids, M, tag):
        """Copies of items in another frame (the winch flat on the table)."""
        out = []
        for k in ids:
            m = np.vstack([np.asarray(St.items[k]["m"]).reshape(3, 4), [0, 0, 0, 1]])
            St.items[tag + k] = dict(St.items[k], m=mat(flat[k] if k in flat else tf.mul(M, m)))
            out.append(tag + k)
        return out
    w_ = lambda *ids: frame_of(ids, IR, "w:")
    fingers = w_("winch_finger_drum", "winch_finger_collar")
    fs = w_(S["soft finger drum"], S["soft finger collar"]) if "soft finger drum" in S else w_(*[v for k, v in S.items() if k.startswith("soft finger")])
    wall = w_("winch_frame", "winch_drum", "winch_collar", "winch_shaft", "winch_bushing", "crank_w", S["bushing"])
    w = lambda k: "w:" + k
    winch = dict(id="winch", t="Winch", s="Pulls the line in, and lets it run out freely when the dart flies.",
                 need=["3 screws M3 x 8", "the dart's rope, 9 m", "vaseline, a thick glove", "the parts of print files 1a and 1b, and the soft parts"], steps=[
        step("Two soft fingers", "They look the same and are the same. Each foot goes flat on the inside of the front wall, <b>1 screw each</b>, straight into the plastic (stick it on the key with a dab of vaseline). One will rub on the drum's rim, the other on the collar, so neither turns by itself.",
             [grp(*fingers, path=[(-70, 0, 40), (-22, 0, 0)], label="soft fingers"), grp(*fs, path=[(-45, 0, 0)], label="1 screw each")], on=[w("winch_frame")], v=[-150, 34, 1.0], look=[w("winch_frame")]),
        step("Tie the rope into the drum", "Push the rope's end from the drum's groove through the small hole into the big hole. Tie one figure of eight, pull it tight, and pull it back until it sits in its pocket. <b>Nothing may stick out into the big hole.</b>",
             [grp(w("winch_drum"), path=[(0, 0, 0.001)], label="drum")], only=[], v=[-128, 24, 1.0]),
        step("Vaseline", "A thin film on the shaft's coarse screw, on <b>the ring at the end of that screw</b> (dry, the collar can jam there) and on its round parts. <b>None on the soft fingers</b> or where they rub: they need the friction.",
             [grp(w("winch_shaft"), path=[(0, 0, 0.001)], label="winch shaft")], only=[], v=[-128, 24, 1.0]),
        step("Drum and collar into the frame", "Both into the <b>wide</b> space, side by side, teeth to teeth. The drum next to the wall with the big round opening, the collar on the side where the crank will be. The narrow space stays empty.",
             [grp(w("winch_drum"), path=[(0, 0, 75)], label="drum"), grp(w("winch_collar"), path=[(0, 0, 75)], label="collar")], off=[w("winch_shaft")], v=[-128, 40, 1.0], look=[w("winch_frame")]),
        step("Shaft", "In through the big round opening, <b>six-sided end first</b>. Through the drum, then turn it so the collar climbs onto the coarse screw, then on through both walls until the six-sided end sticks out.",
             [grp(w("winch_shaft"), path=[(0, 185, 0)], label="winch shaft")], v=[-140, 34, 0.8], look=[w("winch_frame"), w("winch_shaft")]),
        step("Round bearing plate", "Over the thick end of the shaft, its small peg into the hole in the wall. <b>1 screw</b>, straight into the plastic. Stop when the head touches.",
             [grp(w("winch_bushing"), path=[(0, 70, 0)], label="round bearing plate"), grp(w(S["bushing"]), path=[(0, 45, 0)], label="screw")], v=[128, 30, 0.9], look=[w("winch_frame")]),
        step("Hand crank", "Onto the six-sided end. Turn it slowly. Nothing may scrape.", [grp(w("crank_w"), path=[(0, -60, 0)], label="hand crank")], v=[-128, 26, 0.8], look=[w("winch_frame"), w("crank_w")]),
        step("Test: in and out", "Look at the crank from its side. <b>Counter-clockwise:</b> after about a seventh of a turn the collar has walked into the drum, and the drum turns along. <b>Clockwise:</b> it walks out again and the drum stands still. Do it 30 times, slowly and fast. It must work every time.",
             k="test", anim=dict(m={w(k): v for k, v in wm.items()}, fps=16), v=[-120, 40, 1.05], look=[w("winch_frame")]),
        step("Test: does the drum run freely?", "Collar out, 1 m of rope on the drum. Hold the frame up with its front wall (the one with the two screw holes) pointing <b>down</b>, so the rope hangs straight down. <ul><li>120 g on the rope: it pulls the rope off slowly</li><li>30 g: nothing moves</li></ul>Then a quick jerk: no loose loops may jump off.",
             k="test", v=[-60, 12, 1.0], look=[w("winch_frame")]),
        step("Test: pull", "Wind on 5 m of rope with the glove, turn next to turn. Then screw the frame to the end of a board, lead the rope over the far end and lift a full 2 litre bottle 20 cm, three times. No cracking, no jumping teeth.<br><br>Then ten times: bottle down, a seventh of a turn clockwise, spin the drum with a finger. It must be free every time. If not: more vaseline.<br><br><b>Never let go of the crank while the bottle hangs: it spins back.</b>",
             k="test", v=[-62, 24, 0.9], look=[w("winch_frame"), w("crank_w")])])

    # ------------------------------------------------------------------------------------------ launcher
    RAIL = ["launch_rail_rear", "launch_rail_front"]
    WALL = ["winch_frame", "winch_finger_drum", "winch_finger_collar", "winch_collar", "winch_drum", "winch_shaft", "winch_bushing", S["bushing"]] + [v for k, v in S.items() if k.startswith("soft finger")]
    left = [S[k] for k in S if k.startswith("rail screw") and k.endswith("side 1")]
    right = [S[k] for k in S if k.startswith("rail screw") and k.endswith("side -1")]
    ir = [S[k] for k in S if k.startswith("i rail")]
    iy = [S[k] for k in S if k.startswith("i yoke")]
    sy = [S[k] for k in S if k.startswith("yoke ")]
    rear = [S[k] for k in S if k.startswith("winch frame")]
    feet = [S[k] for k in S if k.startswith("launcher foot")]
    bump = [S[k] for k in S if k.startswith("bumper")]
    axle = [S[k] for k in S if k.startswith("gear axle")]
    i_rear = [S[k] for k in S if k.startswith("i rear")]
    i_foot = [S[k] for k in S if k.startswith("i foot")]
    pin = lambda a, b: S[f"spring pin {a} side {b:+d}"]
    spr = lambda s: [k for k in St.items if k.startswith(f"launch_spring_{s}_")]
    up = r(0, 0, 1)
    Rv = lambda *v: r(*v)
    launcher_all = RAIL + ["launch_side_l", "launch_side_r", "launch_big_gear", "launch_backstop", "launch_key_backstop", "launch_drive_gear", "launch_sprag", "launch_key_sprag", "launch_gear_stub", "launch_sleeve", "launch_spacer_big", "launch_spacer_drive",
                           "launch_carriage", "launch_carriage_yoke", "launch_bumper_l", "launch_bumper_r", "launch_winch_key_l", "launch_winch_key_r"] + left + right + ir + iy + sy + rear + bump + axle + i_rear + WALL
    ub = -(D.L(P)["u_c_home"] - 0.0)
    pose = lambda st, ids: {k: mat(A.world(st)[k]) for k in ids}
    moved = ["launch_carriage", "launch_carriage_yoke", "launch_big_gear", "launch_backstop", "launch_key_backstop", "launch_drive_gear", "launch_sprag", "launch_key_sprag", "launch_sleeve"]
    back = dict(cock=0.955, sleeve_deg=float(np.interp(0.955, cs, ss)), wiper_deg=0.0, clutch=0.0)
    wb = A.world(back)
    delta = tf.mul(wb["launch_carriage"], tf.inv(W0["launch_carriage"]))
    ride = {k: mat(tf.mul(delta, np.vstack([np.asarray(St.items[k]["m"]).reshape(3, 4), [0, 0, 0, 1]]))) for k in sy + iy}
    tn = tf.mul(wb["launch_sleeve"], tf.inv(W0["launch_sleeve"]))
    back_m = {**{k: mat(wb[k]) for k in moved}, **ride, "crank": mat(tf.mul(tn, L["CR"](L["th0"]))), "ext": mat(tf.mul(tn, L["EX"](0.0)))}
    sled_scr = rides(sy + iy)
    hand_frames = frames(shot, extra=sled_scr, **hand)
    fly_frames = frames(fly, extra=lambda i, s, w: {**sled_scr(min(i, len(shot) - 1), s, w), **rides(["dummy"])(i, s, w)}, **hand)
    foot_r = next(S[k] for k in S if k.startswith("launcher foot") and L["seats"][S[k]][0][1] < L["n"]["Y0"])          # the right foot is screwed to the big tile: the stand for the first steps
    stand_ = ["frame_deck_1", next(k for k in i_foot if L["seats"][k][0][1] < L["n"]["Y0"])]
    add_ = lambda a, b: tuple(p + q for p, q in zip(a, b))
    launch = dict(id="launcher", t="Launcher", s="Springs pull a sled along a rail. A gear with a gap in its teeth draws it back and lets it go.",
                  need=["26 screws M3 x 8, 12 brass inserts", "the two steel one-way bearings (47 mm wide)", "the finished winch and its hand crank", "soldering iron, vaseline, pliers, safety glasses", "the seven plates by hand and the soft parts printed"], steps=[
        step("Brass inserts", "Melt them in slowly and straight, level with the surface. Iron at 220 C for PLA, 280 C for the black plastic.<ul><li><b>4</b> into the LEFT side of the two rails</li><li><b>2</b> into the rear end of the rear rail</li><li><b>4</b> into the bottom of the wide fork (the yoke)</li><li><b>1</b> into each of the two deck tiles, just behind its low step</li></ul>The rails' right side has smaller holes: no inserts there.",
             [grp(*ir, path=[r(0, 45, 0)], label="4 in the left side"), grp(*i_rear, path=[r(-45, 0, 0)], label="2 in the rear end"), grp(*iy, path=[r(0, 0, -45)], label="4 in the yoke")],
             on=RAIL + ["launch_carriage_yoke"], shift={k: r(-20, 0, 95) for k in ["launch_carriage_yoke"] + iy}, v=[118, 6, 0.92], look=RAIL + ["launch_carriage_yoke"]),
        step("Bearings into the gears", "A small <b>loose key</b> joins each bearing to its gear. Hold its wide nose to the slot on the bearing's outside. It goes in: use that side. It does not: turn the key round. Put the key into the gear's pocket from inside, the right nose to the middle, then push the bearing in, its slot over the nose. For the springs: the strong black keys.<br><br>Each bearing grips one way only. Look at the open side with the bearing and hold the gear still:<ul><li><b>Drive gear:</b> the inner ring grips when you turn it clockwise.</li><li><b>Big gear:</b> it slips clockwise and grips counter-clockwise.</li></ul>Wrong way round? Drive gear: push it out from behind with your thumbs. Big gear: nothing can push from behind, knock it flat, open side down, on a folded towel until the bearing drops out. Then the other way up.",
             [grp("launch_key_backstop", "launch_key_sprag", path=[(0, -40, 0)], label="keys"), grp("launch_backstop", path=[(0, -60, 0)], label="bearing"), grp("launch_sprag", path=[(0, -60, 0)], label="bearing")], only=["launch_big_gear", "launch_drive_gear"], off=["launch_carriage_yoke", *iy, *RAIL, *ir, *i_rear],
             shift={"launch_drive_gear": (55, 0, 0), "launch_sprag": (55, 0, 0), "launch_key_sprag": (55, 0, 0)}, v=[-62, 22, 0.95], look=["launch_big_gear", "launch_drive_gear"]),
        step("Right side plate and rails", "The big deck tile alone is your stand. No tile yet? Two piles of heavy books hold the plate upright: right up to 14 cm high, left only 8 cm, the gears pass over it. The left pile goes away before the left plate comes. With the tile: slide the foot of the right side plate (the one with the big <b>square</b> hole) back under the bridge, lower its front behind the low step, <b>1 screw</b>. Now it stands by itself.<br><br>Hold the rear rail against it, square lugs in the square holes, <b>2 screws</b> from outside. Then the front rail (the one with the two ears) in the same way, <b>2 screws</b>. They cut their own thread, so turn slowly and stop when the head touches.",
             [grp("launch_side_r", path=[(22, 0, 90), (22, 0, 1), (0, 0, 1)], label="right side plate"), grp(foot_r, path=[(0, 0, 50)], label="1 screw"), grp("launch_rail_rear", *i_rear, *[k for k in ir if "rail -" in k or k.endswith("rail 6")], path=[(0, 110, 0)], label="rear rail"), grp(*[k for k in right if "rail -" in k or "u -" in k or "u 6 " in k], path=[(0, -60, 0)], label="2 screws"), grp("launch_rail_front", *[k for k in ir if not ("rail -" in k or k.endswith("rail 6"))], path=[(0, 110, 0)], label="front rail"),
              grp(*[k for k in right if not ("u -" in k or "u 6 " in k)], path=[(0, -60, 0)], label="2 screws")], on=stand_, only=stand_, v=[52, 26, 0.9], look=RAIL + ["launch_side_r"]),
        step("Big gear and its axle", "Hold the big gear in the slot under the rail, <b>bearing towards the right side plate</b>. Push the axle in from outside: square into the plate, rib into the bearing's slot. <b>2 screws</b> through its round flange. Never leave these out: this axle carries the brake that holds the drawn springs.<br><br>Seen from the left, the gear now turns <b>clockwise only</b>.",
             [grp("launch_big_gear", "launch_backstop", "launch_key_backstop", path=[(0, 90, -40), (0, 0, -40)], label="big gear"), grp("launch_gear_stub", path=[(0, -110, 0)], label="gear axle"), grp(*axle, path=[(0, -60, 0)], label="2 screws")],
             off=["launch_drive_gear", "launch_sprag", "launch_key_sprag"], v=[30, 14, 1.0], look=["launch_side_r"]),
        step("Drive gear and sleeve", "Its slot is just behind the big gear, <b>bearing towards the right side plate</b> again. Bring it up a little further back than its place, then push it forward into the teeth of the big gear. Push the launch sleeve in from outside, its rib in the bearing's slot, until its cup is close to the plate. Turn the big gear until its long gap without teeth looks up into the rail.",
             [grp("launch_drive_gear", "launch_sprag", "launch_key_sprag", path=[add_((0, 90, -45), r(-7, 0, 0)), add_((0, 0, -45), r(-7, 0, 0)), r(-7, 0, 0)], label="drive gear"), grp("launch_sleeve", path=[(0, -130, 0)], label="launch sleeve")], v=[30, 10, 1.0], look=["launch_side_r"]),
        step("Rings and left side plate", "Plain ring onto the axle. Ring with the nose onto the sleeve, <b>nose first</b>. Left side plate over both ends, <b>4 screws</b> into the brass.<br><br>The sleeve must turn freely one way and take the gears along the other way. Stiff? Loosen all 8 screws and tighten them evenly.<br><br>Then take the screw out of the foot, slide the launcher forward and lift it off the tile: it stands on its own two feet.",
             [grp("launch_spacer_big", path=[(0, 60, 0)], label="plain ring"), grp("launch_spacer_drive", path=[(0, 60, 0)], label="ring with a nose"), grp("launch_side_l", path=[(0, 120, 0)], label="left side plate"), grp(*left, path=[(0, 60, 0)], label="4 screws")],
             v=[52, 20, 0.9], look=RAIL + ["launch_side_l"]),
        step("Two soft bumpers", "<b>Before the sled goes in:</b> onto the square pegs of the front rail's two ears, <b>1 screw each</b> from outside.",
             [grp("launch_bumper_l", "launch_bumper_r", path=[r(-70, 0, 0)], label="soft bumpers"), grp(bump[0], path=[(0, 45, 0)], label="screw"), grp(bump[1], path=[(0, -45, 0)], label="screw")], off=[*stand_, foot_r], v=[48, 30, 1.1], look=["launch_rail_front"]),
        step("Yoke onto the sled", "On the table. The wide fork goes on the long sled, its tongue into the slot. <b>4 screws</b> from below. Then a thin film of vaseline on the sled's two running strips.",
             [grp("launch_carriage_yoke", *iy, path=[r(0, 0, 60)], label="yoke"), grp(*sy, path=[r(0, 0, -45)], label="4 screws")], only=["launch_carriage"], v=[60, 8, 0.95], look=["launch_carriage", "launch_carriage_yoke"]),
        step("Sled into the rail", "In from the <b>rear</b> end, round nose first, teeth down, all the way to the front. The bumpers press it back about 3 mm. That's on purpose: the gear's first tooth then always finds its gap.<br><br>A strip of strong tape from the yoke to one of the ears holds it there until the winch is on.",
             [grp("launch_carriage", "launch_carriage_yoke", *sy, *iy, path=[r(-330, 0, 0)], label="sled with yoke")], v=[62, 24, 0.75], look=RAIL + ["launch_side_l"]),
        step("Winch onto the rear end", "Two square blocks into the two pockets of the <b>winch</b>, not of the rail (there they fall out), each with a dab of vaseline. Hold the winch with these pockets looking up, <b>its six-sided shaft to the right</b>, and push it onto the rail's rear end. <b>2 screws</b> from behind, long arm of the key in the screw. The holes are deep: stick each screw on the key with a dab of vaseline.<br><br>Holes don't line up? It's upside down. Now the sled can't slide out at the back: tape off.",
             [grp(*WALL, "launch_winch_key_l", "launch_winch_key_r", path=[r(-90, 0, 0)], label="winch with the two blocks"), grp(*rear, path=[r(-60, 0, 0)], label="2 screws")], v=[140, 24, 0.95], look=["launch_rail_rear", "winch_frame"]),
        step("Deck", "Slide the two deck tiles together from above. The big one is the right side, the small one the left, the two low steps are at the front. If you use a board, screw them down now, the four holes round the two bridges first.",
             [grp("frame_deck_1", *i_foot, path=[(0, 0, 0.001)], label="big deck tile"), grp("frame_deck_2", path=[(0, 0, 60)], label="small deck tile")], only=[], v=[52, 34, 0.9]),
        step("Launcher onto the deck", "Lift its nose a finger's width, slide both feet back under the two bridges until they stop, lower the nose. The feet drop behind the two low steps. Press the nose down hard: the rear must not lift. It does? Packing tape on top of the feet's rear tabs, layer by layer, until they only just go under. Then <b>1 screw</b> at the front of each foot.",
             [grp(*launcher_all, path=[(22, 0, 90), (22, 0, 1), (0, 0, 1)], label="launcher"), grp(*feet, path=[(0, 0, 50)], label="1 screw each")], v=[44, 24, 0.8], look=["frame_deck_1", "launch_side_l", "launch_rail_front"]),
        step("Hand crank", "Extension onto the six-sided end on the left, <b>1 screw</b> from the side. Then the crank onto the extension, <b>1 screw</b>. Turn the parts until the two holes line up.",
             [grp("ext", path=[(0, 80, 0)], label="extension"), grp(*[S[k] for k in ("ext screw",) if k in S], path=[_out(L, S.get("ext screw"), 45)], label="screw"),
              grp("crank", path=[(0, 80, 0)], label="hand crank"), grp(*[S[k] for k in ("crank screw",) if k in S], path=[_out(L, S.get("crank screw"), 45)], label="screw")], v=[62, 22, 0.8], look=["frame_deck_1", "launch_side_l", "crank"]),
        step("Test: does the sled slide?", "Push it up and down with a finger. Let go: it slides to the rear by its own weight, over the whole length.<br><br>Tight in the middle, where the two rails meet? Put the sled across that joint, loosen all 8 screws of the side plates half a turn, move the sled to and fro, tighten them evenly.", k="test", v=[60, 26, 0.85], look=RAIL),
        step("Test: draw and let go, no springs", "Hold the yoke at the front against the bumpers with one finger from behind. Turn the crank <b>counter-clockwise</b> (seen from the left). The teeth take the sled: let it go.<ul><li>Let go of the crank half way: nothing may move.</li><li>Turn the crank back: it turns free, the sled stays.</li><li>After a little more than one turn the sled comes free.</li></ul>Without springs it stays at the rear. Push it back to the front by hand. Do it ten times.",
             k="test", anim=dict(m=hand_frames, fps=20, stop=len(draw)), v=[72, 16, 0.85], look=RAIL + ["launch_side_l"]),
        step("The red bar", "Two lines are cut into the left edge of the rail, with the word BAR between them. Yoke's front edge between the lines: push the red bar from the left through the <b>rear window</b> of the rail, right in front of the yoke. Let go: it slides back 3 mm and hooks itself.<br><br>Rule: always the window <b>just in front of the yoke</b>. No window free there: no hand goes near.",
             [grp("bar", path=[(0, 130, 0)], label="red safety bar")], pose=back_m, v=[80, 34, 1.0], look=["launch_rail_rear"]),
        step("Stop here before the springs", "Everything up to here works without springs.<ul><li>In New South Wales nobody has checked yet whether this launcher needs a licence. An adult asks the police Firearms Registry in writing and waits for the answer.</li><li><b>No spring on the plain plastic parts.</b> First change the sled, the yoke, the four pins, the gear axle, the sleeve and the winch's shaft and collar to the strong black ones (BOOK_3 says how).</li><li>Three springs hold about as much energy as a hammer blow. <b>Safety glasses for everybody</b> from the first spring on.</li><li>Nobody in front of the launcher, ever, also not when the red bar is in.</li><li>An adult is with you for every shot.</li></ul>",
             k="stop", off=["bar"], v=[50, 20, 0.8], look=["frame_deck_1", "launch_rail_front"]),
        step("First spring, right side", "Sled at the <b>front</b>. Without a spring the sled slides back by itself, so somebody holds the yoke against the bumpers.<br><br>One loop into the front slot of the rail, pin through from outside until its flat plate touches, <b>1 screw</b> from above right behind the plate. Glove on, pull the other loop back to the yoke with pliers (about 1 kg), pin and screw the same way.<br><br>Then a loose loop of thin rope through the whole spring and round both pins: it catches the pieces if the steel ever breaks.",
             [grp(*spr("r"), path=[(0, -60, 20)], label="spring"), grp("launch_pin_gate_r", "launch_pin_yoke_r", path=[(0, -110, 0)], label="spring pins"), grp(pin("front rail", -1), pin("yoke", -1), path=[r(0, 0, 45)], label="1 screw each")],
             v=[-62, 24, 1.0], look=["launch_rail_front", "launch_spring_r_2"]),
        step("Second and third spring", "<b>Only after five good shots with one spring.</b> The second spring goes on the left in the same way. A third goes on the right again, outside the first, on the same two pins: take the pins out, hang both loops in, push each pin through both.",
             [grp(*spr("l"), path=[(0, 60, 20)], label="second spring"), grp("launch_pin_gate_l", "launch_pin_yoke_l", path=[(0, 110, 0)], label="pins"), grp(pin("front rail", 1), pin("yoke", 1), path=[r(0, 0, 45)], label="1 screw each"), grp(*spr("m"), path=[(0, -70, 20)], label="third spring")],
             v=[35, 34, 0.95], look=["launch_rail_front", "launch_spring_r_2"]),
        step("A shot by hand", "20 m free in front and 5 m to each side, nobody in it, everybody behind you. Weight on the rear of the deck. Dummy in the half pipe, flat end against the yoke. A thick board between the springs and your face.<br><br>Before the very first shot do the <b>10 minute test</b> (BOOK_3): drawn to the first line, red bar in, everybody back.<br><br>Stand on the left behind the crank. Handle to the front (it runs free that way), <b>push it down</b>, bring it up at the front, push down again. Each push moves the dummy back about 5 cm. The fourth push ends near the first line. <b>In the fifth it flies.</b> The only way to relax drawn springs is to shoot the dummy, so never draw when you can't shoot.",
             [grp("dummy", path=[r(0, 0, 110)], label="dummy dart")], k="stop", off=spr("l") + spr("m") + spr("r") + [pin(a, b) for a in ("front rail", "yoke") for b in (1, -1)] + PINS,
             anim=dict(m=fly_frames, fps=20, stop=len(draw)), v=[78, 14, 0.7], look=RAIL + ["launch_side_l", "crank"])])

    # ------------------------------------------------------------------------------------------ the motor on the table
    cov = [S[k] for k in S if k.startswith("i cover")]
    pl = [S[k] for k in S if k.startswith("plate ")]
    GB = ["motor_gearbox", "motor_white_wheel", "motor_wheel_pin"]
    motor = dict(id="motor", t="Motor", s="Joins your wiper motor's white wheel to the machine. These parts wait for photos of your motor: the shapes here are still guesses.",
                 need=["photos of the open motor first (the sheet of the measuring card says how)", "3 screws M3 x 8, 3 brass inserts, the small screws of the old steel cover", "plain 1.75 mm PLA filament, vaseline"], steps=[
        step("Your motor, open", "Steel cover off, grease wiped off the top edge. The white wheel looks at you. Unplugged.", [grp(*GB, path=[(0, 0, 0.001)], label="your motor")], v=[62, 30, 1.0]),
        step("Three inserts into the new cover", "Into the front face, the one without the big round hollow. Flush with the face.", [grp(*cov, path=[(0, 45, 0)], label="3 inserts")], only=["motor_cover"], v=[62, 24, 1.0], look=["motor_cover"]),
        step("Drive disc onto the white wheel", "The pin in the middle of the wheel goes into the middle hole, the second pin into the slot beside it. It must lie flat. Fresh grease on the teeth first.<br><br>The second pin is loose or missing? Then the disc needs 4 screws more (HOW_TO_BUILD_2 says how).",
             [grp("motor_disc", path=[(0, 60, 0)], label="drive disc")], off=["motor_cover"] + cov, v=[62, 28, 1.05], look=["motor_gearbox"]),
        step("Loose ring and shaft", "The disc's two blocks go into the ring's two slots. The shaft's two slots go over the ring's two blocks. Vaseline on everything that slides. The ring lets the wheel wobble without jamming the shaft.",
             [grp("motor_puck", path=[(0, 60, 0)], label="loose ring"), grp("motor_shaft", path=[(0, 80, 0)], label="motor shaft")], v=[62, 24, 1.0], look=["motor_gearbox"]),
        step("Printed cover", "Over the shaft, down onto the gearbox. It lies on the edge all round without being pressed. Then the old cover screws back, a little at a time. The holes are deep: stick each screw on the tool with a dab of vaseline.<br><br>The shaft must still move up and down between 0.3 and 1 mm. More: a thin ring under it. Nothing moves: don't switch on.",
             [grp("motor_cover", *cov, path=[(0, 90, 0)], label="printed cover")], v=[62, 24, 1.0], look=["motor_gearbox"]),
        step("Motor plate", "Over the shaft onto the cover, foot down. Look at the end of the shaft: the long can must point to the <b>right</b>. <b>3 screws</b> into the brass.", [grp("motor_plate", path=[(0, 90, 0)], label="motor plate"), grp(*pl, path=[(0, 50, 0)], label="3 screws")], v=[62, 14, 0.95], look=["motor_plate", "motor_gearbox"]),
        step("First power, then the strength test", "<b>This motor doesn't stop for a finger.</b> Nobody touches it while the battery is connected.<br><br>Screw the foot to a board, hands away. Battery on for one second, through the fuse: the shaft turns evenly.<br><br>Then the test arm on the shaft, pressing on a kitchen scale (HOW_TO_BUILD_2 has the picture). 2.2 kg or more: strong enough for three springs.", k="test", v=[62, 14, 0.95], look=["motor_plate", "motor_gearbox"])])

    # ------------------------------------------------------------------------------------------ everything together
    i_st = [S[k] for k in S if k.startswith("i stand") or k.startswith("i motor")]
    st_s = [S[k] for k in S if k.startswith("gear stand")]
    bar_s = [S[k] for k in S if k.startswith("gear bar")]
    mot_s = [S[k] for k in S if k.startswith("motor foot")]
    lev = lambda nm: [S[f"lever {nm}, foot"], S[f"lever {nm}, contact"]]
    IDL = ["winch_idler_1", "winch_idler_2", "winch_idler_3"]
    UNIT = GB + ["motor_disc", "motor_puck", "motor_shaft", "motor_cover", "motor_plate", "motor_pinion", "drum_coupler", "drum_shaft"] + cov + pl
    EL = ["frame_pcb_esp32", "frame_pcb_bts7960", "frame_perfboard", "frame_fuse_20a", "frame_ebay_esp_clamp"]
    base_on = ["frame_deck_1", "frame_deck_2"] + launcher_all + feet + i_foot
    full = dict(crank={"with": "drum_shaft", "parts": {"crank": L["CR"](L["th0"]), "ext": L["EX"](0.0)}})
    dr2 = [dict(s, clutch=0.0) for s in draw]
    turn_frames = frames(dr2[:46], extra=sled_scr, **full)
    ov = r(0, 0, 0)
    allt = dict(id="motorside", t="Motor side", s="The motor does what your hand did: one way it draws and shoots, the other way it winds the rope.",
                need=["21 screws M3 x 8, 4 brass inserts", "the finished launcher and motor", "vaseline, two cable ties, wire", "the four plates of the motor side printed; springs OFF, sled at the front, crank off"], steps=[
        step("Four inserts into the deck", "Into the four wider holes on the right half of the deck: 2 for the gear stand, 2 for the motor's foot.", [grp(*i_st, path=[(0, 0, 45)], label="4 inserts")], on=base_on, v=[-52, 34, 0.85], look=["frame_deck_1"]),
        step("Gear stand", "Between the low ridges on the deck, <b>2 screws</b>.<br><br><b>Do this now, you can't reach it later:</b> wind a bare wire once round one more screw and turn it down into the small step on the stand's front tower. It belongs to the third contact lever.", [grp("winch_bracket", path=[(0, -110, 4), (0, 0, 4)], label="gear stand"), grp(*st_s, path=[(0, 0, 45)], label="2 screws")], v=[-128, 22, 0.85], look=["frame_deck_1", "winch_bracket"]),
        step("Winch gear", "Onto the six-sided end of the winch's shaft, smooth hub outward, <b>1 screw</b> from the side through its hub.", [grp("winch_gear", path=[(0, -70, 0)], label="winch gear"), grp(S["winch gear hub"], path=[_out(L, S["winch gear hub"], 45)], label="screw")], v=[-128, 24, 1.05], look=["winch_frame", "winch_gear"]),
        step("Three gears and the long bar", "<b>Plenty of vaseline</b> on the three round posts: dry, they eat nearly half of the motor's force. One gear on each post, the three are the same. The long bar over the ends of the posts and round the hub of the winch gear, <b>2 screws</b>.<br><br>The bar doesn't want to go on? Never force it: loosen the stand's 2 screws and the 4 screws of the rear rail, put the bar on, tighten the rail, then the stand. Every pair of gears must rattle a tiny bit.",
             [grp(*IDL, path=[(0, -70, 0)], label="three gears"), grp("winch_idler_bar", path=[(0, -80, 0)], label="long bar"), grp(*bar_s, path=[(0, -50, 0)], label="2 screws")], v=[-122, 18, 0.95], look=["winch_bracket", "winch_gear"]),
        step("Two contact levers", "Wind a bare wire once round each of the two contact screws before you turn it down. Then the lever's foot on its square lug, <b>1 screw</b>. The <b>left</b> one goes in <b>from above</b>: flat along the wall, down behind the ear. The right one straight from the side.<br><br>Press the lever: the two screws touch. Let go: they part.<br><br>They sit on the outside of the front rail, just in front of its two ears. The sled presses the RIGHT one when it's at the front. A dart in the half pipe presses the LEFT one.",
             [grp("launch_sw_seated", lev("seated")[1], path=[r(0, 1.35, 60), r(0, 1.35, 0)], label="left: dart"), grp(lev("seated")[0], path=[(0, 45, 0)], label="screw"), grp("launch_sw_home", lev("home")[1], path=[(0, -55, 0)], label="right: sled"), grp(lev("home")[0], path=[(0, -45, 0)], label="screw")], v=[40, 36, 1.0], look=["launch_rail_front"]),
        step("Motor unit, on the table", "Filament out, test arm off, foot off the board. Small gear onto the motor's shaft, teeth towards the plate. <b>The two bits of filament don't go in yet.</b> Vaseline on the thick stub of the motor plate. Main gear onto it, big ring of teeth towards the plate. Main shaft into its six-sided hole, thin end out.",
             [grp("motor_pinion", path=[(0, 60, 0)], label="small gear"), grp("drum_coupler", path=[(0, 90, 0)], label="main gear"), grp("drum_shaft", path=[(0, 130, 0)], label="main shaft")], only=GB + ["motor_disc", "motor_puck", "motor_shaft", "motor_cover", "motor_plate"] + cov + pl, v=[128, 18, 0.85], look=["motor_plate", "motor_gearbox", "drum_shaft"]),
        step("Motor unit into the machine", "Stand it on the right of the deck and slide it to the left between the two ridges. The main shaft goes into the launch sleeve's cup, the teeth go between each other. It stops? Turn the three gears a little, <b>never push hard</b>. Keep a hand on it until the <b>2 screws</b> through the foot are in: alone it falls over.",
             [grp(*UNIT, path=[(0, -150, 0)], label="motor unit"), grp(*mot_s, path=[(0, 0, 50)], label="2 screws")], v=[-50, 24, 0.75], look=["frame_deck_1", "motor_plate", "winch_bracket"]),
        step("Third contact lever", "<b>Before the small computer goes in.</b> One of its two contact screws is in the gear stand already, put the other one in now, with its wire. In from the front, low, 2 cm further back than its place, then up under the main gear and forward onto its lug, <b>1 screw</b>. Its point sits against the main gear from below and clicks 6 times per turn.",
             [grp("winch_sw_index", path=[(109.2, -1.3, -64), (9.2, -1.3, -64), (-20.8, -1.3, -12), (0, -1.3, 0)], label="third lever"), grp(S["third lever, foot"], path=[_out(L, S["third lever, foot"], 30)], label="screw")], v=[-38, 8, 1.1], look=["motor_plate", "winch_bracket"]),
        step("Test: by hand, no battery", "Crank with its extension on the six-sided end on the left. <b>Counter-clockwise:</b> the sled goes back, all gears turn along, the drum stands still. Nothing may scrape, the third lever clicks.<br><br><b>Clockwise:</b> after about a quarter turn the drum winds, and the big gear stands still. Wind 9 m of rope on this way, not more.",
             [grp("ext", "crank", path=[(0, 90, 0)], label="crank")], k="test", anim=dict(m=turn_frames, fps=20), v=[-58, 22, 0.72], look=["frame_deck_1", "motor_plate", "launch_rail_front"]),
        step("The two bits of filament", "They're the fuse of the whole machine: if something jams, they break first. Turn the small gear until you can look through its holes. Two pieces of plain PLA filament, 40 mm long, straight through, one end melted to a head, one turn of tape over their ends. <b>Never a screw or a nail.</b>",
             [grp("motor_shear_pins", path=[(0, 0, 60)], label="two bits of filament")], off=["crank", "ext"], v=[-20, 24, 1.5], look=["motor_pinion", "motor_plate"]),
        step("Fill the electronics box", "On the table. Computer board, plugs to the outside. <b>Not straight down:</b> hold it 6 mm away from the wall with the opening, lower it, slide its plugs into the opening, press it down. The small bar over its end (1 screw). Motor driver on its two pins (2 screws). Small hole board into its two grooves. Fuse with a cable tie. The wiring has its own sheet.",
             [grp("frame_pcb_esp32", path=[(6, 0, 60), (6, 0, 5), (0, 0, 5)], label="computer board"), grp("frame_ebay_esp_clamp", path=[(0, 0, 60)], label="small bar"), grp("frame_pcb_bts7960", path=[(0, 0, 60)], label="motor driver"), grp("frame_perfboard", path=[(0, 0, 60)], label="small hole board"), grp("frame_fuse_20a", path=[(0, 0, 60)], label="20 A fuse")],
             only=["frame_ebay"], v=[150, 48, 0.95], look=["frame_ebay"]),
        step("Box onto the deck", "In from the <b>left</b>, about 1 cm behind its place, then push it forward: its two tongues go under the bridges. <b>1 screw</b> through the tab. Lid in from the left, <b>1 screw</b>.",
             [grp("frame_ebay", *EL, path=[(-6.5, 160, 0), (-6.5, 0, 0)], label="electronics box"), grp(S["box tab"], path=[(0, 0, 45)], label="screw"), grp("frame_ebay_lid", path=[(0, 150, 0)], label="lid"), grp(S["box lid"], path=[(0, 0, 45)], label="screw")], v=[128, 30, 0.8], look=["frame_deck_1", "frame_ebay"]),
        step("Jetson", "Into its rim on the front of the deck, a strap through the two slots. It isn't needed for the first motor tests.", [grp("base_jetson", path=[(120, 0, 4), (0, 0, 4)], label="Jetson")], v=[-42, 22, 0.75], look=["frame_deck_1", "motor_plate"]),
        step("Tests with the motor", "In this order, go on only when one is good:<ol><li>contacts and direction, no springs</li><li>draw and let go with two rubber bands, five times</li><li>one spring, dummy <b>tied to the rope</b></li><li>two, then three springs</li><li>pulling, with a luggage scale</li></ol>Battery unplugged whenever a hand is in the machine. The emergency switch is the <b>yellow plug</b> in the motor's battery wire, outside the box: know where it is. Building sheet 2 has every number.",
             k="stop", v=[-50, 22, 0.7], look=["frame_deck_1", "motor_plate", "launch_rail_front"])])

    # ------------------------------------------------------------------------------------------ the dart
    d = lambda *n: ["d:" + x for x in n]
    near = T["near"]
    fam = lambda s: ["d:" + k for k in (f"drill_leg_{s}", f"drill_leg_{s}_auger", f"drill_leg_{s}_motor", f"drill_leg_{s}_shaft", f"drill_leg_{s}_nut", f"drill_leg_{s}_wire") if "d:" + k in St.items]
    PJ = T["PJ"]
    cL, cR = near("screw", (40, 30, 9)), near("screw", (40, -30, 9))
    tL, tR = near("screw", (158, 14.85, 3.4)), near("screw", (158, -14.85, 3.4))
    sm = near("screw", (23, 0, -14))
    insd = [k for k in St.items if k.startswith("d:insert")]
    swing = dart_swing(PJ, St)
    dt = dict(id="dart", t="Dart", s="The part you have printed in plain plastic. For this test build in PLA leave out everything marked (real only).",
              need=["5 screws M3 x 8, 7 brass inserts, 2 M3 nuts, 3 paperclips", "the two right-angle motors, the two drill motors and the two batteries, just to see that they fit", "soldering iron, a knife, a small file"], steps=[
        step("Clean the parts", "All supports out of the frame, also under the two long lips inside: scrape them smooth, the trays slide there. Cut the brim of both covers flush. Clean the groove round each drill arm's tube.<br><br><b>New: file the two rear corners</b> of the body, left and right, where the points of the drills lie. A slope: 3 mm off at the corner's front edge, nothing any more 7 mm further back. Otherwise a drill's thread can catch there. The cleaning sheet has a picture.", [grp(*d("frame"), path=[(0, 0, 0.001)], label="frame")], v=[62, 38, 1.0]),
        step("Brass inserts", "Five into the frame: one on each side where the caps go, two at the tail beside the opening, one from below in the front block. Iron at 220 C for PLA, slowly, until level. The other two stay cold: they belong to the drills.",
             [grp(*insd, path=[(0, 0, 0.001)], label="5 inserts")] if insd else (), v=[62, 24, 1.0], look=d("frame")),
        step("Battery contacts (real only)", "The spring to the front, the flat plate to the back. Each drops into its rim from above. Solder their wires on first.", [grp(*d("contacts_front_spring"), path=[(0, 0, 40)], label="spring"), grp(*d("contacts_rear_plate"), path=[(0, 0, 40)], label="plate")], v=[62, 38, 1.0], look=d("frame")),
        step("Leg motor", "Cut its two shaft ends to 9.5 mm from the motor's middle. It stands in its holder with the shaft up. Push the holder up into the frame <b>from below</b>, <b>1 screw</b> up through its foot.",
             [grp(*d("leg_carrier", "n20_leg", "leg_shaft"), path=[(0, 0, -50)], label="motor in its holder"), grp(sm, path=[(0, 0, -45)], label="screw")], v=[240, -14, 1.25], look=d("leg_carrier", "n20_leg", "frame")),
        step("Second right-angle motor", "It lowers the drills. Straight down into its pocket, box end up. Don't cut this shaft.", [grp(*d("n20_deploy", "deploy_shaft"), path=[(0, 0, 55)], label="right-angle motor")], v=[62, 32, 1.3], look=d("n20_deploy", "leg_carrier")),
        step("Battery board, sockets and capacitor (real only)", "The thin battery board goes in on edge: down a little further in, then 3 mm out to the left wall.<br><br>The two white sockets go in from the tail, pins first, the side with the two slots toward the middle, until 1 mm still stands out.",
             [grp(*d("bms_2s"), path=[(0, -3, 40), (0, -3, 0)], label="battery board"), grp(*d("jst_loop", "jst_charge"), path=[(35, 0, 0)], label="sockets"), grp(*d("capacitor"), path=[(0, 0, 35)], label="capacitor")], v=[38, 34, 1.2], look=d("jst_loop", "jst_charge", "capacitor")),
        step("Batteries and their clamps", "Real build: <b>as late as this</b>, when both trays are wired and tested on the table. From now on the battery board and the 3-pin socket are live, so put tape over them.<br><br>Battery 1 (front): flat end to the spring. Battery 2: button to the rear plate. Then the two soft clamps: hold each 1 mm toward the battery, push it <b>down</b> between battery and wall, then <b>outward</b> under the lip into its seat. The batteries must not rattle.",
             [grp(*d("cell_1", "cell_2"), path=[(0, 0, 45)], label="batteries"), grp(*d("cell_pad_1"), path=[(0, 1, 45), (0, 1, 0)], label="soft clamp"), grp(*d("cell_pad_2"), path=[(0, -1, 45), (0, -1, 0)], label="soft clamp")], v=[62, 40, 1.0], look=d("frame")),
        step("The two trays", "Hold them together and push both in from the tail, until the upper one sits firm. In the test build they're empty. Real build: wire them on the table first.",
             [grp(*d("deck", "vtx", "ina219", "bno085", "deck2", "mp1584", "drv8833_1", "drv8833_2", "xiao"), path=[(115, 0, 0)], label="both trays")], v=[52, 28, 0.95], look=d("frame")),
        step("Two round shafts", "They're the same part. Push them onto the motor's shaft from both sides at the same time, <b>flat side up</b>.", [grp(*d("coupler_L"), path=[(0, 45, 0)], label="round shaft"), grp(*d("coupler_R"), path=[(0, -45, 0)], label="round shaft")], v=[40, 34, 1.3], look=d("coupler_L", "coupler_R", "hatch")),
        step("The drills, on the table", "<b>One dimple</b> on the drill's thick end is the left drill, <b>two dimples</b> the right one.<br><br>Motor into the arm, back end first. Drill over it. The bent paperclip goes in through the small hole near the thick end and round inside: now the drill turns but can't come off. (Nut and insert on the motor's threaded shaft first: the run sheet says how far.)",
             [grp(*d("drill_leg_L_motor", "drill_leg_L_shaft", "drill_leg_L_nut"), path=[(60, 0, 0)], label="drill motor"), grp(*d("drill_leg_L_auger"), path=[(75, 0, 0)], label="drill"), grp(*d("drill_leg_L_wire"), path=[(0, 0, 32)], label="bent paperclip")], only=d("drill_leg_L"), v=[90, 24, 0.85], look=fam("L")),
        step("Drills onto the dart", "The arm slides onto the round shaft. Then its cap, the long finger into the empty groove, and <b>1 screw</b>. Both sides.",
             [grp(*fam("L"), path=[(0, 45, 0)], label="left drill"), grp(*d("cap_L"), path=[(0, 50, 0)], label="cap"), grp(cL, path=[(0, 40, 0)], label="screw"), grp(*fam("R"), path=[(0, -45, 0)], label="right drill"), grp(*d("cap_R"), path=[(0, -50, 0)], label="cap"), grp(cR, path=[(0, -40, 0)], label="screw")], v=[58, 28, 0.95], look=d("frame") + fam("L")),
        step("Lid", "Down first, then 4 mm forward. If it doesn't go down, a flat side isn't looking up.", [grp(*d("hatch"), path=[(4, 0, 40), (4, 0, 0)], label="lid")], v=[48, 36, 1.4], look=d("hatch", "coupler_L", "coupler_R")),
        step("Covers", "Both slide on from the tail along the rails, the belly cover first.", [grp(*d("cover_belly"), path=[(130, 0, 0)], label="belly cover"), grp(*d("cover_top"), path=[(130, 0, 0)], label="top cover")], v=[50, 18, 0.85], look=d("frame")),
        step("Rope", "In at one hole at the tail, round the thick post that's part of the frame, out at the other hole. Pull it through with a half ring bent from a paperclip.", [grp(*d("tow_line"), path=[(60, 0, 0)], label="rope")], v=[20, 30, 1.6], look=d("tow_line", "jst_loop", "jst_charge")),
        step("Tail cover", "Both rope ends through the slot in the middle, cover on, <b>2 screws</b>. Then tie the rope to itself close behind the dart. In the PLA test build pull no more than 4 kg.", [grp(*d("tail_plate"), path=[(45, 0, 0)], label="tail cover"), grp(tL, tR, path=[(35, 0, 0)], label="2 screws")], v=[34, 20, 1.25], look=d("tail_plate", "jst_loop", "cell_2")),
        step("Leg", "Down into its groove. Then one side after the other: take that cap off again, push the small six-sided piece straight in from the side, through the leg and onto the motor's shaft, cap back on. Rock the leg a little until it slips on.",
             [grp(*d("righting_leg"), path=[(0, 0, 45)], label="leg"), grp(*d("leg_coupler_L"), path=[(0, 40, 0)], label="six-sided piece"), grp(*d("leg_coupler_R"), path=[(0, -40, 0)], label="six-sided piece")], v=[58, 34, 1.0], look=d("frame")),
        step("Nose", "Push it on until it clicks. (The camera goes in later.)", [grp(*d("nose"), path=[(-45, 0, 0)], label="soft nose")], v=[128, 20, 1.0], look=d("frame")),
        step("Does everything swing?", "Do this first <b>without</b> the two right-angle motors, they hold the shafts too firmly. The leg from flat on the back to far over the nose. The drills down until they hit their stop, and back flat along the body. Nothing scrapes, nothing rattles.<br><br><b>Turn each drill a little and swing again</b>, once all the way round. If its thread catches at the body's rear corner, file that corner a bit more.<br><br>Then put the motors in and close it once more. Write down every place that's too tight, too loose or that broke, with a photo.",
             k="test", anim=dict(m=swing, fps=20), v=[128, 18, 0.8], look=d("frame", "nose") + fam("L"))])
    return [dt, winch, launch, motor, allt]


def _out(L, iid, h):
    """Offset of h mm along a screw's own axis, outward."""
    if not iid:
        return (0, 0, 0)
    return tuple(h * x for x in L["seats"][iid][1])


def dart_swing(PJ, St):
    """The leg over, the drills down, and back."""
    out = {}
    f = lambda i, a, b: 0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, (i - a) / (b - a))))
    N = 96
    for n, p in PJ.items():
        q = PJ[p["parent"]] if p.get("parent") else p
        if q["name"] not in ("drill_leg_L", "drill_leg_R", "righting_leg") or "d:" + n not in St.items:
            continue
        a = max(q["deg"], key=abs) * q.get("sgn", 1)
        leg = q["name"] == "righting_leg"
        row = []
        for i in range(N + 1):
            t = (f(i, 4, 34) if leg else f(i, 34, 52)) * (1.0 - (f(i, 74, 92) if leg else f(i, 60, 74)))
            M = tf.mul(tf.T(*q["pos"]), tf.R(np.array([0.0, 1.0, 0.0]), a * t), tf.T(*[-x for x in q["pos"]]))
            row.append([round(float(x), 3) for x in np.asarray(M)[:3, :4].reshape(-1)])
        out["d:" + n] = row
    return out
