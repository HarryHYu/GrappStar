# Page check of the PDFs under docs/

Read on 23 December 2026 (UTC), dart-v1 at 97c6445a. All 95 pages of the 25 PDFs outside build, next_version, student, safety and classpack were looked at as pictures (90 dpi). There is no docs/brief. Nothing was repaired.
Page = page of the PDF. Sure = how sure I am that it is a fault. Worst first inside each file.

## Faults

| File | Page | What is wrong | Sure | Better |
|---|---|---|---|---|
| learn/KNOW_YOUR_MACHINE | 10 | Figure of sum 3 says "without the line: 6.9 m" and "with the line braking: 6 m". The text under it gets 5.57 m and 4.8 m. The two labels are typed by hand in docs/learn/make_learn.py line 254 and look left over from the old springs. | sure | Draw the curves again and label them 5.6 m and 4.8 m. |
| report/GrappStar_Report | 4 | Figure 1 says "launcher D59", "base program 3.0.6", "dart program 4.6". The title says D65, and the tests use 3.0.8 and 4.8. | sure | "D65", "3.0.8", "4.8" in the figure. |
| report/GrappStar_Report | 15, 20 | Two "[GAP: ...]" notes in bold are still printed (photos; the student's own words). | sure (may be on purpose while it is a draft) | Fill them before anybody outside reads it, or drop them. |
| report/GrappStar_Report | 2 vs 16 | Page 2: the present dart "is printed as a plastic test build". Page 16: "Test print of dart v37 in PLA: started on 23 December". The logbook (page 4, entry 34) says the files call it printed on 24 December. | sure | Same words in both places, with the date. |
| report/GrappStar_Report | 1 vs 16, 22 | "State: 23 December 2026", but the report tells of changes and reading done on 24 December. | sure | "State: 24 December 2026". |
| report/GrappStar_Report, learn/KNOW_YOUR_MACHINE | 9 / 10 | Moving mass: report 492 g and 7.17 m/s (sled 152 g on page 9); guide sum 2: 0.484 kg with sled 0.147 and 7.23 m/s. base/spec/D51.md says 152 g with the pins. | fairly sure | One sled mass in both, or say what the 147 g leaves out. |
| report/GrappStar_Report | 1 | "[S1] to [S34] are files of the project". There is also S35 (page 2 cites it, page 21 lists it). | sure | "[S1] to [S35]". |
| report/GrappStar_Report | 16 | "all 8 from space, dunes and sand tests sat in loose sand or loose Moon soil" cannot be understood. | fairly sure | "Of 22 stuck rovers and robots that we collected, the 8 in space, on dunes or in sand tests all sat in loose sand or loose Moon soil." |
| report/GrappStar_Report | 10 vs 17 | Time to turn upright: "17.1 s at most" (page 10, random landings on loam) and "at most 17.8 s" (table 11.3, row 2c). 17.8 seems to be the fixed cases. | unsure | Say which set each number is from, or use one. |
| learn/KNOW_YOUR_MACHINE | 17 vs 11 | Answer 39: "about 15 N for each ampere above 1.5 A". Sum 6 and report page 8: 16.6 N per ampere. | sure | "about 16.6 N for each ampere above 1.5 A". |
| learn/KNOW_YOUR_MACHINE | 16 vs 11 | Answer 30: the line brakes with "about 0.4 N". Sum 3 uses 0.46 N, the report 0.5 N. | fairly sure | "about 0.5 N". |
| report/logbook/LOGBOOK vs report, guide | 3 | Entry 19: the D50 launcher had "197 printed parts". Report page 15 and guide pages 5 and 6: 202 printed pieces. | fairly sure | One number; if they count different things, say so. |
| report/FILMING_PLAN_2 vs rough_cut/NARRATION | 2, 3 / 2 | Plan: the Conrad film is 4 minutes 15. Narration and shot list: "the long film, 4:00" with other shot names (A to Q against 0 to 7). | fairly sure | Say which of the two is the film to cut, and mark the other old. |
| report/rough_cut/SHOT_LIST vs FILMING_PLAN_2 | 1 / 2 | Shot C: "no, first the new files". Filming plan 2: the repaired launcher files are there since 24 December. | fairly sure | "no, print the repaired parts first". |
| report/rough_cut/NARRATION | 2 | Short film 0:47: "We built and tested, an AI tool calculated." No test of the machine has happened, and the line has no gap or date. | fairly sure | "We print and test, an AI tool calculated." until a test is done. |
| report/after_the_drill_test/THREE_DOORS | 1 | Labels in the small pictures of the HALF and NO boxes cannot be read (the eight shape names in NO are a few pixels high). | sure | Bigger pictures, or names as normal text under them. |
| report/FILMING_PLAN (marked OLD) | 3 | Figure 1: the seven frames are so small and dark that dart and base cannot be made out; one panel is black. It also points to "report section 5.6" and "table 7.5", which are other things today. | sure (low weight, the plan is old) | Drop the figure or the whole old PDF. |
| review/attack_wiring/CHECK_BEFORE_POWER | 1 | "One page for the dart, one for the launcher": the dart runs onto page 2. | sure (small) | "The dart first, then the launcher." |
| report/paper/paper/paper | 6 | A long dash as "same author" mark in reference [30] (and one after "Abstract" on page 1, from the IEEE pattern). | sure (small) | Write the publisher's name again in [30]. |

## Checked and found in order

- No sentence in these PDFs that reports a test of the machine that did not happen, apart from the narration line above. The "invented_results" figures are stamped INVENTED DATA.
- The figures with axes have units.
- The files named as proof or guide exist, except docs/competitions/*.md (report pages 21), which the report itself says are private and not in the public copy.
- No page with text cut off, overlapping or running out of the page.
