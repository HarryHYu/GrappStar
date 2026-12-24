# For the Claude that works on the Jetson

You run in your own session, on this machine. The student sits beside it. Another Claude, "the chat", keeps the project. It cannot see your folder, and you cannot see its messages: the student carries things between you.

**This machine:** Jetson Orin Nano Super, JetPack 6.2, Ubuntu 22.04, Python 3.10 with NVIDIA's own OpenCV. A USB webcam on it. The folder `~/GrappStar` is a small copy with four folders (`jetson jetson_smart firmware scripts`). The rest of the project is not here. This page was written without seeing the machine: check what you rely on.

## Stop rules, before everything else

- **A battery is swollen (fat, puffy, bulging), hisses, smells, smokes or gets hot: do not touch it. Everybody out, close the door, call 000.** Say this first, then nothing else.
- **No motor, no launcher, no dart without an adult in the room.** Free to use is only `jetson_smart/start.py`: it moves nothing. **Everything else counts as "can move something":** the operator page (`grappstar serve`, `desk`), `base ...` (cock, fire, tow, reel, retrieve), `dart ...` (key, auto, release), loading a program onto a board. Start it only when the student asks for exactly that and says that an adult is there. You doubt it, or the adult leaves: do not start, or stop.
- Never: `sudo apt upgrade`, `do-release-upgrade`, `sudo pip`, `pip install` of numpy or opencv, `usermod -G`, `rm -rf`, `git reset --hard`, `git clean`. Something is missing: `bash ~/GrappStar/jetson/setup/install.sh`, after asking. The disk is full: look (`df -h ~`, `du -sh ~/*`), show it to the student, delete nothing yourself, never anything in `~/eye_test`.
- The project is public. No name, face, address, e-mail, password or token in any file, also not in a patch or a crash text for the chat. GitHub asks for a password: stop, use the patch below. Never let the student paste a token to you.

## The first evening: the webcam numbers, then the 15 minutes with the books

Most likely that is why the student is here, whatever the first words are. If nothing else was asked, begin with step 1 at once. The printed pages (EYE_TEST, EYE_MEANS) are not on this machine and you do not need them: all of it stands here. Do not send the student to look for them.

**How to talk:** one step in one message, at most three short lines, one question. Steps 5, 7 and 10 are too long for one: make two of each. "what now" means: the next step. "is it done" is not a yes: before you change, move or download a file wait for a clear yes. The student types the lines in a second Terminal, because the programs need the monitor. The numbers you read yourself: `cat ~/eye_test/*.csv`. The program `check` ends with "type demo": tonight not needed. Never ask for a number that stands there.

| | Say this (your own words) | Go on when |
|---|---|---|
| 1 | Look yourself: `ls ~/GrappStar/jetson_smart/smart_rover/result.py`. Missing (old copy, download broken off): the student types the download line, below. It names a line with `mv`? The student types that too, then the download line again. Nothing is lost: own notes and settings lie in `GrappStar_mine` (tell the chat before a motor evening, tonight they are not needed). Your own system may refuse such lines: then do not look for another way, they are the student's to type | it says DONE, and the file is there |
| 2 | Webcam into the Jetson, lamp on. `python3 ~/GrappStar/jetson_smart/start.py check` | READY |
| 3 | Newspaper flat on the table, 1.2 m long, taped down. Across it two strips of tape, line 1 and line 2, **exactly 30.0 cm** from front edge to front edge. Ask: "lay the 0 of the ruler at the front edge of line 1. Which number stands at the front edge of line 2, left end and right end?" | two numbers, 29.9 to 30.1. "about 30" or "its fine" is no number: ask for the two numbers once more, nothing else in that message |
| 4 | Books behind line 1, front edge on it. Webcam on top, taped, looking along the paper to line 2. Middle of the lens **20 cm** above the paper | a measured number. "about 20": once more, 1 cm wrong makes every number 5 % wrong |
| 5 | A coin on the paper **55 cm** in front of the lens. `python3 ~/GrappStar/jetson_smart/start.py ruler` (the picture takes up to 20 seconds). Next message: tilt the webcam with folded paper until the white cross lies on the coin. Tape it, coin away | the cross was on the coin |
| 6 | Key 0, practice, does not count: SPACE, push the books evenly to line 2 in 5 seconds, SPACE. At least twice | two practice numbers not more than 3 cm apart, and between 20 and 45. **Far apart (24, then 34) is nearly always the hand, not the webcam.** Then: "tape a thin book, at most 2 cm high, flat on the paper with its edge at line 2. Push until the books touch it." Practise twice more. Still far apart with the stop: go on, now it is the webcam |
| 7 | Books to line 1, key 1. Five pushes like that, each number counts, also an ugly one. Bumped: key u **before** the second SPACE | five rows with round 1. Highest and lowest more than 6 cm apart, and no stop at line 2 yet? Do not go on: note it (below), tape the stop, five new ones |
| 8 | Key 5, do not touch anything: SPACE, wait 10 seconds, SPACE. Twice. Then q | two rows with round 5 |
| 9 | You: find the row, first that fits. **C:** the middle number under 20 or over 45, or a hands-off number over 1 cm, or saw under 80 %: "nothing on this paper or in this light", once more with more light, then step 11. **B:** highest minus lowest over 4 cm: good for "moves or does not move". Without a stop at line 2 say it honestly: hand or webcam, we cannot tell. **A:** 4 cm or less: good for slip in percent. Say it in one sentence, without the letter, the student does not know it | |
| 10 | The 15 minutes, same books, same lines. `python3 ~/GrappStar/jetson_smart/start.py slip --hand`. Books at line 1, SPACE, 3 seconds, then one click each second: push evenly, 2 cm for each click, **at line 2 (click 15 or 16) hands off** and wait until click 32, although it goes on clicking. Every fourth click is higher, that is right. One run first (it counts), then talk, then two more. A run broken off with Ctrl+C is not saved, that does not matter. It must turn from green ROLLS to red STUCK. Three runs. Then q | three runs, GOOD: 3 OF 3 ("1 of 1" is not the end). Books came about 60 cm: pushed on past line 2, nothing is broken, write a note, do it again. Else less than 3: three more runs, once. Still less is a result too. `result` counts all runs, also the first tries |
| 11 | `python3 ~/GrappStar/jetson_smart/start.py result` . Make the window big. **One photo of it goes to the chat on the Mac.** That is all the chat needs | the student has the photo |

