"""Other words for the faults, as people type them. Used only by the search box.
Key: the page a fault leads to, or (words of the button, page) when one page has several buttons. One entry = one thing somebody types."""
WORDS = {
    # five sheets of 24 December
    "one_h": ["only one hour", "adult has just an hour", "one hour in the garden", "short garden test"], "pr_a": ["pushed too hard", "was it my hand", "did i press too much", "how hard did i push"],
    "sh_h": ["friend wants to hold it", "show the dart", "can i hand it round", "teacher wants to touch it", "little brother wants to play with it"], "lt_h": ["leg test on the table", "does it fall on its belly", "does the leg work without a motor", "tip over test"],
    "ft_n": ["volts drop to zero at once", "number fell when i plugged in"], "ft_p": ["popped when i plugged it in", "bang when the power came on"], "ft_w": ["board gets hot after plugging in"], "ft_k": ["no kedge wifi after plugging in"],
    # late start
    "m_late": ["starting late", "started late", "only two days left", "not much time", "what can i still do", "is it too late", "begin in january", "no time left"], "la_print": ["printer broken", "my printer is dead", "cant print anything"], "la_adult": ["no adult in the morning", "parents work in the morning"], "la_plans": ["no cable plans", "byda didnt answer"], "la_two": ["only two mornings"],
    # danger
    "x_fire": ["fire", "on fire", "smoke", "smoking", "burning smell", "flames", "battery exploded", "battery is fat", "battery puffed up", "battery hissing", "melting"],
    ("The launcher is drawn and something is wrong", "x_drawn"): ["launcher stuck loaded", "loaded and wont shoot", "spring still loaded", "cant unload it", "cocked and stuck"],
    ("The sled stops half way", "x_drawn"): ["sled stuck halfway", "stuck in the middle", "stopped halfway", "sled jammed"],
    "x_run": ["motor wont stop", "it wont stop", "started by itself", "runs on its own", "motor went crazy", "cant turn it off"],
    "x_crank": ["crank heavy", "crank pulls back", "cant let go of the crank", "handle pushes back"],
    "x_slip": ["crank slipped", "let go of the crank", "handle spun back", "crank flew back", "lost the handle"],
    "x_caught": ["finger stuck", "finger caught", "hair caught", "sleeve caught", "hand is stuck", "trapped"],
    "x_dig": ["hit a pipe", "hit a cable", "gas smell", "smells like gas", "water coming out of the ground", "wire in the ground", "something metal in the ground"],
    "x_hurt": ["cut my hand", "bleeding", "blood", "injured", "hit in the eye", "something in my eye", "burnt my finger", "it hurts", "accident", "ambulance"],
    "x_spring": ["spring snapped", "spring broke", "spring flew off", "spring fell off"],
    "x_rope": ["rope tight cant get the dart out", "line under tension", "dart stuck in the ground"],
    # print
    "pl1": ["warped", "warping", "corner peeling up", "edges curling", "bent print", "not flat", "came off the plate"],
    "pf1": ["spaghetti", "stringy mess", "knocked over", "fell over printing", "printing in the air", "came loose while printing"],
    "m_fit": ["parts dont fit", "doesnt go in", "wont go together", "too big", "too small", "wont close"],
    "pg1": ["too tight", "too loose", "wont slide on", "hole too small"],
    "ps1": ["supports stuck", "cant remove supports", "support material"],
    "pb1": ["black filament bad", "carbon stringing", "ppa cf", "popping noise printing", "rough black print"],
    "pt1": ["tpu jam", "tpu stringing", "rubber filament stuck", "flexible filament"],
    "pw1": ["too light", "weighs less", "hollow", "not enough plastic", "infill missing"],
    "pi1": ["insert crooked", "brass thing", "threaded insert", "insert fell out", "soldering iron insert"],
    "pk1": ["screw keeps spinning", "screw wont tighten", "screw stripped", "stripped thread", "screw hole split", "just spinning screw"],
    "pn1": ["snapped", "broke off", "broken part", "piece broke", "cracked in half", "can i glue it"],
    "pz1": ["slicer warning", "yellow warning", "floating cantilever", "wrong print time", "bambu error"],
    # dart, electronics
    "f_lid": ["lid wont close", "top wont shut", "cap wont go on", "cover wont close", "cover doesnt fit"],
    "dk1": ["no light", "nothing comes on", "light is off", "led off", "dead", "no power", "wont turn on", "nothing happens when plugged in", "doesnt turn on"],
    "du1": ["usb not working", "usb not recognised", "no port", "com port missing", "mac doesnt see it", "not detected"],
    "dl1": ["upload failed", "arduino error", "wont upload", "compile error", "flash failed", "cant load the code"],
    "de1": ["serial monitor blank", "nothing in serial", "weird symbols serial", "no text"],
    "dw1": ["no wifi", "wifi not showing up", "cant see kedge", "cant find the network", "wifi missing"],
    "dg1": ["website doesnt load", "page wont load", "site not opening", "page keeps disconnecting", "192 168 4 1", "phone loses connection"],
    "di1": ["ina219", "current sensor missing"], "db1": ["bno085", "gyro missing", "tilt sensor missing", "imu missing"],
    "dx1": ["says upside down", "says its tipped over but it isnt", "wrong orientation", "thinks it is on its back"],
    "m_nomot": ["motor not moving", "motor not working", "motor dead", "motor doesnt spin", "drill not spinning", "drill doesnt turn"],
    "m_wrong": ["motor backwards", "spins the wrong way", "turns backwards", "wrong direction"],
    "ds1": ["motor stops early", "motor cuts out", "stops after a second"],
    "dr1": ["keeps restarting", "reboots", "resets when motor starts", "turns off when motor runs"],
    "sb1": ["battery warm", "battery hot", "battery heating up"], "sc1": ["wont charge", "not charging", "charger red", "charger error", "charger blinking", "charging problem"],
    "dv1": ["low battery", "battery empty", "battery flat", "battery dies fast", "voltage low"],
    "dh1": ["chip hot", "board hot", "xiao hot", "processor hot"], "sh1": ["something hot", "smells weird", "hot part", "burnt smell electronics"],
    "sz1": ["short circuit", "short", "beeps everywhere", "multimeter beeps"], "d51": ["5 volts wrong", "converter wrong voltage", "buck converter", "not 5v"],
    "m_word": ["error on the page", "error message dart", "fault code", "red text on the page", "capital letters error"],
    # dart, mechanics
    ("The leg is stuck", "ml1"): ["leg wont move", "leg jammed", "leg doesnt come out"], "mk1": ["leg loose", "leg flops", "leg floppy", "leg spins freely"],
    "mw1": ["drill crooked", "drill wobbly", "drill shaking", "drill bent"], "mo1": ["drill fell off", "drill comes off", "drill loose"], "mc1": ["drill hits the body", "drill scrapes", "drill rubbing"],
    "ma1": ["arm stuck", "arms wont open", "arm doesnt move", "arm wont fold"], "mh1": ["arm hanging", "arm lower than the other", "arm droops", "arms not even"],
    "mr1": ["rope stuck in the dart", "cable jammed", "rope wont go through", "string wont go through the hole", "rope jammed", "thread the rope", "tangled rope"], "mn1": ["nose fell off", "squishy tip drops off", "soft tip falls off", "tip cover off", "rubber nose loose"], "mt1": ["rattling", "loose bit inside", "makes a noise when shaken", "clicking noise"],
    # launcher
    "L1": ["gear doesnt catch", "gear misses the sled", "crank turns but sled doesnt move", "sled doesnt move"], "le_s": ["shot by itself", "went off early", "fired too soon", "misfire", "launched on its own"],
    "L3": ["sled goes back", "wont stay back", "slides forward again", "doesnt lock", "brake not holding"], "lf_s": ["pressed fire nothing happened", "wont shoot", "wont fire", "didnt launch", "doesnt launch", "fire button does nothing"],
    "L4": ["sled hard to move", "sled sticks", "rail tight", "rail rough"], "L5": ["safety pin wont go in", "pin wont go in", "red pin", "red stick doesnt fit", "safety bar"],
    "L6": ["winch not turning", "winch doesnt pull", "winch wont grab", "spool doesnt turn"], "L7": ["winch wont let go", "cant pull rope out", "drum stuck", "spool stuck", "winch locked"], "L8": ["winch slips", "winch cant lift", "bottle drops", "rope slides back down"],
    "L9": ["rope tangled on the spool", "rope mess", "knot on the drum", "rope tangled", "birds nest"], "L10": ["gear skips", "gear skipping", "tooth broke", "teeth broken", "clicking gears"], "L11": ["gears loud", "grinding noise", "gears hard to turn", "horrible noise", "squeaking", "crunching"],
    "L12": ["just spinning", "spinning but nothing moves", "motor spins nothing happens", "spins freely", "its only spinning"], "L13": ["not far enough", "shot only went", "only flew a bit", "barely went anywhere", "falls short", "misses the target", "flies too far", "bad range"], "L14": ["launcher jumps", "kicks back", "launcher falls over", "recoil", "shakes when it shoots"], "L15": ["launcher cracked", "launcher part white", "white line on the plastic", "crack in the launcher"],
    "bu1": ["launcher usb not found", "launcher not detected", "arduino launcher no port"], "B2": ["wiper motor hums", "big motor not moving", "motor buzzing", "motor doesnt move"], "B3": ["big motor backwards", "launcher motor wrong direction"], "B4": ["only goes one way", "only turns one direction", "does not run backward", "wont go in reverse"], "B5": ["fuse blew", "fuse gone", "blown fuse", "keeps blowing fuses"],
    "B6": ["motor hot", "driver hot", "motor burning hot"], "B8": ["motor jerks on startup", "motor twitch", "moves when i plug it in"], "B9": ["launcher restarts", "arduino resets"], "B10": ["switch not working", "lever not detected", "button not registering", "limit switch"],
    "m_ref": ["launcher says no", "launcher error word", "command refused", "not allowed"], "m_flt": ["launcher fault", "launcher error", "fault message"], "V2": ["battery not connected", "battery aint connected", "no battery power launcher"], "U5": ["voltage dropped", "power dropped"], "u_stuck": ["dart stuck coming back", "cant reel it in"], "v_hold": ["still holding"], "v_json": ["command not recognised", "typed it wrong", "unknown command"],
    # rover computer
    "j1": ["jetson wont turn on", "nothing comes on", "computer dead", "computer wont start", "jetson no power", "jetson black screen", "computer doesnt boot"], "j2": ["computer shuts off", "computer dies when motor runs", "jetson turns off"], "j3": ["jetson cant find launcher", "base not connected"], "j4": ["jetson cant reach the dart", "dart not connected"],
    "j5": ["page not on my phone", "phone cant open it", "website not loading phone", "address doesnt work"], "j6": ["static", "snow on the screen", "white noise video", "no video from dart"], "j7": ["screen is black dart", "blue screen", "no video dart"], "j8": ["rover cam black", "camera already in use", "webcam not working", "screen is black"],
    "j9": ["no internet", "wifi gone jetson"], "j10": ["permission denied", "port in use", "address already in use", "access denied"], ("The page says: GO AND LOOK AT THE LAUNCHER", "v_sw_s"): ["go and look"],
    # garden with the dart
    ("The dart did not stand up", "gu1"): ["lying on its side", "dart fell over", "dart toppled", "dart upside down", "dart on its back", "wont stand up", "fell on its side", "cant flip itself"], ("It stands, but the drills did not bite", "gb1"): ["drills dont dig", "drills just spin on top", "not digging in", "tail in the air"],
    ("A drill does not go into the ground", "gbt"): ["wont go in the ground", "wont dig", "ground too hard", "cant get it into the soil"], "ga1": ["not holding", "anchor not holding", "says anchored but moves", "pulls straight out", "it just drags"], "gs_1": ["pulled out", "slid out", "just slid out", "ripped out", "anchor slipped", "came out when we pulled", "doesnt hold"],
    "gn1": ["landed and nothing", "just lies there", "does nothing after landing", "doesnt do anything"], "g_norel": ["wont let go", "wont release", "cant get the dart out", "stuck in the ground"], "gd1": ["arms half way", "arms not down", "arms not fully open"], "gt_s": ["rover tipping", "wheels off the ground", "rover flips"], "gr_s": ["rope caught", "line snagged", "string stuck on a branch", "rope stuck on something", "cable stuck"], "gw1": ["lost connection", "page disappeared", "wifi dropped outside"],
    # small tests
    ("The drill skates away over the ground", "sd1"): ["drill slides around", "drill slips", "skids", "wont stay in one place", "keeps sliding away"], ("The drill only scratches, it does not go in", "sd1"): ["only scratches", "wont go in", "drill not going in", "turning and turning nothing happens", "no hole"],
    "sd_br": ["tip broke", "tip snapped off", "drill broke", "point snapped"], "sd_cl": ["drill clogged", "mud on the drill", "dirt stuck in the drill", "full of dirt", "drill full of clay"], "sd_dir": ["which way to turn", "which way do i twist", "left or right", "clockwise or not", "what direction"],
    "sp_t1": ["screw just spins", "only spinning", "spins in the ground", "goes round and round", "screw not going in"], "sp_cord": ["string comes off", "cord slipped", "loop came off", "string slides off", "rope came off the stick", "knot came undone"], "sp_o1": ["came straight out", "popped out", "poped out", "barely tugged it", "pulled out easily", "no force needed", "comes out too easy"],
    "sp_wh": ["it snapped does it count", "piece snapped in the pull", "plastic went white", "white mark", "stick cracked", "stick snapped", "piece broke while pulling", "starting to crack"], "sp_j1": ["number keeps changing", "number wont hold still", "number frozen", "scale stuck", "scale broken", "cant read the scale"], "sp_st": ["crunch", "pebble in front", "hit a rock", "hit something hard", "stones everywhere", "root in the way"],
    "sp_two": ["different numbers", "we dont agree", "he read something else", "which number is right"], "sp_rain": ["raining", "pissin down", "pissing down", "pouring", "bucketing down", "started raining", "ground got wet", "storm", "thunder"],
    "st_salt": ["salt clumps", "clumpy salt", "salt lumps", "salt hard", "salt sticking"], "st_cart": ["cart fell over", "wagon falls over", "toy cart crooked", "little cart tips", "cart wont stand"], "st_dr": ["scoop doesnt dig", "scoop slides", "scoop stays on top"], "st_th": ["thread stuck", "thread came off", "cup fell", "it went too fast"],
    # three hurried readers, 24 December
    "sd1": ["turns but does not go down", "just turns in the lawn", "keeps turning on the spot"],
    "sp_lb": ["scale shows lb", "pounds not kg", "wrong unit", "lbs instead of kilos", "scale in pounds"], "sp_nof": ["cant see the scale in the video", "film no scale", "video doesnt show the number", "filmed the wrong thing", "number not in the film"],
    "sp_half": ["half still in the ground", "piece stuck in the soil", "broken bit in the ground", "dig out the broken piece"], "nb": ["neighbour asks", "neighbor complains", "somebody watches", "stranger asks", "people ask questions"],
    "f_zip": ["zip wont open", "cant unzip", "how do i unpack", "extract the files", "download is a zip", "zip file broken"], "f_white": ["white page", "page is empty", "blank page", "nothing loads", "jobs page white", "today page doesnt open", "page stays blank"],
    "f_num": ["numbers are gone", "lost my numbers", "typed numbers disappeared", "page forgot everything", "results gone", "pull numbers gone"], "f_tick": ["ticks gone", "page starts from day one", "forgot what i did", "done jobs are back"],
    "ss_w1": ["sand too wet", "wet beach", "damp sand", "sand sticks together"], "ss_l1": ["wheels spin but should be locked", "lock doesnt hold", "pins fell out", "wheel lock broken"], "ss_max": ["scale maxed out", "too heavy for the scale", "scale at the limit", "cant pull any harder", "reached 15 kg"], "ss_tip": ["cart flips", "wagon falls over", "cart tipping", "bottles fell off", "cart fell over"], "ss_sl": ["scoop skims", "scoop doesnt dig in sand"],
    "sr_open": ["open as project", "import geometry", "which button in bambu", "bambu popup", "file wont open"], "sr_lay": ["wont stick", "not sticking", "first layer bad", "bed adhesion", "comes off the plate", "lines not sticking"], "sr_fall": ["plough fell", "tall piece fell over", "wobbly print"], "sr_brim": ["paper thin skirt wont come off", "skirt sticks", "cant get the edge off", "extra bit round the bottom", "skirt stuck", "remove the brim", "thin plastic round the edge"],
    "sr_time": ["takes way longer", "print takes too long", "wrong weight", "too many hours", "time different"],
    "sc_no": ["black screen camera", "no camera", "webcam black", "camera not working", "camera not found", "screen is black"], "sc_wr": ["wrong cam", "wrong camera", "shows my laptop camera", "other camera"], "sc_dk": ["too dark", "not bright enough", "bright enuf", "cannot tell", "cant see anything", "grey screen"], "sc_r1": ["keeps saying stuck", "says stuck but im moving", "red screen"], "sc_gu": ["give up", "gave up"], "sc_dig": ["digging in", "orange screen"], "sc_ck": ["game wont start", "program wont open", "python error", "crashes", "module not found", "command not found", "terminal error"],
    # the plastic dart in one evening
    "ev_s1": ["supports deep inside", "cant reach the support", "support stuck in the hole", "cant get the gunk out of the hole", "crap inside the body"], "ev_b1": ["insert too big", "insert too wide", "brass wont go in", "brass thingy too fat", "melted it crooked"],
    "ev_k": ["cap broke", "cap snapped", "tongue snapped", "tab broke off", "little tab snapped", "broke the lid", "leg snapped", "arm snapped", "thing snapped"], "ev_l1": ["mixed up left and right", "left right swapped", "wrong side", "which one is left", "which drill goes where"],
    "ev_c1": ["paperclip wont go in", "wire doesnt fit", "wire doesnt fit through the hole", "wire wont go in", "clip wont go through", "paperclip stuck", "paper clip"], "ev_g0": ["leg jammed", "leg wont swing", "leg stuck", "leg wont move"], "ev_t1": ["everything is tight",  "everything too tight", "wont slide in", "too tight", "tray stuck", "tray wont go in", "cover wont go on", "parts dont fit"],
    "ev_e1": ["drill hits the corner", "drill scrapes the body"], "ev_d0": ["lid wont close", "lid wont go down", "top wont shut"], "ev_r1": ["shaft falls out", "round bit keeps falling out", "shaft slides out"],
    # the small screw, tonight's print
    "ee_hot": ["board gets warm", "board hot", "smells burnt", "something smells", "chip too hot"], "ee_p1": ["no port", "port not showing", "computer doesnt see the board", "board not found"], "ee_cab": ["wrong cable", "cable only charges", "is it the cable"], "ee_red": ["red light on the board", "just one red led", "one red lamp", "red light nothing else"],
    "ee_mis": ["ina219 missing", "bno085 missing", "i2c bus stuck", "sensor missing bare board"], "ee_v0": ["meter shows 0", "multimeter says zero", "no volts", "0 volts", "reads nothing"], "ee_min": ["minus on the meter", "negative volts", "negative number"], "ee_be": ["beeps everywhere", "keeps beeping", "beeps all the time", "beeps when it shouldnt"], "ee_si": ["doesnt beep", "no beep"],
    # garden day
    "sp_off": ["scale turned off", "scale went black", "scale doesnt start at zero", "not at 0.0"], "sp_num": ["do the round again", "numbering the rounds"], "sp_1ph": ["my mate has no phone", "one phone for filming"], "sp_one": ["im alone", "nobody can help today", "by myself"], "sp_late": ["ran out of time", "too late to start another round", "getting hot"],
    # dart round 11, small plate
    "r1_cell": ["real battery in the box", "put a cell in"], "r1_gap": ["battery doesnt touch the wall", "gap at the end"], "r1_spr": ["dummy loose", "soft bridge too weak", "wont push back"], "r1_ring": ["ring too thick", "rubber ring over the button"],
    "r1_key": ["key wont go in", "on plug stuck"], "r1_wide": ["plug fits the wrong socket", "plug goes in the charge socket", "three pin socket"], "r1_nose": ["plug at the front tip gives", "grey plug pushes in", "camera hole plug loose", "soft block in the nose"], "r1_mix": ["old and new parts", "new drills old body", "which dart do i have"],
    # one motor on a cable, print doctor
    ("The motor hums and the leg stands still", "om_hum"): ["leg blocked", "just hums", "leg wont lift"], "om_rev": ["leg goes the wrong way", "leg turns backwards", "leg pushes inside", "wrong direction"], "om_half": ["lies there on its back leg spinning", "doesnt turn over", "wont flip", "stops half way up", "falls back"],
    "om_bag": ["bag of coins wont lift", "motor too weak", "cant lift the coins"], "om_arm": ["arm wont go on the motor", "test arm loose"], "om_num": ["limit for switching off the motor", "how much current is too much", "how many ma", "when to let go", "stop number motor"],
    "om_cab": ["cable round the leg", "wires tangled", "dart lies on the cable"], "om_hex": ["motor spins leg doesnt", "piece rounded off", "slips on the shaft"], "om_no": ["leg motor dead", "nothing when i touch the clip"], "om_hot": ["bare wires touched", "wires hot", "sparked", "cable melted"],
    "om_wob": ["leg wobbly", "leg loose"], "om_side": ["fell on its side", "on the side wont get up"], "om_fit": ["motor wont fit the gauge", "motor too big for the holder"], "om_cut": ["cut the shaft too short", "cut the metal stick on the motor", "cut off too much"],
    "pd_1": ["print doctor", "when to check the print", "can i use the parts from a failed print", "big launcher print"], "ss_st": ["hit a rock in the sand", "stone in the lane"],
    # hand winch on the cart, two sand mornings
    ("The crank on the little cart slipped or spins", "wi_s"): ["winch handle spun back", "let go of the winch", "winch crank got loose", "crank on the cart whipped round"],
    "wi_go": ["handle whacked my fingers", "crank whacked my hand", "i let go of it and it went crazy", "winch crank slipped", "winch handle hit my hand", "winch spun backwards"], "wi_deep": ["knuckles in the sand", "handle scrapes the sand", "handle digs into the sand", "crank hits the ground"], "wi_25": ["how far to push the cart into the sand", "bury the cart for the winch", "sink the cart", "to the axles or not"],
    "wi_5": ["winch 5 kg", "stop number winch", "when to stop cranking"], "wi_pau": ["arm hurts from holding", "stop holding the crank", "can i let go of the crank", "need to rest", "arm is tired", "how to park the crank"], "wi_pen": ["pencil broke", "pencil fell out", "pencil bends"],
    "wi_tip": ["bag slides off the front", "sand bag slid", "back wheels coming off the ground", "cart tips when cranking", "back wheels come up", "cart nose down winch"], "wi_anc": ["peg slipped", "peg came out", "stick got pulled out", "stick comes out of the sand", "stick falls over", "stick is moving", "anchor pulls out"], "wi_col": ["i crank and nothing happens", "cranking does nothing", "drum doesnt turn", "winch doesnt pull", "crank spins freely", "orange ring does not grab"],
    "wi_free": ["cant pull the string out of the winch", "drum is stuck", "winch jammed"], "wi_low": ["string lies in the sand", "sand on the string", "sandy line"], "wi_0": ["cart drives forward before i crank", "cart rolls when i press on it", "pull 0", "tied to itself and it moves", "my hand pushes the cart"], "wi_mark": ["pen mark", "string nearly all off the drum", "running out of string"],
    "wi_scr": ["crank wobbles", "handle comes off the winch", "crank screw loose"], "wi_wh": ["crank handle snapped", "winch cracked", "handle broke off", "wheel cracked"], "wi_out": ["still stuck", "cart stays stuck", "winch cant get it out"],
    "ss_two": ["do we need the scoop today", "what to bring to the sand today", "two mornings", "which day is the scoop", "first or second morning", "when is the winch"], "ss_half": ["half speed", "11 to 1", "slow wheels on purpose"], "ss_brk": ["scoop is in two pieces", "scoop in pieces", "scoop snapped", "scoop cracked"],
    "ee_8": ["cant get 8 volts", "voltage wont go down", "little screw does nothing", "turning the screw nothing changes"], "ee_mot": ["motor wont spin on the bench", "motor dead with 8 volts", "clipped it on motor doesnt move"], "ee_rev": ["motor spins backwards", "wrong way round motor"], "ee_sol": ["solder wont stick", "solder blob", "solder ball", "wire came off", "bad solder", "soldering looks bad"],
    "ee_fu": ["blew the fuse", "fuse blew after the clips touched", "fuse popped", "little fuse gone"], "ee_nc": ["no current"], "ee_nt": ["no turn counted", "doesnt count the turns", "turns stay at 0"], "ee_th": ["too hard but its free", "stops for no reason"], "ee_on": ["motor keeps running after i let go", "wont stop when i release"],
    "fs_sp": ["screw just spins", "spins on the spot", "only digs a hole", "goes round and round"], "ss_slow": ["turned too slow", "wheels too slow", "stopped halfway turning"], "ss_pin": ["when do i take the pins out", "pins in or out"],
    "fs_d1": ["screw wont go deeper", "screw stops going in", "small screw stuck halfway", "screw not going down"], "fs_k": ["key wont fit", "key doesnt fit on the screw", "slot too small"], "fs_st": ["key stuck", "allen key jammed", "key wont come off", "cant get the key off"], "fs_w": ["line wraps round", "string wraps round the screw", "string winding up"],
    "fs_h": ["screw too hard to turn", "takes too much force", "really stiff to turn"], "fs_o": ["screw came right out", "screw doesnt hold", "screw pulled out easy"], "fs_r": ["screw hit a stone", "rock under the screw"], "fs_b": ["screw snapped", "screw broke", "red screw bent", "screw cracked"],
    "rp_rim": ["edge lifting", "wont stay on the plate", "brim lifting", "brim curling up", "corner lifting while printing", "corner curls up", "corner curling"], "rp_sp": ["spaghetti", "strings everywhere", "messy threads", "stringing"], "rp_skip": ["one piece fell over", "piece fell off the plate", "one of them came loose", "skip object", "it fell over while printing"], "rp_step": ["layers shifted", "layer shift", "print moved sideways", "looks offset"], "rp_tip": ["broke the tip taking off the brim", "tip came off with the brim", "point broke off"],
    "m_wrong2": ["both drills screw out", "drills spin out instead of in", "drill turns out of the ground", "drills turn the wrong way", "drills go backwards"],
    "sd_deep": ["how deep is good", "is 14 mm good", "went in a bit", "drill only went 14 mm", "how many mm is ok"],
    "sd_no": ["drill did not go in", "drill wont go in at all", "drill test failed", "it was a no"],
    "sup_br": ["broke taking supports off", "snapped while removing support", "broke when i pulled the support"],
    "no_scale": ["kitchen scale broken", "luggage scale broken", "no scale", "scale battery empty"],
    "no_adult": ["dad has to leave", "adult is gone", "nobody to watch", "alone now"],
    "rp_stop": ["print stopped at night", "printer stopped", "print only half finished", "print stopped halfway", "print failed overnight", "power went out while printing", "print didnt finish"],
    "alike": ["which one is which", "two parts look the same", "two boards look the same", "mixed up two parts", "cant tell them apart", "is it the right one"],
    "e2_co": ["drill still catches", "still hits the corner"], "e2_hx": ["hex piece falls out", "hex wont stay in", "six sided bit loose", "hex too loose"], "e2_cv": ["cover rattles", "cover loose", "tray rattles", "cover stiff"], "e2_ar": ["arm wobbles", "arm too loose", "arm wobbly", "arm has play"], "e2_dr": ["drill came off", "drill pops off", "drill pulled off"],
    "e2_pt": ["arms uneven", "one drill lower", "points not level", "not the same height"], "e2_wt": ["dart too light", "weighs too little"], "e2_rp": ["cracking sound", "cracked when i pulled the rope", "rope post broke"],
}

