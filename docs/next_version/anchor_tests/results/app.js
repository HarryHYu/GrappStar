const $ = id => document.getElementById(id), KEY = "garden_pulls_v1", PKEY = KEY + "_practice", names = Object.keys(ALL), T3 = ["thick stick", "long screw", "middle stick"];
const empty = () => ({rows: [], del: {}, drafts: {}, gone: {}, out: {}, soil: "settled soil", set: [...T3], way: "level", morn: 1, push: "", pt: 0});
let S = empty(), real = null, end = "out", editing = null, sure = "", kept = "wait", KEPT = null, did = null, base = "", M = null, auto = true;      // did: the half pull that is on the screen now; base: what the form said before anybody touched it
const FRAMED = (() => { try { return window.self !== window.top || (/^http/.test(location.protocol) && window.origin === "null"); } catch (e) { return true; } })();      // in a frame no download, no question box and no sharing can be trusted
const newId = () => (real ? "practice-" : "") + Date.now().toString(36) + Math.random().toString(36).slice(2, 8);

// ---- keeping. Everything typed is kept at once and twice (keep_twice.js: localStorage and IndexedDB, the reason stands there). Two open pages are joined, neither writes over the other.
const readStore = () => { try { return JSON.parse(KEPT.read() || "null"); } catch (e) { return null; } };
// rows: by id, the one that was corrected more often. del: lines removed on purpose. drafts: half pulls. gone: half pulls that were finished or thrown away. out: which version of a line has left the phone
function join(me, d) {
  if (!d || !Array.isArray(d.rows)) return me; const E = empty(); for (const k in E) if (me[k] === undefined) me[k] = E[k];
  Object.assign(me.del, d.del); Object.assign(me.gone, d.gone); const have = new Map(me.rows.map(r => [r.id, r]));
  d.rows.forEach((r, i) => { if (!r.id) r.id = "old" + i; const m = have.get(r.id); if (!m) { me.rows.push(r); have.set(r.id, r); } else if ((r.v || 0) > (m.v || 0) || (r.v || 0) === (m.v || 0) && (r.t || 0) > (m.t || 0)) Object.assign(m, r); });
  me.rows = me.rows.filter(r => !me.del[r.id]);
  for (const [k, x] of Object.entries(d.drafts || {})) if (k !== did && (!me.drafts[k] || x.t > me.drafts[k].t)) me.drafts[k] = x;      // never under the finger
  for (const k in me.gone) delete me.drafts[k]; for (const [k, v] of Object.entries(d.out || {})) if (!(me.out[k] >= v)) me.out[k] = v;
  if (d.push && (d.pt || 0) >= (me.pt || 0)) { me.push = d.push; me.pt = d.pt || 0; } return me;
}
const lacks = (me, d) => { const m = new Map(d.rows.map(r => [r.id, r.v || 0])), no = (a, b) => Object.keys(a).some(k => !(k in (b || {}))); return me.rows.some(r => !(m.get(r.id) >= (r.v || 0))) || no(me.drafts, d.drafts) || no(me.gone, d.gone) || no(me.del, d.del) || (me.pt || 0) > (d.pt || 0); };
const adopt = d => { if (!d) return; for (const k of ["soil", "way", "morn"]) if (d[k]) S[k] = d[k]; const s = (d.set || []).filter(n => names.includes(n)); if (s.length) S.set = s; if (!(S.soil in SOILS)) S.soil = "settled soil"; if (!(S.way in WAYS)) S.way = "level"; };
const write = s => { join(s, readStore()); KEPT.write(JSON.stringify(s)); };
function keep() { if (real) try { localStorage.setItem(PKEY, JSON.stringify({t: Date.now(), S})); } catch (e) { } else write(S); store(); }
function news(d) { const me = real || S; join(me, d); if (lacks(me, d)) write(me); if (real) return; if (did || !startUp()) { if (!did) fresh(); else { list(); result(); store(); } } }      // the other page or the second copy knows more
const startUp = () => { const n = Object.entries(S.drafts).sort((a, b) => b[1].t - a[1].t)[0]; if (n && !startUp.done) { startUp.done = true; resume(n[0]); return true; } return false; };
const left = () => S.rows.filter(r => S.out[r.id] !== (r.v || 0)).length;
const store = () => { const n = S.rows.length, l = left(); $("store").textContent = real ? "Practice numbers stay out of your own table." : kept === "no" ? "THIS PLACE CANNOT KEEP YOUR NUMBERS. Save or copy all results before you close the page." : n ? `${n === 1 ? "1 pull is" : n + " pulls are"} kept, but only on this phone.` + (!l ? " You have saved or copied all of them." : (l < n ? ` ${l} of them are not saved or copied yet. Do it TONIGHT.` : ` Save or copy ${n === 1 ? "it" : "them"} TONIGHT.`) + " A private window forgets them when you close it, and some phones empty the browser after some days.") : "No pulls here yet. What you type stays in this browser, also without internet."; $("store").style.fontWeight = kept === "no" ? 700 : 400; $("allout").hidden = $("allout0").hidden = !n; $("allout").textContent = $("allout0").textContent = OUT[howOut()]; twice(); };
function twice() { const m = new Set(), t = new Set(); for (const r of S.rows) if (good(r)) { const k = [r.way, r.soil, r.round, r.piece].join("|"); if (m.has(k)) t.add(`round ${r.round}, ${r.piece}`); m.add(k); } $("twice").hidden = !t.size; $("twice").textContent = `There twice: ${[...t].join("; ")}. Change the round number of one, or remove the one that was typed by mistake. Until then only the first one counts, and the program on the laptop refuses the table.`; }

