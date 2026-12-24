# Where every answer comes from

Made by `build.py`: it looks for the quoted words in the paper and stops when they are gone. Line = line of the text file, page = page of the sheet.

1084 pages: 46 choices, 354 questions, 90 red pages, 594 answers. 339 fault buttons.

All numbers in these papers are CALCULATED or taken from data sheets unless the paper says measured. Nothing here has been tried on a finished machine.

## Our own words, not from a paper

Said on the page, but in no paper of this project (general workshop knowledge, please check them once):

- Meter ranges (20 volts, 200, 2000, 20 k, 200 k): the smallest range above the expected value.
- Washing the printer's plate with water and dish soap. The papers only say: wash the plate.
- Test a USB cable with a phone: does the computer show its files?
- The three bank cards (3 x 0.76 mm = 2.3 mm) for the 2 mm rule.
- On many chargers red means charging. The page says that our papers do not know this charger's lights.
- Curly quotes come from phones and text programs.
- Small tests: hold the rim cutting knife away from the hand; let a piece get cold first; look for a HOLD button; write both numbers when two people disagree; a scale that ends early sets the stop number; nothing else may move in the webcam's picture (no hands, no cat).
- Water hard ground and wait an hour.
- The pencil test for hard ground.
- 15 kg are 33 lb, 2 litres of water show about 4.4 lb (1 lb = 0.4536 kg). Many scales have a button for the unit.
- How a zip is opened on Windows, Mac and phone.
- The sentence for a neighbour.
- A white page: wait, load again, another browser. Never clear the browser's data.
- Bend the battery spring a little longer when it does not press.
- The second voltage converter may replace the first one after it is set to 5.04 volts.
- Watch or keep cells outside for an hour after a wrong charge or when they warm up without a reason.

## The faults

