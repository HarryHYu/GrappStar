"""Slip, live: how far did the wheel turn, and how far did the cart really come?   python3 -m smart_rover slip --turn 7.5

A string goes round a broomstick and to a cart with the webcam. The stick is the wheel: one click for each quarter turn, a high click for each full one, eight turns.
The camera looks how far the cart comes. Cart against a wall: the stick turns on under the string, and the screen says STUCK. That is real slip.
SPACE starts, it stops by itself. Rounds 1 to 3 hide the centimetres of the cart until the ruler was read: SPACE again shows them. Keys: 1 to 4 = which round, u while it runs = does not count, q ends. It moves nothing by itself."""
from __future__ import annotations

import csv
import os
import time

import cv2

from .demo import AMBER, BAND, BLUE, GREEN, GREY, H, RED, W, Demo, words
from .ruler import FOLDER, Ruler, save_table
from .slip_read import EARLY, SAW

COLS = ["day", "clock", "run", "round", "turns", "wheel_cm", "came_cm", "slip_percent", "first_stuck_turn", "saw_percent", "counts", "hand"]
TURNS, LEAD, TAIL = 8, 3.0, 1.0                            # turns of one run; seconds before the first click and after the last one
SHOW = "4"                                                 # the round for the film: everything open
ROLLS, STUCK = 30, 70                                      # percent: under it "ROLLS", from there on "STUCK". Fixed on 24 December 2026, before any try


def slip(wheel, came):
    return 100 * (1 - came / wheel) if wheel > 0 else 0.0


