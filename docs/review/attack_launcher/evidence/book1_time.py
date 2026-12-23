"""When could the hand launcher stand on the table? Print times from the book; hands-on hours, failures and waiting are GUESSES (low, likely, high)."""
import random, datetime as dt
P = [("1 winch", 10.67, (1.2, 2, 3.5)), ("2 soft", 3.92, (1.2, 2, 3.5)), ("3 big gear", 10.58, (.8, 1.3, 2.5)), ("4 right plate", 5.75, (.6, 1, 2)), ("5 left plate", 5.83, (.6, 1, 2)), ("6 rear rail", 12.75, (1.5, 2.5, 4.5)), ("7 front rail", 14.75, (2, 3.5, 6)), ("8 deck", 11.58, (1, 1.7, 3))]
print("printing", round(sum(p[1] for p in P), 1), "h; hands-on low, likely, high:", [round(sum(p[2][k] for p in P), 1) for k in range(3)])
random.seed(1)
def run(fail, ask):
    day, ready7 = 0, None                     # day 0 = 27 Dec, first plate printed that night
    for i, (n, t, (a, b, c)) in enumerate(P):
        day += 1                              # the plate is there the next day
        while random.random() < fail: day += 1       # one more night for a bad part
        h = random.triangular(a, c, b); check = .4 * h
        d = int(check / 2.0001); day += d           # the next plate starts the evening the checks are ticked
        if random.random() < ask: day += random.choice((1, 2))   # stop, photo, answer or new file
        rest = int((h) / 2.0001) - d            # building may overlap with the next print
        if i == 6: ready7 = day + rest
        if i >= 6: day += rest
        elif rest > 1: day += rest - 1
    return ready7, day
for nm, f, a in (("all goes well", 0, 0), ("normal: 12 % bad plates, 15 % questions", .12, .15), ("bad: 25 %, 35 %", .25, .35)):
    r = [run(f, a) for _ in range(20000)]; s = lambda k, q: (dt.date(2026, 12, 27) + dt.timedelta(sorted(x[k] for x in r)[int(q * 19999)])).strftime("%d %b")
    print(f"{nm:42s} stands without deck: {s(0,.1)} / {s(0,.5)} / {s(0,.9)}   on its deck: {s(1,.1)} / {s(1,.5)} / {s(1,.9)}")
