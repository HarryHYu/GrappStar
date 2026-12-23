"""Set before the crossing with ONE spare drill motor (3 in hand, 2 in the dart). python one_motor.py"""
import sys, math, numpy as np
sys.path.insert(0, 'docs/next_version/system_sum'); import system as S, set_before as B
G = 9.81; H = B.A['screw 10 x 100 mm in settled garden soil']; T = .087
print('one shaft for both: motor on top, drum, six-sided end that sits on the screw. Same pull as before (drum 5 mm empty, 7.4 with 10 m of line): %.0f / %.0f N single, x 1.8 round a roller: %.0f / %.0f N' % (T/.005, T/.0074, T/.005*1.8, T/.0074*1.8))
print('line let out while the motor turns "in", 60 turns a minute, drum 7.4 mm: %.0f mm/s' % (2*math.pi*7.4))
for nm, ex, w in (('one drill motor, set 0.45 kg', .45, T/.0074*1.8), ('wiper motor 1.28 kg as winch, set about 1.7 kg (GUESSED)', 1.7, 50)):
    print(nm, 'winch %.0f N' % w)
    for sl, t in ((0, 'level'), (-15, 'back downhill'), (15, 'back uphill')):
        r = []
        for m in S.ROV:
            M = m+ex; P = max(B.need('turning', M, sl, 1), 0); c = float((S.tri(H) >= G*M*(S.tri(S.R('turning', M))+math.sin(math.radians(sl)))).mean())
            r.append(f'{m} kg: need {P:.0f} N, winch {w/P if P > .5 else 99:.1f} x, anchor {H[1]/P if P > .5 else 99:.1f} x, chance {c:.2f}')
        print('  ', t, '|', ' | '.join(r))