// ---- the half pull: every key and every tap is kept, a phone that throws the page away does not ask
const formNow = () => ({way: S.way, soil: S.soil, morn: S.morn, round: $("round").value, piece: $("piece").value, kg: $("kg").value, late: $("late").value, note: $("note").value, end, ed: editing ? editing.id : ""});
const worth = v => !!(v.kg || v.late || v.note || v.end !== "out" || v.ed);
function hold() { const v = formNow(), t = JSON.stringify(v); if (!did && t === base) return; if (did && S.drafts[did] && JSON.stringify(S.drafts[did].v) === t) return; did = did || newId(); S.drafts[did] = {t: Date.now(), v}; keep(); awake(); }
const drop = id => { if (id) { S.gone[id] = 1; delete S.drafts[id]; } };
function aside() { if (did && !worth(formNow())) drop(did); }                                       // another soil or test is chosen: a number that was typed waits below, a mere choice does not
function resume(id) { const v = S.drafts[id].v; aside(); adopt(v); fresh(); editing = v.ed && S.rows.find(r => r.id === v.ed) || null; end = v.end; $("round").value = v.round; $("piece").value = v.piece; for (const k of ["kg", "late", "note"]) $(k).value = v[k]; $("cancel").hidden = false; did = id; S.drafts[id].t = Date.now(); draw(); keep(); awake(); if (worth(v)) say("This pull was typed only half. Here it is again: look at it, then save it."); }
["input", "click"].forEach(w => document.addEventListener(w, () => setTimeout(hold, 0))); addEventListener("pagehide", () => hold()); document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden") hold(); awake(); });
addEventListener("storage", e => { if (e.key !== KEY || !e.newValue) return; try { const d = JSON.parse(e.newValue); if (Array.isArray(d.rows)) news(d); } catch (x) { } }); addEventListener("beforeunload", e => { if (kept === "no" && !real && left()) { e.preventDefault(); e.returnValue = ""; } });
// a wet finger taps twice: the second tap must not answer a question that the first one brought up. Test programs are faster than any finger, for them it is off
let tapGap = navigator.webdriver ? 0 : 400, lastTap = {t: 0, x: 0, y: 0, n: 0}, screenNo = 0, lock = null;
document.addEventListener("click", e => { const t = Date.now(); if (e.detail > 0 && t - lastTap.t < tapGap && Math.abs(e.clientX - lastTap.x) < 40 && Math.abs(e.clientY - lastTap.y) < 40 && lastTap.n !== screenNo) { e.preventDefault(); e.stopPropagation(); return; } if (e.detail > 0) lastTap = {t, x: e.clientX, y: e.clientY, n: screenNo}; }, true);
function awake() { const want = !!did && document.visibilityState === "visible"; if (!want) { if (lock) { const a = lock; lock = null; a.then(l => l && l.release()).catch(() => {}); } return; } if (!lock) try { const a = lock = navigator.wakeLock.request("screen").then(l => { l.addEventListener("release", () => { if (lock === a) lock = null; }); return l; }, () => { if (lock === a) lock = null; return null; }); } catch (e) { lock = null; } }      // half a pull is typed: the screen stays on