class Slip(Ruler):
    arrows = True

    def __init__(self, height=.20, pitch=20.0, turn=7.5, factor=1.0, beat=4.0, name="1", folder=FOLDER, sound=True):
        self.hand, self.bumps = False, []
        self.turn, self.factor, self.beat, self.sound, self.tick = turn, factor, beat, sound, None
        self.now = self.wheel = self.cm = 0.0
        self.live = None
        super().__init__(height, pitch, name=name, folder=folder)
        self.file = os.path.join(self.folder, time.strftime("slip_%Y-%m-%d_%H-%M-%S.csv"))

    def quiet(self):
        if self.tick is not None:
            self.tick.stop()
            self.tick = None

    def reset(self):
        lost = self.state == "push"
        super().reset()
        self.quiet()
        if lost:
            self.say = ("ONCE MORE", "the camera was away. " + ("Books to line 1" if self.hand else "Cart back") + ", then SPACE")

    def ready(self):
        if self.hand:
            self.say = ("BOOKS TO LINE 1, SPACE", f"run {len(self.bumps) + 1} of 3. After SPACE it counts 3 seconds, then it clicks once a second")
            return
        self.say = ("CART BACK, SPACE", f"round {self.name}. One turn of the stick = {self.turn:g} cm. Another round: keys 1 to 4")

    def by_hand(self):
        """The 15 minutes with books: the clicks pretend to be the wheel, a hand pushes the books 30 cm and lets go."""
        self.hand, self.turn, self.name = True, 7.5, SHOW
        self.ready()
        return self

    def begin(self):
        self.state, self.now, self.cm, self.wheel, self.blind, self.live, self.first = "push", -LEAD, 0.0, 0.0, 0.0, None, None
        self.trail, self.t_last = [(0.0, 0.0)], self.last_t

    def after(self, t, m):
        if self.state == "push":
            dt = t - self.t_last if self.t_last is not None else 0.0
            self.t_last = t
            before, self.now = self.now, self.now + dt
            if before < 0 <= self.now and self.sound:
                from .watch import Ticker
                self.tick = Ticker(1 / self.beat, 1)       # a high click each turn, a low one in between
            if self.now < 0:
                self.say = (f"READY {int(-self.now) + 1}", "at the first click begin: push evenly, 2 cm a second, up to line 2" if self.hand else "at the first high click begin: a quarter turn for each click")
            elif self.now >= TURNS * self.beat + TAIL:
                self.finish()
            else:
                if m.ok:
                    self.cm += self.factor * 100 * m.v * dt
                else:
                    self.blind += dt
                self.wheel = self.turn * min(TURNS, self.now / self.beat)
                self.trail.append((self.wheel, self.cm))
                while len(self.trail) > 2 and self.trail[1][0] <= self.wheel - 2 * self.turn:
                    self.trail.pop(0)                      # the last two turns
                a, b = self.trail[0], self.trail[-1]
                if self.now > TURNS * self.beat:
                    self.say = ("STOP TURNING", "eight turns are done")
                elif self.now >= 2 * self.beat:
                    self.live = slip(b[0] - a[0], b[1] - a[1])
                    word = "ROLLS" if self.live < ROLLS else "STUCK" if self.live >= STUCK else "SLIPS"
                    if word == "STUCK" and self.first is None:
                        self.first = self.now / self.beat
                    self.say = (f"SLIP {max(0, min(100, self.live)):.0f} %  {word}", f"turn {int(self.now / self.beat) + 1} of {TURNS}. " + ("I look at the last two turns" if self.name != SHOW else f"The last two turns: wheel {b[0] - a[0]:.0f} cm, cart {abs(b[1] - a[1]):.0f} cm"))
                else:
                    self.say = ("TURN", f"turn {int(self.now / self.beat) + 1} of {TURNS}, a quarter for each click")
            if self.hand and 0 <= self.now < TURNS * self.beat + TAIL and self.state == "push":
                n = int(self.now * 4 / self.beat) + 1      # clicks heard
                big = "PUSH" if self.say[0] == "TURN" else ("DONE: STUCK" if self.first else "DONE") if self.say[0] == "STOP TURNING" else "HANDS OFF" if 15 <= n <= 18 else self.say[0]
                self.say = (big, f"click {n} of 32: push evenly, the green bar as long as the white one" if n <= 14 else f"click {min(n, 32)} of 32: LINE 2? HANDS OFF. The clicks go on alone" if n <= 18
                            else f"click {min(n, 32)} of 32: hands off. " + ("STUCK has come" if self.first else "Now STUCK must come"))
        self.judged = self.word

    def finish(self, counts="yes"):
        self.state = "wait"
        self.quiet()
        if self.now < TURNS * self.beat + TAIL:
            counts = "no"
        long = max(.01, self.now)
        r = dict(day=time.strftime("%Y-%m-%d"), clock=time.strftime("%H:%M:%S"), run=len(self.rows) + 1, round=self.name, turns=TURNS, wheel_cm=f"{self.turn * TURNS:g}", came_cm=f"{self.cm:.1f}",
                 slip_percent=f"{slip(self.turn * TURNS, self.cm):.0f}", first_stuck_turn="" if self.first is None else f"{self.first:.1f}", saw_percent=f"{100 * (1 - min(1, self.blind / long)):.0f}", counts=counts, hand="yes" if self.hand else "")
        self.rows.append(r)
        self.write()
        if counts == "no":
            self.say = ("DOES NOT COUNT", ("Books to line 1" if self.hand else "Cart back") + ", then SPACE")
            return
        if self.hand:
            early = self.first is not None and self.first < EARLY      # before click 14 the hand still pushed
            blind = float(r["saw_percent"]) < SAW                 # a camera that sees nothing says STUCK too
            self.bumps.append(self.first is not None and not early and not blind)
            k, n = sum(self.bumps[-3:]), len(self.bumps)
            self.last = self.say = (f"GOOD: {k} OF {min(3, n)}", ("The camera did not see the ground: more light. " if blind else "STUCK came too early, while you pushed. " if early else "" if self.first else "You pushed on past line 2. " if self.cm > 45 else "STUCK did not come. ") + (f"{3 - n} more: books to line 1, then SPACE" if n < 3 else "Three runs are done. Write it down. Key q ends"))
            print(f"run {n}: STUCK {'came at click %.0f' % (4 * self.first) if self.first else 'did not come'}, the camera saw {r['came_cm']} cm", flush=True)
            return
        self.last = (f"CART CAME {r['came_cm']} CM", f"the wheel turned {r['wheel_cm']} cm: slip {r['slip_percent']} % over the whole run. Write it down. Then cart back, SPACE")
        self.say = self.last
        if self.name != SHOW:
            self.state, self.say = "hold", ("RULER FIRST", "measure how far the cart came, write it down. Then SPACE shows my number")
        if self.name == SHOW:
            print(f"run {r['run']}  round {self.name}  wheel {r['wheel_cm']} cm  cart {r['came_cm']} cm  slip {r['slip_percent']} %  first STUCK at turn {r['first_stuck_turn'] or '-'}  saw {r['saw_percent']} %", flush=True)

    def write(self):
        try:
            os.makedirs(self.folder, exist_ok=True)
            save_table(self.file, COLS, self.rows)
        except OSError:
            self.problem = "I can't write the table. The paper is enough, go on."

    def key(self, k):
        if k == "again":
            if self.state == "hold":
                self.state, self.say = "wait", self.last
            elif self.state == "wait" and self.last_t is not None:
                self.begin()
        elif k in tuple("1234") and self.state == "wait" and not self.hand:
            self.name = k
            self.ready()
        elif k == "undo" and self.state == "push":
            self.finish("no")

    def end(self):
        self.quiet()
        return [self.problem] if self.problem else [f"{len(self.rows)} runs stand in {self.file}"] if self.rows else []

    def draw(self, img, m, p):
        out = Demo.draw(self, img, m, p)
        big, small = self.say
        out[H - BAND:] = (RED if big.endswith("STUCK") else GREEN if big.endswith(("ROLLS", " CM")) else AMBER if big.endswith("SLIPS") else GREY if big == "DOES NOT COUNT" else BLUE)
        words(out, big, 40, H - 82, 125)
        words(out, small, 44, H - 26, 26)
        full = self.turn * TURNS * 1.1
        for i, (name, cm, col) in enumerate((("CLICKS SAY" if self.hand else "WHEEL TURNED", self.wheel, (255, 255, 255)), ("BOOKS CAME" if self.hand else "CART CAME", self.cm, (120, 235, 120)))):
            y = 14 + 62 * i
            cv2.rectangle(out, (20, y), (W - 20, y + 54), (25, 25, 25), -1)
            if i and self.name != SHOW and self.state != "wait":
                words(out, "hidden until the ruler", 430, y + 41, 26, col)
                continue
            cv2.rectangle(out, (430, y + 10), (430 + int(620 * max(0, min(1, cm / full))), y + 44), col, -1)
            words(out, name, 36, y + 41, 28, col, right=420)
            words(out, f"{max(0, cm):.0f} cm", 1080, y + 42, 32, col)
        if self.state == "push" and 0 <= self.now < TURNS * self.beat and (self.now % self.beat) < .25:       # the high click, to be seen
            cv2.circle(out, (W - 70, 200), 40, (0, 225, 255), -1, cv2.LINE_AA)
        if self.state == "wait":
            y, x = (H - BAND) // 2, W // 2
            for c, w in (((0, 0, 0), 7), ((255, 255, 255), 3)):
                cv2.line(out, (x - 30, y), (x + 30, y), c, w)
                cv2.line(out, (x, y - 30), (x, y + 30), c, w)
        return out
