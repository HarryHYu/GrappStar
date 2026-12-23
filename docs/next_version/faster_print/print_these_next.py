"""PRINT_THESE_NEXT.pdf: one page, the prints of the next two weeks in order. Minutes and grams come from attack/slice.json (the real Bambu Studio), pictures from the files.
python print_these_next.py [path of chromium]"""
import sys, os, json, base64, subprocess, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "attack")); from attack import *
H = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(H + "/attack/slice.json"))
IN = "Open as project, change nothing. "
# file, name, when, what, settings, look at
L = [("GARDEN_PULL_TEST_plate_PLA.3mf", "Eight pieces for the garden", "Now, first", "Sticks, screws and ploughs that you push into the ground and pull out with a luggage scale.", IN + "Check: layers 0.28, inside 100 %, brim 5.", "The screws stand straight, no layer splits when you bend them a little. Cut off the brim and the thin foot under the folded plough."),
     ("measuring_card.3mf", "White card", "Now", "The open wiper motor lies in it while you take photos. The photos measure the motor.", "Set by hand: <b>white</b> PLA, layers 0.2, no supports.", "It lies flat on the table, no corner curls up. The lines are easy to see."),
     ("round11_try_today_hard_pieces_PLA.3mf", "Small dart plate, hard", "Now, if the printer is free", "An open box for one battery cell, a key for the ON plug, a small tail cover.", "Set by hand: layers 0.2, inside 100 %, no supports.", "Clean the slots. Then the sheet of the small dart plate. No battery yet."),
     ("round11_try_today_soft_pieces_TPU.3mf", "Small dart plate, soft", "With the soft roll", "Soft bridge, soft rings, a soft dummy for the camera.", "Set by hand: layers 0.2, inside 100 %, <b>brim 3</b>, roll outside, not the AMS.", "The two small bridges stand on a tiny foot. Both there and not bent? Brim off, strings off."),
     ("3_dart_soft_parts_TPU.3mf", "Soft nose and clamps of the dart", "Same soft roll", "The rubbery nose and two battery clamps.", IN + "Check: TPU, inside 100 %, roll outside.", "Squeeze the nose: it comes back at once, no layer splits."),
     ("2_launcher_soft_parts_TPU.3mf", "Soft bumpers and fingers", "Same soft roll", "They stop the sled of the launcher and brake its rope drum.", IN + "Check: TPU, inside 100 %, roll outside.", "Squeeze a bumper flat: round again at once. The long side of the fingers is smooth."),
     ("0_try_the_keys_first_PLA_with_brim.3mf", "Four pieces for the steel bearing", "Before the first long plate", "They show whether the steel ring bearing fits, before you print for 11 hours.", IN + "Check: layers 0.2, inside 100 %, brim 8.", "The bearing goes in by hand. Wide or narrow side of the small key? Write it down and send it."),
     ("1_launcher_by_hand_PLA_1_of_7_with_brim.3mf", "The winch", "<b>Only when the chat says yes</b>", "Rope drum, frame and hand crank: the first big plate of the launcher. Runs all night.", IN + "Check: layers 0.2, inside 100 %, brim 8.", "All clean parts together weigh about 360 g. Much less: stop and write in the chat."),
     ("DRILL_ENDS_1_with_knob_PLA.3mf", "Four drill ends", "Only if the drill did not bite", "Four different points to turn into the ground by hand.", IN + "Check: layers 0.28, inside 100 %, brim 5.", "Points sharp, screws straight. The thin one bends most: look at its top end."),
     ("set_before_1_by_hand_PLA.3mf", "Two ground screws and a handle", "Only if the chat asks for it", "Screws that you turn in by hand with 1.5 kg of push, then pull.", IN + "Check: layers 0.28, inside 100 %.", "Break the thin stand off the point, file the point sharp."),
     ("quick_scoop_PLA.3mf", "Small scoop", "Only for a day on dry sand", "A small anchor for ten drops from 1 m. Never throw it.", IN + "Check: layers 0.28, <b>2 walls</b>, brim 8.", "Look at it in the last 20 minutes. No crack where arm and blade meet. Do not file."),
     ("FIRST_BLACK_PIECE_PPACF_with_brim.3mf", "First black piece", "Before any other black part", "A short plug. It shows whether the roll is dry and the bearing fits.", "First dry the roll for 12 hours. " + IN + "Glue stick on the plate, hardened nozzle.", "No popping while it prints. Layers hold, the plug goes into the bearing by hand.")]