| Fault | First page |
|---|---|
| It smokes, hisses, swells or burns (Danger now) | `x_fire` |
| The launcher is drawn and something is wrong (Danger now) | `x_drawn` |
| The big motor does not stop, or starts by itself (Danger now) | `x_run` |
| I hold the hand crank and it does not turn light (Danger now) | `x_crank` |
| The hand crank slipped out of my hand (Danger now) | `x_slip` |
| A finger, hair or cloth is caught (Danger now) | `x_caught` |
| We hit a pipe or a cable while digging (Danger now) | `x_dig` |
| Somebody is hurt (Danger now) | `x_hurt` |
| A spring broke or came off (Danger now) | `x_spring` |
| The rope is tight and the dart is stuck (Danger now) | `x_rope` |
| A corner lifted, or the part is bent (What is wrong with the print?) | `pl1` |
| A part fell over, or it printed a ball of threads (What is wrong with the print?) | `pf1` |
| Dart: two parts do not go together (What is wrong with the print?) | `m_fit` |
| Launcher: too tight or too loose (What is wrong with the print?) | `pg1` |
| The support plastic does not come off (What is wrong with the print?) | `ps1` |
| Black strong plastic: threads, rough, or it stops (What is wrong with the print?) | `pb1` |
| Soft plastic: jams, threads, or it splits (What is wrong with the print?) | `pt1` |
| The part is too light (What is wrong with the print?) | `pw1` |
| The brass insert is crooked, turns or does not fit (What is wrong with the print?) | `pi1` |
| A screw turns and turns, or the plastic splits (What is wrong with the print?) | `pk1` |
| Something thin snapped off (What is wrong with the print?) | `pn1` |
| The slicer shows a warning, or a wrong time (What is wrong with the print?) | `pz1` |
| The lid does not go down (Dart: which two parts?) | `f_lid` |
| Nothing lights up (Dart: what do you see?) | `dk1` |
| The computer does not find the dart over USB (Dart: what do you see?) | `du1` |
| Loading the program ends with an error (Dart: what do you see?) | `dl1` |
| The Serial Monitor stays empty (Dart: what do you see?) | `de1` |
| No WiFi name KEDGE (Dart: what do you see?) | `dw1` |
| The page does not open or keeps going away (Dart: what do you see?) | `dg1` |
| Current sensor missing (INA219 MISSING) (Dart: what do you see?) | `di1` |
| Motion sensor missing (BNO085 MISSING) (Dart: what do you see?) | `db1` |
| The motion sensor says a wrong side is up (Dart: what do you see?) | `dx1` |
| A motor does not turn (Dart: what do you see?) | `m_nomot` |
| A motor turns the wrong way (Dart: what do you see?) | `m_wrong` |
| A motor stops too early (Dart: what do you see?) | `ds1` |
| The dart restarts when a motor starts (Dart: what do you see?) | `dr1` |
| The battery is warm or hot (Dart: what do you see?) | `sb1` |
| Charger: red light or an error (Dart: what do you see?) | `sc1` |
| Battery low, or its volts are wrong (Dart: what do you see?) | `dv1` |
| The small computer gets hot (Dart: what do you see?) | `dh1` |
| Something else gets hot or smells (Dart: what do you see?) | `sh1` |
| The meter beeps where it must be silent (Dart: what do you see?) | `sz1` |
| The voltage converter does not show 5.04 volts (Dart: what do you see?) | `d51` |
| A fault word on the page (Dart: what do you see?) | `m_word` |
| NO_CURRENT (Which word stands on the page?) | `m_open2` |
| OVERCURRENT (Which word stands on the page?) | `w_over` |
| LOW_RAIL or BROWNOUT (Which word stands on the page?) | `w_low` |
| CURRENT_SENSOR (Which word stands on the page?) | `w_cs` |
| NOT_UPRIGHT (Which word stands on the page?) | `gu1` |
| DRILL_JAM (Which word stands on the page?) | `w_dj` |
| PODS_JAM (Which word stands on the page?) | `w_pj` |
| KICK_JAM or KICK_TIMEOUT (Which word stands on the page?) | `ml1` |
| WATCHDOG (Which word stands on the page?) | `w_wd` |
| SEQ_TIMEOUT (Which word stands on the page?) | `w_seq` |
| tail_up, pods_time_limit, depth_limited, drills_stalled (Which word stands on the page?) | `gb1` |
| The leg is stuck (Dart: what is stuck, loose or wobbles?) | `ml1` |
| The leg is loose and turns without the motor (Dart: what is stuck, loose or wobbles?) | `mk1` |
| A drill wobbles (Dart: what is stuck, loose or wobbles?) | `mw1` |
| A drill comes off its arm (Dart: what is stuck, loose or wobbles?) | `mo1` |
| A drill catches at the corner of the body (Dart: what is stuck, loose or wobbles?) | `mc1` |
| An arm does not swing (Dart: what is stuck, loose or wobbles?) | `ma1` |
| One arm hangs a little low (Dart: what is stuck, loose or wobbles?) | `mh1` |
| The rope does not go through, or it is caught (Dart: what is stuck, loose or wobbles?) | `mr1` |
| The soft nose comes off (Dart: what is stuck, loose or wobbles?) | `mn1` |
| Something rattles (Dart: what is stuck, loose or wobbles?) | `mt1` |
| The gear does not take the sled (Launcher: what is wrong?) | `L1` |
| The sled flew too early or by itself (Launcher: what is wrong?) | `le_s` |
| The sled stops half way (Launcher: what is wrong?) | `x_drawn` |
| The sled slips back (Launcher: what is wrong?) | `L3` |
| I sent fire and nothing flies (Launcher: what is wrong?) | `lf_s` |
| The sled runs stiffly in the rail (Launcher: what is wrong?) | `L4` |
| The red bar does not go in (Launcher: what is wrong?) | `L5` |
| The winch: the drum does not turn along (Launcher: what is wrong?) | `L6` |
| The winch: the drum does not come free (Launcher: what is wrong?) | `L7` |
| The winch slips under load (Launcher: what is wrong?) | `L8` |
| Loose loops of rope on the drum (Launcher: what is wrong?) | `L9` |
| A gear jumps a tooth, or a tooth is white (Launcher: what is wrong?) | `L10` |
| The gears run stiffly or grind (Launcher: what is wrong?) | `L11` |
| The motor runs but nothing turns (Launcher: what is wrong?) | `L12` |
| It shoots too short or too far (Launcher: what is wrong?) | `L13` |
| The launcher jumps at the shot, or rocks (Launcher: what is wrong?) | `L14` |
| Something cracked or turned white (Launcher: what is wrong?) | `L15` |
| The computer does not find the launcher, or its text window stays empty (Launcher: motor, wires, screen) | `bu1` |
| The motor hums or does not turn (Launcher: motor, wires, screen) | `B2` |
| The motor turns the wrong way (Launcher: motor, wires, screen) | `B3` |
| The motor turns one way only (Launcher: motor, wires, screen) | `B4` |
| The 20 A fuse is blown (Launcher: motor, wires, screen) | `B5` |
| The motor or the driver gets too hot (Launcher: motor, wires, screen) | `B6` |
| The motor does not stop (Launcher: motor, wires, screen) | `x_run` |
| The motor twitches when the computer starts (Launcher: motor, wires, screen) | `B8` |
| The small computer restarts when the motor starts (Launcher: motor, wires, screen) | `B9` |
| A green lever does not show on the screen (Launcher: motor, wires, screen) | `B10` |
| It refuses a command and shows a word in capitals (Launcher: motor, wires, screen) | `m_ref` |
| It stopped and shows a word in capitals (DART_STUCK, STALL ...) (Launcher: motor, wires, screen) | `m_flt` |
| NOT_SEATED or SPRINGS_NEED_DART (The launcher refuses. Which word?) | `v_seat_s` |
| NO_POWER (The launcher refuses. Which word?) | `V2` |
| CURRENT_SENSOR (The launcher refuses. Which word?) | `V3` |
| FAULTED or BUSY (The launcher refuses. Which word?) | `v_fault` |
| NOT_READY, NOT_COCKED, NOT_ARMED, TOKEN_EXPIRED (The launcher refuses. Which word?) | `v_ready_s` |
| SWITCH_DISAGREE (The launcher refuses. Which word?) | `v_sw_s` |
| BAD_JSON, BAD_ARG, UNKNOWN_CMD (The launcher refuses. Which word?) | `v_json` |
| HOLDING (The launcher refuses. Which word?) | `v_hold` |
| STALL or OVERCURRENT (The launcher stopped. Which word?) | `x_drawn` |
| SWITCH_DISAGREE (The launcher stopped. Which word?) | `v_sw_s` |
| ANGLE_SENSOR (The launcher stopped. Which word?) | `U3` |
| CURRENT_SENSOR (The launcher stopped. Which word?) | `U4` |
| BROWNOUT (The launcher stopped. Which word?) | `U5` |
| BAD_STATE: no spring felt (The launcher stopped. Which word?) | `u_ns_s` |
| BAD_STATE: line stays loose (The launcher stopped. Which word?) | `u_line_s` |
| BAD_STATE: another text (The launcher stopped. Which word?) | `x_drawn` |
| DART_STUCK (The launcher stopped. Which word?) | `u_stuck` |
| The rover computer does not start (Rover computer, link, camera) | `j1` |
| It switches off when the big motor runs (Rover computer, link, camera) | `j2` |
| It does not find the launcher (Rover computer, link, camera) | `j3` |
| It does not reach the dart (Rover computer, link, camera) | `j4` |
| The phone does not open the page (Rover computer, link, camera) | `j5` |
| Dart camera: only snow (Rover computer, link, camera) | `j6` |
| Dart camera: black or blue, no picture (Rover computer, link, camera) | `j7` |
| Rover camera: black or busy (Rover computer, link, camera) | `j8` |
| No internet any more on the rover computer (Rover computer, link, camera) | `j9` |
| It says: Permission denied, or port in use (Rover computer, link, camera) | `j10` |
| The page says: GO AND LOOK AT THE LAUNCHER (Rover computer, link, camera) | `v_sw_s` |
| The dart did not stand up (Garden: what happened?) | `gu1` |
| It stands, but the drills did not bite (Garden: what happened?) | `gb1` |
| A drill does not go into the ground (Garden: what happened?) | `gbt` |
| It says ANCHORED, but the rope comes (Garden: what happened?) | `ga1` |
| It slipped when we pulled (Garden: what happened?) | `gs_1` |
| It landed and did nothing (Garden: what happened?) | `gn1` |
| The dart does not let go (Garden: what happened?) | `g_norel` |
| The arms are not all the way down (Garden: what happened?) | `gd1` |
| The rover tips forward or its wheels lift (Garden: what happened?) | `gt_s` |
| The rope is caught on something (Garden: what happened?) | `gr_s` |
| The page of the dart is gone (Garden: what happened?) | `gw1` |
| It went in a bit: how deep is good? (The drill by hand: what happens?) | `sd_deep` |
| The drill skates away over the ground (The drill by hand: what happens?) | `sd1` |
| The drill only scratches, it does not go in (The drill by hand: what happens?) | `sd1` |
| The point of the drill broke (The drill by hand: what happens?) | `sd_br` |
| The thread of the drill is full of soil (The drill by hand: what happens?) | `sd_cl` |
| Which way do I turn the drill? (The drill by hand: what happens?) | `sd_dir` |
| The piece turns, but it does not go in (Garden pulls: what happened?) | `sp_t1` |
| The cord slips off the piece (Garden pulls: what happened?) | `sp_cord` |
| The piece comes out at once (Garden pulls: what happened?) | `sp_o1` |
| The plastic turns white, cracks or snaps (Garden pulls: what happened?) | `sp_wh` |
| The number on the scale jumps or stays (Garden pulls: what happened?) | `sp_j1` |
| I hit a stone, a root or something hard (Garden pulls: what happened?) | `sp_st` |
| Two people read two different numbers (Garden pulls: what happened?) | `sp_two` |
| It starts to rain in the middle of a round (Garden pulls: what happened?) | `sp_rain` |
| The salt cakes together (Kitchen table: what happens?) | `st_salt` |
| The small cart tips over or stands crooked (Kitchen table: what happens?) | `st_cart` |
| Kitchen, in the salt: the scoop only slides (Kitchen table: what happens?) | `st_dr` |
| The cup or the thread sticks, or runs away (Kitchen table: what happens?) | `st_th` |
| The sand is wet (Sand day: what happens?) | `ss_w1` |
| Locked wheels turn when we pull (Sand day: what happens?) | `ss_l1` |
| Our wheels turned too slowly, or stopped (Sand day: what happens?) | `ss_slow` |
| When do the locking pins come out? (Sand day: what happens?) | `ss_pin` |
| The scale is at its stop number (Sand day: what happens?) | `ss_max` |
| The cart tips forward (Sand day: what happens?) | `ss_tip` |
| The scoop does not bite, it slides on the sand (Sand day: what happens?) | `ss_sl` |
| Bambu Studio asks what to do with the file (Printing: what happens?) | `sr_open` |
| The first layer does not stick (Printing: what happens?) | `sr_lay` |
| The thin rim lifts from the plate (Printing: what happens?) | `rp_rim` |
| Loose threads in the air (Printing: what happens?) | `rp_sp` |
| The tall thin plough fell over (Printing: what happens?) | `sr_fall` |
| One stick fell over, the others print on (Printing: what happens?) | `rp_skip` |
| All pieces have a step sideways (Printing: what happens?) | `rp_step` |
| The point snapped when the rim came off (Printing: what happens?) | `rp_tip` |
| The thin rim (brim) will not come off (Printing: what happens?) | `sr_brim` |
| Time or weight is different from the sheet (Printing: what happens?) | `sr_time` |
| The camera picture is black or there is none (Webcam game: what do you see?) | `sc_no` |
| It shows the wrong camera (Webcam game: what do you see?) | `sc_wr` |
| It is too dark, or it says CANNOT TELL (Webcam game: what do you see?) | `sc_dk` |
| The game says STUCK in red (Webcam game: what do you see?) | `sc_r1` |
| The game says GIVE UP in red (Webcam game: what do you see?) | `sc_gu` |
| The game says DIGGING IN (Webcam game: what do you see?) | `sc_dig` |
| The game does not start, only lines of text (Webcam game: what do you see?) | `sc_ck` |
| Support plastic sits deep in the body (The plastic dart tonight: what is wrong?) | `ev_s1` |
| The brass insert does not fit (The plastic dart tonight: what is wrong?) | `ev_b1` |
| A cap, a tongue or another part broke (The plastic dart tonight: what is wrong?) | `ev_k` |
| Are left and right swapped? (The plastic dart tonight: what is wrong?) | `ev_l1` |
| The paperclip will not go into the drill (The plastic dart tonight: what is wrong?) | `ev_c1` |
| The leg jams or will not swing (The plastic dart tonight: what is wrong?) | `ev_g0` |
| A part stops or is too tight (The plastic dart tonight: what is wrong?) | `ev_t1` |
| A drill catches at the corner of the body (The plastic dart tonight: what is wrong?) | `ev_e1` |
| The lid will not go down (The plastic dart tonight: what is wrong?) | `ev_d0` |
| A round shaft falls out (The plastic dart tonight: what is wrong?) | `ev_r1` |
| The screw goes no deeper (The small screw: what happens?) | `fs_d1` |
| The small screw only turns on the spot (The small screw: what happens?) | `fs_sp` |
| The key does not go over the head of the screw (The small screw: what happens?) | `fs_k` |
| The key sticks and does not slide off (The small screw: what happens?) | `fs_st` |
| The line winds round the screw (The small screw: what happens?) | `fs_w` |
| The screw is very hard to turn (The small screw: what happens?) | `fs_h` |
| The screw comes out with a light pull (The small screw: what happens?) | `fs_o` |
| The small screw hit a stone (The small screw: what happens?) | `fs_r` |
| The screw bends, turns white or snaps (The small screw: what happens?) | `fs_b` |
| A drill still catches at a corner (The second evening: which answer is not good?) | `e2_co` |
| The six-sided piece falls out by itself (The second evening: which answer is not good?) | `e2_hx` |
| A cover or a tray rattles or is stiff (The second evening: which answer is not good?) | `e2_cv` |
| The arm wobbles too much on its shaft (The second evening: which answer is not good?) | `e2_ar` |
| The drill comes off when we pull it (The second evening: which answer is not good?) | `e2_dr` |
| The two drill points are not at the same height (The second evening: which answer is not good?) | `e2_pt` |
| The whole dart weighs too little (The second evening: which answer is not good?) | `e2_wt` |
| It cracks when we pull the rope (The second evening: which answer is not good?) | `e2_rp` |
| Something got warm or smelled (Electronics evening: what do you see?) | `ee_hot` |
| The computer shows no port for the small board (Electronics evening: what do you see?) | `ee_p1` |
| Is this the wrong USB cable? (Electronics evening: what do you see?) | `ee_cab` |
| Only one red lamp lights on the small board (Electronics evening: what do you see?) | `ee_red` |
| The small board says MISSING or I2C bus stuck (Electronics evening: what do you see?) | `ee_mis` |
| The meter shows 0 volts (Electronics evening: what do you see?) | `ee_v0` |
| The meter shows a minus sign (Electronics evening: what do you see?) | `ee_min` |
| It beeps where it should be silent (Electronics evening: what do you see?) | `ee_be` |
| It is silent where it should beep (Electronics evening: what do you see?) | `ee_si` |
| The battery will not charge (Electronics evening: what do you see?) | `sc1` |
| The small screw does not give 8 volts (Electronics evening: what do you see?) | `ee_8` |
| 8 volts are there, but the motor stands still (Electronics evening: what do you see?) | `ee_mot` |
| The motor turns the other way (Electronics evening: what do you see?) | `ee_rev` |
| The solder is dull, a ball, or comes off (Electronics evening: what do you see?) | `ee_sol` |
| The fuse in the battery lead is blown (Electronics evening: what do you see?) | `ee_fu` |
| The window says: no current (Electronics evening: what do you see?) | `ee_nc` |
| The window says: no turn was counted (Electronics evening: what do you see?) | `ee_nt` |
| It says too hard, but the motor is free (Electronics evening: what do you see?) | `ee_th` |
| The motor turns on after I let go (Electronics evening: what do you see?) | `ee_on` |
| The winch crank got away and spun back (Hand winch on the cart: what happens?) | `wi_go` |
| The crank or my knuckles hit the sand (Hand winch on the cart: what happens?) | `wi_deep` |
| How deep may the cart sit in the sand? (Hand winch on the cart: what happens?) | `wi_25` |
| The scale shows 5 kg (Hand winch on the cart: what happens?) | `wi_5` |
| I need a break and the line is tight (Hand winch on the cart: what happens?) | `wi_pau` |
| The pencil snapped or slipped out (Hand winch on the cart: what happens?) | `wi_pen` |
| The cart tips or a rear wheel lifts (Hand winch on the cart: what happens?) | `wi_tip` |
| The anchor stick leans or slides (Hand winch on the cart: what happens?) | `wi_anc` |
| The crank turns but the line does not come in (Hand winch on the cart: what happens?) | `wi_col` |
| The line will not pull out of the drum (Hand winch on the cart: what happens?) | `wi_free` |
| The line drags in the sand (Hand winch on the cart: what happens?) | `wi_low` |
| Line tied to the cart itself, and the cart moves (Hand winch on the cart: what happens?) | `wi_0` |
| The pen mark on the line comes off the drum (Hand winch on the cart: what happens?) | `wi_mark` |
| The crank is loose or falls off (Hand winch on the cart: what happens?) | `wi_scr` |
| Something on the winch or cart turned white or broke (Hand winch on the cart: what happens?) | `wi_wh` |
| The cart does not come out (Hand winch on the cart: what happens?) | `wi_out` |
| The crank on the little cart slipped or spins (Danger now) | `wi_s` |
| What do we do on which morning? (Sand day: what happens?) | `ss_two` |
| How does the half speed pull go? (Sand day: what happens?) | `ss_half` |
| The scoop broke (Sand day: what happens?) | `ss_brk` |
| The motor hums and the leg stands still (Dart with one motor on a cable: what do you see?) | `om_hum` |
| The meter goes over my stop number (Dart with one motor on a cable: what do you see?) | `om_hum` |
| Table test: the 82 g bag does not go up (Dart with one motor on a cable: what do you see?) | `om_bag` |
| Table test: the arm does not fit or slips (Dart with one motor on a cable: what do you see?) | `om_arm` |
| What is my stop number? (Dart with one motor on a cable: what do you see?) | `om_num` |
| The leg presses into the body (Dart with one motor on a cable: what do you see?) | `om_rev` |
| The leg stops halfway, or the dart stays on its back (Dart with one motor on a cable: what do you see?) | `om_half` |
| The cable is under the leg or round it (Dart with one motor on a cable: what do you see?) | `om_cab` |
| The motor runs but the leg does not move (Dart with one motor on a cable: what do you see?) | `om_hex` |
| The clip is on, but the motor does nothing (Dart with one motor on a cable: what do you see?) | `om_no` |
| A thin wire or the motor got hot (Dart with one motor on a cable: what do you see?) | `om_hot` |
| The leg wobbles more, or there is a white line (Dart with one motor on a cable: what do you see?) | `om_wob` |
| The dart lies on its side and does not get up (Dart with one motor on a cable: what do you see?) | `om_side` |
| The motor does not fit the motor gauge (Dart with one motor on a cable: what do you see?) | `om_fit` |
| The motor shaft was cut too short (Dart with one motor on a cable: what do you see?) | `om_cut` |
| Launcher print: when do I look, when do I stop? (What is wrong with the print?) | `pd_1` |
| A launcher print failed: what can I keep? (What is wrong with the print?) | `pd_1` |
| We hit a stone in the sand (Sand day: what happens?) | `ss_st` |
| May I put a real battery into the open box? (Small new pieces on the plastic dart: what do you see?) | `r1_cell` |
| A gap between the dummy battery and the wall (Small new pieces on the plastic dart: what do you see?) | `r1_gap` |
| The dummy battery does not spring back (Small new pieces on the plastic dart: what do you see?) | `r1_spr` |
| The soft ring covers the button (Small new pieces on the plastic dart: what do you see?) | `r1_ring` |
| The key of the ON plug is too tight (Small new pieces on the plastic dart: what do you see?) | `r1_key` |
| The ON plug goes into the wide socket (Small new pieces on the plastic dart: what do you see?) | `r1_wide` |
| The soft knob in the nose can be pushed in (Small new pieces on the plastic dart: what do you see?) | `r1_nose` |
| Do the new drills fit my plastic dart? (Small new pieces on the plastic dart: what do you see?) | `r1_mix` |
| The scale switched itself off (Garden pulls: what happened?) | `sp_off` |
| Which number does a repeated round get? (Garden pulls: what happened?) | `sp_num` |
| We have only one phone (Garden pulls: what happened?) | `sp_1ph` |
| Only one person is here (Garden pulls: what happened?) | `sp_one` |
| It is getting late (Garden pulls: what happened?) | `sp_late` |
| It says LOOK HERE at a wire (Wire check with only the USB cable: what does it say?) | `hc_look` |
| It says not yet (Wire check with only the USB cable: what does it say?) | `hc_ny` |
| It says STOP (Wire check with only the USB cable: what does it say?) | `hc_stop` |
| No port appears, or the small computer gets hot (Wire check with only the USB cable: what does it say?) | `hc_hot` |
| It beeps in the four tests before USB (Wire check with only the USB cable: what does it say?) | `hc_beep` |
| It says D10 is not empty (Wire check with only the USB cable: what does it say?) | `hc_d10` |
| The tilt sensor is silent (Wire check with only the USB cable: what does it say?) | `hc_tilt` |
| The bare board shows other wires than the sheet says (Wire check with only the USB cable: what does it say?) | `hc_bare` |
| All lines are OK: may the battery go in? (Wire check with only the USB cable: what does it say?) | `hc_ok` |
| Something on the dart moves by itself (First ten minutes with the dart's battery: what do you see?) | `fb_mv` |
| Everything stays dark with the plug in (First ten minutes with the dart's battery: what do you see?) | `fb_dk` |
| It goes dark and comes back again and again (First ten minutes with the dart's battery: what do you see?) | `fb_bl` |
| The page shows fewer volts than the meter (First ten minutes with the dart's battery: what do you see?) | `fb_rl` |
| The page says a sensor is MISSING (First ten minutes with the dart's battery: what do you see?) | `fb_ms` |
| I press the key and nothing turns (First ten minutes with the dart's battery: what do you see?) | `fb_key` |
| The page was there, now NO ANSWER (First ten minutes with the dart's battery: what do you see?) | `fb_na` |
| The page says battery low (First ten minutes with the dart's battery: what do you see?) | `fb_lo` |
| A battery cell got warm (First ten minutes with the dart's battery: what do you see?) | `fb_warm` |
| The driving rover's screen says DIGGING IN (Webcam on the driving rover: what do you see?) | `wd_dig` |
| The driving rover's screen says STUCK (Webcam on the driving rover: what do you see?) | `wd_st` |
| The driving rover's screen says CANNOT TELL (Webcam on the driving rover: what do you see?) | `wd_ct` |
| The rover dug itself in and there was no warning (Webcam on the driving rover: what do you see?) | `wd_no` |
| The speed on the screen is wrong (Webcam on the driving rover: what do you see?) | `wd_sp` |
| Where do I put the webcam on the rover? (Webcam on the driving rover: what do you see?) | `wd_mt` |
| It fails the two minute test before the drive (Webcam on the driving rover: what do you see?) | `wd_test` |
| The thin rim (brim) does not come off (What is wrong with the print?) | `sr_brim` |
| Launcher: the steel ring does not go in (What is wrong with the print?) | `pg3` |
| An arm wobbles sideways on its shaft (Dart: what is stuck, loose or wobbles?) | `e2_ar` |
| A drill comes off its arm (The plastic dart tonight: what is wrong?) | `mo1` |
| The fuse in the battery lead is blown (Dart with one motor on a cable: what do you see?) | `ee_fu` |
| The rope is caught on a root or a stone (Launcher: what is wrong?) | `gr_s` |
| Two things look alike: which is which? (The dart: what is wrong?) | `alike` |
| The print stopped half way, or in the night (What is wrong with the print?) | `rp_stop` |
| The drills screw out, not in (Dart: what is stuck, loose or wobbles?) | `m_wrong2` |
| The drill did not go in at all (The drill by hand: what happens?) | `sd_no` |
| It broke when I took the supports off (What is wrong with the print?) | `sup_br` |
| The scale is broken (Small tests: which one?) | `no_scale` |
| The adult has to go (Small tests: which one?) | `no_adult` |
| The scale shows lb, not kg (Garden pulls: what happened?) | `sp_lb` |
| The film does not show the scale (Garden pulls: what happened?) | `sp_nof` |
| Half of the piece is still in the soil (Garden pulls: what happened?) | `sp_half` |
| Somebody asks what we are doing here (Garden pulls: what happened?) | `nb` |
| The zip will not open (File or phone page: what is wrong?) | `f_zip` |
| The today page is white or empty (File or phone page: what is wrong?) | `f_white` |
| My numbers are gone (File or phone page: what is wrong?) | `f_num` |
| The ticks of the today page are gone (File or phone page: what is wrong?) | `f_tick` |
| The drill turns and turns, but gets no deeper (The drill by hand: what happens?) | `sd1` |
| I begin on 27 December (You begin later? Which line fits?) | `la_27` |
| I begin on 30 December (You begin later? Which line fits?) | `la_30` |
| I begin on 2 January (You begin later? Which line fits?) | `la_2` |
| I begin on 5 January (You begin later? Which line fits?) | `la_5` |
| I begin on 8 January (You begin later? Which line fits?) | `la_8` |
| Only two free mornings (You begin later? Which line fits?) | `la_two` |
| Only one free hour (You begin later? Which line fits?) | `la_adult` |
| No adult is free in the morning (You begin later? Which line fits?) | `la_plans` |
| No cable plans came (You begin later? Which line fits?) | `la_print` |
| I begin late, or have little time (Small tests: which one?) | `m_late` |
| We have only one hour in the garden (You begin later? Which line fits?) | `one_h` |
| The drill went in: did I push too hard? (Small tests: which one?) | `pr_a` |
| Somebody wants to hold the plastic dart (The dart: what is wrong?) | `sh_h` |
| Does the leg tip the dart over? 45 minutes, no motor (The dart: what is wrong?) | `lt_h` |
| The number fell at once (First ten seconds with power: what did you see?) | `ft_n` |
| A pop and a smell when the power came on (First ten seconds with power: what did you see?) | `ft_p` |
| One board got warm at once (First ten seconds with power: what did you see?) | `ft_w` |
| 8.0 stays, but no KEDGE after a minute (First ten seconds with power: what did you see?) | `ft_k` |
| A motor turned by itself (First ten seconds with power: what did you see?) | `fb_mv` |
| The first ten seconds with power (The dart: what is wrong?) | `ft_s` |

## Page by page

| Page | What it says | Source | Words in the source |
|---|---|---|---|
| `x_fire` | Answer: Do not touch it. Everybody out. Call 000 | docs/safety/EMERGENCY_CARD.md:20 | Everybody out and away from the smoke, close the door behind you |
|  |  | docs/safety/BATTERY_CARD.md:44 | Do not touch it. Everybody out, close the door, call 000. |
| `x_drawn` | Red page: Everybody behind the launcher. Nobody in front | docs/safety/TEST_DAY_CARD_MOTOR.md:22 | The screen can say READY although the sled only hangs on the line. |
|  |  | docs/safety/EMERGENCY_CARD.md:18 | Two people. Yellow plug out, everybody back, nobody in front. |
|  |  | docs/build/src/02_safety.md:43 | A drawn launcher cannot be let down again. |
|  |  | docs/safety/EMERGENCY_CARD.md:18 | Red bar in from the left, in the window just in front of the sled |
| `x_run` | Answer: Everybody back, behind the launcher, at once | docs/safety/EMERGENCY_CARD.md:17 | a drawn launcher after about 1 second, one with the sled at the front after about 7 seconds |
| `x_crank` | Red page: Keep holding the crank. Do not bring it up | base/stages/4_launcher/img/4_launcher.md:142 | Keep holding, do not bring it up. Push on, over the top and right round, until it shoots (the heavy crate must be on the board for that), then springs off. |
|  |  | base/stages/4_launcher/img/4_launcher.md:142 | hit the brake about three times as hard as they pull |
| `x_slip` | Red page: Stay behind. Finish this shot with slow hands | base/stages/4_launcher/img/4_launcher.md:142 | Finish that shot with slow hands, springs off, take the gears out |
| `xk1` | Answer: No spring goes on before you have looked inside | base/stages/4_launcher/img/4_launcher.md:142 | look at the teeth, the two keys and the axle's rib before you draw again |
| `x_dig` | Answer: Let go. Everybody away. Tell an adult | docs/safety/SMALL_TESTS_CARD.md:47 | let go, leave the tool where it is, everybody away, tell an adult. Gas smell, sparks or a cut cable: far away, **000**. |
| `x_caught` | Answer: Pull the yellow plug, then the battery | docs/safety/EMERGENCY_CARD.md:16 | Pull the yellow plug in the motor's battery wire, then the battery. Never turn the motor to get free. |
| `x_hurt` | Answer: Help the person first. 000 for anything bad | docs/safety/EMERGENCY_CARD.md:15 | do not rub, press or rinse it, and pull nothing out |
|  |  | docs/safety/EMERGENCY_CARD.md:15 | cool running water for 20 minutes. No ice, no cream |
|  |  | docs/safety/EMERGENCY_CARD.md:10 | Poisons Information 13 11 26 |
| `x_spring` | Red page: Everybody stays back | docs/safety/EMERGENCY_CARD.md:19 | Everybody stays back. Sled still at the rear: the other springs are loaded |
| `xs1` | Question: Is the sled at the front? | docs/safety/EMERGENCY_CARD.md:19 | Sled at the front: yellow plug out, glasses and glove on, take ALL springs off |
| `xs2` | Answer: Take all springs off. No more shots today | docs/safety/EMERGENCY_CARD.md:19 | Throw out every spring that is longer than the others. |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | if the steel ever breaks, the line catches the pieces |
| `x_rope` | Answer: Stop the motor. The rope stays tight without power | docs/safety/EMERGENCY_CARD.md:21 | Never cut it: the dart is OUT there, and the rope flies back at you. |
|  |  | docs/safety/EMERGENCY_CARD.md:21 | Loosen it by driving the rover towards the dart or press RELEASE on the dart's web page |
| `ld_line` | Question: Does the line between drum and rail give way about 1 cm? | docs/safety/EMERGENCY_CARD.md:18 | The adult, from behind, one finger on the line between drum and rail: |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | It is hard: the sled hangs on the line, not on the gear. |
| `ld_hang` | Question: Does the dart still lie in the launcher? | docs/safety/EMERGENCY_CARD.md:18 | Now line, winch, gears and motor hold the springs: if one gives way it shoots by itself, at any moment. |
|  |  | docs/safety/EMERGENCY_CARD.md:18 | It is hard like a guitar string. The sled hangs on the line. No button, no filament, no crank. |
|  |  | docs/safety/EMERGENCY_CARD.md:18 | Dart gone: do not cut, everybody out, ask for help. |
| `ld_cut` | Answer: The adult cuts the line. It shoots at that moment | docs/safety/EMERGENCY_CARD.md:18 | the adult, glasses on, behind the board, cuts the line there, between drum and rail, from behind |
|  |  | docs/safety/EMERGENCY_CARD.md:21 | Cutting is only for box 4 B, when the dart still lies IN the launcher. |
|  |  | docs/safety/TEST_DAY_CARD_HAND.md:25 | The yoke leans on the red bar? Never pull the bar out first. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:16 | 20 m long, 10 m |
| `ld_bar` | Question: Is a window free in the rail, just in front of the sled's cross piece (yoke)? | firmware/base/BENCH_TEST.md:57 | use the window just in front of the yoke, never one behind it. |
|  |  | firmware/base/BENCH_TEST.md:60 | Look from the side, 2 m away and behind the front end, or with the zoom of a phone |
| `ld_in` | Red page: Red bar in, from the left | base/stages/4_launcher/img/4_launcher.md:86 | it slides back 3 mm and its hook sits behind the far wall |
|  |  | firmware/base/BENCH_TEST.md:65 | Nobody in front, also not with the bar in: |
| `ld_nobar` | Red page: No bar. No hand goes near the rail | firmware/base/BENCH_TEST.md:60 | No window is free in front of the yoke: nobody goes near.** Do not force the bar, do not turn the crank for it. |
| `ld_mot` | Question: Does the big motor still work? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | Try to find the fault. If the motor runs again |
| `ld_motn` | Question: Does the big motor still work? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | No window is free there: no hand goes near. Everybody out, ask for help in the chat. |
| `ld_shoot` | Answer: Empty it with one shot, by motor | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | the rover computer is locked, and only its console opens it. Type two lines while the bar is still IN: i looked, the sled is on the gear, the line is soft, then i looked from 2 m, the red bar is in. Then bar out, everybody away, shoot. |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | Never pull it out: leave it, everybody back, ask for help.) Nothing flew again: no second try with clear and cock. Plug out, wait 2 minutes, then feel the line again first, as in step 2. |
|  |  | firmware/base/BENCH_TEST.md:154 | Bar out, area clear, dart or dummy in the launcher and tied to the line. `clear`, `cock`. |
|  |  | docs/build/src/02_safety.md:58 | Never shoot an empty launcher with springs on. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:21 | sometimes up to 2 minutes |
|  |  | docs/safety/TEST_DAY_CARD_HAND.md:25 | The yoke leans on the red bar? Never pull the bar out first. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:16 | 20 m long, 10 m |
|  |  | firmware/base/BENCH_TEST.md:155 | look from 2 m away that the dart is in and tied on, then `cal seated` |
| `ld_again` | Question: Plug out, 2 minutes over. Feel the rope again: does it give way about 1 cm? | base/tools/stages.py:966 | feel the line again first, as in step 2. |
|  |  | docs/safety/EMERGENCY_CARD.md:18 | The adult, from behind, one finger on the line between drum and rail: |
| `ld_bar2` | Question: Is a window free in the rail, just in front of the cross piece? | firmware/base/BENCH_TEST.md:57 | use the window just in front of the yoke, never one behind it. |
| `ld_in2` | Red page: Red bar in again, from the left | base/tools/stages.py:966 | It gives way: bar in again as in step 3, then go on with step 5. |
|  |  | base/stages/4_launcher/img/4_launcher.md:86 | it slides back 3 mm and its hook sits behind the far wall |
| `ld_hand` | Answer: Empty it with the hand crank. An adult does it | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | push the plain end in with the pliers |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | Never push on past the stop: behind it are the springs. |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | Push the crank first until it comes off, keep pushing, then the bar out. |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | Never bring the handle up again: that locks the drum |
|  |  | docs/safety/EMERGENCY_CARD.md:18 | No free window: no hand goes near, ask for help. |
|  |  | docs/safety/TEST_DAY_CARD_HAND.md:25 | Push the crank until the yoke comes off the bar, keep |
| `ask` | Answer: Our papers have no further answer | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | A photo of every place where something stopped, with a ruler beside the gap. |
| `ask_s` | Answer: Nobody touches the launcher. Ask for help | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | No window is free there: no hand goes near. Everybody out, ask for help in the chat. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:21 | Never drawn longer than 10 minutes, never in hot sun. |
| `h_volt` | Answer: How to measure volts | docs/build/ELECTRONICS_BUILD.md:174 | red probe on the positive point, black on ground. A minus sign means your probes are swapped or the polarity is wrong |
|  |  | docs/build/ELECTRONICS_BUILD.md:181 | volts chosen; one try on a loose battery |
| `h_ohm` | Answer: How to measure ohms | docs/build/ELECTRONICS_BUILD.md:172 | `OL` = open circuit (nothing connected) |
|  |  | docs/build/ELECTRONICS_BUILD.md:180 | Beep and ohms only **with the power OFF**. |
| `h_beep` | Answer: How to measure with the beep | docs/build/ELECTRONICS_BUILD.md:171 | a short chirp then silence = a capacitor charging, fine |
|  |  | docs/build/ELECTRONICS_BUILD.md:178 | Swap the probes: a real short beeps both ways. |
| `pl1` | Question: Is it the long bar with teeth (the sled)? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 8 | Sled on a flat table, on the edge it was printed on. |
| `pl2` | Question: Can you push a bank card under it anywhere? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 8 | The card does not go under. |
| `pl2e` | Answer: Print only the sled again | base/print_sets/BOOK_1_launcher_by_hand.pdf page 8 | Wash the plate, print only the sled again. |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | Open the same file, delete the other parts, print only that one. |
| `pl_ok` | Answer: This is fine. Go on | base/print_sets/BOOK_1_launcher_by_hand.pdf page 8 | The card does not go under. |
| `pl3` | Question: Is it a big flat part: a side plate or a deck tile? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 10 | bank card under every corner |
| `pl4` | Question: Is the gap under a corner 2 mm or more? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 10 | A little is fine. 2 mm: print it again. |
| `pl4e` | Answer: Print this part again | base/print_sets/BOOK_1_launcher_by_hand.pdf page 10 | 2 mm: print it again. |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | Open the same file, delete the other parts, print only that one. |
| `pl4o` | Answer: This is fine. Use it | base/print_sets/BOOK_1_launcher_by_hand.pdf page 10 | A little is fine. |
| `pl5` | Question: Was there a thin rim round the part, one layer thick? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | Some parts have a thin rim all round |
| `pl_brim` | Answer: Print it again with a rim (brim) of 8 mm | docs/build/START_HERE.md:72 | an 8 mm brim on six parts: the frame, both covers, the leg and the two drills |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | Some parts have a thin rim all round |
| `pl6` | Question: Does the part still fit where it belongs? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 4 | Push with your thumbs only. |
| `pl_ok2` | Answer: Use it for the plastic test build | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | For each row of the table: good, tight (how much you took off) or loose. |
| `pl6e` | Answer: Wash the plate, print only this part again | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | Open the same file, delete the other parts, print only that one. |
| `pf1` | Question: Are the other parts on the plate still good? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 1 | The other parts are probably still good, print only that cover again. |
| `pf2` | Answer: Print only the part that fell | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 1 | Did a tall cover fall over? The other parts are probably still good, print only that cover again. |
|  |  | docs/build/START_HERE.md:72 | an 8 mm brim on six parts |
| `pf3` | Answer: Print the plate again, with clean plate and brim | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | Some parts have a thin rim all round |
| `fit_ask` | Answer: Stop filing. Send the numbers | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Do not print the strong black parts before these answers are in. |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | with a ruler beside the gap |
| `f_cov` | Question: The cover: is it too tight? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | File both side edges of its last 4 mm, 0.1 each |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Scrape the body's lips again, not the cover |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Up to 0.4 is right |
| `f_cov_t` | Answer: Too tight: take off a little, try again | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | File both side edges of its last 4 mm, 0.1 each |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Scrape the body's lips again, not the cover |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Up to 0.4 is right |
| `f_cov_l` | Answer: Too loose | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | File both side edges of its last 4 mm, 0.1 each |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Scrape the body's lips again, not the cover |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Up to 0.4 is right |
| `f_tray` | Question: The tray: is it too tight? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | It rattles until the two soft |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 4 | The upper one jams at the very end: that is right, it is a wedge. |
| `f_tray_t` | Answer: Too tight: take off a little, try again | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | It rattles until the two soft |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 4 | The upper one jams at the very end: that is right, it is a wedge. |
| `f_tray_l` | Answer: Too loose | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | It rattles until the two soft |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 4 | The upper one jams at the very end: that is right, it is a wedge. |
| `f_hold` | Question: The holder: is it too tight? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 1 | pull out everything, 38 mm |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Look for support in the hole, then file its sides |
| `f_hold_t` | Answer: Too tight: take off a little, try again | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 1 | pull out everything, 38 mm |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Look for support in the hole, then file its sides |
| `f_hold_l` | Answer: Too loose | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 1 | pull out everything, 38 mm |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Look for support in the hole, then file its sides |
| `f_mot` | Question: The motor: is it too tight? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Metal tabs cut and folded? Then clean the pocket. |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:98 | It must hang on its shaft, and a strip of paper must slide under it. |
| `f_mot_t` | Answer: Too tight: take off a little, try again | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Metal tabs cut and folded? Then clean the pocket. |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:98 | It must hang on its shaft, and a strip of paper must slide under it. |
| `f_mot_l` | Answer: Too loose | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Metal tabs cut and folded? Then clean the pocket. |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:98 | It must hang on its shaft, and a strip of paper must slide under it. |
| `f_dm` | Question: The drill motor: is it too tight? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Scrape the flat side inside the tube |
| `f_dm_t` | Answer: Too tight: take off a little, try again | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Scrape the flat side inside the tube |
| `f_dm_l` | Answer: Too loose | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Scrape the flat side inside the tube |
| `f_arm` | Question: The arm: is it too tight? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | File the shaft along its length, the flat too |
| `f_arm_t` | Answer: Too tight: take off a little, try again | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | File the shaft along its length, the flat too |
| `f_arm_l` | Answer: Too loose | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | File the shaft along its length, the flat too |
| `f_shaft` | Question: The shaft: is it too tight? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | No drill bit: it cuts away the flat |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Write it down, this one matters |
| `f_shaft_t` | Answer: Too tight: take off a little, try again | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | No drill bit: it cuts away the flat |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Write it down, this one matters |
| `f_shaft_l` | Answer: Too loose | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | No drill bit: it cuts away the flat |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Write it down, this one matters |
| `f_hex` | Question: The six sided piece: is it too tight? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Never hammer, the leg can split |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 4 | Expect this one to be too tight. |
| `f_hex_t` | Answer: Too tight: take off a little, try again | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Never hammer, the leg can split |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 4 | Expect this one to be too tight. |
| `f_hex_l` | Answer: Too loose | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Never hammer, the leg can split |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 4 | Expect this one to be too tight. |
| `f_cap` | Question: The cap: is it too tight? | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:72 | That is 2 mm deeper than the outside of the body. |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | File its two round feet, not the pockets |
| `f_cap_t` | Answer: Too tight: take off a little, try again | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:72 | That is 2 mm deeper than the outside of the body. |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | File its two round feet, not the pockets |
| `f_cap_l` | Answer: Too loose | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:72 | That is 2 mm deeper than the outside of the body. |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | File its two round feet, not the pockets |
| `f_drill` | Question: The drill: is it too tight? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Sand the tube where the support was |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 3 | one goes 27 mm deep, up to a flat ring |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:64 | One small dimple is left, two are right. |
| `f_drill_t` | Answer: Too tight: take off a little, try again | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Sand the tube where the support was |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 3 | one goes 27 mm deep, up to a flat ring |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:64 | One small dimple is left, two are right. |
| `f_drill_l` | Answer: Too loose | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Sand the tube where the support was |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 3 | one goes 27 mm deep, up to a flat ring |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:64 | One small dimple is left, two are right. |
| `f_clip` | Question: Does the wire stop after about 10 mm? | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:172 | If it stops after 10 mm: |
| `f_clip1` | Answer: The drill is not on all the way, or the groove is full | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:172 | the drill is not pushed on all the way, or there is still support plastic in the groove |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Clean the groove, file the tip round, no jumbo clips |
| `f_clip2` | Answer: Use a normal paperclip, wire about 1 mm | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 2 | NOT jumbo clips (1.2 to 1.3): they do not fit |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:172 | After about 40 mm it stops. |
| `f_lid` | Answer: One of the round shafts stands wrong | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:202 | one of the round shafts does not have its flat side up |
|  |  | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 6 | tap key 1 or ! once more |
| `pg1` | Question: Did you cut the thin lip off the edge that lay on the plate? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | Go round them once with the knife held at a slant, until your nail feels no lip. |
| `pg1e` | Answer: Cut the lip off, nothing more | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | Scrape, file and sand nothing else. |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | Never the gear teeth. |
| `pg2` | Question: Is it tight in ONE place only? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | Red edge once more. |
| `pg2e` | Answer: Scrape that edge once more | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | Then turn the two parts in each other a few times. |
| `pg3` | Question: Is it the steel ring (one-way bearing)? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 3 | in with your thumbs, no hammer |
| `pg3e` | Answer: Slot over the nose of the key, then thumbs | base/print_sets/BOOK_1_launcher_by_hand.pdf page 4 | Scrape the seat, never the teeth. |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 8 | This is the brake that holds the springs later. |
| `pg4` | Answer: Tight everywhere? That is the printer, not you | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | That is the printer, not you. Do not file. |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | use the same two numbers for every plate |
| `ps1` | Question: Is it on a thin wall or a thin edge? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 2 | its wide ends are only 2 mm thick, snap supports off sideways |
| `ps2` | Answer: Pull sideways, in small pieces | docs/build/START_HERE.md:75 | Pull sideways, in small pieces, never lever against a thin wall. |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | scrape along them, do not lever |
|  |  | docs/next_version/faster_print/supports/TAKE_THE_SUPPORTS_OFF.pdf page 1 | It does not come off? Cut it |
| `ps3` | Question: Is it deep in a hole? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 1 | pull out everything, 38 mm |
| `ps3e` | Answer: Pick it out in pieces until you see the floor | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 2 | almost 7 mm deep |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 3 | The ring must be clean. |
| `ps4` | Question: Is it a part of the launcher? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | there are no supports |
| `ps4y` | Answer: The settings were changed. Print the ready file | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 1 | Never "Import geometry only": that throws the settings away. |
|  |  | docs/build/src/04_printing.md:13 | \| Base \| none, on no plate \| |
| `ps4n` | Answer: Print it again with less support | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 13 | "Don't support bridges" on: then the |
| `pb1` | Question: Did you dry the roll just before printing? | docs/build/src/04_printing.md:22 | on the printer's heatbed at 110 to 120 °C for 12 hours |
| `pb1e` | Answer: Dry the roll: 12 hours at 110 to 120 °C | docs/build/src/04_printing.md:22 | under its cardboard box, turned over after 6 hours |
|  |  | docs/build/src/04_printing.md:23 | Never in a kitchen oven. Wet filament prints weak. |
|  |  | docs/build/src/04_printing.md:23 | then a thin coat of glue stick |
|  |  | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 2 | Dry the roll first, keep door and lid closed. |
| `pb2` | Question: Is the nozzle a hardened steel one, and the roll outside (not in the AMS)? | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 2 | only with a hardened nozzle, it grinds soft ones away. Not through the AMS, it |
| `pb2e` | Answer: Hardened nozzle, roll outside | docs/build/src/04_printing.md:21 | Hardened steel nozzle, never a brass one (the X2D comes with a hardened one). |
|  |  | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 2 | breaks in the tube: spool outside, main nozzle |
| `pb3` | Question: Only thin threads, and the layers hold together? | docs/build/src/04_printing.md:25 | The first black print is one small piece of 44 minutes |
| `pb3y` | Answer: Cut the threads off. Use the part | docs/build/src/04_printing.md:24 | a dust mask when you sand or trim it |
| `pb3n` | Answer: Stop. Do not use it for a loaded part | docs/build/src/04_printing.md:24 | only if the label says so, else Generic PPA-CF |
|  |  | docs/build/src/04_printing.md:25 | The first black print is one small piece of 44 minutes |
| `pt1` | Question: Did it come through the AMS (the box that changes rolls)? | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 2 | not through the AMS, it is too soft: spool outside, main nozzle |
| `pt1e` | Answer: Roll outside, straight into the main nozzle | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 2 | Soft TPU: not through the AMS, it is too soft: spool outside, main nozzle. |
|  |  | docs/build/src/04_printing.md:26 | Slowly, from a spool outside, not through the AMS. |
| `pt2` | Question: Squeeze a soft part flat. Is it round again at once, without a split? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 6 | Round again at once. |
| `pt3` | Answer: The part is good. Take the threads off | base/print_sets/BOOK_1_launcher_by_hand.pdf page 6 | Pull off thin strings. |
| `pt4` | Answer: The plastic was wet or too cold | base/print_sets/BOOK_1_launcher_by_hand.pdf page 6 | dry the roll, print again |
| `pw1` | Question: Is it much lighter than the sheet says? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 4 | About 360 g. |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 14 | 255 g, 10 g more or less. |
| `pw1y` | Answer: The inside was not printed full | base/print_sets/BOOK_1_launcher_by_hand.pdf page 4 | not printed full. Stop. |
|  |  | docs/build/START_HERE.md:64 | Make nothing lighter by yourself: every part stays at 100 % |
| `pw1n` | Answer: This is fine | base/print_sets/BOOK_1_launcher_by_hand.pdf page 14 | 255 g, 10 g more or less. |
| `pi1` | Question: Put a cold insert on the ruler. Is it about 5 mm thick? | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 2 | FIRST hold one insert to a ruler. |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 3 | About 5 mm wide: melt nothing in. |
| `pi1y` | Answer: Stop. Do not melt it in | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 2 | insert melted into a 4 mm hole can split the part |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:78 | Then melt nothing in, and send the number in the chat. |
| `pi2` | Question: Does the insert turn when you turn the screw? | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:80 | a screw goes in straight by hand and the insert does not turn |
| `pi3` | Answer: Heat it once more and let it cool under metal | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:80 | soldering iron at 220 °C (280 °C for the black parts of the third build) |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:80 | hold something flat and metal on it for 10 seconds |
| `pi4` | Question: Does it stand higher than it should? | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:72 | That is 2 mm deeper than the outside of the body. |
| `pi5` | Answer: Warm it again and push it deeper | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 3 | the head of an M3 screw fits into the side pockets |
| `pi6` | Answer: Crooked: soften it and set it straight | base/stages/4_launcher/img/4_launcher.md:35 | a screw half way in, the hot iron on the brass, pull the screw with pliers |
| `pk1` | Question: Did the plastic split? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 4 | It slips, or the plastic splits: stop. |
| `pk1y` | Answer: Stop. Do not use this part | base/print_sets/BOOK_1_launcher_by_hand.pdf page 4 | It slips, or the plastic splits: stop. |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 12 | It bites, the pin does not split. |
| `pk2` | Question: Is there a brass insert in that hole? | base/stages/4_launcher/img/4_launcher.md:61 | Every part has its screw. |
| `pk3` | Answer: The thread in the plastic is worn out | base/stages/4_launcher/img/4_launcher.md:65 | Turn each screw slowly and stop when the head touches: it cuts its thread in the |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 4 | It slips, or the plastic splits: stop. |
| `pn1` | Question: Does the broken part hold the rope, a spring, the sled or an arm? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Easy to break: the lid's two thin tongues, the thin tongues at the ends of the trays |
| `pn1y` | Answer: Do not glue it. Print it again | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | If something snaps, keep the piece and photograph the broken face. |
| `pn1n` | Answer: Use it for the test build, print a new one | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | never pull a tray |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | If something snaps, keep the piece |
| `pz1` | Question: Does it say: launch_carriage has floating cantilever? | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 2 | A yellow note that is fine: "launch_carriage has floating cantilever". |
| `pz1y` | Answer: This note is fine. Print | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 2 | A yellow note that is fine: "launch_carriage has floating cantilever". |
| `pz2` | Question: Does it say that another part floats? | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 2 | Any other note about a part |
| `pz2y` | Answer: Do not print | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 2 | that floats: do not print, send a photo of the screen |
| `pz3` | Question: Does it say that the file is from a newer version? | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 2 | The program says the file is from a newer version: update Bambu Studio first. |
| `pz3y` | Answer: Update Bambu Studio first | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 2 | update Bambu Studio first |
| `pz4` | Answer: Open the file again and change nothing | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 1 | Do not press Arrange or Auto orient |
|  |  | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 1 | Time and weight must be close to the table. |
|  |  | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 2 | program shows a note that this plastic is brittle: that is normal |
| `dk1` | Question: Is anything hot, or does it smell? | firmware/dart/WIRING.md:159 | Nothing moves, nothing gets |
| `dk2` | Question: Push the loop plug in once more. A light now? | docs/build/ELECTRONICS_BUILD.md:738 | the XIAO LED lights, nothing smells |
|  |  | firmware/dart/WIRING.md:19 | Never have USB and the power loop plug in at the same time. |
| `dk2e` | Answer: The plug was not in all the way | docs/build/ELECTRONICS_BUILD.md:836 | loop plug not making contact |
|  |  | firmware/dart/WIRING.md:98 | there: it would short a cell |
| `dk3` | Question: Do the two battery cells together show 7.4 to 8.4 volts? | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 5 | plus at pin 3 of the white 3-pin socket, minus at pin 1: 7.4 to 8.4 V |
| `dk3n` | Question: Does it show 0, or a minus sign? | docs/build/ELECTRONICS_BUILD.md:837 | a cell in backwards, a contact not touching |
| `dk3a` | Answer: A cell is the wrong way round or does not touch | docs/build/ELECTRONICS_BUILD.md:837 | cells out; check the spring and plates, cell direction (base forward) |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:140 | Cell 1 (front), flat end to the spring. |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:140 | over the whole rim: the rim is minus |
| `dk4` | Question: Does the battery board give the same volts? | firmware/dart/WIRING.md:123 | loop socket pin 1 (red probe) to MP1584 IN- (black): 7.4 to 8.4 V, no minus sign |
| `dk4n` | Answer: Wake the battery board | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 11 | Wake it with a 1 k resistor: hold it for one second between pin 1 of |
|  |  | docs/build/ELECTRONICS_BUILD.md:663 | wake it: loop plug OUT, USB out |
| `dk5` | Question: Loop plug in. Does the voltage converter give 5 volts? | docs/build/ELECTRONICS_BUILD.md:747 | \| MP1584 OUT+ \| 5.00 to 5.08 V \| |
| `dk5n` | Question: Does the battery reach the converter? | docs/build/ELECTRONICS_BUILD.md:658 | \| Loop pin 2 to MP1584 IN+ \| beeps \| |
| `dk5e` | Answer: The thick red wire 8 or the loop plug | docs/build/ELECTRONICS_BUILD.md:658 | \| Loop pin 2 to MP1584 IN+ \| beeps \| |
|  |  | docs/build/ELECTRONICS_BUILD.md:548 | no beep with the shorting plug out, beep with it in |
| `dk6` | Question: Does the small computer get its volts? | docs/build/ELECTRONICS_BUILD.md:748 | \| XIAO 5V pin (after the diode) \| 4.55 to 4.85 V \| |
| `dk6n` | Answer: The small diode or its wires | docs/build/ELECTRONICS_BUILD.md:594 | red probe on MP1584 OUT+, black on XIAO 5V: 0.15 to 0.45 V |
|  |  | firmware/dart/WIRING.md:72 | stripe toward |
| `dk6y` | Answer: It has power but no program, or it is broken | firmware/dart/README.md:58 | this board is broken, use the other |
|  |  | firmware/dart/WIRING.md:18 | The first XIAO died from wiring with the battery live. |
|  |  | firmware/dart/WIRING.md:19 | Never have USB and the power loop plug in at the same time. |
| `dv_low` | Answer: Charge the cells first | docs/build/ELECTRONICS_BUILD.md:286 | each 3.0 to 4.2 V on the meter as you find it (lower: do not use it) |
|  |  | firmware/dart/WIRING.md:99 | Under 7.4 V: charge first. |
| `du1` | Question: Is the loop plug out of the dart? | firmware/dart/WIRING.md:19 | Never have USB and the power loop plug in at the same time. |
| `du1n` | Answer: Loop plug out, then USB in | docs/build/ELECTRONICS_BUILD.md:761 | unplug, wait 10 s, plug in again. The |
|  |  | firmware/dart/WIRING.md:19 | Never have USB and the power loop plug in at the same time. |
| `du2` | Question: Does this cable carry data? | docs/build/ELECTRONICS_BUILD.md:829 | charge-only cable; XIAO not in boot mode |
| `du2n` | Answer: Take another cable | docs/build/ELECTRONICS_BUILD.md:829 | data cable; hold B, tap R, release B, upload |
| `du3` | Question: Hold B, tap R, let go of B. Is there a new port now? | firmware/dart/README.md:26 | hold the tiny **B** button on the XIAO, tap **R**, let go of B, upload again, then tap R once |
|  |  | firmware/dart/README.md:23 | /dev/cu.usbmodem |
| `du3y` | Answer: Choose this port and load the program | firmware/dart/README.md:23 | Tools > Board > esp32 > **XIAO_ESP32S3** |
|  |  | firmware/dart/README.md:25 | `Done uploading` or `Hard resetting via RTS pin` |
| `du4` | Question: Does the spare small computer show up with the same cable? | firmware/dart/README.md:53 | Both small boards side by side on the table |
| `du4y` | Answer: The board in the dart does not talk | firmware/dart/README.md:57 | much lower than on the other board: a short. Look under it with a torch for solder or metal |
| `du4n` | Answer: It is the cable or the computer, not the dart | firmware/dart/README.md:60 | another cable or socket |
| `dl1` | Question: Does the message say: USB CDC On Boot? | docs/build/ELECTRONICS_BUILD.md:830 | Sketch does not compile: "Set Tools > USB CDC On Boot: Enabled" |
| `dl1y` | Answer: Switch it on | docs/build/ELECTRONICS_BUILD.md:830 | Tools > USB CDC On Boot: Enabled |
| `dl2` | Question: Does it say: Adafruit_BNO08x.h, no such file? | firmware/dart/README.md:17 | install **Adafruit BNO08x** and say yes to its extra libraries |
| `dl2y` | Answer: Install the missing library | firmware/dart/README.md:17 | install **Adafruit BNO08x** and say yes to its extra libraries |
| `dl3` | Question: Is the board set to XIAO_ESP32S3? | firmware/dart/README.md:23 | Tools > Board > esp32 > **XIAO_ESP32S3** |
| `dl3n` | Answer: Choose the right board | firmware/dart/README.md:16 | install **esp32 by Espressif Systems** (3.3.x) |
| `dl4` | Answer: Start the board in loading mode | firmware/dart/README.md:26 | hold the tiny **B** button on the XIAO, tap **R**, let go of B, upload again, then tap R once |
| `de1` | Question: Is it set to 115200, and is the right port chosen? | firmware/dart/README.md:32 | Tools > Serial Monitor, 115200 baud, "No line ending", tap R |
| `de1n` | Answer: Set both, then tap R | firmware/dart/README.md:32 | KEDGE v5.1 (v37) ready. |
|  |  | docs/build/ELECTRONICS_BUILD.md:486 | a higher number is fine |
| `de2` | Question: Tap the tiny button R. Does text appear now? | docs/build/ELECTRONICS_BUILD.md:722 | Blank monitor: right port, 115200, tap R. |
| `de2y` | Answer: It works. You only missed the first line | docs/build/ELECTRONICS_BUILD.md:831 | wrong port or baud; missed the start text |
| `dw1` | Question: Is a light on at the small computer? | docs/build/ELECTRONICS_BUILD.md:847 | check the XIAO LED, the antenna; USB serial output |
|  |  | firmware/dart/BENCH_TEST.md:118 | the page comes back within about 10 s |
| `dw2` | Question: Is the small flat antenna clicked onto the small computer? | docs/build/ELECTRONICS_BUILD.md:847 | XIAO not running, or its FPC antenna is off |
| `dw2n` | Answer: Click the antenna on | docs/build/ELECTRONICS_BUILD.md:280 | Click the FPC antenna onto the u.FL socket before any WiFi test |
| `dw3` | Question: With the USB cable: does it write KEDGE ready? | firmware/dart/README.md:32 | KEDGE v5.1 (v37) ready. |
|  |  | firmware/dart/WIRING.md:19 | Never have USB and the power loop plug in at the same time. |
| `dw3y` | Answer: The program runs. Look at the phone | docs/build/ELECTRONICS_BUILD.md:487 | your phone sees the WiFi network `KEDGE` |
| `dw3n` | Answer: The program is not on it | firmware/dart/README.md:22 | File > Open `firmware/dart/kedge_dart/kedge_dart.ino` |
| `dg1` | Question: Is the phone in the WiFi KEDGE? | firmware/dart/README.md:43 | join WiFi `KEDGE`, password `grappstar` |
| `dg1n` | Answer: Join KEDGE and stay there | firmware/dart/README.md:43 | ("no internet" is normal) |
|  |  | jetson/README.md:697 | tell it to stay connected; turn off mobile data switching |
| `dg2` | Question: Did you type the address with http, not https? | firmware/dart/README.md:43 | Open `http://192.168.4.1` |
| `dg2n` | Answer: Type exactly this | firmware/dart/README.md:43 | Open `http://192.168.4.1` |
| `dg3` | Question: Is another phone or computer open on the dart too? | firmware/dart/FAILURE_MODES.md:68 | one phone on the dart at a time |
| `dg3y` | Answer: Close the page on all other devices | firmware/dart/FAILURE_MODES.md:68 | one phone on the dart at a time |
| `dg3n` | Answer: Restart the dart | firmware/dart/BENCH_TEST.md:118 | the page comes back within about 10 s |
|  |  | firmware/dart/README.md:128 | **Power on with the leg and the pods folded** |
| `di1` | Question: Was it fine at first, and missing only after a motor ran? | firmware/dart/BENCH_TEST.md:109 | swapped: the firmware then treats the sensor as failed (`INA219 MISSING`). |
| `di1y` | Answer: Two wires are swapped at the current sensor | docs/build/ELECTRONICS_BUILD.md:834 | swap wires 9 and 10 at the INA219 |
|  |  | docs/build/ELECTRONICS_BUILD.md:562 | 9 on **VIN+**, 10 on **VIN-** |
| `di2` | Question: USB cable, type z and Enter. Is 0x40 in the answer? | firmware/dart/README.md:33 | `I2C device at 0x40` (current sensor) and `0x4a` or `0x4b` (tilt sensor) |
|  |  | docs/build/ELECTRONICS_BUILD.md:834 | \| Page: `INA219 MISSING` while `z` sees 0x40 \| VIN+ and VIN- swapped |
| `di3` | Question: Blue wire: does it beep from the small computer to the current sensor? | kedge/pack_v39/wire_cut_list.csv:30 | XIAO D4,INA219 SDA |
|  |  | docs/build/ELECTRONICS_BUILD.md:832 | beep D4 to both SDA, D5 to both SCL |
| `di3n` | Answer: Wire 29 (blue) is open or on the wrong pad | kedge/pack_v39/wire_cut_list.csv:30 | XIAO D4,INA219 SDA |
|  |  | docs/build/ELECTRONICS_BUILD.md:832 | beep D4 to both SDA, D5 to both SCL |
| `di4` | Question: Green wire: does it beep? | kedge/pack_v39/wire_cut_list.csv:32 | XIAO D5,INA219 SCL |
| `di4n` | Answer: Wire 31 (green) is open or on the wrong pad | kedge/pack_v39/wire_cut_list.csv:32 | XIAO D5,INA219 SCL |
| `di5` | Question: Red and white wire: does it beep? | kedge/pack_v39/wire_cut_list.csv:26 | XIAO 3V3,INA219 VCC |
| `di5n` | Answer: Wire 25 (red and white) is open | kedge/pack_v39/wire_cut_list.csv:26 | XIAO 3V3,INA219 VCC |
| `di6` | Question: Black wire: does it beep? | kedge/pack_v39/wire_cut_list.csv:28 | XIAO GND,INA219 GND |
| `di6n` | Answer: Wire 27 (black) is open | kedge/pack_v39/wire_cut_list.csv:28 | XIAO GND,INA219 GND |
| `di7` | Answer: All four wires are good: the sensor is broken | firmware/dart/FAILURE_MODES.md:40 | hand keys only, 2 s at most; `/auto`, `/release` refused |
|  |  | firmware/dart/WIRING.md:100 | The large resistor must read **R100** |
| `db1` | Question: USB cable, type z and Enter. Is 0x4a or 0x4b in the answer? | firmware/dart/README.md:33 | `0x4a` or `0x4b` (tilt sensor) |
| `db1y` | Answer: It is there. Start the dart again | firmware/dart/FAILURE_MODES.md:46 | asked again every 2 s |
|  |  | firmware/dart/FAILURE_MODES.md:45 | check wires 26, 28, 30, 32, power on again |
| `db2` | Question: Is 0x40 in the answer? | docs/build/ELECTRONICS_BUILD.md:833 | that board's four wires |
| `db3` | Question: Blue wire: does it beep from sensor to sensor? | kedge/pack_v39/wire_cut_list.csv:31 | INA219 SDA,BNO085 SDA |
| `db3n` | Answer: Wire 30 (blue) is open or on the wrong pad | kedge/pack_v39/wire_cut_list.csv:31 | INA219 SDA,BNO085 SDA |
| `db4` | Question: Green wire: does it beep? | kedge/pack_v39/wire_cut_list.csv:33 | INA219 SCL,BNO085 SCL |
| `db4n` | Answer: Wire 32 (green) is open or on the wrong pad | kedge/pack_v39/wire_cut_list.csv:33 | INA219 SCL,BNO085 SCL |
| `db5` | Question: Red and white wire: does it beep? | kedge/pack_v39/wire_cut_list.csv:27 | INA219 VCC,BNO085 VIN |
| `db5n` | Answer: Wire 26 (red and white) is open | kedge/pack_v39/wire_cut_list.csv:27 | INA219 VCC,BNO085 VIN |
| `db6` | Question: Black wire: does it beep? | kedge/pack_v39/wire_cut_list.csv:29 | INA219 GND,BNO085 GND |
| `db6n` | Answer: Wire 28 (black) is open | kedge/pack_v39/wire_cut_list.csv:29 | INA219 GND,BNO085 GND |
| `db7` | Answer: All four wires are good: the sensor is broken | docs/build/ELECTRONICS_BUILD.md:283 | leave INT, RST, PS0, PS1, DI empty |
|  |  | firmware/dart/FAILURE_MODES.md:45 | `/arm` refused; the rest works; no righting |
| `dx1` | Question: Dart flat on its belly. Does the page say upright, tilt under 15? | firmware/dart/BENCH_TEST.md:126 | the third status line says `upright` and `tilt` under 15 |
| `dx1y` | Answer: The sensor is right | firmware/dart/BENCH_TEST.md:127 | Lay it on its side: `side` (tilt about 90). On its back: `inverted`. |
| `dx2` | Question: Does it say inverted while the dart lies on its belly? | firmware/dart/BENCH_TEST.md:127 | If belly down reads `inverted` |
| `dx2y` | Answer: The sensor board lies upside down | firmware/dart/BENCH_TEST.md:128 | set `imuUpAxis = -3` in step 10 |
|  |  | firmware/dart/BENCH_TEST.md:130 | so a wrong axis makes it try to right a dart that already lies on its belly |
| `dx2n` | Answer: The sensor board stands on edge or is turned | firmware/dart/BENCH_TEST.md:129 | find the up axis in step 7 and set `imuUpAxis` to it |
| `n5` | Answer: That is right | firmware/dart/BENCH_TEST.md:225 | refused: no foot on this dart |
| `n0` | Question: Does the page show a fault word in the first line? | firmware/dart/kedge_dart/kedge_logic.h:973 | return "fault latched: send stop first" |
| `n0y` | Answer: Press STOP first | firmware/dart/FAILURE_MODES.md:8 | A fault stays on (phase `FAULT`, everything off, disarmed) until `/stop` |
| `n01` | Question: Is the loop plug in, and the USB cable out? | firmware/dart/README.md:37 | Nothing can move on USB alone: the motors get power only from the battery side. |
| `n01n` | Answer: USB out, loop plug in | firmware/dart/README.md:37 | Nothing can move on USB alone |
| `n02` | Question: Do the motor drivers get the battery? | docs/build/ELECTRONICS_BUILD.md:746 | \| DRV#1 VIN, DRV#2 VIN (the motor rail, after the INA219) \| 8.0 V |
| `n02n` | Answer: Wire 9, 10 or 11 is open | docs/build/ELECTRONICS_BUILD.md:603 | \| MP1584 IN+ to DRV#1 VIN \| beeps (through wire 9, the shunt and wire 10); the same for DRV#2 VIN \| |
| `n03` | Question: Are the drivers awake? | docs/build/ELECTRONICS_BUILD.md:749 | \| XIAO 3V3, DRV#1 SLP, DRV#2 SLP \| 3.25 to 3.35 V \| |
| `n03n` | Answer: Wire 23 or 24 is open | firmware/dart/BENCH_TEST.md:139 | look at wires 23 and 24, then with power on SLP must read 3.3 V |
|  |  | firmware/dart/WIRING.md:59 | EEP = SLP |
| `n04` | Answer: Look at the two black ground wires 13 and 14 | docs/build/ELECTRONICS_BUILD.md:840 | SLP at 0 V, motor rail open (wire 10), or a missing driver GND (13, 14) |
| `n_drv` | Answer: All wires are good: change the driver board | docs/build/ELECTRONICS_BUILD.md:281 | in hand (the third is a spare) |
|  |  | firmware/dart/WIRING.md:104 | It must read 10 kilohm or more, or `OL`. |
| `n_jam` | Answer: STOP at once. The motor pushes but cannot move | testkit/protocols/T3_righting.md:45 | A motor hums and nothing moves for 5 seconds: STOP. |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:263 | that breaks the gears. |
| `n1` | Question: Drill arms: does the motor hum, or does the mA number jump up while you hold the key? | firmware/dart/BENCH_TEST.md:144 | `current` while it runs free: about 20 to 30 mA |
|  |  | firmware/dart/BENCH_TEST.md:199 | expect 60 to 70 |
|  |  | firmware/dart/BENCH_TEST.md:107 | `current` reads 0 to 5 mA |
| `n1a` | Question: Is the way through the motor good? | firmware/dart/WIRING.md:120 | (the deploy motor) and BOUT1 to BOUT2 (the leg motor) read about 20 to 60 ohms |
| `n1o` | Question: Does it show 0.0? | firmware/dart/WIRING.md:121 | Never 0.0, never `OL` |
| `n1s` | Red page: A short circuit. Nothing goes on now | firmware/dart/WIRING.md:118 | A steady beep is a short: find it |
| `n1s2` | Answer: The two motor wires touch | firmware/dart/WIRING.md:121 | Never 0.0, never `OL` |
|  |  | docs/build/ELECTRONICS_BUILD.md:142 | no strand may |
| `n1x` | Answer: Wire 39 or 40 is open | kedge/pack_v39/wire_cut_list.csv:40 | DRV#1 AOUT1 |
|  |  | docs/build/ELECTRONICS_BUILD.md:156 | quick joints (under 2 s) |
| `n1b` | Question: First thin wire from the small computer: does it beep? | kedge/pack_v39/wire_cut_list.csv:34 | XIAO D0,DRV#1 AIN1 |
| `n1w1` | Answer: Wire 33 is open | kedge/pack_v39/wire_cut_list.csv:34 | XIAO D0,DRV#1 AIN1 |
| `n1c` | Question: Second thin wire: does it beep? | kedge/pack_v39/wire_cut_list.csv:35 | XIAO D1,DRV#1 AIN2 |
| `n1w2` | Answer: Wire 34 is open | kedge/pack_v39/wire_cut_list.csv:35 | XIAO D1,DRV#1 AIN2 |
| `n2` | Question: Leg: does the motor hum, or does the mA number jump up while you hold the key? | firmware/dart/BENCH_TEST.md:144 | `current` while it runs free: about 20 to 30 mA |
|  |  | firmware/dart/BENCH_TEST.md:199 | expect 60 to 70 |
|  |  | firmware/dart/BENCH_TEST.md:107 | `current` reads 0 to 5 mA |
| `n2a` | Question: Is the way through the motor good? | firmware/dart/WIRING.md:120 | (the deploy motor) and BOUT1 to BOUT2 (the leg motor) read about 20 to 60 ohms |
| `n2o` | Question: Does it show 0.0? | firmware/dart/WIRING.md:121 | Never 0.0, never `OL` |
| `n2s` | Red page: A short circuit. Nothing goes on now | firmware/dart/WIRING.md:118 | A steady beep is a short: find it |
| `n2s2` | Answer: The two motor wires touch | firmware/dart/WIRING.md:121 | Never 0.0, never `OL` |
|  |  | docs/build/ELECTRONICS_BUILD.md:142 | no strand may |
| `n2x` | Answer: Wire 41 or 42 is open | kedge/pack_v39/wire_cut_list.csv:42 | DRV#1 BOUT1 |
|  |  | docs/build/ELECTRONICS_BUILD.md:156 | quick joints (under 2 s) |
| `n2b` | Question: First thin wire from the small computer: does it beep? | kedge/pack_v39/wire_cut_list.csv:36 | XIAO D2,DRV#1 BIN1 |
| `n2w1` | Answer: Wire 35 is open | kedge/pack_v39/wire_cut_list.csv:36 | XIAO D2,DRV#1 BIN1 |
| `n2c` | Question: Second thin wire: does it beep? | kedge/pack_v39/wire_cut_list.csv:37 | XIAO D3,DRV#1 BIN2 |
| `n2w2` | Answer: Wire 36 is open | kedge/pack_v39/wire_cut_list.csv:37 | XIAO D3,DRV#1 BIN2 |
| `n3` | Question: Both drills: does the motor hum, or does the mA number jump up while you hold the key? | firmware/dart/BENCH_TEST.md:144 | `current` while it runs free: about 20 to 30 mA |
|  |  | firmware/dart/BENCH_TEST.md:199 | expect 60 to 70 |
|  |  | firmware/dart/BENCH_TEST.md:107 | `current` reads 0 to 5 mA |
| `n3a` | Question: Is the way through the motor good? | firmware/dart/WIRING.md:121 | both drill motors side by side, about 5 to 20 ohms |
| `n3o` | Question: Does it show 0.0? | firmware/dart/WIRING.md:121 | Never 0.0, never `OL` |
| `n3s` | Red page: A short circuit. Nothing goes on now | firmware/dart/WIRING.md:118 | A steady beep is a short: find it |
| `n3s2` | Answer: The two motor wires touch | firmware/dart/WIRING.md:121 | Never 0.0, never `OL` |
|  |  | docs/build/ELECTRONICS_BUILD.md:142 | no strand may |
| `n3x` | Answer: Wire 43 and 45 or 44 and 46 is open | kedge/pack_v39/wire_cut_list.csv:44 | DRV#2 AOUT1 |
|  |  | docs/build/ELECTRONICS_BUILD.md:156 | quick joints (under 2 s) |
| `n3b` | Question: First thin wire from the small computer: does it beep? | kedge/pack_v39/wire_cut_list.csv:38 | XIAO D8,DRV#2 AIN1 |
| `n3w1` | Answer: Wire 37 is open | kedge/pack_v39/wire_cut_list.csv:38 | XIAO D8,DRV#2 AIN1 |
| `n3c` | Question: Second thin wire: does it beep? | kedge/pack_v39/wire_cut_list.csv:39 | XIAO D9,DRV#2 AIN2 |
| `n3w2` | Answer: Wire 38 is open | kedge/pack_v39/wire_cut_list.csv:39 | XIAO D9,DRV#2 AIN2 |
| `n4` | Question: Does something scrape or stick out at the dead drill? | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 6 | may stick out past the auger |
| `n4y` | Answer: Something rubs in the drill | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:279 | lift the end of the paperclip out of its slot with a knife tip |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:184 | the nut slips into a six-sided hole inside the drill |
| `n4n` | Answer: Its own two wires | firmware/dart/FAILURE_MODES.md:17 | both share one wire pair and one reading |
|  |  | firmware/dart/BENCH_TEST.md:345 | A wire with a cut or a flat spot at the slot: replace it. |
| `r1` | Answer: Swap wires 39 and 40 | firmware/dart/WIRING.md:177 | swap that motor's two wires at its driver (39 / 40, or 41 / 42) |
|  |  | firmware/dart/WIRING.md:177 | Always fix a direction in the wiring, never by |
| `r2` | Answer: Swap wires 41 and 42 | firmware/dart/WIRING.md:177 | swap that motor's two wires at its driver (39 / 40, or 41 / 42) |
|  |  | firmware/dart/WIRING.md:177 | Always fix a direction in the wiring, never by |
| `r3` | Answer: First the dimples, then the thin wires 37 and 38 | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 11 | One is wrong? Count the dimples first: one = left, two = right. |
|  |  | firmware/dart/WIRING.md:172 | swap the two thin wires at DRV#2 AIN1 and AIN2 (37, 38) |
|  |  | firmware/dart/BENCH_TEST.md:197 | on BOTH drills the ridges must seem to crawl |
| `r4` | Answer: Swap only that drill's two wires | firmware/dart/WIRING.md:173 | Only one wrong: battery unplugged, swap that drill's own two wires at AOUT1 / AOUT2. |
|  |  | firmware/dart/WIRING.md:122 | DRV#2 AOUT1 holds the RIGHT drill's red and the LEFT drill's black. |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:64 | One small dimple is left, two are right. |
| `r5` | Question: Hold key 3. Do the ridges of BOTH drills crawl from the point toward the motor? | firmware/dart/BENCH_TEST.md:198 | from the sharp tip toward the motor |
| `r5y` | Answer: The drills are right | firmware/dart/WIRING.md:13 | **LEFT is your left when the NOSE POINTS AT YOU.** |
| `r5n` | Answer: Look at each drill alone | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 11 | One is wrong? Count the dimples first: one = left, two = right. |
| `ds1` | Question: Did it stop because it reached its end? | firmware/dart/README.md:109 | A motor driven into an end stop stops on stall. |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:258 | Swing both arms down until they stop (about 50 degrees) |
| `ds1y` | Answer: This is normal | firmware/dart/README.md:109 | A motor driven into an end stop stops on stall. |
| `ds2` | Question: Does the page go away or start again from the beginning? | firmware/dart/kedge_dart/kedge_logic.h:727 | ev("boot, motors off") |
| `ds3` | Question: Does it always stop after about 2 seconds? | firmware/dart/README.md:108 | a total hold cap (8 s, 2 s without the |
| `ds3y` | Answer: The current sensor is missing | firmware/dart/README.md:108 | a total hold cap (8 s, 2 s without the |
|  |  | firmware/dart/FAILURE_MODES.md:40 | hand keys only, 2 s at most |
| `ds4` | Question: Does it always stop after about 8 seconds? | firmware/dart/BENCH_TEST.md:214 | a hold is capped at 8 s |
| `ds4y` | Answer: This is normal: press again | firmware/dart/BENCH_TEST.md:214 | a hold is capped at 8 s: if it is not there yet |
| `ds5` | Question: Does the page write: WiFi client lost, or keys released? | firmware/dart/kedge_dart/kedge_logic.h:1007 | ev("WiFi client lost, motors stopped") |
| `ds5y` | Answer: The phone let go | firmware/dart/FAILURE_MODES.md:66 | no repeat for 350 ms |
|  |  | firmware/dart/FAILURE_MODES.md:68 | one phone on the dart at a time |
| `ds6` | Question: Does it write: draws no current? | firmware/dart/kedge_dart/kedge_logic.h:1254 | deploy draws no current: wire open or shorted |
| `ds7` | Question: Does it write: over current, or LOW RAIL? | firmware/dart/kedge_dart/kedge_logic.h:1131 | TRIP: over current, all stopped |
| `ds7b` | Question: Is it LOW RAIL? | firmware/dart/kedge_dart/kedge_logic.h:1132 | LOW RAIL: battery flat, all stopped |
| `ds8` | Answer: It ran against something half way | firmware/dart/BENCH_TEST.md:149 | `stalled: deploy at ... mA, stopped` |
|  |  | firmware/dart/README.md:149 | are guesses from motor data and older bench |
| `dr1` | Question: Is the battery above 7.4 volts? | firmware/dart/WIRING.md:99 | Under 7.4 V: charge first. |
| `dr2` | Question: Shake the dart gently, no motor running. Does it restart too? | firmware/dart/BENCH_TEST.md:117 | **A bump must not switch it off** |
| `dr2y` | Answer: A weak contact at the cells or the loop plug | docs/build/ELECTRONICS_BUILD.md:838 | press the cells, check the plug; check the capacitor (47, 48) |
|  |  | firmware/dart/BENCH_TEST.md:119 | write it down and do not fly it yet |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:7 | a **soft bridge** behind the rear metal plate pushes it after them |
| `dr3` | Answer: Look at the capacitor, the small round can | docs/build/ELECTRONICS_BUILD.md:838 | XIAO resets when a motor starts |
|  |  | docs/build/ELECTRONICS_BUILD.md:651 | A reversed capacitor can burst. |
|  |  | docs/build/ELECTRONICS_BUILD.md:661 | \| XIAO 5V to GND \| chirp (the capacitor), then silence \| |
| `sb1` | Red page: First look. Do not touch it yet | docs/safety/BATTERY_CARD.md:44 | Do not touch it. Everybody out, close the door, call 000. |
|  |  | docs/safety/BATTERY_CARD.md:21 | Hot, bigger or smelly: hands off, switch off at the wall |
| `sb2` | Question: Is it hot, bigger than before, or does it smell? | docs/safety/BATTERY_CARD.md:44 | Do not touch it. Everybody out, close the door, call 000. |
|  |  | docs/safety/BATTERY_CARD.md:21 | Hot, bigger or smelly: hands off, switch off at the wall |
| `sb3` | Question: Does a cell have a dent, a bulge or torn skin? | docs/safety/BATTERY_CARD.md:30 | A dent: never use that cell again. |
| `sb3y` | Answer: Do not charge it, do not use it | docs/safety/BATTERY_CARD.md:43 | Keep it outside on concrete, away from the house. |
| `sb4` | Question: Was it charging, or did the motors run? | docs/safety/BATTERY_CARD.md:21 | Touch it every 15 minutes. Warm is fine. |
| `sb4y` | Answer: Warm is normal | docs/safety/BATTERY_CARD.md:21 | Touch it every 15 minutes. Warm is fine. |
|  |  | docs/safety/BATTERY_CARD.md:8 | LiIo, BALANCE, 2S, 0.5 A (1.0 A at most) |
| `sb5` | Answer: Warm without a reason: a cell may short itself | docs/build/ELECTRONICS_BUILD.md:633 | both cells stay cold. Only warm: out with a wooden stick, onto concrete |
|  |  | docs/build/ELECTRONICS_BUILD.md:286 | Bare metal beside the button: do not use it. |
|  |  | firmware/dart/WIRING.md:98 | there: it would short a cell |
| `sc1` | Red page: Charging: make it safe first | docs/safety/BATTERY_CARD.md:44 | Do not touch it. Everybody out, close the door, call 000. |
|  |  | docs/safety/BATTERY_CARD.md:21 | Hot, bigger or smelly: hands off, switch off at the wall |
| `c1` | Question: Measure the cell alone. Is it between 3.0 and 4.2 volts? | docs/build/ELECTRONICS_BUILD.md:480 | Each 18350: 3.0 to 4.2 V on the meter. |
| `c1n` | Answer: Do not use this cell any more | docs/build/ELECTRONICS_BUILD.md:286 | (lower: do not use it) |
|  |  | docs/safety/BATTERY_CARD.md:43 | Swollen, dented, wet or run flat, but cold |
| `c1y` | Answer: The cell is good. Look at the contacts | docs/safety/BATTERY_CARD.md:10 | 8.2 to 8.4 V |
|  |  | docs/safety/BATTERY_CARD.md:8 | Loose cells: in the small round cell charger |
| `c2` | Question: Does it say: connection break? | docs/build/ELECTRONICS_BUILD.md:819 | it shows "connection break" if a lead is off |
| `c2y` | Answer: A lead is off. Do it again in this order | docs/build/ELECTRONICS_BUILD.md:819 | and **the lead into the dart LAST** |
|  |  | docs/build/ELECTRONICS_BUILD.md:820 | **the lead out of the dart FIRST** |
| `c22` | Question: Is the program LiIo, BALANCE, 2S, 0.5 A? | docs/build/ELECTRONICS_BUILD.md:816 | program **LiIo** (Li-ion), **BALANCE**, **2S**, **0.5 A** (1.0 A at most) |
| `c22n` | Answer: Stop. Set the right program | docs/build/ELECTRONICS_BUILD.md:817 | Never the LiPo 3S program. |
|  |  | docs/safety/BATTERY_CARD.md:20 | Look at the program twice: LiPo for the flat pack, LiIo for the round cells |
| `c23` | Question: Does it show about 8.2 volts and stop? | docs/build/ELECTRONICS_BUILD.md:816 | LiIo on the B6 stops at 4.1 V per |
| `c23y` | Answer: Finished. The dart is full | docs/build/ELECTRONICS_BUILD.md:817 | cell (8.2 V): a little under full, gentle on the cells |
| `c24` | Answer: Measure the cells | docs/build/ELECTRONICS_BUILD.md:630 | Pin 2 to pin 1: 3.7 to 4.2 V (cell 1). |
|  |  | docs/build/ELECTRONICS_BUILD.md:837 | \| Pack reads 0 V or one cell 0 V at the charge socket \| |
| `c3` | Question: Is the program LiPo, BALANCE, 3S, 5.2 A or less? | docs/safety/BATTERY_CARD.md:8 | LiPo, BALANCE, 3S, 5.2 A or less. White plug in as well |
| `c3n` | Answer: Stop. Set the right program | docs/safety/BATTERY_CARD.md:8 | LiPo, BALANCE, 3S, 5.2 A or less. White plug in as well |
| `c32` | Question: Is the whole pack at 9.0 volts or more? | docs/build/ELECTRONICS_BUILD.md:1302 | Under 9.0 V at rest: do not recharge it. |
| `c32n` | Answer: It was run flat. Do not charge it | docs/safety/BATTERY_CARD.md:43 | Swollen, dented, wet or run flat, but cold |
|  |  | docs/safety/BATTERY_CARD.md:43 | Do not charge it and do not use it. |
| `c32y` | Answer: The pack is good. Plug everything in again | docs/safety/BATTERY_CARD.md:10 | \| Full \| 12.6 V \| 8.2 to 8.4 V \| |
| `dv1` | Question: Is the number between 7.4 and 8.4? | firmware/dart/README.md:44 | a rail of 7.4 to 8.4 V |
| `dv2` | Question: Do page and meter agree within 0.15 volts? | firmware/dart/BENCH_TEST.md:104 | `rail` on the page: within 0.15 V |
| `dv2y` | Answer: All is good | firmware/dart/FAILURE_MODES.md:54 | under 6.8 V `low` (video off), under 6.6 V `critical` |
| `dv2n` | Answer: A bad joint at wire 8, 9 or 10 | docs/build/ELECTRONICS_BUILD.md:843 | more means a bad joint on wire 8, 9 or 10 |
| `dh1` | Question: Is it too hot to touch within ONE minute after switching on? | firmware/dart/README.md:58 | too hot to touch within one minute: this board is broken, use the other |
| `dh1s` | Red page: Unplug it now | docs/build/ELECTRONICS_BUILD.md:123 | **Something smells, smokes, clicks or gets hot:** pull the power at once |
|  |  | docs/safety/BATTERY_CARD.md:44 | Do not touch it. Everybody out, close the door, call 000. |
| `dh1y` | Answer: Unplug it. This board is broken, or something shorts it | firmware/dart/README.md:58 | too hot to touch within one minute: this board is broken, use the other |
|  |  | firmware/dart/WIRING.md:118 | VM to GND, 5V to GND, 3V3 to GND |
| `dh1n` | Answer: This is normal | firmware/dart/README.md:49 | 50 to 60 C on its silver lid in a warm room |
| `sh1` | Red page: Switch off now, in this order | docs/build/ELECTRONICS_BUILD.md:123 | **Something smells, smokes, clicks or gets hot:** pull the power at once |
|  |  | docs/safety/BATTERY_CARD.md:44 | Do not touch it. Everybody out, close the door, call 000. |
| `sh2` | Question: Was it the video sender (the board with its own small antenna)? | docs/build/ELECTRONICS_BUILD.md:845 | \| VTX very hot \| powered without its antenna, or set above 25 mW \| antenna on; set 25 mW; let it cool before testing again \| |
| `sh3` | Answer: Antenna on, power 25 mW | docs/build/ELECTRONICS_BUILD.md:754 | **Video sender to its lowest power, 25 mW, and to your channel**, with the button on it. |
|  |  | docs/build/ELECTRONICS_BUILD.md:739 | the VTX gets warm after a while, that is normal |
| `sz1` | Red page: Nothing gets power now | firmware/dart/WIRING.md:118 | A steady beep is a short: find it |
|  |  | firmware/dart/WIRING.md:113 | probes off the BMS and off the 3-pin charge socket |
| `sz2` | Question: Is it only a short chirp, then silence? | docs/build/ELECTRONICS_BUILD.md:171 | a short chirp then silence = a capacitor charging, fine |
|  |  | docs/build/ELECTRONICS_BUILD.md:178 | Swap the probes: a real short beeps both ways. |
| `sz2y` | Answer: That is not a short | docs/build/ELECTRONICS_BUILD.md:171 | a short chirp then silence = a capacitor charging, fine |
| `sz3` | Question: Does 5V beep steadily to GND on the small computer? | firmware/dart/WIRING.md:118 | VM to GND, 5V to GND, 3V3 to GND: a short chirp is a capacitor charging and is fine. |
| `sz3y` | Answer: Short on the 5 volt side | firmware/dart/WIRING.md:118 | A steady beep is a short: find it |
|  |  | kedge/pack_v39/wire_cut_list.csv:19 | MP1584 OUT+,VTX 5V in |
| `sz4` | Question: Does VIN beep steadily to GND on a motor driver? | docs/build/ELECTRONICS_BUILD.md:660 | \| DRV#1 VIN to GND, DRV#2 VIN to GND \| no steady beep \| |
| `sz4y` | Answer: Short on the motor side | docs/build/ELECTRONICS_BUILD.md:660 | \| DRV#1 VIN to GND, DRV#2 VIN to GND \| no steady beep \| |
|  |  | docs/build/ELECTRONICS_BUILD.md:281 | in hand (the third is a spare) |
| `sz5` | Question: Does SLP beep to VIN on a motor driver? | docs/build/ELECTRONICS_BUILD.md:580 | SLP does NOT beep to VIN on either board. |
| `sz5y` | Answer: Stop. This would kill the small computer | firmware/dart/FAILURE_MODES.md:34 | it destroys the XIAO |
|  |  | firmware/dart/WIRING.md:104 | It must read 10 kilohm or more, or `OL`. |
| `sz6` | Answer: Go pad by pad | docs/build/ELECTRONICS_BUILD.md:607 | none beep steadily (GND-3V3 may chirp) |
|  |  | firmware/dart/WIRING.md:115 | No beep between any AOUT pad and any BOUT pad. |
| `d51` | Question: Is the converter joined to other boards now? | firmware/dart/WIRING.md:72 | MP1584 set to **5.04 V before anything is connected to it** |
| `d51y` | Answer: Loop plug out. Measure once, then decide | firmware/dart/FAILURE_MODES.md:58 | can destroy the XIAO, camera and transmitter |
|  |  | docs/build/ELECTRONICS_BUILD.md:503 | 5.04 V (5.00 to 5.08 is fine), positive |
| `d52` | Answer: Turn the tiny brass screw slowly | docs/build/ELECTRONICS_BUILD.md:497 | many turns; anticlockwise usually lowers it |
|  |  | docs/build/ELECTRONICS_BUILD.md:503 | 5.04 V (5.00 to 5.08 is fine), positive |
| `w_over` | Red page: Loop plug out. This can be a short | firmware/dart/FAILURE_MODES.md:32 | over 2000 mA for 10 ms |
|  |  | firmware/dart/kedge_dart/kedge_logic.h:112 | all four stalled at 8.4 V is about 1700 mA |
| `w_over2` | Question: Do all three motor pairs show their right number? | firmware/dart/WIRING.md:120 | read about 20 to 60 ohms |
|  |  | firmware/dart/WIRING.md:121 | about 5 to 20 ohms |
| `w_over3` | Answer: The pair with the wrong number has the short | firmware/dart/FAILURE_MODES.md:32 | plug out, look for a short |
|  |  | firmware/dart/BENCH_TEST.md:345 | A wire with a cut or a flat spot at the slot: replace it. |
| `w_low` | Answer: The battery is empty, or a contact is weak | firmware/dart/FAILURE_MODES.md:55 | charge, check wires 8 to 11 |
|  |  | firmware/dart/kedge_dart/kedge_logic.h:136 | 2S at 2.8 V per cell under load |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:7 | a **soft bridge** behind the rear metal plate pushes it after them |
| `w_cs` | Answer: The current sensor went silent while the dart worked | firmware/dart/FAILURE_MODES.md:41 | 3 failed reads (15 ms) |
|  |  | firmware/dart/FAILURE_MODES.md:40 | check wires 25, 27, 29, 31 |
| `w_dj` | Answer: The drills are stuck in the ground | firmware/dart/FAILURE_MODES.md:23 | one more `/release`, then dig it out |
|  |  | firmware/dart/kedge_dart/kedge_logic.h:1354 | release: drills jammed (rocked 5 times) |
| `w_pj` | Question: Look from outside: are the arms folded along the body? | firmware/dart/FAILURE_MODES.md:24 | if they are in fact folded: STOP, hold `!` until they stop by themselves |
| `w_pjy` | Answer: They are up. Tell the dart | firmware/dart/FAILURE_MODES.md:24 | if they are in fact folded: STOP, hold `!` until they stop by themselves |
| `w_pjn` | Answer: The soil holds the arms | firmware/dart/FAILURE_MODES.md:24 | Pods held in the soil on the way up |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:263 | **Do not swing them by hand any more, that breaks the gears.** |
| `w_wd` | Answer: The program hung and started again | firmware/dart/FAILURE_MODES.md:64 | restarts with motors off, fault `WATCHDOG` |
|  |  | firmware/dart/FAILURE_MODES.md:64 | `/stop`, look at `reset` |
| `w_seq` | Answer: It took too long | firmware/dart/kedge_dart/kedge_logic.h:42 | sequence time limit |
|  |  | firmware/dart/BENCH_TEST.md:276 | try again on softer |
| `ml1` | Question: Is the motor inside already? | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:263 | **Do not swing them by hand any more, that breaks the gears.** |
| `ml1n` | Answer: Free it by hand | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:234 | the two ears into the gaps at the front |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:259 | until it lies almost straight out in front |
| `ml2` | Question: Is something in its way? | firmware/dart/FAILURE_MODES.md:25 | free it, then `@` until it stops |
| `ml2y` | Answer: Take it out, then fold the leg with the motor | firmware/dart/FAILURE_MODES.md:25 | free it, then `@` until it stops |
|  |  | testkit/protocols/T3_righting.md:16 | The leg swings 12 cm out over the nose. |
| `ml3` | Question: Does the battery show more than 7 volts? | firmware/dart/FAILURE_MODES.md:26 | about 8 s at 8 V, 16 s at 6.6 V, calculated |
|  |  | testkit/protocols/T3_righting.md:38 | Charge when the page shows under 7.0 V. |
| `ml4` | Answer: Look at the leg motor | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:270 | Leg, one side after the other: cap off |
|  |  | testkit/protocols/T3_righting.md:45 | A motor hums and nothing moves for 5 seconds: STOP. |
| `mk1` | Question: Loop plug out: can you move the leg easily with one finger? | testkit/protocols/T3_righting.md:28 | Loose on its motor: two new small couplers |
| `mk1y` | Answer: Two new small six sided pieces | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 11 | are meant to slip on the motor's shaft and save the motor |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:270 | Turn that screw 3 or 4 turns into the six-sided piece. |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:50 | two are spares |
| `mk1n` | Answer: That is right | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 7 | hold key @ until it lies down |
| `mw1` | Question: Is it the drill on the arm, or the arm on the body? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 4 | Each drill on its arm, left on left, right on right. |
| `mw2` | Question: Is the play more than about half a millimetre? | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Up to 0.4 is right |
|  |  | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 6 | it moves about 0.5 mm and stops |
| `mw2n` | Answer: That is right | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 4 | It must turn easily. |
| `mw2y` | Answer: Look inside: nut, insert, paperclip | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:184 | Tighten both: |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:184 | the nut slips into a six-sided hole inside the drill |
| `mw3` | Answer: The arm wobbles on the body | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:190 | the cap lies flat on the body and the arm still swings |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | Arm on the round shaft |
| `mw4` | Answer: Does the point run in a circle? Then it is bent | docs/build/ELECTRONICS_BUILD.md:294 | 2 used + 1 spare |
| `mo1` | Answer: The paperclip is not in its groove | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:168 | **The paperclip** stops the drill from coming off. |
|  |  | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 6 | it moves about 0.5 mm and stops |
| `mc1` | Question: Are the drills from the new files (round 10) on the first plastic body? | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:3 | The new drills only fit the new body. |
| `mc1y` | Answer: They do not belong together | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:3 | Do not put them on the first plastic body. |
| `mc2` | Answer: File a slope on the two rear corners of the body | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 3 | 3 mm off at the edge toward the nose, nothing any more 7 mm |
|  |  | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 3 | Do not file the two rear corners of the new frame |
| `ma1` | Question: Is the motor inside already? | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:263 | **Do not swing them by hand any more, that breaks the gears.** |
| `ma1n` | Answer: Look at the cap and the shaft | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | File its two round feet, not the pockets |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:106 | not more than 10.4 |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:258 | Swing both arms down until they stop (about 50 degrees) |
| `ma2` | Question: Does the dart lie on a table? | firmware/dart/BENCH_TEST.md:147 | Lift the dart off the table for this |
| `ma2y` | Answer: Hold the dart up by its body | firmware/dart/BENCH_TEST.md:147 | Lift the dart off the table for this |
| `ma3` | Answer: Look for what blocks it | firmware/dart/BENCH_TEST.md:344 | must bow freely and not be tight with the pod down |
| `mh1` | Question: Hold the button pods up (key !) until the arms stop. Is it fully up now? | firmware/dart/FAILURE_MODES.md:20 | hold `!` until the pods stop |
| `mh1y` | Answer: Good. It had only slipped a little | firmware/dart/FAILURE_MODES.md:20 | The count allows for it after the next release |
| `mh1n` | Answer: Print the two thick round shafts again | firmware/dart/BENCH_TEST.md:192 | print the two couplers again |
|  |  | firmware/dart/BENCH_TEST.md:188 | 8 g and 51 minutes to print again |
| `mr1` | Question: Is the dart in the ground with a tight rope? | docs/safety/EMERGENCY_CARD.md:21 | Never cut it: the dart is OUT there, and the rope flies back at you. |
| `mr2` | Answer: Thread it round the post | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:216 | Push the free end of the ring into the left hole and keep following the curve until it comes out on the right. |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:214 | You need thin rope, up to about 1.5 mm. |
| `mr3` | Answer: Is the rope frayed? Take a new piece | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 6 | saw back and forth 20 times |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:224 | On the test dart pull no more than 4 kg. |
| `mn1` | Answer: Push it on until it clicks | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:248 | Push it on until it clicks, a firm pull takes it off again. |
|  |  | kedge/pack_v39/img/KEDGE_round11_fit_test_sheet.md:62 | it clicks, holds when you pull a little |
| `mt1` | Question: Are the two soft battery clamps in? | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:140 | **Right when** nothing rattles. |
| `mt1n` | Answer: Then a rattle is normal | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:260 | The empty trays and the card rolls may rattle a little |
|  |  | docs/build/START_HERE.md:53 | the dart's rubbery nose and two battery clamps |
| `mt2` | Answer: Find it before the dart flies | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:140 | push it down between cell and wall, then outward under the lip into its seat |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:260 | Everything else sits firm. |
| `L1` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `L1_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `L1_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `L1_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `L3` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `L3_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `L3_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `L3_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `L4` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `L4_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `L4_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `L4_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `L5` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `L5_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `L5_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `L6` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `L6_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `L6_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `L6_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `L7` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `L7_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `L7_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `L7_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `L8` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `L8_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `L8_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `L8_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `L9` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `L9_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `L9_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `L9_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `L10` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `L10_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `L10_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `L10_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `L11` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `L11_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `L11_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `L11_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `L12` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `L12_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `L12_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `L12_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `L13` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `L13_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `L13_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `L14` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `L14_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `L14_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `L15` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `L15_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `L15_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `L15_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `la1` | Question: Does the sled rest against the two soft rings at the front? | base/stages/4_launcher/img/4_launcher.md:69 | The bumpers press it back by about 3 mm: that is on |
| `la1n` | Answer: Push the sled right to the front first | base/stages/4_launcher/img/4_launcher.md:83 | Hold the yoke at the front against the bumpers with one finger from behind. |
|  |  | base/stages/4_launcher/img/4_launcher.md:69 | push the two soft bumpers (13) onto the square pegs |
| `la2` | Question: Do you turn the crank COUNTER-CLOCKWISE, seen from the left? | base/stages/4_launcher/img/4_launcher.md:83 | turn the crank COUNTER-CLOCKWISE. After a moment the teeth take the sled |
| `la2n` | Answer: Turn it the other way | base/stages/4_launcher/img/4_launcher.md:83 | turn the crank COUNTER-CLOCKWISE. |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 9 | Clockwise: after a fifth to a quarter of a turn |
| `la3` | Question: Does the big blue gear under the rail turn? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 11 | Counter-clockwise: both gears turn. |
| `la3n` | Answer: A steel ring sits the wrong way round | base/stages/4_launcher/img/4_launcher.md:64 | DRIVE GEAR: the inner ring must grip when you turn it clockwise. |
|  |  | base/stages/4_launcher/img/4_launcher.md:64 | Wrong way round? |
| `la4` | Answer: The first tooth does not find its gap | base/stages/4_launcher/img/4_launcher.md:69 | so that the first tooth of the big gear always finds its gap |
|  |  | base/stages/4_launcher/img/4_launcher.md:69 | round nose first, teeth down |
| `le_s` | Red page: STOP. Nobody goes near | docs/safety/EMERGENCY_CARD.md:17 | Everybody back, behind the launcher, at once. |
|  |  | docs/build/src/02_safety.md:45 | a wrong setting or a worn part could let go early |
| `le1` | Question: Is the sled at the front now? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `le2` | Red page: Springs off now | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `le3` | Question: Did you turn it by hand, with the crank? | base/print_sets/BOOK_3_springs_and_shots.pdf page 5 | The fourth push ends close to the first line, and in the |
| `le4` | Question: Did it fly in the FIFTH push (about 24 cm back)? | base/print_sets/BOOK_3_springs_and_shots.pdf page 2 | at 241 mm the sled flies |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 5 | fifth it flies, so go slowly now |
| `le4y` | Answer: That was the normal shot | base/print_sets/BOOK_3_springs_and_shots.pdf page 5 | Front edge of the yoke just past the first line, red bar into the |
|  |  | docs/build/src/02_safety.md:45 | So clear the area before `cock`, not before `fire`. |
| `le5` | Question: Was it after you had sent the command fire? | docs/safety/TEST_DAY_CARD_MOTOR.md:21 | It flies about 10 seconds after the click |
| `le5y` | Answer: That was the normal shot, only late | firmware/base/BENCH_TEST.md:119 | After the shot wait for `RESET` before anyone goes near. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:21 | sometimes up to 2 minutes |
| `le6` | Answer: No springs until this is found | base/stages/4_launcher/img/4_launcher.md:86 | Do this ten times. |
|  |  | docs/build/src/02_safety.md:45 | a wrong setting or a worn part could let go early |
| `lf_s` | Red page: Nobody moves for 2 minutes | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 11 | no new command before you have |
| `lf1` | Question: Look from 2 m behind. Is the dart gone and the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:23 | It flew, but the screen does not say so? |
| `lf2` | Answer: It flew. The right-hand lever did not tell it | firmware/base/PROTOCOL.md:281 | Has it flown, with the carriage at the front: `cal rest`, `clear`, and repair the contact on the right-hand lever |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | Right: first the springs on that side off |
| `lb1` | Question: Turn it half way with the crank and let go. Does the sled stay? | base/stages/4_launcher/img/4_launcher.md:84 | This is the backstop. It must never slip. |
| `lbp` | Question: Pull test: does the sled stand still after 4 mm at most? | base/stages/4_launcher/img/4_launcher.md:113 | Hook a luggage scale to the yoke and pull it forward, along the rail, slowly, standing beside the rail and not in front of it: 5 kg before you use one spring, 10 kg before two, 15 kg before three. The sled may give up to 4 mm at the start, then it stands still. |
| `lbpn` | Question: Did it slide on, and not only give a little? | base/stages/4_launcher/img/4_launcher.md:113 | It slides: no springs, take the big gear out and look at the key and the rib. |
| `lbpt` | Answer: New tape on the underside of the axle's rib | base/stages/4_launcher/img/4_launcher.md:113 | It gives more than 4 mm: the tape on the UNDERSIDE of the axle's rib is missing or worn, put on new tape (step 4). |
|  |  | base/stages/4_launcher/img/4_launcher.md:66 | stick thin packing tape on the UNDERSIDE of the rib only (picture), one strip on the other, until the axle just still goes in by hand. The top side stays bare |
| `lbp1` | Answer: The brake holds. Now the 10 minute test | base/print_sets/BOOK_3_springs_and_shots.pdf page 4 | The yoke has moved less than 1 mm: good. |
|  |  | base/stages/4_launcher/img/4_launcher.md:132 | Never pull the bar out first. |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | The first spring too goes on only when the strong black parts are in |
|  |  | base/stages/4_launcher/img/4_launcher.md:121 | A third one not before 20 good shots with two, and only for a counted series of 5 to 10 shots |
|  |  | base/stages/4_launcher/img/4_launcher.md:121 | Do the 10 minute test again with every spring you add. |
| `lb2` | Question: Hold the big gear. Does it turn BOTH ways on its axle? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 8 | The gear turns one way only. |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 9 | Look at the open side with the bearing, hold the gear still, turn the inner ring. |
| `lb2y` | Answer: The steel ring does not hold | base/print_sets/BOOK_1_launcher_by_hand.pdf page 8 | This is the brake that holds the springs later. |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 8 | Scrape, look at the rib. Not solved: stop. |
| `lb2n` | Answer: The ring holds. Look at the axle | base/stages/4_launcher/img/4_launcher.md:66 | never leave these out, this axle carries the brake |
|  |  | base/stages/4_launcher/img/4_launcher.md:66 | the gear must now turn clockwise only |
| `lr1` | Question: Is it tight only in the middle, where the two rails meet? | base/stages/4_launcher/img/4_launcher.md:82 | Tight in the middle, where the two rails meet: the two rails are not quite in line. |
| `lr1y` | Answer: Set the two rails in line | base/stages/4_launcher/img/4_launcher.md:82 | sled across that joint, loosen all 8 screws of the two side plates by half a turn |
| `lr1n` | Answer: Clean the channel and the long edge of the sled | base/print_sets/BOOK_1_launcher_by_hand.pdf page 8 | until your nail feels no step |
|  |  | base/stages/4_launcher/img/4_launcher.md:69 | A thin film of vaseline on the |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 8 | The card does not go under. |
| `lq1` | Question: Do you push it in from the LEFT, just in front of the cross piece? | docs/build/ELECTRONICS_BUILD.md:1323 | With the sled at the front there is no such place |
| `lq1n` | Answer: From the left, in front of the cross piece | base/print_sets/BOOK_3_springs_and_shots.pdf page 2 | into the front window from 169 mm on |
|  |  | firmware/base/BENCH_TEST.md:57 | never one behind it. |
| `lq2` | Answer: Try it without springs | base/stages/4_launcher/img/4_launcher.md:86 | Hold it against the front edge of the window while it goes in |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 4 | Cut off strings. |
| `wa1` | Question: Turn the crank with the clock, seen from the left. Does the orange collar walk into the drum? | docs/build/src/13_troubleshooting.md:33 | the collar must walk into the drum's teeth within a fifth to a quarter of a turn of the crank |
|  |  | base/stages/3_winch_by_hand/img/3_winch_by_hand.md:48 | Turn it counter-clockwise: after a seventh of a turn |
| `wa2` | Answer: The winch is good. Look at the gears before it | firmware/base/BENCH_TEST.md:75 | the big gear turns back: its one-way bearing sits the wrong way round |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 7 | 1 screw from the side through its hub into the shaft |
| `wa3` | Question: Put one finger lightly on the collar and turn again. Does it walk in now? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 5 | Lay one finger lightly on the collar. |
| `wa3y` | Answer: The soft finger has no grip | docs/build/src/13_troubleshooting.md:33 | the rubbing finger on the collar has no grip |
|  |  | base/stages/3_winch_by_hand/img/3_winch_by_hand.md:40 | None on the soft fingers and where they rub: they need the friction. |
| `wa3n` | Answer: The coarse screw is stiff | base/print_sets/BOOK_1_launcher_by_hand.pdf page 4 | Runs with one finger, rattles a little. |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 4 | Cut off strings. |
| `wf1` | Question: Is the rope tight? | docs/safety/EMERGENCY_CARD.md:21 | The rope stays tight without power. |
| `wf1y` | Answer: Make the rope loose first | base/stages/3_winch_by_hand/img/3_winch_by_hand.md:69 | put it down so that the line is loose |
|  |  | docs/safety/EMERGENCY_CARD.md:21 | Loosen it by driving the rover towards the dart |
| `wf2` | Question: Did you turn the other way by a quarter of a turn? | base/stages/3_winch_by_hand/img/3_winch_by_hand.md:69 | crank clockwise by about a seventh of a turn, and spin the drum with a finger |
|  |  | firmware/base/BENCH_TEST.md:143 | frees it. **Once, never a second time:** |
| `wf2n` | Answer: Turn the collar out | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 9 | Turn counter-clockwise by about a fifth of a turn: the drum is free again. |
|  |  | base/stages/3_winch_by_hand/img/3_winch_by_hand.md:48 | Turn it clockwise: after about a |
| `wf3` | Answer: Vaseline on the ring at the end of the coarse screw | base/stages/3_winch_by_hand/img/3_winch_by_hand.md:40 | dry, the collar can jam against it under a hard pull and |
|  |  | base/stages/3_winch_by_hand/img/3_winch_by_hand.md:69 | more vaseline on the coarse screw and on the ring at its end |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:16 | 10 cm of line |
| `ws1` | Question: Does the rope slip on the drum, while the drum turns? | base/print_sets/BOOK_1_launcher_by_hand.pdf page 7 | One figure of eight, pull it tight, cut the end short, back into its pocket. |
| `ws1y` | Answer: The knot has pulled through, or the first turns are loose | base/print_sets/BOOK_1_launcher_by_hand.pdf page 7 | One figure of eight, pull it tight, cut the end short, back into its pocket. |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 7 | The shaft must turn freely past it |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 9 | Wind the line onto the drum this way, 9 m (not more: it would climb over the rim) |
| `ws2` | Question: Do the six teeth of collar and drum jump over each other? | base/stages/3_winch_by_hand/img/3_winch_by_hand.md:69 | No cracking, no jumping teeth, the frame does not |
| `ws2y` | Answer: Stop. No more load on this winch | base/stages/3_winch_by_hand/img/3_winch_by_hand.md:69 | No cracking, no jumping teeth |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 7 | The shaft must turn freely past it |
| `ws2n` | Answer: Look at the screws and the bits of filament | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 7 | 1 screw from the side through its hub into the shaft |
|  |  | testkit/protocols/T6_winch.md:22 | Not more than 2 kg. |
| `wl1` | Question: Pull at the free rope. Does it come off with almost no force? | base/stages/3_winch_by_hand/img/3_winch_by_hand.md:57 | The drum runs too easily: write it down |
|  |  | base/stages/3_winch_by_hand/img/3_winch_by_hand.md:56 | pull the line off, slowly |
| `wl1y` | Answer: The soft finger does not brake the drum | docs/build/src/13_troubleshooting.md:34 | the drum's rubbing finger has no grip |
|  |  | base/stages/3_winch_by_hand/img/3_winch_by_hand.md:38 | One will rub on the rim of the drum |
| `wl2` | Answer: Wind it on again, tight | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 9 | Wind the line onto the drum this way, 9 m (not more: it would climb over the rim) |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 11 | no loop of line hangs over the rim of the drum |
| `gj1` | Question: Is a tooth broken, cracked or white? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 11 | a gear jumps a tooth, or anything turns white or cracks |
| `gj1y` | Answer: Stop. Print this gear again | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 11 | Stop and send a photo when: |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | Open the same file, delete the other parts, print only that one. |
| `gj2` | Question: Push the gears apart by hand. Do two of them move away from each other? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 7 | Then the long bar (3) over the ends |
| `gj2y` | Answer: The gears must not move apart | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 7 | and 2 screws into the first and the last post |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 9 | must rattle a tiny bit too; if not, loosen, push the motor unit forward, tighten |
| `gj2n` | Answer: Something is jammed and the teeth give way | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 9 | plain PLA filament, never a screw or a nail |
| `gs1` | Question: Hold one gear. Does its neighbour rattle a tiny bit? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 7 | hold one, the other must rattle a tiny bit |
| `gs1n` | Answer: Too tight together | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 7 | loosen the 2 screws of the stand AND the 4 screws that hold the rear rail to the two side plates |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 7 | file the teeth lightly |
| `gs2` | Question: Is there vaseline on the three round posts? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 7 | dry, they eat nearly half of the motor's force |
| `gs2n` | Answer: Plenty of vaseline on posts and holes | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 7 | Plenty of vaseline on the three round posts and in the three gears |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 9 | Vaseline on the thick round stub of the motor plate. |
| `gs3` | Answer: Find the place | base/print_sets/BOOK_1_launcher_by_hand.pdf page 8 | Look for brim between the teeth. |
|  |  | base/stages/4_launcher/img/4_launcher.md:68 | If it is stiff, loosen all 8 screws and tighten them evenly. |
| `gp1` | Question: Are the two bits of filament in the small gear broken? | docs/build/src/13_troubleshooting.md:19 | the filament pins broke: they are the fuse of the machine |
| `gp2` | Answer: First find what jammed, then two new bits | docs/build/src/13_troubleshooting.md:19 | Then find the jam, push the pieces out with new plain filament, 1.75 mm. |
|  |  | firmware/base/BENCH_TEST.md:161 | **40 mm long** |
|  |  | docs/build/src/13_troubleshooting.md:19 | Never a metal pin |
| `gp1n` | Answer: Look inside the motor | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 4 | the two blocks of the disc go into its two slots |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 4 | If the second pin is loose, or if you want to be sure |
| `ld1` | Question: Is the distance outside this table? | base/print_sets/BOOK_3_springs_and_shots.pdf page 5 | 1.3 and 2.6 m |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 10 | flies 1.6 m (1.1 to 2.3) |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 10 | 3.4 m (2.6 to 4.6) with about 4 A; 4.7 m (3.7 |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 5 | measure from the front edge of the deck to where |
| `ld1n` | Answer: This is in the range | base/print_sets/BOOK_3_springs_and_shots.pdf page 6 | Passed when every shot is in the range of the table |
|  |  | branch helper/brief: NUMBERS.md:44 | Replaces every older throw, speed and energy number |
| `ld2` | Question: Too short? | docs/safety/TEST_DAY_CARD_MOTOR.md:30 | Outside the table of the building sheet: stop. |
| `ld2n` | Answer: Stop. The springs are stronger than we think | docs/safety/TEST_DAY_CARD_MOTOR.md:30 | Outside the table of the building sheet: stop. |
|  |  | base/spec/DECISIONS.md:136 | 137 mm longer means the list is right, 101 mm means the old numbers were |
| `ld3` | Answer: Something brakes the sled or the rope | base/stages/4_launcher/img/4_launcher.md:82 | it must slide down to the rear by its own weight |
|  |  | docs/build/src/02_safety.md:55 | longer than the others is thrown away |
|  |  | base/stages/3_winch_by_hand/img/3_winch_by_hand.md:56 | pull the line off, slowly |
| `lj1` | Question: Does it jump up at the back by more than 2 cm at the shot? | base/print_sets/BOOK_3_springs_and_shots.pdf page 1 | weight the rear end jumps up by 2 cm with one spring and by 7 cm with three |
| `lj1y` | Answer: Screw it down or put weight on the deck | base/print_sets/BOOK_3_springs_and_shots.pdf page 1 | least 2 kg for one spring, 4 kg for two, 6 kg for three |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 1 | Nothing may touch the yoke or the springs when the sled goes |
| `lj1n` | Answer: Take the play out of the feet | base/stages/4_launcher/img/4_launcher.md:71 | the rear end must not lift at all |
|  |  | base/stages/4_launcher/img/4_launcher.md:71 | stick a layer of packing tape on top of each foot's |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 11 | rear end hops about 2 cm just after the dart has gone |
| `lc1` | Question: Are the cracked parts plain plastic (PLA), and were springs on? | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | The sled, the yoke, the gear axle and the launch sleeve in plain PLA |
| `lc1y` | Answer: No springs on plain parts | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | are only for the tests without springs |
|  |  | base/stages/4_launcher/img/4_launcher.md:103 | Do tests 1 and 2 of the winch and test 1 of the launcher once more. |
| `lc1n` | Answer: Stop and send a photo | base/print_sets/BOOK_3_springs_and_shots.pdf page 5 | White lines, cracks or a gap that was not there before: stop and send a |
|  |  | docs/build/src/02_safety.md:58 | Never shoot an empty launcher with springs on. |
| `B2` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `B2_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `B2_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `B2_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `B3` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `B3_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `B3_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `B3_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `B4` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `B4_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `B4_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `B4_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `B5` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `B5_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `B5_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `B5_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `B6` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `B6_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `B6_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `B6_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `B8` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `B8_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `B8_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `B8_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `B9` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `B9_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `B9_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `B9_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `B10` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `B10_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `B10_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `B10_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `bu1` | Question: Is the cable in the socket marked USB? | firmware/base/README.md:21 | into the socket marked **USB**, not the one marked UART |
| `bu1n` | Answer: Move it to USB | firmware/base/README.md:21 | into the socket marked **USB**, not the one marked UART |
| `bu2` | Question: Does this cable carry data? | docs/build/src/13_troubleshooting.md:11 | charge-only USB cable; cable in the socket marked UART |
| `bu2n` | Answer: Take a data cable | docs/build/src/13_troubleshooting.md:11 | data cable in the socket marked USB |
| `bu3` | Question: Hold BOOT, tap RST, let go of BOOT. Is there a new port now? | firmware/base/README.md:25 | hold the BOOT button, tap RST, |
| `bu3n` | Answer: Try another cable and another computer | docs/build/ELECTRONICS_BUILD.md:1113 | socket marked USB, data cable, settings in 5.7 |
| `bu4` | Question: Load the program. Does it write lines all the time now? | firmware/base/README.md:23 | **ESP32S3 Dev Module** |
|  |  | firmware/base/README.md:33 | running by ten times a second |
| `bu4y` | Answer: It works | firmware/base/README.md:33 | the base takes that for a drawn launcher, on purpose |
|  |  | firmware/base/README.md:34 | `BAD_JSON`: a typing mistake, use straight quotes |
| `bu4n` | Answer: Set the one switch and load again | firmware/base/README.md:33 | "USB CDC On Boot" was not Enabled |
| `bm1` | Question: Does it hum, but not turn? | firmware/base/BENCH_TEST.md:12 | The motor does not stop for a finger. |
| `bm1y` | Answer: Something holds the motor. Battery out | firmware/base/BENCH_TEST.md:158 | the two bits of filament out of the small gear, or |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 5 | The motor stops against the scale; more than two seconds makes it hot. |
| `bm2` | Question: Does the screen say NO_POWER, or vbat about 0? | docs/build/src/13_troubleshooting.md:12 | Everything refused with `NO_POWER` |
| `bv1` | Question: Do the two big screws B+ and B- show the battery? | docs/build/src/13_troubleshooting.md:12 | meter at B+ and B-, then `vbat` in telemetry |
| `bv1n` | Answer: The battery does not reach the driver | docs/build/src/13_troubleshooting.md:12 | battery out, fuse blown, or the divider at pin 2 |
| `bv2` | Question: Is the large resistor good? | firmware/base/WIRING.md:22 | 100 k from 3S + (at the BTS7960 B+ screw) to GPIO2 |
| `bv2n` | Answer: The 100 k resistor at the screw, or its wire | firmware/base/WIRING.md:113 | solder the 100 k right at the BTS7960 B+ screw |
| `bv3` | Answer: The small resistor of pin 2 | firmware/base/WIRING.md:131 | Ohms: GPIO2 to GND about 22 k |
|  |  | firmware/base/WIRING.md:22 | 22 k from GPIO2 to GND |
| `bm3` | Question: Does it say CURRENT_SENSOR, or: motor on but no current? | firmware/base/PROTOCOL.md:265 | "motor on but no current: check its wires" |
| `bc1` | Question: Does it say it while the motor stands still? | firmware/base/PROTOCOL.md:64 | the motor stands still but the reading says it draws more than 0.5 A |
| `bc2` | Question: Pin 1 of the small computer: is the resistor there? | firmware/base/WIRING.md:21 | plus 680 R and a 1 uF capacitor from GPIO1 to GND |
| `bc2n` | Answer: The 680 ohm resistor or the wire at pin 1 is loose | docs/build/src/13_troubleshooting.md:13 | the wire or the resistors at pin 1 |
|  |  | firmware/base/BENCH_TEST.md:27 | the two resistors at pin 1 are missing or loose |
| `bc3` | Answer: Teach it the zero | firmware/base/CALIBRATION.md:16 | `amps` reads 0. `OUT_OF_RANGE` means more than |
|  |  | firmware/base/PROTOCOL.md:64 | `cal current` was never done |
| `bm4` | Question: Is the motor itself good? | firmware/base/WIRING.md:121 | a few ohms or less between its two wires |
| `bm4n` | Answer: A motor wire is open | firmware/base/WIRING.md:121 | from each wire to the motor's bare metal `OL` |
|  |  | firmware/base/WIRING.md:58 | Never connect the motor's green wire |
| `bm5` | Question: Are the four plug wires at the driver firm? | firmware/base/WIRING.md:112 | R_EN GPIO6, L_EN GPIO7, VCC 3V3, GND to ESP32 GND |
| `bm5n` | Answer: Push them on, then tape | firmware/base/WIRING.md:112 | RPWM GPIO4, LPWM GPIO5, R_EN GPIO6, L_EN GPIO7, VCC 3V3, GND to ESP32 GND |
|  |  | docs/build/ELECTRONICS_BUILD.md:1036 | they shake loose on a rover |
| `bm6` | Answer: Does the driver give volts to the motor? | firmware/base/BENCH_TEST.md:31 | meter between M+ and M- during a jog |
| `bw1` | Answer: Swap the two motor wires | firmware/base/BENCH_TEST.md:31 | battery out, swap the two motor wires at M+ and M- |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 10 | FORWARD: the top of the main gear |
| `bo1` | Answer: One order wire is loose | docs/build/src/13_troubleshooting.md:16 | RPWM or LPWM loose |
|  |  | firmware/base/WIRING.md:112 | RPWM GPIO4, LPWM GPIO5 |
| `bf1` | Red page: Battery out. A blown fuse means a fault | docs/safety/BATTERY_CARD.md:28 | A blown fuse means there is a fault: find it, never put in a bigger one. |
|  |  | firmware/base/BENCH_TEST.md:164 | never fit a bigger fuse |
| `bf2` | Question: Does B+ beep steadily to B- on the driver? | firmware/base/WIRING.md:127 | **B+ to B- must NOT beep.** |
| `bf2y` | Answer: Short at the driver | firmware/base/WIRING.md:120 | The BTS7960 has no protection against a reversed battery. |
|  |  | firmware/base/WIRING.md:132 | no bare strand touching its neighbour |
| `bf3` | Question: Does M+ or M- beep to B+ or B-, both ways round? | docs/build/ELECTRONICS_BUILD.md:1056 | M+ to B+ and M+ to B-: no steady beep both ways round |
| `bf3y` | Answer: Take the motor wires off and measure again | docs/safety/EMERGENCY_CARD.md:17 | Do not use it again before the motor driver is changed or checked. |
|  |  | firmware/base/WIRING.md:121 | from each wire to the motor's bare metal `OL` |
| `bf4` | Answer: No short: the motor was blocked | docs/build/src/13_troubleshooting.md:18 | stall into a hard stop, or a short in the motor wires |
|  |  | docs/build/ELECTRONICS_BUILD.md:932 | 10 A blew when the motor started; keep 20 A |
| `bq1` | Question: Is it the motor (the thick can), not the driver board? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 11 | motor gets too hot to touch |
| `bq1y` | Answer: Stop and let it cool. Then find the brake | firmware/base/CALIBRATION.md:47 | 1.5 to 2.5 is fine. Over 3: something rubs. |
|  |  | firmware/base/BENCH_TEST.md:130 | if the motor gets too hot to touch |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 11 | current goes over 7 A |
| `bq2` | Answer: The driver board gets hot | firmware/base/WIRING.md:132 | Every motor and power screw terminal tight, no bare strand touching its neighbour. |
|  |  | firmware/base/WIRING.md:138 | If anything is hot, smells or the motor moves on its own: unplug the battery at once. |
| `bk1` | Question: Are the two 10 k resistors under the driver there? | firmware/base/WIRING.md:131 | R_EN to GND and L_EN to GND about 10 k. |
| `bk1n` | Answer: Solder them in. No spring before that | docs/build/ELECTRONICS_BUILD.md:1014 | a 10 k from R_EN to GND and a 10 k from L_EN |
|  |  | docs/build/ELECTRONICS_BUILD.md:1121 | \| Motor twitches while the ESP32 restarts or is flashed \| 10 k pull-downs missing \| B3 \| |
| `bk2` | Answer: Then stop. The driver may be broken | firmware/base/BENCH_TEST.md:37 | the motor stops at once, stays off |
|  |  | docs/safety/EMERGENCY_CARD.md:17 | Do not use it again before the motor driver is changed or checked. |
| `br1` | Question: Does GND of the small computer beep to GND of the driver? | docs/build/src/13_troubleshooting.md:14 | the GND wire between ESP32 and BTS7960; short USB cable |
| `br1n` | Answer: The black ground wire is loose | docs/build/ELECTRONICS_BUILD.md:1124 | B- screw or the GND wire L1-6 loose |
|  |  | docs/build/ELECTRONICS_BUILD.md:1124 | never run with B- off |
| `br2` | Answer: USB cable and battery | docs/build/src/13_troubleshooting.md:14 | short USB cable; look for `BROWNOUT` |
|  |  | docs/safety/BATTERY_CARD.md:11 | \| Charge again at \| 10.8 V (3.6 V a cell, resting) \| 7.2 V \| |
| `bh_h` | Question: Press the lever. Does it beep, and stop when you let go? | docs/build/ELECTRONICS_BUILD.md:1069 | each lever pressed: its GPIO beeps to GND; let go: it does not |
| `bh_hy` | Answer: The lever is good | firmware/base/WIRING.md:96 | \| `SW_HOME`, right lever on the rail \| 21 \| `H` \| |
|  |  | firmware/base/WIRING.md:97 | \| `SW_SEATED`, left lever on the rail \| 41 \| `S` \| |
|  |  | firmware/base/WIRING.md:98 | \| `SW_INDEX`, lever on the gear stand \| 40 \| `I` \| |
| `bh_h2` | Question: Does it beep ALL the time? | docs/build/ELECTRONICS_BUILD.md:1123 | \| A contact always reads closed \| its two screws touch, or a wire is pinched \| |
| `bh_ha` | Answer: The two screw heads touch | docs/build/ELECTRONICS_BUILD.md:1123 | the screw heads must stand a little less than 1 mm apart; bend the lever |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 11 | stuck closed, the base believes a dart is there and shoots empty |
| `bh_hn` | Answer: The two screw heads never touch, or a wire is off | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 7 | The wire must be caught under the head. |
|  |  | firmware/base/BENCH_TEST.md:71 | bend or clean the contact; the screws must part again by themselves |
| `bh_s` | Question: Press the lever. Does it beep, and stop when you let go? | docs/build/ELECTRONICS_BUILD.md:1069 | each lever pressed: its GPIO beeps to GND; let go: it does not |
| `bh_sy` | Answer: The lever is good | firmware/base/WIRING.md:96 | \| `SW_HOME`, right lever on the rail \| 21 \| `H` \| |
|  |  | firmware/base/WIRING.md:97 | \| `SW_SEATED`, left lever on the rail \| 41 \| `S` \| |
|  |  | firmware/base/WIRING.md:98 | \| `SW_INDEX`, lever on the gear stand \| 40 \| `I` \| |
| `bh_s2` | Question: Does it beep ALL the time? | docs/build/ELECTRONICS_BUILD.md:1123 | \| A contact always reads closed \| its two screws touch, or a wire is pinched \| |
| `bh_sa` | Answer: The two screw heads touch | docs/build/ELECTRONICS_BUILD.md:1123 | the screw heads must stand a little less than 1 mm apart; bend the lever |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 11 | stuck closed, the base believes a dart is there and shoots empty |
| `bh_sn` | Answer: The two screw heads never touch, or a wire is off | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 7 | The wire must be caught under the head. |
|  |  | firmware/base/BENCH_TEST.md:71 | bend or clean the contact; the screws must part again by themselves |
| `bh_i` | Question: Press the lever. Does it beep, and stop when you let go? | docs/build/ELECTRONICS_BUILD.md:1069 | each lever pressed: its GPIO beeps to GND; let go: it does not |
| `bh_iy` | Answer: The lever is good | firmware/base/WIRING.md:96 | \| `SW_HOME`, right lever on the rail \| 21 \| `H` \| |
|  |  | firmware/base/WIRING.md:97 | \| `SW_SEATED`, left lever on the rail \| 41 \| `S` \| |
|  |  | firmware/base/WIRING.md:98 | \| `SW_INDEX`, lever on the gear stand \| 40 \| `I` \| |
| `bh_i2` | Question: Does it beep ALL the time? | docs/build/ELECTRONICS_BUILD.md:1123 | \| A contact always reads closed \| its two screws touch, or a wire is pinched \| |
| `bh_ia` | Answer: The two screw heads touch | docs/build/ELECTRONICS_BUILD.md:1123 | the screw heads must stand a little less than 1 mm apart; bend the lever |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 11 | stuck closed, the base believes a dart is there and shoots empty |
| `bh_in` | Answer: The two screw heads never touch, or a wire is off | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 7 | The wire must be caught under the head. |
|  |  | firmware/base/BENCH_TEST.md:71 | bend or clean the contact; the screws must part again by themselves |
| `V2` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `V2_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `V2_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `V2_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `V3` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `V3_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `V3_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `V3_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `U3` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `U3_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `U3_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `U3_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `U4` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `U4_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `U4_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `U4_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `U5` | Question: Are any springs on the launcher now? | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
| `U5_s` | Red page: First make it safe | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:9 | Nothing happens? Nobody moves for 2 minutes. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:24 | stay behind for 10 more seconds |
| `U5_f` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `U5_o` | Red page: Springs off, before any hand goes in | firmware/base/BENCH_TEST.md:158 | carriage at the front, battery out, springs off |
|  |  | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 12 | 1 screw from above at each end, pull both pins out to the side |
|  |  | base/print_sets/BOOK_3_springs_and_shots.pdf page 3 | Springs go on and come off only with the sled at the FRONT. |
| `v_seat_s` | Red page: Nobody goes near. Look first | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
| `v_seat_sf` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `v_ready_s` | Red page: Nobody goes near. Look first | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
| `v_ready_sf` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `v_sw_s` | Red page: Nobody goes near. Look first | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
| `v_sw_sf` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `u_ns_s` | Red page: Nobody goes near. Look first | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
| `u_ns_sf` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `u_line_s` | Red page: Nobody goes near. Look first | base/print_sets/HOW_TO_BUILD_2_motor_side.pdf page 6 | From the moment the draw begins the |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
| `u_line_sf` | Question: Is the sled at the front? | docs/safety/TEST_DAY_CARD_MOTOR.md:29 | Not at the front: it is still loaded. |
| `v_seat` | Question: Does the dart lie right home in the launcher? | docs/build/src/13_troubleshooting.md:27 | push the dart right home, look for `S` in `sw` |
| `v_seatn` | Answer: Push the dart home | docs/build/src/13_troubleshooting.md:27 | Only with rubber bands instead of springs may the launcher stay empty |
|  |  | docs/build/src/13_troubleshooting.md:28 | An empty shot would break the bumpers at the front |
| `v_seat2` | Answer: The left lever does not feel the dart | docs/build/src/13_troubleshooting.md:27 | the dart does not press the left lever |
| `v_fault` | Answer: Read first, then clear | firmware/base/PROTOCOL.md:60 | \| `FAULTED` \| a fault is latched: look, then `clear` \| |
|  |  | firmware/base/PROTOCOL.md:61 | \| `BUSY` \| another action runs \| |
| `v_ready` | Answer: The right order | firmware/base/PROTOCOL.md:77 | answers `token` (six digits) and `valid_ms` (3000) |
|  |  | firmware/base/PROTOCOL.md:78 | A wrong token uses the arm up |
|  |  | firmware/base/BENCH_TEST.md:89 | type it all but |
| `v_sw` | Answer: The right lever and the count do not agree | firmware/base/CALIBRATION.md:106 | **Never guess here:** done on a drawn launcher, the next `cock` can fire it. |
|  |  | docs/build/src/13_troubleshooting.md:26 | Really at the front: `cal rest`, `clear`. |
| `v_json` | Answer: A typing mistake | firmware/base/README.md:34 | `BAD_JSON`: a typing mistake, use straight quotes |
|  |  | firmware/base/PROTOCOL.md:59 | \| `BAD_ARG` \| an argument is missing or out of range \| |
|  |  | firmware/base/PROTOCOL.md:83 | `ms` (default 300, at most 1500) |
| `v_hold` | Answer: The winch holds a tight rope | firmware/base/PROTOCOL.md:65 | \| `HOLDING` \| a tow holds the line |
|  |  | docs/safety/EMERGENCY_CARD.md:21 | Loosen it by driving the rover towards the dart |
| `u_ang` | Question: Is the motor bare on the table, without the gears? | docs/build/ELECTRONICS_BUILD.md:1120 | \| `FAULT` `ANGLE_SENSOR` with the bare motor \| right: no bump has pressed the contact on GPIO40 for 100 degrees \| |
| `u_angy` | Answer: This is right | docs/build/ELECTRONICS_BUILD.md:1120 | touch the GPIO40 wire to GND, `clear` |
| `u_brown` | Answer: The battery is too weak | firmware/base/PROTOCOL.md:268 | \| `BROWNOUT` \| "battery sagged under load" |
|  |  | docs/safety/BATTERY_CARD.md:12 | \| Never below \| 9.9 V while working \| 6.0 V \| |
| `u_ns` | Answer: It did not feel a spring | docs/build/src/13_troubleshooting.md:21 | `springs` not set for what is fitted (rubber bands 0, one spring 1), a broken pin |
|  |  | docs/build/src/13_troubleshooting.md:21 | `clear` and `cock` again, up to three times |
| `u_line` | Answer: The rope hangs somewhere, or something rubs | docs/build/src/13_troubleshooting.md:22 | or a loop caught somewhere |
|  |  | docs/build/src/13_troubleshooting.md:22 | Free? CALIBRATION.md section 3b, `clear`, `cock` |
| `u_stuck` | Question: Is the dart still in the ground? | firmware/base/PROTOCOL.md:270 | "final approach: tension over 20 N" |
| `u_stuckn` | Answer: The dart hangs on something on its way home | firmware/base/PROTOCOL.md:270 | "final approach: no SW_SEATED in N s" |
|  |  | docs/build/src/02_safety.md:65 | then pull its loop plug before you touch it |
| `g_look` | Red page: Dart home, lever does not tell it | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
| `j1` | Question: Does the round plug show the battery's volts? | docs/build/ELECTRONICS_BUILD.md:1200 | meter red probe in the centre hole, black on the sleeve |
| `j1n` | Answer: The 10 A fuse, or the plug wired wrong | docs/build/ELECTRONICS_BUILD.md:1280 | barrel polarity or size, 10 A fuse, input range |
|  |  | docs/build/ELECTRONICS_BUILD.md:1197 | red to the centre wire, black to the |
| `j1y` | Answer: Power is there. Look at the computer | docs/build/ELECTRONICS_BUILD.md:1226 | the Jetson boots (green LED) |
|  |  | docs/build/ELECTRONICS_BUILD.md:1321 | still to be read off the labels (MEASURE_LIST D1, D2) |
| `j2` | Answer: The battery sags | docs/build/src/13_troubleshooting.md:41 | Battery low, or voltage dip |
|  |  | docs/build/ELECTRONICS_BUILD.md:1281 | charge (3.6 V per cell at rest is the latest); tight barrel |
|  |  | docs/build/ELECTRONICS_BUILD.md:1134 | The Jetson branch is separate from the wiper |
| `j3` | Question: Type: ls /dev/ttyACM*  Does a name come? | jetson/README.md:201 | expect /dev/ttyACM0 |
| `j3n` | Answer: Cable or socket | jetson/README.md:678 | Use the DevKitC port marked USB and a data cable |
|  |  | jetson/README.md:200 | expect a line with 303a:1001 (Espressif) |
| `j3y` | Answer: Teach it which board is the launcher | jetson/README.md:210 | It prints `ESP32-S3 board on /dev/ttyACM0, serial ...` |
|  |  | jetson/README.md:222 | `/dev/grappstar-base -> ttyACM0` means it worked |
|  |  | jetson/README.md:690 | Stop the service (`sudo systemctl stop grappstar`) |
| `j4` | Question: Does your phone see the WiFi KEDGE beside the dart? | jetson/README.md:695 | Jetson not on KEDGE, dart off, or out of range |
| `j4y` | Answer: Bring the rover computer into KEDGE | jetson/README.md:365 | bash setup/field.sh field |
|  |  | jetson/README.md:695 | `nmcli connection up kedge`, power the dart, move closer |
| `j5` | Question: Is the phone in the same WiFi as the rover computer? | jetson/README.md:696 | phone on a different network, wrong address, or serve not running |
| `j5n` | Answer: Join KEDGE with the phone | jetson/README.md:697 | tell it to stay connected; turn off mobile data switching |
| `j5y` | Answer: Address and program | jetson/README.md:696 | Find the address with `hostname -I` |
|  |  | jetson/README.md:384 | Open `http://192.168.4.x:8080` |
|  |  | jetson/README.md:701 | \| Port 8080 already in use \| |
| `j6` | Question: Is the small antenna on the video sender in the dart? | jetson/README.md:693 | RC832 channel does not match the VTX, antenna missing, dart off or too far |
| `j6n` | Answer: Antennas on first | jetson/README.md:246 | a VTX powered without an antenna can burn out |
| `j6y` | Answer: Go through the channels | jetson/README.md:279 | press the button to step through channels until |
|  |  | jetson/README.md:282 | some snow and dropouts are normal |
| `j7` | Question: Does the video sender get 5 volts? | docs/build/ELECTRONICS_BUILD.md:844 | meter VTX 5 V; re-check 20 to 22; step the RC832 channels |
| `j7n` | Answer: Wire 18 or 19 is open | kedge/pack_v39/wire_cut_list.csv:19 | MP1584 OUT+,VTX 5V in |
|  |  | kedge/pack_v39/wire_cut_list.csv:20 | MP1584 OUT-,VTX GND |
| `j7b` | Answer: The three wires of the camera | kedge/pack_v39/wire_cut_list.csv:23 | Camera video (yellow),VTX video in |
|  |  | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 2 | Only the camera's three wires (20 to 22) may stay |
| `j7c` | Question: Does the receiver on the rover have a light on? | jetson/README.md:694 | check the yellow video cable and RC832 power |
| `j7cn` | Answer: The receiver has no power | docs/build/ELECTRONICS_BUILD.md:1204 | 1 A inline fuse right at the tap |
|  |  | docs/build/ELECTRONICS_BUILD.md:1205 | RC832 label first. |
| `j7d` | Answer: Cable, then program | jetson/README.md:248 | Connect the RC832 video out (yellow) to the dongle's |
|  |  | jetson/README.md:278 | If the picture is black or you see JPEG errors with one, try the other. |
| `j8` | Question: Does it say busy? | jetson/README.md:692 | \| Camera "busy" or will not open \| |
| `j8y` | Answer: Another program has the camera | jetson/README.md:692 | `sudo fuser /dev/video*` shows who holds it |
| `j8n` | Answer: Say which picture format it should take | jetson/README.md:274 | python3 -m grappstar serve --fourcc YUYV |
|  |  | jetson/README.md:62 | python3 -m grappstar cameras |
| `j9` | Answer: It sits in the dart's WiFi. That has no internet | jetson/README.md:366 | back to the home WiFi (remembers which one |
|  |  | jetson/README.md:327 | `nmcli connection up ` |
| `j10` | Question: Is it: Permission denied? | jetson/README.md:688 | \| `Permission denied` on the serial port or camera \| |
| `j10y` | Answer: Join the right groups | jetson/README.md:688 | `bash setup/install.sh --no-apt`, then log out and in (or reboot) |
| `j10n` | Answer: It is running already | jetson/README.md:701 | Or use `--port 8081` |
| `gu1` | Question: Was the rope loose? | kedge/sim_righting/ground_check/REPORT.md:58 | **The line must be loose.** Pull of 1 newton: 20 of 20. With 2 or 3 newtons: 0 of 40 |
| `gu1n` | Answer: Give it loose rope and try again | kedge/sim_righting/ground_check/REPORT.md:58 | **The line must be loose.** |
|  |  | kedge/DART_PULLTEST.md:25 | pull gently toward you the whole time the drills run |
| `gu2` | Question: Is the ground smooth, and level or sloping only up to 15 degrees? | kedge/sim_righting/ground_check/REPORT.md:7 | whichever way the nose points: 1409 of 1410 simulated landings. Program 4.7 often failed from 7 degrees on. |
|  |  | kedge/sim_righting/ground_check/REPORT.md:19 | \| 20 degrees \| 161 of 350 (46 %) \| 207 of 240 (86 %, 81 to 90) \| |
| `gu2n` | Answer: Take level ground, and look at the program | kedge/sim_righting/ground_check/REPORT.md:67 | Slopes of 20 degrees across, and everything steeper: it slides or rolls away. |
|  |  | kedge/sim_righting/ground_check/REPORT.md:7 | with dart program 4.8 it stands up and drills in on smooth ground |
| `gu3` | Question: Are there bumps of 2 cm or more, a furrow, or a wall at its tail? | kedge/sim_righting/ground_check/REPORT.md:35 | \| bumps 20 mm (dug bed) \| 34 of 60 \| 45 of 60 (75 %, 63 to 84) \| |
|  |  | kedge/sim_righting/ground_check/REPORT.md:40 | \| wall touching or close behind the tail \| 8 of 40 \| 8 of 40 \| |
| `gu3y` | Answer: Smooth the ground and try again | kedge/sim_righting/ground_check/REPORT.md:35 | \| bumps 20 mm (dug bed) \| 34 of 60 \| 45 of 60 (75 %, 63 to 84) \| |
|  |  | kedge/sim_righting/ground_check/REPORT.md:38 | \| furrows 40 to 100 mm deep \| 28 of 90 \| 42 of 90 (47 %, 37 to 57) \| |
|  |  | kedge/sim_righting/ground_check/REPORT.md:50 | \| rough ground \| 2 of 580 \| **56 of 580** \| |
| `gu4` | Question: Does the leg swing over the nose when it lies on its back? | firmware/dart/BENCH_TEST.md:287 | the leg pushes the dart end over end over its nose |
| `gu4n` | Answer: The leg does not work, or the sensor is wrong | firmware/dart/BENCH_TEST.md:129 | This matters: `/auto` rights the dart first whenever the |
|  |  | testkit/protocols/T3_righting.md:38 | Charge when the page shows under 7.0 V. |
| `gu5` | Answer: The leg works but it is too weak or it slips | kedge/sim_righting/ground_check/REPORT.md:59 | Motor 30 % weaker: 30 of 30 on level ground |
|  |  | kedge/sim_righting/ground_check/REPORT.md:59 | 35 % weaker: 0 of 30. |
|  |  | firmware/dart/FAILURE_MODES.md:31 | tilt 20 deg or more after 6 moves |
| `gb1` | Question: Is the tail up in the air? | firmware/dart/BENCH_TEST.md:276 | (warning `tail_up`): the screws did not go in |
|  |  | firmware/dart/BENCH_TEST.md:270 | **The tail lifts off the ground, up to about 26 deg.** |
| `gb2` | Question: Do both drills turn the right way? | firmware/dart/BENCH_TEST.md:197 | on BOTH drills the ridges must seem to crawl |
| `gb3` | Question: Can you push a pencil into the ground with one finger, deeper than 5 cm? | branch helper/brief: NUMBERS.md:11 | the drills stop part way or do not bite |
|  |  | testkit/protocols/T1_drill_bite.md:32 | never in dry hard ground |
| `gb3n` | Answer: The ground is too hard for this dart | branch helper/brief: NUMBERS.md:11 | \| Hard dry ground, gravel \| no value \| \| the drills stop part way or do not bite \| |
|  |  | firmware/dart/BENCH_TEST.md:276 | Release and try again on softer |
| `gb4` | Answer: Pull gently while the drills turn | kedge/DART_PULLTEST.md:26 | 200 to 300 g on the luggage scale |
|  |  | docs/next_version/drill_bite/MORE_PUSH.md:5 | More than about 1 N of rope helps only after the points are 1 cm in; before that the dart slides. |
|  |  | firmware/dart/BENCH_TEST.md:275 | drags the dart out of its holes instead |
|  |  | testkit/protocols/T1_drill_bite.md:47 | 5 misses in a row at 300 g in a dug bed: keep the film. |
| `gbt0` | Answer: One drill, your fingers, a kitchen scale | docs/next_version/drill_bite/BITE_TEST.md:11 | **two = turn right, one = turn left**, seen from the thick end |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:39 | Never push harder than 1 kg. |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:5 | No cable plans yet: at 5 cm stop, that is enough and a yes. |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:15 | turn slowly, always with the same push, **up to 40 turns** |
| `gbt1` | Answer: Yes: the drill pulls itself in | docs/report/after_the_drill_test/PLAN_YES.md:5 | **This is your plan if** at **150 g on ordinary ground** at least 2 of 3 tries were a yes |
| `gbt2` | Answer: Half: the thread works, the push is missing | docs/report/after_the_drill_test/PLAN_HALF.md:18 | The thread works, the push is missing. At the start the dart gives each drill about 25 g today, about 50 g at best, with its leg out in front (calculated). |
|  |  | docs/report/after_the_drill_test/PLAN_HALF.md:33 | **four drill ends:** `DRILL_ENDS_1_with_knob_PLA.3mf` |
| `gbt3` | Answer: No: do not believe it yet | docs/report/after_the_drill_test/PLAN_NO.md:11 | right way round (two dents: right, one dent: left)? Point not broken? Then the other drill, in a second place. |
|  |  | docs/report/after_the_drill_test/PLAN_NO.md:7 | **So the dart as it is cannot anchor here.** |
| `gb5` | Question: Did a drill hit a stone, a root or an old hole? | firmware/dart/kedge_dart/kedge_logic.h:1265 | auto: drills stalled (stone?), pods carry on |
| `gb5y` | Answer: Take a fresh spot | testkit/protocols/T1_drill_bite.md:38 | Stones, roots: write them down, count the try. |
|  |  | testkit/protocols/T1_drill_bite.md:37 | The same hole again. |
| `gb6` | Answer: Measure how deep they are | testkit/protocols/T1_drill_bite.md:27 | both drills 40 mm deep, tail flat, both arms down on their stops |
|  |  | firmware/dart/FAILURE_MODES.md:22 | `depth_limited` (so they can still come out) |
| `ga1` | Question: Does the page show a warning, or is the tail up in the air? | docs/test_runs/HARD_GROUND.md:136 | It never ends in a fault and never says "not anchored". |
|  |  | docs/test_runs/HARD_GROUND.md:137 | It usually adds the warning `tail_up`. |
| `ga2` | Question: Are both drills at least 40 mm in the ground? | docs/test_runs/HARD_GROUND.md:188 | If the tips skate sideways, the tail is not lifted. Then nothing warns. |
|  |  | testkit/protocols/T1_drill_bite.md:27 | both drills 40 mm deep, tail flat, both arms down on their stops |
| `ga1y` | Answer: It is not in the ground. Do not pull again | docs/test_runs/HARD_GROUND.md:208 | In three others (3 to 4 N) Retry simply dragged the dart home. |
|  |  | docs/test_runs/HARD_GROUND.md:147 | In all four cases where the arms stopped early, the student chose "Pull gently". |
|  |  | docs/test_runs/HARD_GROUND.md:148 | The real pull in the model was 0.0 N. |
| `gs_1` | Question: Were both arms all the way down, before you pulled? | kedge/DART_PULLTEST.md:83 | are they all the way down, resting on their printed stops? |
| `gs2_` | Question: Did it hold about this much before it slipped? | kedge/DART_PULLTEST.md:43 | \| Freshly dug garden bed \| 10 to 28 N \| 1.0 to 2.9 kg \| |
|  |  | kedge/DART_PULLTEST.md:44 | \| Settled, moist garden soil \| 20 to 60 N \| 2 to 6 kg \| |
|  |  | kedge/DART_PULLTEST.md:45 | \| Dry sand \| 3 to 14 N \| 0.3 to 1.4 kg \| |
|  |  | kedge/DART_PULLTEST.md:46 | \| Damp sand \| 8 to 25 N \| 0.8 to 2.5 kg \| |
| `gs2y` | Answer: This is what we expect. It is a good result | testkit/protocols/T2_pull_out.md:54 | 4 kg on PLA, 4 kg on the strong dart. Never more. |
|  |  | kedge/DART_PULLTEST.md:109 | set the reel's tension limit to about 80 percent of it |
| `gs3_` | Answer: Much less than that | kedge/DART_PULLTEST.md:112 | check how deep the drills went (about 50 mm is all the way, 46 mm for the plastic dart) |
|  |  | testkit/protocols/T2_pull_out.md:28 | Pull slowly, half a kilo more each second |
|  |  | kedge/DART_PULLTEST.md:86 | before the drills hold, a sideways pull of 0.3 kg can roll the dart |
| `gd1` | Question: Does the page say that the arms are on their stops? | firmware/dart/API.md:78 | are the drill arms down on their printed stops? |
| `gd1y` | Answer: The arms are down | firmware/dart/API.md:78 | are the drill arms down on their printed stops? |
|  |  | kedge/DART_PULLTEST.md:87 | **Nobody stands in line with the dart:** |
| `gd1n` | Answer: Do not pull harder than half a kilo | testkit/protocols/T2_pull_out.md:17 | Else the pull lands on the small gear of the arm motor. |
|  |  | kedge/DART_PULLTEST.md:84 | do not pull harder than 0.5 kg |
| `gn1` | Question: Does the page say LANDED? | firmware/dart/FAILURE_MODES.md:81 | `LANDED` (`still`), does **not** start by itself |
| `gn1y` | Answer: Start it yourself | firmware/dart/FAILURE_MODES.md:81 | look at the video, `/auto` |
|  |  | firmware/dart/FAILURE_MODES.md:54 | critical: `/auto` refused |
| `gn2` | Question: Does it still say ARMED? | firmware/dart/FAILURE_MODES.md:80 | stays `ARMED` |
| `gn2y` | Answer: It did not feel the throw | firmware/dart/FAILURE_MODES.md:80 | Launch not seen (very soft push) |
|  |  | firmware/dart/FAILURE_MODES.md:73 | disarms and starts |
| `gn3` | Answer: It restarted at the landing | firmware/dart/FAILURE_MODES.md:56 | Short power cut (plug or cell contact bounces at the impact) |
|  |  | docs/safety/BATTERY_CARD.md:30 | After a hard landing look at the round cells. |
| `gw1` | Question: Are you closer than 5 m to the dart? | jetson/README.md:695 | power the dart, move closer |
| `gw1n` | Answer: Walk closer, from the side | firmware/dart/FAILURE_MODES.md:67 | **carries on to the end by itself**, with all its limits |
| `gw1y` | Answer: Wait 10 seconds, then look again | firmware/dart/BENCH_TEST.md:118 | the page comes back within about 10 s |
|  |  | docs/build/ELECTRONICS_BUILD.md:127 | and only then pick the dart up. An armed dart |
| `g_norel` | Red page: Rope loose first. Nobody in line with it | docs/safety/EMERGENCY_CARD.md:21 | Stop the motor. The rope stays tight without power. Nobody in line with the rope. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:32 | Stand 3 m to the side, glasses on, nobody below the rover. |
| `gl1` | Question: Press RELEASE. Do you hear the drills turn? | firmware/dart/BENCH_TEST.md:282 | the drills unscrew for about 6 s, the pods go up |
|  |  | jetson/README.md:605 | in firm ground up to 3 minutes |
| `gl2` | Answer: Wait for the word released | firmware/dart/FAILURE_MODES.md:23 | rocks them in and out up to 5 times |
|  |  | firmware/dart/FAILURE_MODES.md:23 | one more `/release`, then dig it out |
| `gl3` | Question: Is the page still there? | firmware/dart/FAILURE_MODES.md:54 | `/release` always works |
| `g_dig` | Answer: Dig it out | firmware/dart/FAILURE_MODES.md:23 | one more `/release`, then dig it out |
|  |  | docs/build/src/02_safety.md:74 | Hold the dart by the body, never near an arm or the leg. |
| `gt_s` | Red page: STOP. Hold the rover | docs/rover/MOUNTING_SHEET.pdf page 2 | Rear wheels lift (with sticks: more than 5 cm): STOP, hold the rover, roll it forward by hand. |
|  |  | jetson/README.md:649 | The line stays tight then |
| `gt1` | Question: Did you do the tipping test? | docs/rover/MOUNTING_SHEET.pdf page 2 | Pull slowly until the rear wheels just lift. Read the scale. |
| `gt1n` | Answer: Do it before the winch pulls again | docs/rover/MOUNTING_SHEET.pdf page 2 | times and take the lowest |
|  |  | docs/rover/MOUNTING_SHEET.pdf page 2 | The program doesn't notice tipping. |
|  |  | jetson/README.md:646 | scale in kg: times 10 |
| `gt2` | Answer: Make it harder to tip | docs/rover/MOUNTING_SHEET.pdf page 2 | Let them reach 20 cm ahead of the front wheels |
|  |  | branch helper/brief: NUMBERS.md:25 | launcher midway between the axles or up to 3 cm behind |
|  |  | jetson/README.md:604 | not faster than the line |
| `gr_s` | Red page: STOP. Nobody in line with the rope | docs/safety/EMERGENCY_CARD.md:21 | Never cut it: the dart is OUT there, and the rope flies back at you. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:32 | Stand 3 m to the side, glasses on, nobody below the rover. |
| `gr1` | Question: Is it caught at the rover: wheel, corner, or beside the launcher's nose? | docs/rover/MOUNTING_SHEET.pdf page 2 | Rope runs straight ahead, at most 30 degrees to the side. |
| `gr1y` | Answer: Free it, then turn the rover | docs/rover/MOUNTING_SHEET.pdf page 2 | Rope isn't under a wheel. All wires go out to the back or right. |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:28 | Now look from 3 m behind: is the sled at the FRONT? |
| `gr2` | Answer: Free it by hand | testkit/protocols/T2_pull_out.md:55 | a frayed rope: photo, repair, start the count again |
|  |  | docs/safety/TEST_DAY_CARD_MOTOR.md:16 | The rope lies straight, nobody stands on it or in a loop. |
| `sd_s` | Red page: Before the drill goes into the ground | docs/safety/SMALL_TESTS_CARD.md:5 | An adult knows what lies under the ground, or you do not dig there. |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:5 | No cable plans yet: at 5 cm stop, that is enough and a yes. |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:39 | glasses on, garden glove on the other hand, the point is sharp, keep the other hand out of its way. 6 to 10 in the morning or after 4, hat, water. Never push harder than 1 kg. |
| `sp_s` | Red page: Cord slack first. Then ask | docs/safety/SMALL_TESTS_CARD.md:39 | Bring your face near only when the cord is slack. |
|  |  | docs/safety/SMALL_TESTS_CARD.md:6 | Glasses on. Nobody in line with a tight cord. |
|  |  | docs/safety/SMALL_TESTS_CARD.md:13 | **No nylon, no elastic:** |
|  |  | docs/safety/SMALL_TESTS_CARD.md:37 | Hang a small towel over the middle of the cord |
| `ss_s` | Red page: Cord slack first. Then ask | docs/next_version/test_days/SAND_DAY_PLAN.md:52 | **Glasses on, both. Nobody in line with the cord, others 3 m away. Never wrap it round a hand. |
|  |  | docs/safety/SMALL_TESTS_CARD.md:15 | before 10 or after 4 |
|  |  | docs/safety/SMALL_TESTS_CARD.md:48 | **Confused, or cannot go on: 000** |
|  |  | docs/build/thin/THIN_FOLDER.pdf page 11 | No pipe, no cable where we dig: the plans (byda.com.au) say so. |
| `sd_deep` | Answer: Past 2 cm and still going is a yes | docs/next_version/drill_bite/BITE_TEST.md:19 | **YES** = past **2 cm** and still going. Go on to 40 turns all the same. |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:19 | **NO** = still under **1 cm** after 40 turns. |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:19 | Anything between: only write the mm. |
| `sd_dir` | Answer: Look for the small dents on the thick end | docs/next_version/drill_bite/BITE_TEST.md:11 | **two = turn right, one = turn left**, seen from the thick end. No dents to find? Look at the thread, as in the picture. |
|  |  | docs/next_version/drill_bite/plate/DRILL_ENDS_TEST.pdf page 1 | All drills here turn right, like a clock. |
| `sd1` | Question: Do you turn it the right way? | docs/next_version/drill_bite/BITE_TEST.md:11 | **two = turn right, one = turn left**, seen from the thick end |
| `sd2` | Question: Is the point whole and sharp? | docs/report/after_the_drill_test/PLAN_NO.md:11 | Point not broken? Then the other drill, in a second place. |
| `sd3` | Question: Do you push along the drill, always with the same push? | docs/next_version/drill_bite/BITE_TEST.md:15 | Push along the drill and turn slowly, always with the same push |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:13 | Then **300 g**, then **1 kg**. |
| `sd3n` | Answer: Learn the push first | docs/next_version/drill_bite/BITE_TEST.md:13 | Press the point on it, upright, until it shows **150 g**. Then **300 g**, then **1 kg**. |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:15 | New spot for every try, 10 cm from the last one. |
| `sd4` | Question: Is it still under 1 cm deep after 40 turns? | docs/next_version/drill_bite/BITE_TEST.md:19 | **NO** = still under **1 cm** after 40 turns. |
| `sd4y` | Answer: This is a NO. A NO is a result | docs/next_version/drill_bite/BITE_TEST.md:15 | Write how deep the point is after **10, 20 and 40 turns** |
|  |  | testkit/tools/enter_words.js:305 | In mm along the drill. Not in at all is 0. |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:3 | Two teams of sums disagree about the first 2 cm. You decide it. |
|  |  | docs/next_version/dry_ground/DRY_GROUND.md:23 | Water one spot (one can, two evenings before) and try again. |
| `sd4n` | Answer: It goes in a little. Write only the mm | docs/next_version/drill_bite/BITE_TEST.md:19 | **YES** = past **2 cm** and still going. Go on to 40 turns all the same. |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:19 | Anything between: only write the mm. |
| `sd_br` | Answer: Glove on. Take the sharp point out of the ground | docs/report/after_the_drill_test/PLAN_NO.md:11 | Point not broken? Then the other drill, in a second place. |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:39 | Stone hit? Do that try again. |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:83 | Point broken? ____ |
| `sd_cl` | Answer: Clean it before every try | docs/next_version/test_days/REHEARSAL.md:54 | take out and clean 0.7 |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:32 | dry / moist / wet |
| `sp_t1` | Question: Is it a piece with a thread, a screw? | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:46 | **Sticks and screws.** Push a stick in by hand until it stands upright, then hammer it down to the ring, wood on top. |
| `sp_t1n` | Answer: A stick is not turned. It is hammered in | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:46 | Push a stick in by hand until it stands upright, then hammer it down to the ring, wood on top. |
|  |  | docs/safety/SMALL_TESTS_CARD.md:40 | first taps gentle, nobody within an arm and a hammer |
| `sp_t2` | Question: Do you turn it clockwise, without wobbling? | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:46 | Turn the screws clockwise with the screwdriver through the head, until a pencil just fits under the head (7 mm). Do not wobble or turn back. |
| `sp_t2n` | Answer: New ground, and clockwise | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:46 | until a pencil just fits under the head (7 mm). Do not wobble or turn back. |
|  |  | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:64 | Always **fresh ground**, 40 cm from any hole and footprint. |
| `sp_t3` | Question: Does your thumb go several cm into this ground? | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:36 | \| Only a fingernail marks it, or it is full of stones \| do not test here. |
| `sp_t3n` | Answer: Do not test here | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:36 | \| Only a fingernail marks it, or it is full of stones \| do not test here. |
|  |  | docs/next_version/dry_ground/DRY_GROUND.md:42 | 30 litres on each square metre, in three goes of 10, one hour apart. |
| `sp_t4` | Answer: That is a result. It counts | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:71 | Stone, or a piece broke: the **whole round** again, new number. Keep both, the film reader decides. |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:74 | Never leave a pull out because its number looks odd. |
| `sp_cord` | Answer: Loop into the groove, then the whole round again | docs/report/paper/ONE_MORNING.md:11 | Cord in the groove, scale flat on the board. Pull **level**, 1 cm every 2 seconds. |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:74 | Broke, stopped (rain), cord slipped off, or perhaps a stone: write that word down, photo of the hole, do the whole round again with a new number. **Both rounds go to the reader.** |
|  |  | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:78 | when the cord frays |
| `sp_o1` | Question: Was it all the way in, upright, in fresh ground? | docs/report/paper/ONE_MORNING.md:9 | New ground for every pull, 40 cm from every old hole and footprint. |
|  |  | docs/report/paper/ONE_MORNING.md:10 | down to its ring |
| `sp_o1n` | Answer: It sat badly. Do the whole round again | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:64 | Always **fresh ground**, 40 cm from any hole and footprint. |
|  |  | docs/next_version/wheel_test/WHEEL_TEST_SHEET.pdf page 1 | Never leave a round out because you do not like it. |
| `sp_o2` | Question: Is your number inside the range for your ground? | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:89 | \| **long screw** \| **0.4** (0.2 to 1.0) \| **2.1** (0.4 to 4.1) \| **2.0** (0.5 to 3.8) \| **6.1** (1.1 to 11) \| |
|  |  | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:88 | \| **thick stick** \| **0.4** (0.2 to 1.0) \| **2.1** (0.6 to 4.1) \| **2.0** (0.7 to 3.8) \| **6.1** (1.5 to 11) \| |
| `sp_o2y` | Answer: That is what we expect. Write it down | docs/report/paper/ONE_MORNING.md:13 | The number is the **highest one in the first 5 cm of way.** |
|  |  | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:102 | In dry sand the two small pieces are too weak for most luggage scales. Leave them out there. |
| `sp_o2n` | Answer: Perhaps our sums are wrong. That is a good result | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:3 | Proving them wrong is a good result too. |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:74 | Never leave a pull out because its number looks odd. |
|  |  | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:122 | Do not change the prediction afterwards. |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:7 | after 12 rounds the program works out |
| `sp_wh` | Answer: Cord slack. This piece is finished | docs/safety/SMALL_TESTS_CARD.md:46 | **White plastic, a crack, a fraying cord, a strange sound:** cord slack, write down the kilos. |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:72 | when a piece breaks and no spare is left |
|  |  | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:18 | There you **stop pulling**. |
| `sp_j1` | Question: Hang up a bottle and lift it a little. Does the number fall again? | docs/next_version/test_days/GARDEN_DAY.md:22 | The number must fall again. It stays? Switch the hold function off. |
|  |  | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:25 | hang up 2 litres of water in a bag, it should show about 2.0 kg |
| `sp_j1n` | Answer: Switch the hold function off | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:60 | Take them from the film, the scale's hold function can lock too early. |
|  |  | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:25 | Then lay the scale flat and set it to zero. |
| `sp_j2` | Question: Do you pull slowly and evenly, one centimetre every two ticks? | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:58 | Slide the scale along the board, **one centimetre every two ticks**. For the ploughs one centimetre every tick. Never jerk. |
| `sp_j2n` | Answer: Slower, with a ticking clock | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:58 | Turn on a ticking clock app (60 ticks a minute). |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:49 | Plays the film: can you read every number? |
| `sp_j2y` | Answer: A little jumping is normal. Take the highest number | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:60 | the highest one in the first 5 cm of way, and the highest one between 60 and 120 cm |
| `sp_st` | Question: Are you sure that it is a stone or a root? | docs/safety/SMALL_TESTS_CARD.md:47 | **You hit something that is not a stone:** let go |
| `sp_sty` | Answer: Write stone. The whole round again | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:71 | Stone, or a piece broke: the **whole round** again, new number. Keep both, the film reader decides. |
|  |  | docs/report/paper/ONE_MORNING.md:12 | Write "out", "limit", "stone" or "broke" at once. |
|  |  | docs/next_version/set_before/machine/FIRST_HOUR.md:21 | A stone counts as it is: the rover would have met it too. |
| `sp_two` | Answer: The reader decides, not the memory | docs/next_version/test_days/GARDEN_DAY.md:58 | **The reader: somebody without the form** reads all films, in the order of the slips, and writes for each: kg, and counts / jerk / stone. **Only then open the form.** |
|  |  | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:60 | who reads the film sees no form and does not know which one it is |
| `sp_rain` | Answer: Stop at once. Do this round again another day | docs/next_version/test_days/GARDEN_DAY.md:72 | **Stop at once, also in the middle of a round:** in a thunderstorm or rain |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:74 | do the whole round again with a new number. **Both rounds go to the reader.** |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:3 | one sheet each day |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:48 | Day two: 4 new rows on the other side of this path |
| `st_salt` | Answer: Stir it down to the bottom before every pull | docs/next_version/table_test/TABLE_TEST_SHEET.pdf page 1 | stir with the fork down to the bottom, smooth it with the ruler, do not press or shake |
|  |  | docs/next_version/table_test/TABLE_TEST_SHEET.pdf page 1 | dry salt can stick together in damp air |
|  |  | docs/next_version/table_test/TABLE_TEST_SHEET.pdf page 1 | Dry sand: guesses times 1.2. Sugar: times 0.77. |
|  |  | docs/next_version/table_test/TABLE_TEST.md:21 | small piece can look too strong |
| `st_cart` | Question: Does it roll well on the bare table, with less than 15 g in the cup? | docs/next_version/wheel_test/WHEEL_TEST_SHEET.pdf page 1 | It must roll with less than 15 g. More: loosen the screws. |
|  |  | docs/next_version/wheel_test/WHEEL_TEST_SHEET.pdf page 1 | Tape coins on the middle until the cart weighs 185 g |
| `st_cartn` | Answer: Loosen the wheels, coins to the middle | docs/next_version/wheel_test/WHEEL_TEST_SHEET.pdf page 1 | until they just turn freely |
|  |  | docs/next_version/wheel_test/WHEEL_TEST_SHEET.pdf page 1 | Blow the salt out of the wheels before the next pull. |
|  |  | docs/next_version/wheel_test/WHEEL_TEST_SHEET.pdf page 1 | Tape coins on the middle until the cart weighs 185 g |
| `st_carty` | Answer: It should not tip. Look for the crooked thing | docs/next_version/wheel_test/WHEEL_TEST_SHEET.pdf page 1 | Tape coins on the middle until the cart weighs 185 g |
|  |  | docs/next_version/wheel_test/WHEEL_TEST_SHEET.pdf page 1 | Wiggle it down sideways until the salt reaches the middle of the screw holes. |
|  |  | docs/next_version/wheel_test/WHEEL_TEST_SHEET.pdf page 1 | Stop at 650 g in the cup |
|  |  | docs/next_version/wheel_test/WHEEL_TEST_SHEET.pdf page 1 | Something went wrong (thread off, wheel hits the wall)? Do the whole round again. |
| `st_dr` | Question: Are you doing the ten drops of page 9, line B? | docs/next_version/which_way/DOES_IT_DIG_IN.md:56 | Cup and salt together weigh 50 g |
| `st_dry` | Answer: Write N and go on. That is a result | docs/next_version/which_way/DOES_IT_DIG_IN.md:63 | In doubt: not bitten. |
|  |  | docs/next_version/which_way/DOES_IT_DIG_IN.md:79 | Fewer: do not print it. |
|  |  | docs/build/thin/THIN_FOLDER.pdf page 9 | Only line B decides. |
| `st_sc1` | Question: Did you start with its nose 5 mm in the salt? | docs/next_version/table_test/TABLE_TEST_SHEET.pdf page 1 | Scoops and plough: nose 5 mm in the salt, line end on the salt. |
| `st_sc1n` | Answer: Set the nose 5 mm in | docs/next_version/table_test/TABLE_TEST_SHEET.pdf page 1 | nose 5 mm in the salt, line end on the salt |
|  |  | docs/next_version/table_test/TABLE_TEST_SHEET.pdf page 1 | Pour salt slowly into the cup, a teaspoon each second. |
| `st_sc2` | Question: Did you already try it with a small screw taped to its line end? | docs/next_version/table_test/TABLE_TEST_SHEET.pdf page 1 | Tape a small screw (0.6 g) to the line end and try 5 more |
|  |  | docs/next_version/table_test/TABLE_TEST_SHEET.pdf page 1 | If it slides on top and never digs in, write S beside the number. |
| `st_sc2n` | Answer: Too light to bite. Give it a small screw | docs/next_version/table_test/TABLE_TEST_SHEET.pdf page 1 | Too light to bite. Tape a small screw (0.6 g) to the line end and try 5 more |
|  |  | docs/next_version/table_test/TABLE_TEST_SHEET.pdf page 1 | write S beside the number |
| `st_sc3` | Answer: It still slides. This is an important result | docs/next_version/table_test/TABLE_TEST_SHEET.pdf page 1 | Still slides: the big one will most likely slide in loose sand too. The ten drops decide, not this line. |
|  |  | docs/next_version/table_test/TABLE_TEST.md:52 | Sum A says that in most kinds of loose salt it slides on top. |
| `st_th` | Answer: Test the thread once | docs/next_version/table_test/TABLE_TEST_SHEET.pdf page 1 | 50 g in one. Fill the other until it sinks. |
|  |  | docs/next_version/table_test/TABLE_TEST_SHEET.pdf page 1 | If it is over 110 g, take a smoother thread. |
|  |  | docs/next_version/table_test/TABLE_TEST_SHEET.pdf page 1 | Stop when the piece has moved 20 cm, when it runs away, or at 1 kg in the cup. |
| `ss_w1` | Question: Dig 18 cm deep. Does all the sand run through your fingers? | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:31 | \| Runs through the fingers \| dry sand \| |
|  |  | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:32 | \| A ball holds together, but falls apart when you poke it. No ribbon when you press it flat \| damp sand \| |
| `ss_w1y` | Answer: This is dry sand. Go on | docs/next_version/test_days/SAND_DAY_PLAN.md:39 | loosens the next lane 20 cm deep. |
|  |  | docs/next_version/which_ground/SAND_DAY.pdf page 1 | Dry since ______ days |
| `ss_w1n` | Answer: Not today, or in another place | docs/next_version/which_ground/SAND_DAY.pdf page 1 | sand 18 cm deep |
|  |  | docs/next_version/test_days/SAND_DAY_PLAN.md:20 | No rain for some days. |
|  |  | docs/next_version/which_ground/SAND_DAY.pdf page 1 | Dry since ______ days |
| `ss_l1` | Question: Are all four pins in as far as they go, levers up? | docs/next_version/test_cart/BUILD_SHEET.pdf page 1 | Hold the pin with its lever to the middle and push it in as far as it goes. |
|  |  | docs/next_version/which_ground/SAND_DAY.pdf page 1 | pins in their holes, or wheels tied |
| `ss_l1n` | Answer: Pins in, levers up. This pull again | docs/next_version/test_cart/BUILD_SHEET.pdf page 1 | Turn the lever up. The pin now cannot fall out. |
|  |  | docs/next_version/test_days/SAND_DAY_PLAN.md:51 | cart, this pull again; scoop, the whole round. |
| `ss_l2` | Question: Does the rim move only 2 to 3 mm to and fro? | docs/next_version/test_cart/README.md:55 | a locked wheel moves 2 to 3 mm at its rim before it holds |
|  |  | docs/next_version/test_cart/BUILD_SHEET.pdf page 1 | A locked wheel may wiggle a little |
| `ss_l2y` | Answer: This is normal. The pull counts | docs/next_version/test_cart/BUILD_SHEET.pdf page 1 | A locked wheel may wiggle a little |
| `ss_l2n` | Answer: The pin is not all the way in, or it is damaged | docs/next_version/test_cart/README.md:45 | \| Locking pin, pull of 70 N held by **one** wheel \| 8.1 MPa \| 6 \| |
|  |  | docs/next_version/test_cart/README.md:58 | The rounded sides of pins and axles print a little rough. Scrape them if they do not go in. |
|  |  | docs/next_version/which_ground/SAND_DAY.pdf page 1 | Another cart: cord |
| `ss_slow` | Answer: Write slow beside the number | docs/next_version/test_days/SAND_DAY_PLAN.md:45 | **Turn the wheels a little faster than you pull:** |
|  |  | docs/next_version/which_ground/SAND_DAY.pdf page 1 | the sticks from 10 to 2 o'clock |
| `ss_pin` | Answer: Pins in while you dig, always | docs/next_version/test_days/SAND_DAY_PLAN.md:45 | **All pins in while you dig,** also for "free": only then pull them out. |
| `ss_max` | Answer: Stop. That is a result: write limit | docs/next_version/test_days/SAND_DAY_PLAN.md:49 | **One pull: cart at 15 kg, but 6 kg with turned wheels (the helper is near), scoop at 7 kg,** |
|  |  | docs/safety/SMALL_TESTS_CARD.md:30 | hard ground **3.5, 5.5, 9 kg**. In sand: 2 kg cart **6 kg**, 5 kg cart **15 kg** |
|  |  | docs/safety/SMALL_TESTS_CARD.md:7 | Stopping is a result. |
| `ss_tip` | Answer: Is it dug in deep enough? | docs/next_version/test_cart/BUILD_SHEET.pdf page 1 | on hard ground at 3.5 kg (2 kg cart), 5.5 (3 kg), 9 (5 kg). The 2 kg cart in sand: 6 kg. |
|  |  | docs/next_version/test_cart/BUILD_SHEET.pdf page 1 | Tie the cord into the hole under the front edge. Pull level. |
|  |  | docs/next_version/which_ground/SAND_DAY.pdf page 1 | or when the rear wheels lift |
| `ss_sl` | Answer: The scoop does not bite: look at four things | docs/next_version/scoop_tips/COINS.md:5 | **Tape 120 g of coins flat on top of the blade, 60 g on each side of the arm, in stacks of two, right against the bar at the rear edge. The same coins left and right.** |
|  |  | docs/next_version/scoop_tips/COINS.md:42 | **Uneven coins spoil it only when nobody holds it.** 4 g of difference never matter. |
|  |  | docs/next_version/scoop_tips/COINS.md:14 | **No tape and no coin at the two front edges.** |
|  |  | docs/next_version/scoop_tips/COINS.md:15 | The 10 g near the nose and the 5 g on each side of the line end stay. |
|  |  | docs/next_version/scoop_tips/COINS.md:57 | **So do not sharpen, take coins.** |
|  |  | docs/next_version/test_days/SAND_DAY_PLAN.md:45 | It only slides: 0. |
|  |  | docs/next_version/test_days/SAND_DAY_PLAN.md:52 | Never drop or throw the scoop |
| `sr_open` | Answer: Choose Open as project | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 1 | Never "Import geometry only": that throws the settings away. |
|  |  | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 1 | Do not press Arrange or Auto orient, do not sync the filaments. |
|  |  | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 1 | The PLA roll says Bambu PLA Basic? |
| `sr_lay` | Question: Is it already the second try with a washed plate? | docs/next_version/faster_print/BLACK_PLASTIC.md:37 | a line that does not stick or gets dragged along, gaps between lines, a corner or the brim that lifts |
| `sr_lay1` | Answer: Stop, wash the plate, print again | docs/next_version/faster_print/BLACK_PLASTIC.md:37 | Stop at once, wash, glue again. |
|  |  | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 2 | Thin coat of glue stick on the plate. |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 8 | Wash the plate |
| `sr_lay2` | Answer: Look at roll, plate and nozzle | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 1 | It must feed the main nozzle. |
|  |  | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 1 | Textured PEI Plate, or yours |
|  |  | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 2 | The roll must be dry. |
| `sr_fall` | Question: Are the other pieces on the plate good? | docs/next_version/faster_print/PRINT_THESE_NEXT.pdf page 2 | All straight, no layer splits |
| `sr_fall1` | Answer: Keep them. You do not need the plough yet | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:70 | **Later, rounds 26 to 30 or more:** plate and ploughs, best in sand. |
|  |  | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:16 | **brim 5 mm**, **no supports** |
|  |  | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:17 | Never mix the two in one test. |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 2 | Open the same file, delete the other parts, print only that one. |
| `sr_fall2` | Answer: Print the plate again | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:15 | **Open as project**, change nothing |
|  |  | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:16 | **brim 5 mm** |
|  |  | base/print_sets/BOOK_1_launcher_by_hand.pdf page 8 | Wash the plate |
| `sr_brim` | Answer: Cut it, do not tear it | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:18 | Cut off the brim, and the thin foot under the folded plough. |
|  |  | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | Hold the thick end, never the thread. |
|  |  | docs/build/START_HERE.md:77 | with a sharp knife |
|  |  | docs/next_version/scoop_edge/EDGE.md:9 | **Glasses on. No filing, no sandpaper, no finger along the edge.** Only pull off loose threads and blobs with scissors or tweezers. |
|  |  | docs/next_version/scoop_edge/EDGE.md:35 | You have the old scoop already? Then file it |
| `sr_time` | Question: Is it more than a quarter away from the sheet? | docs/next_version/faster_print/PRINT_THESE_NEXT.pdf page 2 | Time or grams more than a quarter off? Stop, send a photo. |
|  |  | docs/next_version/faster_print/PRINT_THESE_NEXT.pdf page 2 | 172 minutes (2 h 52), 110 g, PLA |
|  |  | docs/next_version/faster_print/PRINT_THESE_NEXT.pdf page 2 | 178 minutes (2 h 58), 95 g, PLA |
|  |  | docs/next_version/faster_print/PRINT_THESE_NEXT.pdf page 2 | Choose that: up to a third less time |
| `sr_timey` | Answer: Do not print yet | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 1 | If not: close without saving, open the file again. |
|  |  | docs/next_version/faster_print/PRINT_THESE_NEXT.pdf page 2 | Time or grams more than a quarter off? Stop, send a photo. |
| `sr_timen` | Answer: Close enough. Print | docs/next_version/faster_print/PRINT_THESE_NEXT.pdf page 2 | Times are calculated, nothing here has been printed yet. |
| `sc_no` | Answer: Plug out, other socket, other programs closed | docs/build/ELECTRONICS_BENCH.pdf page 2 | Plug out, count to 5, into another USB socket. Straight into the Jetson, not through a hub. |
|  |  | jetson_smart/smart_rover/demo.py:315 | CAMERA BUSY |
|  |  | jetson_smart/DESK_PLAN.md:7 | Close the operator page if it is open. |
|  |  | jetson_smart/smart_rover/demo.py:308 | I keep looking. q ends. |
| `sc_wr` | Answer: Tell it another camera number | jetson_smart/DESK_PLAN.md:41 | `python3 start.py demo --camera 1` (or 0, 2) |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 2 | One webcam can give two lines. That is normal. |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 2 | python3 -m grappstar cameras |
| `sc_dk` | Answer: More light, a cloth with a pattern, lens down | jetson_smart/DESK_PLAN.md:42 | more light, a cloth with more pattern |
|  |  | jetson_smart/smart_rover/demo.py:51 | too bright: turn the camera away from the window |
|  |  | jetson_smart/smart_rover/demo.py:56 | something else is moving in the picture |
|  |  | jetson_smart/DESK_PLAN.md:15 | lens **20 cm** above the blanket |
| `sc_r1` | Question: Did the camera stand still at that moment? | jetson_smart/DESK_PLAN.md:27 | LOOK, then **STUCK** (red) after about 2 s |
| `sc_r1y` | Answer: This is right. Red is no fault here | jetson_smart/DESK_PLAN.md:28 | push the book slowly and evenly forward, a hand's width each second |
|  |  | jetson_smart/DESK_PLAN.md:36 | How often out of 10? |
| `sc_r1n` | Answer: Push faster, or tilt the lens lower | jetson_smart/DESK_PLAN.md:43 | push faster, or tilt the camera lower. Other height? Add `--height 0.12` |
|  |  | jetson_smart/DESK_PLAN.md:36 | did it ever say STUCK while you pushed? |
| `sc_gu` | Answer: This is right when you did not pull it back | jetson_smart/WEBCAM_ALONE.md:89 | Pull it slowly back: FREE. Don't: GIVE UP. |
|  |  | jetson_smart/WEBCAM_ALONE.md:82 | then off for good: "Call a person." |
|  |  | jetson_smart/WEBCAM_ALONE.md:80 | for only **4 cm of rim** |
| `sc_dig` | Answer: Normal when you slow down | jetson_smart/DESK_PLAN.md:29 | first **DIGGING IN** (orange), then **STUCK** after about 2 to 4 s |
|  |  | jetson_smart/WEBCAM_ALONE.md:52 | expect a false warning every two minutes or so |
| `sc_ck` | Answer: Let it check itself | jetson_smart/smart_rover/check.py:120 | NOT READY yet. Look at the line%s with NO: %s |
|  |  | jetson_smart/smart_rover/check.py:132 | One moment, this takes about 5 seconds. |
|  |  | jetson_smart/DESK_PLAN.md:44 | type it on the Jetson's own screen, not over ssh |
|  |  | jetson_smart/start.py:1 | start.py demo     (or: check) |
| `sc_end` | Answer: Photo of the screen. Enough for today | docs/build/ELECTRONICS_BENCH.pdf page 2 | Or when the same fault comes back three times: photo of the |
|  |  | jetson_smart/smart_rover/__main__.py:145 | smart_rover_problem.txt |
| `ev_s1` | Question: Can you see the floor of the deep square hole near the nose? | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | the deep hole goes 38 mm down |
|  |  | docs/build/dart_one_evening/REHEARSAL.md:12 | Support sits 38 mm deep in a hole of 15 x 19 mm and 27 mm deep in each drill |
| `ev_s1n` | Answer: Pull it out in small pieces | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | Glasses on. Cut away from the hand that |
|  |  | docs/build/START_HERE.md:75 | Pull sideways, in small pieces, never lever against a thin wall. |
| `ev_s2` | Question: Are the undersides of the long lips smooth? | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | and scrape under the long lips |
| `ev_s2n` | Answer: Scrape along the lips | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | and scrape under the long lips |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | scrape along them, do not lever |
| `ev_s2y` | Answer: It is clean. Go on with step 2 | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 1 | Clean |
| `ev_s3` | Answer: Leave that place. Build what works | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | leave it out: arms and leg still swing by hand |
|  |  | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | One drill or one arm |
| `ev_b1` | Question: Put a cold insert on the ruler. Is it about 4 mm wide? | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | Ruler first: about 4 mm wide, melt five in at |
|  |  | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | undone: melted brass, filed corners |
| `ev_b1n` | Answer: Melt none in. Use tape tonight | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | about 5 mm wide, melt none and use |
|  |  | kedge/pack_v39/KEDGE_round11_run_sheet.pdf page 2 | insert melted into a 4 mm hole can split the part |
| `ev_b2` | Question: Is the iron at 220 °C and does the insert stand straight on its hole? | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | 220 °C |
| `ev_b2n` | Answer: 220 °C, straight, almost no force | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:80 | soldering iron at 220 °C (280 °C for the black parts of the third build) |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:80 | hold something flat and metal on it for 10 seconds |
| `ev_b3` | Answer: Now look how it sits | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:72 | That is 2 mm deeper than the outside of the body. |
| `ev_k1` | Answer: Tape over the lid, build on | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | tape over the lid, build on |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | If something snaps, keep the piece and photograph the broken face. |
| `ev_k2` | Answer: Leave both trays out tonight | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | leave both trays out tonight, nothing else needs them |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | If something snaps, keep the piece and photograph the broken face. |
| `ev_k3` | Answer: Tape over that side | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | tape over that side: arm and leg still |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | If something snaps, keep the piece and photograph the broken face. |
| `ev_k4` | Answer: Take a spare. The plate has two | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | the plate has two spares |
|  |  | docs/build/dart_one_evening/REHEARSAL.md:17 | the two round shafts, the six-sided pieces |
| `ev_k5` | Answer: Build and swing everything else | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | everything else can be built and swung |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | If something snaps, keep the piece and photograph the broken face. |
| `ev_k6` | Answer: Build the other side and the leg | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | build the other side and the leg. The good drill can still |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | If something snaps, keep the piece and photograph the broken face. |
| `ev_k7` | Answer: Leave it out | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | leave it out, the rest holds without it |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | If something snaps, keep the piece and photograph the broken face. |
| `ev_k8` | Answer: Leave the holder out tonight | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | leave it out: arms and leg still swing by hand |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | If something snaps, keep the piece and photograph the broken face. |
| `ev_k9` | Answer: No spare. Build the other side | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | no spare. Build the other side |
|  |  | docs/build/dart_one_evening/REHEARSAL.md:17 | the two round shafts, the six-sided pieces |
| `ev_k0` | Answer: Stop for tonight | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | stop. Photo of the broken face, keep the piece |
| `ev_l1` | Question: Do the drill with ONE small dent and the arm L sit on YOUR left, when the nose points at you? | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | One small dent on the drill = left, two = right. Left is on YOUR left when the nose points at |
| `ev_l1y` | Answer: Right. Nothing is swapped | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | First: write L and R on drills, arms and caps. |
| `ev_l1n` | Answer: Swap them now. It is easy tonight | docs/build/dart_one_evening/REHEARSAL.md:13 | drills and arms swapped: the threads turn the wrong way |
|  |  | docs/build/dart_one_evening/REHEARSAL.md:17 | **The same and may be swapped:** the two round shafts, the six-sided pieces. |
| `ev_c1` | Question: Is the drill pushed all the way onto its arm? | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | Drill onto its arm until it stops, then push the |
| `ev_c1n` | Answer: First the drill, then the wire | docs/build/dart_one_evening/REHEARSAL.md:12 | 27 mm deep in each drill |
|  |  | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | Drill onto its arm until it stops, then push the |
| `ev_c2` | Question: Does the wire go in about 10 mm and then stop? | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:172 | If it stops after 10 mm: |
| `ev_c3` | Answer: Clean the small hole | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:172 | If it stops after 10 mm: |
|  |  | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | must turn, but not come off |
| `ev_g1` | Question: Did you lay the leg in from above, its two ears in the gaps at the front? | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | Lay it down from above. |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:234 | the two ears into the gaps at the front |
| `ev_g1n` | Answer: Caps off, leg out, once more | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | Lay it down from above. |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:234 | the two ears into the gaps at the front |
| `ev_g2` | Question: Did both six-sided pieces go in with a firm thumb push? | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | sided piece through the leg with a screw as |
|  |  | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | six-sided piece in the leg, arm on its |
| `ev_g2n` | Answer: Scrape the hole, file the piece | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | firm thumb push |
| `ev_g3` | Question: Take both caps off. Does the leg swing freely now? | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | over the nose and back. |
| `ev_g3y` | Answer: A cap presses on it | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:72 | That is 2 mm deeper than the outside of the body. |
|  |  | docs/build/dart_one_evening/REHEARSAL.md:21 | feet of the caps |
| `ev_g3n` | Answer: Find the shiny spot, file only there | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | find the shiny spot, file there |
|  |  | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | everything else can be built and swung |
|  |  | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | swing arms or leg by hand, that breaks the gears |
| `ev_t1` | Question: Is it the upper tray, right at the end of its way? | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | then the upper one, which gets tight for the last 5 mm |
| `ev_t1y` | Answer: That is right | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | Push it in gently. |
| `ev_t2` | Answer: Out again. File the shiny spot | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | Thumbs only, never a hammer. It stops? Out again, |
|  |  | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | six-sided piece in the leg, arm on its |
| `ev_e1` | Answer: Mark the spot, file the corner to a slope | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | turn the drill a little, swing again: file the corner |
|  |  | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | undone: melted brass, filed corners |
| `ev_d1` | Answer: Turn the round shafts: flat side up | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | Then a round shaft does not have its flat side |
|  |  | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | Straight down, then 4 mm forward; it stops? |
| `ev_r1` | Answer: Normal until lid and caps are on | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | 33 mm wide, to 10 mm thick: they stand in for the motors |
|  |  | docs/build/dart_one_evening/REHEARSAL.md:19 | the shafts until the caps are on |
| `fs_s` | Red page: Hands off the line first. Then ask | docs/next_version/set_before/machine/FIRST_HOUR.md:13 | The cable plans are there (byda.com.au) and an adult shows the spot, 1 m away from any likely line. |
|  |  | docs/next_version/set_before/machine/FIRST_HOUR.md:13 | glove on the hand that holds the rod. From 6 to 10 in the morning or after 4, hat, water. Nobody in line with the pull. **Stop at 3 kg:** the plastic can snap. |
| `fs_d1` | Question: Did it stand still for two whole turns, with the push of this try? | docs/next_version/set_before/machine/FIRST_HOUR.md:24 | **Stop when it goes no deeper** in two turns, or when it is all the way in. |
| `fs_dn` | Answer: Learn the push once more, then go on | docs/next_version/set_before/machine/FIRST_HOUR.md:17 | Do it again before each try. **Never press harder to get it in.** |
| `fs_d2` | Answer: This is what we expect. Measure the depth | docs/next_version/set_before/machine/FIRST_HOUR.md:7 | 0.6 kg goes 2.4 cm deep, 0.9 kg 3.6 cm, 1.5 kg 5.2 cm |
|  |  | docs/next_version/set_before/machine/FIRST_HOUR.md:27 | **Pull at the depth it reached.** Scale into the line, level, slowly. |
| `fs_sp` | Answer: That is a result. It counts | docs/next_version/set_before/machine/FIRST_HOUR.md:24 | **Stop when it goes no deeper** in two turns |
|  |  | docs/next_version/set_before/machine/FIRST_HOUR.md:21 | Every stick is one try, in that order, and stays in the table. |
| `fs_k` | Answer: Scrape the roof of the slot flat | docs/next_version/set_before/machine/FIRST_HOUR.md:9 | If not, scrape the roof of the slot flat with a knife. |
|  |  | docs/next_version/set_before/machine/FIRST_HOUR.md:9 | Break the thin stand off the screw, file the point sharp. |
| `fs_st` | Answer: Write stuck. That is a result | docs/next_version/set_before/machine/FIRST_HOUR.md:26 | **Let go:** pull the key gently toward its open side. Does it slide off by itself? |
|  |  | docs/next_version/set_before/machine/FIRST_HOUR.md:64 | The key sticks or the line winds up more than once in 12 |
| `fs_w` | Answer: Write wound up. Then make the loop looser | docs/next_version/set_before/machine/FIRST_HOUR.md:23 | a loop that turns easily but cannot slip over the head. Let the rest lie loose on the ground |
|  |  | docs/next_version/set_before/machine/FIRST_HOUR.md:21 | stays in the table |
| `fs_h` | Answer: Measure it: 200 g is the limit | docs/next_version/set_before/machine/FIRST_HOUR.md:25 | Hook the luggage scale into the hole at **one end** of the key, square to it. |
|  |  | docs/next_version/set_before/machine/FIRST_HOUR.md:25 | **200 g is the limit:** |
|  |  | docs/next_version/set_before/machine/FIRST_HOUR.md:65 | It needs more than 200 g to turn |
| `fs_o` | Answer: Write the highest kg, also when it is small | docs/next_version/set_before/machine/FIRST_HOUR.md:7 | At 0.9 kg only about 1 of 10 holds 2.5 kg. |
|  |  | docs/next_version/set_before/machine/FIRST_HOUR.md:53 | **Needed pull: 2.5 kg for a 3 kg rover, 1.8 kg for a 2 kg rover.** |
|  |  | docs/next_version/set_before/machine/FIRST_HOUR.md:7 | **With the hole:** nearly all the way in, and about 7 of 10 hold it. |
| `fs_r` | Question: Are you sure that it is a stone or a root? | docs/safety/SMALL_TESTS_CARD.md:47 | **You hit something that is not a stone:** let go |
| `fs_ry` | Answer: It counts as it is. Write stone beside it | docs/next_version/set_before/machine/FIRST_HOUR.md:21 | A stone counts as it is: the rover would have met it too. |
|  |  | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:71 | Stone, or a piece broke: the **whole round** again, new number. |
| `fs_b` | Answer: Stop. Do not pull this screw again | docs/next_version/set_before/machine/FIRST_HOUR.md:27 | At 3 kg stop and write "3+" |
|  |  | docs/next_version/set_before/machine/FIRST_HOUR.md:9 | 46 minutes, 21 g |
| `rp_rim` | Question: Is it still in the first 20 minutes? | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | Look after 20 minutes, after 1 hour, then every hour. |
| `rp_rim1` | Answer: Stop, wash the plate, start again | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | wash the plate with dish |
|  |  | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | soap, dry it, start again. |
|  |  | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | Let the plate cool before you take pieces off. |
| `rp_rim2` | Question: Does the piece still stand firm? | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | The piece stands firm? Let it run. |
| `rp_rim3` | Answer: Let it run | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | The piece stands firm? Let it run. |
|  |  | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | A foot that is a little bent is fine. |
| `rp_skip` | Answer: Skip this one piece, the others go on | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | Skip means: stop one piece, the others go on. Look for "Skip Objects" on the printer's screen or in the phone app. |
|  |  | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | Print only what is missing: open the file again, click each piece you do not need, press Delete, slice. |
|  |  | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | The first garden day does not need any of them. |
| `rp_sp` | Question: Do the threads come from one piece only? | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | Pause, wait until the head stands still, away from the threads. |
|  |  | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | Fine hairs on the soft |
| `rp_sp1` | Answer: Threads out with tweezers, skip that piece | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | Pieces without threads are good. |
| `rp_sp2` | Answer: Stop the print | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | clean the plate, start |
|  |  | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | The small plate is whole after 45 |
|  |  | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | a print that stops before leaves nothing whole |
| `rp_step` | Answer: Stop. Those pieces are weak at the step | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | Do not pull a stick or screw with a step: it is weak |
|  |  | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | Stop, start again. Nothing is whole yet. |
| `rp_tip` | Question: Is only the very tip gone? | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | Only the tip gone? |
| `rp_tip1` | Answer: File it sharp and write it down | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | sharp and write it down. |
|  |  | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | Hold the thick end, never the thread. |
| `rp_tip2` | Answer: Print that one again | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | Broken in the thread? Print |
|  |  | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | One piece of 01a takes 1 h to 1 h |
| `e2_co` | Answer: Count it. Four times on each side | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | never catches |
|  |  | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | Tired after number 5? Stop there and send |
| `e2_hx` | Answer: Write falls out. The hole gets smaller in the drawing | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | falls out by itself |
|  |  | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | firm thumb push |
| `e2_cv` | Answer: Write how it felt. Take nothing apart for it | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | not take the dart apart for this. |
|  |  | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | stiff in the middle |
| `e2_ar` | Answer: Measure how far the point goes | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | about 4 mm, swings |
|  |  | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | Stiff: wider hole |
| `e2_dr` | Answer: Stop. Write at how many kg | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | white line |
|  |  | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | came off at ___ kg |
| `e2_pt` | Answer: Measure both again, tail held down | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | 46 mm (43 to 49) |
|  |  | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | both the same |
| `e2_wt` | Answer: Was it printed 100 % full? | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | about 125 g (115 to |
|  |  | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | under 110 g: gaps |
| `e2_rp` | Answer: Stop at once. Write the kg | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | back, slowly to 4 kg, not more. |
|  |  | docs/build/dart_one_evening/SECOND_EVENING.pdf page 1 | thicker post for the rope |
| `ee_s` | Red page: Battery out first. Then the USB cable | docs/build/ELECTRONICS_BENCH.pdf page 4 | Stop at once, battery out, when a part smells, smokes or is too hot to touch |
|  |  | firmware/set_before/EVENING_D.pdf page 3 | Battery out first, then USB. |
| `ee_hot` | Question: Look at the big flat battery, do not touch it. Is it swollen, hissing, smoking, smelly or hot? | docs/build/ELECTRONICS_BENCH.pdf page 4 | The battery itself swells, hisses, smells or smokes: do not touch it, do not carry it. |
| `ee_hotb` | Answer: Do not touch it, do not carry it. Everybody out, 000 | docs/build/ELECTRONICS_BENCH.pdf page 4 | do not touch it, do not carry it. Everybody out, |
|  |  | docs/safety/BATTERY_CARD.md:44 | Do not touch it. Everybody out, close the door, call 000. |
|  |  | docs/safety/BATTERY_CARD.md:43 | Keep it outside on concrete, away from the house. |
| `ee_hotn` | Answer: Let it get cold. Find it before any power | docs/build/ELECTRONICS_BENCH.pdf page 4 | Stop at once, battery out, when a part smells, smokes or is too hot to touch |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 4 | battery is warm. |
|  |  | firmware/set_before/EVENING_D.pdf page 3 | Battery out at once when it smells, when the motor or the driver gets too hot to touch |
| `ee_cab` | Answer: Try it with a phone | docs/build/ELECTRONICS_BUILD.md:829 | charge-only cable; XIAO not in boot mode |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 3 | USB-C cable that carries |
| `ee_p1` | Question: Did you test this cable with a phone? | docs/build/ELECTRONICS_BUILD.md:829 | charge-only cable; XIAO not in boot mode |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 3 | USB-C cable that carries |
| `ee_p2` | Question: Hold B, tap R, let go of B. Is there a port now? | firmware/dart/README.md:26 | No port, or an error: hold the tiny **B** button on the XIAO, tap **R**, let go of B |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 3 | ls /dev/ttyACM* |
| `ee_p2y` | Answer: Good. Load the program now | firmware/dart/README.md:26 | upload again, then tap R once |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 5 | at the end Hard resetting via RTS pin |
| `ee_p2n` | Answer: Another socket, another board, another computer | firmware/dart/README.md:60 | another cable or socket |
| `ee_red` | Answer: A lamp only says: there is power | firmware/set_before/EVENING_D.pdf page 2 | 5V and 3V3 of the XIAO stay empty. |
| `ee_mis` | Answer: Right for a bare board | docs/build/ELECTRONICS_BENCH.pdf page 3 | Right for a bare board: it looks for its sensors |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 3 | INA219 MISSING, BNO085 MISSING (the two sensors, right tonight) |
| `ee_v0` | Question: Is the meter set to volts, with the red wire in the socket marked V? | docs/build/ELECTRONICS_BENCH.pdf page 4 | Meter on volts, red on E, black on F, nothing else there. |
| `ee_v0n` | Answer: Set the meter first | docs/build/ELECTRONICS_BENCH.pdf page 4 | Meter on volts, red on E, black on F, nothing else there. |
|  |  | docs/build/ELECTRONICS_BUILD.md:181 | volts chosen; one try on a loose battery |
| `ee_v1` | Question: Clip the meter to A and B, battery in, read, battery out. Does it show 11 to 12.6? | docs/build/ELECTRONICS_BENCH.pdf page 6 | clip the meter to A and B, battery in, read, battery out. |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 4 | 11.1 to 12.6, no |
| `ee_v1y` | Answer: Then it is a joint at the small board | docs/build/ELECTRONICS_BENCH.pdf page 6 | 11 to 12: a joint at the converter. |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 4 | go by the printed names |
| `ee_v1n` | Answer: A clip slipped, or the fuse is gone | docs/build/ELECTRONICS_BENCH.pdf page 6 | Nothing: a clip slipped, or the fuse is gone |
| `ee_min` | Answer: Red and black are swapped somewhere | docs/build/ELECTRONICS_BENCH.pdf page 6 | red and black are swapped somewhere. Follow each wire with the finger, A to E, B to F. |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 4 | minus sign: do not use the lead |
| `ee_be` | Question: All power out. Is it one short chirp and then silence? | docs/build/ELECTRONICS_BENCH.pdf page 4 | silent, or one short |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 4 | a steady beep: solder touches |
| `ee_bey` | Answer: That is right | docs/build/ELECTRONICS_BENCH.pdf page 4 | silent, or one short |
| `ee_ben` | Answer: Something touches. No power until it is silent | docs/build/ELECTRONICS_BENCH.pdf page 4 | a steady beep: solder touches |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 4 | where it should not |
| `ee_si` | Answer: The joint is not through. Heat it again | docs/build/ELECTRONICS_BENCH.pdf page 4 | silent: joint not through, heat it |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 4 | Iron on wire and ring, count 1, solder in, count 2, solder away, iron away. |
| `ee_sol` | Answer: Good is shiny, like a small cone | docs/build/ELECTRONICS_BENCH.pdf page 4 | Good: shiny, like a small cone. Dull or like |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 4 | Under 3 seconds each. Pull gently on each wire. |
| `ee_8` | Question: Does the number change while you turn the small screw? | docs/build/ELECTRONICS_BENCH.pdf page 4 | Turn the small screw slowly until the meter says 8.0. Many turns, mostly to the left. |
| `ee_8y` | Answer: Go on slowly to 8.0 | docs/build/ELECTRONICS_BENCH.pdf page 4 | Battery out. Write 8.0 V on tape and stick it on. |
| `ee_8n` | Answer: Battery out. Do not use it above 10 volts | docs/build/ELECTRONICS_BENCH.pdf page 4 | when E and F stay above 10 V |
| `ee_mot` | Question: Battery out, motor off the clips. Tips on its two tabs, meter on ohms: about 10 to 40? | docs/build/ELECTRONICS_BENCH.pdf page 4 | about 10 to 40 |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 6 | clips on bare metal? Ohms again (step 3). |
| `ee_moty` | Answer: The motor is good. It is a clip | docs/build/ELECTRONICS_BENCH.pdf page 4 | Fingers away. Battery |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 4 | in for one second, out. Good: the shaft turns slowly. |
| `ee_motn` | Answer: Measure again. Still so: no motor tonight | docs/build/ELECTRONICS_BENCH.pdf page 4 | 0.0, or OL: press harder, again. |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 4 | there is only one spare |
| `ee_rev` | Answer: Swap two wires. That is all | docs/build/ELECTRONICS_BENCH.pdf page 4 | Clips swapped: the other way. |
|  |  | firmware/set_before/EVENING_D.pdf page 3 | other way round: battery out, swap wires 6 and 7. |
| `ee_fu` | Answer: First find the short, then a new fuse | docs/build/ELECTRONICS_BENCH.pdf page 6 | (find the short first) |
|  |  | firmware/base/BENCH_TEST.md:164 | never fit a bigger fuse |
| `ee_nc` | Answer: Battery out. Three places to look | firmware/set_before/EVENING_D.pdf page 3 | battery empty, a clip off, wire 6 or 7 off, or the cut at AISEN is missing |
|  |  | firmware/set_before/EVENING_D.pdf page 3 | 0.0: cut forgotten. OL: wire 8 is |
| `ee_nt` | Answer: Bend the two spring wires and rub them bright | firmware/set_before/EVENING_D.pdf page 3 | spring wires do not touch, or are dirty: rub them bright |
|  |  | firmware/set_before/EVENING_D.pdf page 3 | beeps twice a turn |
| `ee_th` | Answer: Measure the long wire 8 | firmware/set_before/EVENING_D.pdf page 3 | wire 8 is too long or has a bad joint. Measure it again |
|  |  | firmware/set_before/EVENING_D.pdf page 1 | 3.76 m of thin |
| `ee_on` | Answer: Battery out at once. Not again tonight | firmware/set_before/EVENING_D.pdf page 3 | or when the motor turns on after you let go |
|  |  | firmware/set_before/README.md:46 | pull the battery |
| `wi_s` | Red page: Hold the crank. Turn slowly back until the line is loose | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | never let go of a tight crank on purpose. It spins back and hits. |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | says LOOSE. Only now somebody goes to the |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | It slips out of your hand? Do not grab it, pull |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | No gloves at the crank and the collar. |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | Two people, one of them an adult. Glasses on. |
| `wi_go` | Question: Look at the hand. Does every finger move, and is there no cut? | docs/review/attack_winch_rescue/ATTACK_WINCH_RESCUE.md:9 | That is about a hard slap with a wooden ruler. |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | never let go of a tight crank on purpose. It spins back and hits. |
| `wi_goy` | Answer: Look at the crank, then do that pull again | docs/next_version/winch_rescue/HANDS.md:17 | \| Crank: handle, arm \| 25 / 19 \| 41 \| root of the handle \| white ring \| |
|  |  | testkit/tools/enter_words.js:227 | "I let go of the crank" |
| `wi_deep` | Question: Put the ruler at a wheel. Is it deeper than 2.5 cm in the sand? | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | wiggles the cart 2.5 cm into the sand, no |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | Measures with the ruler |
| `wi_deepy` | Answer: Too deep. Lift it out, new sand, only 2.5 cm | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | The crank or the knuckles hit the sand: the cart sits too |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | wiggles the cart 2.5 cm into the sand, no |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | deeper. Scoops a groove under the handle, |
|  |  | docs/next_version/winch_rescue/HANDS.md:53 | So the cart may sink 2.5 cm at most, not to its axles. |
| `wi_deepn` | Answer: Then the groove is missing or too short | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | deeper. Scoops a groove under the handle, |
|  |  | docs/next_version/winch_rescue/HANDS.md:53 | the handle comes down to 28 mm above the wheels' foot |
| `wi_25` | Answer: With the winch: 2.5 cm, never to the axles | docs/next_version/winch_rescue/README.md:52 | the cart sinks only 2.5 cm, not to its axles. |
|  |  | docs/next_version/winch_rescue/README.md:52 | the crank's handle dips 20 mm into the sand |
|  |  | docs/next_version/which_ground/SAND_DAY.pdf page 5 | dug in to the axles, as on page 1 |
| `wi_5` | Answer: Stop. That is a result | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | STOP at 5 kg on the scale. |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | (Pull 0: 2.5 kg.) |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | it tips at about 6 kg on hard ground |
|  |  | docs/safety/SMALL_TESTS_CARD.md:32 | \| Hand winch on a cart \| **5 kg** |
|  |  | docs/safety/SMALL_TESTS_CARD.md:7 | Stopping is a result. |
| `wi_pau` | Question: Does the scale show 3 kg or less? | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | only up to 3 kg, above that no pencil. |
|  |  | docs/safety/SMALL_TESTS_CARD.md:32 | pencil holds the crank only up to **3 kg** |
| `wi_pauy` | Answer: Arm level to the back, B brings the pencil | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | holds the arm level to the back. |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | walks round behind A, pencil in, hand away. |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | Never let it run into the pencil, it snaps. |
| `wi_paun` | Answer: No pencil. Turn back until the line is loose | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | crank slowly back until the line is |
|  |  | docs/next_version/winch_rescue/HANDS.md:11 | \| **Pencil** \| not allowed \| **4.6**, laid on slowly. |
| `wi_pen` | Answer: The pencil is only for a pause, never a brake | docs/next_version/winch_rescue/HANDS.md:11 | A running crank snaps it at once |
|  |  | docs/next_version/winch_rescue/HANDS.md:11 | wood creaks, pencil bends. Take a new one after every day |
|  |  | docs/next_version/winch_rescue/README.md:23 | It meets the winch's wall only when the arm points level to the back |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | The pencil, for a pause only. |
| `wi_tip` | Question: Are all three bags tied down, two of them at the back? | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | Tie all three |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | if all slide 2 cm, the cart tips at 5 kg and not at 6.3. |
| `wi_tipy` | Answer: It lifted: this pull is over. Write lifts | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | Also when a rear wheel lifts, the anchor moves or plastic turns white. |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | The line leaves at the BOTTOM of the drum |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | get light (from about 2.5 kg) |
| `wi_tipn` | Answer: Tie all three. Two at the back | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | Tie all three |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | Lighter? Do not start, it tips too early. |
|  |  | testkit/tools/enter_words.js:225 | Cart, winch and three sand bags, all tied down, two at the back: 3 kg together. |
| `wi_anc` | Question: Is the stick 2 cm thick, 20 cm deep, and did it stand upright before the pull? | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | a stick 2 cm thick, 20 cm deep. |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | hammers |
| `wi_ancy` | Answer: Stop this try, measure how far it slipped | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | the anchor moves or plastic turns white |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | in, or a second stick behind it |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | the anchor slipped less than 10 cm |
| `wi_ancn` | Answer: Set it again in fresh sand | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | presses the stick in until it stands, then |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | hands off, 1 m away, checks: upright? |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | a stick 2 cm thick, 20 cm deep. |
| `wi_col` | Question: Line loose. One finger lightly on the orange collar: does the drum come along when you crank? | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | Crank slowly: down at the front, up at the back. |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | The finger on the orange collar only until it takes |
| `wi_coly` | Answer: Right. But finger off before the line is tight | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | the drum along, while the line is still LOOSE. Line tight: no finger near it. |
| `wi_coln` | Answer: The collar sticks. Clean it | docs/next_version/winch_rescue/HANDS.md:41 | must run down by its own weight. Else turn it to and fro with some candle wax |
|  |  | docs/next_version/winch_rescue/HANDS.md:15 | the crank jumps, the drum stands |
| `wi_free` | Answer: Turn the crank a bit backward. Then the drum is free | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | turns the crank backward: the drum is free |
|  |  | docs/next_version/winch_rescue/HANDS.md:44 | hold the shaft upright, collar and drum must slide by themselves. |
|  |  | docs/next_version/winch_rescue/HANDS.md:40 | it must turn **by itself**. Else sand the shaft |
| `wi_low` | Answer: Keep it out of the sand while it is loose | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | brushes the sand off the line, lets go, steps |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | back, says HANDS OFF |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | lays the lid |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 1 | cloth over |
| `wi_0` | Answer: Then your hand pushes the cart. Practise this | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | Pull 0: the cart must stay, else your hand pushes it. |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | (Pull 0: 2.5 kg.) |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | beside the kilos. |
| `wi_mark` | Answer: Stop. Too little line on the drum | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | from its knot: the mark never leaves the drum. |
|  |  | docs/next_version/winch_rescue/HANDS.md:25 | The drum has one sharp place: the 2 mm hole where the line goes in. |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | Anchor 1.5 m in front |
| `wi_scr` | Answer: Tighten the one screw, not hard | docs/next_version/winch_rescue/HANDS.md:21 | it only keeps the crank from sliding off. |
|  |  | docs/next_version/winch_rescue/HANDS.md:21 | Tighten, not harder than two fingers on a short key. |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | Short crank on until its hole shows the shaft's hole |
| `wi_wh` | Answer: Stop. That part is finished | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | plastic turns white. |
|  |  | docs/next_version/winch_rescue/HANDS.md:50 | **Take the crank off when you carry the winch,** |
|  |  | docs/next_version/winch_rescue/HANDS.md:14 | a gap opens at the front wall |
|  |  | docs/next_version/winch_rescue/HANDS.md:12 | flat place, knocking when it rolls |
| `wi_out` | Answer: Write it down. It counts | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | Pull, wheels free |
|  |  | docs/next_version/winch_rescue/WINCH_RESCUE.pdf page 2 | when it comes out (40 cm) in 4 of 5 tries and the anchor slipped less than 10 cm |
| `ss_two` | Answer: First morning the cart, second the scoop and the ribs | docs/next_version/test_days/SAND_DAY_PLAN.md:7 | \| **Morning 1** \| Only the cart, **turned by the helper**: 6 rounds, and locked as first and last pull, **8 pulls**. |
|  |  | docs/next_version/test_days/SAND_DAY_PLAN.md:9 | 5 rounds, **10 pulls**. Then the ribs, **5 pairs of short drives** |
|  |  | docs/next_version/which_ground/SAND_DAY.pdf page 5 | another morning has other sand |
|  |  | docs/next_version/test_days/SAND_DAY_PLAN.md:9 | One of them not printed? Do the other |
| `ss_half` | Answer: Half speed: 11 to 1 o'clock while the cart comes 10 cm | docs/next_version/which_ground/SAND_DAY.md:104 | **Half speed: for another day, not in the 8 pulls** |
|  |  | docs/next_version/which_ground/SAND_DAY.md:104 | from 11 to 1 o'clock, while the cart is pulled 10 cm in 10 seconds |
|  |  | docs/next_version/which_ground/SAND_DAY.md:105 | the highest up to 4 cm, and the highest up to 10 cm |
|  |  | docs/next_version/which_ground/SAND_DAY.md:107 | Stop at 6 kg: write 6 |
| `ss_brk` | Answer: Stop the scoop rounds. Go on with the ribs | docs/next_version/test_days/SAND_DAY_PLAN.md:51 | **Scoop broken? No more rounds, only the ribs.** |
|  |  | docs/next_version/test_days/SAND_DAY_PLAN.md:50 | Scoop: all five. |
| `om_s` | Red page: Black clip away. Then the battery out | docs/build/one_motor/ONE_MOTOR.pdf page 2 | Take it away: it stops. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 1 | out before a hand goes to the motor or the dart. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 1 | two bare ends never touch |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | The tail goes up and over the nose and lands on the other |
| `om_hum` | Question: Dart test: is it the second time that it stood still or went over your stop number? | docs/build/one_motor/ONE_MOTOR.pdf page 2 | Let go at once when the leg stands still for one second, or the mA stay above your stop number for one second. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | A blocked motor can round off the small six-sided piece. |
| `om_hum1` | Answer: Find what holds the leg. Then one more try | docs/build/one_motor/ONE_MOTOR.pdf page 2 | tape both drills to the body, not over the leg |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | Dart on its back on the floor, 40 cm free all round. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | Stands still twice? Finished for today, that is a result. |
| `om_hum2` | Answer: Finished for today. That is a result | docs/build/one_motor/ONE_MOTOR.pdf page 2 | Stands still twice? Finished for today, that is a result. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 1 | 82 g goes past level in 3 of 3 tries. |
| `om_rev` | Answer: Swap the two clips | docs/build/one_motor/ONE_MOTOR.pdf page 2 | Take the clip away at once, battery out, swap the clips. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | The leg must lift off the |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | stop 1 cm before the leg touches the tail |
| `om_half` | Question: Is half a metre of loose cable beside the dart, with no pull on it? | docs/build/one_motor/ONE_MOTOR.pdf page 2 | lay half a metre of loose cable in a wide bow beside the dart, never under the leg, no pull |
| `om_halfy` | Answer: Try again, clip on until it lies on its belly | docs/build/one_motor/ONE_MOTOR.pdf page 2 | Let go when the dart lies on its belly. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | We expect 4 to 5 seconds (over 6: a weak motor) |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | yes. In very soft sand it does not get over. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | yes every time on floor, carpet and short grass. |
| `om_cab` | Answer: Cable free, wide bow, taped at the tail | docs/build/one_motor/ONE_MOTOR.pdf page 2 | so that a pull never reaches the motor |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | The tail goes up and over the nose and lands on the other |
| `om_hex` | Answer: The six-sided piece slips on the shaft | docs/build/one_motor/ONE_MOTOR.pdf page 2 | one breaks first, and the plate has two spares. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | Rock the leg until each six-sided piece slips onto the shaft. |
| `om_no` | Question: Battery out, motor tabs free. Do both thin wires beep from their clip end to the motor tab? | firmware/dart/WIRING.md:120 | read about 20 to 60 ohms |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | solder on two thin wires |
| `om_noy` | Answer: The motor is good. Look at the power | docs/build/one_motor/ONE_MOTOR.pdf page 1 | through its 10 A fuse, set to 8.0 V |
| `om_non` | Answer: A solder joint at the motor came off | docs/build/one_motor/ONE_MOTOR.pdf page 2 | Cut both tabs to 2 mm, bend them flat, solder on two thin wires |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 4 | Under 3 seconds each. Pull gently on each wire. |
| `om_hot` | Answer: Battery stays out. Find where the bare ends touched | docs/build/one_motor/ONE_MOTOR.pdf page 1 | the fuse is too big to protect thin wires, they get hot at once |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | a hot motor |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 1 | Something gets warm or smells: battery |
| `om_wob` | Answer: Stop and look before the next try | docs/build/one_motor/ONE_MOTOR.pdf page 2 | a white line in the plastic |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | After every 5 tries: does the leg wobble more than before? |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | one breaks first, and the plate has two spares. |
| `om_side` | Answer: Known. Do not count it | docs/build/one_motor/ONE_MOTOR.pdf page 2 | From its side it often does not get up: do not count that. |
|  |  | docs/build/one_motor/README.md:18 | \| Lying on its side \| gets up 1 time in 3 \| |
| `om_fit` | Answer: Stop. Do not cut the shaft | docs/build/one_motor/ONE_MOTOR.pdf page 2 | Hang it in the motor gauge first: it does not fit? Stop, photo. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | This cannot be undone |
| `om_bag` | Question: Is everything right with the bag, and does it still not go above level? | docs/build/one_motor/ONE_MOTOR.pdf page 1 | 82 g. Hang it in |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 1 | 10 cm from the middle |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 1 | three more tries, and all three must go up. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 1 | Stands still for one second: take the clip away. |
| `om_bagy` | Answer: STOP. Cut nothing. That is a real result | docs/build/one_motor/ONE_MOTOR.pdf page 1 | STOP: two or more fail. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 1 | Cut nothing. Write down the most grams |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 1 | 214 g is only for knowing. We expect that it just does not go up. |
| `om_bagn` | Answer: Put it right, then three tries | docs/build/one_motor/ONE_MOTOR.pdf page 1 | string included: 82 g |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 1 | never turn its shaft by hand, not even to try it. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 1 | Lift until the arm is above level, stop. |
| `om_arm` | Answer: Flat on flat, no hammer | docs/build/one_motor/ONE_MOTOR.pdf page 1 | The arm slides on, flat on flat. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 1 | Too tight: scrape the hole, no hammer. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 1 | 35 minutes, 17 g |
| `om_num` | Answer: The mA when the arm with 82 g is level | docs/build/one_motor/ONE_MOTOR.pdf page 1 | Its mA at level is your stop number |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | or the mA stay above your stop number for one second |
|  |  | docs/build/one_motor/README.md:39 | \| **82 g** \| **0.08 N m, the go line:** |
| `om_cut` | Answer: Measure it. Do not build it in yet | docs/build/one_motor/ONE_MOTOR.pdf page 2 | Cut both shaft ends: 4.5 mm stay on each side. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | The other one keeps its long shaft for ever. |
|  |  | docs/build/one_motor/ONE_MOTOR.pdf page 2 | This cannot be undone |
| `pd_1` | Answer: One sheet knows every launcher print | docs/next_version/faster_print/doctor/PRINT_DOCTOR.pdf page 1 | Print doctor for the launcher |
|  |  | docs/next_version/faster_print/doctor/PRINT_DOCTOR.pdf page 1 | look after 20 minutes, 1 hour, 2 hours |
|  |  | docs/next_version/faster_print/doctor/PRINT_DOCTOR.pdf page 1 | What you can save |
| `ss_st` | Answer: Write stone. Then pull again | docs/next_version/test_days/SAND_DAY_PLAN.md:51 | Stone, broke: cart, this pull again; scoop, the whole round. |
|  |  | docs/next_version/which_ground/SAND_DAY.pdf page 1 | s = stone |
| `r1_cell` | Answer: No. Never a real cell in the open box | kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf page 1 | NO REAL CELL in this open box. |
|  |  | kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf page 1 | No dummy printed? Leave part 1 out. |
|  |  | docs/report/after_the_drill_test/PLAN_YES.md:19 | No battery cell ever goes into the plastic dart |
| `r1_gap` | Answer: Push once more, then measure the gap | kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf page 1 | the flat end touches the wall. A gap? Tell me how wide it is. |
|  |  | kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf page 1 | end, its two legs to the wall. |
| `r1_spr` | Answer: A slip of card under the two legs of the soft bridge | kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf page 1 | you push the dummy 0.5 mm to the button end and it comes back by |
|  |  | kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf page 1 | Loose? A slip of card under the bridge's two legs, |
| `r1_ring` | Answer: The button must stand a little above the ring | kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf page 1 | lay a strip of card on the button (nothing metal), you see light |
|  |  | kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf page 1 | the button stands through the hole and a little above the ring: |
| `r1_key` | Answer: A few strokes with the file, on the flat side | kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf page 1 | Tight? A few strokes with a file on the flat side of the |
|  |  | kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf page 1 | opening has a slot beside the small socket. |
| `r1_wide` | Answer: Stop. Do not use this key | kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf page 1 | in. Only with the NEW cover: on the old one it can get in. It goes in |
|  |  | kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf page 1 | there? Do not use it, tell me. |
| `r1_nose` | Answer: A little is right, up to one millimetre | kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf page 1 | the nose snaps on as before, and you can not push the knob in |
|  |  | kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf page 1 | more than a millimetre. |
| `r1_mix` | Answer: No. Old and new do not mix | kedge/pack_v39/KEDGE_round11_what_changed.pdf page 1 | drills do not fit the old body. |
|  |  | kedge/pack_v39/KEDGE_round11_what_changed.pdf page 1 | One more slot beside the small socket. |
|  |  | kedge/pack_v39/KEDGE_round11_what_changed.pdf page 1 | All motors, boards, screws, inserts and nuts. |
| `sp_off` | Answer: The kilos of this pull are lost. The whole round again | docs/next_version/test_days/GARDEN_DAY.md:62 | the kilos of this pull are lost. Cord slack, scale on, wait for 0.0. |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:62 | Switch it on last. |
| `sp_num` | Answer: New slips, new places, the same order | docs/next_version/test_days/GARDEN_DAY.md:66 | new slips, new places, the same order, "void" at the old one. It is called 16, then 17, on day two 18, then 19. |
| `sp_1ph` | Answer: The phone films. The helper counts aloud | docs/next_version/test_days/GARDEN_DAY.md:27 | It films. The helper counts aloud "one and two and", tried against a clock before. |
| `sp_one` | Answer: No pulls today | docs/next_version/test_days/GARDEN_DAY.md:28 | No pulls today. Alone you can do the jar, the twigs, the slips and the water. |
| `sp_late` | Answer: After 9:15 no new round | docs/next_version/test_days/GARDEN_DAY.md:67 | Start no new round. Half a day is fine: three rounds today, the others on another morning. Never split a round. |
| `hc_s` | Red page: USB cable out. ON plug out. No other battery | firmware/dart/harness_check/HARNESS_CHECK.pdf page 1 | ON plug out, bench battery away, USB out. |
|  |  | firmware/dart/harness_check/HARNESS_CHECK.pdf page 1 | USB out, repair the top one only |
| `hc_look` | Answer: Repair only the top one, then test again | firmware/dart/harness_check/HARNESS_CHECK.pdf page 1 | LOOK HERE: USB out, repair the top one only, test again. |
|  |  | firmware/dart/harness_check/HARNESS_CHECK.pdf page 1 | this wire: solder both ends again |
|  |  | firmware/dart/harness_check/HARNESS_CHECK.pdf page 1 | wires, blue 29 and green 31: |
| `hc_ny` | Answer: Nothing to do yet | firmware/dart/harness_check/HARNESS_CHECK.pdf page 1 | not yet: comes by itself after another |
|  |  | firmware/dart/harness_check/HARNESS_CHECK.pdf page 1 | first black 14, then test again |
| `hc_stop` | Answer: USB out at once. Then read the sentence | firmware/dart/harness_check/harness_check/check_logic.h:141 | STOP. THE BATTERY IS ON. ON plug out, bench battery out, USB out. |
|  |  | firmware/dart/harness_check/harness_check/check_logic.h:140 | the diode is the wrong way round. Its stripe belongs to the XIAO |
|  |  | firmware/dart/harness_check/HARNESS_CHECK.pdf page 1 | that test first, really. It cannot see the motor supply then. |
| `hc_hot` | Answer: USB out at once. There is a short | firmware/dart/harness_check/HARNESS_CHECK.pdf page 2 | USB out at once. That is a short on 5V or 3V3: the four beeps again |
|  |  | docs/build/ELECTRONICS_BENCH.pdf page 3 | to touch within one minute is not: cable out, stop for today, take a photo. |
| `hc_beep` | Answer: No USB until it is right | firmware/dart/harness_check/HARNESS_CHECK.pdf page 1 | silent, a short |
|  |  | firmware/dart/harness_check/HARNESS_CHECK.pdf page 1 | 5 volts would kill that pin |
|  |  | firmware/dart/harness_check/HARNESS_CHECK.pdf page 1 | wrong way round it can burst: |
| `hc_d10` | Answer: Try it on the bare board | firmware/dart/harness_check/HARNESS_CHECK.pdf page 2 | try the bare board. Says the same: the program does not work on this |
|  |  | firmware/dart/harness_check/HARNESS_CHECK.pdf page 2 | board. Believe nothing it says, send the text |
| `hc_tilt` | Answer: Beep four wires from board to board | firmware/dart/harness_check/HARNESS_CHECK.pdf page 2 | it can not always tell which one: beep 26, 28, 30 and 32 from board to board |
| `hc_bare` | Answer: Stop here and send the text | firmware/dart/harness_check/HARNESS_CHECK.pdf page 1 | wires, blue 29 and green 31: |
|  |  | firmware/dart/harness_check/HARNESS_CHECK.pdf page 1 | Anything else: stop, send the text. |
| `hc_ok` | Answer: Not yet. That is only one half | firmware/dart/harness_check/HARNESS_CHECK.pdf page 2 | nothing wrong that it can see. The meter list is the other half. |
|  |  | firmware/dart/harness_check/HARNESS_CHECK.pdf page 2 | 8.0, no minus sign. |
|  |  | firmware/dart/harness_check/HARNESS_CHECK.pdf page 2 | No battery before both halves are ticked. |
|  |  | firmware/dart/harness_check/HARNESS_CHECK.pdf page 1 | Then load the dart |
| `fb_s` | Red page: Cells cold? Then pull the ON plug | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | Then nobody reaches for the plug: everybody out, door closed, 000. |
|  |  | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | pulling it breaks |
|  |  | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | has a phone to call 000 |
| `fb_mv` | Answer: A motor wire sits on a wrong point | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | a motor wire on a wrong pad |
|  |  | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | do the wire check again |
| `fb_dk` | Answer: The battery board sleeps, or a contact is open | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | the battery board sleeps, or a |
|  |  | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | wake it, step D14. Tape over pins 2 and 3 first. |
|  |  | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | No metal tool in the bay. |
| `fb_bl` | Answer: A contact opens for a moment | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | a contact opens for a moment: |
|  |  | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | press the plug home by hand, the rear cell with the wooden |
|  |  | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | Not cured: do not fly it |
|  |  | firmware/dart/power/POWER.md:11 | nothing needs to be bought and no wire changes |
|  |  | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:7 | a **soft bridge** behind the rear metal plate pushes it after them |
| `fb_rl` | Answer: Up to 0.2 volts less is right | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | 0 to 0.2 V lower than the meter said |
|  |  | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | a weak contact |
|  |  | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | meter again, then look at the contacts |
| `fb_ms` | Answer: A thin sensor wire | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | a sensor wire is loose or off |
|  |  | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | wires 25 to 32 |
| `fb_key` | Answer: The motor wire is open, or its small board sleeps | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | a motor wire is off, or its board |
|  |  | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | wires 23, 24, 39 to 42 |
| `fb_na` | Answer: Join the WiFi KEDGE again | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | It says no internet: stay. |
|  |  | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | the page says NO ANSWER. Cells still cold. |
| `fb_lo` | Answer: The cells are empty. Nothing is broken | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | cells empty, nothing is broken |
|  |  | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | (7.4 to 8.4) |
| `fb_warm` | Question: Look, do not touch. Is the cell hot, or does it hiss, smell, smoke or get bigger? | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | Hot, hissing or smelling: do not touch, |
| `fb_warmn` | Answer: Out with it, with a wooden stick, onto concrete | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | Only warm: out, onto concrete, with the wooden stick. |
|  |  | firmware/dart/power/FIRST_TEN_MINUTES.pdf page 1 | first, tape over its button at once, then cell 1. |
| `wd_dig` | Question: Is it long grass that moves in the wind? | docs/review/attack_smart_rover/WEBCAM_PAGE.md:25 | **DIGGING IN** on long grass in wind |
| `wd_grass` | Answer: Stop and look at a wheel | docs/review/attack_smart_rover/WEBCAM_PAGE.md:25 | Stop and look at a wheel. |
|  |  | docs/review/attack_smart_rover/WEBCAM_PAGE.md:25 | The grass moves, not the rover. |
| `wd_sand` | Answer: Believe it. Stop the wheels at once | docs/review/attack_smart_rover/WEBCAM_PAGE.md:24 | Believe it. **Stop the wheels at once.** Then look, then drive back the way you came |
| `wd_st` | Answer: Wheels off | docs/review/attack_smart_rover/WEBCAM_PAGE.md:28 | Stop. More turning only digs deeper |
| `wd_ct` | Answer: Stop. The camera cannot see the ground | docs/review/attack_smart_rover/WEBCAM_PAGE.md:27 | Stop. Clean the lens, more light, wait |
|  |  | docs/review/attack_smart_rover/WEBCAM_PAGE.md:12 | as long as you can see the ground |
| `wd_no` | Answer: That can happen | docs/review/attack_smart_rover/WEBCAM_PAGE.md:26 | Proves nothing. If a rover digs in within 1.5 seconds, the warning comes too late |
|  |  | docs/review/attack_smart_rover/WEBCAM_PAGE.md:32 | stop the wheels as soon as the rover slows down |
| `wd_sp` | Answer: Measure height and angle, type them in | docs/review/attack_smart_rover/WEBCAM_PAGE.md:11 | 10 degrees wrong, and the speed on the screen is 0.7 or 1.6 times the real one. The warning still works then. |
| `wd_mt` | Answer: 40 cm high, looking forward, 10 degrees down | docs/review/attack_smart_rover/WEBCAM_PAGE.md:9 | **About 40 cm above the ground, looking forward and 10 degrees down.** |
|  |  | docs/review/attack_smart_rover/WEBCAM_PAGE.md:10 | it must not swing |
|  |  | docs/review/attack_smart_rover/WEBCAM_PAGE.md:9 | at 25 cm and 30 degrees the program was blind half of the time |
| `wd_test` | Answer: Do not trust it today | docs/review/attack_smart_rover/WEBCAM_PAGE.md:17 | Drive 20 seconds on firm ground: the screen must say **MOVING** all the time. |
|  |  | docs/review/attack_smart_rover/WEBCAM_PAGE.md:18 | Do not trust it today. |
| `ev_d0` | Question: Is a motor already inside the dart? | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:263 | **Do not swing them by hand any more, that breaks the gears.** |
| `ev_g0` | Question: Is a motor already inside the dart? | kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md:263 | **Do not swing them by hand any more, that breaks the gears.** |
| `alike` | Answer: Two things look alike: mark these six today | docs/review/attack_dart11/LOOK_ALIKES.md:9 | **Plastic dart body / strong black body** |
|  |  | docs/review/attack_dart11/LOOK_ALIKES.md:9 | every part of one fits the other |
|  |  | docs/review/attack_dart11/LOOK_ALIKES.md:10 | **ON plug's socket (2 pins) / charge socket (3 pins)** |
|  |  | docs/review/attack_dart11/LOOK_ALIKES.md:11 | dummy is printed plastic, light (10 g) |
|  |  | docs/review/attack_dart11/LOOK_ALIKES.md:12 | **Small converter set to 8.0 V / the dart's one set to 5.04 V** |
|  |  | docs/review/attack_dart11/LOOK_ALIKES.md:12 | 8 V on the 5 V line kills the small computer |
|  |  | docs/review/attack_dart11/LOOK_ALIKES.md:13 | plain yoke at its limit already with one spring: can break while drawn |
|  |  | docs/review/attack_dart11/LOOK_ALIKES.md:13 | pen: a big S on each black one. |
|  |  | docs/review/attack_dart11/LOOK_ALIKES.md:14 | round cells overcharged, fire |
|  |  | docs/review/attack_dart11/LOOK_ALIKES.md:14 | read aloud by the second person |
| `rp_stop` | Answer: The print stopped before the end | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | a print that stops before leaves nothing whole |
|  |  | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | The small plate is whole after 45 |
|  |  | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | Print only what is missing: open the file again, click each piece you do not need, press Delete, slice. |
|  |  | docs/safety/SAFE_THIS_WEEK.md:9 | **Somebody is at home and awake until the print ends.** Big plates start at 7 in the morning. |
| `sd_no` | Answer: Did not go in? First check the direction | testkit/tools/enter_words.js:305 | In mm along the drill. Not in at all is 0. |
|  |  | docs/report/after_the_drill_test/PLAN_NO.md:11 | right way round (two dents: right, one dent: left)? Point not broken? Then the other drill, in a second place. |
|  |  | docs/report/after_the_drill_test/PLAN_NO.md:11 | **At 1 kg: 5 tries beside the bed, 5 in it.** |
|  |  | docs/next_version/dry_ground/DRY_GROUND.md:23 | Too dry to say. Water one spot (one can, two evenings before) and try again. |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:39 | Never push harder than 1 kg. |
|  |  | docs/report/after_the_drill_test/PLAN_NO.md:22 | **the strong black dart parts** |
|  |  | docs/report/after_the_drill_test/PLAN_NO.md:23 | **all launcher plates, also the key test:** |
|  |  | docs/next_version/drill_bite/BITE_TEST.md:5 | No cable plans yet: at 5 cm stop, that is enough and a yes. |
| `sup_br` | Answer: That happens. Keep both bits | docs/build/dart_one_evening/DART_ONE_EVENING.pdf page 2 | tape over the lid, build on |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 5 | If something snaps, keep the piece and photograph the broken face. |
|  |  | docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf page 3 | most breaks need no new print. |
|  |  | kedge/pack_v37/KEDGE_v37_after_the_print.pdf page 2 | its wide ends are only 2 mm thick, snap supports off sideways |
| `no_scale` | Answer: What works without a scale | docs/next_version/drill_bite/BITE_TEST.md:5 | one drill, a kitchen scale |
|  |  | docs/next_version/faster_print/print_these_next/sheets/PULL_WITHOUT_A_SCALE.pdf page 1 | Pull on the middle of a stick and it bends |
|  |  | docs/next_version/faster_print/print_these_next/sheets/PULL_WITHOUT_A_SCALE.pdf page 1 | 30 minutes to build, 30 to mark. |
| `no_adult` | Answer: Stop now. No pull and no dig without the adult | docs/next_version/test_days/GARDEN_DAY.md:28 | **Only one person came?** No pulls today. |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:74 | do the whole round again with a new number. **Both rounds go to the reader.** |
| `sp_lb` | Answer: lb is fine. Stop at 33 lb | docs/next_version/anchor_tests/GARDEN_PULL_TEST.md:25 | hang up 2 litres of water in a bag, it should show about 2.0 kg |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:71 | **One pull: at 15 kg** |
| `sp_nof` | Answer: This pull has no number. Do the whole round again | docs/next_version/test_days/GARDEN_DAY.md:62 | the kilos of this pull are lost. |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:62 | Write "scale" and do the whole round again. |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:49 | Plays the film: can you read every number? The slip and the ruler too? |
| `sp_half` | Answer: Cord off, glove on. Dig out every bit | docs/next_version/test_days/GARDEN_DAY.md:65 | **A piece breaks:** cord slack, write "broke", dig out every bit, photo. |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:65 | No spare left: the day ends here. |
|  |  | docs/safety/SMALL_TESTS_CARD.md:50 | fill every hole, take every piece of plastic home |
| `nb` | Answer: Cord slack. They stay 3 m away. Then tell them | docs/next_version/test_days/GARDEN_DAY.md:75 | everybody else 3 m away |
|  |  | docs/next_version/test_days/GARDEN_DAY.md:72 | or when strangers or children walk in |
| `f_zip` | Answer: Unpack the zip first, then open the file inside | base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf page 1 | Drag the file onto the window of Bambu Studio. If it asks what to do, choose Open as |
| `f_white` | Answer: Wait ten seconds. Then load it once more | scripts/copy_note.html:1 | This copy may not work here. Use the link from the chat, or a laptop. |
|  |  | docs/build/fix_it/README.md:61 | a page that is already open keeps working |
| `f_num` | Answer: Type nothing. Close the page, open the same link again | testkit/tests/STORED_INPUT.md:3 | `localStorage` sometimes answers "empty" for a whole visit, although the numbers are there. |
|  |  | docs/next_version/anchor_tests/results/HOW_TO.md:13 | **Send all results** (or **Save all results as a file**) when you are done: one tap, one text file with everything. Send it to yourself. |
| `f_tick` | Answer: The page asks you: What is done already? | docs/build/today_page/remember.js:53 | What is done already? |
|  |  | docs/build/today_page/remember.js:33 | It begins with TODAY PAGE. |
| `la_27` | Answer: The drill first | docs/build/started_late/STARTED_LATE.md:7 | Thursday's row of page 1 today, all of it. Then page 1 day by day. |
|  |  | docs/build/started_late/STARTED_LATE.md:7 | Diamond. Conrad: write the letter today. It still fits in about 54 of 100 cases |
| `la_30` | Answer: The one that is allowed first | docs/build/started_late/STARTED_LATE.md:8 | Drill, red screw, dart, film, text. Then sand or garden. |
|  |  | docs/build/started_late/STARTED_LATE.md:8 | Diamond. Conrad hardly: 5 to 15 of 100 |
| `la_2` | Answer: The red screw as soon as the cable plans are there | docs/build/started_late/STARTED_LATE.md:9 | Drill, dart, film, text. |
|  |  | docs/build/started_late/STARTED_LATE.md:9 | Diamond with two tests |
| `la_5` | Answer: The red screw only when film and text are safe | docs/build/started_late/STARTED_LATE.md:9 | Drill, dart, film, text. |
|  |  | docs/build/started_late/STARTED_LATE.md:10 | Diamond with one test or two |
| `la_8` | Answer: One test, told well | docs/build/started_late/STARTED_LATE.md:11 | Drill today or tomorrow. Film, text. Of the dart only the leg, with tape. |
|  |  | docs/build/started_late/STARTED_LATE.md:11 | Diamond with one test. About 73 of 100 get it done |
| `la_two` | Answer: No third thing | docs/build/started_late/STARTED_LATE.md:12 | First: page 4, all lines, film two tries. Second: write, open the account, hand in. |
|  |  | docs/build/started_late/STARTED_LATE.md:12 | Diamond, small: one test, one clip |
| `la_adult` | Answer: One piece | docs/build/started_late/STARTED_LATE.md:13 | Drill done, plans there: loose page "One hour". |
|  |  | docs/build/started_late/STARTED_LATE.md:13 | One small test more |
| `la_plans` | Answer: No adult, no garden and no sand | docs/build/started_late/STARTED_LATE.md:14 | Drill and red screw after 4 pm, with an adult. |
|  |  | docs/build/started_late/STARTED_LATE.md:9 | Diamond with two tests |
| `la_print` | Answer: Nothing deeper than 5 cm | docs/build/started_late/STARTED_LATE.md:15 | Drill, at most 5 cm deep: enough for a yes. The dart, film, text. |
|  |  | docs/build/started_late/STARTED_LATE.md:10 | Diamond with one test |
| `one_h` | Answer: One hour: one piece, five to seven pulls | docs/next_version/anchor_tests/ONE_HOUR.pdf page 1 | Two things first: an adult has the plans of cables and pipes (byda.com.au), and the drill test of the thin folder, page 4, is done. |
|  |  | docs/next_version/anchor_tests/ONE_HOUR.pdf page 1 | No hammer, no cord, no pull without the adult |
|  |  | docs/next_version/anchor_tests/ONE_HOUR.pdf page 1 | Mark 10 places with twigs, 2 rows, 40 cm apart |
|  |  | docs/next_version/anchor_tests/ONE_HOUR.pdf page 1 | dark and moist down to 15 cm? |
|  |  | docs/next_version/anchor_tests/ONE_HOUR.pdf page 1 | about 7 minutes each |
|  |  | docs/next_version/anchor_tests/ONE_HOUR.pdf page 1 | Stop at 15 kg |
|  |  | docs/next_version/anchor_tests/ONE_HOUR.pdf page 1 | Begin no new pull. |
|  |  | docs/next_version/anchor_tests/ONE_HOUR.pdf page 1 | At least five good pulls, else no answer. |
|  |  | docs/next_version/anchor_tests/ONE_HOUR.pdf page 1 | How many kg does ONE piece hold |
|  |  | docs/next_version/anchor_tests/ONE_HOUR.pdf page 1 | Nobody in line with the cord |
| `pr_a` | Answer: Press once more, right after the try | docs/next_version/hand_or_thing/PRESS_AFTER.pdf page 1 | Only for the two lines "150 g, leaning" and "150 g, flat". |
|  |  | docs/next_version/hand_or_thing/PRESS_AFTER.pdf page 1 | leave the drill in the ground. Take the spare drill, set its point on the cardboard, other hand away. Eyes shut, press as hard as you pushed just now. Somebody else reads the grams |
|  |  | docs/next_version/hand_or_thing/PRESS_AFTER.pdf page 1 | A yes with 181 g or more does not count yet. |
|  |  | docs/next_version/hand_or_thing/PRESS_AFTER.pdf page 1 | Do that try again, 10 cm beside it |
|  |  | docs/next_version/hand_or_thing/PRESS_AFTER.pdf page 1 | write "no yes" |
|  |  | docs/next_version/hand_or_thing/PRESS_AFTER.pdf page 1 | Glasses on. No cable plans: still stop at 5 cm. |
| `sh_h` | Answer: Tie the leg first. Hold out the body | docs/build/dart_one_evening/SHOW_IT.pdf page 1 | One hair tie round the leg's wide end and both drills. A bit of eraser on each point. A folded towel on the table. |
|  |  | docs/build/dart_one_evening/SHOW_IT.pdf page 1 | Hold out the body first, belly down, flat into their palm. Drills and leg are for looking. |
|  |  | docs/build/dart_one_evening/SHOW_IT.pdf page 1 | Keep the points away from eyes, small children only look. |
|  |  | docs/build/dart_one_evening/SHOW_IT.pdf page 1 | Pick up every piece into a cup. White line or crack: put it away. |
|  |  | docs/build/dart_one_evening/SHOW_IT.pdf page 1 | Motors inside one day: nobody swings arms or leg by hand any more. |
|  |  | docs/build/dart_one_evening/SHOW_IT.pdf page 1 | Held with tape? Do not hand it out. |
| `lt_h` | Answer: A thread holds the leg. Does the dart fall onto its belly? | docs/build/one_motor/leg_table/LEG_TABLE.pdf page 1 | The plastic dart, built, no motor, no battery, soft nose off. |
|  |  | docs/build/one_motor/leg_table/LEG_TABLE.pdf page 1 | tape each drill flat to the body, not over the leg. The leg breaks at about 0.6 kg: never press on it. |
|  |  | docs/build/one_motor/leg_table/LEG_TABLE.pdf page 1 | a pen dot 15.6 cm from that end, a second one at 13.8 cm, a third at 12.1 cm. |
|  |  | docs/build/one_motor/leg_table/LEG_TABLE.pdf page 1 | Open the hand, do not push. |
|  |  | docs/build/one_motor/leg_table/LEG_TABLE.pdf page 1 | It falls? Stop, send the film |
|  |  | docs/build/one_motor/leg_table/LEG_TABLE.pdf page 1 | 8 or more B: the leg's shape does its part. Stop, done. 7 or fewer: ten tries with the third dot |
|  |  | docs/build/one_motor/leg_table/LEG_TABLE.pdf page 1 | Never say "it always gets up". |
| `ft_s` | Red page: One hand stays on the plug. Out is always right | firmware/dart/power/FIRST_TEN_SECONDS.pdf page 1 | Hot, hissing, smelling, smoking or getting bigger: do not touch it, do not carry it, everybody out, door closed, 000. |
|  |  | docs/build/thin/THIN_FOLDER.pdf page 1 | no motor with a battery, no battery in the dart |
|  |  | firmware/dart/power/FIRST_TEN_SECONDS.pdf page 1 | An adult is there, glasses on |
|  |  | firmware/dart/power/FIRST_TEN_SECONDS.pdf page 1 | First, always, alone. |
|  |  | firmware/dart/power/FIRST_TEN_SECONDS.pdf page 1 | red clip off, tape on it, then the black clip. |
|  |  | firmware/dart/power/FIRST_TEN_SECONDS.pdf page 1 | "Out" is always right. |
| `ft_n` | Answer: Plus and minus touch somewhere. Look for it without power | firmware/dart/power/FIRST_TEN_SECONDS.pdf page 1 | plus and minus joined on the motor supply or at the converter |
|  |  | firmware/dart/power/FIRST_TEN_SECONDS.pdf page 1 | power off: meter on beep, IN+ to IN-, VIN to GND at both drivers. Then the wire check, side 2 |
| `ft_p` | Answer: No second try tonight | firmware/dart/power/FIRST_TEN_SECONDS.pdf page 1 | red and black exchanged, at the clips or at the helper |
|  |  | firmware/dart/power/FIRST_TEN_SECONDS.pdf page 1 | which board smells? Do not use it again. Photo, ask. |
|  |  | firmware/dart/power/FIRST_TEN_SECONDS.pdf page 1 | No second try tonight |
| `ft_w` | Answer: Let it get cold. Then look for a hair of solder | firmware/dart/power/FIRST_TEN_SECONDS.pdf page 1 | a solder hair at this board |
|  |  | firmware/dart/power/FIRST_TEN_SECONDS.pdf page 1 | let it get cold. Magnifier, beep this board's holes to their neighbours |
| `ft_k` | Answer: The small computer gets no 5 volts | firmware/dart/power/FIRST_TEN_SECONDS.pdf page 1 | 5 volts do not reach the small computer |
|  |  | firmware/dart/power/FIRST_TEN_SECONDS.pdf page 1 | off. Wires 15, 16, 17, the diode's stripe |
