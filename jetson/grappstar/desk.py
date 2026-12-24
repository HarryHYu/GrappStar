"""Desktop window for the Jetson's own monitor: python3 -m grappstar desk [--sim] [serve options]

The same operator console as the web page, as a plain window (Tk): both cameras live, base, dart and mission status,
the mission buttons, the operator prompts and a big STOP. It talks to the operator server on this Jetson
(http://127.0.0.1:8080). If no server is running it starts one (`serve` with the options given here, for example
--sim) and stops it again when the window closes. The web page keeps working at the same time (phone, laptop).

Keys: Esc = STOP (anywhere), F11 = full screen on / off. Click the rover picture to set the target there.
"""
from __future__ import annotations

import io
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
import tkinter as tk
import urllib.error
import urllib.request
import uuid

from PIL import Image, ImageTk

JETSON_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAFE_CHOICE = re.compile(r"^(cancel|abort|no|back|stop|wait|hold|safe|retrieve|release and reshoot)", re.I)
TOKEN_RE = re.compile(r'<meta name="grappstar-token" content="([^"]*)">')

BG, PANEL, FG, DIM = "#14181d", "#1f252c", "#e8edf2", "#8a96a3"
GOOD, WARN, BAD, ACC = "#3fb950", "#d29922", "#f85149", "#58a6ff"
FONT = ("DejaVu Sans", 13)
FONT_B = ("DejaVu Sans", 13, "bold")
FONT_H = ("DejaVu Sans", 16, "bold")
MONO = ("DejaVu Sans Mono", 12)


class Api:
    """The operator server's HTTP API (same calls as the web page, with its session token)."""

    def __init__(self, url: str):
        self.url = url.rstrip("/")
        self.page = "desk" + uuid.uuid4().hex[:12]          # like the page on the phone: who pressed the last button must stay (App.operator_gone)
        self.token = ""

    def _get(self, path: str, timeout: float = 2.0) -> bytes:
        with urllib.request.urlopen(self.url + path, timeout=timeout) as r:
            return r.read()

    def refresh_token(self) -> None:
        m = TOKEN_RE.search(self._get("/").decode("utf-8", "replace"))
        self.token = m.group(1) if m else ""

    def status(self) -> dict:
        return json.loads(self._get(f"/api/status?page={self.page}", 2.0))

    def snapshot(self, cam: str) -> bytes:
        return self._get(f"/snapshot/{cam}.jpg", 3.0)

    def action(self, name: str, args: dict | None = None, _retry: bool = True) -> dict:
        req = urllib.request.Request(self.url + "/api/action/" + name, data=json.dumps(args or {}).encode(),
                                     method="POST", headers={"Content-Type": "application/json",
                                                             "X-GrappStar-Token": self.token, "X-GrappStar-Page": self.page, "Origin": self.url})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            try:
                j = json.loads(e.read())
            except Exception:
                j = {"ok": False, "msg": f"HTTP {e.code}"}
            if e.code == 403 and _retry:                    # server restarted: new session token
                self.refresh_token()
                return self.action(name, args, _retry=False)
            return j
        except Exception as e:
            return {"ok": False, "msg": f"no link to the rover server ({e})"}


class Feed(threading.Thread):
    """Fetches one camera's newest JPEG in the background; the window shows the latest."""

    def __init__(self, api: Api, cam: str, fps: float = 12.0):
        super().__init__(daemon=True)
        self.api, self.cam, self.dt = api, cam, 1.0 / fps
        self.jpeg: bytes | None = None
        self.seq = 0
        self.stopping = False

    def run(self) -> None:
        while not self.stopping:
            t0 = time.time()
            try:
                self.jpeg = self.api.snapshot(self.cam)
                self.seq += 1
            except Exception:
                time.sleep(0.5)
            time.sleep(max(0.0, self.dt - (time.time() - t0)))


def fmt(v) -> str:
    if v is None:
        return "-"
    if isinstance(v, float):
        return f"{v:.2f}"
    if isinstance(v, dict):
        return " ".join(f"{k}{v_}" for k, v_ in v.items())
    return str(v)


def lan_addresses() -> list:
    """IPv4 addresses of the WiFi and Ethernet interfaces (not loopback, docker or the USB gadget bridge)."""
    try:
        out = subprocess.run(["ip", "-4", "-o", "addr", "show"], capture_output=True, text=True, timeout=2).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    ips = []
    for line in out.splitlines():
        f = line.split()
        if len(f) > 3 and not f[1].startswith(("lo", "docker", "l4tbr", "usb", "br-", "veth")):
            ips.append(f[3].split("/")[0])
    return ips


