# Plan for the two new measurements (written and committed before they were run)

**Question of the note:** Can a webcam tell a small rover where the ground is soft?

**Honest order:** the network, its pixel scores and its landing-spot counts were measured **before** this note was
planned (see `jetson_smart/ground_eye/results/`). What is new, and fixed here before running it:

1. **Was there a good spot at all?** Run the same spot rule on the people's marks instead of the network's answer. That
   gives, for each test set, the pictures that had a good spot. Then count how many of those the network found, and how
   many of its spots were on them.
2. **Fair comparison with the small judge** of `jetson_smart/ground_scanner/` (commit b86e68320): its own cutting
   program makes the one-kind squares (GOOSE-Ex excavator, and COCO val2017 odd photo numbers); both its judges and our
   network answer the same squares. Our network is counted twice: seeing only the square, and seeing the whole photo
   and read inside the square. A square's answer is the class most of its points get. Counted: right, do not know, and
   stone or hard floor called soft.
3. **Learning curve:** from the network of the first training run (no low-view pictures), 6 minutes of further training
   each with 0, 60, 170 and all 510 low-view GOOSE-Ex pictures (nested, fixed order), counted on the walking robot's and
   on the excavator's test pictures. One run per point, so differences of a few points mean nothing.

The test sets are not changed. No number is chosen after looking at it.
