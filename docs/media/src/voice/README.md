# The computer voice in the film

A stand-in until the student records their own voice. The student chose it ("Man 2A"). It is a made-up voice from a written description (Qwen3-TTS, Apache 2.0), not a copy of a real person.

- `voice_lines.zip`: the 51 lines as used (`00.flac` to `50.flac`, in the order of `../toons/say.py`) and the made-up sample of the voice.
- `pickm.py` chooses between two takes, `mix.py` and `final.sh` put them over `mix_for_voice.m4a` (`final.sh man2 null OUT.mp4 -0.7`: 4 percent slower and a touch lower), `check.py` listens to the finished sound, `score.py` and `tough.py` measure how natural, how high and how lively a voice is.
- `giant.py` holds the slowing (`lower`) and a very deep effect that is not used: the student found it too deep.
- The programs expect to lie in one folder with `m/` (speech recogniser), `dl/` (UTMOS), `mm/` (the takes) and `room.wav` (the mix with room for the voice, 48 kHz).
- `mixsong.py` puts the song the student chose over the build part (2:01.6 to 2:59.5): drop on the snap of the dart, nothing while the machine falls, drop again when it lands. The song itself is NOT in the project, because it belongs to somebody else: it goes to `song/s.wav`, and the effects and the music of `../toons/audio.py mix` to `stems/`. Line 19 is cut in two (`song/19a.wav`, `song/19b.wav`, cut at 2.37 s) so that the drop is free.

# The sounds of the man in the film

- `man_real.flac` + `man_real.json`: 46 grunts, hms, laughs and so on, cut from ONE recording of one real man, so that he always sounds like the same person: "Surfer dude - kit - Generic lines kit" by Sadiquecat, freesound.org sound 818978. The site's search lists it as Creative Commons 0 (free for everyone); its own page could not be opened by program, so look at it once before the film goes public.
- His screams, the "aaah" and the whistling are still computed (`../toons/audio_voice.py`). The high note of the whistling is off on purpose.
- The shorter script (27 December): `voice_lines_2.zip` holds the 11 new or shortened lines, `pick4.json` says which recording belongs to which line of `toons/say.py`, `newlines.py` speaks new lines (its voice sample is `ref_man2.flac` in `voice_lines.zip`; the sample `ref/man2.wav` was broken, do not use it), `cutold.py` cuts lines out of the older recordings, `mixsong4.py` mixes voice, song and effects. The song itself is not in the project.
- He swears at the dart (fourth version): `curse.py` cuts six more sounds out of the same recording, with a censor beep over every bad word. The film is for families: the beep starts before the first letter of the f-word and only a faint "you" is left; the other one is "oh sh" and then the beep. Only the beeped sounds are in `man_real.flac`; the recording itself, with the words, is not in this project.
