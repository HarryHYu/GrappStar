# The sound of the project film

Music, effects and mix, all computed here. Nothing is recorded or downloaded, the tune is our own. **Nobody has listened to it yet:** it was measured and drawn, not heard.

| File | What it does |
|---|---|
| cues.json | **the only file to change for true times:** which effect at which second of which shot, music, silence |
| audio.py | the mixer: `python audio.py` alone prints all commands |
| audio_inst.py, audio_tune.py, audio_fx.py | instruments, our tune in seven dresses, about 90 effects |
| audio_voice.py | the voice of the man: `python audio_voice.py out/voice` writes every sound as a wav |
| audio_check.py | measures and draws |

## True times

1. `[1.7, "jolt", 1.0, 0]` = at 1.7 s of the shot, effect, strength, left -1 to right 1. `"p41"` instead of the second = picture 41 of the shot, `-0.7` = 0.7 s before its end. The moment is that of the **hit**; run-ups come before it by themselves.
2. `python audio.py shot ID film=preview.mp4` puts the sound of one shot under its preview: out/ID_sound.mp4 (made by the program).
3. Music: `from` and `to` are moments of the picture (the anchor snags, the eye closes). The bars stretch to fit; `check` says when to add or take away a bar. Move the lines under `silence` too: there everything is cut to nothing, whatever the lists say.
4. `level` in cues.json holds the big curve of loudness: how much louder or softer a whole shot is played (dB). `check` says if the blow in mo6_whack is still the loudest moment.
5. `marks` in cues.json gives a moment of a shot a name, for example `"thud": 1.3`. `"thud"`, `"thud+0.1"` and `"thud-0.1"` may stand wherever a second does, also under `music` and `silence`, and `"sec": ["strain", "over"]` lasts from one to the other. So one number moves everything that belongs to it.
6. `python audio.py beats bu1_dart` prints the beats. Parts that click in on them sit in the music.
7. `python audio.py mix`, then `python audio.py check`. Lengths of shots come from `timeline.py`.

## The voice

`mix` writes two versions, both at the full length of the film:

| File in out/ | For what | Loudness |
|---|---|---|
| mix_final.m4a, mix.wav | the film without a spoken voice: full music everywhere | -16 LUFS |
| mix_for_voice.m4a, ready.wav | under every line of `say.py` the music steps back by 13 dB, long background sounds and the man's own noises by about 6 dB | -17 LUFS |

Between two lines less than 1.1 s apart the music stays down. `deeper` in cues.json lets it step back further in one shot (1.12 = 12 % more dB). `lower` in cues.json makes the music a little softer round one important moment: [shot, from, to, dB]. The finished ones lie in docs/media/film/parts/toons.

`python audio.py mix voice=VOICE.wav` (as long as the film, silence where nobody speaks) lays the voice on top. The music goes at least 12 dB under it while somebody speaks and comes back in the pauses. If you lay a voice over `mix_for_voice.m4a` by hand, set it to about -13 LUFS and keep it to the times of say.py.
