"""Turning the wheels of the 5 kg cart by hand: how far, how fast, how much the helper pushes the cart.  python turned.py
Every wheel gets a stick along a spoke, its free end L above the axle; a cross stick joins the two of one side, so one hand turns two wheels.
Free body: whatever the hand pushes forward the scale does not see. Hand on the rim: push = T/R. On a stick: push = T/L x cos(angle from upright).
T/R from the sand sum of predict.py for this wheel (95 x 14 mm, 1.25 kg on each): 0.3 to 1.1, about 0.8 of the wheel's load (CALCULATED). Rope 1 cm/s."""
import math
R, WB, LOAD, TR = .0475, .196, 5.0, (.3, .8, 1.1)
if __name__ == '__main__':
    print('hand on the rim: pushes the cart by %.1f (%.1f to %.1f) kg. The door is at 2.5 kg: useless' % (TR[1]*LOAD, TR[0]*LOAD, TR[2]*LOAD))
    for L in (.15, .20, .28, .35):
        a = [math.radians(x) for x in range(-60, 61)]; top = TR[1]*LOAD*R/L; mean = top*sum(map(math.cos, a))/len(a); print(f'stick {100*L:.0f} cm above the axle: R/L = {R/L:.2f}, push upright {top:.2f} kg ({TR[0]*LOAD*R/L:.2f} to {TR[2]*LOAD*R/L:.2f}), middle of the stroke {mean:.2f} kg, each hand {top/2:.2f} kg')
    for deg in (60, 70, 75): rim = 2*math.radians(deg)*R; print(f'stroke from {deg} degrees back to {deg} front: rim goes {100*rim:.1f} cm; cart 4 cm in 4 s -> rim {rim/.04:.1f} times as fast; end of a 28 cm stick {2*math.radians(deg)*28/4:.0f} cm/s; the two sticks of a side stay {1000*WB*math.cos(math.radians(deg)):.0f} mm apart')
    D = .3*LOAD; print(f'dry run on a smooth floor, friction 0.3: blocked cart dragged D = {D:.1f} kg; tied behind to a table leg, wheels turned by the sticks S = {D*(1+R/.28):.2f} kg by twist and lever alone; hand on the rim it would be {2*D:.1f}. (S - D) / D = {R/.28:.2f}')
    print('correction in the sand: add 4 kg x (S - D) / D =', round(4*R/.28, 2), 'kg; its own error from T/R:', [round(5*(t-.8)*R/.28, 2) for t in (TR[0], TR[2])], 'kg')
