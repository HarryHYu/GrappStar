# Plan: How early can a simple slip alarm warn a wheeled robot?

Written and committed on 29 December 2026, **before any new recording was opened**. Changes later are listed at the end, with the reason.

**Not blind:** the FoMo recordings (Boxan et al. 2026, CC BY 4.0) were already used in this project, both halves, with a "half the way lost" rule. Only recordings found **after** this page count as a fresh test.

## Question

From what a small robot can measure, how many seconds before a wheeled robot stands still with turning wheels can a simple rule call, how often does it call for nothing, and which of four rules does best?

## Words

- **Signals**, ten times a second, only the past used: wheel speed (rim, counted), real speed over ground (from the recording's best position source), motor current or power if recorded.
- **Lost** = 1 - (way over ground / way of the wheels), both summed over the last 1.0 s. Only while the wheels turn forward faster than 0.03 m/s.
- **Event:** the wheels turn forward; the robot came along (lost under 0.2 for 2.0 s); then lost is at least 0.85 for 0.5 s or more. **Standstill** = the first of those samples.
- **Call:** a rule turns on (after having been off).
- **In time:** a call from 10.0 s to **1.0 s before** the standstill (1 s: a person or a program still has to stop the wheels). **Late:** from 1.0 s before to 5.0 s after. **Missed:** neither.
- **False call:** a call outside 10 s before to 5 s after every event. Counted per 10 minutes of forward driving, in two kinds: *with slip* (lost over 0.4 in the last second) and *for nothing*.

## The four rules (each must hold 3 samples in a row)

1. **Half lost:** lost > L. Once with L = 0.5 as it stands, once tuned: L in 0.3, 0.4, 0.5, 0.6, 0.7.
2. **Current:** current > k x usual; usual = middle of the last 30 s of forward driving. k in 1.2, 1.3, 1.5, 1.8, 2.2.
3. **Both:** lost > L and current > k x usual. L in 0.3, 0.4, 0.5; k in 1.1, 1.2, 1.3, 1.5.
4. **Wheels and power up together:** wheel speed now (1 s) > (1 + a) x its last 5 s, and current (or power) now > (1 + b) x its last 5 s. a in 0.02, 0.05, 0.1, 0.2; b in 0.1, 0.2, 0.3, 0.5.

## Tuning and counting

- FoMo: **tune** on drives of November 2024 to January 2025, **count** on March to November 2025. Both shown.
- Of each rule's settings, take the one with the most events in time among those with **at most 4 false calls (both kinds) per 10 minutes** on the tuning half; then fewer false calls. If none stays under 4, the one with the fewest false calls, marked.
- New data sets: the settings frozen from the FoMo tuning half. No tuning on them.

## Also reported

- For every event: seconds from the first loss of 0.2 and of 0.5 (lasting to the end) until the standstill.
- Whether driving back at the moment of the call would have worked. Expected answer: recordings cannot say, because nobody drove back at that moment. What the drivers did afterwards may be described, not counted as proof.

## Stated in advance

If most events give less than 2 s between half lost and standstill, the headline is that a simple alarm mostly comes too late. With under 20 events no rule is called better than another unless it is ahead by more than one event in both halves and in every fresh set.

## Changes after the data were opened

1. **No change to the question, the events, the rules or the scoring.**
2. Added one table that is **not scored**: all ARTEMIS pulling runs with a usable position, because most of them fail the "came along" condition by a little and still end at a standstill.
3. Positions of RoBivaL are used only with an RTK fix (90 % of a run); other runs are left out. Wheel radius of ARTEMIS: taken from its straight drives.
