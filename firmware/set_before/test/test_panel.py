"""The hold button against the pretended board, in real time (about 6 s). python3 test_panel.py path/to/pretend"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import panel
b = panel.Board(cmd=[sys.argv[1], "0", "6"]); h = panel.Hold(b.send); seen = []
def run(s, hold=True):
    t = time.time() + s
    while time.time() < t:
        if hold: h.again()
        time.sleep(.1)
        while not b.lines.empty(): seen.append(b.lines.get())
    st = [panel.read_status(x) for x in seen if x.startswith("S ")]; return st[-1]
h.press("right"); s = run(.5); assert s["run"] == "-", "started in OFF"; h.up()
b.send("table"); run(.4); h.press("right"); s = run(1.2); assert s["run"] == "right", s
h.up(); s = run(.3); assert s["run"] == "-" and s["stop"] == "BUTTON", s
run(.3); h.press("left"); s = run(.8); assert s["run"] == "left", s
s = run(.8, hold=False); assert s["run"] == "-" and s["stop"] == "SILENT", ("the window hangs", s)
h.down = None; run(.4)
b.close(); print("window's button against the pretended board: PASS")
