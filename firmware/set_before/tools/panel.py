#!/usr/bin/env python3
"""The window for the screw motor. The motor turns only while you HOLD a button with the mouse.

    python3 panel.py                 finds the board on the USB cable
    python3 panel.py --port /dev/ttyACM0
    python3 panel.py --pretend       no parts at all: a pretended board (needs g++)

Let go, leave the button, click another window, close it, pull the cable: the motor stops. Needs pyserial (and tkinter for the window).
"""
import argparse
import os
import queue
import re
import subprocess
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
HOLD_MS = 100


class Hold:
    """Which button is down. No window in here, so it can be tested. send(text) gives one line to the board."""

    def __init__(self, send):
        self.send, self.down = send, None

    def press(self, name):
        self.down = name
        self.send("hold " + name)

    def again(self):                       # every 100 ms
        if self.down:
            self.send("hold " + self.down)

    def up(self):
        if self.down:
            self.down = None
            self.send("stop")


def read_status(line):
    """'S step=IN run=in turns=3.5 ...' as a dict, else None"""
    return dict(re.findall(r"(\w+)=(\S+)", line)) if line.startswith("S ") else None


PLAIN = {"BUTTON": "you let go", "SILENT": "the button line went silent", "TURNS": "all turns done", "LIMIT": "it turned too hard: the limit",
         "NO_COUNT": "no turn was counted for 2 seconds: blocked, or the turn contact is off", "NO_CURRENT": "no current: battery out, a wire off, or the little cut on the driver board is missing",
         "TIME": "it took too long", "BAD_READING": "something did not make sense", "-": ""}


LOOK = "Many turns do NOT mean deep. Look: do the rear wheels stand on the ground? Is the screw 8 cm in? Pull gently with the rover. Only then press 3."


class Board:
    def __init__(self, port=None, cmd=None):
        self.lines, self.ok = queue.Queue(), True
        if cmd:
            self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            self.w, self.r = self.p.stdin, self.p.stdout
        else:
            import serial
            self.w = self.r = serial.Serial(port, 115200, timeout=0.5, write_timeout=0.2)
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        try:
            while self.ok:
                b = self.r.readline()
                if b:
                    self.lines.put(b.decode("ascii", "replace").strip())
                elif hasattr(self, "p"):
                    break
        except Exception:
            pass
        self.ok = False

    def send(self, s):
        try:
            self.w.write((s + "\n").encode())
            self.w.flush()
        except Exception:
            self.ok = False

    def close(self):
        self.send("stop")
        self.ok = False
        try:
            self.w.close()
        except Exception:
            pass


def find_port():
    from serial.tools import list_ports
    p = [x.device for x in list_ports.comports() if x.vid == 0x303A]
    if len(p) != 1:
        sys.exit("I see %d small boards on USB. Plug in only the one of the screw motor, or say which: --port ..." % len(p))
    return p[0]