class Desk:
    def __init__(self, root: tk.Tk, api: Api):
        self.root, self.api = root, api
        self.port = int(api.url.rsplit(":", 1)[1])
        self.st: dict = {}
        self.prompt_id = None
        self.busy = False
        root.title("GrappStar rover")
        root.configure(bg=BG)
        self.full = True
        root.attributes("-zoomed", True)
        root.bind("<Escape>", lambda e: self.stop())
        root.bind("<F11>", lambda e: self.toggle_full())

        root.columnconfigure(0, weight=1)
        root.columnconfigure(1, weight=0, minsize=640)
        root.rowconfigure(0, weight=1)

        # ---- left: cameras
        left = tk.Frame(root, bg=BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        left.columnconfigure(0, weight=1)
        left.rowconfigure(1, weight=3)
        left.rowconfigure(3, weight=2)
        self.lab_rover = tk.Label(left, text="Rover camera (click to set the target)", bg=BG, fg=DIM, font=FONT, anchor="w")
        self.lab_rover.grid(row=0, column=0, sticky="ew")
        self.img_rover = tk.Label(left, bg="black", cursor="crosshair", bd=0, highlightthickness=0, padx=0, pady=0)      # no border: with one
        # the label asks for 2 pixels more than its picture, the next picture fills them, and the window grows with every frame
        self.img_rover.grid(row=1, column=0, sticky="nsew")
        self.img_rover.bind("<Button-1>", self.click_rover)
        self.lab_dart = tk.Label(left, text="Dart camera", bg=BG, fg=DIM, font=FONT, anchor="w")
        self.lab_dart.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        self.img_dart = tk.Label(left, bg="black", bd=0, highlightthickness=0, padx=0, pady=0)
        self.img_dart.grid(row=3, column=0, sticky="nsew")
        self.feeds = {"rover": Feed(api, "rover"), "dart": Feed(api, "dart")}
        self.shown = {"rover": (-1, None), "dart": (-1, None)}
        for f in self.feeds.values():
            f.start()

        # ---- right: console
        right = tk.Frame(root, bg=PANEL, padx=14, pady=12)
        right.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)
        right.columnconfigure(0, weight=1)

        top = tk.Frame(right, bg=PANEL)
        top.grid(row=0, column=0, sticky="ew")
        top.columnconfigure(0, weight=1)
        tk.Button(top, text="STOP  (Esc)", command=self.stop, bg=BAD, fg="white", activebackground="#ff6b63",
                  font=("DejaVu Sans", 22, "bold"), height=1, relief="flat").grid(row=0, column=0, sticky="ew")
        tk.Button(top, text="ESTOP", command=self.estop, bg="#8b1a1a", fg="white", font=FONT_B, relief="flat",
                  width=8).grid(row=0, column=1, sticky="ns", padx=(8, 0))
        self.mode = tk.Label(right, text="", bg=PANEL, fg=WARN, font=FONT_B, anchor="w", justify="left", wraplength=600)
        self.mode.grid(row=1, column=0, sticky="ew", pady=(8, 0))

        self.section(right, 2, "Mission")
        self.mission = tk.Label(right, text="", bg=PANEL, fg=FG, font=FONT_H, anchor="w", justify="left")
        self.mission.grid(row=3, column=0, sticky="ew")
        self.steps = tk.Text(right, height=2, bg=PANEL, fg=DIM, font=FONT, relief="flat", wrap="word",
                             highlightthickness=0)
        self.steps.grid(row=4, column=0, sticky="ew")
        self.steps.tag_configure("now", foreground=ACC, font=FONT_B)
        self.steps.tag_configure("done", foreground=GOOD)
        row = tk.Frame(right, bg=PANEL)
        row.grid(row=5, column=0, sticky="ew", pady=4)
        for txt, name, conf in (("Preflight", "preflight", None), ("Start mission", "start", None),
                                ("Abort", "abort", "Abort the mission? The base and dart are stopped.")):
            self.button(row, txt, name, conf)
        row2 = tk.Frame(right, bg=PANEL)
        row2.grid(row=6, column=0, sticky="ew")
        for txt, name, conf in (("Cock", "cock", "Cock: about a minute of small moves. Treat it as LOADED from "
                                                 "the first move on: the spring stays drawn until a shot. "
                                                 "Everyone clear of the rail?"),
                                ("Retrieve", "retrieve", "The winch pulls the rope now and brings the dart home. Is everybody 3 m away from the rope, to the side, and behind the launcher?"),
                                ("Recover dart", "recover", "Recover the dart now? It releases if needed and the base reels it home."),
                                ("Clear fault", "clear", None)):
            self.button(row2, txt, name, conf)

        # prompt (the mission asks the operator)
        self.pframe = tk.Frame(right, bg="#2d333b", padx=10, pady=8, highlightbackground=WARN, highlightthickness=2)
        self.pframe.grid(row=7, column=0, sticky="ew", pady=8)
        self.ptitle = tk.Label(self.pframe, text="", bg="#2d333b", fg=WARN, font=FONT_B, anchor="w")
        self.ptitle.pack(fill="x")
        self.ptext = tk.Label(self.pframe, text="", bg="#2d333b", fg=FG, font=FONT, anchor="w", justify="left",
                              wraplength=600)
        self.ptext.pack(fill="x")
        self.pchoices = tk.Frame(self.pframe, bg="#2d333b")
        self.pchoices.pack(fill="x", pady=(6, 0))
        self.pframe.grid_remove()

        self.section(right, 8, "Target")
        trow = tk.Frame(right, bg=PANEL)
        trow.grid(row=9, column=0, sticky="ew")
        tk.Label(trow, text="range m", bg=PANEL, fg=DIM, font=FONT).pack(side="left")
        self.in_range = tk.Entry(trow, width=6, font=FONT)
        self.in_range.pack(side="left", padx=4)
        tk.Label(trow, text="bearing deg", bg=PANEL, fg=DIM, font=FONT).pack(side="left")
        self.in_bear = tk.Entry(trow, width=6, font=FONT)
        self.in_bear.insert(0, "0")
        self.in_bear.pack(side="left", padx=4)
        tk.Button(trow, text="Set", command=self.set_target, font=FONT, relief="flat", bg="#30363d",
                  fg=FG).pack(side="left", padx=4)
        self.button(trow, "Auto target", "target_auto", None, side="left")
        self.target = tk.Label(right, text="", bg=PANEL, fg=FG, font=FONT, anchor="w", justify="left",
                               wraplength=600)
        self.target.grid(row=10, column=0, sticky="ew")

        self.section(right, 11, "Base")
        self.base = tk.Label(right, text="", bg=PANEL, fg=FG, font=MONO, anchor="w", justify="left")
        self.base.grid(row=12, column=0, sticky="ew")
        self.section(right, 13, "Dart")
        self.dart = tk.Label(right, text="", bg=PANEL, fg=FG, font=MONO, anchor="w", justify="left")
        self.dart.grid(row=14, column=0, sticky="ew")
        self.section(right, 15, "Log")
        right.rowconfigure(16, weight=1)
        self.log = tk.Text(right, height=8, bg="#0d1117", fg=DIM, font=("DejaVu Sans Mono", 10), relief="flat",
                           wrap="word", highlightthickness=0)
        self.log.grid(row=16, column=0, sticky="nsew")
        self.toast = tk.Label(right, text="", bg=PANEL, fg=FG, font=FONT_B, anchor="w", wraplength=600,
                              justify="left")
        self.toast.grid(row=17, column=0, sticky="ew", pady=(6, 0))
        self.phone = tk.Label(right, text="", bg=PANEL, fg=DIM, font=FONT, anchor="w", justify="left")
        self.phone.grid(row=18, column=0, sticky="ew", pady=(6, 0))
        self.show_phone()

        # "Are you sure" is part of the window: a message box would block it, STOP and Esc included
        self.sure = tk.Frame(root, bg=BAD, padx=6, pady=6)
        box = tk.Frame(self.sure, bg=PANEL, padx=16, pady=14)
        box.pack()
        self.sure_text = tk.Label(box, text="", bg=PANEL, fg=FG, font=FONT_B, wraplength=560, justify="left", anchor="w")
        self.sure_text.pack(fill="x")
        srow = tk.Frame(box, bg=PANEL)
        srow.pack(fill="x", pady=(14, 0))
        tk.Button(srow, text="No, go back", font=FONT_B, relief="flat", bg="#30363d", fg=FG,
                  command=self.sure_close).pack(side="left", expand=True, fill="x", padx=(0, 8), ipady=8)
        self.sure_yes = tk.Button(srow, text="Yes", font=FONT_B, relief="flat", bg=BAD, fg="white")
        self.sure_yes.pack(side="left", expand=True, fill="x", ipady=8)

        threading.Thread(target=self.poll_status, daemon=True).start()
        self.tick()

    def ask_sure(self, text: str, yes: str, then) -> None:
        def go():
            self.sure_close()
            then()
        self.sure_text.configure(text=text)
        self.sure_yes.configure(text=yes, command=go)
        self.sure.place(relx=0.5, rely=0.5, anchor="center")
        self.sure.lift()

    def sure_close(self) -> None:
        self.sure.place_forget()

    def show_phone(self):
        """The page address a phone on the same WiFi opens (refreshed every 5 s: the WiFi may change)."""
        urls = [f"http://{ip}:{self.port}" for ip in lan_addresses()]
        self.phone.configure(text="Phone (same WiFi): " + ("  ".join(urls) if urls else "no network"))
        self.root.after(5000, self.show_phone)

    # ---- building blocks
    def section(self, parent, row, text):
        tk.Label(parent, text=text.upper(), bg=PANEL, fg=DIM, font=("DejaVu Sans", 11, "bold"),
                 anchor="w").grid(row=row, column=0, sticky="ew", pady=(10, 2))

    def button(self, parent, text, name, confirm, side="left"):
        b = tk.Button(parent, text=text, font=FONT, relief="flat", bg="#30363d", fg=FG, activebackground="#3d444d",
                      command=lambda: self.do(name, {}, confirm, text))
        b.pack(side=side, padx=(0, 6), pady=2)
        return b

    def say(self, msg: str, bad: bool = False):
        self.toast.configure(text=msg, fg=BAD if bad else GOOD)

    def do(self, name, args, confirm=None, yes="Yes", after=None):
        if confirm:
            return self.ask_sure(confirm, yes, lambda: self.do(name, args, after=after))

        def run():
            r = self.api.action(name, args)
            if after:
                self.root.after(0, lambda: after(r))
            self.root.after(0, lambda: self.say(f"{name}: {r.get('msg') or ('ok' if r.get('ok') else 'failed')}",
                                                not r.get("ok")))
        threading.Thread(target=run, daemon=True).start()

    # ---- actions
    def stop(self):
        self.sure_close()
        self.do("stop", {})

    def estop(self):
        self.sure_close()
        self.do("estop", {})

    def toggle_full(self):
        self.full = not self.full
        self.root.attributes("-zoomed", self.full)

    def set_target(self):
        try:
            r = float(self.in_range.get())
            b = float(self.in_bear.get() or "0")
        except ValueError:
            return self.say("Enter the target range in m", True)
        self.do("target_range", {"range_m": r, "bearing_deg": b})

    def click_rover(self, e):
        img = self.shown["rover"][1]
        if img is None:
            return
        w, h = img.width(), img.height()
        lw, lh = self.img_rover.winfo_width(), self.img_rover.winfo_height()
        x0, y0 = (lw - w) / 2, (lh - h) / 2
        u, v = (e.x - x0) / w, (e.y - y0) / h
        if 0 <= u <= 1 and 0 <= v <= 1:
            self.do("target_click", {"cam": "rover", "u": round(u, 4), "v": round(v, 4)})

    def answer(self, p, choice):
        def send():
            if self.prompt_id != p["id"]:
                return                          # the question has changed meanwhile
            for b in self.pchoices.winfo_children():
                b.configure(state="disabled")
            self.do("answer", {"prompt_id": p["id"], "choice": choice, "text": p.get("text", "")}, after=done)

        def done(r):
            if not r.get("ok"):                 # refused or no link: the buttons must work again
                for b in self.pchoices.winfo_children():
                    b.configure(state="normal")
        if p.get("danger") and not SAFE_CHOICE.match(choice) and choice != "Fire":      # Fire asks a second time anyway
            return self.ask_sure(f"Are you sure: {choice}?", choice, send)
        send()

    # ---- updates
    def poll_status(self):
        while True:
            try:
                self.st = self.api.status()
                self.st_err, self.st_t = "", time.monotonic()
            except Exception as e:
                self.st_err = str(e)
            time.sleep(0.25)

    def show_cam(self, cam, label):
        f = self.feeds[cam]
        if f.jpeg is None or f.seq == self.shown[cam][0]:
            return
        lw, lh = max(50, label.winfo_width()), max(50, label.winfo_height())
        try:
            im = Image.open(io.BytesIO(f.jpeg))
            s = min(lw / im.width, lh / im.height)
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
            ph = ImageTk.PhotoImage(im)
        except Exception:
            return
        label.configure(image=ph)
        self.shown[cam] = (f.seq, ph)

    def tick(self):
        try:
            self.update_view()
        finally:
            self.root.after(60, self.tick)

    def update_view(self):
        self.show_cam("rover", self.img_rover)
        self.show_cam("dart", self.img_dart)
        st = self.st
        if not st:
            self.mode.configure(text="Waiting for the rover server... " + getattr(self, "st_err", ""), fg=WARN)
            return
        self.mode.configure(text="SIMULATOR (nothing real moves)" if st.get("sim") else "HARDWARE",
                            fg=WARN if st.get("sim") else GOOD)
        if time.monotonic() - getattr(self, "st_t", 0.0) > 2.0:
            self.mode.configure(fg=BAD, text="NO LINK to the rover server: everything here is OLD. Treat the launcher as "
                                             "loaded. To stop the motor pull the yellow plug by its string.")
            return
        ms = st.get("mission") or {}
        if ms.get("state") == "RUNNING" and ms.get("step") in ("CHECK", "TOW"):
            self.mode.configure(fg=WARN, text="Watch the rear wheels. They lift: STOP.")
        launcher = (st.get("base") or {}).get("launcher")
        if launcher in ("LOADED", "NOT_KNOWN_SAFE"):
            self.mode.configure(fg=BAD, text="LAUNCHER LOADED: hands off the rail" if launcher == "LOADED" else
                                "Launcher state not known: treat it as LOADED")
        base = st.get("base") or {}
        if base.get("flew"):
            self.mode.configure(fg=BAD, text="THE DART PROBABLY FLEW: go and look, from 2 m away first. Then press Recover dart.")
        elif base.get("look"):
            self.mode.configure(fg=BAD, text=f"GO AND LOOK, from 2 m away first. {base['look']} Then press Recover dart.")
        if st.get("warn"):
            self.mode.configure(fg=BAD, text=self.mode.cget("text") + "\n" + st["warn"])
        cams = st.get("cams", {})
        for cam, lab, name in (("rover", self.lab_rover, "Rover camera (click to set the target)"),
                               ("dart", self.lab_dart, "Dart camera")):
            c = cams.get(cam, {})
            txt = f"{name}   {'%.0f fps' % c['fps'] if c.get('connected') and c.get('fps') else 'NO VIDEO'}"
            lab.configure(text=txt, fg=DIM if c.get("connected") else BAD)

        m = st.get("mission", {})
        state, step = m.get("state", ""), m.get("step", "")
        col = {"RUNNING": ACC, "DONE": GOOD, "FAILED": BAD, "ABORTED": WARN}.get(state, FG)
        self.mission.configure(text=f"{state}  {step}" + (f"   {m['error']}" if m.get("error") else ""), fg=col)
        done = {h.get("state") for h in m.get("history", [])}
        self.steps.configure(state="normal")
        self.steps.delete("1.0", "end")
        for s in m.get("steps", []):
            tag = "now" if s == step and state == "RUNNING" else ("done" if s in done else "")
            self.steps.insert("end", s.replace("_", " ").lower(), tag)
            self.steps.insert("end", "  ")
        self.steps.configure(state="disabled")

        p = m.get("prompt")
        if p and p.get("id") != self.prompt_id:
            self.sure_close()
            self.prompt_id = p.get("id")
            self.ptitle.configure(text=("DANGER: " if p.get("danger") else "Confirm: ") + str(p.get("step", "")))
            self.ptext.configure(text=p.get("text", ""))
            for w in self.pchoices.winfo_children():
                w.destroy()
            for c in p.get("choices", []):
                danger = p.get("danger") and not SAFE_CHOICE.match(c)
                tk.Button(self.pchoices, text=c, font=FONT_B, relief="flat", bg=BAD if danger else "#30363d",
                          fg="white" if danger else FG, command=lambda c=c, p=p: self.answer(p, c)).pack(
                    side="left", padx=(0, 6), pady=2)
            self.pframe.grid()
        elif not p and self.prompt_id is not None:
            self.prompt_id = None
            self.sure_close()
            self.pframe.grid_remove()

        t = st.get("target") or {}
        if t.get("range_m") is not None:
            self.target.configure(text=f"{t['range_m']:.2f} m, bearing {t.get('bearing_deg', 0):.0f} deg.  "
                                       f"{t.get('move') or ('the rover stands right' if t.get('in_place') else t.get('msg') or '')}")
        else:
            self.target.configure(text="no target: click the rover picture or type a range")

        b = st.get("base", {})
        bl = b.get("link", {}) or {}
        if not bl.get("connected"):
            self.base.configure(text="NOT CONNECTED  " + (bl.get("last_error") or "")[:70], fg=BAD)
        else:
            lines = [f"state {fmt(b.get('state'))}   phase {fmt(b.get('phase'))}   launcher {fmt(b.get('launcher'))}",
                     f"cock {fmt(b.get('cock_deg'))} deg   line {fmt(b.get('line_m'))} m   tension {fmt(b.get('tension_n'))} N",
                     f"motor {fmt(b.get('amps'))} A   battery {fmt(b.get('vbat'))} V   switches {fmt(b.get('sw'))}",
                     f"fault {fmt(b.get('fault'))}"]
            self.base.configure(text="\n".join(lines), fg=BAD if b.get("fault") else FG)

        d = st.get("dart", {})
        dl = d.get("link", {}) or {}
        if not dl.get("connected"):
            self.dart.configure(text="NOT CONNECTED  " + (dl.get("last_error") or "")[:70], fg=BAD)
        else:
            lines = [f"phase {fmt(d.get('phase'))}   {fmt(d.get('seq'))}   armed {fmt(d.get('armed'))}",
                     f"battery {fmt(d.get('batt_V'))} V ({fmt(d.get('batt'))})   {fmt(d.get('orient'))}   "
                     f"tilt {fmt(d.get('tilt_deg'))} deg",
                     f"fault {fmt(d.get('fault'))}   warnings {', '.join(d.get('warnings') or []) or '-'}",
                     f"in the ground: {fmt(d.get('ground'))} {d.get('ground_why') or ''}"]
            self.dart.configure(text="\n".join(lines), fg=BAD if d.get("fault") else FG)

        log = "\n".join(st.get("log", [])[-40:])
        if log != getattr(self, "_log", None):
            self._log = log
            self.log.configure(state="normal")
            self.log.delete("1.0", "end")
            self.log.insert("end", log)
            self.log.see("end")
            self.log.configure(state="disabled")