def folder(p): return "kedge/pack_v39/print_now/" if "round11" in p else os.path.dirname(p) + "/"
def page():
    c = ""
    for i, (f, name, when, what, sett, look) in enumerate(L, 1):
        p = next(q for q in FILES if os.path.basename(q) == f and "pack_v37" not in q); s = S[f]; m = round(s["h"] * 60); t = f"{m} minutes" if m < 100 else f"{m} minutes ({m // 60} h {m % 60:02d})"
        parts = R.read(path(p)); lo, hi = np.min([v.min(0) for _, v, _ in parts], 0), np.max([v.max(0) for _, v, _ in parts], 0)
        k = min(1.9, 215 / max(hi[0] - lo[0], hi[1] - lo[1], (hi[2] - lo[2]) * 1.5)); q = [(n, (v - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0]) * k + [128, 128, 0], t_) for n, v, t_ in parts]
        pl = "TPU" if "TPU" in f else "PPA-CF" if "PPACF" in f else "PLA"; im = base64.b64encode(R.picture(q, {"PLA": "#5f8fc4", "TPU": "#d79a2b", "PPA-CF": "#5d646c"}[pl], 420)["Metadata/plate_1.png"]).decode()
        c += f'<div class=c><img src="data:image/png;base64,{im}"><div><h2>{i}. {name}</h2><p class=w>{when}</p><p class=n>{t}, {s["g"]:.0f} g, {dict(PLA="PLA", TPU="soft TPU")[pl] if pl != "PPA-CF" else "black PPA-CF"}</p><p>{what}</p><p><b>Settings.</b> {sett}</p><p><b>When done.</b> {look}</p><p class=f>{folder(p)}<br>{f}</p></div></div>'
    return f'''<!DOCTYPE html><meta charset=utf-8><title>Print these next</title><style>@page{{size:A4;margin:9mm 9mm 7mm}}*{{box-sizing:border-box;margin:0}}body{{font:7.7pt/1.24 "Liberation Sans",Arial;color:#000}}h1{{font-size:16pt}}.t{{font-size:8.6pt;margin:1mm 0 2mm}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:0 5mm}}.c{{display:grid;grid-template-columns:29mm 1fr;gap:2mm;border-top:.8pt solid #000;padding:1.3mm 0;break-inside:avoid;height:41.3mm;overflow:hidden}}.c img{{width:29mm}}h2{{font-size:9.6pt;line-height:1.1}}.w{{font-size:8.2pt}}.n{{font-weight:bold;font-size:8.2pt;margin-bottom:.5mm}}.f{{font:5.7pt "Liberation Mono",monospace;margin-top:.5mm}}</style>
<h1>Print these next</h1><p class=t>In this order. Drag the file into Bambu Studio and choose <b>Open as project</b>. Then compare time and grams with this page: a quarter more or less means that a setting is wrong. Do not press Arrange or Auto orient. No plate needs supports. Printer X2D, 0.4 nozzle, main nozzle. The label of the PLA roll says Bambu PLA Basic? Choose that: the time is then up to a third shorter, the grams stay. Times are calculated, none of these plates has been printed yet.</p><div class=g>{c}</div>'''
if __name__ == "__main__":
    chrome = sys.argv[1] if len(sys.argv) > 1 else "google-chrome"
    with tempfile.TemporaryDirectory() as d:
        open(d + "/a.html", "w").write(page()); subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={H}/PRINT_THESE_NEXT.pdf", d + "/a.html"], check=True, capture_output=True)
