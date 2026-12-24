/* What the page says and asks, test by test. Taken from protocols/*.md and shortened: change a step there, look here too.
   ask: the questions of one try, one screen each. do: something to do first, with a watch or a pace where the sheet needs one. */
const YES = ["yes", "yes"], NO = ["no", "no"];
const SOIL_SHORT = P.SOIL;
const KG = n => n / G;
const goSand = v => /^sand/.test(v.soil_kind || "");
const POS = { belly: "on its belly", lean: "leaning on the left drill arm", left: "on its left side", right: "on its right side", back: "on its back", back_slope: "on its back, nose downhill" };
/* the questions for the number fields, where the words of schema.json are too long for a big screen */
const Q = {
  peak_kg: ["The highest number on the scale?", ""],
  peak5_kg: ["The highest number before it had moved 5 cm?", ""],
  depth_mm: ["How deep did it go?", "Along the drill, with the ruler."],
  slide_mm: ["How far had it moved at the end?", "In mm. 5 cm are 50, 120 cm are 1200."],
  true_kg: ["How heavy is it really?", "One pack is 1.01 kg. A bag: what the kitchen scale says."],
  shown_kg: ["What does this scale show?", "Wait until it hangs still."],
  frames: ["How many pictures from the mark to the floor?", "Step through the film. Start at the picture where the lower edge passes the mark. Stop at the picture where the ball touches the floor."],
  mass_g: ["What does the kitchen scale show?", "Take it off between two weighings."],
  creep_mm: ["How far did the dart creep back?", "0 if it stayed where it was."],
  moves: ["How many times did it swing the leg?", "The web page counts the righting moves."],
  battery_v: ["Battery on the web page?", "Under 7.0 V: charge it before you go on."],
  distance_cm: ["How far to the first touch?", "From the front edge of the deck, along the string. Not where it stops."],
  side_cm: ["How far beside the string?", "Right is plus, left is minus. On the string is 0."],
  load_kg: ["What did the scale show most of the time?", "0 if there was no box."],
  amps: ["Which current when it stopped?", "From the screen."],
  shown_n: ["Which pull did the screen show?", ""],
  guess: ["Your own guess first", "Then you see ours."],
  scale_kg: ["What did the luggage scale show?", ""],
  free_mm: ["How long is the spring with nothing on it?", "From the outside of one hook to the outside of the other."]
};
const law = {
  title: "The answer about the law comes first",
  why: "Tick only what is true. The day and the time are kept with the numbers.",
  ticks: ["The written answer about the law is here. An adult asked for it.", "An adult stands beside me at every shot.", "The strong black parts are in. Never a spring on the plain PLA parts, also not the first one.", "All tests of the launcher without springs are passed.", "Glasses for everybody. Free ground: 15 m ahead, 5 m to each side. Nobody in front, ever."],
  no: "One of them is not true yet? Then there is no shot today. The stick test and the soil work without a launcher."
};

