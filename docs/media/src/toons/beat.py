"""The clock of the build: 0 = the drop of the student's song (83.95 beats a minute, 4 beats to a bar). at(n) = second of beat n (n may be 2.5). Everything in the build clicks on these. SHOTLIST3.md has the plan."""
import math
BPM = 83.95; BEAT = 60 / BPM; SONG = -4.405                                             # SONG: where the song begins on this clock
LAND = 51                                                                               # the song holds its breath for a third of a second and comes back on this beat: there the launcher lands
def at(n): return n * BEAT
def lock(k): return math.floor(24 * (at(4 + k / 2) - 0.012) + 1e-6) / 24          # second after the landing at which letter k of the title stands in the column: on the last picture that is not later than the hit in the sound (the song's hits lie 12 thousandths before the grid there)
SILENT = 274 / 24                                                                       # second after the landing at which the song stops, on its beat 67; the title stands on in silence until the cut to Earth
