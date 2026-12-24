"""How much room do the films of one morning need on the phone?   python3 docs/report/rough_cut/phone_space.py
CALCULATED, nobody has filmed a morning yet. MB a minute at 30 pictures a second: iMore, "How much storage space does 4K video take up on your iPhone 8", read 24 December 2026:
"1080p at 30FPS takes up 130MB (60MB)", "60 seconds takes up 350MB (170MB)" for 4K, the number in brackets with High Efficiency. A newer phone may differ, a test shot of one minute shows it.
Films: 18 pulls a morning (GARDEN_DAY.md, page 12), 1 to 2 minutes each, a GUESS: a pull comes 1 cm in 2 seconds, with the words before it and the hole after it."""
MB = {"1080p": (60, 130), "4K": (170, 350)}
PULLS, MINUTES, FREE = 18, (1, 2), 10          # FREE: GB that must be free in the morning, two times the worst morning in 1080p
def gb(kind, mornings=1): return tuple(round(mornings * PULLS * t * m / 1000, 1) for t, m in zip(MINUTES, MB[kind]))
def words(kind, mornings=1): return "{:.0f} to {:.0f}".format(*gb(kind, mornings))
if __name__ == "__main__":
    for k in MB: print(f"{k}, 30 pictures a second: one morning {gb(k)[0]} to {gb(k)[1]} GB, two mornings {gb(k, 2)[0]} to {gb(k, 2)[1]} GB")
