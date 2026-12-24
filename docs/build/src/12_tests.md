# 12. First tests, bench to field

@include docs/build/TEST_PLAN.md

## How far it should fly

Compare your test results with these (`base/physics/d51.py`). They are worked out from `base/spec/params.py`: when your measured spring and
motor numbers are in there and the physics has run again, they change too.

@ranges

The three columns differ on purpose: the line brakes the dart a little, and on the rover it starts higher up. Measured from under the main shaft to the place where it lands
first, on level ground, rail at 34 degrees. No machine has shot yet: these are sums, write your own numbers beside them.

## How hard the winch may pull while the dart is close

A pull on a dart that lies close and low pushes the sled back off its place. So the program lowers the limit by itself, but only when it knows how many springs are
really fitted (`set springs 1`, 2 or 3). It allows at most:

@towcap

Loads, currents and strength of every part, for whoever wants to check the sums: `base/out/d51/physics/RANGE_NOTE.md`.
