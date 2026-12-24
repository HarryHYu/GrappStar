"""The sheet for the board, the frame for the scale and the slips: FILM_BOARD.pdf. The reader takes all places from here.
   python3 board.py          needs reportlab and opencv. All lengths in mm, x to the right, y down, as you look at the sheet."""
import os
import cv2
H = os.path.dirname(os.path.abspath(__file__))
DICT = cv2.aruco.DICT_4X4_100
SHEET = (297, 210)                                                    # A4, lying
MARK, FRAME_MARK = 22, 10                                             # side of the square corner marks: on the sheet, on the frame of the scale
CORNERS = {0: (9, 9), 1: (266, 9), 2: (266, 179), 3: (9, 179)}         # number of the mark: its top left corner on the sheet
FRAME = (80, 50)                                                      # the frame round the display
FRAME_CORNERS = {4: (2, 2), 5: (68, 2), 6: (68, 38), 7: (2, 38)}
WINDOW = (15, 14, 50, 22)                                             # its window: left, top, width, height
SLIP0, SLIPS = 10, 54                                                 # mark 10 + n is slip number n
SLIP_FIELD = (38, 9, 64, 34)
RULER = (40, 172, 220)                                                # left end, line, length
LANE = (38, 52, 221, 106)


def square(corner, side):
    x, y = corner
    return [(x, y), (x + side, y), (x + side, y + side), (x, y + side)]


def cells(number):
    """the black squares of a mark, 6 by 6"""
    d = cv2.aruco.getPredefinedDictionary(DICT)
    make = getattr(cv2.aruco, "generateImageMarker", None) or cv2.aruco.drawMarker
    a = make(d, number, 6)
    return [(c, r) for r in range(6) for c in range(6) if a[r, c] < 128]


