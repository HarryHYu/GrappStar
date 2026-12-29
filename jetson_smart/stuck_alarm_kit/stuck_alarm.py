"""STUCK ALARM: is a rover losing the way its wheels make? Plain Python, nothing to install.

    alarm = StuckAlarm()
    state = alarm.update(wheel_mm_s, ground_mm_s)     # call every 0.1 s -> "fine", "slipping" or "stop now"

wheel: speed of the driven wheel's rim, counted. ground: how fast the rover really moves (same direction is +), None if not known.
Whole numbers only, so that the Arduino version (arduino/stuck_alarm/StuckAlarm.h) gives exactly the same answers."""


class StuckAlarm:
    def __init__(self, lost=50, hold=3, long=10, deep=85, start=10, slow=30):
        self.lost = lost          # per cent of the wheels' way that must be missing for "slipping"
        self.hold = hold          # for so many samples in a row (0.1 s each)
        self.long = long          # and this many more: "stop now"
        self.deep = deep          # this much missing: "stop now" without waiting longer
        self.start = start        # say nothing in the first samples after the wheels begin to turn
        self.slow = slow          # mm/s: slower wheels than this count as standing
        self.reset()

    def reset(self):
        self.ring, self.run, self.bad, self.worse, self.sure = [], 0, 0, 0, False

    def update(self, wheel, ground):
        wheel = int(wheel)
        if abs(wheel) < self.slow:                      # standing: nothing can be lost
            self.reset()
            return "fine"
        if ground is not None:
            ground = int(ground) if wheel > 0 else -int(ground)
        self.ring = (self.ring + [(abs(wheel), ground)])[-10:]           # the last second
        self.run += 1
        known = [(w, g) for w, g in self.ring if g is not None]
        self.sure = self.run >= self.start and len(known) >= 5          # False: "fine" only means "I cannot tell"
        if not self.sure:
            self.bad = self.worse = 0
            return "fine"
        way_wheel, way_ground = sum(w for w, _ in known), sum(g for _, g in known)
        self.bad = self.bad + 1 if 100 * way_ground < (100 - self.lost) * way_wheel else 0
        self.worse = self.worse + 1 if 100 * way_ground < (100 - self.deep) * way_wheel else 0
        if self.worse >= self.hold or self.bad >= self.hold + self.long:
            return "stop now"
        return "slipping" if self.bad >= self.hold else "fine"