def server_up(api: Api) -> bool:
    try:
        api.status()
        return True
    except Exception:
        return False


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    port = 8080
    if "--port" in argv:
        port = int(argv[argv.index("--port") + 1])
    api = Api(f"http://127.0.0.1:{port}")
    try:                                         # the screen first: without one no server may stay behind and keep the camera
        root = tk.Tk()
    except tk.TclError:
        print("I find no monitor. Sit at the Jetson's own screen, open a terminal there and type the same line (over ssh it can't work).")
        return 1
    root.withdraw()                              # not shown before the server answers
    proc = None
    try:
        if not server_up(api):
            os.makedirs(os.path.join(JETSON_DIR, "runs"), exist_ok=True)
            print("starting the rover server: serve " + " ".join(argv))
            with open(os.path.join(JETSON_DIR, "runs", "desk_server.log"), "a") as logf:
                proc = subprocess.Popen([sys.executable, "-m", "grappstar", "serve", *argv], cwd=JETSON_DIR,
                                        stdout=logf, stderr=subprocess.STDOUT)
            t0 = time.monotonic()
            while not server_up(api):
                if proc.poll() is not None or time.monotonic() - t0 > 40:
                    print("the rover server did not start (see jetson/runs/desk_server.log)")
                    return 1
                time.sleep(0.5)
        elif argv:
            print("a rover server is already running: the options given here are ignored (close it to change them)")
        api.refresh_token()
        root.deiconify()
        Desk(root, api)
        signal.signal(signal.SIGINT, lambda *_: root.quit())       # Ctrl+C in the terminal closes the window too
        root.mainloop()
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        if proc:
            proc.terminate()
            try:
                proc.wait(5)
            except Exception:
                proc.kill()
    return 0


if __name__ == "__main__":
    sys.exit(main())
