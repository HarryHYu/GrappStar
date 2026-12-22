# Base round 3 (D53): running handover

Working notes so that the work survives an interruption. Newest state at the top of each section.

## The job

Make the base ready for testing: connect it to the real wiper motor through the white wheel, match it to dart v37,
make every part printable and easy to build, test in stages. Decisions go to DECISIONS.md from D53 on, guesses to
ASSUMPTIONS.md, prints and build sheets to base/stages/.

## Facts found about the motor (from the photos behind the parts in originals/measurements.pdf, pages 30, 31, 35, 36)

- Round silver gearbox, cover about 70 mm across (72 and 68 by two ellipse fits with the breadboard as the ruler),
  screw ears on a circle of about 74 mm. The two visible ears are about 106 deg apart, so three at 120 is a guess.
- The motor can (about 36 to 40 mm) lies along a tangent of the gearbox, on the side away from the visible ears.
- The original gearbox output does not turn any more (the linkage that swung it is out). Only the white wheel turns.
- Small marine and van wipers of this size are rated about 6 N m at the swinging shaft, which is about 4 to 5 N m at the
  wheel; bigger ones 12 to 18. Honest range for this wheel: 5 to 12 N m stall, not the 15 N m the old model assumed.

## Decisions so far

See DECISIONS.md D53 on.

## Status

- [ ] measuring card and photo script
- [ ] motor coupling (cover, drive disc, floating joint, pinion, motor plate)
- [ ] dart v37 match
- [ ] part review against the dart lessons, hardware design-outs
- [ ] ASSUMPTIONS.md
- [ ] stages 0 to 5: plates, build sheets
- [ ] safety text and the carriage block
- [ ] full pipeline, launcher fit, renders looked at
