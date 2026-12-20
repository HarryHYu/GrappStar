# KEDGE v37: progress and decisions (running handover)

Start 20 Dec 2026 from Harry's v36 PLA fit test (V36_TEST_NOTES.md, findings 1 to 13 and the v37 plan). Generator kedge_v37.py
(copied from kedge_v36.py; v36 and its outputs stay as they are). Outputs out37, pack_v37, pub37, dist_v37.

## Design decisions (made here, Harry said "don't ask me anything")
- FIT table in the generator (one place): every slide, running fit, key fit, press fit and pocket takes its clearance from it.
- Deploy motor: the separate deploy lid goes away. The top cover runs forward to the front block (x 44) and its hump clamps the worm
  box; its front end is a 2 mm full-width tongue that slides under the front block. The motor is also captured by its own shaft (the
  couplers in the journals). The cover is locked by the tail cover's two screws. No small tabs.
- Leg motor holder: the front block's lower interior is filled with frame material round a snug well (chamfered lead-in); the holder
  is held by one M3 x 8 from below into an insert; holder prints on its flat side.
- Line: tied to the FRAME: a 5 x 5 PPA-CF bar across the tail bay between the rails (the line wraps round it). The tail plate becomes
  a plain tail cover (two M3 x 8 into inserts in the tail blocks), with holes for the line, USB and the plugs. JST headers move to the
  bay floor, pressed into pockets (no glue).
- Cells: TPU clamp strips under deck 1 give real preload. Trays: generous groove clearance, wedge seats at the front, the tail cover
  pushes them home. No click.
- Nose: snap ridge on the frame's seat, groove in the TPU nose.
- Leg plug feather: a flat-faced hinge boss on the skin round each plug; plugs press in, no glue, with a puller hole.
- Keel: the cells and the decks move up 0.2 so the keel is 1.2 on its centre line.
- Drill motors: a centre post on the arm's end wall takes out the 1.2 mm play (terminals stay free).
- No glue anywhere; screws: M3 x 8 into M3 x 4 x 5 inserts (Ø4.0 x 6 holes, as base).