# Words that mean the same thing for the search. One line = one group. Each word stands for all others in its line.
SAME = """
insert brass gold golden metal
paperclip clip wire pin
leg kickstand flap foot
drill screw spinny auger spiral corkscrew
shaft rod axle pole tube
hex hexagon hexagonal sided six
key handle turny wrench tool spanner
rope string line cord thread cable
lid top roof
cover shell panel case
cap end hinge
tray shelf slide drawer
support supports gunk crap filler scaffolding
rim brim skirt edge border
tight tite stiff squeeze jammed stuck jam jams sticks
loose floppy wobbly wobble wobbles wobbling wiggle wiggly wiggles rattles play
broke broken snapped snap snaps cracked crack cracks bust busted shattered ruined
spin spins spinning turns turn rotates rotating rotate twist
hot warm burning boiling heating
dead died dark blank
noise sound noisy loud squeak grinding crunching clicking
fell fall falls falling tipped tips toppled topples flipped flips knocked
slides slide slips slip slipped skates sliding skids moved
phone mobile iphone android
wifi network internet wlan
computer jetson pc laptop
camera cam webcam video picture
battery lipo cell cells pack
motor engine servo
rover car buggy vehicle robot
cart wagon trolley
stone rock pebble root
ground soil dirt grass lawn earth mud garden
sand beach
scale scales
plastic filament pla
print printing printed printer
plate bed
spaghetti spagetti stringy threads strings hairs
white pale
raining rain storm wet soaked
fire flames smoke smoking burnt
hurt hurts bleeding blood injured cut
shoot shot fire fires launch launched shooting
sled slider carriage sledge
gear gears cog cogs tooth teeth
winch reel spool drum
deeper further down
light led leds lights lamp
meter multimeter tester
solder soldering soldered
swapped mixed wrong backwards reversed
number numbers reading
uneven crooked level height
"""
