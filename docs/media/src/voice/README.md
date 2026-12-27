# The computer voice in the film

A stand-in until the student records their own voice. The student chose it ("Man 2A"). It is a made-up voice from a written description (Qwen3-TTS, Apache 2.0), not a copy of a real person.

- `voice_lines.zip`: the 51 lines as used (`00.flac` to `50.flac`, in the order of `../toons/say.py`) and the made-up sample of the voice.
- `pickm.py` chooses between two takes, `mix.py` and `final.sh` put them over `mix_for_voice.m4a` (`final.sh man2 null OUT.mp4 -0.7`: 4 percent slower and a touch lower), `check.py` listens to the finished sound, `score.py` and `tough.py` measure how natural, how high and how lively a voice is.
- `giant.py` holds the slowing (`lower`) and a very deep effect that is not used: the student found it too deep.
- The programs expect to lie in one folder with `m/` (speech recogniser), `dl/` (UTMOS), `mm/` (the takes) and `room.wav` (the mix with room for the voice, 48 kHz).
