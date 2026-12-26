"""Writing on mo6_whack: the white flash of the hit and the words of SHOTLIST2.md at the end"""
from PIL import Image
from over_far import Pen, io
SHOTS = ["mo6_whack"]
FLASH = 178                                                          # the one white picture (film_whack.T_BLOW)

# his voice, for the helper SOUND: (second, seconds long, what). He talks nonsense. All of it from inside the helmet: dull and near
VOICE = {"mo6_whack": [
    (0.25, 0.55, "groan as he comes round"),
    (1.05, 0.45, "grunt of effort, sits up"),
    (1.85, 0.55, "puzzled 'hmm?' while he scratches his helmet"),
    (2.65, 0.55, "'hup!' and a grunt as he stands"),
    (3.35, 0.60, "little pleased hum while he pats himself clean"),
    (4.05, 1.00, "mumbles nonsense to us, mouth flaps"),
    (5.25, 0.25, "short questioning 'hm?' at our faces"),
    (6.15, 0.75, "'Uh oh', drawn out, lower and slower as time slows down"),
    (7.17, 0.25, "a tiny squeak as the visor gives way, then silence for the hit (the hit is at 7.42)"),
    (7.50, 0.95, "huge 'Waaaah' that shoots away and spins (wobbles in pitch)"),
    (8.50, 0.25, "loud 'OOF!', head first into the ground"),
    (8.80, 0.80, "second, weaker spinning 'waaa' through the air"),
    (9.67, 0.20, "'ugh' as he hits the ground again"),
    (9.90, 0.50, "rattling 'ah-ah-ah' while he ploughs the furrow"),
    (10.05, 0.55, "weak wobbly moan as he props himself up"),
    (10.70, 0.45, "bright little 'Ha!' with the thumb"),
]}


def mo6_whack(t, im, m):
    i = int(round(t * 24))
    if i == FLASH: return Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), 0.90)
    p = Pen(im); a = io(t, 9.75, 12.5); p.text(0.5, 0.085, "The rover is lighter there.", 52, a, True); p.text(0.5, 0.150, "So is our dart, so digging in is harder.", 52, io(t, 10.3, 12.5), True); return p.done()
