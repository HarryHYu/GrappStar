# 1. What the system is

GrappStar is a rover that can pull itself out of trouble. A launcher on the rover throws a small dart (KEDGE) on a thin strong rope. The dart lands,
screws itself into the soil, and the rover winds itself toward it. Then the dart lets go and is wound home.

Three parts:

- **Rover.** A Jetson Orin Nano on the rover's 3S LiPo. It runs the mission, the web page for the operator and the video (rover camera Razer Kiyo X,
  the dart's camera through an RC832 receiver and a USB capture stick).
- **Base** (on the rover; how it works in detail: `base/spec/D51.md`). ONE 12 V wiper motor drives everything, and nothing is shifted: the direction
  of the motor picks the job.
  - The motor's gearbox is open. A printed disc sits on its white wheel, a printed cover takes the place of the steel one, and a small gear on the
    shaft turns the main gear. Two bits of filament in the small gear are the fuse: they break before anything else does.
  - FORWARD: a gear draws a sled back along a rail, tooth by tooth, against one, two or three long springs. Then a gap without teeth comes round, the
    sled is free and throws the dart.
  - BACKWARD: the big gear stands still (a one-way bearing holds it) and a drum behind the rail winds the rope in. The drum couples itself in: a
    collar on a coarse screw walks into its teeth when the motor turns backward, and out again when it turns forward.
  - STOPPED: the motor's gearbox holds everything, also without power. There is no way to let a drawn launcher down again: it is emptied by a shot.
  - The rail stands at 34 degrees, always. A computer board (ESP32-S3), a motor driver (BTS7960) and three printed contact levers (sled at the front,
    dart in the launcher, bumps of the main gear) do the rest.
- **Dart (KEDGE v37).** 160 mm long, 42 mm thick, about 255 g, with its own small computer (XIAO ESP32S3), two 18350 cells and its own WiFi. After the
  landing a leg swings over the nose and turns it upright, then two arms with drills swing down, tips raked back toward the rover like tent pegs, and
  screw in. The rope is tied round a post in the frame. A camera in the nose sends pictures at 5.8 GHz.

How they talk: the Jetson talks to the base over USB (`firmware/base/PROTOCOL.md`) and to the dart over WiFi (`firmware/dart/API.md`).

A mission: `cock` draws the springs in 24 small steps and winds in the slack after each; `arm` and `fire` after your confirmation; the dart flies, lands,
turns upright and drills itself in while the base winds very gently; `tow` winds the rope up to the set pull (40 N, never over 50); the dart unscrews;
`retrieve` winds it home, tail first into the launcher.

@ballistics

With fewer springs: about 3.5 m with two and 1.7 m with one. On the floor it flies a little less: all distances stand in one table in section 12.

## Order of work

`docs/build/START_HERE.pdf` is the shorter version of this list: what to print now, what must wait. When the two differ, it is right. Dart and base do not wait for each other before step 9.

0. Get the files onto the Mac (Terminal; if macOS asks to install the command line developer tools for `git`, say Install and run the command again):
   `cd ~ && GIT_LFS_SKIP_SMUDGE=1 git clone -b dart-v1 https://github.com/HarryHYu/GrappStar.git` (skips the 145 MB photo PDF). Without `-b dart-v1` you get an old front page of the project. `git pull origin dart-v1` updates it.
1. The measuring card (base stage 0) and the base's fit test (stage 1). The dart's fit test only if parts of the plastic dart did not fit. Send the answers and the photos.
2. Flash both boards on USB, no battery (section 8).
3. Dart: print, wire and build it by its run sheet (sections 6 and 7), then its bench test (section 11).
4. Base stages 2 and 3 on the table: the motor with its test arm, then the winch turned by hand (section 5).
5. The dart in the garden by hand: do the drills bite, how hard can you pull (section 12, part C).
6. Base stage 4: the launcher turned by hand, dummy dart (section 5).
7. Base stage 5: everything together, with the motor and the electronics (sections 5, 7 and 11).
8. Jetson on its own wall supply, then on the rover (section 9).
9. First shots with the real dart, pulls, and the whole mission (section 12).
