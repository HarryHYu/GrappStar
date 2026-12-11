# 5. Base assembly

The D51 assembly steps come from the base pipeline: every step is generated from the same model that passed the
collision audit, with a picture per step. They are in the D51 build sheet `base/out/d51/guide.pdf` (attached as an
appendix at the end of this guide), which also has the parts list, the print list and a labelled page on how the
reel works.

@exists base/out/d51/guide.pdf

General rules for the base:

- Heat-set inserts: soldering iron with the insert tip, about 220 C in PLA and about 280 C in the PPA-CF motor
  puck; press straight in, let it cool before loading.
- Bearings: press in square with a flat block, never hammer on the inner race.
- Keyed shafts: check the key slides in the sprag (CSK20PP) keyway by hand before final assembly. Check each sprag's
  free direction before it goes in (the build sheet says which way).
- Flats on the 8 mm rods: file a 0.5 mm flat as long as the build sheet says; the printed gears' D bores slide onto
  it. A drop of thin CA on the flat fixes a gear.
- Turn every train by hand (battery unplugged) after each step: it must turn without binding before the next step.
- Leave the springs off until test stage 5 (section 12).
- Motor puck: bolt the wiper motor to the puck adapter on the bench first (M6 bolts through the puck slots), then
  feed the puck into the motor plate window from behind and fit M3 x 12 from the front into the lip inserts.
- Coupler: coupler hub onto the wiper shaft (flats in line), the M8 nut on the thread, then the outer coupler over
  the hub and a printed shear pin through both.
- The winch goes in a fixed order (the build sheet steps): the idler on its pin in the drive bracket first; the drum
  frame on the rail's rear block; the drum and the collar held between the cheeks while the shaft is pushed in from
  the far side (turn the shaft so the collar screws on); the bushing ring and the finger; the drum gear last, once the
  rail is on the base, in mesh with the idler. Check by hand: backward the collar walks into the drum's teeth and the
  drum winds; forward it walks out and the drum stands.
- The line: tie it through the drum core before the drum goes in. On the rail it runs straight from the top of the
  drum through the yoke post hole and the pusher hole to the tail tie: nothing to thread round.
- Wires: leave a 150 mm loop at the rail for SW_SEATED and SW_HOME. Never route a wire across a moving part (the lane
  and the winch gears turn whenever the wiper turns).
- Contacts: set each gap by turning the screw (MEASURE_LIST G12).
