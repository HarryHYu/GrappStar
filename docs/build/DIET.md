# The student's folder on a diet

24 December 2026. The student works alone and holds the zip `Print_these_next.zip`, the thin folder (12 pages), the phone page and the help page. So every sheet of folders 1 to 3 was read against these. COUNTED, with the covers:

| Folder | Before | Now | Goal |
|---|---|---|---|
| 1, the first three days | 14 pages | 8 | 8 |
| 2, after the drill test | 15 pages | 10 | 10 |
| 3, dart, winch, sand | 26 pages | 13 | 15 |

**Nothing was deleted.** Every paper still lies where it is made. **No number moved:** sheet 8 is still sheet 8, because the calendar and older papers name it. The cover of each folder says where a missing number is. The list with the reasons is `GONE` in `make_student_set.py`.

## Folder 1

| Sheet | Pages | Says it all elsewhere? | Form? | What happens |
|---|---|---|---|---|
| 1 For a parent | 1 | mostly on thin page 3, but the days with an adult and the money stand fuller here | no | stays |
| 1b Have it | 2 | no | no | stays |
| 2 TODAY | 1 | thin pages 1, 4 and 10 | no | out |
| 3 Small tests card | 1 | thin page 2 has half of the stop numbers | boxes | stays, it is the safety card |
| 4 Sign this before the drill test | 1 | the same sheet is in the zip, `EXPECT` | yes, in the zip | out |
| 5 Does one drill bite | 1 | thin page 4 has a shorter form | yes | stays |
| 6 Pull it before you take it out | 1 | the same sheet is in the zip, `PULL_IT_THERE` | yes, in the zip | out |
| 6b No luggage scale | 1 | the same sheet is in the zip, `PULL_WITHOUT_A_SCALE` | no | out |
| 7 Photos of the wiper motor | 2 | page 1: thin page 10 and the white card in the zip. Page 2: no | questions on page 2 | page 1 out, page 2 stays |
| 8 Letter to the police | 1 | no | yes | stays |
| 9 Print this first | 1 | it is page 1 of `00_READ_THIS_FIRST` in the zip | no | out |
| 10 Small screw | 1 | the same sheet is in the zip, `Small_screw` | yes, in the zip | out |

## Folder 2

| Sheet | Pages | Says it all elsewhere? | Form? | What happens |
|---|---|---|---|---|
| 1 Three doors | 1 | thin page 5 | no | out |
| 2, 3, 4 The three plans | 3 | no. He reads one of them, nobody knows yet which | no | stay |
| 5 How hard is the ground | 1 | thin page 6, but only for ordinary ground | yes | stays, two doors need the bed too |
| 6 Garden test | 2 | the two mornings: sheet 8, thin pages 7 and 8. The other six pieces: only for a third day | no | out, one stop number moved, see below |
| 7 Garden test form | 1 | thin page 8 has a shorter form | yes | stays |
| 8 Garden day step by step | 2 | no | no | stays, with one more line on top |
| 9 Evening chart | 1 | the phone page Garden pull test draws it, with our guesses | could be filled in, need not | out |
| 10 Four new drill ends | 2 | no | yes | stays |
| 11 Salt test | 1 | it decides nothing, the ten drops do | only for a free evening | out |
| 12 First garden round in pictures | 1 | sheet 8 says the same in words | no | out. **The one I am least sure of:** it is the only sheet with many pictures of the garden round. Sheet 8 names its place |

## Folder 3

| Sheet | Pages | Says it all elsewhere? | Form? | What happens |
|---|---|---|---|---|
| 1 The dart in one evening | 2 | the same sheet is in the zip | no | out |
| 2 Dart clean and try | 5 | cleaning and trying: `Take_the_supports_off` and `The_dart_in_one_evening` in the zip. The five measurements: not needed any more. The table "too tight or too loose": here only | table | page 5 stays, pages 1 to 4 out |
| 3 Second evening | 1 | the same sheet is in the zip | yes, in the zip | out |
| 4 Small dart plate | 1 | the same sheet is in the zip | no | out |
| 5 Start the launcher | 1 | no | boxes | stays |
| 6 Try the keys | 1 | no | no | stays |
| 7 BOOK 1, rules and plate 1 | 5 | no | boxes | stays |
| 8 Sand test | 3 | thin pages 11 and 12 have a shorter form | yes | stays |
| 9 Sand days step by step | 1 | no | boxes | stays |
| 10 Take the supports off | 4 | the same sheet is in the zip | no | out |
| 11 Ribs for the wheels | 1 | the same sheet is in the zip | yes, in the zip | out |
| 12 Ten drops | 1 | the same sheet is in the zip, `Ten_drops`. Thin page 9 has the form too | yes, in the zip | out |

## Safety lines

Four rules stood only on sheets that went out. They are now the line on top of sheet 8, the garden day: **never hammer the screw; turn it clockwise, never back; wood on the stick, never steel; a steel tent peg: stop at 6 kg.** All other stop numbers and "never" of these sheets stand on a sheet he still holds.

`test_student_set.py` checks it: it reads every page that went out, takes each sentence with "never" or with a stop number, and looks for it, or for the words written down for it in `MOVED`, on the sheets he still holds. Four sentences say "never" and are no rule for the hands (`NO_RULE`): the motor was never measured, the scoop that never digs in, write never "the same", and never mix two print settings (the second setting is named on no sheet he holds). Another test looks that every sheet that left for the zip is whole in the zip. A third one keeps the three folders at 8, 10 and 15 pages.

NOT checked: a person has not tried to work with the smaller folder.
