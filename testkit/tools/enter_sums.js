/* The sums of analyse.py once more, for the phone. Same names, same order, same numbers: tests/enter_app_test.js types numbers
   into the page and holds every result against analyse.py. Change one, change both. The predictions (P) come from analyse.py itself,
   tools/make_sheets.py copies them in. Left out here: Weibull and the lower bound for 90 % of all pulls. */
const G = P.G;

/* ---- plain statistics */
function betacf(a, b, x) {
  const qab = a + b, qap = a + 1, qam = a - 1, tiny = v => Math.abs(v) > 1e-300 ? v : 1e-300;
  let c = 1, d = 1 / tiny(1 - qab * x / qap), h = d;
  for (let m = 1; m < 500; m++) {
    for (const aa of [m * (b - m) * x / ((qam + 2 * m) * (a + 2 * m)), -(a + m) * (qab + m) * x / ((a + 2 * m) * (qap + 2 * m))]) {
      d = 1 / tiny(1 + aa * d); c = tiny(1 + aa / c); h *= d * c;
    }
    if (Math.abs(d * c - 1) < 1e-14) break;
  }
  return h;
}
function lgamma(z) {                                                   /* Lanczos, good to about 14 digits */
  const g = [0.99999999999980993, 676.5203681218851, -1259.1392167224028, 771.32342877765313, -176.61502916214059, 12.507343278686905, -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];
  if (z < 0.5) return Math.log(Math.PI / Math.sin(Math.PI * z)) - lgamma(1 - z);
  z -= 1;
  let s = g[0]; const t = z + 7.5;
  for (let i = 1; i < 9; i++) s += g[i] / (z + i);
  return 0.5 * Math.log(2 * Math.PI) + (z + 0.5) * Math.log(t) - t + Math.log(s);
}
function betaCdf(x, a, b) {
  if (x <= 0) return 0;
  if (x >= 1) return 1;
  const f = Math.exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * Math.log(x) + b * Math.log1p(-x));
  return x < (a + 1) / (a + b + 2) ? f * betacf(a, b, x) / a : 1 - f * betacf(b, a, 1 - x) / b;
}
function solve(f, lo, hi) { for (let i = 0; i < 200; i++) { const m = (lo + hi) / 2; if (f(m) < 0) lo = m; else hi = m; } return (lo + hi) / 2; }
const tMemo = {};
function tValue(v) {
  if (!tMemo[v]) tMemo[v] = solve(t => (t > 0 ? 1 - 0.5 * betaCdf(v / (v + t * t), v / 2, 0.5) : 0.5) - 0.975, 0, 1000);
  return tMemo[v];
}
const sum = x => x.reduce((a, b) => a + b, 0), mean = x => sum(x) / x.length, sorted = x => x.slice().sort((a, b) => a - b);
const sdOf = x => { const m = mean(x); return Math.sqrt(sum(x.map(v => (v - m) * (v - m))) / (x.length - 1)); };
const median = x => { const s = sorted(x), h = s.length >> 1; return s.length % 2 ? s[h] : (s[h - 1] + s[h]) / 2; };
function size(x) {
  const n = x.length;
  if (!n) return null;
  const m = mean(x), sd = n > 1 ? sdOf(x) : null, h = n > 1 ? tValue(n - 1) * sd / Math.sqrt(n) : null;
  return { n, mean: m, sd, ci: n > 1 ? [m - h, m + h] : null, min: Math.min(...x), max: Math.max(...x), median: median(x) };
}
function wilson(k, n) {
  if (!n) return null;
  const z = 1.959964, p = k / n, d = 1 + z * z / n, c = (p + z * z / (2 * n)) / d, h = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d;
  return [Math.max(0, c - h), Math.min(1, c + h)];
}
function exactInterval(k, n) {
  if (!n) return null;
  return [k === 0 ? 0 : solve(x => betaCdf(x, k, n - k + 1) - 0.025, 0, 1), k === n ? 1 : solve(x => betaCdf(x, k + 1, n - k) - 0.975, 0, 1)];
}
const count = (k, n) => ({ k, n, wilson: wilson(k, n), exact: exactInterval(k, n) });
const comb = (n, k) => { let c = 1; for (let i = 1; i <= k; i++) c = Math.round(c * (n - k + i) / i); return k < 0 || k > n ? 0 : c; };
function fisher(a, b, c, d) {
  const n = a + b + c + d, r = a + b, k = a + c, p = x => comb(r, x) * comb(n - r, k - x) / comb(n, k), p0 = p(a);
  let s = 0;
  for (let x = Math.max(0, k - (n - r)); x <= Math.min(r, k); x++) if (p(x) <= p0 * (1 + 1e-9)) s += p(x);
  return Math.min(1, s);
}
function erfc(x) {
  if (x < 2) { let t = x, s = x; for (let i = 1; i < 200; i++) { t *= -x * x / i; s += t / (2 * i + 1); } return 1 - 2 / Math.sqrt(Math.PI) * s; }
  let f = 0; for (let i = 120; i > 0; i--) f = i / 2 / (x + f);
  return Math.exp(-x * x) / Math.sqrt(Math.PI) / (x + f);
}
function welch(a, b) {
  const va = Math.pow(sdOf(a), 2) / a.length, vb = Math.pow(sdOf(b), 2) / b.length, d = mean(a) - mean(b), s = Math.sqrt(va + vb);
  if (s === 0) return null;
  const v = (va + vb) * (va + vb) / (va * va / (a.length - 1) + vb * vb / (b.length - 1)), h = tValue(v) * s;
  return { diff: d, ci: [d - h, d + h], dof: v };
}
/* Mann-Whitney, two sided, equal values share the middle of their places. Exact up to 50 values together */
function rankTest(a, b) {
  const n = a.length, m = b.length, N = n + m, every = sorted(a.concat(b)), place = new Map();
  if (!n || !m) return null;
  let ties = 0;
  for (let i = 0; i < N;) {
    let j = i; while (j < N && every[j] === every[i]) j++;
    place.set(every[i], i + 1 + j); ties += Math.pow(j - i, 3) - (j - i); i = j;
  }
  const w = sum(a.map(v => place.get(v))), more = (w / 2 - n * (n + 1) / 2) / (n * m);
  if (N <= 50) {
    const k = Math.min(n, m), ways = Array.from({ length: k + 1 }, () => new Map());
    ways[0].set(0, 1);
    for (const v of every) for (let c = k - 1; c >= 0; c--) for (const [t, q] of ways[c]) { const u = t + place.get(v); ways[c + 1].set(u, (ways[c + 1].get(u) || 0) + q); }
    const mid = k * (N + 1), far = Math.abs(w - n * (N + 1)), all = comb(N, k);
    let most = 0; for (const t of ways[k].keys()) most = Math.max(most, Math.abs(t - mid));
    const tail = d => { let s = 0; for (const [t, q] of ways[k]) if (Math.abs(t - mid) >= d) s += q; return s / all; };
    return { more, p: tail(far), best_p: tail(most), exact: true, n, m };
  }
  const sd = Math.sqrt(n * m / 12 * (N + 1 - ties / (N * (N - 1)))), two = d => sd ? erfc(Math.max(0, d - 0.5) / sd / Math.SQRT2) : 1;
  return { more, p: two(Math.abs(more - 0.5) * n * m), best_p: two(n * m / 2), exact: false, n, m };
}
function line(x, y) {
  const n = x.length;
  if (n < 2 || Math.max(...x) === Math.min(...x)) return null;
  const mx = mean(x), my = mean(y), sxx = sum(x.map(v => (v - mx) * (v - mx))), b = sum(x.map((v, i) => (v - mx) * (y[i] - my))) / sxx, a = my - b * mx;
  const r = y.map((v, i) => v - a - b * x[i]), s = n > 2 ? Math.sqrt(sum(r.map(v => v * v)) / (n - 2)) : null;
  return { a, b, n, s, se_b: s === null ? null : s / Math.sqrt(sxx), worst: Math.max(...r.map(Math.abs)) };
}