const TESTS = {
  T0: {
    kilos: "Stop: at most 10 kg on the luggage scale. No feet under the bag.",
    name: "Check scale and phone", q: "How wrong are your tools?", now: "Possible today. Nothing printed is needed.", time: "1 hour",
    parts: {
      scale: { name: "The scales", unit: "loads",
        steps: ["Kitchen scale: put on 1, 2, 3 and 4 packs of sugar or flour. A pack is 1.01 kg with its paper.", "Weigh bags of bottles on the kitchen scale: about 0.3, 1, 2, 3, 5 and 10 kg. That is the true mass.", "Hang each bag on the luggage scale. Wait until it is still.", "Then all bags once more, from heavy to light."],
        safe: ["No feet under the hanging bag."], keep: [],
        rows: [["Kitchen scale", { which_scale: "kitchen" }, 4], ["Luggage scale", { which_scale: "luggage" }, 12]],
        flow: [{ num: "true_kg" }, { num: "shown_kg" }] },
      phone: { name: "The clock of the phone", unit: "drops", setup: ["fps", "start_cm", "mark_cm"],
        steps: ["Fix the tape to a wall, 0 at the floor. Hold a small heavy ball, its lower edge at 100 cm.", "Film in slow motion from 2 m away, in bright light. Let go without a push. Five times.", "Step through the film. Count the pictures from the 90 cm mark to the floor."], safe: [],
        rows: [["Drops", {}, 5]], flow: [{ num: "frames" }] },
      mass: { name: "The mass", unit: "weighings",
        steps: ["Weigh the dart as it flies: battery and nose in, no rope.", "Three times. Take it off in between.", "The same for the plough and the dummy."], safe: [],
        rows: [["Dart", { item: "dart" }, 3], ["Plough", { item: "plough" }, 3], ["Dummy", { item: "dummy" }, 3]], flow: [{ num: "mass_g" }] }
    }
  },
  T8: {
    kilos: "Stop at 3.5 kg on one spring. Never more.",
    name: "The springs", q: "How stiff are the springs?", now: "Possible when the springs are in your hand. No launcher needed.", time: "1.5 hours", unit: "runs",
    setup: ["kg1", "kg2", "kg3", "kg4", "kg5", "kg6"], setupHelp: "Six loads from light to heavy, about 1.0 to 3.5 kg, with the bag. Weigh each one on the kitchen scale.",
    steps: ["Paint a dot on each spring: 1, 2, 3. Hang spring 1 on a strong bar.", "Measure its length with nothing on it, outside of hook to outside of hook.", "Hang on one load, slowly. Wait until it is still. Measure in the same way. Then the next load.", "Three runs for each spring: light to heavy, heavy to light, light to heavy."],
    safe: ["Glasses for everybody. A spring that slips off hits hard.", "A loose loop of cord through the spring, from hook to hook.", "Never over 3.5 kg, never longer than 43 cm. No feet under the bag."],
    gate: { title: "Before you hang anything on it", ticks: ["Glasses on, everybody.", "A loose loop of cord goes through the spring from hook to hook.", "The bag hangs 10 cm over a cushion. No feet below."] },
    rows: [1, 2, 3].map(n => ["Spring " + n, { spring: String(n) }, 3]),
    flow: [{ do: v => ({ title: "Spring " + v.spring + ", " + (v.way === "up" ? "from light to heavy" : "from heavy to light"), lines: ["First measure it with nothing on it.", v.way === "up" ? "Then the lightest load first." : "Then the heaviest load first, and go down.", "Hang each one on slowly and wait until it is still."], stop: "Glasses on. Never over 3.5 kg, never longer than 43 cm.", done: "Go on" }) },
      { num: "free_mm" }].concat([0, 1, 2, 3, 4, 5].map(i => ({ num: v => "mm" + (v.way === "down" ? 6 - i : i + 1), q: v => { const n = v.way === "down" ? 6 - i : i + 1; return ["How long with load " + n + "?", num(v["kg" + n]) + " kg"]; }, when: v => !!v["kg" + (v.way === "down" ? 6 - i : i + 1)] })))
  },
  T7: {
    kilos: "No pull in this test.",
    name: "The soil", q: "What soil is it?", now: "Possible today. Start with the jar, it needs 2 days.", time: "1 hour a soil", unit: "sheets",
    steps: ["Jar: a third soil, water to three quarters, a teaspoon of washing-up liquid. Shake 3 minutes, put it down.", "Tin: fill it with the ground, level, and weigh it. Dry the soil in the oven, 3 hours at 105 degrees, let it cool 10 minutes and weigh again.", "Rod: tip 50 cm above the ground, let go. Five times, beside the pulls.", "Hands: press your thumb into a fresh cut. Knead a wet lump into a ribbon."],
    safe: ["Ask an adult before the oven goes on. The tin is hot and has sharp edges.", "Closed shoes when the rod drops."], cards: [
      ["Jar", ["jar_sand_mm", "jar_silt_mm", "jar_total_mm"], "Mark the height of the settled layer after 1 minute, 2 hours and 2 days."],
      ["Tin and oven", ["tin_ml", "tin_g", "wet_g", "dry_g"], "Dry again for 30 minutes until it loses less than 1 g. Keep the last number."],
      ["Rod", ["rod_mm", "rod_g", "drop_cm", "rod1_mm", "rod2_mm", "rod3_mm", "rod4_mm", "rod5_mm"], "Five drops, 20 cm apart. At an angle? Do it again and write it down."],
      ["Hands", ["thumb", "ribbon_mm"], "The fist, the thumb, the nail: choose the line that fits."]]
  },
  T9: {
    kilos: "Stop at 15 kg. Never more.",
    name: "The stick test", q: "How strong is the soil?", now: "Possible today. A stick, a scale, half an hour.", time: "half an hour a soil", unit: "pulls", soil: true,
    setup: ["stick_mm", "deep_mm", "limit_kg"], setupHelp: "A round wooden stick, best 20 mm thick, with a pen ring 100 mm from its lower end.",
    steps: ["Push or tap the stick in, upright, down to the ring. It wobbles? New spot.", "Loop of cord round it, right at the ground. Hang the scale into the loop.", "Pull level along the ground, half a kilo more each second. In sand 0.1 kg.", "It tips over: write the highest number. It still holds at your limit: stop.", "10 pulls in each soil, half a metre from every hole and foot mark."],
    safe: ["Glasses on. Legs apart, the stick lets go suddenly.", "Nobody behind you, no wall behind you.", "Never over 15 kg. Over 5 kg an adult is there.", "Beside the cord, never in line. No nylon. An adult knows that no cable lies there."],
    spoils: ["The cord sat too high on the stick", "I pulled upwards, not level", "The hole was wide, the stick wobbled"],
    rows: [["Stick", {}, 10]],
    flow: [{ num: "guess", q: v => ["Your own guess first", "How many kg will the stick hold in this ground? Then you see ours."], when: v => !v._guessed },
      { do: v => ({ title: "Pull " + v.nr, lines: ["Fresh spot, half a metre from every hole and foot mark.", "Stick in to the ring. Cord right at the ground.", "Pull level and slowly."], stop: "Glasses on. Nobody behind you. Stop at " + num(v.limit_kg) + " kg.", pace: true, done: "The pull is over" }) },
      { pick: "stopped_by", q: "How did it end?" }, { num: "peak_kg" }]
  },
  T1: {
    name: "The drills with their motor", q: "Do the drills bite with the motor on?", time: "45 minutes a soil", soil: true,
    parts: {
      hand: { kilos: "Stop at 300 g of push. Never push harder when it does not bite.", name: "One drill in your hand", now: "Possible with one plastic drill and one motor.", unit: "tries",
        steps: ["Motor off. Press the tip on the kitchen scale until it shows 20 g, 150 g, 300 g. Learn how each feels.", "Lean the drill to about 45 degrees, tip on the ground. Motor on, push as you learned.", "Yes means: past 2 cm and still going, within 40 seconds, with the same push. Under 1 cm after 40 seconds: no.", "Let it go on until it stops by itself. Measure how deep it is.", "5 tries for each push, each in a fresh spot 10 cm away."],
        safe: ["No gloves, no long hair, no loose sleeves near a turning drill.", "Battery out before you touch the drill. Tape over every bare wire end."],
        spoils: ["I pushed harder when it did not bite", "It was an old hole", "The battery was low"],
        rows: [["45 degrees, 20 g", { lean_deg: "45", push_g: "20" }, 5], ["45 degrees, 150 g", { lean_deg: "45", push_g: "150" }, 5], ["45 degrees, 300 g", { lean_deg: "45", push_g: "300" }, 5], ["20 degrees, 150 g", { lean_deg: "20", push_g: "150" }, 5]],
        flow: [{ do: v => ({ title: "Push " + num(v.push_g) + " g, lean " + num(v.lean_deg) + " degrees", lines: ["Fresh spot, 10 cm from the last one.", "Press on the kitchen scale first until you feel the " + num(v.push_g) + " g.", "Do not push harder when it does not bite."], stop: "No gloves, no loose hair or sleeves near the drill.",
            watch: { start: "Motor on", late: 40, lateText: "40 seconds are over. Not past 2 cm: that counts as no.", ends: [["Past 2 cm and still going", { went_in: "yes" }, "seconds"], ["It does not bite", { went_in: "no" }, "seconds"]] } }) },
          { num: "depth_mm", skip: true, q: ["It stopped by itself. How deep is it?", "Along the drill, in mm."] }, { pick: "tip", skip: true, q: "What did the tip do?" }] },
      dart: { kilos: "Stop at 0.5 kg of pull while the arms are not down on their stops.", name: "The whole dart", now: "Possible when the dart is wired and has passed its bench test.", unit: "tries", mix: true,
        steps: ["Belly down, fresh spot half a metre away. Press AUTO.", "Yes means: both drills 40 mm deep, tail flat, both arms down on their stops, the page says ARMS DOWN, NOT PULLED YET.", "Half of the tries with a slack rope, half with a gentle pull of 200 to 300 g. The page says which.", "Write the depth of the less deep drill, and how far it crept back."],
        safe: ["Arms not fully down on their stops: nobody pulls harder than half a kilo. The pull then lands on the small gear of the arm motor.", "Battery out before you touch a drill."],
        spoils: ["The battery was low", "It was an old hole", "Somebody pulled on the rope"],
        rows: [["Slack rope", { pull_g: "0" }, 15], ["Gentle pull", { pull_g: "250" }, 15]],
        flow: [{ do: v => { const slack = num(v.pull_g) === 0; return { title: slack ? "Slack rope" : "Gentle pull, 200 to 300 g", lines: slack ? ["Fresh spot, half a metre away. Belly down.", "The rope lies loose. Nobody touches it.", "Press AUTO."] : ["Fresh spot, half a metre away. Belly down.", "Stand 1 m behind the dart, hold the scale low. Keep it at 200 to 300 g all the time.", "Press AUTO."], stop: "Never harder than half a kilo while the arms are not down on their stops.",
            watch: { start: "AUTO is pressed", ends: [["ANCHORED, both drills in", { went_in: "yes" }, "seconds"], ["It gave up", { went_in: "no" }, "seconds"]] } }; } },
          { num: "depth_mm", skip: true, q: ["How deep is the less deep drill?", "In mm. Yes needs 40 or more."] }, { num: "creep_mm", skip: true }] }
    }
  },
  T2: {
    kilos: "Stop at 4 kg, with the plain PLA dart and with the strong black one. The others get the same limit.",
    name: "Dart against plough", q: "Does the dart hold more than a plough of the same weight? In dry sand also: more than the one scoop?", now: "Possible when the dart drills itself in and the plough is printed.", time: "2 hours a soil", unit: "pulls", soil: true, mix: true, soils: 2,
    setup: ["limit_kg", "rope_height_cm", "rope_dist_cm"], setupHelp: "Set it up once. It stays the same for all pulls.",
    steps: ["Weigh both. Fill coins into the plough until it weighs the same as the dart, 5 g apart at most.", "Rope to the scale, hook 40 cm high and 4 m from the anchor. The stake 2 m behind the scale. Cord from the scale round it. You pull from the side.", "Fold a flag of tape on the rope. Tape measure beside it, 0 at the flag. Film scale, flag and tape in one picture.", "Pull slowly, half a kilo more each second. In sand 0.1 kg. It moves? Go on to 120 cm, 1 cm a second.", "Play the film. Number 1: the highest pull before the flag is at 5 cm. Number 2: the highest of the whole film.", "10 pulls with each in every soil, the same day. The page says which one is next.", "Two soils decide: settled moist soil, and loose dry sand above the tide line or in a sandpit. In dry sand the one scoop is pulled too, as it is, with its coins. Both answers count, whatever comes out."],
    safe: ["PLA dart: never over 4 kg. Strong black dart: never over 4 kg too, its drill's sleeve is thin. The others get the same limit.", "Both arms fully down on their stops before anybody pulls harder than half a kilo.", "Nobody in line with the rope: the anchor can fly back. Glasses. Gloves only when no drill turns.", "The scoop: the same limit as the dart, and never over 7 kg."],
    spoils: ["There was a jerk", "The rope caught on something", "The film did not work", "It was an old spot"],
    gate: { title: "Before the first pull today", ticks: ["The line pull test is passed.", "The plough weighs the same as the dart, 5 g apart at most.", "Glasses on. Nobody stands in line with the rope: the anchor can fly back.", "The cord goes round the stake. I pull from the side."] },
    rows: [["Dart", { anchor: "dart", leg: "on" }, 10], ["Plough", { anchor: "plough", leg: "none" }, 10], ["Scoop", { anchor: "scoop", leg: "none" }, 10, "sand_dry"]],     /* the last word: only in this soil */
    flow: [
      { num: "guess", q: v => ["Your own guess first", (v.anchor === "dart" ? "The dart" : v.anchor === "scoop" ? "The scoop" : "The plough") + ": the highest number of the whole pull in kg? Then you see ours."], when: v => !v._guessed },
      { do: v => v.anchor === "dart" ? { title: "The dart", spot: true, lines: ["Fresh spot, half a metre from every old track.", "Drill it in, with the rope pull that worked best in the test of the drills.", "Do not pull yet."], done: "It is drilled in, or it gave up" }
        : v.anchor === "scoop" ? { title: "The scoop", spot: true, lines: ["Fresh spot, half a metre from every old track.", "Lay it flat, the nose towards the scale.", "Coins taped on near the nose, always the same."], done: "It lies there" }
        : { title: "The plough", spot: true, lines: ["Fresh spot, half a metre from every old track.", "Lay it flat, the point towards the scale.", "Its arm always in the same hole."], done: "It lies there" } },
      { gate: "arms", when: v => v.anchor === "dart", q: "Are both arms fully down on their stops?", help: "The page must say \"ARMS DOWN, NOT PULLED YET\" and \"arms on their stops\". If not, nobody pulls harder than half a kilo: the pull would land on the small gear of the arm motor.",
        options: [["Yes, both. I can pull", {}], ["No, the arms are not down", { stopped_by: "arms_short" }], ["The drills never went in", { stopped_by: "not_in" }]] },
      { num: "depth_mm", skip: true, when: v => v.anchor === "dart" && !NO_PULL.includes(v.stopped_by), q: ["How deep are the drills?", "The less deep one, in mm."] },
      { do: v => ({ title: "Pull " + (v.anchor === "dart" ? "the dart" : v.anchor === "scoop" ? "the scoop" : "the plough"), spot: true, lines: ["Flag at 0 on the tape measure. The film runs.", v.anchor === "dart" ? "First to " + (v.soil_kind === "sand_dry" ? "0.5" : "1.5") + " kg, 2 seconds. Tip of the stick over 1 cm to the side? One drill holds alone: stop." : "Pull from the side. Slowly, no jerks.", v.anchor === "dart" ? "Else go on slowly, no jerks. It moves? Up to 120 cm." : "It moves? Go on slowly to 120 cm."], stop: "Stop at " + (v.anchor === "scoop" ? Math.min(7, num(v.limit_kg)) : num(v.limit_kg)) + " kg. Never more. Nobody in line with the rope.", pace: true, sixty: true, done: "The pull is over" }), when: v => !NO_PULL.includes(v.stopped_by) },
      { pick: "stopped_by", q: "What ended the pull?", only: v => v.anchor === "dart" ? ["nose_up", "slid", "moved_120", "limit", "broke"] : ["moved_120", "slid", "limit", "broke"], words: v => v.anchor === "dart" ? { broke: "something broke or slipped, or one drill held alone" } : { slid: "it came out before 120 cm" }, when: v => !NO_PULL.includes(v.stopped_by) },
      { num: "tip_side_mm", skip: true, when: v => v.anchor === "dart" && !NO_PULL.includes(v.stopped_by), q: ["How far did the stick's tip go sideways?", "In mm, at the first stop. Over 10: one drill alone."] },
      { num: "slide_mm", skip: true, when: v => !NO_PULL.includes(v.stopped_by) && v.stopped_by !== "moved_120" },
      { num: "peak_kg", when: v => !NO_PULL.includes(v.stopped_by), q: ["The highest number of the whole pull?", "Number 2. From the film or from the scale."] },
      { num: "peak5_kg", skip: "Later, from the film", when: v => !NO_PULL.includes(v.stopped_by) && !(num(v.slide_mm) !== null && num(v.slide_mm) <= 50), q: ["The highest number before it had moved 5 cm?", "Number 1. Play the film slowly, stop when the flag is at 5 cm."] },
      { pick: "came_free", skip: true, when: v => v.anchor === "dart" && v.stopped_by !== "not_in", q: "Press RELEASE. Did it come out by itself?" }]
  },
  T3: {
    kilos: "No pull in this test. Hands off while it moves.",
    name: "Getting up", q: "Does it turn itself upright?", now: "Possible when the dart is wired and bench tested.", time: "1.5 hours", unit: "tries", soil: true, fixed: { how: "placed" },
    steps: ["Plug out. Leg and drill arms folded to their stops. Lay the dart down as the page says.", "Plug in, start the film, hands off, press AUTO.", "Upright means: belly down and flat, and it stays so.", "Let it go on and drill in. Not upright after 60 seconds, or FAULT: that is a no. Do not help it.", "After every 6 tries, plug out, move the leg gently by hand."],
    safe: ["The leg swings 12 cm out over the nose. Faces and hands away.", "To touch it: STOP on the page, then plug out."],
    spoils: ["It was turned while plugging in", "The battery was empty"],
    rows: Object.keys(POS).map((k, i) => [(i + 1) + " " + POS[k], { start: k }, 5]),
    flow: [{ do: v => ({ title: "Lay it " + POS[v.start], sketch: true, lines: ["Plug out. Leg and arms folded to their stops.", "Lay it down, plug in, start the film.", "Hands off. Press AUTO."], stop: "Faces and hands away from the leg.",
        watch: { start: "AUTO is pressed", late: 60, lateText: "60 seconds are over: that is a no.", ends: [["It is upright", { upright: "yes" }, "upright_s", "on"], ["It is not upright", { upright: "no" }]], then: [["ANCHORED, it drilled in", { anchored: "yes" }, "anchored_s"], ["It did not drill in", { anchored: "no" }]] } }) },
      { num: "moves", skip: true }, { num: "battery_v", skip: true }]
  },
  T6: {
    name: "The winch", q: "How strong and how fast is the winch?", time: "3 hours", setupHelp: "",
    parts: {
      lift: { kilos: "Stop at 2 kg on the rope.", name: "By hand crank", now: "Possible when the winch of the launcher is built.", unit: "lifts", setup: ["rope_on_drum_m"],
        steps: ["Screw the winch's board to a table. Hang a bottle on the rope.", "Lift 0.5, 1, 1.5 and 2 kg by 20 cm, 3 times each.", "Write if the drum slipped."], safe: ["No feet and no hands under a hanging bottle.", "Never let go of the crank while it hangs: it spins back.", "Not more than 2 kg."],
        rows: ["0.5", "1", "1.5", "2"].map(k => [k + " kg", { load_kg: k }, 3]),
        flow: [{ do: v => ({ title: "Lift " + num(v.load_kg) + " kg", lines: ["Turn the crank until the bottle is 20 cm up.", "Let it down with the crank. Never let go of it."], stop: "No feet and no hands under the bottle.", done: "Done" }) }, { pick: "lifted", q: "Lifted 20 cm without a slip?" }] },
      speed: { kilos: "Stop at 4 kg on the scale.", name: "Speed with the motor", now: "Possible when the motor side is bench tested.", unit: "runs", setup: ["rope_on_drum_m", "distance_cm"],
        steps: ["Launcher on the ground, rope to the scale, scale to a box 4 m away.", "Two marks of tape on the rope, 1 m apart.", "First without a box, then an empty box, then about 1, 2 and 3 kg. 3 times each.", "Take the time from mark to mark, and the load the scale shows most of the time."], safe: ["Beside the rope, never in line with it.", "Never over 4 kg."],
        rows: [["No box", { load_kg: "0" }, 3], ["Empty box", { _load: "empty" }, 3], ["About 1 kg", { _load: "1" }, 3], ["About 2 kg", { _load: "2" }, 3], ["About 3 kg", { _load: "3" }, 3]],
        flow: [{ do: v => ({ title: v._label, lines: ["Wind the rope in.", "Start the watch when the first mark goes in, stop it at the second."], stop: "Beside the rope, never in line. Never over 4 kg.", watch: { start: "First mark", ends: [["Second mark", {}, "seconds"]] } }) }, { num: "load_kg", when: v => v._load !== undefined }] },
      pull: { kilos: "Stop at 4 kg on the scale.", name: "Scale against current", now: "Needs two springs on the launcher, so the answer about the law comes first.", unit: "pulls", setup: ["rope_on_drum_m", "free_a"], mix: true, gate: law,
        steps: ["In a row: launcher, 5 m of rope, scale, bungee cord, post.", "Measure the current with a loose rope first.", "Pull with 10, 15, 20, 25, 30 and 35 N, always from a loose rope. The page mixes the order.", "When it stops, write the current, the number on the screen and the scale."], safe: ["Beside the rope, never in line with it. Glasses.", "Stop when the scale shows 4 kg, or twice what the screen says."],
        rows: ["10", "15", "20", "25", "30", "35"].map(k => ["tow " + k + " N", { _tow: k }, 5]),
        flow: [{ do: v => ({ title: "tow " + v._tow + " N", lines: ["Start from a loose rope.", "Wait until it stops by itself."], stop: "Beside the rope, never in line. Stop at 4 kg.", done: "It has stopped" }) }, { num: "amps" }, { num: "shown_n", skip: true }, { num: "scale_kg" }] }
    }
  },
  T4: {
    kilos: "No pull in this test. No shot without the answer about the law and an adult.",
    name: "The distance", q: "How far does it fly, and how much does that change?", now: "Needs the finished launcher, the strong black parts and the answer about the law.", time: "2 hours", unit: "shots", gate: law,
    setup: ["springs", "line", "body", "rail_deg", "start_height_cm", "wind"], setupHelp: "One spring first.", need: true,
    steps: ["Lay a string on the ground from the middle of the rail straight ahead. A towel with a little flour where it should land.", "Shoot as the first building sheet says.", "Find the first touch, not where it stops. Measure from the front edge of the deck along the string, then sideways.", "10 shots without touching the crate, the board or the springs in between. Film each one."],
    safe: ["No spring on the plain PLA parts, also not the first one. An adult at every shot. Glasses.", "Nobody in front, ever. Never shoot with an empty half pipe.", "With the motor: STOP, yellow plug out first. Look from behind. Sled not at the front: loaded, red bar in before a hand comes near."],
    spoils: ["The board had moved", "The wind moved the branches"],
    rows: [["Shots", {}, 10]],
    flow: [{ do: v => ({ title: "Shot " + v.nr, lines: ["Glasses on. The adult is beside you. Nobody in front.", "The film runs.", "After the shot: with the motor first STOP and yellow plug out. Look from behind: is the sled at the front?"], stop: "Never shoot with an empty half pipe.", done: "The shot is done" }) },
      { num: "distance_cm" }, { num: "side_cm" }, { pick: "nose_first", skip: true, q: "Did the nose touch first?" }, { pick: "damage", q: "Anything cracked or loose?" }]
  },
  T5: {
    kilos: "No pull in this test. The rules of the shots count.",
    name: "The speed", q: "How fast does it leave?", now: "Uses the films of the distance test.", time: "1 hour", unit: "films",
    setup: ["springs", "line", "body", "rail_deg", "fps"], need: true, setupHelp: "The same shots as in the distance test.",
    steps: ["A straight stick with marks at 0, 10, 20, 30, 40 and 50 cm lies level under the path. Its 0 mark is 5 cm in front of the rail.", "Phone on a stand 3 m to the side. Film every shot in slow motion.", "Open the film picture by picture. Write the number of the first picture in which the nose is past each mark."],
    safe: ["All rules of the shots. The phone stands there alone: start the film, walk back behind the launcher, then shoot."],
    rows: [["Films", {}, 10]],
    flow: MARKS.map(c => ({ num: "f" + c, skip: c && c !== 50 ? "I cannot see this mark" : false, q: ["First picture with the nose past " + c + " cm?", "The number of the picture."] }))
  },
  /* ---- the small tests: columns in schema.json, predictions and limits in SMALL of analyse.py. The guess of the student comes before every kind of try */
  S1: {
    kilos: "Stop at 1 kg in the cup. It is over the towel, not over your feet.",
    name: "Kitchen table test", q: "Which small anchor digs in?", now: "Not needed for the big scoop: the ten drops decide that. Possible when the small plate is printed.", time: "1 hour", unit: "pulls", mix: true,
    setup: ["material", "tin_l", "tin_w", "tin_d", "friction_g"], setupHelp: "Measure the tin inside. Thread friction: one cup on each end of the thread, thread over the guide, 50 g in one. Fill the other until it sinks, then weigh it.",
    steps: ["Tin at the edge of the table, guide on its rim. Fill in the grains up to 5 mm under the rim. Tape marks for the start and for 20 cm.", "Before every pull: stir with the fork down to the bottom, smooth it, do not press or shake.", "Pour slowly into the cup, a teaspoon each second. Stop when the piece has moved 20 cm, or runs away.", "Weigh the full cup. Did it dig in, or did it slide on top?", "The page says which piece is next. 5 rounds."],
    safe: ["No salt in the eyes. The small edges are sharp. Do not eat the salt afterwards."],
    spoils: ["I forgot to stir", "I poured too fast", "It touched the wall or the floor of the tin"],
    rows: [["Scoop", { shape: "scoop", extra: "none" }, 5], ["Plough", { shape: "plough", extra: "none" }, 5], ["Plate", { shape: "plate", extra: "none" }, 5], ["Block", { shape: "block", extra: "none" }, 5],
      ["Small scoop", { shape: "small", extra: "none" }, 5, "second"], ["Flat scoop", { shape: "flat", extra: "none" }, 5, "second"], ["Scoop with a screw", { shape: "scoop", extra: "screw" }, 5, "screw"]],
    flow: [{ num: "guess", q: v => ["Your own guess first", v._label + ": how many grams in the cup when it has moved 20 cm? Then you see ours."], when: v => !v._guessed },
      { do: v => ({ title: v._label, lines: ["Stir down to the bottom. Smooth it.", v.shape === "plate" ? "Plate upright, its top edge 1 cm under the grains, flat side to the cup." : v.shape === "block" ? "Block on top, 50 g of coins in it." : "Nose 5 mm in the grains, line end on top." + (v.extra === "screw" ? " Small screw taped to the line end." : v.shape === "flat" ? " It is the one with the hole." : ""), "Pour slowly, a teaspoon each second.", "Stop at 20 cm, or when it runs away."], stop: "Stop at 1 kg in the cup.", done: "It is over" }) },
      { num: "cup_g", q: ["The full cup on the kitchen scale?", "With the cup."] }, { pick: "how", q: "What did it do?", when: v => v.shape in P.SMALL.slide }]
  },
  S2: {
    name: "The drill by hand", q: "Does one drill bite? No motor, only your fingers.", now: "Page 4 of the thin folder. Possible today with one printed drill. No motor.", time: "1 to 2 hours with film",
    parts: {
      first: { kilos: "Stop at 1 kg of push. Never harder.", name: "Three tries each", unit: "tries", mix: true, setup: ["dents"], setupHelp: "Seen from the thick end: two dents turn right, one dent turns left.",
        steps: ["Cardboard on the kitchen scale, set it to zero. Press the point on it until it shows 150 g. Again for 1 kg. Learn how each feels.", "Point on the ground, always the same push along the drill, turn slowly, up to 40 turns.", "Write how deep the point is after 10, 20 and 40 turns, in mm along the drill. Go on to 40 also when it is past 2 cm: the wrong way is compared there. No cable plans yet? Stop at 5 cm, that is enough and a yes.", "Three tries are turned the wrong way, on purpose. They show what your hand does alone. A yes counts only if the right way gets 1 cm deeper. The page draws which one is next.", "New spot for every try, 10 cm from the last one. Film from the side, with the ruler beside it.", "Twelve tries in ordinary ground. The dug bed comes only if every try with 1 kg stayed under 1 cm, on another day."],
        safe: ["The point is sharp. Keep the other hand out of its way.", "An adult shows the spot. No cable plans yet? Stop at 5 cm."], spoils: ["I hit a stone", "The point snapped", "I pushed harder than planned", "I turned the wrong way", "It was an old hole"],
        rows: [["ordinary", "Ordinary ground"], ["bed", "Dug bed"]].flatMap(([g, w]) => [[150, 45], [150, 20], [300, 45], [1000, 45]].map(([p, l]) => [w + ", " + (p === 1000 ? "1 kg" : p + " g") + (l === 20 ? ", flat" : ""), { ground: g, push_g: String(p), lean_deg: String(l), turned: "right" }, 3].concat(p === 300 ? ["old"] : g === "bed" ? ["bed"] : [])).concat(g === "ordinary" ? [[w + ", 150 g, WRONG WAY", { ground: g, push_g: "150", lean_deg: "45", turned: "wrong" }, 3]] : [])).concat([["Watered spot, 1 kg", { ground: "ordinary", push_g: "1000", lean_deg: "45", turned: "right", wet: "watered" }, 3, "dry"]]), flow: null },
      repeat: { kilos: "Stop at the push that the page says. Never over 1 kg.", name: "The drill again", now: "Page 6 of the thin folder, when your calendar says \"The drill again\". The page asks for what your door needs.", unit: "tries", mix: true, setup: ["dents"], setupHelp: "Seen from the thick end: two dents turn right, one dent turns left.",
        steps: ["Only after the first twelve tries. Your door says what comes now, the page knows it.", "Door YES: ten leaning with 150 g, ten flat with only 50 g. Learn 50 g on the kitchen scale, 40 to 60 is good. Under 5 of 10 with 50 g: door HALF, and ten more flat with 90 g.", "Door HALF: the lowest push that said yes, ten times, in the ground where it said yes. No yes at all: 1 kg in the dug bed.", "Perhaps your hand did it: 150 g, five times the right way, five times the wrong way.", "Door NO: the other drill, in a second place, 1 kg: five in ordinary ground, five in the dug bed.", "After each of the first five leaning tries: 10 cm beside it only press, as long as the turning took, do not turn. Write that depth into the note, or on page 6."], safe: ["The point is sharp. Keep the other hand out of its way.", "An adult shows the spot. No cable plans yet? Stop at 5 cm."], spoils: ["I hit a stone", "The point snapped", "I pushed harder than planned", "I turned the wrong way", "It was an old hole"],
        rows: [["Ordinary ground, 150 g", "ordinary", 150, 45, "right"], ["Ordinary ground, 150 g, WRONG WAY", "ordinary", 150, 45, "wrong"], ["Ordinary ground, 50 g, flat", "ordinary", 50, 20, "right"], ["Ordinary ground, 90 g, flat", "ordinary", 90, 20, "right"], ["Ordinary ground, 150 g, flat", "ordinary", 150, 20, "right"], ["Ordinary ground, 300 g", "ordinary", 300, 45, "right"], ["Ordinary ground, 1 kg", "ordinary", 1000, 45, "right"], ["Dug bed, 150 g", "bed", 150, 45, "right"], ["Dug bed, 150 g, flat", "bed", 150, 20, "right"], ["Dug bed, 300 g", "bed", 300, 45, "right"], ["Dug bed, 1 kg", "bed", 1000, 45, "right"]].map(([w, ground, p, l, turned]) => [w, { ground, push_g: String(p), lean_deg: String(l), turned }, m => againGoal([ground, p, l, turned], m), "again2"]), flow: null }
    }
  },
  S3: {
    kilos: "Stop at 5 kg, with the long point at 3 kg. The plastic can snap.",
    name: "Three small screws by hand", q: "Do they hold what your rover needs?", now: "Only when the first hour was unclear. With the two printed screws and a luggage scale.", time: "30 minutes", unit: "screws", soil: true,
    setup: ["rover_kg"], setupHelp: "A rover presses only as hard as it is heavy. So push and mark belong together: 2 kg presses with 0.6 and has to be held with 1.8 kg, 3 kg with 0.9 and 2.5, 5 kg with 1.5 and 4.",
    steps: ["Settled garden soil, not dug, no thick grass. Learn on the kitchen scale how the push of your rover feels: 0.6 kg for 2 kg, 0.9 kg for 3 kg, 1.5 kg for 5 kg.", "Handle on, press only as hard as that, turn right until it goes no deeper. 13 turns at most.", "All the way in: eye over the head, handle on top, screwed tight. Not all the way: no eye. Tie a cord round the screw right at the ground.", "Hook the scale in. Pull at the depth it reached, level and slowly. Write the highest kg.", "2 of 3 must hold: 1.8 kg for a 2 kg rover, 2.5 for 3 kg, 4 for 5 kg. If not: three with the long point, and then all 3 must hold, because it is a second chance. For a 5 kg rover there is no second chance, the long point may only be pulled to 3 kg.", "Out again: turn left about 13 turns, then lift. New spot, 50 cm away."],
    safe: ["Glasses on. Nobody in line with the pull.", "Ask first: no cable or pipe under that spot."],
    spoils: ["I hit a stone", "I pushed much harder than planned"],
    rows: [["Short point", { tip: "short" }, 3], ["Long point", { tip: "long" }, 3, "long"]],
    flow: [{ num: "guess", q: v => ["Your own guess first", v._label + ": how many kg will it hold? Then you see ours."], when: v => !v._guessed },
      { do: v => ({ title: v._label + ", screw " + v.nr, lines: ["New spot. Press with " + P.SMALL.screw_rover[v.rover_kg || "5"][0] + " kg, never harder.", "Turn right until it goes no deeper, 13 turns at most.", "Do not pull yet."], stop: "Glasses on. Stop at " + P.SMALL.screw_stop_kg[v.tip] + " kg when you pull.", done: "It is in, or it stopped" }) },
      { pick: "stopped", q: "Why did it stop?" }, { num: "depth_cm", q: ["How deep is it?", "10 cm minus the gap under the rim. Also when it is only 4 cm."] },
      { do: v => ({ title: "Now pull", lines: [v.stopped === "in" ? "Eye over the head, handle on top, screwed tight." : "No eye. Cord round the screw, right at the ground.", "Pull level and slowly."], stop: "Stop at " + P.SMALL.screw_stop_kg[v.tip] + " kg. Never more. Nobody in line with the pull.", done: "The pull is over" }) },
      { pick: "ended", q: "What ended the pull?" }, { num: "peak_kg" }]
  },
  S4: {
    kilos: "Stop at 5 kg: the cart can tip. With the line tied to the cart itself stop at 2.5 kg.",
    name: "Winch rescue", q: "Does the hand winch pull the stuck cart out?", now: "Possible when the winch, its foot, the short crank and the test cart are printed.", time: "1 hour", unit: "pulls", soil: true,
    steps: ["Cart, winch and three sand bags, all tied down, two at the back: 3 kg together. Lighter? Do not start, it tips too early. The line leaves low, 47 mm above the ground.", "Pull 0: tie the line to the cart itself and wind. The cart must stand still. If it moves, your hand pushes it.", "Pull 1: on the floor, a loop of cord low round one leg of a heavy table. The table moves? Stop.", "Pulls 2 to 6: wiggle the cart 2.5 cm into the sand, no deeper, else the handle hits the sand. Anchor 1.5 m in front: a stick 2 cm thick, 20 cm deep.", "Other hand flat on the front LEFT corner of the deck, in front of the circle of the crank. Press only when the left wheels get light, from about 2.5 kg, and write P into the note. Wind slowly. Read the highest kg, then measure how far cart and anchor moved.", "The order is fixed."],
    safe: ["Two people. There is no ratchet: never let go of a tight crank, it spins back and hits. Stop means: hold the crank, then turn it slowly back until the line is loose. It slips out of your hand? Do not grab it, hand and face away. The pencil is only for a pause, up to 3 kg.", "Stop when a wheel lifts or the plastic turns white.", "Glasses on. No gloves at the crank, no loose sleeve, face never over it. Nobody in line with the line."],
    spoils: ["I pushed the cart", "The line caught on something", "I let go of the crank"],
    rows: [["Line tied to the cart", { kind: "tied" }, m => { const g = m.filter(r => r.kind === "tied" && r.left_out !== "yes"); return g.length && num(g[g.length - 1].cart_cm) > P.SMALL.winch_tied_cm ? g.length + 1 : Math.max(1, g.length); }],
      ["On the floor", { kind: "floor" }, 1], ["Wheels free, 2.5 cm in the sand", { kind: "free" }, m => { const g = m.filter(r => r.kind === "free" && r.left_out !== "yes"), k = g.filter(r => num(r.cart_cm) >= P.SMALL.winch_out_cm && num(r.slip_cm) < P.SMALL.winch_slip_cm).length; return g.length > 5 || (g.length === 5 && k === 3) ? 10 : 5; }],
      ["Wheels locked, stick", { kind: "locked" }, 1, "old"], ["Wheels free, screw or scoop", { kind: "other" }, 1, "old"]],
    flow: [{ num: "guess", q: v => ["Your own guess first", v._label + ": the highest pull in kg? Then you see ours."], when: v => !v._guessed },
      { do: v => ({ title: v._label, lines: { tied: ["Tie the line to the cart itself.", "Wind until 2.5 kg. The cart must stand still."], floor: ["Cart on the floor, line low round one leg of a heavy table.", "Wind slowly."], free: ["Wiggle the cart 2.5 cm into the sand, no deeper: else the handle hits the sand.", "Scoop a groove under the handle. Wheels turn freely.", "Stick 1.5 m in front, 20 cm deep.", "Wind slowly until it is out."] }[v.kind].concat("Other hand flat on the front left corner. Press only when the left wheels get light."), stop: "Stop at " + P.SMALL.winch_stop_kg[v.kind] + " kg, when a wheel lifts, or when plastic turns white. Never let go of a tight crank.", done: "It is over" }) },
      { num: "peak_kg" }, { num: "cart_cm", q: ["How far did the cart move?", "0 if it stood still."] }, { num: "slip_cm", q: ["How far did the anchor slip?", "0 if it stood still."] }, { pick: "gave", q: "What gave way?" }]
  },
  S5: {
    kilos: "Stop at 3 kg. The plastic can snap.",
    name: "The first hour, small screw", q: "How deep does it go, and does it hold?", now: "Possible today with the small red screw, its key and a luggage scale.", time: "1 hour", unit: "tries", soil: true,
    steps: ["Settled garden soil, not dug. Twelve sticks in one straight row, 50 cm apart. Every stick is one try, stones too: the rover would have met them.", "Learn the push on the kitchen scale: 0.6 kg is a 2 kg rover, 0.9 kg a 3 kg rover, 1.5 kg a 5 kg rover. Again before every try.", "Line round the neck of the screw, the rest lies loose. Key over the head. Press, turn right until it goes no deeper in two turns.", "Measure the depth. Then turn it a quarter turn with the luggage scale at one end of the key: the highest grams.", "Let go: does the key slide off by itself?", "Pull level and slowly at the depth it reached. Stop at 3 kg. Then key on, turn left, out.", "Tries 10 to 12: first knock a 6 mm rod 10 cm straight down and pull it out. Write the number of blows into the note."],
    safe: ["An adult is there. Glasses on. Nobody in line with the pull.", "Ask first: no cable or pipe under that spot.", "Never press harder to get it in."],
    spoils: ["I pressed harder than planned", "The line was tied wrong"],
    order: [0, 1, 2, 0, 1, 2, 0, 1, 2, 3, 3, 3],
    rows: [["0.6 kg of push", { press_kg: "0.6", hole: "no" }, m => hourGoal(m, "0.6|no")], ["0.9 kg of push", { press_kg: "0.9", hole: "no" }, m => hourGoal(m, "0.9|no")], ["1.5 kg of push", { press_kg: "1.5", hole: "no" }, 3], ["Hole first, 0.9 kg", { press_kg: "0.9", hole: "yes" }, m => hourGoal(m, "0.9|yes")]],
    flow: [{ num: "guess", q: v => ["Your own guess first", v._label + ": how many cm deep will it go, of 10? Then you see ours."], when: v => !v._guessed },
      { do: v => ({ title: v._label, lines: (v.hole === "yes" ? ["Next stick. Knock the rod 10 cm straight down, count the blows, pull it out."] : ["Next stick in the row."]).concat("Line round the neck, key over the head.", "Press with " + v.press_kg + " kg, turn right, until it goes no deeper in two turns."), stop: "Never press harder. Glasses on.", done: "It goes no deeper" }) },
      { num: "depth_cm", q: ["How deep is it?", "In cm. All the way in is 10."] }, { pick: "line", q: "The line: still loose, or wound round the neck?" },
      { num: "turning_g", skip: "Not measured", q: ["How hard does it turn?", "Scale into the hole at one end of the key, square to it. A quarter turn, the highest grams."] }, { pick: "key", q: "Pull the key gently toward its open side. Does it slide off?" },
      { do: v => ({ title: "Now pull", lines: ["Scale into the line. Level and slowly.", "Pull it at the depth it has."], stop: "Stop at 3 kg. Nobody in line with the pull.", done: "The pull is over" }) },
      { pick: "ended", q: "What ended the pull?" }, { num: "peak_kg" }]
  },
  S6: {
    kilos: "No pull here. Never drop the big scoop, never throw one.",
    name: "How does the scoop land?", q: "Ten drops from 1 m: does its nose come down first?", now: "Only for the question how it lands. Possible when the quick scoop is printed.", time: "10 minutes", unit: "drops",
    setup: ["ground"], setupHelp: "Tape 3 screws M3 x 8 flat on the blade near the nose, 3 more at the line end. Nose wrapped twice with tape.",
    steps: ["Only on dry sand, or on soil that you loosened 5 cm deep.", "Hold it at arm's length, 1 m above the ground, feet well back. Each time another way up. Let go, do not help it.", "Yes: the nose touches the ground, and the screws on the nose look up or sideways.", "Look at the front of the blade after every drop: a crack ends the test.", "8 or more of 10: passed. 5 or fewer: dead. 6 or 7: ten more, and 15 of all 20 must be a yes."],
    safe: ["Glasses on. Closed shoes, nobody else within 2 m."],
    spoils: ["I threw it or helped it", "It hit my foot or a stick"],
    rows: [["Drop", {}, m => { const g = m.filter(r => r.left_out !== "yes"); return g.length >= 10 && (k => k > P.SMALL.drop_dead && k < P.SMALL.drop_pass)(g.slice(0, 10).filter(r => r.nose === "yes").length) ? 20 : 10; }]],
    flow: [{ num: "guess", q: () => ["Your own guess first", "In how many of 10 drops does the nose come down first? Then you see ours."], when: v => !v._guessed },
      { do: v => ({ title: "Drop " + v.nr, lines: ["1 m high, arm's length. Another way up than before.", "Let go. Do not help it."], stop: "Feet well back. A crack in the blade ends the test.", done: "It lies there" }) },
      { pick: "nose", q: "Is the nose on the ground, its screws up or sideways?" }]
  },
  S7: {
    kilos: "Stop at 650 g in the cup. It is over the towel, not over your feet.",
    name: "Wheel test at the table", q: "Blocked or turning: which wheels need less pull?", now: "Possible when the small cart is printed.", time: "1 hour", unit: "pulls",
    setup: ["material", "friction_g"], setupHelp: "Cart with coins: 185 g without the wires. On the bare table it rolls with less than 15 g. Tin and thread check as in the kitchen table test: 50 g in one cup, what is in the other when it sinks?",
    steps: ["Stir down to the bottom, smooth it, 5 mm under the rim. Do not press or shake.", "All four wires in, also for turning. Rear wheels 1 cm from the back wall. Wiggle it down until the salt reaches the middle of the screw holes.", "Turning: now pull the four wires out, straight and gently. Blocked: leave them in.", "Pour slowly, a teaspoon each second. Stop when the cart has moved 4 cm or runs away. Weigh the full cup.", "The order is drawn already. Something went wrong? The whole round again: the page asks for a new round by itself.", "Blow the salt out of the wheels before the next pull. 8 rounds."],
    safe: ["Glasses on, the wire ends are sharp.", "No salt in the eyes. Do not eat the salt afterwards."],
    spoils: ["The thread came off", "A wheel hit the wall", "I forgot to stir", "I poured too fast"],
    rows: [["Blocked", { wheels: "blocked" }, m => wheelGoal(m, "blocked")], ["Turning", { wheels: "turning" }, m => wheelGoal(m, "turning")]],
    flow: [{ num: "guess", q: v => ["Your own guess first", v._label + ": how many grams in the cup when the cart has moved 4 cm? Then you see ours."], when: v => !v._guessed },
      { do: v => ({ title: "Round " + v.round + ", " + v.wheels, lines: ["Stir, smooth. Wires in, set the cart down, wiggle it in to the middle of the screw holes.", v.wheels === "turning" ? "Now pull all four wires out, straight and gently." : "Leave the four wires in.", "Pour slowly, a teaspoon each second.", "Stop at 4 cm, or when it runs away."], stop: "Stop at 650 g in the cup.", done: "It is over" }) },
      { num: "cup_g", q: ["The full cup on the kitchen scale?", "With the cup. Stopped at 650? Type 650."] }]
  },
  S8: {
    kilos: "No pull here. Nobody pulls on a cord, the helper only turns the wheels.",
    name: "Ribs on the wheels", q: "Does the cart come farther with ribs?", now: "Second sand morning, after the scoop. Possible when the four rib rings are printed.", time: "half an hour", unit: "drives",
    steps: ["Cart 3 kg, the four sticks tied on, pins out. All four rings need 8 screws, 2 in each: with fewer half a ring falls off.", "Smooth the loose sand, set the cart on it, put a stick in the sand beside the front axle.", "The helper turns all four wheels from 10 to 2 o'clock in 4 seconds. Measure how far the axle came, in cm.", "New place for every drive. Order: smooth, ribs, ribs, smooth, smooth, ribs, and so on. 5 pairs.", "Something went wrong? The whole pair again: the page asks for a new pair by itself."],
    safe: ["Glasses on. An adult is there."],
    spoils: ["The wheels were turned too fast or too slow", "A stick came off", "A ring was loose"],
    rows: [["Smooth wheels", { wheels: "smooth" }, m => ribGoal(m, "smooth")], ["Ribs", { wheels: "ribs" }, m => ribGoal(m, "ribs")]],
    flow: [{ num: "guess", q: v => ["Your own guess first", v._label + ": how many cm will the cart come? Then you see ours."], when: v => !v._guessed },
      { do: v => ({ title: "Pair " + v.round + ", " + (v.wheels === "ribs" ? "with ribs" : "smooth"), lines: ["New place, smooth the sand, set the cart on it.", "A stick in the sand beside the front axle.", "Turn all four wheels from 10 to 2 o'clock in 4 seconds."], stop: "No cord, nobody pulls.", done: "The wheels were turned" }) },
      { num: "way_cm", q: ["How far did the axle come?", "In cm, from the stick. 0 if it stood still."] }]
  },
  S9: {
    kilos: "No pull with the scale here. Cup and salt together weigh 50 g.",
    name: "Does the small scoop bite?", q: "8 of 10? Then print the big one.", now: "Page 9 of the thin folder, for the kitchen table. Only if you get to dry sand in January. Possible when small_scoop_sharp is printed (42 minutes).", time: "one and a half hours if line A says yes, two and a half if not", unit: "tries",
    setup: ["material"], setupHelp: "Tin taped at the table's edge, dry salt up to 5 mm under the rim. A round stick taped across the short rim over the edge. Thread through the hole at the end of the arm, over the stick, then a loop for the cup. Cup and salt together 50 g.",
    steps: ["Before every try: cup off, scoop out, stir to the bottom, smooth, do not press.", "Line A: a die says which side looks down: 1 nose, 2 flat blade, 3 hoop, 4 left side, 5 right side, 6 rear edge. Thread loose. Let it fall from 30 cm above the salt, close to the wall far from the stick.", "Pull the thread down slowly until the scoop has moved 10 cm, or stops by itself.", "Hang the cup on, let go gently. It must hang free. Mark the thread at the stick with a bit of tape. Count slowly to ten.", "Bitten: the mark moved less than 1 cm, it stands still, and the scoop does not lie on its hoop. All else is not bitten, also still creeping, also in doubt.", "8 bitten in a line: enough. 3 not bitten: 8 cannot be reached any more, next line. The page tells you when.", "Film one try from the side: shot R.", "Line A 8: print the big one. Else line B, laid down by hand. Else line C, with coins."],
    safe: ["Glasses on, also for the helper. No salt in the eyes. Do not run a finger along the edge. Do not eat the salt afterwards."],
    spoils: ["It hit a wall", "It missed the tin", "Its nose touched the wall by the stick", "I forgot to stir"],
    rows: [["A. Dropped", { start: "air30" }, biteGoal("air30")], ["B. Laid down by hand", { start: "hand" }, biteGoal("hand"), "hand"], ["C. By hand, 8 g of coins", { start: "coins" }, biteGoal("coins"), "coins"], ["E. Dropped with the coins", { start: "coins30" }, biteGoal("coins30"), "again"], ["From 1 m", { start: "air100" }, biteGoal("air100"), "metre"]],
    flow: [{ num: "guess", q: v => ["Your own guess first", v._label.replace(/^[A-E]\. /, "") + ": how many of 10 will bite?" + (v.start === "air30" ? " Then you see ours." : "")], when: v => !v._guessed },
      { do: v => ({ title: v._label + ", try " + v.nr, lines: ["Cup off, scoop out, stir to the bottom, smooth."].concat({ air30: ["Throw the die: 1 nose, 2 flat blade, 3 hoop, 4 left, 5 right, 6 rear edge. That side looks down.", "Thread loose. Let it fall from 30 cm, close to the wall far from the stick."], coins30: ["The 8 g of coins stay taped on top of the blade.", "Throw the die: 1 nose, 2 flat blade, 3 hoop, 4 left, 5 right, 6 rear edge. That side looks down.", "Thread loose. Let it fall from 30 cm, close to the wall far from the stick."], air100: ["Throw the die: that side looks down. Let it fall from 1 m, close to the wall far from the stick."], hand: ["Lay it down by hand at the wall far from the stick: blade below, nose 5 mm in."], coins: ["8 g of coins taped on top of the blade.", "Lay it down by hand at the wall far from the stick: blade below, nose 5 mm in."] }[v.start], "Pull the thread down slowly for 10 cm, or until it stops.", "Cup on, let go gently, mark the thread at the stick, count to ten."), stop: "The cup hangs free, a hand above the towel.", done: "I counted to ten" }) },
      { pick: "bite", q: "Has it bitten?" }]
  }
};
{
  const flat = v => num(v.lean_deg) < 30, kg = v => num(v.push_g) === 1000 ? "1 kg" : num(v.push_g) + " g", shallow = (v, ...k) => k.every(n => !(num(v[n]) > P.SMALL.bite_yes_mm));
  const many = (d, v) => d.part === "repeat" ? String(againGoal([v.ground, num(v.push_g), num(v.lean_deg), v.turned || "right"], [])) : "3";
  Object.keys(TESTS.S2.parts).forEach(part => { TESTS.S2.parts[part].flow = [
    { num: "guess", q: v => ["Your own guess first", v._label + ": how many of " + many({ part }, v) + " tries go in past 2 cm? Then you see ours."], when: v => !v._guessed },
    { pick: "wet", when: v => !v._wet, q: v => (v.ground === "bed" ? "The dug bed today" : "The ground today") + ": dry or moist?", help: "Take a pinch from 5 cm deep. It falls apart like dust: dry. It holds together: moist." },
    { do: v => ({ title: v._label, lines: ["New spot, 10 cm from the last one.", flat(v) ? "Hold the drill low, about 20 degrees to the ground." : "Lean the drill to about 45 degrees.", "Push along the drill with " + kg(v) + ". Turn " + ((v.dents === "one") === (v.turned !== "wrong") ? "LEFT" : "RIGHT") + ", slowly, 10 turns." + (v.turned === "wrong" ? " That is the wrong way, on purpose. The same push as always." : "")], stop: "Stop at " + kg(v) + " of push. Never harder when it does not go in.", done: "10 turns are done" }) },
    { num: "mm10", q: ["How deep after 10 turns?", "In mm along the drill. Not in at all is 0."] },
    { num: "mm20", q: ["10 more turns. How deep after 20?", "The same push. No cable plans yet? Stop at 5 cm and type 50."] },
    { num: "mm40", q: ["20 more turns. How deep after 40?", "The same push. Stopped at 5 cm? Type 50."] },
    { pick: "going", when: v => !shallow(v, "mm10", "mm20", "mm40"), q: "It is past 2 cm. Is it still going deeper?" },
    { num: "pull_kg", skip: "Not pulled", when: v => part === "first" && v.ground === "ordinary" && !flat(v) && v.turned !== "wrong", q: ["Pull it there: how many kg?", "Leave the drill in. Glasses on. Cord round it at the ground, pull level and low, on the side the point looks to. Highest number. Falls over: 0. Stop at 3 kg or 2 cm. It may stay empty."] }]; });
}
/* the first hour: ten more tries with the push that held two of three */
const hourGoal = (m, k) => { const o = doS5(clean({ S5: m }).rows.S5, LAST ? LAST.R.T0 : {})[0]; return o && o.more === k ? P.SMALL.hour_first + P.SMALL.hour_more : P.SMALL.hour_first; };
/* the wheel test: whole rounds. A pull whose partner was spoiled is lost with it, so one more of its kind is needed */
const wheelRounds = m => { const bad = new Set(m.filter(r => r.left_out === "yes").map(r => +r.round)), by = {}; m.filter(r => r.left_out !== "yes").forEach(r => { (by[+r.round] = by[+r.round] || {})[r.wheels] = 1; }); return { bad, by, lost: k => Object.keys(by).filter(r => bad.has(+r) && by[r][k]).length }; };
const ribGoal = (m, k) => P.SMALL.rib_n + wheelRounds(m).lost(k);
const wheelGoal = (m, k) => { const o = doS7(clean({ S7: m }).rows.S7)[0]; return (o && (o.verdict === "more" || o.rounds > P.SMALL.wheel_n && o.ratio.length && o.middle >= P.SMALL.wheel_low && o.middle <= P.SMALL.wheel_more && o.wins < P.SMALL.wheel_clear) ? 2 : 1) * P.SMALL.wheel_n + wheelRounds(m).lost(k); };
const FIRST_RIBS = [0, 1, 0, 1, 0];                                       /* the sheet: smooth, ribs, ribs, smooth, smooth, ribs ... */
const FIRST_TURN = [1, 1, 1, 0, 0, 1, 0, 0];                            /* drawn once, on the sheet: rounds that begin with turning wheels */
const PULLS = ["../docs/next_version/anchor_tests/results/ENTER_PULLS.html", "https://claude.ai/artifact/2FV5dfQTLadQbFGZfgpnL3"];      /* the other page: beside this one in the folder, or on the phone */
const SOON = [["Garden pull test", "Thick stick, long screw, middle stick: not on this page. They have their own page, it is called Garden pull test. First morning rounds 1 to 6, second morning 7 to 12, 90 minutes each. The days stand in your calendar.", PULLS], ["Test cart in the sand", "Type it into the page Garden pull test, under sand test. Not here, so that no number stands twice.", PULLS], ["These stay on paper", "How hard is the ground (the thin rod), pulling the drill where it stands, and the five pulls of the big scoop when they are not part of a sand morning. Take a photo of the sheet."]];      /* tests whose sheet is not fixed yet: [name, one line]. They show on the first page, and nothing can be typed in */
const HOME = [["Small tests", ["S2", "S5", "S9", "S3", "S1", "S7", "S6", "S8", "S4"]], ["With things from the house", ["T9", "T7", "T0", "T8"]], ["With the dart", ["T1", "T2", "T3"]], ["With the launcher", ["T6", "T4", "T5"]]];
/* when something goes wrong: one short rule each. The garden sheet and the help page use the same words */
const TROUBLE = {
  slipped: "**The cord slips off:** press \"This try is spoiled\", reason \"slipped\". One more in its place. Both stay in the list.",
  numbers: "**Two people read two numbers:** the one who does not look at this page decides. Your own number goes into the note.",
  rain: "**Rain in the middle of a round:** press \"This try is spoiled\", reason \"stopped, rain\". Another day the whole round again, as another soil: wet ground has its own number. Nothing is deleted.",
  spot: "**The screw turns on the spot:** that is a result, it counts. Choose \"it only dug a hole\", pull it there all the same. Photo of the depth, the thread and the hole."
};
const TROUBLE_AT = { S1: ["slipped", "numbers"], S2: ["numbers", "rain"], S3: ["slipped", "numbers", "rain", "spot"], S4: ["slipped", "numbers", "rain"], S5: ["numbers", "rain", "spot"], S7: ["slipped", "numbers"], S8: ["numbers", "rain"], T1: ["numbers", "rain"], T2: ["slipped", "numbers", "rain"], T9: ["slipped", "numbers", "rain"] };
/* what the answers are called, for "with and without the spoiled tries" */
const END_WORDS = { wrong: "not farther", easy: "too easy", strong: "a strong yes", lies: "yes, laid down by hand", go: "go on", cannot: "this rover cannot set it", hole: "hole first", nohole: "hole first is not worth it", drop: "drop the small screw", wheel: "wheel test first", mixed: "no rule", dead: "dead", again: "ten more", low: "turning does not help", helps: "turning helps", two: "turning helps a lot", more: "not shown, 8 more", over: "over 650 g", digs: "digs in", weak: "digs too little", slides: "slides", held: "held", yes: "door YES", no: "door NO", hand: "door HALF, perhaps the hand did it", check: "does not fit together", "half A": "door HALF, road A", "half B": "door HALF, road B", "half open": "door HALF", slide: "passed", slide_long: "passed with the long point", long: "short point not passed", stop: "both points failed", works: "it works", fails: "it does not work", open: "open", cure: "the hand pushes the cart",
  in: "the sum fits", out: "the sum is wrong", unclear: "not clear", limit: "held to the limit", dart: "the dart holds more", other: "the other one holds more", none: "no clear difference", few: "too few" };
const SPOILS = ["Slipped: the cord came off", "Stopped, rain", "The scale froze or slipped", "Somebody touched it", "I typed the wrong try in"];
