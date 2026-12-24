"""Numbers for WHERE_THE_DART.md.  python where_dart.py > where_dart.txt    Everything CALCULATED or GUESSED, nothing tested."""
import math
G = 9.81; ROV = 3.; DART = ROV+6.6; LOW = ROV+.45; SCOOP = ROV+.87; s = lambda a: math.sin(math.radians(a)); c = lambda a: math.cos(math.radians(a))
HOLD = {'settled soil': 38, 'dug bed': 17, 'damp sand': 14, 'dry sand': 6}
print('the dart: share of the weight it can pull, rover 3 kg + machine 6.6 kg, reserve 1.5 on the hold'); [print(f'  {k:13s} {h:3d} N -> {h/1.5/DART/G:.2f}') for k, h in HOLD.items()]
def step(q): return .5*math.sqrt(1-(1-q)**2)/(1-q)     # front axle carries half, level pull at the axle, step = q times the wheel's radius
J = [('stuck in dry sand, level', .37, 'dry sand'), ('stuck in dry sand, 15 degrees up', .37+s(15), 'dry sand'), ('bank of settled soil, 30 degrees, wheels push 0.25', s(30)+.1*c(30)-.25*c(30), 'settled soil'), ('the same, wheels only roll', s(30)+.1*c(30), 'settled soil'),
     ('step, a quarter of the wheel high', step(.5), 'settled soil'), ('ice, 10 degrees, wheels push 0.05', s(10)+.02-.05, None), ('snow, dug in, level (as sand, guess)', .37, None),
     ('down a slope of 30 degrees, wheels locked, 0.35', s(30)-.35*c(30), 'settled soil'), ('hanging on a wall', 1., 'settled soil'), ('across a gap on a level line, sag 10 degrees', 1/(2*s(10)), 'settled soil')]
print('\njob: pull needed as share of weight | N with the dart machine (9.6 kg), its hold / need | N with a low winch only (3.45 kg) | N with the light thrown scoop (3.87 kg)')
for n, q, g in J: a = q*DART*G; print(f"  {n:50s} {q:4.2f} | {a:4.0f} N, {HOLD[g]/a if g else float('nan'):.1f} | {q*LOW*G:3.0f} N | {q*SCOOP*G:3.0f} N")
print('\nothers, N: person with a rope 147 (15 kg on the scale at most) | second rover of 3 kg on firm level ground, grip 0.5: %.0f, of 10 kg: %.0f | small winch and a tree 21, big winch 40' % (.5*3*G, .5*10*G))
print('pulling something else, rover on firm level ground, grip 0.5: rover with the dart machine alone %.0f N, light rover %.0f N, dart adds at most %d' % (.5*DART*G, .5*LOW*G, HOLD['settled soil']))
print('scoop in dry sand 30 N: share it can pull %.2f, needed 0.37' % (30/1.5/SCOOP/G)); print('light dart (same hold, machine only 0.87 kg): share %s' % {k: round(h/1.5/SCOOP/G, 2) for k, h in HOLD.items()})