// The short sand test (docs/next_version/which_ground/SAND_DAY.md) has its own table for its own program, sand_short.py. Nothing of it goes into the garden table or its sums.
const SAND = {"cart locked": 15, "cart free": 15, "cart turned": 6, "cart half speed": 6, "one scoop": SET.scoops["one scoop"]}, PLAN = SET.sand, MORN = {1: PLAN.one.map(k => "cart " + k), 2: ["one scoop", "cart locked"]}, sand = () => S.way === "sand", cart = p => p.startsWith("cart"), turned = p => p === "cart turned", half = p => p === "cart half speed";
const GROUND = "SOIL VALUES:";                                       // jar, thin rod and weight of a litre, once a morning, in the note of one pull
const wrongPush = t => { const v = number(t.replace(",", ".")); return t && !(v >= 0 && v <= 3) ? "The helper's push must be a number from 0 to 3 kg. Look at the dry run again." : null; };
function wrongSand(r, others) {
  const a = r.kg_first_5cm ? number(r.kg_first_5cm) : null, b = r.kg_60_to_120cm ? number(r.kg_60_to_120cm) : null; if (!(r.piece in SAND)) return "piece must be cart locked, cart free, cart turned, cart half speed or one scoop"; if (!ENDS.includes(r.end)) return "how did it end?"; if (!/^\d+$/.test(r.round)) return "the round must be a whole number"; if (!good(r)) return null;
  for (const x of [a, b]) if (x !== null && !(x >= 0 && x <= 20)) return Number.isNaN(x) ? "that is not a number" : "kg must be between 0 and 20";
  if (turned(r.piece)) { if (a === null) return "the highest kg is missing (0 if it rolled out by itself)"; if (b !== null) return "cart turned has only one number, the highest"; } else if (half(r.piece)) { if (!a) return "the highest kg up to 4 cm is missing"; if (b !== null && b < a) return "the highest kg up to 10 cm cannot be lower than the highest up to 4 cm"; } else if (cart(r.piece)) { if (!a) return "the highest kg is missing"; if (b !== null && b > a) return "the end value cannot be higher than the highest value"; } else if (b === null && !(r.end === "limit" && a !== null)) return "the scoop needs the kg from 60 to 120 cm (0 if it only slid on top)";
  return others.some(o => o !== r && good(o) && o.round === r.round && o.piece === r.piece) ? `${r.piece} is there twice in round ${r.round}` : null;
}
const part = way => S.rows.filter(r => r.way === way);
function parsed(way, but) { const o = []; for (const r of part(way)) { if (r === but) continue; const q = {...r}; if (!wrong(q, o)) o.push(q.ok); } return o; }
function buttons(box, list, on, tap) { $(box).replaceChildren(...list.map(t => { const b = document.createElement("button"); b.type = "button"; b.textContent = t; b.setAttribute("aria-pressed", on(t)); b.onclick = () => tap(t); return b; })); }
const say = (t, bad) => { screenNo++; $("msg").hidden = !t; $("msg").textContent = t || ""; $("msg").className = "msg" + (bad ? " bad" : ""); };
// a question with two buttons. confirm() says no by itself inside a frame
function ask(t, yes, f) { say(t); const d = document.createElement("div"); d.className = "row"; for (const [w, g] of [[yes, f], ["No, leave it", () => {}]]) { const b = document.createElement("button"); b.type = "button"; b.textContent = w; b.onclick = () => { say(""); g(); }; d.append(b); } $("msg").append(d); $("msg").scrollIntoView({block: "center"}); }
const inRound = n => part(S.way).filter(r => (sand() || r.soil === S.soil) && +r.round === +n), kindsIn = n => inRound(n).map(r => r.piece);
const mornOf = n => { const k = kindsIn(n); return k.includes("one scoop") ? 2 : k.some(p => cart(p) && p !== "cart locked") ? 1 : n > PLAN.rounds ? 2 : 1; };
function setFor(n) {                                              // which pieces belong to a round
  if (sand()) return MORN[S.morn]; if (S.way === "up") { const s = S.set.filter(p => !late(p) && p !== "middle stick"); return s.length ? s : S.set; }
  return (+n === 11 || +n === 12) && S.set.length === 3 && T3.every(p => S.set.includes(p)) ? [...S.set, "stick in screw hole"] : S.set;
}
function nextPull() {                                             // the first piece still missing in the last round, else a new round
  const all = [...new Set(part(S.way).filter(r => sand() || r.soil === S.soil).map(r => +r.round || 0))], top = Math.max(0, ...all), here = sand() ? all.filter(n => mornOf(n) === S.morn) : all, n = Math.max(0, ...here), first = sand() ? S.morn === 2 ? Math.max(PLAN.two[0], top + 1) : 1 : S.way === "up" ? 13 : 1, m = n || (all.includes(first) ? top + 1 : first);
  const last = inRound(m), spoiled = last.some(r => !good(r)), miss = setFor(m).find(p => !last.some(r => r.piece === p)); if (!last.length || !spoiled && miss) return [m, miss || setFor(m)[0]]; const k = all.includes(m + 1) ? top + 1 : m + 1; return [k, setFor(k)[0]];
}
function fresh() { editing = null; did = null; sure = ""; end = "out"; const [n, p] = nextPull(); pieces(); $("round").value = n; $("piece").value = p; $("kg").value = $("late").value = $("note").value = ""; $("cancel").hidden = true; base = JSON.stringify(formNow()); draw(); awake(); }
const WAYS = {level: "garden, level", up: "garden, straight up", sand: "sand test, cart and scoop"}, MORNS = {1: "morning 1: cart", 2: "morning 2: scoop"};
const pieces = () => { const L = sand() ? Object.keys(SAND) : names; if ($("piece").options.length !== L.length) $("piece").replaceChildren(...L.map(n => new Option(n, n))); };
const other = f => { aside(); f(); fresh(); keep(); say(""); };                                     // another test or morning
function draw() {
  const typed = () => did && worth(formNow());                    // soil or pieces put right in the middle of a pull: the number stays
  buttons("soil", Object.keys(SOILS), t => t === S.soil, t => { S.soil = t; if (typed()) draw(); else { aside(); fresh(); } keep(); }); buttons("way", Object.values(WAYS), t => t === WAYS[S.way], t => other(() => S.way = Object.keys(WAYS).find(k => WAYS[k] === t))); buttons("morn", Object.values(MORNS), t => t === MORNS[S.morn], t => other(() => S.morn = t === MORNS[2] ? 2 : 1));
  $("garden").hidden = sand(); $("sandtext").hidden = !sand(); $("pushBox").hidden = S.morn === 2; if (!$("note").value.includes(GROUND)) { $("groundBox").hidden = true; ["g1", "g2", "g3"].forEach(k => $(k).value = ""); } $("ground").hidden = S.way !== "level" || part("level").some(r => (r.typed || today()) === today() && r.note.includes(GROUND)); $("text1").hidden = S.morn === 2; $("text2").hidden = S.morn !== 2; if (document.activeElement !== $("push")) $("push").value = S.push || "";
  buttons("set", names, t => S.set.includes(t), t => { const o = S.set.includes(t) ? S.set.filter(x => x !== t) : names.filter(x => x === t || S.set.includes(x)); if (o.length) S.set = o; if (typed()) draw(); else { aside(); fresh(); } keep(); }); buttons("end", ENDS, t => t === end, t => { end = t; sure = ""; form(); });
  form(); list(); result(); store();
}
function form() {
  const p = $("piece").value, n = $("round").value, bad = end === "stone" || end === "broke", has = kindsIn(n), miss = setFor(n).filter(x => !has.includes(x) || editing); [...$("end").children].forEach(b => b.setAttribute("aria-pressed", b.textContent === end));
  $("next").textContent = (editing ? "Change: " : "Next: ") + `round ${n}, ${p}` + (S.way === "up" ? ", straight up" : ""); $("lateBox").hidden = sand() ? turned(p) : !late(p) || S.way === "up";
  $("whichBox").hidden = miss.length < 2; $("whichl").textContent = `Which piece now? Your ${sand() ? S.morn === 2 ? "coin" : "slip from the cup" : "die"} says it`; buttons("which", miss, t => t === p, t => { $("piece").value = t; sure = ""; form(); });
  $("latel").textContent = sand() && half(p) ? "Highest kg up to 10 cm, never lower than the first" : sand() && cart(p) ? "Kg at the end of the way" : `Highest kg from 60 to 120 cm (0 if it ${sand() ? "only slid on top" : "came out before"})`; $("kgl").textContent = (sand() && !cart(p) ? "Highest kg in the first 5 cm, may stay empty" : sand() && turned(p) ? "Highest kg on the scale in the first 4 cm (0 if it rolled out by itself)" : sand() && half(p) ? "Highest kg up to 4 cm" : S.way === "up" || sand() ? "Highest kg" : "Highest kg in the first 5 cm") + (bad ? " (may stay empty)" : `. Stop at ${sand() ? SAND[p] : STOP[p]} kg`); $("save").textContent = editing ? "Save the change" : "Save this pull";
}
function doubt(r) {                                               // allowed, but it looks like a slip of the finger: ask once
  if (r.way === "sand") { if (half(r.piece) && good(r) && !r.kg_60_to_120cm) return "The highest kg up to 10 cm is empty. It stands in the film."; const v = Math.max(+r.kg_first_5cm, +r.kg_60_to_120cm), s = SAND[r.piece]; return r.end === "out" && v > s * 1.05 ? `${v} kg is over the stop number ${s} of this piece.` : r.end === "limit" && v < s * .9 ? `"limit" means you stopped at ${s} kg, but you typed ${v}.` : ""; }
  if (!good(r) || r.way === "up") return ""; const v = late(r.piece) && r.ok.kg ? r.ok.kg : r.ok.first, stop = STOP[r.piece], o = parsed("level", editing).filter(p => p.soil === r.soil && p.piece === r.piece && good(p)).map(p => p.kg), q = P.pieces[ALL[r.piece]][SOILS[r.soil]];
  if (r.end === "out" && v > stop * 1.05) return `${v} kg is over the stop number ${stop} of this piece.`;
  if (r.end === "limit" && v < stop * .9) return `"limit" means you stopped at ${stop} kg, but you typed ${v}.`;
  if (o.length >= 2) { const m = median(o); if (m > 0 && v > 0 && (v > 2.5 * m || v < m / 2.5)) return `${v} kg is far from your other pulls of the ${r.piece} (middle ${f2(m)} kg).`; }
  else if (v > 0 && (v > 2.5 * q.high / G || v < q.low / G / 2.5)) return `${v} kg is far outside the prediction (${f2(q.low / G)} to ${f2(q.high / G)} kg).`;
  return "";
}
const wasOf = r => `${r.round}, ${r.piece}, ${[r.kg_first_5cm, r.kg_60_to_120cm].filter(Boolean).join(" / ") || "no"} kg, ${r.end}`;
$("f").onsubmit = e => {
  e.preventDefault(); if (!KEPT) return; if (!real) join(S, readStore()); if (did && S.gone[did]) { fresh(); say("This pull was finished on the other open page already. It is in the table once."); return; } if (editing && S.del[editing.id]) editing = null;
  const t = id => $(id).value.trim(), piece = $("piece").value, r = {way: S.way, soil: sand() ? "dry sand" : S.soil, round: t("round"), piece, kg_first_5cm: t("kg").replace(",", "."), kg_60_to_120cm: sand() && turned(piece) ? "" : sand() || late(piece) && S.way === "level" ? t("late").replace(",", ".") : end === "out" && t("kg") ? "0" : "", end, note: t("note")}; if (real) r.note = "INVENTED " + r.note.replace(/^INVENTED ?/, "");
  const w = sand() ? wrongSand(r, part("sand").filter(o => o !== editing)) : wrong(r, parsed(S.way, editing)); if (w) { say(w[0].toUpperCase() + w.slice(1) + ".", true); return; }
  const d = doubt(r), k = JSON.stringify([r.round, r.piece, r.kg_first_5cm, r.kg_60_to_120cm, r.end]); if (d && sure !== k) { sure = k; say(d + " A typing mistake? Correct it. Is it right? Press save again."); return; }
  delete r.ok; r.t = Date.now(); const old = editing; r.typed = old && old.typed || today(); if (old) { const a = wasOf(old); if (a !== wasOf(r)) r.was = (old.was ? old.was + "; " : "") + a; Object.assign(old, r, {v: (old.v || 0) + 1}); } else S.rows.push(Object.assign(r, {id: did || newId(), v: 0})); drop(did);
  const full = !old && setFor(r.round).every(p => inRound(r.round).some(q => q.piece === p && good(q))), day = sand() ? {[PLAN.rounds]: "the first morning", [PLAN.two[1]]: "the second morning"}[r.round] : S.way === "level" && T3.every(p => S.set.includes(p)) ? {6: "the first morning", 12: "the second morning"}[r.round] : ""; fresh(); keep(); say(!old && !good(r) ? `Written down. Do the whole round again: it is round ${$("round").value} now.` : full && day ? `Round ${r.round} is complete, that was ${day}. Send or save all results tonight.` : ""); $("kg").focus({preventScroll: true});
};
$("ground").onclick = () => { $("groundBox").hidden = !$("groundBox").hidden; const m = $("note").value.split(GROUND)[1]; if (m) m.split(";")[0].split("|").forEach(t => { t = t.trim(); ["jar ", "rod ", "litre "].forEach((w, i) => { if (t.startsWith(w)) $(["g1", "g2", "g3"][i]).value = t.slice(w.length); }); }); }; const G3 = ["g1", "g2", "g3"]; G3.forEach(k => $(k).oninput = () => { const t = G3.map((q, i) => $(q).value.trim().replace(/[;|]/g, ",") && ["jar ", "rod ", "litre "][i] + $(q).value.trim().replace(/[;|]/g, ",")).filter(Boolean).join(" | "), old = $("note").value.replace(new RegExp(GROUND + "[^;]*;? ?"), ""); $("note").value = (t ? `${GROUND} ${t}${old ? "; " : ""}` : "") + old; }); let pushWas = ""; $("push").onfocus = () => pushWas = S.push; const setPush = t => { S.push = t; S.pt = Date.now(); keep(); }; $("push").oninput = () => { const t = $("push").value.trim().replace(",", "."); if (t !== S.push && !wrongPush(t)) setPush(t); };
$("push").onchange = () => { const w = wrongPush($("push").value.trim().replace(",", ".")); if (w) { if (S.push !== pushWas) setPush(pushWas); $("push").value = S.push || ""; say(w, true); } };
$("cancel").onclick = () => { drop(did); fresh(); keep(); say(""); }; $("piece").onchange = $("round").oninput = () => { sure = ""; form(); };
function list() {
  const n = part("level").length, u = part("up").length, d = part("sand").length, B = (t, f) => { const b = document.createElement("button"); b.type = "button"; b.textContent = t; b.onclick = f; return b; }; $("count").textContent = `Garden: ${n} level pulls${u ? `, ${u} straight up` : ""}.${d ? ` Sand test: ${d} pulls.` : ""}`; $("csvup").hidden = !u; $("csvsand").hidden = !d;
  $("half").replaceChildren(...Object.entries(S.drafts).filter(([k, x]) => k !== did && worth(x.v)).sort((a, b) => b[1].t - a[1].t).map(([k, {v}]) => { const e = document.createElement("div"), l = document.createElement("div"); e.className = "msg"; e.append(`Typed only half: round ${v.round}, ${v.piece}${v.way === "up" ? ", straight up" : ""}${v.kg ? `, ${v.kg} kg` : ""}.`, l); l.className = "row"; l.append(B("Go on with it", () => { resume(k); $("next").scrollIntoView(); }), B("Throw it away", () => { drop(k); keep(); list(); })); return e; }));
  $("list").replaceChildren(...S.rows.map(r => { const tr = document.createElement("tr"); [r.round + (r.way === "up" ? " up" : r.way === "sand" ? " sand" : ""), r.piece + (r.was ? ` (changed, was ${r.was})` : ""), r.way === "sand" && !turned(r.piece) || late(r.piece) && r.way === "level" ? `${r.kg_first_5cm} / ${r.kg_60_to_120cm}` : r.kg_first_5cm, r.end].forEach(t => { const d = document.createElement("td"); d.textContent = t; tr.append(d); });
    const d = document.createElement("td"); d.append(B("Change", () => { aside(); S.way = r.way; if (r.way !== "sand") S.soil = r.soil; else S.morn = mornOf(+r.round); fresh(); editing = r; end = r.end; $("round").value = r.round; $("piece").value = r.piece; $("kg").value = r.kg_first_5cm; $("late").value = r.way === "sand" || late(r.piece) ? r.kg_60_to_120cm : ""; $("note").value = r.note; $("cancel").hidden = false; draw(); base = JSON.stringify(formNow()); $("next").scrollIntoView(); }), " ",
      B("Remove", () => { const p = document.createElement("div"); p.textContent = "Only a line typed by mistake. A bad pull stays in, as stone or broke."; d.replaceChildren(p, B("Remove it", () => { screenNo++; if (editing === r) { drop(did); fresh(); } S.del[r.id] = 1; S.rows = S.rows.filter(x => x.id !== r.id); if (!did) fresh(); else { list(); result(); } keep(); }), " ", B("Keep it", () => { screenNo++; list(); })); screenNo++; })); tr.append(d); return tr; }).reverse());
}
const flagged = () => !!real || writeCsv(S.rows).toUpperCase().includes("INVENTED");
function result() {
  const p = parsed("level"), so = soilsOf(p.filter(good)); $("res").hidden = !so.length; $("rep").textContent = p.length ? report(p, P, flagged()) : "No pulls yet."; if (!so.length) { $("rs").replaceChildren(); $("rp").replaceChildren(); M = null; return; }
  const s0 = so.includes($("rs").value) ? $("rs").value : so.includes(S.soil) ? S.soil : so[0]; $("rs").replaceChildren(...so.map(s => new Option(s, s, false, s === s0)));
  const pr = auto ? null : PAIRS.find(x => x.join("/") === $("rp").value); M = model(p, P, flagged(), s0, pr); $("rp").replaceChildren(...PAIRS.map(x => new Option(x.join(" / "), x.join("/"), false, x.join() === M.pair.join())));
  $("chart").innerHTML = svg(M, "page"); $("say").replaceChildren(...M.sentences.map(t => { const l = document.createElement("li"); l.textContent = t; return l; })); const ns = nextStep(p.filter(q => q.soil === s0)); $("nextstep").hidden = !ns; $("nextstep").textContent = ns || ""; $("up").textContent = upLine(parsed("up")) || "";
}
$("rs").onchange = () => { auto = true; result(); }; $("rp").onchange = () => { auto = false; result(); };
const pre = () => flagged() ? "INVENTED_" : "", today = () => { const d = new Date(), p = n => String(n).padStart(2, "0"); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`; };
// the day on which each round was typed stands in a line above the garden table: the result needs to know which rounds belong to day one and which to day two
const typed = () => { const D = {}; part("level").forEach(r => { if (r.typed) (D[r.typed] = D[r.typed] || new Set()).add(+r.round); }); const k = Object.keys(D).sort(); return k.length ? `# typed on ${k.map(d => `${d} rounds ${[...D[d]].sort((a, b) => a - b).join(" ")}`).join("; ")}\n` : ""; };
const table = way => (flagged() ? "# INVENTED DATA, NOT A MEASUREMENT\n" : "") + (way === "sand" && S.push ? `# helper_push_kg=${S.push}\n` : "") + (way === "level" ? typed() : "") + writeCsv(part(way).map(r => r.was ? {...r, note: [r.note, "changed, was " + r.was].filter(Boolean).join("; ")} : r));

// ---- out of the phone. The pulls are safe only when they have left it: remember which ones were saved or copied last
const safe = way => { S.rows.forEach(r => { if (!way || r.way === way) S.out[r.id] = r.v || 0; }); keep(); };
let SAVER = null; if (FRAMED) try { window.claude.use("downloads").then(x => { SAVER = x; store(); }, () => {}); } catch (e) { }      // a published page may be allowed to hand out files
function canShare() { try { return !!(navigator.canShare && navigator.canShare({files: [new File(["x"], "x.txt", {type: "text/plain"})]})); } catch (e) { return false; } }
function howOut() { return canShare() && !FRAMED ? "send" : !FRAMED || SAVER ? "file" : "copy"; } var OUT = {send: "Send all results", file: "Save all results as a file", copy: "Copy all results"};
async function give(data, name, type) {                           // true: it is out
  if (!FRAMED) { const a = document.createElement("a"); a.href = URL.createObjectURL(typeof data === "string" ? new Blob([data], {type}) : data); a.download = name; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 20000); return true; }
  if (SAVER) try { await SAVER.save({filename: name, data}); return true; } catch (e) { if (e && e.code === "declined") return false; }
  if (typeof data === "string") return copy(data, null); tell("Pictures cannot be saved here. Take a screenshot of the result."); return false;
}
const tell = t => { $("told").textContent = t; if (t) $("told").scrollIntoView({block: "nearest"}); };
async function copy(t, b) { $("text").hidden = false; $("text").value = t; let ok = false; try { await navigator.clipboard.writeText(t); ok = true; } catch (e) { $("text").focus(); $("text").select(); try { ok = document.execCommand("copy"); } catch (x) { } } tell(ok ? "Copied. Paste it into a chat or a mail to yourself." : "Copying is not allowed here. Press long on the text below and choose Copy."); if (ok) $("text").hidden = true; return ok; }
for (const [id, w, f] of [["csv", "level", "my_pulls.csv"], ["csvup", "up", "my_pulls_up.csv"], ["csvsand", "sand", "sand_short.csv"]]) $(id).onclick = async () => { if (await give(table(w), pre() + f, "text/csv")) safe(w); };
const tables = () => [["level", ""], ["up", "straight up:\n"], ["sand", "sand test, sand_short.csv:\n"]].filter(x => part(x[0]).length).map(([w, h], i) => (i ? h : "") + table(w)).join("\n");
// one file with everything: what to read stands behind #, so first_numbers/from_phone.py takes the same file; the last line is for this page. As .txt, because phones do not pass every other kind on
const allName = () => `${pre()}garden_pulls_${today()}.txt`, behind = L => L.filter(Boolean).join("\n\n").split("\n").map(l => ("# " + l).trim()).join("\n") + "\n";
const allText = () => behind([`${flagged() ? "INVENTED DATA, NOT A MEASUREMENT\n" : ""}Garden pull test and sand test, ${today()}. ${$("count").textContent}`, ...(M ? M.sentences : []), $("up").textContent, $("rep").textContent, S.push && `Helper's push from the dry run: ${S.push} kg`]) + "\n" + tables() + "\n" + behind(["For the phone page, please do not change: " + JSON.stringify({kit: "garden_pulls", rows: S.rows, push: S.push, pt: S.pt})]);
async function allOut() {
  tell(""); const how = howOut(), n = S.rows.length; if (how === "send") { try { await navigator.share({files: [new File([allText()], allName(), {type: "text/plain"})], title: allName()}); safe(); tell(`Handed over: ${n} pulls. Look if they have arrived.`); } catch (e) { tell("Not sent. Press again, or use Copy the table."); } return; }
  if (how === "copy") { if (await copy(allText())) safe(); } else if (await give(allText(), allName(), "text/plain")) { safe(); if (FRAMED ? SAVER : true) tell(`Saved: ${allName()}. Look into your downloads and send it to yourself.`); } else if (!$("told").textContent) tell("Not saved. Press again, or use Copy the table.");
}
$("allout").onclick = allOut; $("allout0").onclick = allOut; $("copy").onclick = async () => { if (await copy(tables())) safe(); }; $("c_say").onclick = () => copy((M.invented ? "INVENTED DATA, NOT A MEASUREMENT\n" : "") + [...M.sentences, $("up").textContent].filter(Boolean).join("\n"));
for (const z of ["slide", "A4", "phone"]) $("p_" + z).onclick = () => { const i = new Image(), [w, h] = SIZES[z], m = M; i.onload = () => { const c = document.createElement("canvas"); c.width = w; c.height = h; c.getContext("2d").drawImage(i, 0, 0, w, h); c.toBlob(b => give(b, `${pre()}my_pulls_${z}.png`, "image/png")); }; i.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg(m, z)); };

