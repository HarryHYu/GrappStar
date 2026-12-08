# GrappStar project log

Dated record of what changed and why. Newest at the bottom. Details live in each area's REPORT/DECISIONS files.

| Date (Sydney) | Area | What changed | Where |
|---|---|---|---|
| 1-2 Nov 2026 | Dart | KEDGE v26 to v31 geometry, firmware v3, first handover | kedge/HANDOVER_v26_original.md, kedge/CLAUDE.md |
| 3 Nov 2026 | Base | Full base station design day: 5 CAD modules, about 230 parts, audit, sim, print pack, firmware base-1.3.1, Jetson app, system test 49/55, build guide | README.md "Status (3 Nov)" |
| 5-6 Nov 2026 | Base | D49 then D50: reel unit (capstan, cup, free spool) on a deck extension behind the launcher | base/spec/DECISIONS.md D49, D50 |
| 7-9 Nov 2026 | Dart | v32 (drills in augers), v33 (tapered gimlets), v34 (self-righting leg, pods at the tail, tail tie tether) | kedge/CLAUDE.md section 5 |
| 9-10 Nov 2026 | Dart | v34 review and fixes; firmware v4.3 (leg, righting, upright test); Jetson updated (465 tests) | kedge/V34_PROGRESS.md, firmware/dart |
| 10 Nov 2026 | Base | Show build (hand operated) and launcher-only display build (3 plates, about 670 g) for display | base/out/show, base/out/display |
| 11 Nov 2026 | Dart | v35: pods hinge at the front and fold aft, drill tips rake back toward the tether (tent peg); audit CLEAN, launcher fit FITS; reprint hull halves, tray and leg | kedge/CLAUDE.md section 5, kedge/pack_v35, kedge/dist_v35 |
| 11 Nov 2026 | Render | Blender mission animation: paddock env (photoscanned lawn), models (royal blue PLA, PPA-CF, layer lines, wear), real-time motion from the sims, two locked-off cameras; workshop-table HD stills | render/ (SPEC.md, BUILD.md), render/out |
| 8 Dec 2026 | Base | D50 archived on branch archive/d50-final. Harry: simplify to an MVP that only fires and reels, with automatic cocking and switching between cocking and reeling. Approved architecture D51: one wiper motor, direction selects the job through sprags (one way cocks and fires with the D50 launch drive, the other way reels with a spincast reel), fixed rail angle, no selector drum, no aim, no capstan unit; target about 55 printed parts | base/spec/D51.md (in progress) |
| 8 Dec 2026 | Docs | Project report draft (problem, requirements, design evolution dart v26 to v35 and base to D51, detailed design, verification so far with its limits, test plan with blank result tables, risks, data still needed) and filming plan (shot list per test stage, camera positions and settings, logs, safety, day checklists); both as Markdown and plain black PDF from make_report.py | docs/report/GrappStar_Report.md, docs/report/FILMING_PLAN.md |
| 8 Dec 2026 | Electronics | Electronics build guide for the beginner build: tools and consumables, safety rules, soldering and meter skills; per system parts, wiring table, Graphviz diagram, build order with meter checks, flashing, first power-on, bench tests with pass criteria and troubleshooting: dart v35 (firmware v4.3 pins, 45-wire cut list plus capacitor leads, v35 deploy and drill directions, charge lead), base D51 MVP (provisional until the D51 firmware lands), rover side (Jetson power, RC832 and capture, KEDGE WiFi, base USB); 22 doc disagreements listed | docs/build/ELECTRONICS_BUILD.md (+ .pdf), docs/build/electronics/, docs/build/make_electronics.py |
