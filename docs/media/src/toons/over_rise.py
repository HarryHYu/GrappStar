"""bu0_rise: the sentence of the empty Moon stays until he has said it; then nothing but the dart."""
import over_moon, over_build as O
SHOTS = ["bu0_rise"]
def bu0_rise(t, im, m): return over_moon.words(im, [("So we designed one that throws itself.", 1 - O.soft((t - 1.35) / 0.25))], 0.875, 0.056) if t < 3.0 else O.draw(t - 3.0, im, m)
