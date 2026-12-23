# Key for the dart's ON plug, and tape for its cells

**Why.** The ON plug can go into the charge socket beside it and short a bare cell. The key is a printed handle for the ON plug. Its tongue fills the charge socket, so the dart is either ON or charging, never both. Turned over, shifted or tilted, it stops before the plug is in.

**Print.** `on_key_x3_PLA.3mf` (three pieces, one is needed) or `on_key.stl`. PLA, bright colour, 0.12 mm layers, 100 % filled, support and brim on. The pieces lie on their flat side: do not turn them.

**Put together.** Slip the plug's own wire loop over the peg, plug against the key, its two ribs toward the tongue. One drop of glue. Full steps with pictures: `FIX_SHEET.pdf`, page 2. Page 1 is the 1:1 tape template for the cells.

**First try without any cell in the dart.** Key in the right way: it clicks. Every wrong way: it must stop. Beep: no two pins of the wide socket are joined.

**Checked** on the 3D models of dart round 10 (frame, tail cover, belly cover, rope) and the launcher in 767 states, with the dart's tail on the pusher (`key.py`, numbers in `key_check.json`): nothing touches, also when everything is printed 0.3 mm a side too fat (then 0.2 mm of air to the live pins). In the wrong socket the plug stays 4.75 mm back of 4.95, also when printed 0.3 mm a side too thin. **Not checked:** a real plug and socket. Their insides are read off the maker's drawing.

**Thin places:** tongue 1.4 mm, peg 2.1 mm, everything else 2.1 mm or more. The socket leaves no more room.

**For whoever changes the dart's tail:** the key needs this space free (dart coordinates, x back, y left, z up; 0.3 mm of error included): x 157 to 160, y -7.0 to 1.0, z -17.9 to -8.1 (above z -10.6 only up to y -0.6), and behind the tail face to x 166.3, y -7.0 to 6.9, z -17.9 to -13.6. The sockets must stay at y 1.05 to 6.8 and -6.8 to -1.05. **A rib between the two sockets that stands behind their rims (x over 157) hits the key.** Then change `block` in `key.py`, or leave the rib out: the key does the same job.

Rebuild: `python envelope.py` (once, 50 s), `python key.py` (25 s), `python sheet.py`.
