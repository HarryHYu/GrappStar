"""PRINT_DOCTOR.pdf, one page: the launcher's prints one by one, look when, stop when, save what; and the plastic needed.   python page.py      Hours and grams come from doctor.json, list.json (nothing typed)"""
import os, sys, json, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../../../../base"); from tools.ready_to_print import RULE; D = json.load(open(H + "/doctor.json")); L = json.load(open(H + "/../print_these_next/list.json"))["plates"]
B, M, K = "1_launcher_by_hand_PLA_", "3_launcher_motor_side_PLA_", "5_launcher_strong_parts_PPACF_"
f = lambda n: D[next(k for k in D if k.startswith(n))]; hm = lambda m: f"{m // 60} h {5 * round(m % 60 / 5):02d}" if m % 60 < 58 else f"{m // 60 + 1} h"
w = lambda n, p: hm(f(n)["parts"][p]["whole_min"])
# name on the page, start of the file name, folder (p = plates beside this page, r = ready), what is risky, look and stop, what is saved when it stops
R = [("<b>Four pieces for the bearing</b>", "0_try", "r", "Two tiny keys on 23 mm&sup2; each, only the rim holds them", "Both keys there after 30 min", "Print it again, 47 min. <b>Do not go on before they fit</b>"),
     ("<b>Winch, turning parts</b>", B + "1a", "p", "Shaft 14 cm high on a foot of 26 mm", "After 3 h only the shaft still grows. It wobbles: stop", f"Drum, bearing plate, collar and keys are whole after {w(B+'1a','winch_drum')}. Print the shaft alone"),
     ("<b>Winch, frame and crank</b>", B + "1b", "p", "Two long flat feet: corners", "Edge of the frame lifts in the first hour: stop", f"Small gear after {w(B+'1b','launch_drive_gear')}. Frame and crank only at the very end"),
     ("<b>Soft bumpers, fingers</b>", "2_launcher", "r", "Strings are normal", "A bumper leans or tears after 2 h: stop", f"Two fingers after {w('2_launcher','soft_finger_1')}"),
     ("<b>Sled and axles</b>", B + "6a", "p", "The sled is a long thin lattice, 20 cm", "Look at the sled's ends after 1 and 2 h. An end lifts: stop, the sled must be flat", f"Sled whole after {w(B+'6a','launch_carriage')}, axle {w(B+'6a','launch_gear_stub')}, sleeve at the end"),
     ("<b>Big gear</b>", B + "6b", "p", "Little", "Teeth clean and round after 1 h", "Nothing. Start again"),
     ("<b>Right side plate</b>", B + "4", "r", "24 cm long, lies across the whole bed, no brim", "A corner lifts in the first 2 h: stop", "Nothing big before the end"),
     ("<b>Left side plate</b>", B + "3", "r", "The same", "The same", f"Four pins after {w(B+'3','spring_pin_1')}"),
     ("<b>Rear rail and red bar</b>", B + "7a", "p", "Rail 21 cm high", "A step sideways in the rail at any height: stop, the sled runs in it", f"Red bar after {w(B+'7a','safety_bar')}"),
     ("<b>Dummy dart</b>", B + "7b", "p", "Little", "Round and closed after 1 h", "Nothing. Weigh it: 255 g is the goal"),
     ("<b>Front rail</b>", B + "5a", "p", "22 cm high, the tallest piece", "The same", "Nothing. That is why it is alone"),
     ("<b>Wide fork</b>", B + "5b", "p", "14 cm high, moves most of all (0.1 mm)", "Arms straight after 2 h", "Nothing, but only 80 g"),
     ("<b>Small deck tile</b>", B + "5c", "p", "Corners. Needed only with the big tile", "A corner lifts in the first hour: stop", "Nothing"),
     ("<b>Big deck tile</b>", B + "2", "r", "24 x 23 cm, solid, no room for a brim. The dearest single piece", "Look at all 4 corners after 30 min, 1 h, 2 h. One lifts: stop at once, later it costs half a roll", "Nothing. One piece"),
     ("<b>Motor side 1</b>: motor plate", M + "1", "r", "Long flat plate, thin lid", "Corners of the lid in the first hour", f"Lid after {w(M+'1','frame_ebay_lid')}, one gear {w(M+'1','winch_idler_2')}"),
     ("<b>Motor side 2</b>: gear stand", M + "2", "r", "22 cm long foot", "Corners in the first 2 h", f"Only one contact lever before the end"),
     ("<b>Motor side 3</b>: main gear", M + "3", "r", "Little", "Teeth clean after 2 h", f"Bar and two levers after {w(M+'3','lever_1')}, small gear {w(M+'3','motor_pinion')}"),
     ("<b>Motor side 4a</b>: gears, shaft", M + "4a", "p", "Shaft 10 cm high on 22 mm", "After 4 h only the shaft still grows", f"All gears after {w(M+'4a','winch_gear')}. Print the shaft alone"),
     ("<b>Motor side 4b</b>: electronics box", M + "4b", "p", "Four long thin walls", "Corners in the first hour", "Nothing"),
     ("<b>Parts at the motor</b>", "4_launcher", "r", "Waits for your motor photos", "Test arm flat after 1 h", f"Rings and check sheet after {w('4_launcher','check_sheet')}, disc {w('4_launcher','motor_disc')}"),
     ("<b>Black a</b>: sled, pins, axle", K + "a", "p", "Black plastic shrinks more. The sled is long and has little under it: <b>the riskiest print of all</b>", "Popping, or an end of the sled lifts in the first 2 h: stop", f"Pins after {w(K+'a','spring_pin_4')}, keys {w(K+'a','bearing_key_1')}, sled {w(K+'a','launch_carriage')}"),
     ("<b>Black b</b>: fork, sleeve, shaft", K + "b", "p", "Three tall pieces, the longest black print", "Popping or many strings: stop, the roll is wet", f"Collar after {w(K+'b','winch_collar')}, sleeve {w(K+'b','launch_sleeve')}, the others at the end"),
     ("<b>Black c</b>: for the motor", K + "c", "p", "Little. <b>Not needed for the first spring</b>", "The same", f"Two gears after {w(K+'c','winch_gear')}, motor shaft {w(K+'c','motor_shaft')}"),
     ("<b>Black, at the motor</b>", "6_motor", "r", "Waits for your motor photos", "The same", f"Ring after {w('6_motor','motor_puck')}, disc {w('6_motor','motor_disc')}")]