def pdf(name):
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.pdfgen import canvas
    mm = 72 / 25.4
    c = canvas.Canvas(name, pagesize=landscape(A4), invariant=1)
    c.setTitle("Film board"), c.setAuthor("")
    high = [210]
    X, Y = lambda x: x * mm, lambda y: (high[0] - y) * mm

    def mark(n, corner, side):
        u = side / 6
        c.setFillGray(0)
        for i, j in cells(n):
            c.rect(X(corner[0] + i * u), Y(corner[1] + (j + 1) * u), u * mm + .05, u * mm + .05, stroke=0, fill=1)

    def text(x, y, s, size=10, bold=False, centre=False):
        c.setFillGray(0)
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        (c.drawCentredString if centre else c.drawString)(X(x), Y(y), s)

    def box(x, y, w, h, dash=False, wide=.8):
        c.setLineWidth(wide), c.setDash(*([3, 3] if dash else [1, 0]))
        c.rect(X(x), Y(y + h), w * mm, h * mm), c.setDash(1, 0)

    # ---- page 1: the sheet on the board
    for n, k in CORNERS.items():
        mark(n, k, MARK)
    box(*SLIP_FIELD, dash=True), text(SLIP_FIELD[0] + 2, SLIP_FIELD[1] + 6, "Slip with the number", 11, True), text(SLIP_FIELD[0] + 2, SLIP_FIELD[1] + 12, "of this pull, flat, here", 10)
    x = 108
    text(x, 15, "Film board", 17, True)
    for i, s in enumerate(("Print at 100 %. Tape it flat on the board, all four edges.", "The phone stands still, straight above, the whole sheet in the picture.",
                           "Start the film while the scale shows 0.00 and the cord is loose.", "Stop it 2 seconds after the pull is over. No hand over the display.")):
        text(x, 22 + 5.4 * i, s, 10.5)
    box(*LANE, dash=True), text(LANE[0] + 2, LANE[1] + 6, "The scale slides in here. Pull along the ruler, this way or the other.", 11, True)
    x0, y0, n = RULER
    c.setLineWidth(1), c.line(X(x0), Y(y0), X(x0 + n), Y(y0))
    for i in range(n + 1):
        t = 7 if i % 10 == 0 else 5 if i % 5 == 0 else 3
        c.setLineWidth(.9 if i % 10 == 0 else .35), c.line(X(x0 + i), Y(y0), X(x0 + i), Y(y0 + t))
        if i % 10 == 0:
            text(x0 + i, y0 + 12, str(i // 10), 11, True, True)
    c.setLineWidth(2), c.line(X(x0), Y(y0 + 20), X(x0 + 100), Y(y0 + 20))
    for e in (0, 100):
        c.line(X(x0 + e), Y(y0 + 17.5), X(x0 + e), Y(y0 + 22.5))
    text(x0 + 104, y0 + 21.4, "Check with your ruler: this line is 10.0 cm. If not: print at 100 %.", 10, True)
    text(x0, y0 + 27.5, "The program uses the four corner marks. Never cover them, never cut them off.", 9.5)
    c.showPage()

    # ---- page 2: the frame for the scale, how to use it
    c.setPageSize(A4)
    high[0] = 297
    text(15, 18, "The frame for the scale", 17, True)
    ox, oy = 15, 26
    c.saveState(), c.translate(ox * mm, -oy * mm)
    for n, k in FRAME_CORNERS.items():
        mark(n, k, FRAME_MARK)
    box(0, 0, *FRAME, wide=.5), box(*WINDOW, wide=.5)
    text(40, 8.5, "cut out the window", 8, False, True), text(40, 45, "this side up, as you read the kg", 8, False, True)
    c.restoreState()
    for i, s in enumerate(("Cut along the outer line and cut out the window.", "Tape it flat on the scale, the digits in the", "middle of the window, not one covered.", "No tape over the four marks or the display.", "It stays there for all pulls. Moved or", "a new scale? Do step 2 again.")):
        text(101, 32 + 6 * i, s, 11)
    y = 90
    for s, b in (("How to", True), ("1.  One time, on the Mac: python3 -m pip install opencv-python     On the Jetson it is there: do not install it again.", False),
                 ("2.  One time: film the scale on the board for 5 seconds while it shows 0.00. Then", False), ("     python3 read_film.py --learn film.mov --shows 0.00", True),
                 ("     It draws its idea of the digits into a picture. Look at it: the green bars must lie on the digits.", False),
                 ("3.  Copy the films of the day into one folder. Then", False), ("     python3 read_film.py folder", True),
                 ("4.  Open CHECK.html in that folder. Under every number is the picture that it comes from. One look each: the same?", False),
                 ("5.  \"READ IT YOURSELF\" means that the program was not sure. Then read the film as before. It never guesses.", False),
                 ("", False), ("The rule until the program has earned it", True),
                 ("By eye stays the rule. Somebody reads the first 10 real films by eye and writes the numbers into by_eye.csv", False),
                 ("(two columns: film,kg), before anybody looks at the program's numbers. Then", False), ("     python3 read_film.py folder --compare by_eye.csv", True),
                 ("The program may be used only when it was sure in 8 of 10, and no sure number was more than 0.05 kg away.", False),
                 ("One wrong number, and all films are read by eye again. Also later: one look at every picture, and every tenth film by eye.", False),
                 ("", False), ("What it cannot do", True),
                 ("It reads only the first 5 cm. Kilos from 60 to 120 cm stay by eye. It does not see a stone or a jerk.", False),
                 ("It was tried with pictures that a computer made, not with a real film. How often it was right there: RESULTS.md.", False)):
        text(15, y, s, 9.6 if not b else 10.5, b)
        y += 6.4 if s else 3
    c.showPage()

    # ---- the slips
    for start in range(1, SLIPS + 1, 27):
        for i in range(27):
            n, x, y = start + i, 12 + 62 * (i % 3), 12 + 30.3 * (i // 3)
            box(x, y, 62, 30.3, wide=.3), mark(SLIP0 + n, (x + 4, y + 4), MARK), text(x + 45, y + 22, str(n), 42, True, True)
        c.showPage()
    c.save()


if __name__ == "__main__":
    pdf(os.path.join(H, "FILM_BOARD.pdf"))
    print("FILM_BOARD.pdf")