def window(board):
    import tkinter as tk
    root = tk.Tk()
    root.title("Screw motor")
    hold = Hold(board.send)
    big, mid = ("Liberation Sans", 20, "bold"), ("Liberation Sans", 14)
    top = tk.Label(root, text="looking for the board ...", font=big, width=38, height=2, bg="white")
    top.grid(row=0, column=0, columnspan=4, sticky="we")
    info = tk.Label(root, text="", font=mid, height=4, wraplength=620, bg="white")
    info.grid(row=1, column=0, columnspan=4, sticky="we")

    def word(r, c, label, text):
        tk.Button(root, text=label, font=mid, command=lambda: (hold.up(), board.send(text))).grid(row=r, column=c, sticky="we", padx=4, pady=4)

    def held(r, c, label, name):
        b = tk.Label(root, text=label, font=mid, relief="raised", bd=4, height=2, bg="#dddddd")
        b.grid(row=r, column=c, sticky="we", padx=4, pady=4)
        b.bind("<ButtonPress-1>", lambda e: (b.config(relief="sunken"), hold.press(name)))
        for ev in ("<ButtonRelease-1>", "<Leave>", "<Unmap>"):
            b.bind(ev, lambda e: (b.config(relief="raised"), hold.up()))

    tk.Label(root, text="On the table", font=mid).grid(row=2, column=0, sticky="w")
    word(2, 1, "table", "table")
    held(2, 2, "HOLD: right", "right")
    held(2, 3, "HOLD: left", "left")
    tk.Label(root, text="One small wheel", font=mid).grid(row=6, column=0, sticky="w")
    word(6, 1, "wheel", "wheel")
    held(6, 2, "HOLD: forward", "right")
    held(6, 3, "HOLD: back", "left")
    tk.Label(root, text="The work", font=mid).grid(row=3, column=0, sticky="w")
    word(3, 1, "1 ready", "ready")
    held(3, 2, "2 HOLD: screw in", "in")
    held(3, 3, "HOLD: out again", "out")
    word(4, 1, "3 it has let go", "letgo")
    held(4, 2, "4 HOLD: lift", "lift")
    held(4, 3, "5 HOLD: wind", "wind")
    word(5, 1, "off", "off")
    word(5, 2, "table, no counter", "nocount")
    tk.Label(root, text="Type, then Enter:", font=mid).grid(row=7, column=0, sticky="w")
    box = tk.Entry(root, font=mid)
    box.grid(row=7, column=1, columnspan=2, sticky="we", padx=4, pady=4)

    def typed(_=None):
        s = " ".join(box.get().lower().replace(",", ".").split())
        hold.up()
        if s.startswith("set "):
            board.send(s)
        else:
            info.config(text="Only settings here, like: set ohm 0.60")
        box.delete(0, "end")

    box.bind("<Return>", typed)
    root.bind("<FocusOut>", lambda e: hold.up())

    seen = [None]

    def tick():
        hold.again()
        while not board.lines.empty():
            ln = board.lines.get()
            s = read_status(ln)
            if s:
                top.config(text="%s   %s turns   %s mA" % (s["step"] if s["run"] == "-" else "TURNING " + s["run"], s["turns"], s["mA"]), bg="white" if s["run"] == "-" else "#ffe070")
                if s["step"] == "WHEEL" and seen[0] != "WHEEL":
                    info.config(text="A small wheel. It starts slowly. Without a turn contact the turns stay at 0.0: the film counts them.")
                if s["step"] == "SET" and seen[0] != "SET":
                    info.config(text=info.cget("text") + "\n" + LOOK)
                seen[0] = s["step"]
            elif ln.startswith("stopped: "):
                info.config(text="Stopped: " + PLAIN.get(ln.split()[1], ln) + ln[ln.index(" after"):] if " after" in ln else ln)
            elif ln.startswith("OK set "):
                info.config(text="Taken: " + ln[3:] + ". Forgotten when the board loses its power.")
            elif ln.startswith("NO "):
                if "let go of the button" not in ln or not info.cget("text").startswith("Stopped"):       # else it would wipe out why it stopped
                    info.config(text=ln[3:])
        if not board.ok:
            hold.down = None
            top.config(text="The board is gone. Cable?", bg="#ffb0b0")
        root.after(HOLD_MS, tick)

    tick()
    root.protocol("WM_DELETE_WINDOW", lambda: (hold.up(), board.close(), root.destroy()))
    root.mainloop()


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--port")
    a.add_argument("--pretend", action="store_true")
    a = a.parse_args()
    if a.pretend:
        import tempfile
        exe = os.path.join(tempfile.mkdtemp(), "pretend")
        subprocess.run(["g++", "-std=c++17", "-O2", "-o", exe, os.path.join(HERE, "..", "test", "pretend.cpp")], check=True)
        window(Board(cmd=[exe, "0.01"]))
    else:
        window(Board(port=a.port or find_port()))


if __name__ == "__main__":
    main()