/* ---- reading: the same cells are good or bad as in analyse.py */
function num(s) {
  s = String(s === undefined || s === null ? "" : s).trim().replace("\u2212", "-").replace(",", ".");
  if (s === "") return null;
  return /^[+-]?(\d+(\.\d*)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN;
}
function cleanRow(t, raw) {
  const q = {}, bad = [], g = k => String(raw[k] === undefined || raw[k] === null ? "" : raw[k]).trim(), parts = t.parts.map(p => p[0]);
  if (parts.length) { q.part = g("part").toLowerCase(); if (parts.indexOf(q.part) < 0) bad.push("part"); }
  t.columns.forEach(c => {
    const k = c.name, v = g(k);
    if (c.parts && c.parts.indexOf(q.part) < 0) return;
    if (!v && c.scope === "try" && g("left_out").toLowerCase() === "yes") return;                    /* spoiled before there was a number: it stays in the list */
    if (!v) {
      const u = c.required_unless, need = c.required || (u && g("left_out").toLowerCase() !== "yes" && u.slice(1).indexOf(g(u[0]).toLowerCase()) < 0);
      if (need && c.type !== "hidden" && !("may_miss" in c) && k !== "nr" && k !== "date") bad.push(c.label + ": empty");
    } else if (c.type === "number" || c.type === "whole") {
      const x = num(v);
      if (isNaN(x)) bad.push(c.label + ": not a number");
      else if (c.gap && x > 0 && x < c.gap) bad.push(c.label + ": " + v + " is not possible");
      else if (("min" in c && x < c.min) || ("max" in c && x > c.max)) bad.push(c.label + ": " + v + " is not possible");
      else q[k] = x;
    } else if (c.type === "pick") {
      const l = v.toLowerCase(), hit = c.choices.filter(h => { const b = h[1].toLowerCase(); return l === h[0].toLowerCase() || l === b || l === b.split(":")[0] || l === b.split(",")[0]; })[0];
      if (hit) q[k] = hit[0]; else bad.push(c.label + ": " + v);
    } else q[k] = v;
  });
  if (t.id === "T2" && "peak5_kg" in q && "peak_kg" in q) {
    if (q.peak5_kg > q.peak_kg) bad.push("number 1 is higher than number 2");
    else if (q.peak5_kg < q.peak_kg && ("slide_mm" in q ? q.slide_mm : 1e9) <= P.FIRST_MM) bad.push("it never moved 5 cm, so both numbers have to be the same");
  }
  q.left_out = q.left_out || "no";
  q.raw = raw;
  return bad.length ? { bad } : { q };
}
function clean(rows) {
  const out = {}, bad = []; let madeUp = false;
  SCHEMA.tests.forEach(t => {
    const seen = {}; out[t.id] = [];
    (rows[t.id] || []).forEach(r => {
      if (r.row_id) { if (seen[r.row_id]) return; seen[r.row_id] = 1; }
      if (Object.keys(r).some(k => /MADE UP/i.test(r[k]))) madeUp = true;
      const c = cleanRow(t, r);
      if (c.bad) bad.push({ id: t.id, row: r, why: c.bad }); else out[t.id].push(c.q);
    });
  });
  return { rows: out, bad, madeUp };
}
const use = (rows, want) => rows.filter(r => r.left_out !== "yes" && Object.keys(want || {}).every(k => r[k] === want[k]));
function groups(rows, ...keys) {
  const g = new Map();
  rows.forEach(r => { const k = keys.map(n => r[n]), id = JSON.stringify(k); if (!g.has(id)) g.set(id, [k, []]); g.get(id)[1].push(r); });
  const one = (a, b) => { const na = typeof a === "number", nb = typeof b === "number"; return na && nb ? a - b : na ? -1 : nb ? 1 : a < b ? -1 : a > b ? 1 : 0; };
  return [...g.values()].sort((a, b) => { for (let i = 0; i < keys.length; i++) { const d = one(a[0][i], b[0][i]); if (d) return d; } return 0; });
}
function fits(s, low, high) {
  const [lo, hi] = s.ci || [s.mean, s.mean];
  if (hi < low || lo > high) return "outside the predicted range";
  if (low <= lo && hi <= high) return "inside the predicted range";
  return (low <= s.mean && s.mean <= high ? "inside" : "outside") + ", but the interval crosses its edge: more tries";
}
function shareFits(c, want) {
  const [lo, hi] = c.wilson;
  if (hi < want[0] || lo > want[1]) return "outside";
  return want[0] <= c.k / c.n && c.k / c.n <= want[1] ? "fits" : "not clear, more tries";
}
const daysOf = rows => [...new Set(rows.map(r => r.date || "").filter(Boolean))].sort();
const dates = rows => { const d = daysOf(rows); return !d.length ? "" : d.length === 1 ? d[0] : d[0] + " to " + d[d.length - 1]; };

/* ---- the tests */
const fallFps = q => q.frames / (Math.sqrt(2 * q.start_cm / 100 / G) - Math.sqrt(2 * (q.start_cm - q.mark_cm) / 100 / G));
function doT0(rows) {
  const out = {}, r = use(rows);
  groups(r.filter(q => q.part === "scale"), "which_scale").forEach(([[which], g]) => {
    const t = g.map(q => q.true_kg), s = g.map(q => q.shown_kg), f = g.length >= 4 ? line(t, s) : null;
    out[which] = { n: g.length, worst_kg: Math.max(...s.map((v, i) => Math.abs(v - t[i]))), fit: f, used: !!(which === "luggage" && f && 0.8 < f.b && f.b < 1.2) };
  });
  groups(r.filter(q => q.part === "phone"), "fps").forEach(([[fps], g]) => {
    const z = size(g.filter(q => q.start_cm > q.mark_cm).map(fallFps));
    if (z && z.ci) { z.use = Math.abs(z.mean / fps - 1) > 0.02 && !(z.ci[0] <= fps && fps <= z.ci[1]) ? z.mean : fps; (out.phone = out.phone || {})[fps] = z; }
  });
  groups(r.filter(q => q.part === "mass"), "item").forEach(([[item], g]) => { (out.mass = out.mass || {})[item] = Object.assign(size(g.map(q => q.mass_g)), { date: dates(g) }); });
  return out;
}
const rightKg = (t0, kg) => { const f = t0.luggage; return f && f.used ? Math.max(0, (kg - f.fit.a) / f.fit.b) : kg; };
function doT1(rows) {
  const out = { hand: [], dart: [] }, near = p => [20, 150, 300].reduce((a, b) => Math.abs(Math.log(Math.max(p, 1) / b)) < Math.abs(Math.log(Math.max(p, 1) / a)) ? b : a);
  const has = (g, k) => g.filter(q => k in q).map(q => q[k]);
  groups(use(rows, { part: "hand" }), "soil_no", "soil_kind", "lean_deg", "push_g").forEach(([[no, kind, lean, push], g]) => {
    out.hand.push({ soil_no: no, soil: kind, lean, push, went: count(g.filter(q => q.went_in === "yes").length, g.length), s: size(has(g.filter(q => q.went_in === "yes"), "seconds")), depth: size(has(g, "depth_mm")),
      want: 35 <= lean && lean <= 55 ? P.BITE[kind + "|" + near(push)] || null : null });
  });
  const dart = use(rows, { part: "dart" });
  dart.forEach(q => { q.how = q.pull_g < 50 ? "slack" : q.pull_g >= 150 && q.pull_g <= 350 ? "gentle" : "other pull"; });
  groups(dart, "soil_kind", "how").forEach(([[kind, how], g]) => {
    const ok = g.filter(q => q.went_in === "yes");
    out.dart.push({ soil: kind, how, went: count(ok.length, g.length), s: size(has(ok, "seconds")), depth: size(has(ok, "depth_mm")), date: dates(g), want: P.BITE[kind + "|" + how] || null });
  });
  new Set(out.dart.map(d => d.soil)).forEach(kind => {
    const [a, b] = ["slack", "gentle"].map(h => (out.dart.filter(d => d.soil === kind && d.how === h)[0] || {}).went);
    if (a && b) (out.slack_or_gentle = out.slack_or_gentle || {})[kind] = fisher(a.k, a.n - a.k, b.k, b.n - b.k);
  });
  return out;
}
const stickFactor = (kind, w, d) => Math.pow(20 / w, 0.6) * Math.pow(100 / d, kind === "sand_dry" ? 2.25 : 1.5);
function doT9(rows, t0) {
  return groups(use(rows), "soil_no", "soil_kind").map(([[no, kind], g]) => {
    const raw = g.map(q => rightKg(t0, q.peak_kg) * G), fac = g.map(q => stickFactor(kind, q.stick_mm, q.deep_mm)), x = raw.map((n, i) => n * fac[i]), held = g.map(q => q.stopped_by === "limit"), some = held.some(Boolean);
    const o = { soil_no: no, soil: kind, x, held, size: size(x), raw: size(raw), usable: g.every(q => 15 <= q.stick_mm && q.stick_mm <= 32 && 70 <= q.deep_mm && q.deep_mm <= 130), date: dates(g), g, fac, raw_n: raw };
    const want = P.MODEL.stick_n[kind], ratio = P.MODEL.dart_per_stick[kind];
    if (want && o.usable) {
      o.want = want;
      o.verdict = some ? "some pulls held to the limit" + (o.size.mean >= want[1] ? ", so at least inside" : "") : fits(o.size, want[1], want[2]);
      const [lo, hi] = P.STICK_WRONG[kind] || [null, null];
      o.soil_wrong = !!((lo && !some && o.size.mean < lo) || (hi && o.size.mean > hi));
    }
    if (ratio && o.usable && !some) o.dart = ratio.map(k => o.size.mean * k);
    return o;
  });
}
const NO_PULL = ["not_in", "arms_short"];
function twoNumbers(q, t0) {
  if (NO_PULL.indexOf(q.stopped_by) >= 0 || !("peak_kg" in q)) return;
  q.n2 = rightKg(t0, q.peak_kg) * G; q.open2 = q.stopped_by === "limit" || q.stopped_by === "broke";
  const short = "slide_mm" in q ? q.slide_mm <= P.FIRST_MM : null;
  if ("peak5_kg" in q) { q.n1 = rightKg(t0, q.peak5_kg) * G; q.open1 = q.open2 && (short !== null ? short : q.peak5_kg >= q.peak_kg); }
  else if (short) { q.n1 = q.n2; q.open1 = q.open2; }
}
function pulls(g, k) {
  const x = g.map(q => q["n" + k]), held = g.map(q => q["open" + k]), o = { x, held };
  if (x.length) { o.size = size(x); o.at_limit = count(g.filter((q, i) => q.stopped_by === "limit" && held[i]).length, g.length); }
  return o;
}
function against(d, p, k) {
  let a = d.places[k], b = p.places[k];
  const c = { number: k, n: [a.length, b.length], not_known: [a, b].map(g => g.filter(v => v[0] === undefined).length) };
  if (c.not_known[0] || c.not_known[1] || Math.min(...c.n) < 3) return c;
  const stops = a.concat(b).filter(v => v[1]).map(v => v[0]), top = stops.length ? Math.min(...stops) : null, cut = g => g.map(v => top !== null && v[0] >= top ? top : v[0]);
  a = cut(a); b = cut(b);
  const mid = g => { const s = sorted(g); return [s[(s.length - 1) >> 1], s[s.length >> 1]]; };
  Object.assign(c, { top, at_top: [a, b].map(g => g.filter(v => v === top).length), zeros: [a, b].map(g => g.filter(v => v === 0).length), middle: [mid(a), mid(b)], test: rankTest(a, b) });
  if (top === null && !(c.zeros[0] + c.zeros[1])) c.more_n = welch(a, b);
  c.winner = c.test.best_p >= P.CLEAR && new Set(a.concat(b)).size > 1 ? "too few" : c.test.p >= P.CLEAR ? "none" : c.test.more > 0.5 ? "dart" : "other";
  return c;
}
function doT2(rows, t0, stick) {
  const out = [], all = use(rows);
  all.forEach(q => { q.deg = Math.atan2(q.rope_height_cm, q.rope_dist_cm) * 180 / Math.PI; q.rope = q.deg < 13 ? "low rope" : "steep rope"; twoNumbers(q, t0); });
  groups(all, "soil_no", "soil_kind", "anchor", "leg", "rope").forEach(([[no, kind, anchor, leg, rope], g]) => {
    const pulled = g.filter(q => "n2" in q), both = pulled.every(q => "n1" in q), whole = pulls(pulled, 2), is = (...w) => q => w.indexOf(q.stopped_by) >= 0;
    const o = Object.assign({ soil_no: no, soil: kind, anchor, leg, rope, deg: mean(g.map(q => q.deg)), n: g.length, date: dates(g), days: daysOf(g), number: both ? 1 : 2 }, both ? pulls(pulled, 1) : whole, { whole,
      two: both && pulled.some(q => "peak5_kg" in q), one_number: pulled.filter(q => !("peak5_kg" in q)).length, stopped_early: pulled.filter(q => !("peak5_kg" in q) && !q.open2 && (q.slide_mm || 0) < 1150).length,
      places: {}, fail: count(g.filter(is(...NO_PULL, "broke")).length, g.length), short: g.filter(is("arms_short")).length,
      nose: count(pulled.filter(is("nose_up")).length, pulled.filter(is("nose_up", "slid", "moved_120")).length),
      free: anchor === "dart" ? count(g.filter(q => q.came_free === "yes").length, g.filter(q => q.came_free === "yes" || q.came_free === "no").length) : null, g, pulled });
    [1, 2].forEach(k => { o.places[k] = g.map(q => NO_PULL.indexOf(q.stopped_by) >= 0 ? [0, false] : [q["n" + k], q.stopped_by === "limit" && !!q["open" + k]]); });
    const w = anchor === "dart" ? P.MODEL.pull_n[kind] : null, x = o.x, held = o.held;
    if (x.length) o.share_above_min = Math.pow(0.05, 1 / x.length);
    if (w && x.length) {
      const [best, low, high] = w, m = o.size.mean, some = held.some(Boolean), [lo, hi] = P.WRONG[kind] || [null, null];
      const p = o.want = { best, low, high, reach: some ? Math.min(...x.filter((v, i) => held[i])) : null };
      if (!some) { p.verdict = fits(o.size, low, high); p.wrong = !!((lo && m < lo) || (hi && m > hi)); }
      else {
        p.middle = held.filter(Boolean).length < x.length / 2 ? sorted(x)[(x.length - 1) >> 1] : null;
        p.verdict = m > high ? "outside the predicted range, above it" : (p.middle || p.reach) >= low ? "inside the predicted range as far as this dart may be pulled" : "outside the predicted range, below it";
        p.wrong = !!((hi && m > hi) || (lo && p.middle && p.middle < lo));
      }
      const st = stick.filter(q => q.soil_no === no && q.soil === kind && q.dart)[0];
      if (st && leg === "on" && rope === "low rope") p.from_stick = st.dart;
    }
    out.push(o);
  });
  const compare = [], mass = k => t0.mass && t0.mass[k] ? t0.mass[k].mean : null;
  out.forEach(d => out.forEach(p => {
    if (d.anchor === "dart" && p.anchor !== "dart" && ["soil_no", "soil", "rope"].every(k => d[k] === p[k]) && d.leg === "on")
      compare.push({ soil_no: d.soil_no, soil: d.soil, rope: d.rope, other: p.anchor, same_days: d.days.join() === p.days.join(), mass: [mass("dart"), mass(p.anchor)], stopped_early: p.stopped_early, numbers: [1, 2].map(k => against(d, p, k)), d, p });
  }));
  const winch = out.filter(d => d.anchor === "dart" && d.leg === "on" && d.rope === "low rope" && d.x.length).map(d => ({ soil_no: d.soil_no, soil: d.soil, n: Math.min(40, 0.8 * Math.min(...d.x)), pulls: d.x.length }));
  return { groups: out, compare, winch };
}
function doT3(rows) {
  const has = (g, k) => g.filter(q => k in q).map(q => q[k]), up = g => count(g.filter(q => q.upright === "yes").length, g.length);
  return groups(use(rows), "how").map(([[how], g]) => {
    const ok = g.filter(q => q.upright === "yes"), dr = ok.filter(q => q.anchored === "yes" || q.anchored === "no"), pos = {}, soils = {};
    groups(g, "start").forEach(([[k], h]) => { pos[k] = up(h); });
    groups(g, "soil_kind").forEach(([[k], h]) => { soils[k] = Object.assign(up(h), { date: dates(h) }); });
    return { how, upright: up(g), s: size(has(ok, "upright_s")), moves: size(has(ok, "moves")), anchored: count(dr.filter(q => q.anchored === "yes").length, dr.length), date: dates(g), pos, soils };
  });
}
const rad = d => d * Math.PI / 180;
function freeFlight(v, deg, h) { const a = rad(deg), s = v * Math.sin(a); return P.MODEL.release_x_m + v * Math.cos(a) * (s + Math.sqrt(s * s + 2 * G * h)) / G; }
function handSpeed(k, f0, n) {
  const m = P.MODEL, s = m.stroke_mm, hi = n * (f0 + k * (m.pre_mm + s)), lo = n * (f0 + k * m.pre_mm), mass = m.sled_kg + m.dart_kg, a = rad(34);
  const lost = (mass * G * (Math.sin(a) + m.mu * Math.cos(a)) + m.mu * (hi + lo) * m.couple_m[n] / 0.23 + m.line_n) * s / 1000, e = 0.5 * (hi + lo) * s / 1000;
  return Math.sqrt(2 * Math.max(0, e - lost) / (mass + m.drum_kg + n * m.spring_kg / 3));
}
const MARKS = [0, 10, 20, 30, 40, 50];
function shotSpeed(q, fps) {                                           /* null: the pictures are not in rising order */
  const p = MARKS.filter(c => "f" + c in q), f = p.map(c => q["f" + c]);
  if (f.some((v, i) => i && v <= f[i - 1])) return null;
  const l = line(f, p.map(c => c / 100));
  return l ? l.b * fps / Math.cos(rad(q.rail_deg)) : null;
}
function doT5(rows, t0) {
  const all = use(rows), bad = [];
  all.forEach(q => { const z = (t0.phone || {})[q.fps], v = shotSpeed(q, z ? z.use : q.fps); if (v === null) { q.bad = true; bad.push(q); } else q.v = v; });
  const kg = (t0.mass && t0.mass.dummy ? t0.mass.dummy.mean : 1000 * P.MODEL.dart_kg) / 1000;
  return { groups: groups(all.filter(q => "v" in q), "springs", "line", "body").map(([[sp, rope, body], g]) => {
    const x = g.map(q => q.v), s = size(x);
    return { springs: +sp, rope, body, size: s, date: dates(g), x, energy_j: 0.5 * kg * s.mean * s.mean, model: P.MODEL.speed[sp], g };
  }), bad };
}
function doT4(rows, t5) {
  return groups(use(rows), "springs", "line", "body").map(([[sp, rope, body], g]) => {
    const x = g.map(q => q.distance_cm / 100 + P.MODEL.deck_edge_m), y = g.map(q => q.side_cm / 100), mx = mean(x), my = mean(y), r = x.map((v, i) => Math.hypot(v - mx, y[i] - my)), seen = g.filter(q => q.nose_first === "yes" || q.nose_first === "no");
    const o = { springs: +sp, rope, body, size: size(x), side: size(y), half_in_m: median(r), all_in_m: Math.max(...r), date: dates(g), nose: count(seen.filter(q => q.nose_first === "yes").length, seen.length),
      damage: count(g.filter(q => q.damage === "yes").length, g.length), x, model: P.MODEL[rope === "yes" ? "range_rope" : "range_free"][sp], g };
    const deg = mean(g.map(q => q.rail_deg)), h = mean(g.map(q => q.start_height_cm)) / 100, v = t5.groups.filter(f => f.springs === o.springs && f.rope === rope && f.body === body)[0];
    o.free_model_m = freeFlight(P.MODEL.speed[sp], deg, h);
    if (v) { o.free_own_m = freeFlight(v.size.mean, deg, h); o.lost = 1 - o.size.mean / o.free_own_m; }
    return o;
  });
}
const packMm = m => Math.sqrt(P.R_CORE * P.R_CORE + m * 1000 * P.LINE_MM2 / (Math.PI * 10));
function doT6(rows, t0) {
  const out = {}, lift = use(rows, { part: "lift" }), sp = use(rows, { part: "speed" }), pu = use(rows, { part: "pull" }).filter(q => q.amps > q.free_a);
  if (lift.length) out.lift = groups(lift, "load_kg").map(([[kg], g]) => ({ kg, ok: count(g.filter(q => q.lifted === "yes").length, g.length) }));
  if (sp.length) { const kg = sp.map(q => q.load_kg ? rightKg(t0, q.load_kg) : 0), v = sp.map(q => q.distance_cm / q.seconds); out.speed = { kg, cm_s: v, size: size(v), fit: line(kg, v), date: dates(sp), g: sp }; }
  if (pu.length >= 5) {
    const x = pu.map(q => (q.amps - q.free_a) * P.R_FULL / packMm(q.rope_on_drum_m)), y = pu.map(q => rightKg(t0, q.scale_kg) * G), xx = sum(x.map(v => v * v)), off = P.MODEL.winch_off_n;
    const k = sum(x.map((v, i) => v * (y[i] - off))) / xx, res = y.map((v, i) => v - k * x[i] - off), se = Math.sqrt(sum(res.map(v => v * v)) / (x.length - 1) / xx), t = tValue(x.length - 1);
    out.pull = { x, y, k, ci: [k - t * se, k + t * se], sd: sdOf(res), worst: Math.max(...res.map(Math.abs)), free: line(x, y), date: dates(pu), n: x.length, screen: size(pu.filter(q => "shown_n" in q).map(q => q.shown_n - rightKg(t0, q.scale_kg) * G)), g: pu };
  }
  return out;
}
function texture(sand, silt, clay) {                                   /* the USDA triangle */
  if (silt + 1.5 * clay < 15) return "sand";
  if (silt + 2 * clay < 30) return "loamy sand";
  if ((clay >= 7 && clay < 20 && sand > 52) || (clay < 7 && silt < 50)) return "sandy loam";
  if (clay >= 7 && clay < 27 && silt >= 28 && silt < 50 && sand <= 52) return "loam";
  if ((silt >= 50 && clay >= 12 && clay < 27) || (silt >= 50 && silt < 80 && clay < 12)) return "silt loam";
  if (silt >= 80 && clay < 12) return "silt";
  if (clay >= 20 && clay < 35 && silt < 28 && sand > 45) return "sandy clay loam";
  if (clay >= 27 && clay < 40 && sand > 20 && sand <= 45) return "clay loam";
  if (clay >= 27 && clay < 40 && sand <= 20) return "silty clay loam";
  if (clay >= 35 && sand > 45) return "sandy clay";
  return clay >= 40 && silt >= 40 ? "silty clay" : "clay";
}
function doT7(rows) {
  return use(rows).sort((a, b) => a.soil_no - b.soil_no || ((a.date || "") < (b.date || "") ? -1 : (a.date || "") > (b.date || "") ? 1 : 0) || (a.nr || 0) - (b.nr || 0)).map(q => {
    const o = { soil_no: q.soil_no, soil: q.soil_kind, date: q.date || "", place: q.place || "", weather: q.weather || "", thumb: q.thumb || null, ribbon_mm: "ribbon_mm" in q ? q.ribbon_mm : null, q }, has = (...k) => k.every(n => n in q);
    if (has("tin_g", "wet_g", "dry_g") && q.tin_g < q.dry_g && q.dry_g <= q.wet_g) Object.assign(o, { wet_g: q.wet_g - q.tin_g, dry_g: q.dry_g - q.tin_g, water: (q.wet_g - q.dry_g) / (q.dry_g - q.tin_g) * 100 });
    if (has("tin_g", "wet_g", "tin_ml") && q.wet_g > q.tin_g) { Object.assign(o, { ml: q.tin_ml, wet_g: q.wet_g - q.tin_g, density: (q.wet_g - q.tin_g) / q.tin_ml }); if ("dry_g" in o) o.dry_density = o.dry_g / q.tin_ml; }
    if (has("jar_sand_mm", "jar_silt_mm", "jar_total_mm")) {
      const a = q.jar_sand_mm, b = q.jar_silt_mm, c = q.jar_total_mm;
      if (0 <= a && a <= b && b <= c && c > 0) { o.sand = 100 * a / c; o.silt = 100 * (b - a) / c; o.clay = 100 * (c - b) / c; o.texture = texture(o.sand, o.silt, o.clay); }
    }
    const d = [1, 2, 3, 4, 5].map(i => q["rod" + i + "_mm"]).filter(Boolean);
    if (d.length) {
      o.rod = size(d);
      if (has("rod_mm", "rod_g", "drop_cm")) { const area = Math.PI * Math.pow(q.rod_mm / 2000, 2); o.rod_kpa = size(d.map(x => q.rod_g / 1000 * G * (q.drop_cm / 100 + x / 1000) / (x / 1000) / area / 1000)); }
    }
    return o;
  });
}
function energy(k, f0) { const a = P.MODEL.pre_mm, b = a + P.MODEL.stroke_mm; return (f0 * (b - a) + 0.5 * k * (b * b - a * a)) / 1000; }
function doT8(rows) {
  const per = [], m = P.MODEL;
  groups(use(rows), "spring").forEach(([[sp], g]) => {
    const runs = []; let px = [], py = [];
    g.slice().sort((a, b) => (a.nr || 0) - (b.nr || 0)).forEach(q => {
      const p = [1, 2, 3, 4, 5, 6].filter(i => "mm" + i in q && "kg" + i in q).map(i => [q["mm" + i] - q.free_mm, q["kg" + i] * G]).filter(v => v[0] > 0.5);
      if (p.length >= 2) { const f = line(p.map(v => v[0]), p.map(v => v[1])); if (!f) return; runs.push({ k: f.b, f0: f.a, e: energy(f.b, f.a) }); px = px.concat(p.map(v => v[0])); py = py.concat(p.map(v => v[1])); }
    });
    if (!runs.length) return;
    const f = line(px, py), free = g.map(q => q.free_mm);
    per.push({ spring: sp, runs, k: f.b, f0: f.a, worst_n: f.worst, e: energy(f.b, f.a), full_n: f.a + f.b * (m.pre_mm + m.stroke_mm), grown_mm: Math.max(...free) - Math.min(...free), x: px, y: py, date: dates(g) });
  });
  if (!per.length) return {};
  const two = per.length > 1 ? per.slice(0, 2) : [per[0], per[0]], pairs = two[0].runs.slice(0, two[1].runs.length).map((a, i) => a.e + two[1].runs[i].e), k = mean(per.map(p => p.k)), f0 = mean(per.map(p => p.f0));
  return { springs: per, two: size(pairs), k, f0, speeds: { 1: handSpeed(k, f0, 1), 2: handSpeed(k, f0, 2), 3: handSpeed(k, f0, 3) }, one_only: per.length === 1, model_two: 2 * energy(m.k_n_mm, m.f0_n), date: dates(use(rows)) };
}
/* ---- the small tests. The limits and predictions stand in SMALL of analyse.py */
const firstGuess = g => { const q = g.filter(z => "guess" in z)[0]; return q ? q.guess : null; };
function doS1(rows) {
  const S = P.SMALL;
  return groups(use(rows), "material").map(([[mat], g]) => {
    const f = S.grains[mat], o = { material: mat, date: dates(g), shapes: [] };
    o.shapes = groups(g, "shape", "extra").map(([[shape, extra], h]) => {
      const z = size(h.map(q => q.cup_g)), slid = h.filter(q => q.how === "slid").length, want = extra === "none" ? S.cup[shape].map(w => f * w) : null;
      const verdict = z.n < S.few ? "few" : !(shape in S.slide) ? "held" : 2 * slid > z.n || z.median < f * S.slide[shape] ? "slides" : z.median < f * S.dig[shape] ? "weak" : "digs";
      return { shape, extra, size: z, slid, verdict, want, fits: want ? fits(z, want[1], want[2]) : "", guess: firstGuess(h) };
    });
    const by = n => o.shapes.filter(a => a.extra === "none" && a.verdict !== "few" && a.shape === n)[0], a = by("scoop"), b = by("plough"), c = by("small");
    o.big_kg = a && a.verdict === "digs" && mat !== "rice" ? a.size.median / f / S.g_per_kg : null;
    o.plough_over = a && b && a.size.median ? b.size.median / a.size.median : null;
    o.cubed = a && c && c.size.median && a.verdict !== "slides" && c.verdict !== "slides" ? a.size.median / c.size.median : null;
    return o;
  });
}
const deepest = q => Math.max(...["mm10", "mm20", "mm40"].map(k => num(q[k]) || 0));
/* yes: past 2 cm and still going. no: under 1 cm after 40 turns. between: everything else */
const biteOf = q => deepest(q) > P.SMALL.bite_yes_mm && q.going === "yes" ? "yes" : num(q.mm40) !== null && deepest(q) < P.SMALL.bite_no_mm ? "no" : "between";
/* the drill again (thin folder pages 5 and 6): which lines the door of the first tries asks for, and one sentence about what they said. [ground, push, lean, turned, how many] */
const MOIST = ["moist", "soaked", "watered"];
const LOWEST = [["ordinary", 150, 45], ["ordinary", 150, 20], ["bed", 150, 45], ["bed", 150, 20], ["ordinary", 300, 45], ["bed", 300, 45], ["ordinary", 1000, 45], ["bed", 1000, 45]];
function secondVisit(door, L) {
  const S = P.SMALL, ten = S.again_n, five = Math.floor(S.again_n / 2), half = S.again_share, got = (g, p, l, w) => L["repeat " + [g, p, l].join("|") + (w || "")];
  if (door === "yes") {
    const need = [["ordinary", 150, 45, "right", ten], ["ordinary", 50, 20, "right", ten]], q = got("ordinary", 50, 20), r = got("ordinary", 90, 20);
    if (q && q.n >= ten && q.yes / q.n < half) need.push(["ordinary", 90, 20, "right", ten]);
    return [need, r ? "Flat with 90 g it went in " + r.yes + " of " + r.n + " times" + (r.n < ten ? "." : r.yes / r.n >= half ? ": a springy rope could be enough at the start." : ": a springy rope would not be enough either.") : ""];
  }
  if (door === "hand") {
    const need = [["ordinary", 150, 45, "right", five], ["ordinary", 150, 45, "wrong", five]], q = got("ordinary", 150, 45), r = got("ordinary", 150, 45, "|wrong"); if (!q || !r || Math.min(q.n, r.n) < five) return [need, ""];
    const a = q.deep.median, b = r.deep.median; return [need, "Right way " + even(a) + " mm, wrong way " + even(b) + " mm, the middle of five: " + (a - b >= S.wrong_mm ? "this time the thread does it." : "again your hand does it, not the thread.") + " It stays door HALF."];
  }
  if (door === "no") {
    const need = [["ordinary", 1000, 45, "right", five], ["bed", 1000, 45, "right", five]], q = [got("ordinary", 1000, 45), got("bed", 1000, 45)].filter(Boolean), n = q.reduce((a, x) => a + x.n, 0), up = q.reduce((a, x) => a + x.n - x.no, 0);
    return [need, !q.length ? "" : "The other drill got to 1 cm in " + up + " of " + n + " tries." + (up ? " So it is door HALF." : q.length === 2 && Math.min(...q.map(x => x.n)) >= five ? " It stays door NO." : "")];
  }
  if (door === "half") {                                                /* the lowest push that said yes, in the ground where it said yes. No yes at all: 1 kg in the bed */
    const [g, p, l] = LOWEST.filter(k => (L["first " + k.join("|")] || {}).yes)[0] || ["bed", 1000, 45], q = got(g, p, l);
    return [[[g, p, l, "right", ten]], q ? "The lowest push again, " + (g === "ordinary" ? "ordinary ground" : "dug bed") + ", " + (p === 1000 ? "1 kg" : p + " g") + (l === 20 ? ", flat" : "") + ": it went in " + q.yes + " of " + q.n + " times." + (q.n >= ten ? " It stays door HALF." : "") : ""];
  }
  return [[], ""];
}
/* whole numbers like Python: an exact half goes to the even one */
const even = x => { const f = Math.floor(x); return String(x - f === 0.5 ? (f % 2 ? f + 1 : f) : Math.round(x)); };
function doS2(rows) {
  const S = P.SMALL, out = { lines: [], door: "few", road: "", again: "", start: "", thread: "", need: [], more: "" }, L = {}, r = use(rows);
  if (!r.length) return out;
  groups(r.map(q => Object.assign({ turned: "right" }, q)), "part", "ground", "push_g", "lean_deg", "turned").forEach(([[part, ground, push, lean, turned], g]) => {
    const b = g.map(biteOf), key = [ground, push.toFixed(0), lean.toFixed(0)].concat(turned === "wrong" ? ["wrong"] : []).join("|"), l = { part, ground, push, lean, turned, n: g.length, yes: b.filter(x => x === "yes").length, no: b.filter(x => x === "no").length, moist: g.filter(q => MOIST.includes(q.wet)).length, dry: g.filter(q => q.wet === "dry").length, deep: size(g.map(deepest)), pull: g.filter(q => "pull_kg" in q).map(q => q.pull_kg), want: S.bite[key] || null, guess: firstGuess(g) };
    L[part + " " + key] = l; out.lines.push(l);
  });
  const done = k => !!L[k] && L[k].n >= S.few, good = k => done(k) && L[k].yes / L[k].n >= S.bite_share, [a, b, c, d, e, f] = ["ordinary|150|45", "ordinary|150|20", "ordinary|1000|45", "bed|1000|45", "bed|150|45", "bed|150|20"].map(k => "first " + k);
  const yes = good(a) && good(b), missed = [a, b].some(k => done(k) && !good(k)), never = [c, d].every(k => done(k) && L[k].no === L[k].n), some = [c, d].some(k => L[k] && L[k].no < L[k].n);
  out.door = yes && never ? "check" : yes ? "yes" : never ? "no" : missed && some ? "half" : "few";
  /* no door NO from dry ground alone: on one of the two grounds the tries with 1 kg have to be in moist or watered ground. Nobody wrote it down: ask */
  if (out.door === "no" && ![c, d].some(k => L[k].moist >= S.few)) out.door = [c, d].every(k => L[k].dry >= S.few) ? "dry" : "ask";
  const w = "first ordinary|150|45|wrong";                              /* a yes counts only if the thread did it: 1 cm deeper than turned the wrong way */
  if (done(a) && done(w)) out.thread = L[a].deep.median - L[w].deep.median >= S.wrong_mm ? "pulls" : "hand";
  if (out.door === "yes" && out.thread !== "pulls") out.door = out.thread === "hand" ? "hand" : "few";
  if (["half", "hand"].includes(out.door) && ![a, b, c, w].every(done)) out.door = "few";      /* page 5 asks YES, NO, then: a line of ordinary ground still empty: no door yet, do it first */
  const ten = ["ordinary|150|45", "ordinary|50|20", "ordinary|70|20", "ordinary|150|20"].map(k => L["repeat " + k]), full = ten.filter(q => q && q.n >= S.again_n);   /* flat with 50 g is what the dart has at the start, leg out. Flat with 70 or 150 g, the older sheets, can still say no, no longer yes */
  if (full.includes(ten[1])) out.start = ten[1].yes / ten[1].n >= S.again_share ? "possible" : "missing"; else if (full.includes(ten[2]) && ten[2].yes / ten[2].n < S.again_share) out.start = "missing";
  if (full.some(q => q.yes / q.n < S.again_share)) out.again = "fell"; else if (full.includes(ten[0]) && full.includes(ten[1])) out.again = "held";
  [out.need, out.more] = secondVisit(out.door, L);
  if (out.door === "no" && ["repeat ordinary|1000|45", "repeat bed|1000|45"].some(k => L[k] && L[k].no < L[k].n)) out.door = "half";      /* the other drill: one try that gets to 1 cm makes it HALF */
  if (out.door === "yes" && out.again === "fell") out.door = "half";
  if (out.door === "half") out.road = good(e) && good(f) ? "A" : [e, f].some(k => done(k) && !good(k)) ? "B" : "open";
  return out;
}
function doS3(rows, t0) {
  const S = P.SMALL;
  /* a line without a rover was pressed with 1.5 kg (the older page): a 5 kg rover. The long point may only be pulled to 3 kg, so it cannot show the 4 kg of a 5 kg rover */
  return groups(use(rows).map(q => Object.assign({}, q, { rover_kg: q.rover_kg || "5" })), "soil_no", "soil_kind", "rover_kg").map(([[no, kind, rover], g]) => {
    const [push, mark] = S.screw_rover[rover], tips = groups(g, "tip").map(([[tip], h]) => {
      const x = h.map(q => rightKg(t0, q.peak_kg)), k = x.filter(v => v >= mark).length;
      return { tip, x, size: size(x), depth: size(h.map(q => q.depth_cm)), held: count(k, x.length), limit: h.filter(q => q.ended === "limit").length, snapped: h.filter(q => q.ended === "snapped").length, want: kind === "loam_settled" && S.screw[rover + "|" + tip] || null,
        verdict: x.length < S.few ? "few" : S.screw_stop_kg[tip] < mark ? "open" : k / x.length >= (tip === "short" ? S.bite_share : 1) ? "passed" : "failed", guess: firstGuess(h) };
    }), v = t => (tips.filter(a => a.tip === t)[0] || {}).verdict;
    return { soil_no: no, soil: kind, rover, push, mark, date: dates(g), tips, next: v("short") === "passed" ? "slide" : v("long") === "passed" ? "slide_long" : v("short") === "failed" ? v("long") === "failed" || S.screw_stop_kg.long < mark ? "stop" : "long" : "few" };
  });
}
function doS4(rows, t0) {
  const S = P.SMALL;
  return groups(use(rows), "soil_no", "soil_kind").map(([[no, kind], g]) => {
    const kinds = groups(g, "kind").map(([[k], h]) => { const x = h.map(q => rightKg(t0, q.peak_kg)); return { kind: k, x, size: size(x), good: count(h.filter(q => q.cart_cm >= S.winch_out_cm && q.slip_cm < S.winch_slip_cm).length, h.length), want: S.winch[k], guess: firstGuess(h) }; });
    const tied = g.filter(q => q.kind === "tied"), f = (kinds.filter(a => a.kind === "free")[0] || {}).good, hand = !tied.length ? "" : tied[tied.length - 1].cart_cm > S.winch_tied_cm ? "pushes" : "still", s = f && f.k / f.n;
    return { soil_no: no, soil: kind, date: dates(g), kinds, hand, verdict: hand === "pushes" ? "cure" : !f || f.n < S.winch_n ? "few" : s >= S.winch_yes ? "works" : s <= S.winch_no ? "fails" : "open" };
  });
}
/* the first hour with the small screw: every rule stands on the sheet FIRST_HOUR */
function doS5(rows, t0) {
  const S = P.SMALL;
  return groups(use(rows), "soil_no", "soil_kind").map(([[no, kind], g]) => {
    const L = {}, o = { soil_no: no, soil: kind, date: dates(g), lines: [], next: "few", more: "", key: "" };
    groups(g, "hole", "press_kg").forEach(([[hole, press], h]) => {
      h = h.slice().sort((a, b) => (a.nr || 0) - (b.nr || 0)); const k = +press + "|" + hole, x = L[k] = h.map(q => rightKg(t0, q.peak_kg)), w = S.hour_depth_cm[k];
      o.lines.push({ key: k, x, size: size(x), depth: size(h.map(q => q.depth_cm)), limit: h.filter(q => q.ended === "limit").length, want: kind === "loam_settled" && w ? w : null, guess: firstGuess(h) });
    });
    o.hard = g.filter(q => q.turning_g > S.hour_turn_g).length; o.stuck = g.filter(q => q.key === "stuck").length; o.wound = g.filter(q => q.line === "wound").length;
    const F = S.hour_first, three = S.screw_rover["3"][1], two = S.screw_rover["2"][1];
    if (["0.6|no", "0.9|no", "0.9|yes"].every(k => (L[k] || []).length >= F)) {
      const hit = [["0.9|no", three, "go", "cannot"], ["0.6|no", two, "go", "cannot"], ["0.9|yes", three, "hole", "nohole"]].filter(([k, kg]) => L[k].slice(0, F).filter(v => v >= kg).length >= 2)[0];
      if (hit) { const [k, kg, yes, no_] = hit, ten = L[k].slice(F, F + S.hour_more); o.key = o.more = k; o.ten = ten.length ? count(ten.filter(v => v >= kg).length, ten.length) : null; o.next = ten.length < S.hour_more ? "ten" : o.ten.k >= S.hour_pass ? yes : no_; }
      else { const v = L["0.9|no"].slice(0, F); o.next = v.filter(x => x < S.hour_low_kg).length >= 2 ? "drop" : v.filter(x => x >= S.hour_low_kg && x < three).length >= 2 ? "wheel" : "mixed"; }
    }
    return o;
  });
}
function doS6(rows) {
  const S = P.SMALL, g = use(rows).slice().sort((a, b) => (a.nr || 0) - (b.nr || 0)), x = g.map(q => q.nose === "yes"), k = x.slice(0, S.drop_n).filter(Boolean).length, n = x.length;
  return { n, k: x.filter(Boolean).length, first: k, guess: firstGuess(g), date: g.length ? dates(g) : "", verdict: n < S.drop_n ? "few" : k <= S.drop_dead ? "dead" : k >= S.drop_pass ? "passed" : n < 2 * S.drop_n ? "again" : x.slice(0, 2 * S.drop_n).filter(Boolean).length >= S.drop_all ? "passed" : "dead" };
}
function doS7(rows) {
  const S = P.SMALL, spoiled = new Set(rows.filter(q => q.left_out === "yes").map(q => q.material + "|" + q.round));
  return groups(use(rows), "material").map(([[mat], g]) => {
    const by = new Map(); g.forEach(q => { if (!by.has(q.round)) by.set(q.round, {}); by.get(q.round)[q.wheels] = q.cup_g; });
    const full = [...by.keys()].sort((a, b) => a - b).filter(r => Object.keys(by.get(r)).length === 2 && !spoiled.has(mat + "|" + r)), over = full.filter(r => Math.max(...Object.values(by.get(r))) >= S.wheel_stop_g || by.get(r).turning <= 0), r8 = full.filter(r => !over.includes(r)).slice(0, S.wheel_n);
    const side = k => ({ size: r8.length ? size(r8.map(r => by.get(r)[k])) : null, guess: firstGuess(g.filter(q => q.wheels === k)) }), blocked = side("blocked"), turning = side("turning"), ratio = r8.map(r => by.get(r).blocked / by.get(r).turning), q = g.filter(z => "friction_g" in z)[0], f = q ? q.friction_g : S.wheel_thread_g;
    const wins = ratio.filter(x => x > 1).length, m = ratio.length ? size(ratio).median : null;
    return { material: mat, date: dates(g), rounds: full.length, over: over.length, used: r8.length, ratio, wins, blocked, turning, middle: m, share: ratio.length ? turning.size.median / (S.wheel_g * Math.sqrt(f / 50)) : null,
      verdict: r8.length < S.wheel_n ? over.length && full.length >= S.wheel_n ? "over" : "few" : m < S.wheel_low ? "low" : wins >= S.wheel_clear ? m >= S.wheel_two ? "two" : "helps" : m <= S.wheel_more && full.length < 2 * S.wheel_n ? "more" : "open" };
  });
}
/* the ribs: whole pairs, like the wheel test */
function wholeRounds(g, rows, key) {
  const bad = new Set(rows.filter(q => q.left_out === "yes").map(q => q.round)), by = new Map(); g.forEach(q => { if (!by.has(q.round)) by.set(q.round, {}); by.get(q.round)[q.wheels] = q[key]; });
  return [...by.keys()].sort((a, b) => a - b).filter(r => Object.keys(by.get(r)).length === 2 && !bad.has(r)).map(r => by.get(r));
}
function doS8(rows) {
  const S = P.SMALL, g = use(rows), five = wholeRounds(g, rows, "way_cm").slice(0, S.rib_n), n = five.length, wins = five.filter(p => p.ribs > p.smooth).length, side = k => ({ size: n ? size(five.map(p => p[k])) : null, guess: firstGuess(g.filter(q => q.wheels === k)) }), smooth = side("smooth"), ribs = side("ribs");
  return { n, wins, date: g.length ? dates(g) : "", smooth, ribs, verdict: n < S.rib_sign ? "few" : Math.min(smooth.size.median, ribs.size.median) >= S.rib_easy_cm ? "easy" : n < S.rib_n ? "few" : wins === n ? "helps" : 2 * wins <= n ? "wrong" : "open" };
}
/* does the small scoop bite? Line A decides, then B, then C. A line is over at 8 bitten (more tries cannot undo it) or at 3 misses (8 of 10 cannot be reached) */
function biteWords(start, yes, no) {
  const n = yes + no, goal = P.SMALL.bite_pass, ten = P.SMALL.bite_n;
  if (start === "air100" || n >= ten && yes >= goal) return yes + " of " + n + " bitten";
  if (yes >= goal) return yes + " of " + n + " bitten so far, that is enough";
  if (no > ten - goal) return yes + " of " + n + " bitten. " + no + " misses, " + goal + " of " + ten + " cannot be reached";
  return yes + " of " + n + " bitten so far, still open";
}
function doS9(rows) {
  const S = P.SMALL;
  return groups(use(rows), "material").map(([[mat], g]) => {
    const L = {}; groups(g, "start").forEach(([[k], h]) => { h = h.slice().sort((a, b) => (a.nr || 0) - (b.nr || 0)); const ten = h.slice(0, S.bite_n), yes = ten.filter(q => q.bite === "yes").length, no = ten.length - yes; L[k] = { start: k, n: h.length, yes, no, over: yes >= S.bite_pass || no > S.bite_n - S.bite_pass, say: biteWords(k, yes, no), upside: ten.filter(q => q.bite === "upside").length, guess: firstGuess(h) }; });
    let next = "few", row = "air30";
    for (const [k, yes] of [["air30", "strong"], ["hand", "lies"], ["coins", "weak"]]) { row = k; if (!L[k] || !L[k].over) { next = "few"; break; } next = L[k].yes >= S.bite_pass ? yes : "no"; if (next !== "no") break; }
    const e = L.coins30;                                                             /* line E, dropped with the coins: does weight stop the tipping? */
    return { material: mat, date: dates(g), lines: Object.keys(L).sort().map(k => L[k]), next, row, tips: e && e.over ? (e.yes >= S.bite_pass ? "yes" : "no") : "" };
  });
}
function analyseRows(rows) {
  const c = clean(rows), r = c.rows, T0 = doT0(r.T0), T5 = doT5(r.T5, T0), T9 = doT9(r.T9, T0);
  return { R: { T0, T1: doT1(r.T1), T2: doT2(r.T2, T0, T9), T3: doT3(r.T3), T4: doT4(r.T4, T5), T5, T6: doT6(r.T6, T0), T7: doT7(r.T7), T8: doT8(r.T8), T9, S1: doS1(r.S1), S2: doS2(r.S2), S3: doS3(r.S3, T0), S4: doS4(r.S4, T0), S5: doS5(r.S5, T0), S6: doS6(r.S6), S7: doS7(r.S7), S8: doS8(r.S8), S9: doS9(r.S9) }, rows: r, bad: c.bad, madeUp: c.madeUp };
}

/* the answers of a day, one word each, to compare them with and without the spoiled tries. The same names as conclude() in analyse.py */
function conclude(R) {
  const o = {}, side = v => /limit/.test(v) ? "limit" : /^(inside|fits)/.test(v) ? "in" : /^outside/.test(v) ? "out" : v ? "unclear" : "";
  R.S1.forEach(a => a.shapes.forEach(s => { o[["S1", a.material, s.shape, s.extra].join("|")] = s.verdict; }));
  if (R.S2.lines.length) o["S2|door"] = (R.S2.door + " " + R.S2.road).trim();
  R.S3.forEach(a => { o[["S3", a.soil_no, a.soil, a.rover, "next"].join("|")] = a.next; });
  R.S5.forEach(a => { o[["S5", a.soil_no, a.soil, "next"].join("|")] = a.next === "ten" ? "few" : a.next; });
  if (R.S6.n) o["S6|drops"] = R.S6.verdict;
  R.S7.forEach(a => { o[["S7", a.material, "wheels"].join("|")] = a.verdict; });
  if (R.S8.n) o["S8|ribs"] = R.S8.verdict;
  R.S9.forEach(a => { o[["S9", a.material, "bites"].join("|")] = a.next; });
  R.S4.forEach(a => { o[["S4", a.soil_no, a.soil, "works"].join("|")] = a.verdict; });
  R.T9.forEach(a => { o[["T9", a.soil_no, a.soil, "stick"].join("|")] = side(a.verdict || ""); });
  R.T2.groups.forEach(g => { if (g.rope === "low rope" && g.want && g.leg === "on") o[["T2", g.soil_no, g.soil, "dart"].join("|")] = side(g.want.verdict); });
  R.T2.compare.forEach(c => { if (c.rope === "low rope") o[["T2", c.soil_no, c.soil, c.other].join("|")] = c.numbers[1].winner === "too few" ? "few" : c.numbers[1].winner || "few"; });
  R.T1.hand.forEach(a => { if (a.want) o[["T1|hand", a.soil_no, a.soil, a.lean.toFixed(0) + " " + a.push.toFixed(0)].join("|")] = side(shareFits(a.went, a.want)); });
  R.T1.dart.forEach(a => { if (a.want) o[["T1|dart", a.soil, a.how].join("|")] = side(shareFits(a.went, a.want)); });
  return o;
}
/* the same sums once more, as if nobody had marked a try as spoiled. A try without a number can not take part */
const allCounted = rows => { const o = {}; Object.keys(rows).forEach(t => { o[t] = rows[t].map(r => r.left_out === "yes" ? Object.assign({}, r, { left_out: "no" }) : r); }); return o; };

/* ---- a check code: the same numbers always give the same code. analyse.py works it out again from the file */
function crc32(bytes) { let c = -1; for (const b of bytes) { c ^= b; for (let k = 0; k < 8; k++) c = c & 1 ? c >>> 1 ^ 0xEDB88320 : c >>> 1; } return (c ^ -1) >>> 0; }
function checkCode(rows) {
  const l = [];
  Object.keys(rows).forEach(t => rows[t].forEach(r => l.push(t + "|" + Object.keys(r).filter(k => r[k] !== "" && r[k] !== undefined && r[k] !== null).sort().map(k => k + "=" + r[k]).join("|"))));
  const h = crc32(new TextEncoder().encode(l.sort().join("\n"))).toString(16).toUpperCase().padStart(8, "0");
  return h.slice(0, 4) + " " + h.slice(4);
}
