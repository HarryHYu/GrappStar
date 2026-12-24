// The same reading, the same sums and the same words as ../analyse.py and results.py. test_results.py holds them against each other.
// Changed a rule in analyse.py? Change it here too: the test finds every difference.
const G = 9.81, ENOUGH = 5, PLANNED = 12, NEED = 8, PLANNED_SCOOP = 5;                   // PLANNED: no answer, no middle and no picture before so many rounds were pulled in the same ground, NEED of them whole for each stick, see ../garden_analyse.py
const PIECES = {"thick stick": "thick_stick", "long screw": "long_screw", "wide screw": "wide_screw", "middle stick": "middle_stick", "thin stick": "thin_stick", "dart's drill": "dart_drill", "plate": "plate", "flat plough": "flat_plough", "folded plough": "folded_plough"};
// more pieces of other teams (scoops: they dig in or skate) and their stop numbers come from ../analyse.py and its prediction files, through build.py
const SET = typeof PAGE_SET !== "undefined" ? PAGE_SET : JSON.parse(require("fs").readFileSync(__dirname + "/pieces.json"));
const ALL = SET.all, scoop = n => n in SET.scoops;
const SOILS = {"dry sand": "sand_dry", "damp sand": "sand_damp", "dug bed": "bed_dug", "settled soil": "loam_settled", "firm lawn": "lawn_hard"};
const ENDS = ["out", "limit", "broke", "stone"], COLUMNS = ["soil", "round", "piece", "kg_first_5cm", "kg_60_to_120cm", "end", "note"];
const PAIRS = [["long screw", "wide screw"], ["long screw", "thick stick"], ["dart's drill", "thin stick"], ["thick stick", "thin stick"], ["long screw", "middle stick"], ["thick stick", "middle stick"]];
const ASK_FIRST = [1, 0, 2, 3, 4, 5];                      // which pair the picture and the sentences speak of, if you choose none
const STOP = {"thick stick": 15, "long screw": 15, "wide screw": 15, "middle stick": 15, "thin stick": 5, "dart's drill": 5, "plate": 15, "flat plough": 15, "folded plough": 15, "tent peg": 6, "stick in screw hole": 15, ...SET.scoops};
const SAME_STOP = {"dart's drill/thin stick": 5};
const late = n => SET.late.includes(n);
const T985 = [0, 21.205, 5.643, 3.896, 3.298, 3.003, 2.829, 2.715, 2.634, 2.574, 2.527, 2.491, 2.461, 2.436, 2.415, 2.397, 2.382, 2.368, 2.356, 2.346, 2.336, 2.328, 2.320, 2.313, 2.307, 2.301, 2.296, 2.291, 2.286, 2.282, 2.278];      // 97 % range
const TWO_STEPS = ["long screw/thick stick", "long screw/middle stick"], STEP1 = 40, level = (a, b) => TWO_STEPS.includes(a + "/" + b) ? 97 : 95;      // looked at twice, see ../analyse.py
const T975 = [0, 12.71, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145, 2.131, 2.120, 2.110, 2.101, 2.093, 2.086, 2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048, 2.045, 2.042];
const good = p => p.end === "out" || p.end === "limit";
// two places like Python: an exact half goes to the even digit
const f3 = x => x.toFixed(3);
function f2(x) { const y = x * 8; if (Number.isInteger(y) && y % 2 !== 0) { const k = Math.floor(x * 100); return ((k % 2 ? k + 1 : k) / 100).toFixed(2); } return x.toFixed(2); }
const median = a => { const v = [...a].sort((x, y) => x - y), n = v.length; return n % 2 ? v[(n - 1) / 2] : (v[n / 2 - 1] + v[n / 2]) / 2; };

