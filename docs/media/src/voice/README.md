# The computer voice in the film

A stand-in until the student records their own voice. It is a made-up voice (Kokoro-82M, Apache 2.0, made a reference; Chatterbox Turbo, MIT, spoke the lines), not a copy of a real person.

- `voice_lines.zip`: the 51 lines as used (`00.flac` to `50.flac`, in the order of `../toons/say.py`) and the reference voice.
- `refs.py` makes the reference, `cb.py` speaks, `make.py` records several takes and checks the words, `pick.py` chooses, `mix.py` and `final.sh` put them over `mix_for_voice.m4a`, `check.py` listens to the finished sound.
- `giant.py` is a very deep effect and is not used: the student found the deep voices too deep. The voice in the zip is `man1` (about 123 Hz).
- The programs expect to lie in one folder with `m/` (models), `ref/`, `takes/` and `room.wav` (the mix with room for the voice, 48 kHz).
