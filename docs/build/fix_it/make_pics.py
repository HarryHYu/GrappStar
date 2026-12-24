"""The pictures of parts, cut out of the building sheets and renders of this repository, small. python3 make_pics.py -> pics/*.jpg
name: (where from, piece to cut out as left, top, right, bottom in parts of 1)
Where from: a picture file, or 'A5' = picture 5 inside a building sheet (order of pdfimages). A and H are no longer in the folder: they are read from an older state (OLD)."""
import os, subprocess, tempfile
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../.."); OUT = H + "/pics"
PDF = dict(T="kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf", A="base/print_sets/AFTER_EACH_PLATE.pdf", H="base/print_sets/HOW_TO_BUILD_1_by_hand.pdf", M="base/print_sets/HOW_TO_BUILD_2_motor_side.pdf", K="kedge/pack_v37/KEDGE_v37_after_the_print.pdf")
OLD = "1da29809"          # the state in which this page was made; both sheets became BOOK_1 later
B = "kedge/out38/review/build/"
P = {
    "k_inside": ("K1", 0), "k_lips": ("K2", 0), "k_brim": ("K4", 0), "k_leghole": ("K5", 0), "k_drill": ("K6", 0), "k_arm": ("K7", 0), "k_corner": ("K8", 0), "k_names": ("K0", (.03, .13, 1, .99)),
    "d0a": (B + "0a.jpg", 0), "d0b": (B + "0b.jpg", 0), "d3": (B + "3.jpg", 0), "d4": (B + "4.jpg", 0), "d5": (B + "5.jpg", 0),
    "d8": (B + "8.jpg", 0), "d9t": (B + "9t.jpg", 0), "d13": (B + "13.jpg", 0), "d14": (B + "14.jpg", 0), "d14t": (B + "14t.jpg", 0), "d14c": (B + "14c.jpg", 0),
    "d15a": (B + "15a.jpg", 0), "d15b": (B + "15b.jpg", 0), "d16": (B + "16.jpg", 0), "d17": (B + "17.jpg", 0), "d18": (B + "18.jpg", 0),
    "d20a": (B + "20a.jpg", 0), "d20b": (B + "20b.jpg", 0), "d20c": (B + "20c.jpg", 0), "d21": (B + "21.jpg", 0), "d22a": (B + "22a.jpg", 0), "d22b": (B + "22b.jpg", 0), "d_lr": (B + "LRb.jpg", 0),
    "d_drills": ("docs/media/drills.jpg", (.08, .1, .98, .95)), "t_field": ("docs/media/hero.jpg", (.1, .0, 1, 1)), "t_rover": ("docs/media/rover_hero.jpg", (.0, .05, 1, 1)),
    "p_lip": ("A5", 0), "p_sled": ("A12", 0), "p_plates": ("A19", 0), "p_brim": ("A7", 0), "p_soft": ("A9", 0), "p_light": ("A20", 0), "l_pins": ("A17", (0, .5, .75, 1)),
    "w_winch": ("A8", 0), "w_brake": ("A13", 0), "w_gears": ("A16", 0), "w_bottle": ("A10", 0), "l_whole": ("A25", 0), "l_rear": ("A22", 0), "l_motor": ("A38", 0), "l_stand": ("M9", 0),
    "l_bar": ("H14", (.3, 0, 1, 1)), "l_mark": ("H13", 0), "l_spring": ("H15", 0), "l_feet": ("H12", 0), "l_lever": ("M10", 0), "l_unit": ("M11", 0), "l_box": ("M13", 0), "l_left": ("M12", 0), "l_right": ("M8", 0),
    "l_motorparts": ("M5", 0), "l_blackset": ("base/stages/4_launcher/img/4h_moving_final.jpg", 0), "l_who": ("docs/safety/img/who_stands_motor.png", 0),
    "l_tape": ("base/stages/4_launcher/img/tape.jpg", 0), "s_pieces": ("docs/next_version/anchor_tests/img/pieces.png", 0), "s_screw": ("docs/next_version/anchor_tests/img/how_upright.png", 0), "s_plough": ("docs/next_version/anchor_tests/img/how_plough.png", 0), "s_plate": ("docs/next_version/anchor_tests/img/plate.png", 0),
    "s_cord": ("docs/next_version/test_days/img/cord.png", 0), "s_table": ("docs/next_version/table_test/img/setup.png", 0), "s_wheel": ("docs/next_version/wheel_test/img/setup.png", 0), "s_cart": ("docs/next_version/test_cart/img/cart.png", 0), "s_lock": ("docs/next_version/test_cart/img/steps.png", 0),
    "r_box": ("T1", 0), "r_ring": ("T2", 0), "r_nose": ("T3", 0), "r_key": ("T6", 0),
    "o_arm": ("docs/build/one_motor/img/m0.png", 0), "o_cut": ("docs/build/one_motor/img/m1.png", 0), "o_wire": ("docs/build/one_motor/img/m2.png", 0), "o_leg": ("docs/build/one_motor/img/m3.png", 0), "o_go": ("docs/build/one_motor/img/strip.png", 0),
    "s_wcart": ("docs/next_version/winch_rescue/img/cart.jpg", 0), "s_wsand": ("docs/next_version/winch_rescue/img/in_sand.jpg", 0), "s_wpen": ("docs/next_version/winch_rescue/img/pencil.jpg", (.08, 0, .87, 1)),
    "s_turned": ("docs/next_version/which_ground/img/turned.png", 0), "s_scoop": ("docs/next_version/one_scoop/img/scoop.png", 0), "s_game": ("E-page", 0), "v_01": ("docs/build/dart_one_evening/img/01.png", 0), "v_02": ("docs/build/dart_one_evening/img/02.png", 0), "v_03": ("docs/build/dart_one_evening/img/03.png", 0), "v_04": ("docs/build/dart_one_evening/img/04.png", 0), "v_05": ("docs/build/dart_one_evening/img/05.png", 0), "v_06": ("docs/build/dart_one_evening/img/06.png", 0), "v_07": ("docs/build/dart_one_evening/img/07.png", 0), "v_08": ("docs/build/dart_one_evening/img/08.png", 0), "v_09": ("docs/build/dart_one_evening/img/09.png", 0), "v_10": ("docs/build/dart_one_evening/img/10.png", 0), "v_11": ("docs/build/dart_one_evening/img/11.png", 0), "v_12": ("docs/build/dart_one_evening/img/12.png", 0),
    "v_key": ("docs/next_version/set_before/machine/img/first_hour.png", 0), "d_bite": ("docs/next_version/drill_bite/img/bite.png", 0),
}
GAME = (.25, .355, .67, .472)
# drawings cut out of a page: (sheet, page, piece)
PAGES = {"u_c": ("docs/build/ELECTRONICS_BENCH.pdf", 4, (.14, .225, .86, .332)), "u_d": ("firmware/set_before/EVENING_D.pdf", 1, (.05, .552, .95, .835))}
def main():
    with tempfile.TemporaryDirectory() as t:
        for k, f in PDF.items():
            g = f"{R}/{f}"
            if k in "AH":
                g = f"{t}/{k}.pdf"; open(g, "wb").write(subprocess.run(["git", "-C", R, "show", f"{OLD}:{f}"], capture_output=True, check=True).stdout)
            subprocess.run(["pdfimages", "-png", g, f"{t}/{k}"], check=True)
        for n, (f, c) in P.items():
            if f == "E-page":            # the drawing of the pushing game, page 2 of the bench sheet
                subprocess.run(["pdftoppm", "-r", "150", "-f", "2", "-l", "2", "-png", "-singlefile", f"{R}/docs/build/ELECTRONICS_BENCH.pdf", f"{t}/E-page"], check=True); f, c = f"{t}/E-page.png", GAME
            p = f if f.startswith(t) else f"{R}/{f}" if "/" in f else f"{t}/{f[0]}-{int(f[1:]):03d}.png"
            m = Image.open(p).convert("RGBA"); b = Image.new("RGBA", m.size, "white"); b.alpha_composite(m); m = b.convert("RGB")
            if c: m = m.crop((int(c[0] * m.width), int(c[1] * m.height), int(c[2] * m.width), int(c[3] * m.height)))
            m.thumbnail((900, 900)); m.save(f"{OUT}/{n}.jpg", quality=62, optimize=True, progressive=True)
def pages():
    for n, (f, p, b) in PAGES.items():
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(["pdftoppm", "-r", "170", "-f", str(p), "-l", str(p), "-png", "-singlefile", f"{R}/{f}", t + "/p"], check=True); m = Image.open(t + "/p.png").convert("RGB")
        m = m.crop((int(b[0] * m.width), int(b[1] * m.height), int(b[2] * m.width), int(b[3] * m.height))); m.thumbnail((900, 900)); m.save(f"{OUT}/{n}.jpg", quality=70, optimize=True, progressive=True)
if __name__ == "__main__": main(); pages()