// ---- back in
function findKit(s) { const a = s.search(/\{\s*"kit"\s*:\s*"garden_pulls"/); if (a < 0) return null; let deep = 0, q = false; for (let i = a; i < s.length; i++) { const c = s[i]; if (q) { if (c === "\\") i++; else if (c === '"') q = false; } else if (c === '"') q = true; else if (c === "{") deep++; else if (c === "}" && !--deep) try { const d = JSON.parse(s.slice(a, i + 1)); return Array.isArray(d.rows) ? d : null; } catch (e) { return null; } } return null; }
const clean = r => { const o = {}; for (const k of ["id", "way", "was", "typed", ...COLUMNS]) if (r[k] !== undefined) o[k] = String(r[k]); for (const k of ["v", "t"]) o[k] = +r[k] || 0; for (const k of COLUMNS) o[k] = o[k] || ""; return o; };
function putIn(way, rows, more) {                                  // a whole table: it takes the place of the one that is here
  const go = () => { aside(); part(way).forEach(r => S.del[r.id] = 1); S.rows = S.rows.filter(r => r.way !== way).concat(rows.map(r => Object.assign(r, {id: newId(), v: 0, t: Date.now()}))); S.way = way; if (more) more(); fresh(); keep(); say(`${rows.length} pulls read.`); };
  const n = part(way).length; if (n) ask(`Replace the ${n} pulls that are here by the ${rows.length} of the file?`, "Replace them", go); else go();
}
function readSand(t) {
  const L = splitCsv(t.replace(/^\uFEFF/, "").replace(/\r\n?/g, "\n").split("\n").filter(l => l.trim() && !l.startsWith("#")).join("\n")), H = L.shift().map(x => x.trim()), o = [];
  L.forEach((c, i) => { const r = {way: "sand"}; COLUMNS.forEach(k => r[k] = (c[H.indexOf(k)] || "").trim()); if (!r.kg_first_5cm && !r.kg_60_to_120cm && !r.end) return; for (const k of ["kg_first_5cm", "kg_60_to_120cm"]) r[k] = r[k].replace(",", "."); const w = wrongSand(r, o); if (w) throw new Error(`line ${i + 2}: ${w}`); o.push(r); });
  if (!o.length) throw new Error("The table is empty"); const h = /^#.*helper_push_kg=([^\s,]+(?:,\d+)?)/m.exec(t), hp = h ? h[1].replace(",", ".") : ""; if (wrongPush(hp)) throw new Error("helper_push_kg must be 0 to 3");
  putIn("sand", o, () => { if (hp) { S.push = hp; S.pt = Date.now(); } });
}
function readText(t, name = "") {
  try {
    const k = findKit(t); if (k) { const n = S.rows.length, rows = k.rows.filter(r => r && r.id && r.way in WAYS && (real || !/^practice/.test(r.id))).map(clean); rows.forEach(r => { delete S.del[r.id]; }); if (!real) { const d = readStore(); if (d) { join(S, d); rows.forEach(r => { delete S.del[r.id]; }); } } join(S, {rows, push: typeof k.push === "string" && !wrongPush(k.push) ? k.push : "", pt: +k.pt || 0}); if (did) draw(); else fresh(); if (real) keep(); else { KEPT.write(JSON.stringify(S)); store(); } say(`${rows.length} pulls read, ${S.rows.length - n} of them new. Nothing that was here is lost.`); return; }
    if (/^[^,\n]*,[^,\n]*,(cart |"?cart )/m.test(t) || /sand/i.test(name)) { readSand(t); return; }
    const r = read(t, name); if (!r.pulls.length) throw new Error("The table is empty");
    putIn(/_up\b/.test(name) ? "up" : "level", r.pulls.map(p => ({soil: p.soil, way: /_up\b/.test(name) ? "up" : "level", round: String(p.round), piece: p.piece, kg_first_5cm: p.first === null ? "" : String(p.first), kg_60_to_120cm: p.late === null ? "" : String(p.late), end: p.end, note: (r.invented && !/INVENTED/i.test(p.note) ? "INVENTED " : "") + p.note})), () => S.soil = r.pulls[0].soil);
  } catch (x) { say("Please look at the table, " + x.message, true); $("msg").scrollIntoView({block: "center"}); }
}
$("load").onclick = () => $("file").click(); $("file").onchange = async e => { const f = e.target.files[0]; e.target.value = ""; if (f) readText(await f.text(), f.name); }; $("readgo").onclick = () => { const t = $("paste").value; $("paste").value = ""; if (t.trim()) readText(t); };
$("practice").onclick = () => {
  auto = true; if (real) { S = real; real = null; try { localStorage.removeItem(PKEY); } catch (e) { } did = null; } else {
    hold(); let q = 7; const die = () => (q = q * 16807 % 2147483647) / 2147483647, bell = () => die() + die() + die() + die() + die() + die() - 3; real = S; S = empty(); did = null; S.set = ["thick stick", "long screw"];
    for (let i = 1; i <= 12; i++) { const g = bell() * .2; for (const [n, m] of [["thick stick", 5], ["long screw", 4.8]]) S.rows.push({id: newId(), v: 0, t: 1, way: "level", soil: S.soil, round: String(i), piece: n, kg_first_5cm: f2(m * Math.exp(g + bell() * .3)), kg_60_to_120cm: "0", end: "out", note: "INVENTED"}); } }
  mode(); fresh(); keep(); say(""); scrollTo(0, 0);
};
if (location.protocol === "file:") $("door").href = "../../../../testkit/enter.html";
{ const g = PLAN.guess, one = PLAN.one; $("text1").textContent = `Loose dry sand. Rounds 1 to ${PLAN.rounds}, only the cart, each kind once in every round: ${one.join(", ")}. No turned wheels that day? Leave them out. Our guesses before any pull, on the scale: ${one.map(k => `${k} ${g[k]} kg`).join(", ")}. Half speed is for another day: choose it under Piece.`; $("text2").textContent = `Loose dry sand. Rounds ${PLAN.two[0]} to ${PLAN.two[1]}, the scoop and once more the locked cart in every round. Our guesses before any pull: scoop ${g.scoop} kg, locked cart ${g.locked} kg. The ribs come after that, on the other page.`; }      // every number out of SAND_DAY.md, through build.py
const mode = () => { $("inv").hidden = !real; $("practice").textContent = real ? "End the practice, back to my own numbers" : "Practise with invented numbers"; };
KEPT = keepTwice(KEY, t => { try { const d = JSON.parse(t); if (!S.rows.length && !real && !did) adopt(d); news(d); } catch (e) { } }, ok => { kept = ok ? "yes" : "no"; store(); }, (a, b) => JSON.stringify(join(JSON.parse(a), JSON.parse(b))));
{ const d = readStore(); adopt(d); join(S, d); try { const p = JSON.parse(localStorage.getItem(PKEY) || "null"); if (p && Date.now() - p.t < 108e5) { real = S; S = p.S; } else localStorage.removeItem(PKEY); } catch (e) { } mode(); if (startUp()) setTimeout(() => $("next").scrollIntoView(), 0); else fresh(); startUp.done = !!S.rows.length || startUp.done; }
KEPT.done().then(() => { startUp.done = true; document.body.dataset.ready = "1"; });
