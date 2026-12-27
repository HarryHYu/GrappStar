"""The clock of the build: 0 = the drop of the student's song (83.95 beats a minute, 4 beats to a bar). at(n) = second of beat n (n may be 2.5). Everything in the build clicks on these. SHOTLIST3.md has the plan."""
BPM = 83.95; BEAT = 60 / BPM; SONG = -4.405                                             # SONG: where the song begins on this clock
LAND = 51                                                                               # the song holds its breath for a third of a second and comes back on this beat: there the launcher lands
def at(n): return n * BEAT
