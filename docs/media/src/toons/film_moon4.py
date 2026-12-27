"""The Moon, third version: mo4c_orbit, the anchor's lap round the Moon in half the time (SHOTLIST3.md): whip, race and climb in 2 s, then the line goes all the way round and closes. Built from the parts of mo4b_orbit (film_moon2.py) with its own clock.
mo3b_yank -> mo4c_orbit is one take; mo4_empty follows with a cut.
The blur is the renderer's own (camera and anchor are keyed a quarter of a picture before and after): looked at in every quick picture, clean, so no quick= is needed."""
import math
from anim import *
from film import shot
import film_moon2 as O

RB = O.RB


class Quick(O.Clock):
    window = False
    LINE, END = 1.95, 4.46; ROUND = 2 * math.pi + 0.95                       # from LINE on the dot runs evenly; at END the ring is closed
    def __init__(s):
        s._u_ = path([(-0.1, -0.1), (0.0, 0.0), (0.17, 0.48), (0.58, 1.28), (0.98, 2.35), (1.30, 3.25), (1.62, 4.30), (1.92, 5.25), (2.22, 6.25), (2.60, 7.20), (5.10, 10.4)]); t = np.arange(-0.1, 5.1, 1 / 960); s.t = t; s.ut = np.array([s._u(q) for q in t])
        a0 = O.along(s._u(s.LINE)) / RB; v0 = (O.along(s._u(s.LINE + 0.005)) - O.along(s._u(s.LINE - 0.005))) / RB / 0.01; s.a = (a0, v0)
    def _u(s, t): return float(s._u_(t)[0])
    def u(s, t): return s._u(t)
    def ang(s, t):
        a0, v0 = s.a; q = lin((t - s.LINE) / (s.END - s.LINE)); D = s.END - s.LINE; return a0 + v0 * D * (q - 2 * q * q + q ** 3) + (s.ROUND - a0) * q ** 2 * (3 - 2 * q) if q < 1 else s.ROUND
    def al(s, u): t = float(np.interp(u, s.ut, s.t)); return O.along(u) if t < s.LINE else RB * s.ang(t)


CLOCK = Quick()


class Chase(O.Chase):
    """whip and race as in mo4b; the climb is one even movement: away from the anchor, in every picture by the same factor, while the direction turns slowly from behind him to the side of the Moon. At the end the ring round the Moon fills four fifths of the picture's height, and the eye stands still"""
    T0, T1 = 0.80, 2.32; FAR = 13300.0
    def __init__(s, way):
        super().__init__(way); s.al = CLOCK.al; P, X = s.race(s.T0), s.x(s.T0); v = P - X; s.dir = v.normalized(); e = 1e-3; g = (math.log((s.race(s.T0 + e) - s.x(s.T0 + e)).length) - math.log(v.length)) / e; A, B = math.log(v.length), math.log(s.FAR); T = s.T1 - s.T0; s.D = lambda t: math.exp((lambda q: A + max(min(g, 3.0), 0.5) * T * (q - 2 * q * q + q ** 3) + (B - A) * s.ease(q))(lin((t - s.T0) / T)))
        m = (s.dir + s.end * 0.9).normalized(); s.mid = Vector((m.x, m.y, 0.75)).normalized()
    @staticmethod
    def ease(q):
        """gentle start, long even middle, soft end"""
        a, b = 0.22, 0.30; V = 1 / (1 - a / 2 - b / 2); return V * q * q / (2 * a) if q < a else V * (q - a / 2) if q < 1 - b else 1 - V * (1 - q) ** 2 / (2 * b)
    def x(s, t): return s.w.at(s.al(CLOCK.u(t)))
    def race(s, t): return super().at(min(CLOCK.u(t), 2.29))[0]
    def at(s, u):
        t = float(np.interp(u, CLOCK.ut, CLOCK.t))
        if t <= s.T0: return super().at(u)
        D = s.D(t); q = soft((t - s.T0) / (s.T1 - s.T0)); d = s.dir.slerp(s.mid, q).slerp(s.mid.slerp(s.end, q), q); X = s.x(t); c = X.lerp(O.CEN, (D / s.FAR) ** 1.35); P = c + d * D
        return P, (-d).to_track_quat("-Z", "Y"), 30 + 4 * soft((t - 1.4) / 0.9)


@shot("mo4c_orbit", spp=16, noise=0.05)
def mo4c_orbit(o): return O.mo4b_orbit(o, CLOCK, Chase)
