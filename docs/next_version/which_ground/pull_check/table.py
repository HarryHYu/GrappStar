"""The table of PULL_SECOND_OPINION.md: shares of the weight fixed in own_pull.txt before reading the other sum. python table.py"""
import math
DEAD = {2: (.9, 1.6, 3.0), 5: (.8, 1.3, 2.3), 10: (.8, 1.2, 2.1), 30: (.8, 1.0, 1.8)}; TURN = (0, .3, .8)
r = lambda x: f'{x:.0f}'
for nm, f in (('dead', lambda m: DEAD[m]), ('turning', lambda m: TURN)):
    print(nm)
    for m in DEAD:
        w = m*9.81; k = .9 if nm == 'dead' else 1.
        print(f'  {m:2d} kg:', ' | '.join(f'{a} deg '+' / '.join(r(w*(c+k*math.sin(math.radians(a)))) for c in f(m)) for a in (0, 10, 20, 30)))
print('heaviest total mass on the level for 30 / 55 / 90 N, best guess: turning', [round(p/9.81/.3) for p in (30, 55, 90)], 'careful (0.8):', [round(p/9.81/.8) for p in (30, 55, 90)], 'dead (1.3):', [round(p/9.81/1.3, 1) for p in (30, 55, 90)])
print('their 0.57 x 10 kg =', round(.57*98.1), 'N; locked wheel measured 22/24.5 =', round(22/24.5, 2))