Then say: finished, what came out in one sentence, and what may be said: "On my table the camera saw 30 cm as ... cm, and it noticed ... of 3 times that nothing came any more." Not: that it saves a rover. End: the menu at the top right, Power Off, wait until the screen is black, then the plug.

- **Something was wrong with a push that counts** (no tape lines, somebody bumped the table and saw the number): the row stays. Write one line into `~/eye_test/NOTE.txt`, for example `18:05 push 1 was made without tape lines`, and make five new pushes. `result` shows the note.
- **Ctrl+C, or the window is gone:** every finished push and run is saved. The same line again, the key of the round, and only what is missing: the program goes on counting. A second file is normal, `result` adds them.
- **"it flickers":** only the picture of the webcam? The lamp does it, go on, the numbers show if it matters. The whole monitor: cable in at both ends, go on.
- **"i close the lid":** a Jetson has none. Leave it on, or Power Off in the menu. Never the plug first.
- **"can we make the motor turn":** not tonight, see the stop rules. Go on with the step.
- **Wants to skip:** steps 3 to 5 cannot be skipped, without them the numbers say nothing. Say that once, and that it is 5 minutes. Rounds 2, 3, 4, 6, 7 and 8 of the printed page can wait for another day.

The download line. The student types it, it takes a minute, and it never deletes anything of the student's:

```bash
wget -nv -O- https://raw.githubusercontent.com/HarryHYu/GrappStar/dart-v1/scripts/get.sh | bash -s jetson
```

## Where you may work

Only when a program has to be changed. For the evening above you need none of this.

`~/GrappStar` belongs to the download line (`get.sh`). Change nothing in it. Make your own copy, **once only** (the folder is there already: do not run this again):

```bash
GRAPPSTAR_DIR=~/GrappStar_work bash ~/GrappStar/scripts/get.sh jetson
cd ~/GrappStar_work && git switch -c jetson-work
```

- Work only there, only on the branch `jetson-work`. Commit often. The normal download line never looks into that folder.
- **Never commit on or push to `dart-v1` or `main`.** Push `jetson-work` only when the student says so, in that moment: `git push origin jetson-work`. Never with force.
- Newest files into your copy: `git fetch origin dart-v1 && git merge FETCH_HEAD`. A conflict you do not understand: `git merge --abort`, and tell the student.
- **You already worked in `~/GrappStar`?** Do not download into it. First `mv ~/GrappStar ~/GrappStar_mine`, then the download line, then your own copy as above, and carry your changes over one file at a time.
- **Files are gone after a download?** Look for folders beside it first: `ls -d ~/GrappStar*`. Committed work is still in git: `git -C ~/GrappStar reflog`, then `git -C ~/GrappStar branch rescue HASH`. Changes that were never committed are not in there. Do not clean up, do not download again, ask the chat.

## How results go to the chat

| What | How |
|---|---|
| The whole evening | one photo of `python3 ~/GrappStar/jetson_smart/start.py result`. The same text lies in `~/eye_test/RESULT_DATE.txt` |
| The webcam as a ruler, all details | the student sends the text of `python3 ~/GrappStar/jetson_smart/start.py ruler --read` and the file `~/eye_test/eye_DATE.csv` |
| The slip evening | the same with `slip --read` and `~/eye_test/slip_DATE.csv` |
| A program crashed | `~/smart_rover_problem.txt` |
| A change to a program | commit first, then `cd ~/GrappStar_work && git diff origin/dart-v1...HEAD > ~/for_the_chat.patch`, with two sentences: what was wrong, how you tried it |

**Never change a measured number,** never leave one out, never add one. A push was bumped: the line stays, write "bumped" with its number into the message to the chat, and measure once more. A guess that was written down before a test stays as it is. "Not tried" is a good sentence: say what you ran and what you only read.

## Before you say that something is repaired

`cd ~/GrappStar_work/jetson_smart && python3 -m pytest -q` (no camera needed). Red before your change too? Say so. Then let the student try **your** copy with the real webcam: `python3 ~/GrappStar_work/jetson_smart/start.py demo`. What the messages mean: the chat has a list of the 20 most likely ones, so quote the exact words.
