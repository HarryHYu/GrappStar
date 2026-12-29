# GrappStar rover software (Jetson)

The program of the rover's own small computer: it looks through the cameras, aims the launcher, runs the whole mission and shows the operator a web page.

**State, December 2026:** installed and tried on the real Jetson with its webcam and with bare boards. A whole mission ran only against simulated machines. **Where to begin:** without a Jetson with [the simulator](../docs/README_long.md#try-it-without-any-hardware), with one with [section 1](#1-get-the-code).

This folder is the software that runs on the rover's Jetson Orin Nano. It talks to the base station (USB serial),
the KEDGE dart (WiFi), and two cameras, and it serves the operator page in a web browser.

Run everything from this folder (`jetson/`) with `python3 -m grappstar <command>`.
Every command has `--help`, for example `python3 -m grappstar serve --help`. If this README and `--help`
disagree, `--help` is right (and please fix this README).

Marked **NOT VERIFIED** below: things nobody has checked on the real hardware yet.

**Checked on the real Jetson (11 Dec 2026, JetPack 6.2 L4T R36.4.7, Python 3.10, numpy 1.26):** install,
`check_env` (no problems), `selftest` ALL PASS, fast tests (15 min), operator page in sim from a laptop to DONE, the desk window with the real Kiyo X, Kiyo X
intrinsics (`calib/intrinsics.json`). Found there:

- An old `pip install opencv-python` in `~/.local` hides NVIDIA's OpenCV (no GStreamer). Fix:
  `python3 -m pip uninstall opencv-python`; `check_env` must then show OpenCV 4.8.0 with GStreamer YES.
- Firefox on JetPack 6.2 is a snap and does not start. On the Jetson's own screen use `python3 -m grappstar desk`
  (a desktop window, no browser); phones and laptops still use the web page.
- Kiyo X USB ID is 1532:0e06 (the rule now has it). 1280x720 MJPG gives about 50 fps in room light, 1080p 30.
- The lens calibration (`calib/intrinsics.json`) is used from 12 Dec on; before that the app ignored it until
  `calibrate mount` was done. Ranges stay marked rough until the camera is mounted and `calibrate mount` is run.
- Base board (12 Dec, bare ESP32-S3 on USB, the older firmware base-2.0.0): ping, status, STOP and restart
  work; 10 min of ping + status, about 22,000 commands, 0 errors, ping median 1.8 ms, max 8.1 ms. Not tested: motors,
  switches, battery sense, unplugging USB while the app runs.
- Dart board (12 Dec, bare XIAO on USB, the older firmware v4.4): boots, KEDGE WiFi, status (127 reads, 0 errors) and stop.
  It was reported very hot after about 40 min. Warm is normal with the WiFi on; if you cannot keep a finger on it, unplug
  it and look for a short before powering it again (firmware/dart/README.md).
- Joining KEDGE on the built-in WiFi takes the Jetson off the home network, and it did not rejoin by itself afterwards
  (about 20 min offline). Plug in Ethernet before a dart test.
- Capture dongle (13 Dec, no receiver): USB 534d:0021, YUYV 720x480 at 30 fps, 30 s with 0 failed reads, black frames.
  Fixed names installed: /dev/grappstar-base and /dev/grappstar-dartcam work. The first base command right after
  plugging in can come back BAD_JSON (board still booting); retry.
- The calibration board can be a laptop screen: show a 10 x 7 square board full screen, measure a square
  (it was 21 mm on the laptop used) and pass it as `--square`.

## Contents

0. What you need
1. Get the code
2. Install
3. Test with no hardware
4. Plug in the base
5. Cameras
6. Dart WiFi (and how the operator connects)
7. Calibrate the rover camera (7b: the dart camera)
8. Operator page tour and a full dry mission in sim
9. First real mission checklist
10. Troubleshooting
11. File map
12. Re-learn on your own footage
13. How well the dart vision works (synthetic tests)

## Command summary

| Command | What it does |
|---|---|
| `python3 -m grappstar desk` | desktop window on the Jetson's monitor: both cameras, STOP (Esc), mission, prompts, target, base, dart, log. Starts the server itself and stops it (and the cameras) when the window closes. `desk --sim` for the simulator |
| `python3 -m grappstar serve` | operator page at `http://<jetson>:8080`. Options: `--sim`, `--port 8080`, `--base /dev/grappstar-base`, `--dart 192.168.4.1`, `--rover-cam /dev/grappstar-rovercam`, `--dart-cam /dev/grappstar-dartcam`, `--fourcc YUYV` or `MJPG` |
| `python3 -m grappstar cameras` | list cameras and the formats they offer |
| `python3 -m grappstar base status` / `ping` / `monitor` | talk to the base. `monitor` prints telemetry live (Ctrl+C stops). Only one program can hold the base port at a time (serve, monitor, console, cmd): a second one says "port busy" |
| `python3 -m grappstar base cock` / `fire` / `tow --max-n 40` / `reel` / `retrieve` | one base action. The command stays until the action has ended (the base stops its motor when nobody talks to it), Ctrl+C stops it. `fire` asks you to type FIRE. `base stop` lets a held tow go |
| `python3 -m grappstar base cmd '<json>'` | send one raw command, e.g. `'{"cmd": "status"}'` |
| `python3 -m grappstar base console` | one connection that prints telemetry (twice a second) and every event, and sends what you type: a word (`stop`, `estop`, `status`), a word with `key=value` pairs (`reel duty=0.3 max_n=20 until=stop`) or a JSON line. `quit` ends. Use it for calibration (watch the tension, type `stop`) |
| `python3 -m grappstar dart status` | one dart status reading |
| `python3 -m grappstar dart key <c> --hold <s>` | hold a dart motor key for s seconds |
| `python3 -m grappstar dart auto` / `release` / `flightlog` | auto anchor, release sequence, download the flight log |
| `python3 -m grappstar mockbase --pty` | fake base for testing; prints a pty path to use as `--base` |
| `python3 -m grappstar calibrate intrinsics` / `mount` | rover camera calibration (step 7) |
| `python3 -m grappstar.vision.calibrate dart --images ...` | dart camera (fisheye) calibration (step 7b) |
| `python3 -m grappstar replay <logdir>` | re-run the vision on a recorded mission |
| `python3 -m grappstar learn extract` / `latency` / `flight` / `terrain` | re-learn the vision numbers on your own footage (section 12) |
| `python3 -m grappstar selftest` | run checks that need no hardware |

---

## 0. What you need

- Jetson Orin Nano Super with JetPack 6.2 on its SD card (already done in August: hostname `GrappStar`).
- Internet for the Jetson during install (home WiFi or Ethernet).
- A way to type on it: monitor and keyboard, or SSH from the Mac: `ssh <your user>@GrappStar.local`
  (or its IP address: `hostname -I` on the Jetson shows it).
- For later steps: the base station (ESP32-S3 DevKitC-1) and a USB cable, the Razer Kiyo X, the RC832 receiver and
  the DIGITNOW USB capture dongle, the KEDGE dart, a phone or laptop for the operator page.
- A printed checkerboard for step 7.

Two things learned in August that this kit works around:

- snap is broken on JetPack 6.2. Use `apt` for everything, never `snap`.
- numpy must stay below 2. pip once upgraded it to 2.x and broke system packages. The install keeps it at 1.x.

## 1. Get the code

Only the webcam demo, and never used Linux? One page is enough: `docs/build/JETSON_FIRST.pdf`.

On the Jetson:

```bash
wget -nv -O- https://raw.githubusercontent.com/HarryHYu/GrappStar/dart-v1/scripts/get.sh | bash -s jetson
cd ~/GrappStar/jetson
```

- The first line gets only what the Jetson needs, about 10 MB (the whole project is more than 6 GB). Wait for the word DONE.
- After a break: the same line again, it goes on where it stopped. To update later: the same line again.

## 2. Install

```bash
cd ~/GrappStar/jetson
bash setup/install.sh
```

It asks for your password (sudo). What it does, in order:

1. apt installs `python3-numpy python3-serial python3-pytest python3-pip v4l-utils network-manager`.
2. OpenCV: JetPack normally already has OpenCV for Python (NVIDIA's build, with GStreamer). If `import cv2` already
   works the script leaves it alone. Only if it is missing does it run `apt install python3-opencv`.
   Why not `pip install opencv-python`? The pip version has no GStreamer, carries its own JPEG and video libraries
   (August's JPEG mismatch was exactly this kind of clash), and can drag numpy up to 2.x.
3. `pip install --user -r requirements.txt` for anything apt did not provide. The file pins `numpy>=1.21,<2`.
4. Adds you to the groups `dialout` (serial ports) and `video` (cameras).
5. Installs `setup/99-grappstar.rules` so the devices get fixed names:
   `/dev/grappstar-base`, `/dev/grappstar-base-uart`, `/dev/grappstar-rovercam`, `/dev/grappstar-dartcam`.
   `/dev/grappstar-base` needs the base's USB serial number: step 4 sets it. Until then that name is missing.
6. Runs `setup/check_env.py` and prints a report.

Then **log out and back in** (or `sudo reboot`) so the new groups work.

Check any time with:

```bash
python3 setup/check_env.py
```

Look for: numpy 1.x, cv2 with `V4L2 YES` (and `GStreamer YES` on the Jetson), pyserial, groups dialout and video yes.

Optional: start the operator page automatically at boot (do this after step 3 works):

```bash
bash setup/install.sh --service
systemctl status grappstar          # should say "active (running)"
journalctl -u grappstar -f          # live log, Ctrl+C to leave
```

The service runs `python3 -m grappstar serve --port 8080` as your user from this folder, and restarts it if it
crashes. While the service runs, do not also start `serve` by hand (both want port 8080). Stop it with
`sudo systemctl stop grappstar`, remove it from boot with `sudo systemctl disable --now grappstar`.

Optional: onnxruntime-gpu for a GPU terrain model. Not needed to run anything. See the note at the bottom of
`requirements.txt` (Jetson AI Lab wheel, NOT VERIFIED).

Optional: maximum performance mode (already set in August): `sudo nvpmodel -q` shows the mode. `jtop` shows load.

## 3. Test with no hardware

Nothing needs to be plugged in for this step. It also works on a PC.

```bash
cd ~/GrappStar/jetson
python3 -m pytest                  # all tests; ends with "N passed"
python3 -m grappstar selftest      # quick checks, prints PASS or FAIL per check
python3 -m grappstar serve --sim   # operator page with a simulated base, dart and cameras
```

With `serve --sim` running, open the page:

- on the Jetson itself: `http://localhost:8080`
- from the Mac or phone on the same network: `http://GrappStar.local:8080` or `http://<jetson IP>:8080`
  (find the IP with `hostname -I`).

You should see both camera views moving (simulated) and base and dart status updating. Ctrl+C in the terminal
stops the server. Step 8 walks through a whole simulated mission.

Test the real base client against a fake base (two terminals):

```bash
python3 -m grappstar mockbase --pty           # terminal 1: prints a path like /dev/pts/5
python3 -m grappstar base ping --base /dev/pts/5    # terminal 2, using the path it printed
```


## 4. Plug in the base

**Battery unplugged.** For this step the base runs from USB only: the Jetson's USB powers the DevKitC. Do not connect
the big battery or the motor yet (if you are following the build guide, they are already wired: battery
unplugged, just check the USB port). Any time you change wiring, unplug the battery first.

Why this step matters: the base (ESP32-S3 DevKitC) and the dart (XIAO ESP32S3) show up on USB with the same ID,
303a:1001. To tell them apart, the Jetson remembers the base's own USB serial number (each board has a different
one, it looks like `F4:12:FA:12:34:56`). Then `/dev/grappstar-base` only ever points at the base.

1. Battery unplugged. Unplug the dart's USB cable from the Jetson if it is plugged in. Only the base may be plugged
   in by USB for this step.
2. Plug a USB cable from the Jetson into the DevKitC port marked **USB** (the ESP32-S3 native port), not the one
   marked UART or COM. Check it is seen:

   ```bash
   lsusb                              # expect a line with 303a:1001 (Espressif)
   ls /dev/ttyACM*                    # expect /dev/ttyACM0
   ```

3. Save the base's serial number:

   ```bash
   bash setup/install.sh --no-apt
   ```

   It prints `ESP32-S3 board on /dev/ttyACM0, serial ...` and asks "Is only the base plugged in?". Answer `y`.
   It writes the serial into the installed rule and prints `base serial ...`.
   If it says more than one board is plugged in, unplug the dart and run it again.
   By hand instead: `udevadm info -q property -n /dev/ttyACM0 | grep ID_SERIAL_SHORT`, then
   `bash setup/install.sh --no-apt --base-serial <that value>`. Running install.sh again later keeps the saved
   serial. New base board? Run it again with `--base-serial <new value>`.
4. Unplug the base's USB cable and plug it back in. Check the name appeared:

   ```bash
   ls -l /dev/grappstar-base
   ```

   `/dev/grappstar-base -> ttyACM0` means it worked. If you used the UART port instead you get
   `/dev/grappstar-base-uart`; move the cable to the USB port.
5. Talk to it:

   ```bash
   sudo systemctl stop grappstar       # only if you installed the service: it holds the port and the cameras
   python3 -m grappstar base ping      # expect a reply with "ok": true
   python3 -m grappstar base status
   python3 -m grappstar base monitor   # telemetry lines about 10 per second, Ctrl+C stops
   ```

6. Only after this works, and following the base build guide: battery unplugged, wire the power side, then
   connect the battery last.

Now the dart may be plugged into the Jetson by USB too: it never gets the base's name. As a second guard, the
software only treats a port as the base once a valid base reply (a C1 JSON line) arrives, so it never sends base
commands to the dart.

The base firmware must use the native USB CDC (Arduino IDE: "USB CDC On Boot: Enabled", "USB Mode: Hardware CDC and
JTAG"). The base talks JSON lines (contract C1, `firmware/base/PROTOCOL.md`).

## 5. Cameras

**Battery unplugged** before connecting the RC832 receiver's power. Always screw the antennas onto the RC832 and onto
the dart's Caddx Ant VTX before powering them: a VTX powered without an antenna can burn out.

1. Plug in the Kiyo X and the DIGITNOW capture dongle (USB). Connect the RC832 video out (yellow) to the dongle's
   video in. Battery unplugged while you wire the RC832 power; power it as its label says (NOT VERIFIED which
   supply on the rover).
2. If the boot service is installed, stop it first (it holds the cameras): `sudo systemctl stop grappstar`.
   List the cameras:

   ```bash
   python3 -m grappstar cameras
   ls -l /dev/grappstar-rovercam /dev/grappstar-dartcam
   ```

   If a name is missing, run `lsusb`, find the camera's `ID vvvv:pppp`, and fix the line in
   `setup/99-grappstar.rules` (both IDs verified: Kiyo X 1532:0e06, dongle 534d:0021). Then rerun
   `bash setup/install.sh --no-apt` and replug.
3. See exactly which formats each camera offers:

   ```bash
   v4l2-ctl -d /dev/grappstar-rovercam --list-formats-ext
   v4l2-ctl -d /dev/grappstar-dartcam --list-formats-ext
   ```

   Look for `YUYV` and `MJPG` and the sizes listed under each.
4. Pick the format. The software always asks for a format explicitly, because on JetPack the default path through
   NVIDIA's JPEG library failed in August (Cheese crashed). Default is YUYV:

   ```bash
   python3 -m grappstar serve --fourcc YUYV     # safe, works at lower resolutions
   python3 -m grappstar serve --fourcc MJPG     # needed for 1920x1080 on the Kiyo X
   ```

   If the picture is black or you see JPEG errors with one, try the other.
5. Dart video: power the dart (its VTX transmits). On the RC832, press the button to step through channels until
   the picture is clean. The RC832 must be on the same band and channel as the Caddx Ant VTX (the VTX shows its
   channel with its LED or button; see its manual). Snow means wrong channel, no antenna, or too far.
6. Start `serve` and check both views on the page. The dart view is analog: some snow and dropouts are normal,
   and the software marks bad frames and skips them for vision.
7. The dart camera is a fisheye: calibrate it once (section 7b). The analysis works on the interlaced frames as
   they come (`--deinterlace none`, the default; it was tested that way). Its video reaches the Jetson a little late
   (the capture delay, 0.06 s assumed): measure it after the first shots (section 12, step 1).

## 6. Dart WiFi (and how the operator connects)

The dart is a WiFi access point: name **KEDGE**, password **grappstar**, address **192.168.4.1**. The Jetson must
join it to control the dart. At the same time the operator's phone or laptop must reach the Jetson's page.

### The plan

- The Jetson's built-in WiFi joins KEDGE. Always.
- The operator connects in one of three ways. **Start with A** (nothing extra to buy). Move to B or C for real
  missions if A is slow or drops.

| Option | Operator connects to | Page address | Good | Bad |
|---|---|---|---|---|
| A | KEDGE too | `http://<Jetson KEDGE IP>:8080` | nothing extra, simplest | all video goes through the dart's small ESP32 radio, which also carries the dart's own commands. NOT VERIFIED how well it copes |
| B | Jetson hotspot GRAPPSTAR-ROVER on a USB WiFi adapter | `http://10.42.0.1:8080` | separate radio for video | needs a USB WiFi adapter with Linux AP mode support |
| C | travel router plugged into the Jetson's Ethernet | Jetson's address on the router | most reliable | one more box to power |

The ESP32 access point allows only a few clients at once (4 by default), so with option A keep it to the Jetson and
one operator device.

### Join KEDGE from the Jetson

Do the install (step 2) first: once the built-in WiFi is on KEDGE, the Jetson has no internet through it.

Power the dart, then on the Jetson:

```bash
nmcli device                                  # find the WiFi interface, usually wlP1p1s0
nmcli device wifi list                        # KEDGE should be listed
sudo nmcli device wifi connect KEDGE password grappstar ifname wlP1p1s0 name kedge
# KEDGE has no internet: never use it as the default route
# keep retrying when the dart is off, and prefer it over home WiFi
sudo nmcli connection modify kedge ipv4.never-default yes ipv6.method ignore \
    connection.autoconnect yes connection.autoconnect-priority 10 connection.autoconnect-retries 0
ping -c 3 192.168.4.1
python3 -m grappstar dart status
```

Replace `wlP1p1s0` if `nmcli device` shows a different name. Back to home WiFi for updates:
`nmcli connection up <home wifi name>` (list names with `nmcli connection show`).
Note: with priority 10, the Jetson picks KEDGE whenever the dart is on.

Dart commands:

```bash
python3 -m grappstar dart status            # phase, battery, motors
python3 -m grappstar dart key 2 --hold 1.0  # hold "leg out" (the righting leg) for 1 s
python3 -m grappstar dart auto              # auto anchor sequence (righting first if the dart is not belly down)
python3 -m grappstar dart release           # release sequence
python3 -m grappstar dart flightlog         # download the last flight log
```

Dart keys (firmware v5.2): `1` pods down, `!` pods up, `2` righting leg out (over the nose), `@` leg back (fold), `3` drills in,
`#` drills out. Quote the symbols in the shell, e.g. `dart key '!' --hold 1.0`. `4` and `$` do nothing: `no foot on this dart`.

### Tell the Jetson how the IMU sits in the dart

The dart's flight log is in the BNO085 chip's own axes. The bench test in `firmware/dart/BENCH_TEST.md` (step 7)
finds how the chip sits in the hull. Write it as three entries: which chip axis points along the nose (body x),
which points left (body y) and which points up when the dart lies level (body z), with a minus sign where the chip
axis points the other way. Examples: `x,y,z` (chip matches the dart), `y,-x,z` (chip turned 90 degrees). Put it in
`settings.json` (below) as `"imu_axes": "y,-x,z"`, or pass `--imu-axes y,-x,z` to `serve`. A mirrored entry (for
example `y,x,z`) is refused: one sign is wrong.

### Settings file

Copy `settings.example.json` to `settings.json` in this folder and edit it once. `serve` (and the boot service)
read it, so you do not have to type options. Options typed on the command line still win. Keys: `base`, `dart`,
`rover_cam`, `dart_cam`, `fourcc`, `rover_fourcc`, `rover_size`, `dart_size`, `tow_limit`, `tip_pull_n` (tipping test, section 9; 0 = not tested), `range_m` (measured landing distance,
0 = computed), `no_drag_in` (true switches the gentle wind-in off), `imu_axes`, `deck_height`, `dart_cam_calib` (section 7b), `dart_hfov_deg` (lens guess without a calibration, default 135),
`dart_aspect` (`4:3` or `16:9`), `dart_video_latency_s` (capture delay, section 12, default 0.06).
A value that cannot be right (a word instead of a number, a mirrored `imu_axes`, a height in cm) is not used: its default counts,
and the page says so in a yellow bar.

### Quick switch: `setup/field.sh` (option A, no sudo)

```bash
bash setup/field.sh field    # dart on first: joins KEDGE, checks the dart answers, prints the phone address
bash setup/field.sh home     # back to the home WiFi (remembers which one; retries for about 3 min)
bash setup/field.sh status   # which network, and the page address
```

Its connection `grappstar-kedge` never starts by itself, so at home the Jetson does not jump to the dart when the
dart is switched on (the `kedge` connection below, priority 10, does). The desk window also shows the phone address
at the bottom right.

### Option A: the operator joins KEDGE too

1. On the Jetson, find its KEDGE address:

   ```bash
   ip -4 addr show wlP1p1s0         # look for "inet 192.168.4.x"
   ```

2. Phone or laptop: join WiFi KEDGE (password grappstar). It will say "no internet": choose to stay connected
   (Android asks; turn off "switch to mobile data" if it keeps leaving).
3. Open `http://192.168.4.x:8080` (the x from step 1). `http://GrappStar.local:8080` may also work (mDNS works on
   iPhone and Mac, not on every Android).

### Option B: hotspot on a USB WiFi adapter

1. Plug in the USB WiFi adapter. `bash setup/hotspot.sh list` shows it (a name like `wlx...`).
2. Start the hotspot (it also starts at every boot from now on):

   ```bash
   bash setup/hotspot.sh up                 # picks the USB WiFi adapter
   bash setup/hotspot.sh up wlx00c0ca123456 # or name it
   ```

   It only ever uses a USB adapter. It refuses the built-in WiFi and the interface the `kedge` connection uses,
   and says "No USB WiFi adapter found" if none is plugged in.

   This runs `nmcli device wifi hotspot ifname <adapter> con-name grappstar-hotspot ssid GRAPPSTAR-ROVER
   password grappstar`.
3. Operator: join **GRAPPSTAR-ROVER** (password grappstar), open `http://10.42.0.1:8080`.
4. Stop it: `bash setup/hotspot.sh down`. Status: `bash setup/hotspot.sh status`.

Do not run the hotspot on the built-in WiFi: that radio is on KEDGE.

### Option C: travel router on Ethernet

1. Set up the travel router as a normal WiFi router (its own WiFi name and password, DHCP on). Plug a cable from
   one of its LAN ports to the Jetson's Ethernet port.
2. On the Jetson:

   ```bash
   nmcli device                                    # find the Ethernet name, usually eth0 or enP8p1s0
   sudo nmcli connection add type ethernet ifname eth0 con-name rover-lan ipv4.method auto \
       connection.autoconnect yes
   ip -4 addr show eth0                            # the Jetson's address on the router
   ```

   Replace `eth0` with the name `nmcli device` showed.

3. Operator: join the router's WiFi and open `http://<that address>:8080`. In the router's admin page you can
   reserve that address so it never changes.

## 7. Calibrate the rover camera

The rover aims the base at things it sees, so it must know how its camera maps pixels to angles (intrinsics) and
how the camera sits on the rover (mount: height and tilt).

You need: the rover camera plugged in (`/dev/grappstar-rovercam`, step 5) and a printed checkerboard.
Run every command from this folder (`jetson/`). Files go into `calib/`. Every command has `--help`.

### Print the checkerboard

- **9 by 6 inner corners** (that is 10 by 7 squares), **25 mm squares**. A generator such as calib.io
  ("Checkerboard", 10 columns, 7 rows of squares, 25 mm) or OpenCV's `pattern.png` works.
- Print at 100 percent ("actual size", no "fit to page"). Measure a square with calipers.
- `--square` is in **metres**: 25 mm is `--square 0.025`. If you measured 25.3 mm, type `--square 0.0253`
  (not 25.3: that would be 1000 times too big).
- Tape it flat on something stiff (cardboard, a clipboard). A bent board gives bad results.

### Intrinsics

1. Stop the operator page if it is running (it holds the camera): `sudo systemctl stop grappstar`.
2. Take 20 pictures of the board:

   ```bash
   python3 -m grappstar snap --n 20
   ```

   Before each picture, hold the board in a new place: near and far, left, right, top, bottom corners, and
   tilted. Keep it still, avoid glare, then press Enter. The pictures are saved as `calib/images/snap_00.png`
   to `snap_19.png`.
3. Work out the intrinsics from them:

   ```bash
   python3 -m grappstar calibrate intrinsics --images calib/images/*.png --square 0.025
   ```

4. It prints the result and saves `calib/intrinsics.json`. Check `rms` (the error in pixels): under 0.5 is good,
   over 1 means take the pictures again. `n_used` is how many pictures it could use.

### Mount

1. Fix the camera in its final position on the rover. If it moves later, redo this part.
2. Rover on flat ground. Lay the board flat on the ground in front of it, all of it in view.
3. Take one picture, then work out the mount:

   ```bash
   python3 -m grappstar snap --n 1 --out calib/ground
   python3 -m grappstar calibrate mount --image calib/ground/snap_00.png --square 0.025
   ```

   It uses `calib/intrinsics.json` from the step above automatically (it prints "using intrinsics"). If it
   prints a WARNING about an uncalibrated camera instead, do the Intrinsics part first.
4. It saves camera height, pitch and roll to `calib/rovercam.json`. Check the height against a tape measure.
5. Check: put an orange object at a distance you measured with a tape (for example 5.0 m) from the ground point
   under the front of the rail, click it on the page, and compare the range the page shows
   (it adds the camera offset by itself). Within about 5 percent is good.

## 7b. Calibrate the dart camera (fisheye)

The Caddx Ant in the dart nose is a fisheye: it bends straight lines, and the 720x480 capture squeezes a 4:3
picture, so its pixels are not square. The software turns every dart frame into a plain 100 degree view before it
looks for the horizon, the landing ground or the aerial map. For that it must know the lens. Until you calibrate it
uses a guess (an even fisheye with a 135 degree horizontal view, from the "165 degree" on the box). The guess is
fine for the landing verdict, but the aerial map and the horizon near the picture edges get better with a measured
lens. It takes about 10 minutes and you do it once.

You need: the same printed checkerboard as in section 7 (9 by 6 inner corners, 25 mm squares, taped flat on
cardboard), the dart powered with its VTX on, the RC832 on the right channel, and the dart view working on the
page (section 5). Good, even light (daylight indoors, no sun glare on the board).

1. Stop the page if it runs: `sudo systemctl stop grappstar`.
2. Take 60 pictures, one per second, while you move the board in front of the dart nose:

   ```bash
   python3 -m grappstar snap --dev /dev/grappstar-dartcam --fourcc YUYV --size 720x480 --fps 30 --n 60 --interval 1 --out calib/dartboard
   ```

   During that minute hold the board 15 to 40 cm from the nose and move it slowly through the whole picture:
   centre, then each of the four corners and each edge (the corners matter most: that is where the fisheye bends),
   near and far, and tilted up to about 45 degrees. Hold still for a moment at each place. Some pictures will have
   snow; that is fine.
3. Work out the lens:

   ```bash
   python3 -m grappstar.vision.calibrate dart --images calib/dartboard/*.png --square 0.025
   ```

   It prints the horizontal field of view and the error in pixels (`rms`). Under 1 px is good. If it says the
   board reached less than 60 percent of the picture, record again and go further into the corners. It saves
   `calib/dartcam.json`.
4. Put it in `settings.json` (it is already the default path): `"dart_cam_calib": "calib/dartcam.json"`. The page
   writes "dart lens: calibrated" in the system log at start (`runs/system.jsonl`).

Tested on synthetic pictures (`tests/test_lens.py`): 24 noisy board pictures through a 145 degree fisheye give the
field of view back within 0.1 degree and every pixel's direction within half a degree.

If you change the camera's picture shape in its menu (4:3 or 16:9), calibrate again (or set `"dart_aspect"`).

## 8. Operator page tour and a full dry mission in sim

Start the simulator and open the page (step 3):

```bash
python3 -m grappstar serve --sim
```

What is on the page (layout may differ a little from this list):

- **Camera views**: rover camera and dart camera, live. Tap (or click) the rover view to mark a target, or press
  **Auto target**.
- **Base** telemetry: state, launcher (REST or LOADED, or NOT KNOWN SAFE when the link is down), how far it is drawn, line out, pull on
  the line (worked out from the motor current), current, battery, contacts, fault.
- **Dart** telemetry: link, phase (IDLE, ARMED, FLIGHT, LANDED, ANCHORING, ANCHORED, RELEASING, FAULT), battery, warnings.
- **Mission**: current step, history, **Preflight**, **Start mission**, **Abort**, and the **prompt** card.
  The mission stops and asks you before each big move. The confirmations, in order: **Base may move**, **Rover in
  place**, **Cock**, **Fire** then **FIRE NOW** (two presses), and the landing verdict (**Anchor** or **Retrieve and
  reshoot**). After "Base may move" the base is LIVE: it also moves between prompts.
- **LAUNCHER LOADED** (red line at the top): the launcher is drawn or being drawn. Hands off the rail. It cannot be let down
  again: only a shot into a clear area, line tied to the dart, empties it.
- **Recover dart**: when a mission was aborted while the dart is still out or the launcher was left drawn. It releases the dart if
  needed, offers the shot into a clear area for a drawn launcher, and reels the dart home. Keep clear of the line.
- **Target and settings**: distance and direction of the target. The rail is fixed at 34 degrees, so the dart always lands at about the
  same distance (computed: 4.8 m with three springs, 3.5 m with two, 1.7 m with one; the base tells the page how many are set). The page
  tells you how far to turn and drive the rover so that the target sits there. A typed distance is measured from the ground under the
  front of the rail; a tapped target gets the camera offset by itself. After the first shots measure the real landing distance with
  a tape and enter it under **Landing distance m, measured**: from then on that number counts.
- **Tow limit** at the dart: 4 kg (40 N) at most, the same as the hand pull. More (50 N) only after the drills are proven:
  `serve --drills-proven "DAY KG"`, off as delivered.
- **Tipping pull, measured**: the pull that just lifts the rover's rear wheels (tipping test, section 9). The line never pulls with more
  than two thirds of it. While it is 0 (not tested), 15 N is the most, and the page says that the tipping test is missing.
- **Wind the line in gently while the dart drills in** (on by default): while the dart reports that it is drilling, the base takes in the
  loose line and then a centimetre at a time, so that the drills are pressed into the ground a little. Switched off, the dart
  anchors without it.
- **Landing zone**, **Mosaic**, **Flight**: the verdict (GO, NO_GO or UNSURE with reasons), the aerial map from the dart video, the
  flight analysis.
- **Manual**: **Cock**, **Retrieve**, **Clear fault**, **Recover dart**, record on or off; hold-to-run jogs of the motor
  (back = wind line in, stops by itself at 10 N; forward = only as far as the first tooth); the dart keys (1 ! pods, 2 @ righting
  leg, 3 # drills).
- **STOP** and **ESTOP** (both: motor off now). Always visible at the top (on a phone one big STOP button). Keyboard: **Esc**
  is STOP from anywhere on the page (Space too, when you are not typing). Holding STOP for 1 s is ESTOP. Know where they
  are before you press anything else. A STOP is sent again until the launcher has confirmed it. If the page says **STOP IS NOT
  CONFIRMED** or **NO LINK TO THE ROVER**, do not wait: pull the yellow plug by its string (stop rule, section 9).
- **The line under STOP** always says what happens now and what to do next. White: nothing moves. Yellow: something moves, or a
  question is open. Red: the launcher is loaded, or nobody knows. The button to press next has a yellow ring.
- Set the phone to never lock its screen: a locked phone has no STOP button. Page and phone need no internet.
- **The phone goes away in the middle** (locked, no WiFi, battery, another app in front): a choice under **Target and settings**, and the page says it before the
  mission starts. **Stop at once** is set: every motor stops (a locked phone: at once, a lost WiFi: within 3 seconds), the gearbox holds the line, and the mission asks
  Retry or Abort. Only an answer moves something again. It counts for the page that pressed the last button: another open page that nobody watches does not keep the
  motor running. **Finish the step, then wait** is the old way: only with a second phone or the window on the Jetson's monitor open, and somebody at it.
- **What stopping costs.** A WiFi gap of 3 seconds ends a pull that was going well; Retry goes on from there. While the launcher is being drawn it stays half drawn: treat it
  as loaded. A dart stopped in the middle of its anchoring holds badly. The run back to rest after a shot is not stopped: it ends by itself in the safe state.
- **On a slope the rover then hangs on the line.** Stopping does not let go: the motor is off and the gearbox holds (firmware/base/PROTOCOL.md; not tried on a real slope).
  Calculated, without friction: a 5 kg rover on 20 degrees pulls with 17 N, a 15 kg rover with 50 N. The line holds only as well as the dart does, so nobody stands below the
  rover or beside the tight line. Block the wheels first, then go to the page. Release and Retrieve let the line go loose: never before the wheels are blocked.
- **STOP on a bad line**: `jetson/STOP_TABLE.md` shows what still moved, and for how long, with late, doubled and lost messages.
- **The power goes off in the middle:** the launcher stops by itself, and so does the page. Look at the launcher first, from 2 m: it counts as loaded. When the Jetson is on again,
  type the line that fetches the programs once more (`scripts/get.sh jetson`, it repairs files that were half written), then start the page as always. After a shot that nobody
  saw it stays locked until somebody has looked. Films and logs are on the disk up to about 5 seconds before the cut, and a film that was cut off can be played.
- A film you started with **Record** ends by itself when less than 0.5 GB is free on the disk.

Security note: the page needs no setup. The server puts a fresh session token into the page each time it
starts, and every button press must carry it, so another web site cannot press buttons for you. After a server
restart the page reloads itself to get the new token. Anyone on the same WiFi can still open the page, so for a
password add `--token SOMEPASSWORD` to `serve` and open `http://<jetson>:8080/?token=SOMEPASSWORD` once on each
phone or laptop (it remembers it). This is plain HTTP, not encryption. STOP and ESTOP always work from the page,
with or without a token.

The mission steps, in order (the page highlights the current one; `base/spec/D51.md` section 6):

| Step | What happens | You do |
|---|---|---|
| PREFLIGHT | links, faults, dart seated, battery, videos, a target set | fix what it lists, then Retry; then confirm "Base may move" |
| AIM | the rail is fixed at 34 degrees; the page says how far to turn the rover and how far to drive it so the target is at the landing range | turn and place the rover, press Rover in place |
| COCK | the base draws the launcher in 24 small steps and winds the loose line in after each one, about a minute | confirm Cock |
| ARM | the dart's landing detector is armed (it only records; you decide on anchoring) | |
| FIRE | two confirmations; the base winds the line tight once more, and about 10 seconds later the dart flies | look at the line from 2 m away (closer only with the red safety bar in, in the window just in front of the yoke). Bar out, everyone behind the launcher: Fire, then FIRE NOW |
| FLIGHT | waits for the dart to say LANDED (or the dart video to go still) | |
| LANDING_ZONE | landing report, map, verdict; the base is told how much line is out | Anchor, or Retrieve and reshoot |
| ANCHOR | the dart rights itself if it is not belly down (righting leg from its back, pods from a flank), then the pods go down with the drills turning while the base winds the line in gently. Then the dart says whether it is in the ground (dart program 4.9) | first answer "The winch pulls the rope now. Is everybody 3 m away from the rope, to the side and behind the launcher?" **Pull** starts it, **Wait** keeps everything still and asks again, no answer is no yes. From then on nobody goes to the dart. **In the ground:** nothing to do. **NOT SURE** (with the reason): Release and reshoot (best), or Pull gently, at most 5 N until the next shot. A dart with an older program counts as not sure. **NOT in the ground:** Release and reshoot, or Use a hand anchor (the dart comes home and the mission ends). If it cannot right itself (NOT_UPRIGHT), Release and reshoot or Force anchor from the camera picture |
| CHECK | a test pull (15 N, or 5 N when not sure) that counts only if the pull was really felt and the line stands still. At 12 N or less the base winds in gently instead of towing, because a low tow limit is reached by the motor's own start | the same question again: **Pull** or **Wait**. If it fails: Release and reshoot, or Retry (the dart lets go, anchors again and is checked again). After two failures the page says that the ground is probably too hard |
| TOW | wind in up to the tow limit and hold; with the dart close the base lowers the limit, because the line then pushes the carriage back (how much it allows: `firmware/base/PROTOCOL.md`, "Close-tow cap"). So the page must know how many springs are really fitted. Never more than two thirds of the tipping pull, 15 N without the tipping test | Start pulling, then turn the wheels slowly while the line winds in, not faster than the line (about 5 cm each second). At each hold: Take up slack or Rover free. One person watches only the rear wheels. They lift: STOP |
| RELEASE | base stops (the gearbox holds the line), then the dart unscrews and folds (about 12 s, in firm ground up to 3 minutes) | if it is not sure that its arms are up (`pods_time_limit`), the next step asks you to go and look |
| RETRIEVE | the base reels the dart home at full speed down to 1.5 m, then slowly until it seats tail first in the carriage | if the dart did not say that its arms are folded: walk to it, lift it out and lay it down free, then it comes home with 5 N at most. Before every pull home the same question: **Pull** or **Wait** |
| DONE | mission over; the log folder is shown. A mission that never held the rover ends as ABORTED, not DONE | |

A NO GO verdict comes before the anchor: the dart is not anchored, so it comes straight home by RETRIEVE, and the
next shot starts at AIM.

If you abort after COCK and before FIRE, the launcher stays drawn and the red **LAUNCHER LOADED** line shows. Yellow plug out, then the red safety bar in, before anyone goes near. Press
**Recover dart** and fire into a clear area with the tether on, or Start a new mission.

Dry mission in sim, step by step:

1. Set the target first: tap it on the rover view, or press **Auto target**. Check the range and the advice.
2. Press **Preflight**. Everything should go green (base link, dart link, cameras, target). If it lists a
   problem, fix it and press Preflight again.
3. Press **Start mission**. Answer each prompt: Base may move, Rover in place, Cock, Fire, then FIRE NOW.
4. Watch the dart view: the simulated flight, impact and landing.
5. Read the landing verdict and look at the map. Press Anchor (or Retrieve and reshoot).
6. Follow the prompts through anchoring, the check pull, the tow, release and the retrieve.
7. Try **STOP** (or press Esc) and **ESTOP** in the middle of a second run and check the mission stops and says
   why. If the dart is still out or the launcher is loaded, press **Recover dart**.
8. Replay the recorded mission's vision:

   ```bash
   python3 -m grappstar replay <logdir>
   ```

   where `<logdir>` is the mission log folder (its path is printed in the terminal and shown on the page when
   the mission ends).

## 9. First real mission checklist

Before the first real launch:

- [ ] Steps 3 to 8 all worked. `python3 -m pytest` passes on the Jetson.
- [ ] Clear area: nobody in front of the launcher or anywhere along the flight path or the line. Check behind the
      target too. Everyone knows the shout for stop.
- [ ] Line tied to the dart tail and running straight from the drum through the hole in the carriage, laid so it cannot snag on the
      rover, feet or wires.
- [ ] Tipping test done (`docs/rover/MOUNTING_SHEET.pdf`, box 4): the rope pulls about 55 cm above the ground, and a light rover
      tips onto its nose before 40 N. No program notices that: the pull falls while the rover tips. Enter the lowest scale reading (not
      two thirds of it; scale in kg: times 10) on the page under "Tipping pull N", and in `settings.json` as `tip_pull_n` so that it is
      still there after a restart. The line then never pulls with more than two thirds of it, and with 15 N at most as long as it is 0.
      The commands `base tow` and `base reel` do not know this number.
- [ ] One person watches the rear wheels during every pull. They lift: STOP. The line stays tight then: hold the rover and roll it forward
      by hand until it stands again.
- [ ] Tow limit set, and you know what it is. The rule: 80 % of the dart's hand-pull holding force (TEST_PLAN B3) or two
      thirds of the tipping pull, whichever is lower; firmware cap 50 N at the dart, and lower with the dart close (the base caps it by the line out). Set it in two
      places: the base (`python3 -m grappstar base cmd '{"cmd": "set", "key": "limit_n", "val": 40}'`) and the Jetson
      (`settings.json` key `tow_limit`, or `serve --tow-limit <N>`, or the page's "Tow limit N at the dart" field).
      The default 40 N is only a start.
- [ ] Know the stop rule (the same in every GrappStar document):
      1. ESTOP or the page's STOP button.
      2. Pull the yellow plug in the motor's battery wire by its string (motor off, the Jetson stays up).
      3. The main battery.
      Cutting power FREEZES a drawn launcher and a taut line; it does not release them. Treat both as live. A drawn launcher is emptied only by a shot.
- [ ] The base is live from the "Base may move" confirmation until DONE.
- [ ] Battery charged (3S full is 12.6 V), 20 A fuse fitted. Battery unplugged while you check any wiring.
- [ ] Antennas on the VTX and RC832 before power. Dart view clean on the page.
- [ ] Dart status OK (`python3 -m grappstar dart status`), base ping OK, preflight all green.
- [ ] Recording on, so you can replay it.
- [ ] Number of springs set on the base (`base cmd '{"cmd": "set", "key": "springs", "val": 2}'`): the page shows it with the
      computed distance.
- [ ] HARD PREREQUISITE before any tow: the pull calibrated with the luggage scale (firmware/base/CALIBRATION.md section 4). There is no
      force sensor, the limit is worked out from the motor current. The mission refuses the TOW step until the base says it is
      calibrated (`get tension_cal`).
- [ ] The line looked at once in the drawn launcher: straight, no loops.
- [ ] The landing distance is fixed by the launcher: place the rover for it, do not expect it to reach a far target.

## 10. Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| No `/dev/grappstar-base` | base serial not saved yet, rules not installed, cable in the UART port, charge-only cable, or a different USB ID | `ls /dev/ttyACM* /dev/ttyUSB*`, `lsusb` (expect 303a:1001). Use the DevKitC port marked USB and a data cable. With only the base plugged in, rerun `bash setup/install.sh --no-apt`, answer `y`, and replug (step 4). If lsusb shows another ID, edit `setup/99-grappstar.rules` |
| Only `/dev/grappstar-base-uart` | cable in the UART/COM port | move it to the port marked USB |
| "The dart probably flew", base fault `SWITCH_DISAGREE` after a STOP | a STOP less than about 0.2 s before the shot can come too late | go and look, from 2 m away first, and treat the launcher as loaded until you see it empty. Then **Recover dart** and answer what you saw. Is the dart still in it: press nothing, take the emergency card, box 4 |
| The console says `LOCKED` and "NO SHOT SEEN" | a `fire` was sent and the launcher never said `RESET` with ok. The sled may hang on the tight line, about 20 cm back; after `clear` and `cock` the launcher would even say READY | keep away, look from 2 m, from behind. Then type what you saw: `i looked, the sled is at the front`, or `the line is hard`, or `i looked, the sled is on the gear, the line is soft` and after that `i looked from 2 m, the red bar is in`. Only these two together let the console empty a loaded launcher. No red bar in: it stays locked, do not touch it, treat it as loaded, `docs/safety/EMERGENCY_CARD.pdf`. `stop` and `status` always work. In a terminal: `python3 -m grappstar base looked "i looked, the sled is at the front"`. The lock is the file `jetson/shot_not_seen.json`: never delete it by hand. The operator page has the same lock and the same file |
| A typed command is "not a command" or "not complete" | a typing mistake: nothing was sent | the answer shows the right spelling. `cal seated`, `set springs 1`, `get free_a`, all others `name=value`, like `jog dir=-1 ms=500` |
| The operator page refuses every move after a shot | the same lock: `fire` was sent and nobody saw the shot end. A STOP during the shot locks as well | look from 2 m, from behind. Press **Recover dart**. "I looked: the sled is at the front" is asked twice, then it goes on. "Dart is still in it" ends with the emergency card, box 4: the page never offers another shot. The line gives way and the motor works: close the page's program and use the console, it asks for the typed sentence |
| "GO AND LOOK AT THE LAUNCHER" | the launcher does not know whether its spring is drawn: a stuck contact at the front, no shot seen, or the two motor wires swapped | look from 2 m away first, treat it as loaded. Then **Recover dart** and answer what you see. **Clear fault** does not help here, on purpose |
| "The small lever says that the dart is home, but the line counts as out" | the lever behind the dart sticks, or the dart slid home by itself and the line count is wrong | look and answer. Is the dart outside: free the lever by hand, then **Retry** |
| "The motor stands still, but the launcher reads that it draws current" (`CURRENT_SENSOR`) | a loose wire at the current board, or its zero was never set | yellow plug out, look at the wires. Then firmware/base/BENCH_TEST.md part 1, step 4 |
| `/dev/ttyUSB0` appears then vanishes (CH340) | brltty grabs it | `bash setup/install.sh --remove-brltty` |
| `Permission denied` on the serial port or camera | not in groups dialout or video yet | `groups` should list both. If not, `bash setup/install.sh --no-apt`, then log out and in (or reboot) |
| Base motion stops after 2.5 s with `HOST` "host silent" | nobody talks to the base any more: the program was closed or hangs | normal. Use `base console`, `serve` or the single commands, not a script that sends one line and exits |
| Base ping times out | wrong firmware USB mode, or another program has the port | check the firmware is built with "USB CDC On Boot: Enabled". Stop the service (`sudo systemctl stop grappstar`) or other `serve` before using `base` commands |
| Camera black, or JPEG errors like "Corrupt JPEG data" | format mismatch with NVIDIA's JPEG library (seen in August) | set the format explicitly: `--fourcc YUYV`, or `--fourcc MJPG` if YUYV does not offer the size. Check sizes with `v4l2-ctl --list-formats-ext` |
| Camera "busy" or will not open | another program has it (Cheese, a second `serve`, the service, calibrate) | close it. `sudo fuser /dev/video*` shows who holds it |
| Dart view is snow | RC832 channel does not match the VTX, antenna missing, dart off or too far | step the RC832 channel, check both antennas, move closer |
| Dart view stuck or blue screen | RC832 has no signal, dongle not getting video | check the yellow video cable and RC832 power |
| Dart unreachable (`dart status` fails, no ping to 192.168.4.1) | Jetson not on KEDGE, dart off, or out of range | `nmcli device` (is the WiFi on `kedge`?), `nmcli connection up kedge`, power the dart, move closer |
| Page unreachable from the phone | phone on a different network, wrong address, or serve not running | phone must be on KEDGE (A), GRAPPSTAR-ROVER (B) or the router (C). Find the address with `hostname -I`. On the Jetson, `curl -I http://localhost:8080` checks serve is up. `systemctl status grappstar` if using the service |
| Phone keeps leaving KEDGE | it wants internet | tell it to stay connected; turn off mobile data switching; or use option B |
| `numpy.core.multiarray failed to import`, "compiled using NumPy 1.x cannot be run in NumPy 2" | numpy 2 got installed by pip | `python3 -m pip install --user 'numpy>=1.21,<2'`, then `python3 setup/check_env.py` |
| Two OpenCVs (`cv2` version or GStreamer NO in check_env on the Jetson) | `pip install opencv-python` was run | `python3 -m pip uninstall opencv-python opencv-python-headless`, keep the apt one |
| A program wants `snap install` | snap is broken on JetPack 6.2 | use apt (or the project's apt or pip instructions) instead |
| Port 8080 already in use | the service is running, or an old `serve` | `sudo systemctl stop grappstar`, or close the other terminal. Or use `--port 8081` |

## 11. File map

```
jetson/
  README.md              this guide
  INTERFACES.md          how the modules fit together (for programmers)
  requirements.txt       Python packages (numpy below 2, pyserial, pytest; OpenCV from apt)
  pytest.ini             test settings (tests/ folder)
  setup/
    install.sh           installs everything (step 2)
    check_env.py         prints what is installed and plugged in
    99-grappstar.rules   udev rules: /dev/grappstar-base, -base-uart, -rovercam, -dartcam
    grappstar.service    systemd unit to start the page at boot
    hotspot.sh           optional operator hotspot on a USB WiFi adapter (option B)
  grappstar/
    __main__.py, cli.py  the command line (python3 -m grappstar ...)
    app.py               owns the base, dart, cameras and mission; what the page talks to
    mission.py           the mission steps and operator prompts
    rover.py             rover side helpers
                         (defaults: mission.MissionConfig, app.AppConfig, cli.py)
    jlog.py              mission logs
    ballistics.py        where the dart lands: the shot table from base/out/d51/physics
    comms/               base.py (serial), dart.py (HTTP), mock_base.py, mock_dart.py
    video/               camera capture, discovery, frame quality, recording, replay
    learn.py             re-learn the vision numbers on your own footage (section 12)
    vision/              flight.py, mosaic.py (aerial map), terrain.py (landing verdict), target.py (aiming),
                         lens.py (dart fisheye model), calibrate.py (rover and dart camera calibration)
    sim/                 simulated dart flight video (flight_video.py; profile "caddx" = realistic fisheye and
                         analog link from analog.py), terrain textures, checkerboard pictures
    ui/                  operator web page
  calib/                 your measurements: rovercam.json, dartcam.json, flight_tuning.json, terrain_prototypes.json
  tests/                 one test file per module, run with python3 -m pytest; eval_realistic.py measures the
                         dart vision on realistic synthetic flights (section 13)
```

## 12. Re-learn on your own footage

Every number the dart vision uses was set on synthetic flights (section 13 says how realistic they are). Real
footage will be different. After your first real shots, re-learn four things. Each command reads the run folders
the missions wrote (`runs/<date-time>/`: `dart_shot0.avi`, its time stamps, `flightlog_shot0.json` and
`mission.jsonl`) and writes a file the software reads at the next start. Run them on the Jetson or on a PC with a
copy of `runs/`.

1. **Capture delay** (the dart video arrives a little late; the flight log has to be lined up with it). Do 3 or
   more shots, then:

   ```bash
   python3 -m grappstar learn latency runs/2026*
   ```

   It prints a line per shot and the median, for example `capture delay 72 ms ... Set "dart_video_latency_s":
   0.072`. Put that in `settings.json`.

2. **Range against the tape** (is the real launcher as strong as the physics table?). For each shot measure with a
   tape from the ground under the front of the rail to the mark where the dart first hit the ground.
   Write one line per shot into a text file `shots.csv`:

   ```
   run_folder,shot,range_m
   runs/20261115-101500,0,3.42
   runs/20261115-103000,0,4.10
   ```

   Then:

   ```bash
   python3 -m grappstar learn flight shots.csv
   ```

   It compares the tape with the physics table and with the analysis (with and without the flight log), measures how late the
   video sees the impact, and writes `calib/flight_tuning.json`: `table_scale` (real distance / computed distance: the page and the
   range estimate both use it), `VID_T_LATE` and `VID_IMPACT_LATE_TYP` (video timing). Use 5 or more shots. If `table_scale` is far
   from 1 (more than 10 percent), check the springs, the rubbing finger on the drum and the `springs` setting. `--dry` prints
   without writing.

3. **Landing ground types** (the GO / NO GO classifier). First pull the landing pictures out of your runs:

   ```bash
   python3 -m grappstar learn extract runs/2026*
   ```

   This saves the sharpest pictures of each landing into `labelled/_unsorted/` and makes one folder per ground type
   in `labelled/`: `bedrock`, `hard_ground`, `loose_soil`, `sand_dust`, `vegetation`, `water_void`. Look at each
   picture (and at where the dart really landed) and move it into the right folder; delete unclear ones. You can
   also add your own pictures of ground taken with the dart lying on it (png or jpg, or short avi clips). Aim for
   10 or more per type you have. Then:

   ```bash
   python3 -m grappstar learn terrain labelled
   ```

   It learns again from the synthetic set plus your pictures (each counted 3 times), prints how many of your
   pictures it gets right before and after, and writes `calib/terrain_prototypes.json` (about 15 minutes on 4
   cores; `--quick` takes a minute but is less robust). Delete that file to go back to the built-in classifier.
   Check it on a shot it has not seen: `python3 -m grappstar replay runs/<folder>` and look at `landing.png`.

4. **Resting pose of the dart** (the landing tilt). The tilt penalty compares how the dart lies after landing with
   the poses it takes on flat ground: lying on its belly (0 degrees nose up) or stuck nose down (-60 degrees).
   Look at the `rest_tilt` line in `runs/<folder>/replay_shot0/flight.json` (or the mission log) for landings on
   flat ground. If they are not near 0 or -60, edit `REST_POSES_DEG` at the top of `grappstar/analysis.py`.

The dart lens (section 7b) and the IMU axes (section 6) are measured once on the bench.

## 13. How well the dart vision works (synthetic tests)

The dart vision was tuned and checked on synthetic flights made to look like the real ones
(`grappstar/sim/flight_video.py`, profile `caddx`): the real launcher (7.2 m/s from the base physics table with 3
percent scatter, rail angles from 8 to 46 degrees, landing 2.9 to 5.6 m out), dart-physics' flight and landing (the nose swings 4 to 16 degrees about
the flight path, the dart skids 0.1 to 1 m and leans about 42 degrees on a flank on hard ground), the Caddx Ant
fisheye with an unknown field of view (125 to 150 degrees, analysed with the uncalibrated 135 degree guess), a 4:3
picture in 720x480, auto exposure lag, motion blur, sensor and radio noise, sparkles, interlacing, colour smear, the
capture dongle, 60 ms capture delay, repeated, torn, snow and no-signal frames, in daylight, overcast, low light and
with a weak link. `python3 tests/eval_realistic.py --n 48` runs the whole analysis on 48 such flights the way the
mission calls it; `tests/test_realistic_flight.py` re-checks a smaller set every test run.

| What | 48 flights at 360x240 (seeds 0-47) | 24 flights at 720x480 (seeds 100-123) |
|---|---|---|
| Range with the dart's flight log (normal case) | median 1.4 %, 90 % of shots within 3.6 %, worst 5.2 % | median 0.8 %, 90 % within 4.2 %, worst 6.2 % |
| Range from the video only (log missing, rail angle known) | median 7.0 %, 90 % within 28 %, worst 107 % (a missed landing) | median 6.3 %, 90 % within 31 %, worst 73 % |
| Aerial map landing marker against the true impact point | median 0.06 m, 90 % within 0.15 m | median 0.04 m, 90 % within 0.10 m |
| Landing verdict as expected (GO on hard ground and loose soil, NO GO on sand, rock, water, UNSURE on grass) | 92 % | 88 % |
| GO given on sand, rock or water (unsafe) | 0 of 24 | 0 of 12 |
| GO on hard ground and loose soil | 16 of 16 | 6 of 8 (2 UNSURE) |

Other checks: the camera's link check on 4 realistic flights (daylight, overcast, low light, weak link) caught every
snow, no-signal and torn frame and threw away no clean one (`tests/test_realistic_flight.py`); the dart lens calibration gets the field of view back within 0.1 degree from 24 noisy synthetic board
pictures (`tests/test_lens.py`); rover camera targeting is within 4 percent at 3 to 4.75 m, 6 percent at 6 to
6.8 m, and 1 degree (`tests/test_targeting_realistic.py`); a 2 cm deck height error moves a
4 m target under 6 percent.

What this does NOT prove: the textures, the radio noise, the dart's real attitude in flight and the landing are
models. Real footage will be worse in ways nobody has simulated. That is what section 12 is for: after the first
real shots, re-learn the capture delay, the range factor and the ground types on your own footage. The software
writes every number it decides from into `runs/<date-time>/` so `python3 -m grappstar replay` can check it again.
