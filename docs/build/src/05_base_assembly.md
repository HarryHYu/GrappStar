# 5. Base: print, build and test in stages

**The launcher you build comes from `base/print_sets` (BOOK_1 first).** The stages here have the same parts in smaller files, the same steps and the same tests: read them to look something up.

Six stages, from harmless to loaded. Go on only when a stage has passed; the last lines of each sheet say what to send back.

| Stage | What you do | What it proves | Motor | Springs |
|---|---|---|---|---|
| 0 | lay the open wiper motor in a printed card and take photos | the size of the motor | no, it stays unplugged | no |
| 1 | push printed pins, rings and screws together | which gaps your printer needs | no | no |
| 2 | cover, disc, shaft and test arm on the motor | the connection to the white wheel, the motor's strength | yes | no |
| 3 | turn the winch with a hand crank on a table | the winch couples in and lets go by itself | no | no |
| 4 | build the launcher, draw it with the hand crank, shoot a dummy | distance, strength of all loaded parts | no | yes |
| 5 | motor, winch, launcher and electronics together | the whole base | yes | yes |

What was guessed, how sure each guess is and how to check it: `base/spec/ASSUMPTIONS.md`. How the base works inside: `base/spec/D51.md`.

The motor's strength decides about the springs: when the scale shows less than 2.2 kg in stage 2, use two springs. Less than 1.5 kg: send the number before you go on.

General rules:

- Battery unplugged whenever a hand or a tool is in the machine.
- Brass inserts: soldering iron, 220 °C in PLA, 280 °C in PPA-CF. Slowly, straight, level with the surface, let it cool.
- A screw into plain plastic cuts its own thread. Turn it slowly, stop when the head touches. Taken out and put in again: turn it backwards first until it drops into the
  old thread.
- Turn everything by hand after each step. It must move freely before the next part goes on.
- Never lead a wire across something that moves: the gears and the winch turn whenever the motor turns.

@stage 0_measuring_card

@stage 1_fit_test

@stage 2_motor

@stage 3_winch_by_hand

@stage 4_launcher

@stage 5_all_together