function splitCsv(text) {
  const rows = []; let row = [], c = "", q = false;
  for (let i = 0; i < text.length; i++) { const x = text[i];
    if (q) { if (x === '"') { if (text[i + 1] === '"') { c += '"'; i++; } else q = false; } else c += x; }
    else if (x === '"' && c === "") q = true; else if (x === ",") { row.push(c); c = ""; } else if (x === "\n") { row.push(c); rows.push(row); row = []; c = ""; } else c += x; }
  if (c !== "" || row.length) { row.push(c); rows.push(row); } return rows;
}
const LIM = SET.limits, within = (k, v) => v >= LIM[k][0] && v <= LIM[k][1], between = k => `${LIM[k][0]} and ${LIM[k][1]}`;      // what is possible at all: ../limits.json, the same for paper, phone and laptop
const number = s => /^\+?\d*[.,]?\d+$|^\+?\d+[.,]$/.test(s) ? parseFloat(s.replace(",", ".")) : NaN;
// one pull as typed (all texts) -> what is wrong with it, or null. before = the pulls that stand above it
function wrong(r, before) {
  if (!(r.soil in SOILS)) return `soil '${r.soil}' is not one of: ${Object.keys(SOILS).join(", ")}`;
  if (!(r.piece in ALL)) return `piece '${r.piece}' is not one of: ${Object.keys(PIECES).join(", ")}`;
  if (!ENDS.includes(r.end)) return `end '${r.end}' is not one of: ${ENDS.join(", ")}`;
  const v = {};
  for (const [k, c] of [["first", "kg_first_5cm"], ["late", "kg_60_to_120cm"]]) { v[k] = r[c] ? number(r[c]) : null; if (Number.isNaN(v[k])) return `'${r[c]}' is not a number`; if (v[k] !== null && !within("garden_kg", v[k])) return "kg must be between " + between("garden_kg"); }
  if (good(r)) {
    if (v.first === null) return "the number for the first 5 cm is missing";
    if (!late(r.piece) && v.first === 0) return "kg must be over 0";
    if (late(r.piece) && v.late === null) { if (r.end === "limit") v.late = v.first; else return "a plough needs the number for 60 to 120 cm (0 if it came out before)"; }
  }
  if (!/^\d+$/.test(r.round)) return "the round must be a whole number"; if (!within("round", +r.round)) return "the round must be between " + between("round");
  const rnd = parseInt(r.round, 10); if (good(r) && before.some(p => p.round === rnd && p.soil === r.soil && p.piece === r.piece && good(p))) return `${r.piece} is there twice in round ${rnd}`;
  r.ok = {round: rnd, soil: r.soil, piece: r.piece, kg: late(r.piece) ? v.late : v.first, first: v.first, late: v.late, end: r.end, note: r.note}; return null;
}
function read(text, name = "") {
  text = text.replace(/^\uFEFF/, "").replace(/\r\n?/g, "\n"); const L = text.split("\n").filter(l => l.trim() && !l.startsWith("#")), rows = splitCsv(L.join("\n")), out = [];
  const H = (rows.shift() || []).map(h => h.trim());
  rows.forEach((c, i) => { const r = {}; COLUMNS.forEach(k => { const j = H.indexOf(k); r[k] = j < 0 ? "" : (c[j] || "").trim(); });
    if (!r.kg_first_5cm && !r.kg_60_to_120cm && !r.end) return; r.soil = r.soil.toLowerCase(); r.piece = r.piece.toLowerCase().replace(/\u2019/g, "'"); r.end = r.end.toLowerCase();
    const w = wrong(r, out); if (w) throw new Error(`line ${i + 2}: ${w}`); out.push(r.ok); });
  const ended = [...text.toLowerCase().matchAll(/^#\s*ended:\s*(.+?)[\s,;]*$/gm)].map(m => m[1]).filter(s => s in SOILS);
  return {pulls: out, ended, invented: text.toUpperCase().includes("INVENTED") || name.toLowerCase().includes("invented")};
}
function writeCsv(rows) { const q = s => /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; return COLUMNS.join(",") + "\n" + rows.map(r => COLUMNS.map(k => q(String(r[k] ?? "").replace(/\s+/g, " ").trim())).join(",") + "\n").join(""); }

function verdict(g, q) {
  if (g.length < ENOUGH) return `only ${g.length} pulls, too few to judge`;
  const v = [...g].sort((a, b) => a.kg - b.kg || (a.end === "limit") - (b.end === "limit")), n = v.length, lo = q.low / G, hi = q.high / G, mid = [v[Math.floor((n - 1) / 2)], v[Math.floor(n / 2)]], m = (mid[0].kg + mid[1].kg) / 2;
  if (m > hi) return "SUMS WRONG: holds more than predicted";
  if (mid.some(p => p.end === "limit")) return m >= lo ? "at the limit, cannot be judged from above" : "at the limit, the limit was too low to judge";
  return m < lo ? "SUMS WRONG: holds less than predicted" : "inside the predicted range";
}
const T_MAIN = ["thick stick", "long screw", "middle stick"];
// the one hour test: only the thick stick, pulls 81 to 87, see hour() and hour_words() in ../garden_analyse.py
const HOUR = [81, 95], HOUR_LEAST = 5, HOUR_LIMIT = {"dug bed": [1, 2.2, .7], "settled soil": [2.7, 6.4, 1.6], "firm lawn": [6.4, 16, 3.5]}, inHour = p => p.round >= HOUR[0] && p.round <= HOUR[1] && p.piece === "thick stick";
function hourWords(pulls) {
  const k = pulls.filter(good).map(p => p.kg), n = k.length, s = pulls[0].soil; if (n < HOUR_LEAST) return `One hour test: ${n} pull${n === 1 ? "" : "s"} of the thick stick count${n === 1 ? "s" : ""}, under ${HOUR_LEAST} there is no answer.`;
  if (!(s in HOUR_LIMIT)) return `One hour test: ${n} pulls of the thick stick count. We have no limit for ${s}, so no answer.`; const [lim, hi, lo] = HOUR_LIMIT[s], up = k.filter(x => x > lim).length;
  return `One hour test, ${n} pulls of the thick stick: ` + (up === n ? `all over ${lim} kg. Nearer to our high sum (${hi} kg) than to our low sum (${lo} kg).` : !up ? `none over ${lim} kg. Nearer to our low sum (${lo} kg) than to our high sum (${hi} kg).` : `${up} over ${lim} kg, ${n - up} not. Not decided which of our two sums is nearer.`);
}
function wholeRounds(pulls) {                                     // one ground, rounds 1 to 40 -> [whole, spoiled, gap]. Counted, not read off the highest number. See whole_rounds() in ../garden_analyse.py
  let Q = pulls.filter(p => T_MAIN.includes(p.piece)); const K = new Set(Q.map(p => p.piece)), main = K.has("long screw") && K.size > 1; Q = (main ? Q : pulls).filter(p => p.round <= STEP1); if (!Q.length) return [0, 0, 0];
  const R = new Map(); Q.forEach(p => { if (!R.has(p.round)) R.set(p.round, {}); const o = R.get(p.round); o[p.piece] = o[p.piece] || good(p); });
  const kept = [...R.values()].filter(o => Object.values(o).every(Boolean)), need = Math.min(2, new Set(Q.map(p => p.piece)).size), going = main ? [...R.keys()].sort((a, b) => a - b).slice(-4).flatMap(r => Object.keys(R.get(r))) : [];   // a stick seen in the last four rounds is still in the test
  return [kept.filter(o => Object.keys(o).length >= need && (!main || "long screw" in o) && going.every(n => n in o)).length, R.size - kept.length, Math.max(Math.min(...R.keys()) - 1, 0)];
}
function begun(pulls) {                                           // [how many of the 12 planned rounds were pulled, all of them?, whole rounds for the stick that has the fewest]. See begun() in ../garden_analyse.py
  const Q = pulls.filter(p => T_MAIN.includes(p.piece) && p.round <= STEP1), D = n => new Set(Q.filter(p => p.piece === n && good(p)).map(p => p.round)), L = D("long screw"), T = ["thick stick", "middle stick"].filter(n => D(n).size); if (!L.size || !T.length) return [0, false, 0];
  const R = [...new Set(Q.map(p => p.round))].sort((a, b) => a - b), end = R.slice(-4), late = new Set(Q.filter(p => end.includes(p.round)).map(p => p.piece)), k = T.filter(n => late.has(n)).map(n => [...D(n)].filter(r => L.has(r)).length);
  const N = R.filter(r => r < R[0] + PLANNED), n = N.length + Math.min(N[N.length - 1] - N[0] + 1 - N.length, R.length - N.length); return [n, n >= PLANNED, k.length ? Math.min(...k) : 0];
}
function roundsWords(whole, planned = PLANNED, ended = false, spoiled = 0, gap = 0) {
  if (whole >= planned) return ""; if (ended) return `Ended after ${whole} of ${planned}: no answer, ${whole} round${whole === 1 ? "" : "s"} kept.`;
  return `${whole} of ${planned} rounds, go on, the answer comes after round ${planned}.` + (spoiled ? ` ${spoiled} spoiled.` : "") + (gap ? ` ${gap === 1 ? "Round 1 is" : `Rounds 1 to ${gap} are`} missing here: on another phone, or typed as another ground?` : "");
}
function typing(pulls) {                                          // round 12 is half typed: nobody looks yet. See typing() in ../garden_analyse.py
  const P = pulls.filter(p => T_MAIN.includes(p.piece) && p.round <= STEP1), R = [...new Set(P.map(p => p.round))].sort((a, b) => a - b), last = P.filter(p => p.round === R[0] + PLANNED - 1), end = R.slice(-4);
  return last.length > 0 && last.every(good) && P.some(p => end.includes(p.round) && !last.some(q => q.piece === p.piece));
}
const early = (pulls, stopped = false) => { const h = pulls.filter(inHour); pulls = pulls.filter(p => !inHour(p)); if (h.length && !pulls.length) return hourWords(h); const [w, s, g] = wholeRounds(pulls), [n0, all0, k] = begun(pulls), half = all0 && w < PLANNED && typing(pulls), n = n0 - half, all12 = all0 && !half; if (w >= PLANNED || all12 && k >= NEED) return "";
  if (all12 && !stopped) return `All ${PLANNED} rounds are pulled, but only ${k} are whole. At least ${NEED} are needed: ${NEED - k} more on a third morning, then the answer comes.`;
  return roundsWords(stopped ? w : Math.min(n || w, PLANNED - 1), pulls.length && pulls.every(p => scoop(p.piece)) ? PLANNED_SCOOP : PLANNED, stopped, s, g); };
function twoSteps(pulls) {
  const first = pulls.filter(p => p.round <= STEP1); if (first.length === pulls.length) return [pulls, false];
  const [t, m] = TWO_STEPS.map(q => compare(first, ...q.split("/"))), done = (m.low ?? 0) > 1 || (t.high ?? 9) < 1 || !goesOn(t, m)[0]; return [done ? first : pulls, done];
}
function goesOn(t, m) {                                           // not decided after 12 rounds: half way or more to an answer? See ../analyse.py
  const a = "low" in m ? m.ratio * m.low : null, b = "high" in t ? t.ratio * t.high : null, w = [];
  if (a !== null) w.push(`long screw / middle stick: ${f2(m.ratio)} x ${f2(m.low)} = ${f3(a)}, ${a >= 1 ? "1 or more" : "under 1"}`); if (b !== null) w.push(`long screw / thick stick: ${f2(t.ratio)} x ${f2(t.high)} = ${f3(b)}, ${b <= 1 ? "1 or less" : "over 1"}`);
  return [a !== null && a >= 1 || b !== null && b <= 1, w.join("; ")];
}
const ANSWER = {yes: "The screw thread helps.", no: "Take the thick stick, not the screw.", between: "The screw thread helps, but a thick stick holds more."};
const bothOf = P => TWO_STEPS.map(q => compare(P, ...q.split("/"), false));
function held(c, n) { const p = Math.floor((c.ratio - 1) * 100 + 0.5); return `${p > 0 ? `about ${p} % more than` : p < 0 ? `about ${-p} % less than` : "as much as"} the ${n} (${p >= 0 ? "higher" : "lower"} in ${p >= 0 ? c.wins : c.below} of ${c.rounds} rounds)`; }
function answer(k, P) { const [t, m] = bothOf(P); if (k === "yes" && (t.low ?? 0) > 1) return `Use the long screw. It held ${held(m, "middle stick")} and ${held(t, "thick stick")}.`; const L = [[m, "middle stick", ["yes", "between", ""]], [t, "thick stick", ["no", "between", ""]]].filter(([c, , w]) => w.includes(k) && "ratio" in c); return (k ? ANSWER[k] + " " : "") + (L.length ? `The long screw held ${L.map(([c, n]) => held(c, n)).join(" and ")}.` : "") + (k || !L.length ? "" : " "); }
const sums = P => { const [t, m] = bothOf(P); return [[m, "middle stick"], [t, "thick stick"]].filter(([c]) => "ratio" in c).map(([c, n]) => `long screw / ${n}: ${f2(c.ratio)} times, true value between ${f2(c.low)} and ${f2(c.high)} (97 of 100)`).join("; ") || "too few usable rounds"; };
function nextStep(pulls, stopped = false) {
  const main = pulls.filter(p => ["thick stick", "long screw", "middle stick"].includes(p.piece) && !inHour(p)), kinds = new Set(main.filter(p => p.round <= 15).map(p => p.piece)); if (!kinds.has("long screw") || kinds.size < 2) return null;
  const first = main.filter(p => p.round <= STEP1), two = P => TWO_STEPS.map(q => compare(P, ...q.split("/"), false)), found = P => { const [t, m] = two(P), less = (t.high ?? 9) < 1, more = (m.low ?? 0) > 1; return less && more ? "between" : more ? "yes" : less ? "no" : ""; };
  if (early(pulls, stopped)) return early(pulls, stopped);
  if (found(first)) return `${answer(found(first), first)} Finished after 12 rounds, no more pulls needed.\nWhy: ${sums(first)}.`;
  const [on, w] = goesOn(...two(first)), more = new Set(main.filter(p => p.round > STEP1 && good(p)).map(p => p.round)).size;
  if (!on) return `No clear winner in this ground. ${answer("", first)}Stop here, more rounds would hardly change it.\nWhy: not decided and under half way. ${w || "Too few usable rounds"}.`;
  if (more < 8) return `Not clear yet, but close: 8 more rounds on another day, numbers 41 to 48 (${more} done).\nWhy: not decided, but half way or more. ${w}.`;
  return `${found(main) ? answer(found(main), main) : "No clear winner in this ground, also after 20 rounds. That is an answer too. " + answer("", main).trim()} Finished, this was the last look.\nWhy: ${sums(main)}.`;
}
function compare(pulls, a, b, steps = true) {
  if (steps && level(a, b) === 97) pulls = twoSteps(pulls)[0];
  const D = n => new Map(pulls.filter(p => p.piece === n && good(p)).map(p => [p.round, p])), A = D(a), B = D(b), R = [...A.keys()].filter(r => B.has(r)).sort((x, y) => x - y), top = SAME_STOP[a + "/" + b] ?? 99;
  const ok = R.filter(r => A.get(r).end === "out" && B.get(r).end === "out" && Math.max(A.get(r).kg, B.get(r).kg) < top && A.get(r).kg > 0 && B.get(r).kg > 0), lost = R.length - ok.length;
  if (R.length < PLANNED && !(R.length >= NEED && T_MAIN.includes(a) && T_MAIN.includes(b) && begun(pulls)[1]) || ok.length < ENOUGH) return {rounds: ok.length, lost};
  const d = ok.map(r => Math.log(A.get(r).kg / B.get(r).kg)), n = d.length, m = d.reduce((x, y) => x + y, 0) / n, s = Math.sqrt(d.reduce((x, y) => x + (y - m) ** 2, 0) / (n - 1)), w = (level(a, b) === 97 ? T985 : T975)[Math.min(n - 1, 30)] * s / Math.sqrt(n);
  return {rounds: n, lost, wins: d.filter(x => x > 0).length, below: d.filter(x => x < 0).length, ratio: Math.exp(m), low: Math.exp(m - w), high: Math.exp(m + w), scatter: s / Math.SQRT2};
}
const soilsOf = pulls => Object.keys(SOILS).filter(s => pulls.some(p => p.soil === s));
function report(pulls, P, invented, stopped = []) {
  const o = invented ? ["INVENTED DATA, NOT A MEASUREMENT"] : [];
  for (const s of soilsOf(pulls)) {
    o.push("\n" + s.toUpperCase()); let here = pulls.filter(p => p.soil === s); const h = here.filter(inHour); if (h.length && h.length < here.length) { here = here.filter(p => !inHour(p)); o.push("  " + hourWords(h) + " These pulls are not in the numbers below."); } const e = early(here, stopped.includes(s));
    if (e) { for (const n in ALL) { const k = here.filter(p => p.piece === n), g = k.filter(good).length; if (k.length) o.push(`  ${n}: ${g} pull${g === 1 ? "" : "s"} kept${g < k.length ? `, ${k.length - g} left out (broke or stone)` : ""}.`); } o.push("  " + e); continue; }
    for (const n in ALL) { const mine = here.filter(p => p.piece === n), g = mine.filter(good); if (!mine.length) continue;
      const q = P.pieces[ALL[n]][SOILS[s]], lim = g.filter(p => p.end === "limit").length, left = mine.length - g.length, k = g.map(p => p.kg);
      const val = k.length ? `middle ${f2(median(k))} kg (${f2(Math.min(...k))} to ${f2(Math.max(...k))}), ${k.length} pulls${late(n) ? " after 60 cm of dragging" : ""}` : "no good pull";
      o.push(`  ${n}: ${val}${lim ? `, ${lim} ended at the limit` : ""}${left ? `, ${left} left out (broke or stone)` : ""}. Predicted ${f2(q.best / G)} (${f2(q.low / G)} to ${f2(q.high / G)}). ${verdict(g, q)}.`);
      if (scoop(n) && g.length) o.push(`    ${n}, every pull in kg: ${k.sort((x, y) => x - y).map(f2).join(", ")}. It digs in or it skates: if these fall into two groups, the middle one says little.`); }
    for (const a of ["flat plough", "folded plough"]) for (const b of ["long screw", "plate"]) { const X = [a, b].map(n => here.filter(p => p.piece === n && good(p))); if (Math.min(X[0].length, X[1].length) < ENOUGH) continue; const m = (x, k) => f2(median(x.map(p => p[k] || 0)));
      o.push(`  ${a} against ${b}, both numbers: first 5 cm ${m(X[0], "first")} against ${m(X[1], "first")} kg, after 60 cm ${m(X[0], "late")} against ${m(X[1], "late")} kg (0 = it had come out). Say both, never only one.`); }
    if (nextStep(here)) o.push("  " + nextStep(here).replace("\n", "\n  "));
    if (twoSteps(here)[1]) o.push("  Rounds 1 to 12 had ended the test. The rounds from 41 on are not used for the long screw against the two sticks.");
    for (const [a, b] of PAIRS) { const c = compare(here, a, b); if (!("ratio" in c)) continue; const q = P.ratios[`${PIECES[a]}/${PIECES[b]}`][SOILS[s]];
      o.push(`  ${a} / ${b}: ${f2(c.ratio)} times (true value between ${f2(c.low)} and ${f2(c.high)}, ${c.rounds} rounds), ${c.low > 1 || c.high < 1 ? "a clear difference" : "no clear difference (not a proof that they are equal)"}. Predicted ${f2(q.best)} (${f2(q.low)} to ${f2(q.high)}): ${c.low > q.high || c.high < q.low ? "SUMS WRONG here" : c.ratio >= q.low && c.ratio <= q.high ? "fits" : "our guess was wrong, but the two ranges still touch"}.` + (c.lost ? ` ${c.lost} rounds ended at a limit and are missing here: look at them by hand.` : "")); }
  }
  return o.join("\n").trim();
}

// ---- what the picture shows, and the three sentences. The same dictionary comes out of results.py ----
function choose(here) { const c = ASK_FIRST.map(i => PAIRS[i]); return c.find(([a, b]) => "ratio" in compare(here, a, b)) || c[0]; }
function model(pulls, P, invented, soil, pair, stopped = []) {
  const H = pulls.filter(p => p.soil === soil), rest = H.filter(p => !inHour(p)), all = rest.length ? rest : H, e = early(all, stopped.includes(soil));
  if (e) { const k = Object.keys(ALL).map(n => [n, all.filter(p => p.piece === n && good(p)).length]).filter(x => x[1]).map(x => x.join(" ")).join(", "); return {invented, soil, early: true, pair: pair || PAIRS[ASK_FIRST[0]], rows: [], ratio: null, rounds: 0, line: e, sentences: [`In ${soil}, pulled level: ${e}`, `Pulls kept: ${k || "none"}.`]}; }
  const [a, b] = pair || choose(all), here = level(a, b) === 97 ? twoSteps(all)[0] : all, c = compare(here, a, b), q = P.ratios[`${PIECES[a]}/${PIECES[b]}`][SOILS[soil]], rows = [];
  for (const n in ALL) { const g = here.filter(p => p.piece === n && good(p)).sort((x, y) => x.round - y.round), r = P.pieces[ALL[n]][SOILS[soil]]; if (!g.length) continue; const enough = g.length >= ENOUGH;
    rows.push({piece: n, dots: g.map(p => [f2(p.kg), p.end]), pulls: g.length, middle: enough ? f2(median(g.map(p => p.kg))) : null, label: enough ? `middle ${f2(median(g.map(p => p.kg)))} kg` : "too few for a middle", band: [f2(r.low / G), f2(r.high / G)], best: f2(r.best / G)}); }
  const has = n => rows.find(r => r.piece === n), done = "ratio" in c, clear = done && (c.low > 1 || c.high < 1), S = [];
  if (done) {
    S.push(`In ${soil}, pulled level, the ${a} held ${f2(c.ratio)} times as much as the ${b} (${c.rounds} rounds, middle pulls ${has(a).middle} and ${has(b).middle} kg).`);
    S.push(`The true value probably lies between ${f2(c.low)} and ${f2(c.high)} (${level(a, b)} % range): ${clear ? "a clear difference" : "no clear difference, and that is no proof that they are equal"}. Predicted before the test: ${f2(q.best)} (${f2(q.low)} to ${f2(q.high)}).${c.lost ? ` ${c.lost} more rounds ended at a stop number and are not in this ratio.` : ""}`);
  } else if (!pair && !c.rounds && !c.lost) {                      // nothing was pulled as a pair: say the middles, compare nothing
    const m = rows.filter(r => r.middle);
    S.push(m.length ? `In ${soil}, pulled level, the middle pulls were: ${m.map(r => `${r.piece} ${r.middle} kg (${r.pulls} pulls)`).join(", ")}.` : `In ${soil} no piece has ${ENOUGH} pulls yet.`);
    S.push("None of the four planned pairs was pulled, so there is no verdict on which one holds more." + (m.some(r => scoop(r.piece)) ? " A scoop digs in or skates: look at the dots, not only at the middle." : ""));
  } else {
    S.push(`In ${soil} there are ${c.rounds} complete rounds of ${a} and ${b} so far${c.lost ? `, and ${c.lost} that ended at a stop number` : ""}.`);
    S.push(`That is too few to say which one holds more: under ${PLANNED} rounds there is no verdict.`);
  }
  S.push("It does not show what happens in another garden, on another day or with another size, and it is no number for the whole dart.");
  return {invented, soil, early: false, pair: [a, b], rows, ratio: done ? [f2(c.ratio), f2(c.low), f2(c.high)] : null, rounds: c.rounds, line: done ? `${a} / ${b}: ${f2(c.ratio)} times (${level(a, b)} % range ${f2(c.low)} to ${f2(c.high)}, ${c.rounds} rounds)` : !pair && !c.rounds && !c.lost ? "None of the four planned pairs was pulled: no verdict" : `${a} / ${b}: ${c.rounds} complete rounds, no verdict under ${PLANNED}`, sentences: S};
}
// straight up: only counted, never judged (3 rounds)
function upLine(pulls) {
  const R = {}; pulls.filter(good).forEach(p => { (R[p.soil + p.round] ??= {})[p.piece] = p.kg; }); const v = Object.values(R).filter(r => r["thick stick"] > 0 && r["long screw"] > 0); if (!v.length) return null; if (v.length < 3) return "Pulled straight up: " + roundsWords(v.length, 3);
  return `Pulled straight up, the long screw held more than the thick stick in ${v.filter(r => r["long screw"] > r["thick stick"]).length} of ${v.length} rounds.`;
}

const SIZES = {slide: [1600, 900, 30], A4: [2008, 1240, 36], phone: [1080, 1350, 34], page: [800, 1000, 36]};      // width, height, letters
function axisEnd(M) { const top = Math.max(...M.rows.flatMap(r => [...r.dots.map(d => +d[0]), Math.min(+r.band[1], 20)])) * 1.06; return top; }
function ticks(end) { const step = [.05, .1, .2, .5, 1, 2, 5].find(s => end / s <= 8) || 5, o = []; for (let i = 0; i * step <= end; i++) o.push(+(i * step).toFixed(2)); return o; }
function svg(M, size) {
  const [W, H, F] = SIZES[size], onPage = size === "page", narrow = size === "phone" || onPage, INK = "#111111", SOFT = "#555555", BLUE = "#257de0", esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  const x0 = narrow ? 50 : 8.6 * F, x1 = narrow ? W - 50 : W - 9.4 * F, y0 = (M.invented ? 5.9 : 4.4) * F, y1 = H - 5.4 * F, end = axisEnd(M), X = v => x0 + (x1 - x0) * v / end, h = (y1 - y0) / M.rows.length, o = [];
  const T = (x, y, s, a = "start", f = F, c = INK, w = 400) => o.push(`<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" font-size="${f}" fill="${c}" text-anchor="${a}" font-weight="${w}">${esc(s)}</text>`);
  o.push(`<rect width="${W}" height="${H}" fill="#ffffff"/>`); let y = 1.6 * F; if (M.invented) { T(W / 2, y, "INVENTED DATA, NOT A MEASUREMENT", "middle", F * 1.1, "#8c1d18", 700); y += 1.5 * F; }
  T(40, y, `Pulled level in ${M.soil}`, "start", F * 1.2, INK, 700);
  let lx = 40; const ly = y + 1.45 * F, f = F * .8; o.push(`<rect x="${lx}" y="${ly - f * .75}" width="${f * 1.6}" height="${f * .8}" fill="#d5d3cc"/>`); T(lx + f * 2, ly, "predicted before", "start", f, SOFT); lx += f * 10; o.push(`<circle cx="${lx}" cy="${ly - f * .33}" r="${F * .24}" fill="${BLUE}"/>`); T(lx + f * .7, ly, "one pull", "start", f, SOFT); lx += f * 5.6; o.push(`<path d="M${lx - F * .2} ${ly - f * .33 - F * .28}l${F * .48} ${F * .28}l${-F * .48} ${F * .28}z" fill="#ffffff" stroke="${BLUE}" stroke-width="3"/>`); T(lx + f * .8, ly, "stopped", "start", f, SOFT); lx += f * 5.4; o.push(`<path d="M${lx} ${ly - f * .85}v${f * 1.1}" stroke="${INK}" stroke-width="${F * .16}"/>`); T(lx + f * .5, ly, "middle", "start", f, SOFT);
  for (const t of ticks(end)) { o.push(`<path d="M${X(t).toFixed(1)} ${y0}V${y1}" stroke="#e4e4e4" stroke-width="2"/>`); T(X(t), y1 + 1.2 * F, String(t), "middle", F * .85, SOFT); }
  M.rows.forEach((r, i) => { const c = y0 + h * (i + (narrow ? .66 : .5)), b = Math.min(h * .4, F * 1.7), lo = X(Math.min(+r.band[0], end)), hi = X(Math.min(+r.band[1], end));
    o.push(`<rect x="${lo.toFixed(1)}" y="${(c - b / 2).toFixed(1)}" width="${(hi - lo).toFixed(1)}" height="${b.toFixed(1)}" fill="#d5d3cc"/>`);
    r.dots.forEach((d, k) => { const x = X(+d[0]), yy = c + b * .27 * ((k % 3) - 1), s = F * .26; o.push(d[1] === "limit" ? `<path d="M${(x - s * .8).toFixed(1)} ${(yy - s).toFixed(1)}l${s * 1.8} ${s}l${-s * 1.8} ${s}z" fill="#ffffff" stroke="${BLUE}" stroke-width="3"/>` : `<circle cx="${x.toFixed(1)}" cy="${yy.toFixed(1)}" r="${s}" fill="${BLUE}" stroke="#ffffff" stroke-width="2.5"/>`); });
    if (r.middle) o.push(`<path d="M${X(+r.middle).toFixed(1)} ${(c - b * .78).toFixed(1)}v${(b * 1.56).toFixed(1)}" stroke="${INK}" stroke-width="${F * .16}"/>`);
    const n = `${r.pulls} pull${r.pulls === 1 ? "" : "s"}`; if (narrow) { T(x0, c - b * .5 - F * .75, r.piece, "start", F, INK, 700); T(x1, c - b * .5 - F * .75, `${r.label}, ${n}`, "end", F * .85, SOFT); } else { T(x0 - F * .7, c + F * .35, r.piece, "end", F, INK, 700); T(x1 + F * .5, c - F * .1, r.label, "start", F * .85); T(x1 + F * .5, c + F * .95, n, "start", F * .75, SOFT); } });
  T((x0 + x1) / 2, y1 + 2.5 * F, onPage && M.rows.some(r => late(r.piece)) ? "kg, ploughs and scoop after 60 cm" : M.rows.some(r => late(r.piece)) ? (M.rows.some(r => scoop(r.piece)) ? "kg in the first 5 cm, ploughs and scoop after 60 cm of dragging" : "kg in the first 5 cm, ploughs after 60 cm of dragging") : "highest pull in the first 5 cm, kg", "middle", F * .85, SOFT);
  if (!onPage) T(40, H - 1.1 * F, M.line, "start", narrow ? F * .84 : F, INK, 700);
  if (M.invented) o.push(`<text x="${W / 2}" y="${(y0 + y1) / 2}" font-size="${F * 3.4}" fill="#8c1d18" fill-opacity=".2" font-weight="700" text-anchor="middle" transform="rotate(-18 ${W / 2} ${(y0 + y1) / 2})">INVENTED</text>`);
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" font-family="Arial, Liberation Sans, sans-serif" role="img" aria-label="${esc(M.line)}">${o.join("")}</svg>`;
}
if (typeof module !== "undefined") module.exports = {number, within, between, LIM, good, ENDS, read, writeCsv, report, model, compare, svg, wrong, wholeRounds, roundsWords, hourWords, early, upLine, soilsOf, f2, PAIRS, axisEnd, ticks};
