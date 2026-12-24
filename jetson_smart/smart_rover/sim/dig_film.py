"""Made-up films of the dig-in test, only to test the reading.   python3 -m smart_rover.sim.dig_film out.mp4 [--shake 2] [--light .3] [--gap .4]"""
from __future__ import annotations

import argparse
import math

import cv2
import numpy as np

PX = 4.0                                                         # pixels for each mm
W, H = 1280, 720


def truth(n_turns=2.4, roll=.5, turns_to_stuck=1.0, start_lost=.08, sink_end=.18, wheel=40.0, step=.005):
    """turn, way mm, sink mm: it rolls `roll` turns, then the loss grows from start_lost to 1 within about turns_to_stuck. The end is fully lost."""
    q = np.arange(0, n_turns, step)
    u = np.clip((q - roll) / turns_to_stuck, 0, 1)
    lost = start_lost + (1 - start_lost) * u ** 1.2
    way = np.cumsum(math.pi * wheel * (1 - lost) * step)
    slipped = np.cumsum(lost * step)
    return q, way, wheel * sink_end * slipped / slipped[-1], lost


def expected(q, lost, first=.20, stuck=.95):
    return q[np.argmax(lost >= stuck)] - q[np.argmax(lost >= first)]


def frames(tr, fps=60, turns_s=1.0, shake=0.0, light=1.0, warm=0.0, gap=0.0, green=True, wheel=40.0, seed=0, direction=1, tilt=0.0, noise=3.0, slow_start=0.0, start_slip=0.0):
    """shake: mm of the hand. light: 1 = good, .25 = dim. gap: seconds in which a hand covers the wheel (three times).
    slow_start: seconds until the motor has its full speed. start_slip: turns that the wheel spins on the spot before it gets going."""
    r = np.random.default_rng(seed)
    q, way, sink, _ = tr
    if start_slip:
        q, way, sink = np.r_[0, q + start_slip], np.r_[0, way], np.r_[0, sink]
    T = q[-1] / turns_s + slow_start / 2
    ph, fr = r.uniform(0, 6.28, (3, 3)), r.uniform(.4, 3.0, (3, 3))
    bed = np.clip(r.normal(232, 10, (H, W, 1)) + r.normal(0, 2, (H, W, 3)), 0, 255).astype(np.uint8)
    back = cv2.GaussianBlur(cv2.resize(r.integers(60, 170, (9, 16, 3), np.uint8).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 9)
    back = (.25 * back + .75 * back.mean(2, keepdims=True)).astype(np.uint8)               # a grey room, not a coloured one
    level = 430
    grain = [r.normal(0, noise / max(.4, light) ** .5, (H + 32, W + 32, 3)).astype(np.float32) for _ in range(3)]
    covers = [T * f for f in (.3, .55, .8)] if gap else []
    for i in range(int(T * fps)):
        t = i / fps
        a = turns_s * (t * t / (2 * slow_start) if t < slow_start else t - slow_start / 2)
        x, z = np.interp(a, q, way), np.interp(a, q, sink)
        im = back.copy()
        im[level:] = bed[level:]
        cx, cy = 260 + PX * x, level - PX * (wheel / 2 - 3) + PX * z
        if direction < 0:
            cx = W - cx
        P = lambda dx, dy: (int(round(16 * (cx + dx * PX))), int(round(16 * (cy + dy * PX))))          # noqa: E731
        cv2.circle(im, P(0, 0), int(16 * PX * wheel / 2), (70, 70, 70), -1, cv2.LINE_AA, 4)
        cv2.circle(im, P(0, 0), int(16 * PX * 17), (245, 245, 245), -1, cv2.LINE_AA, 4)
        th = direction * 2 * math.pi * a + 1.0
        cv2.circle(im, P(11 * math.cos(th), 11 * math.sin(th)), int(16 * PX * 4), (40, 30, 220), -1, cv2.LINE_AA, 4)
        cv2.circle(im, P(0, 0), int(16 * PX * 4.5), (210, 90, 20), -1, cv2.LINE_AA, 4)
        im[level:] = np.where((np.arange(level, H)[:, None, None] - level) > 0, bed[level:], im[level:])          # what is in the salt is hidden
        cv2.rectangle(im, (0, H - 130), (W, H), (120, 120, 125), -1)                            # wall of the tin
        if green:
            for gx in (300, 980):
                cv2.circle(im, (gx, H - 70), int(PX * 5), (60, 170, 40), -1, cv2.LINE_AA)
        if any(c <= t < c + gap for c in covers):
            cv2.ellipse(im, (int(cx), int(cy)), (130, 110), 20, 0, 360, (130, 160, 205), -1, cv2.LINE_AA)
        s = [sum(np.sin(2 * math.pi * fr[k] * t + ph[k])) / 1.7 for k in range(3)]
        M = cv2.getRotationMatrix2D((W / 2, H / 2), tilt + .5 * shake * s[2], 1.0)
        M[:, 2] += (PX * shake * s[0], PX * shake * s[1])
        im = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        im *= light * np.array([1 - .45 * warm, 1 - .12 * warm, 1.0], np.float32)
        gx, gy = r.integers(0, 32, 2)
        yield t, np.clip(im + grain[i % 3][gy:gy + H, gx:gx + W], 0, 255).astype(np.uint8)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out")
    for n, d in (("shake", 0.0), ("light", 1.0), ("warm", 0.0), ("gap", 0.0), ("turns", 1.0), ("seed", 0)):
        p.add_argument("--" + n, type=type(d), default=d)
    a = p.parse_args()
    tr = truth(turns_to_stuck=a.turns)
    v = cv2.VideoWriter(a.out, cv2.VideoWriter_fourcc(*"mp4v"), 60, (W, H))
    for _, im in frames(tr, shake=a.shake, light=a.light, warm=a.warm, gap=a.gap, seed=a.seed):
        v.write(im)
    v.release()
    print(f"true: stuck {expected(tr[0], tr[3]):.2f} turns after the first slip")


if __name__ == "__main__":
    main()