def grams():
    now = [p for p in L if not p["folder"]]; g = lambda q: sum(p["grams"] for p in q); W = "white" ; pla = [p for p in now if p["plastic"].endswith("PLA") and "white" not in p["file"]]
    winch = next(p["grams"] for p in L if "winch" in p["file"]); s = lambda *n: sum(f(q)["g"] for q in n)
    hand = s(B + "1a", B + "1b", B + "6a", B + "6b", B + "7a", B + "7b", B + "5a", B + "5b", B + "5c", B + "2", B + "3", B + "4"); mot = s(M + "1", M + "2", M + "3", M + "4a", M + "4b", "4_launcher")
    return dict(pla=g(pla), white=g([p for p in now if "white" in p["file"]]), tpu=g([p for p in now if p["plastic"].endswith("TPU")]), first=g([p for p in L if "black" in p["file"]]), ends=g([p for p in L if "drill_ends" in p["file"] or "scoop" in p["file"] and p["folder"]]), winch=s(B + "1a", B + "1b"), hand=hand, mot=mot, black1=s(K + "a", K + "b"), black2=s(K + "c", "6_motor"), dart=f("round10")["g"])
def page():
    G = grams(); r = lambda x: f"{10 * round(x / 10)} g" if x > 100 else f"{x:.0f} g"; kg = lambda x: f"{x / 1000:.1f} kg"
    rows = "".join(f'<tr><td>{n}<br><span class=f>{next(x for x in D if x.startswith(k))}</span></td><td class=n>{hm(f(k)["min"])}<br>{f(k)["g"]:.0f} g</td><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for n, k, q, a, b, c in R)
    T = [("PLA, any colour", r(G["pla"]), f'{kg(G["hand"])} by hand, {kg(G["mot"])} motor side', f'{kg((G["pla"] + G["hand"] + G["mot"]) * 1.15)}: <b>five to six rolls of 1 kg</b>. Red bar: 40 g red'), ("PLA, white", r(G["white"]), "none", "rest of any white roll"), ("Soft TPU", r(G["tpu"]), "the same soft bumpers", "one roll"),
         ("Black PPA-CF", f'{r(G["first"])}, only the first piece', f'{r(G["black1"])} before the first spring, {r(G["black2"])} for the motor', f'{kg((G["first"] + G["black1"] + G["black2"]) * 1.15)}: <b>read on the label how much your roll holds</b>. The black dart ({r(G["dart"])}) comes on top and still waits')]
    t = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in T)
    return f"""<!DOCTYPE html><meta charset=utf-8><title>Print doctor</title><style>@page{{size:A4;margin:7mm 8mm 6mm}}*{{box-sizing:border-box;margin:0}}body{{font:7.6pt/1.16 "Liberation Sans",Arial;color:#000}}h1{{font-size:15pt}}h2{{font-size:10.5pt;margin:1.6mm 0 .6mm}}p{{margin:.7mm 0;font-size:8pt;line-height:1.2}}
table{{border-collapse:collapse;width:100%}}td,th{{border:.5pt solid #000;padding:.45mm 1mm;text-align:left;vertical-align:top}}th{{background:#e8e8e8}}.n{{white-space:nowrap}}.f{{font:5.1pt "Liberation Mono",monospace;letter-spacing:-.05pt}}</style>
<h1>Print doctor for the launcher</h1><p>In the order to print. <b>Letters (1a, 1b ...) are the old plates cut in smaller prints:</b> the same pieces at the same places. No print is a whole day any more. Times for Generic PLA, calculated. Nobody has printed any of these yet. All files lie in <b>base/print_sets/ready</b>.</p>
<p style='border:1.2pt solid #000;padding:.8mm 1.5mm'><b>{RULE}</b></p><p><b>For every print: look after 20 minutes, 1 hour, 2 hours.</b> Rim or corner lifts: stop, wash the plate with dish soap, dry it, start again. Threads in the air: pause, tweezers, the nozzle is very hot. A step sideways in all pieces: stop. One piece fell over: skip it (Skip Objects, if your printer has it), the others go on.</p>
<table><tr><th style="width:62mm">Print</th><th>Time, plastic</th><th style="width:37mm">What is risky</th><th style="width:41mm">Look, and stop when</th><th>What you can save</th></tr>{rows}</table>
<h2>Enough plastic?</h2><table><tr><th style="width:26mm">Roll</th><th style="width:33mm">The folder "Print these next", all of "now"</th><th style="width:48mm">The launcher</th><th>Together, with 15 % spare for failed prints</th></tr>{t}</table>
<p><b>Before every print: weigh the roll.</b> Take off the weight of an empty spool. What is left must be 50 g more than the print needs. Printing uses about 45 g in an hour. How much gets printed before 15 January is your choice: the folder first, then the winch ({r(G["winch"])}). All the other launcher parts can come after.</p><p><b>The three black prints:</b> first the small black piece from the folder "Print these next". Is it good, print a and b on the next two days. In between the roll lies in a closed box with drying bags. Popping or many strings: dry again. Black c can wait for the motor.</p>"""
if __name__ == "__main__":
    print({k: round(v) for k, v in grams().items()}); used = {k for n in R for k in D if k.startswith(n[1])}; print("not on the page:", sorted(set(D) - used))
    with tempfile.TemporaryDirectory() as d:
        open(d + "/a.html", "w", encoding="utf-8").write(page()); subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={H}/PRINT_DOCTOR.pdf", d + "/a.html"], check=True, capture_output=True)
