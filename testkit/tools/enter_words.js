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
    name: "The soil", q: "What soil is it?", now: "Possible today. Start with the jar, it needs 2 days.", time: "1 hour a soil", unit: "sheets",
    steps: ["Jar: a third soil, water to three quarters, a teaspoon of washing-up liquid. Shake 3 minutes, put it down.", "Tin: fill it with the ground, level, and weigh it. Dry the soil in the oven, 3 hours at 105 degrees, and weigh again.", "Rod: tip 50 cm above the ground, let go. Five times, beside the pulls.", "Hands: press your thumb into a fresh cut. Knead a wet lump into a ribbon."],
    safe: ["Ask an adult before the oven goes on. The tin is hot and has sharp edges.", "Closed shoes when the rod drops."], cards: [
      ["Jar", ["jar_sand_mm", "jar_silt_mm", "jar_total_mm"], "Mark the height of the settled layer after 1 minute, 2 hours and 2 days."],
      ["Tin and oven", ["tin_ml", "tin_g", "wet_g", "dry_g"], "Dry again for 30 minutes until it loses less than 1 g. Keep the last number."],
      ["Rod", ["rod_mm", "rod_g", "drop_cm", "rod1_mm", "rod2_mm", "rod3_mm", "rod4_mm", "rod5_mm"], "Five drops, 20 cm apart. At an angle? Do it again and write it down."],
      ["Hands", ["thumb", "ribbon_mm"], "The fist, the thumb, the nail: choose the line that fits."]]
  },
  T9: {
    name: "The stick test", q: "How strong is the soil?", now: "Possible today. A stick, a scale, half an hour.", time: "half an hour a soil", unit: "pulls", soil: true,
    setup: ["stick_mm", "deep_mm", "limit_kg"], setupHelp: "A round wooden stick, best 20 mm thick, with a pen ring 100 mm from its lower end.",
    steps: ["Push or tap the stick in, upright, down to the ring. It wobbles? New spot.", "Loop of cord round it, right at the ground. Hang the scale into the loop.", "Pull level along the ground, half a kilo more each second. In sand 0.1 kg.", "It tips over: write the highest number. It still holds at your limit: stop.", "10 pulls in each soil, half a metre from every hole and foot mark."],
    safe: ["Glasses on. Legs apart, the stick lets go suddenly.", "Nobody behind you, no wall behind you.", "Never over 20 kg."],
    spoils: ["The cord sat too high on the stick", "I pulled upwards, not level", "The hole was wide, the stick wobbled"],
    rows: [["Stick", {}, 10]],
    flow: [{ do: v => ({ title: "Pull " + v.nr, lines: ["Fresh spot, half a metre from every hole and foot mark.", "Stick in to the ring. Cord right at the ground.", "Pull level and slowly."], stop: "Glasses on. Nobody behind you. Stop at " + num(v.limit_kg) + " kg.", pace: true, done: "The pull is over" }) },
      { pick: "stopped_by", q: "How did it end?" }, { num: "peak_kg" }]
  },
  T1: {
    name: "The drills", q: "Do the drills bite?", time: "45 minutes a soil", soil: true,
    parts: {
      hand: { name: "One drill in your hand", now: "Possible with one plastic drill and one motor.", unit: "tries",
        steps: ["Motor off. Press the tip on the kitchen scale until it shows 20 g, 150 g, 300 g. Learn how each feels.", "Lean the drill to about 45 degrees, tip on the ground. Motor on, push as you learned.", "Yes means: past 2 cm and still going, within 40 seconds, with the same push. Under 1 cm after 40 seconds: no.", "Let it go on until it stops by itself. Measure how deep it is.", "5 tries for each push, each in a fresh spot 10 cm away."],
        safe: ["No gloves, no long hair, no loose sleeves near a turning drill.", "Battery out before you touch the drill. Tape over every bare wire end."],
        spoils: ["I pushed harder when it did not bite", "It was an old hole", "The battery was low"],
        rows: [["45 degrees, 20 g", { lean_deg: "45", push_g: "20" }, 5], ["45 degrees, 150 g", { lean_deg: "45", push_g: "150" }, 5], ["45 degrees, 300 g", { lean_deg: "45", push_g: "300" }, 5], ["20 degrees, 150 g", { lean_deg: "20", push_g: "150" }, 5]],
        flow: [{ do: v => ({ title: "Push " + num(v.push_g) + " g, lean " + num(v.lean_deg) + " degrees", lines: ["Fresh spot, 10 cm from the last one.", "Press on the kitchen scale first until you feel the " + num(v.push_g) + " g.", "Do not push harder when it does not bite."], stop: "No gloves, no loose hair or sleeves near the drill.",
            watch: { start: "Motor on", late: 40, lateText: "40 seconds are over. Not past 2 cm: that counts as no.", ends: [["Past 2 cm and still going", { went_in: "yes" }, "seconds"], ["It does not bite", { went_in: "no" }, "seconds"]] } }) },
          { num: "depth_mm", skip: true, q: ["It stopped by itself. How deep is it?", "Along the drill, in mm."] }, { pick: "tip", skip: true, q: "What did the tip do?" }] },
      dart: { name: "The whole dart", now: "Possible when the dart is wired and has passed its bench test.", unit: "tries", mix: true,
        steps: ["Belly down, fresh spot half a metre away. Press AUTO.", "Yes means: both drills 40 mm deep, tail flat, both arms down on their stops, the page says ANCHORED.", "Half of the tries with a slack rope, half with a gentle pull of 200 to 300 g. The page says which.", "Write the depth of the less deep drill, and how far it crept back."],
        safe: ["Arms not fully down on their stops: nobody pulls harder than half a kilo. The pull then lands on the small gear of the arm motor.", "Battery out before you touch a drill."],
        spoils: ["The battery was low", "It was an old hole", "Somebody pulled on the rope"],
        rows: [["Slack rope", { pull_g: "0" }, 10], ["Gentle pull", { pull_g: "250" }, 10]],
        flow: [{ do: v => { const slack = num(v.pull_g) === 0; return { title: slack ? "Slack rope" : "Gentle pull, 200 to 300 g", lines: slack ? ["Fresh spot, half a metre away. Belly down.", "The rope lies loose. Nobody touches it.", "Press AUTO."] : ["Fresh spot, half a metre away. Belly down.", "Stand 1 m behind the dart, hold the scale low. Keep it at 200 to 300 g all the time.", "Press AUTO."], stop: "Never harder than half a kilo while the arms are not down on their stops.",
            watch: { start: "AUTO is pressed", ends: [["ANCHORED, both drills in", { went_in: "yes" }, "seconds"], ["It gave up", { went_in: "no" }, "seconds"]] } }; } },
          { num: "depth_mm", skip: true, q: ["How deep is the less deep drill?", "In mm. Yes needs 40 or more."] }, { num: "creep_mm", skip: true }] }
    }
  },
  T2: {
    name: "Dart against plough", q: "Does the dart hold more than a plough of the same weight? In dry sand also: more than the light scoop?", now: "Possible when the dart drills itself in and the plough is printed.", time: "2 hours a soil", unit: "pulls", soil: true, mix: true, soils: 2,
    setup: ["limit_kg", "rope_height_cm", "rope_dist_cm"], setupHelp: "Set it up once. It stays the same for all pulls.",
    steps: ["Weigh both. Fill coins into the plough until it weighs the same as the dart, 5 g apart at most.", "Rope to the scale, hook 40 cm high and 4 m from the anchor. The stake 2 m behind the scale. Cord from the scale round it. You pull from the side.", "Fold a flag of tape on the rope. Tape measure beside it, 0 at the flag. Film scale, flag and tape in one picture.", "Pull slowly, half a kilo more each second. In sand 0.1 kg. It moves? Go on to 120 cm, 1 cm a second.", "Play the film. Number 1: the highest pull before the flag is at 5 cm. Number 2: the highest of the whole film.", "10 pulls with each in every soil, the same day. The page says which one is next.", "Two soils decide: settled moist soil, and loose dry sand above the tide line or in a sandpit. In dry sand the light scoop is pulled too, as it is. Both answers count, whatever comes out."],
    safe: ["PLA dart: never over 4 kg. Strong black dart: never over 8 kg. The others get the same limit.", "Both arms fully down on their stops before anybody pulls harder than half a kilo.", "Nobody in line with the rope: the anchor can fly back. Glasses. Gloves only when no drill turns.", "Light scoop: never over 5 kg."],
    spoils: ["There was a jerk", "The rope caught on something", "The film did not work", "It was an old spot"],
    gate: { title: "Before the first pull today", ticks: ["The line pull test is passed.", "The plough weighs the same as the dart, 5 g apart at most.", "Glasses on. Nobody stands in line with the rope: the anchor can fly back.", "The cord goes round the stake. I pull from the side."] },
    rows: [["Dart", { anchor: "dart", leg: "on" }, 10], ["Plough", { anchor: "plough", leg: "none" }, 10], ["Scoop", { anchor: "scoop", leg: "none" }, 10, "sand_dry"]],     /* the last word: only in this soil */
    flow: [
      { do: v => v.anchor === "dart" ? { title: "The dart", spot: true, lines: ["Fresh spot, half a metre from every old track.", "Drill it in, with the rope pull that worked best in the test of the drills.", "Do not pull yet."], done: "It is drilled in, or it gave up" }
        : v.anchor === "scoop" ? { title: "The scoop", spot: true, lines: ["Fresh spot, half a metre from every old track.", "Lay it flat, the nose towards the scale.", "Coins taped on near the nose, always the same."], done: "It lies there" }
        : { title: "The plough", spot: true, lines: ["Fresh spot, half a metre from every old track.", "Lay it flat, the point towards the scale.", "Its arm always in the same hole."], done: "It lies there" } },
      { gate: "arms", when: v => v.anchor === "dart", q: "Are both arms fully down on their stops?", help: "The page says \"pods down\". If not, nobody pulls harder than half a kilo: the pull would land on the small gear of the arm motor.",
        options: [["Yes, both. I can pull", {}], ["No, the arms are not down", { stopped_by: "arms_short" }], ["The drills never went in", { stopped_by: "not_in" }]] },
      { num: "depth_mm", skip: true, when: v => v.anchor === "dart" && !NO_PULL.includes(v.stopped_by), q: ["How deep are the drills?", "The less deep one, in mm."] },
      { do: v => ({ title: "Pull " + (v.anchor === "dart" ? "the dart" : v.anchor === "scoop" ? "the scoop" : "the plough"), spot: true, lines: ["Flag at 0 on the tape measure. The film runs.", "Pull from the side. Slowly, no jerks.", "It moves? Go on slowly to 120 cm."], stop: "Stop at " + (v.anchor === "scoop" ? Math.min(5, num(v.limit_kg)) : num(v.limit_kg)) + " kg. Never more. Nobody in line with the rope.", pace: true, sixty: true, done: "The pull is over" }), when: v => !NO_PULL.includes(v.stopped_by) },
      { pick: "stopped_by", q: "What ended the pull?", only: v => v.anchor === "dart" ? ["nose_up", "slid", "moved_120", "limit", "broke"] : ["moved_120", "slid", "limit", "broke"], words: v => v.anchor === "dart" ? {} : { slid: "it came out before 120 cm" }, when: v => !NO_PULL.includes(v.stopped_by) },
      { num: "slide_mm", skip: true, when: v => !NO_PULL.includes(v.stopped_by) && v.stopped_by !== "moved_120" },
      { num: "peak_kg", when: v => !NO_PULL.includes(v.stopped_by), q: ["The highest number of the whole pull?", "Number 2. From the film or from the scale."] },
      { num: "peak5_kg", skip: "Later, from the film", when: v => !NO_PULL.includes(v.stopped_by) && !(num(v.slide_mm) !== null && num(v.slide_mm) <= 50), q: ["The highest number before it had moved 5 cm?", "Number 1. Play the film slowly, stop when the flag is at 5 cm."] },
      { pick: "came_free", skip: true, when: v => v.anchor === "dart" && v.stopped_by !== "not_in", q: "Press RELEASE. Did it come out by itself?" }]
  },
  T3: {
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
      lift: { name: "By hand crank", now: "Possible when the winch of the launcher is built.", unit: "lifts", setup: ["rope_on_drum_m"],
        steps: ["Screw the winch's board to a table. Hang a bottle on the rope.", "Lift 0.5, 1, 1.5 and 2 kg by 20 cm, 3 times each.", "Write if the drum slipped."], safe: ["No feet and no hands under a hanging bottle.", "Never let go of the crank while it hangs: it spins back.", "Not more than 2 kg."],
        rows: ["0.5", "1", "1.5", "2"].map(k => [k + " kg", { load_kg: k }, 3]),
        flow: [{ do: v => ({ title: "Lift " + num(v.load_kg) + " kg", lines: ["Turn the crank until the bottle is 20 cm up.", "Let it down with the crank. Never let go of it."], stop: "No feet and no hands under the bottle.", done: "Done" }) }, { pick: "lifted", q: "Lifted 20 cm without a slip?" }] },
      speed: { name: "Speed with the motor", now: "Possible when the motor side is bench tested.", unit: "runs", setup: ["rope_on_drum_m", "distance_cm"],
        steps: ["Launcher on the ground, rope to the scale, scale to a box 4 m away.", "Two marks of tape on the rope, 1 m apart.", "First without a box, then an empty box, then about 1, 2 and 3 kg. 3 times each.", "Take the time from mark to mark, and the load the scale shows most of the time."], safe: ["Beside the rope, never in line with it.", "Never over 4 kg."],
        rows: [["No box", { load_kg: "0" }, 3], ["Empty box", { _load: "empty" }, 3], ["About 1 kg", { _load: "1" }, 3], ["About 2 kg", { _load: "2" }, 3], ["About 3 kg", { _load: "3" }, 3]],
        flow: [{ do: v => ({ title: v._label, lines: ["Wind the rope in.", "Start the watch when the first mark goes in, stop it at the second."], stop: "Beside the rope, never in line. Never over 4 kg.", watch: { start: "First mark", ends: [["Second mark", {}, "seconds"]] } }) }, { num: "load_kg", when: v => v._load !== undefined }] },
      pull: { name: "Scale against current", now: "Needs two springs on the launcher, so the answer about the law comes first.", unit: "pulls", setup: ["rope_on_drum_m", "free_a"], mix: true, gate: law,
        steps: ["In a row: launcher, 5 m of rope, scale, bungee cord, post.", "Measure the current with a loose rope first.", "Pull with 10, 15, 20, 25, 30 and 35 N, always from a loose rope. The page mixes the order.", "When it stops, write the current, the number on the screen and the scale."], safe: ["Beside the rope, never in line with it. Glasses.", "Stop when the scale shows 4 kg, or twice what the screen says."],
        rows: ["10", "15", "20", "25", "30", "35"].map(k => ["tow " + k + " N", { _tow: k }, 5]),
        flow: [{ do: v => ({ title: "tow " + v._tow + " N", lines: ["Start from a loose rope.", "Wait until it stops by itself."], stop: "Beside the rope, never in line. Stop at 4 kg.", done: "It has stopped" }) }, { num: "amps" }, { num: "shown_n", skip: true }, { num: "scale_kg" }] }
    }
  },
  T4: {
    name: "The distance", q: "How far does it fly, and how much does that change?", now: "Needs the finished launcher, the strong black parts and the answer about the law.", time: "2 hours", unit: "shots", gate: law,
    setup: ["springs", "line", "body", "rail_deg", "start_height_cm", "wind"], setupHelp: "One spring first.", need: true,
    steps: ["Lay a string on the ground from the middle of the rail straight ahead. A towel with a little flour where it should land.", "Shoot as the first building sheet says.", "Find the first touch, not where it stops. Measure from the front edge of the deck along the string, then sideways.", "10 shots without touching the crate, the board or the springs in between. Film each one."],
    safe: ["No spring on the plain PLA parts, also not the first one. An adult at every shot. Glasses.", "Nobody in front, ever. Never shoot with an empty half pipe.", "Red bar in, or sled at the front, before anyone goes near."],
    spoils: ["The board had moved", "The wind moved the branches"],
    rows: [["Shots", {}, 10]],
    flow: [{ do: v => ({ title: "Shot " + v.nr, lines: ["Glasses on. The adult is beside you. Nobody in front.", "The film runs.", "After the shot: red bar in, or sled at the front, before anyone goes near."], stop: "Never shoot with an empty half pipe.", done: "The shot is done" }) },
      { num: "distance_cm" }, { num: "side_cm" }, { pick: "nose_first", skip: true, q: "Did the nose touch first?" }, { pick: "damage", q: "Anything cracked or loose?" }]
  },
  T5: {
    name: "The speed", q: "How fast does it leave?", now: "Uses the films of the distance test.", time: "1 hour", unit: "films",
    setup: ["springs", "line", "body", "rail_deg", "fps"], need: true, setupHelp: "The same shots as in the distance test.",
    steps: ["A straight stick with marks at 0, 10, 20, 30, 40 and 50 cm lies level under the path. Its 0 mark is 5 cm in front of the rail.", "Phone on a stand 3 m to the side. Film every shot in slow motion.", "Open the film picture by picture. Write the number of the first picture in which the nose is past each mark."],
    safe: ["All rules of the shots. The phone stands there alone: start the film, walk back behind the launcher, then shoot."],
    rows: [["Films", {}, 10]],
    flow: MARKS.map(c => ({ num: "f" + c, skip: c && c !== 50 ? "I cannot see this mark" : false, q: ["First picture with the nose past " + c + " cm?", "The number of the picture."] }))
  }
};
const HOME = [["With things from the house", ["T9", "T7", "T0", "T8"]], ["With the dart", ["T1", "T2", "T3"]], ["With the launcher", ["T6", "T4", "T5"]]];
const SPOILS = ["The scale froze or slipped", "Somebody touched it", "I typed the wrong try in"];
