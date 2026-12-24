# Is the black dart still strong when it is damp or hot?

24 December 2026. **CALCULATED, nothing was printed, wetted, heated or pulled.** Sums: `dry_wet_hot.py`.

**Answer: yes, since the drill's socket was made stronger the same evening ([SOCKET](../../../kedge/round11/socket/SOCKET.md)). Dry, damp or 50 degrees warm every place keeps 2 times at 40 N when both drills hold. Damp and hot together the socket can fall to 1.5. If one drill holds alone, it is 2.1 dry, 1.7 damp, 1.5 at 50 degrees, 1.1 with both. Nobody has measured our layers, so the careful rule stays: a warm or damp dart is pulled with 2 kg, not 4.**

"Times" = how many times stronger the plastic is than it must be. Rope 40 N (4 kg), **both drills hold**.

| Place | Carries, MPa | Dry, 23 degrees | A month in damp air | Dry, 50 degrees | Damp and 50 degrees (GUESSED) |
|---|---|---|---|---|---|
| **Drill's socket, across the layers** | 8 to 10 | 3.0 to 7.2 | 2.4 to 7.2 | 2.1 to 6.5 | **1.5** to 5.8 |
| the same, one drill alone | 11 to 14 | 2.1 to 5.3 | **1.7** to 5.3 | **1.5** to 4.7 | **1.1** to 4.2 |
| **Arm's tongues in the socket, along** | 29 to 34 | 3.2 to 5.8 | 1.9 to 5.2 | 2.3 to 5.2 | **1.3** to 4.3 |
| **Bar in the tail** for the rope, across | 4.2 to 6.5 | 4.6 to 14 | 3.7 to 14 | 3.3 to 12 | 2.3 to 11 |
| **Arm's stop**, along | 15 | 7.2 to 11 | 4.3 to 9.8 | 5.0 to 9.8 | 2.9 to 8.2 |
| **Holes of the arm's axle**, along | 4.3 | 26 to 39 | 15 to 35 | 18 to 35 | 10 to 30 |

Bar, stop and holes are printed so that the pull goes one way only: the other way was never summed. **One drill alone** doubles the stop and the holes. **A badly dried roll** (12 MPa across, GUESSED): socket 1.2 to 1.5, with one drill alone about 1, bar 1.9 to 2.8. **The first, thinner drill** had 1.5 to 4.5 dry, 0.8 at the worst; the plastic one that is already printed still has that shape.

## What the student does. Nothing to buy

1. **Shade.** The dart waits in the shade, under a light towel, never in a car. In cars parked in the sun on days over 35 degrees the air was 47 degrees after one hour and the dashboard 69, in the shade 38 (measured [6]). The battery cells must not lie there either.
2. **Feel it before every pull.** Warmer than your hand? Then half an hour in the shade first (the half hour is GUESSED). Several long tries in hard ground also warm the socket from inside: three of 90 seconds by about 40 degrees (calculated, `LIFE_OF_THE_HOLE.md`). Then wait too.
3. **Dry box.** Black parts lie in a box or bag that closes, with the small drying bags that came with the rolls.
4. **Warm, or a month in the open? Pull 2 kg at most** (`l20` in the winch's program). That leaves 3 times and more with both drills, and about 2 when it is damp and hot and one drill holds alone.
5. **Bucket test again** after a month in the open, with the spare drill that lay beside the dart: 5 kg, four sides (`PROOF_LOAD.md`). Only this test knows the real layers.

## Where the numbers come from

| Number | Used | Source |
|---|---|---|
| Along, dry | 110 to 168 MPa | Bambu PPA-CF 168 [1]. Raise3D PPA-CF 122 [2] and 110 [3], after some days in normal air |
| Across, dry | 30 to 58 | Bambu 57 [1], Raise3D 58 [3]. **30.2 for a single wall [2]: the socket is a thin wall, so 30 is not too careful** |
| Damp, along | 60 to 90 % stay | no sheet has it for this plastic. Two other carbon nylons, dry and damp: 103 and 63 MPa [4], 105 and 82 [5]. Glass filled PPA 32 and 28 kpsi [7] |
| Damp, across | 80 to 100 % | 18.2 and 19.1 [4], 67.7 and 64.4 [5]. The 80 is GUESSED |
| 50 degrees, dry | 70 to 90 % | another carbon nylon, printed: 50 MPa at 25 degrees, 38 at 50 [8]. It gets soft from 70 degrees on, ours from 85 [1]. Glass filled PPA keeps 64 % at 100 degrees [7]. Across the layers nobody measured it: taken the same |
| Damp and 50 | 40 to 75 % along, 50 to 80 % across | **GUESSED.** Damp nylon gets soft earlier: one PPA at 84 degrees, not 123 [7]. The same guide says 80 can become 60. Ours, 85 when dry, would then come near 50 to 60 |

- **How wet?** Bambu says 1.3 % of water at 55 % damp air [1]. PPA takes it up slowly, thick pieces need months or years [7], thin walls less. In rain or at the coast it can be more.
- **Not known:** which maker's roll it is, and how our layers come out. That matters more than damp and heat together: between 30 and 58 MPa lies a factor of 2. If the drill is stiffer than we think, the socket carries 14 to 17 MPa with one drill alone, not 11 to 14.
- **Left out:** jerks, many pulls, a pull that lasts for minutes on warm plastic (it creeps).
- **The ground lets go first** in most cases: 2 to 10 N at the depth really reached (`SLEEVE_OWN.md`). The danger is very good ground, all the way in, on a hot day.
- The plastic dart (PLA) is much worse: soft from 45 to 60 degrees. In the sun it is not pulled at all.

Sources, opened on 24 December 2026: [1] [Bambu PPA-CF](https://www.additive-x.com/shop/mpattachments/file/viewonline/id/916/product_id/2729) (a shop's copy). [2] [Raise3D Industrial PPA CF](https://cdn.shopify.com/s/files/1/2104/4351/files/Raise3D-Industrial-PPA-CF_TDS.pdf). [3] [Raise3D Hyper Core PPA CF25](https://3d-drucker-experte.de/media/pdf/3e/55/df/Raise3D-Hyper-Core-PPA-CF25_TDS_V1-0.pdf). [4] [Ultrafuse PAHT CF15](https://cdn.shopify.com/s/files/1/0789/2979/files/Ultrafuse_PAHT_CF15_TDS_EN_v3.5.pdf). [5] [PolyMide PA6-CF](https://cdn.shopify.com/s/files/1/0603/6609/files/PolyMide_PA6_CF_TDS_V5.pdf). [6] [News of the university that measured the cars](https://news.asu.edu/20180516-discoveries-asu-study-hot-cars-can-hit-deadly-temperatures-within-one-hour) (read in the search result only). [7] [Amodel PPA design guide](https://www.albis.com/dam/jcr:9e4b4abc-f5d4-4595-a529-ad4a322a21b5/Amodel-PPA-Design-Guide_EN-199438.pdf), injection moulded, glass. [8] [Zach and Dudescu 2025](https://www.mdpi.com/2504-477X/9/11/624), table A1, read by a reading program and not checked against the printed table; the 50 MPa at 25 degrees also stand in [their other paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12252383/).
