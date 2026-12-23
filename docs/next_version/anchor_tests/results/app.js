const $ = id => document.getElementById(id), KEY = "garden_pulls_v1", names = Object.keys(PIECES);
let S = {rows: [], soil: "settled soil", set: ["thick stick", "long screw"], way: "level"}, real = null, end = "out", editing = null, sure = "", canStore = true;
try { const t = localStorage.getItem(KEY); if (t) S = Object.assign(S, JSON.parse(t)); localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { canStore = false; }
const keep = () => { if (real) return; try { localStorage.setItem(KEY, JSON.stringify(S)); canStore = true; } catch (e) { canStore = false; } store(); };
const store = () => { $("store").textContent = real ? "Practice numbers are not kept." : canStore ? "Everything you save stays in this browser, also without internet." : "THIS BROWSER CANNOT KEEP YOUR NUMBERS. Save the table before you close the page."; };
const part = way => S.rows.filter(r => r.way === way);
function parsed(way, but) { const o = []; for (const r of part(way)) { if (r === but) continue; const q = {...r}; if (!wrong(q, o)) o.push(q.ok); } return o; }
const say = (t, bad) => { $("msg").hidden = !t; $("msg").textContent = t || ""; $("msg").className = "msg" + (bad ? " bad" : ""); };
function buttons(box, list, on, tap) { $(box).replaceChildren(...list.map(t => { const b = document.createElement("button"); b.type = "button"; b.textContent = t; b.setAttribute("aria-pressed", on(t)); b.onclick = () => tap(t); return b; })); }
function nextPull() {                                             // the first piece still missing in the last round, else a new round
  const here = part(S.way).filter(r => r.soil === S.soil), set = S.way === "up" ? S.set.filter(n => !late(n)) : S.set; let n = Math.max(0, ...here.map(r => +r.round || 0)); if (!n) n = S.way === "up" ? 13 : 1;
  const last = here.filter(r => +r.round === n), spoiled = last.some(r => r.end === "stone" || r.end === "broke"), miss = set.find(p => !last.some(r => r.piece === p)); return last.length && (spoiled || !miss) ? [n + 1, set[0]] : [n, miss || set[0]];
}
function fresh() { editing = null; sure = ""; end = "out"; const [n, p] = nextPull(); $("round").value = n; $("piece").value = p; $("kg").value = $("late").value = $("note").value = ""; $("cancel").hidden = true; draw(); }
function draw() {
  buttons("soil", Object.keys(SOILS), t => t === S.soil, t => { S.soil = t; keep(); fresh(); }); buttons("way", ["level", "straight up"], t => (t === "level") === (S.way === "level"), t => { S.way = t === "level" ? "level" : "up"; keep(); fresh(); });
  buttons("set", names, t => S.set.includes(t), t => { const o = S.set.includes(t) ? S.set.filter(x => x !== t) : names.filter(x => x === t || S.set.includes(x)); if (o.length) S.set = o; keep(); fresh(); }); buttons("end", ENDS, t => t === end, t => { end = t; sure = ""; form(); });
  form(); list(); result(); store();
}
function form() {
  const p = $("piece").value, bad = end === "stone" || end === "broke"; [...$("end").children].forEach(b => b.setAttribute("aria-pressed", b.textContent === end));
  $("next").textContent = (editing ? "Change: " : "Next: ") + `round ${$("round").value}, ${p}` + (S.way === "up" ? ", straight up" : ""); $("lateBox").hidden = !late(p) || S.way === "up"; $("kgl").textContent = (S.way === "up" ? "Highest kg" : "Highest kg in the first 5 cm") + (bad ? " (may stay empty)" : `. Stop at ${STOP[p]} kg`); $("save").textContent = editing ? "Save the change" : "Save this pull";
}
function doubt(r) {                                               // allowed, but it looks like a slip of the finger: ask once
  if (!good(r) || r.way === "up") return ""; const v = late(r.piece) && r.ok.kg ? r.ok.kg : r.ok.first, stop = STOP[r.piece], o = parsed("level", editing).filter(p => p.soil === r.soil && p.piece === r.piece && good(p)).map(p => p.kg), q = P.pieces[PIECES[r.piece]][SOILS[r.soil]];
  if (r.end === "out" && v > stop * 1.05) return `${v} kg is over the stop number ${stop} of this piece.`;
  if (r.end === "limit" && v < stop * .9) return `"limit" means you stopped at ${stop} kg, but you typed ${v}.`;
  if (o.length >= 2) { const m = median(o); if (m > 0 && v > 0 && (v > 2.5 * m || v < m / 2.5)) return `${v} kg is far from your other pulls of the ${r.piece} (middle ${f2(m)} kg).`; }
  else if (v > 0 && (v > 2.5 * q.high / G || v < q.low / G / 2.5)) return `${v} kg is far outside the prediction (${f2(q.low / G)} to ${f2(q.high / G)} kg).`;
  return "";
}
$("f").onsubmit = e => {
  e.preventDefault(); const t = id => $(id).value.trim(), piece = $("piece").value, r = {way: S.way, soil: editing ? editing.soil : S.soil, round: t("round"), piece, kg_first_5cm: t("kg").replace(",", "."), kg_60_to_120cm: late(piece) && S.way === "level" ? t("late").replace(",", ".") : end === "out" && t("kg") ? "0" : "", end, note: t("note")}; if (real) r.note = "INVENTED " + r.note.replace(/^INVENTED ?/, "");
  const w = wrong(r, parsed(S.way, editing)); if (w) { say(w[0].toUpperCase() + w.slice(1) + ".", true); return; }
  const d = doubt(r), k = JSON.stringify([r.round, r.piece, r.kg_first_5cm, r.kg_60_to_120cm, r.end]); if (d && sure !== k) { sure = k; say(d + " A typing mistake? Correct it. Is it right? Press save again."); return; }
  delete r.ok; if (editing) S.rows[S.rows.indexOf(editing)] = r; else S.rows.push(r); keep(); fresh(); say(""); $("kg").focus({preventScroll: true});
};
$("cancel").onclick = () => { fresh(); say(""); }; $("piece").onchange = $("round").oninput = () => { sure = ""; form(); };
function list() {
  const n = part("level").length, u = part("up").length; $("count").textContent = `${n} level pulls${u ? `, ${u} straight up` : ""}.`; $("csvup").hidden = !u;
  $("list").replaceChildren(...S.rows.map(r => { const tr = document.createElement("tr"); [r.round + (r.way === "up" ? " up" : ""), r.piece, late(r.piece) && r.way === "level" ? `${r.kg_first_5cm} / ${r.kg_60_to_120cm}` : r.kg_first_5cm, r.end].forEach(t => { const d = document.createElement("td"); d.textContent = t; tr.append(d); });
    const d = document.createElement("td"), b = document.createElement("button"), x = document.createElement("button"); b.textContent = "Change"; b.onclick = () => { S.way = r.way; S.soil = r.soil; end = r.end; editing = r; draw(); $("round").value = r.round; $("piece").value = r.piece; $("kg").value = r.kg_first_5cm; $("late").value = r.kg_60_to_120cm; $("note").value = r.note; $("cancel").hidden = false; sure = ""; form(); $("next").scrollIntoView(); };
    x.textContent = "Remove"; x.onclick = () => { if (confirm("Only remove a line that was typed by mistake. A bad pull stays in, as stone or broke. Remove it?")) { S.rows.splice(S.rows.indexOf(r), 1); keep(); fresh(); } }; d.append(b, " ", x); tr.append(d); return tr; }).reverse());
}
let M = null, auto = true;
const flagged = () => !!real || writeCsv(S.rows).toUpperCase().includes("INVENTED");
function result() {
  const p = parsed("level"), so = soilsOf(p.filter(good)); $("res").hidden = !so.length; $("rep").textContent = p.length ? report(p, P, flagged()) : "No pulls yet."; if (!so.length) { $("rs").replaceChildren(); $("rp").replaceChildren(); M = null; return; }
  const s0 = so.includes($("rs").value) ? $("rs").value : so.includes(S.soil) ? S.soil : so[0]; $("rs").replaceChildren(...so.map(s => new Option(s, s, false, s === s0)));
  const pr = auto ? null : PAIRS.find(x => x.join("/") === $("rp").value); M = model(p, P, flagged(), s0, pr); $("rp").replaceChildren(...PAIRS.map(x => new Option(x.join(" / "), x.join("/"), false, x.join() === M.pair.join())));
  $("chart").innerHTML = svg(M, "phone"); $("say").replaceChildren(...M.sentences.map(t => { const l = document.createElement("li"); l.textContent = t; return l; })); $("up").textContent = upLine(parsed("up")) || "";
}
$("rs").onchange = () => { auto = true; result(); }; $("rp").onchange = () => { auto = false; result(); };
const pre = () => flagged() ? "INVENTED_" : "";
function give(blob, name) { const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 20000); }
const table = way => (flagged() ? "# INVENTED DATA, NOT A MEASUREMENT\n" : "") + writeCsv(part(way));
$("csv").onclick = () => give(new Blob([table("level")], {type: "text/csv"}), pre() + "my_pulls.csv"); $("csvup").onclick = () => give(new Blob([table("up")], {type: "text/csv"}), pre() + "my_pulls_up.csv");
async function copy(t, b) { $("text").hidden = false; $("text").value = t; const old = b.textContent; try { await navigator.clipboard.writeText(t); b.textContent = "Copied"; } catch (e) { $("text").focus(); $("text").select(); b.textContent = "Marked below, copy it"; } setTimeout(() => b.textContent = old, 2500); }
$("copy").onclick = e => copy(table("level") + (part("up").length ? "\nstraight up:\n" + table("up") : ""), e.target); $("c_say").onclick = e => copy((M.invented ? "INVENTED DATA, NOT A MEASUREMENT\n" : "") + [...M.sentences, $("up").textContent].filter(Boolean).join("\n"), e.target);
for (const z in SIZES) $("p_" + z).onclick = () => { const i = new Image(), [w, h] = SIZES[z], m = M; i.onload = () => { const c = document.createElement("canvas"); c.width = w; c.height = h; c.getContext("2d").drawImage(i, 0, 0, w, h); c.toBlob(b => give(b, `${pre()}my_pulls_${z}.png`)); }; i.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg(m, z)); };
$("load").onclick = () => $("file").click();
$("file").onchange = async e => { const f = e.target.files[0]; e.target.value = ""; if (!f) return; try { const t = await f.text(), r = read(t, f.name), way = /_up\b/.test(f.name) ? "up" : "level"; if (!r.pulls.length) throw new Error("The table is empty"); if (part(way).length && !confirm(`Replace the ${part(way).length} pulls that are here?`)) return;
  S.rows = S.rows.filter(x => x.way !== way).concat(r.pulls.map(p => ({way, soil: p.soil, round: String(p.round), piece: p.piece, kg_first_5cm: p.first === null ? "" : String(p.first), kg_60_to_120cm: p.late === null ? "" : String(p.late), end: p.end, note: (r.invented && !/INVENTED/i.test(p.note) ? "INVENTED " : "") + p.note}))); S.soil = r.pulls[0].soil; S.way = way; keep(); fresh(); say(`${r.pulls.length} pulls read.`); } catch (x) { say("Please look at the table, " + x.message, true); $("msg").scrollIntoView(); } };
$("practice").onclick = () => {
  if (real) { S = real; real = null; $("inv").hidden = true; $("practice").textContent = "Practise with invented numbers"; auto = true; fresh(); scrollTo(0, 0); return; }
  let q = 7; const die = () => (q = q * 16807 % 2147483647) / 2147483647, bell = () => die() + die() + die() + die() + die() + die() - 3; real = S; S = {rows: [], soil: "settled soil", set: ["thick stick", "long screw"], way: "level"}; auto = true;
  for (let i = 1; i <= 12; i++) { const g = bell() * .2; for (const [n, m] of [["thick stick", 5], ["long screw", 4.8]]) S.rows.push({way: "level", soil: S.soil, round: String(i), piece: n, kg_first_5cm: f2(m * Math.exp(g + bell() * .3)), kg_60_to_120cm: "0", end: "out", note: "INVENTED"}); }
  $("inv").hidden = false; $("practice").textContent = "End the practice, back to my own numbers"; fresh(); scrollTo(0, 0);
};
$("piece").replaceChildren(...names.map(n => new Option(n, n))); fresh();
