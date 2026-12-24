// GrappStar operator page. Vanilla JS, no dependencies, works offline.
// Talks to the rover only through /api/status, /api/action/<name>, /stream, /snapshot, /artifact.
// Field names follow App.status() in grappstar/app.py and Mission.status() in grappstar/mission.py.
"use strict";

const $ = (id) => document.getElementById(id);
const POLL_MS = 300;
const POLL_MAX_MS = 3000;
const REPEAT_MS = 150;     // hold-to-run repeat period
const JOG_MS = 300;        // each jog command runs this long: releasing stops within JOG_MS (deadman)
const DART_MS = 350;
const ESTOP_HOLD_MS = 1000;
const STOP_WAIT_MS = 2500;   // no answer to a STOP for this long: it is sent again
const STOP_TRIES = 60;
// This page's own number. The page that pressed the last button must stay in sight: when it falls silent the rover stops (App.operator_gone).
const PAGE = Array.from(crypto.getRandomValues(new Uint8Array(9)), (b) => b.toString(36).padStart(2, "0")).join("");
const STATUS = (seen) => "/api/status?page=" + PAGE + "&seen=" + (seen ? 1 : 0);

// Default mission steps (used when status.mission.steps is not provided by the App).
const DEFAULT_STEPS = [   // used only until the first status arrives (status.mission.steps is the truth)
  "PREFLIGHT", "AIM", "COCK", "ARM", "FIRE", "FLIGHT", "LANDING_ZONE", "ANCHOR", "CHECK", "TOW", "RELEASE", "RETRIEVE", "DONE",
];
// [key, label]; "seated" comes from the App (telemetry sw letter S)
const BASE_FIELDS = [["state", "State"], ["launcher", "Launcher"], ["phase", "Shot phase"], ["step", "Cock step"], ["cock_deg", "Cock deg"],
  ["line_m", "Line out m"], ["tension_n", "Tension N"], ["amps", "Current A"],
  ["vbat", "Battery V"], ["seated", "Dart seated"], ["fault", "Fault"]];
const DART_FIELDS = [["phase", "Phase"], ["seq", "Sequence"], ["rail_V", "Battery V"], ["current_mA", "Current mA"],
  ["armed", "Armed"], ["landed", "Landed"], ["arms_on_stops", "Arms all the way down"], ["ground", "In the ground"],
  ["ground_why", "Why not sure or not in"], ["leg_front", "Leg out first"], ["rest_s", "Motors rest s"],
  ["restarted_in_flight", "Restarted in flight"], ["link_stopped", "Stopped, heard nothing, in"], ["event", "Last event"]];
// dart keys: 2/@ drive the righting leg (the old kick channel); no foot (the dart refuses 4/$)
const DART_KEYS = [["1", "pods down"], ["!", "pods up"], ["2", "leg out"], ["@", "leg back"],
  ["3", "drills in"], ["#", "drills out"]];
// Choices that never need the "Are you sure" dialog, even in a danger prompt.
const SAFE_CHOICE = /^(cancel|abort|no|back|stop|wait|hold|safe|retrieve|release and reshoot)/i;
// Which picture helps the operator decide each prompt: media shown inside the card, or a video scrolled into view.
const PROMPT_VIEW = { AIM: "rover", FIRE: "rover", TOW: "rover", FLIGHT: "dart", ANCHOR: "dart", CHECK: "dart",
  RELEASE: "dart" };

// Per-process session token the server writes into index.html; sent on every POST (review r2_H #8).
const TOKEN = (document.querySelector('meta[name="grappstar-token"]') || {}).content || "";

let status = null;
let pendingTap = null;          // {u, v} of a tap not yet confirmed by status.target

// ---------------------------------------------------------------- helpers
function el(tag, attrs, text) {
  const e = document.createElement(tag);
  for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
  if (text !== undefined) e.textContent = text;
  return e;
}
function fmt(v) {
  if (v === null || v === undefined || v === "") return "-";
  if (typeof v === "number") return Number.isInteger(v) ? String(v) : v.toFixed(Math.abs(v) < 10 ? 2 : 1);
  if (typeof v === "boolean") return v ? "yes" : "no";
  if (typeof v === "object") return JSON.stringify(v);
  return String(v);
}
function num(v, d) { return typeof v === "number" && isFinite(v) ? v.toFixed(d) : "-"; }
function words(s) { return String(s || "").replace(/_/g, " "); }
function pick(obj, key) {
  if (!obj || typeof obj !== "object") return undefined;
  if (key in obj) return obj[key];
  for (const sub of ["sw", "telemetry", "tlm", "status", "last", "data"]) {
    if (obj[sub] && typeof obj[sub] === "object" && key in obj[sub]) return obj[sub][key];
  }
  return undefined;
}
function linkOk(x) {
  // Accepts a bool, or an object with connected / ok / up / alive, or a nested link field.
  if (x === null || x === undefined) return null;
  if (typeof x === "boolean") return x;
  if (typeof x !== "object") return !!x;
  if ("link" in x) return linkOk(x.link);
  for (const k of ["connected", "ok", "up", "alive", "online"]) if (k in x) return !!x[k];
  return null;
}
let toastTimer = 0;
function toast(msg, bad) {
  const t = $("toast");
  t.textContent = msg;
  t.classList.toggle("bad", !!bad);
  t.classList.remove("hidden");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.add("hidden"), bad ? 6000 : 2500);
}
$("toast").addEventListener("click", () => $("toast").classList.add("hidden"));

// ---------------------------------------------------------------- actions
async function action(name, args, quiet) {
  const halt = name === "stop" || name === "estop";
  const ac = new AbortController();
  const to = halt ? setTimeout(() => ac.abort(), STOP_WAIT_MS) : 0;     // a dead connection must not swallow a STOP
  try {
    const r = await fetch("/api/action/" + encodeURIComponent(name), {
      method: "POST", headers: { "Content-Type": "application/json", "X-GrappStar-Token": TOKEN, "X-GrappStar-Page": PAGE },
      body: JSON.stringify(args || {}), credentials: "same-origin", signal: ac.signal,
    });
    let j;
    try { j = await r.json(); } catch (e) { j = { ok: false, msg: "HTTP " + r.status }; }
    if (r.status === 401) { location.reload(); return j; }
    if (r.status === 403 && j.reload) {      // server restarted: this page holds an old session token
      if (halt) { try { sessionStorage.setItem("stop", name); } catch (e) { /* ignore */ } }   // sent again after the reload
      toast((j.msg || "page session expired") + ". Reloading...", true);
      setTimeout(() => location.reload(), 1500);
      return j;
    }
    if (!j.ok && !halt) toast(words(name) + ": " + (j.msg || "failed"), true);
    else if (!quiet && j.msg) toast(j.msg, false);
    return j;
  } catch (e) {
    if (!halt) toast(words(name) + ": no link to rover", true);      // (a STOP without an answer has its own red line)
    return { ok: false, msg: "network", net: true };
  } finally {
    clearTimeout(to);
  }
}

// ---------------------------------------------------------------- "Are you sure" (part of the page)
// Not the browser's own box: that one freezes the page, STOP included, and a browser may offer to hide it for good,
// after which the fire button would never work again.
let sureDone = null;
function closeSure(yes) {
  if (!sureDone) return;
  const f = sureDone;
  sureDone = null;
  $("sure").classList.add("hidden");
  f(yes);
}
function sure(text, yes) {
  closeSure(false);
  $("sure-text").textContent = text;
  $("sure-yes").textContent = yes;
  $("sure").classList.remove("hidden");
  $("sure-no").focus({ preventScroll: true });
  return new Promise((resolve) => { sureDone = resolve; });
}
$("sure-yes").addEventListener("click", () => closeSure(true));
$("sure-no").addEventListener("click", () => closeSure(false));

// ---------------------------------------------------------------- STOP / ESTOP
// A STOP counts only when the launcher has confirmed it. Until then it is sent again and the page says so in red.
let stopRun = 0, stopNote = null;       // stopNote: {sending} | {failed}, shown by renderNow()
async function keepSending(name, first) {
  const run = ++stopRun;
  stopHolds();
  closeSure(false);
  stopNote = { failed: false };
  renderNow();
  let p = first;
  for (let i = 0; i < STOP_TRIES; i++) {
    const r = await p;
    if (run !== stopRun) return;                 // pressed again: the newer one goes on
    if (r.ok) {
      stopNote = null;
      if (r.dart === false && status && status.dart && status.dart.phase) toast(r.msg, true);
      renderNow();
      return;
    }
    stopNote = { failed: true };
    renderNow();
    await new Promise((res) => setTimeout(res, 400));
    if (run !== stopRun) return;
    p = action(name, {}, true);
  }
}
(function setupStop() {
  const b = $("btn-stop");
  let timer = 0;
  b.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    keepSending("stop", action("stop", {}));             // stop immediately on touch, not on release
    b.classList.add("armed");
    timer = setTimeout(() => { keepSending("estop", action("estop", {})); }, ESTOP_HOLD_MS);
  });
  const end = () => { clearTimeout(timer); b.classList.remove("armed"); };
  b.addEventListener("pointerup", end);
  b.addEventListener("pointerleave", end);
  b.addEventListener("pointercancel", end);
  b.addEventListener("contextmenu", (e) => e.preventDefault());
  b.addEventListener("click", (e) => e.preventDefault());
  b.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); keepSending("stop", action("stop", {})); } });
  $("btn-estop").addEventListener("click", () => keepSending("estop", action("estop", {})));
  let again = "";
  try { again = sessionStorage.getItem("stop") || ""; sessionStorage.removeItem("stop"); } catch (e) { /* ignore */ }
  if (again) setTimeout(() => keepSending(again, action(again, {})), 0);
})();

// ---------------------------------------------------------------- plain action buttons
document.querySelectorAll("button[data-action]").forEach((b) => {
  b.addEventListener("click", async () => {
    const c = b.getAttribute("data-confirm");
    if (c && !(await sure(c, b.textContent))) return;
    let args = {};
    try { args = JSON.parse(b.getAttribute("data-args") || "{}"); } catch (e) { /* keep {} */ }
    action(b.getAttribute("data-action"), args, b.hasAttribute("data-quiet"));
  });
});

// ---------------------------------------------------------------- settings and manual range
$("btn-target-range").addEventListener("click", async () => {
  const r = parseFloat($("in-tr-range").value), b = parseFloat($("in-tr-bearing").value || "0");
  if (!isFinite(r) || r <= 0) return toast("Enter the target range in m", true);
  if (!isFinite(b) || Math.abs(b) > 180) return toast("Bearing must be -180 to 180 deg", true);
  pendingTap = null;
  await action("target_range", { range_m: r, bearing_deg: b });
});
document.querySelectorAll("input[data-key]").forEach((inp) => {
  inp.addEventListener("input", () => { inp.dataset.dirty = "1"; });
  inp.addEventListener("keydown", (e) => {
    if (e.key === "Enter") document.querySelector('button[data-set="' + inp.dataset.key + '"]').click();
  });
});
$("in-tr-range").addEventListener("keydown", (e) => { if (e.key === "Enter") $("btn-target-range").click(); });
document.querySelectorAll("button[data-set]").forEach((b) => {
  b.addEventListener("click", async () => {
    const key = b.getAttribute("data-set");
    const inp = document.querySelector('input[data-key="' + key + '"]');
    const v = parseFloat(inp.value);
    if (!isFinite(v) || v < 0) return toast("Enter a number for " + words(key), true);
    const lo = parseFloat(inp.min), hi = parseFloat(inp.max);
    if ((isFinite(lo) && v < lo) || (isFinite(hi) && v > hi)) {
      return toast(words(key) + " must be " + inp.min + " to " + inp.max, true);
    }
    const r = await action("set", { key: key, val: v });
    if (r.ok) delete inp.dataset.dirty;
  });
});
$("in-dragin").addEventListener("change", async (e) => {
  const r = await action("set", { key: "drag_in", val: e.target.checked });
  if (!r.ok) e.target.checked = !e.target.checked;
});
$("in-gone").addEventListener("change", async (e) => {
  const v = e.target.value;
  if (v !== "stop" && !(await sure("Nobody can press STOP while the phone is away, and the motor goes on to the end of its step. Is a second phone or the window on the rover's monitor open, with somebody at it?", "Yes, go on"))) { e.target.value = "stop"; return; }
  const r = await action("set", { key: "phone_gone", val: v });
  if (!r.ok) e.target.value = "stop";
});
function renderConfig(cfg) {
  cfg = cfg || {};
  for (const inp of document.querySelectorAll("input[data-key]")) {
    const v = cfg[inp.dataset.key];
    if (typeof v === "number" && !inp.dataset.dirty && document.activeElement !== inp) inp.value = String(v);
  }
  if (typeof cfg.drag_in === "boolean" && document.activeElement !== $("in-dragin")) $("in-dragin").checked = cfg.drag_in;
  if (cfg.phone_gone && document.activeElement !== $("in-gone")) $("in-gone").value = cfg.phone_gone;
  $("in-tow").max = cfg.pull_ceiling_n || 40;
  $("cfg-info").textContent = "Now: the line pulls with " + fmt(cfg.pull_max_n) + " N at most (tow limit " + fmt(cfg.tow_limit_n) + " N), the shot lands about " + num(cfg.expected_m, 1) +
    " m out (" + (cfg.range_m ? "measured" : "computed for " + num(cfg.springs, 0) + " springs, not measured yet") + ").";
  const warn = [];
  if (cfg.tip_pull_n === 0) warn.push("The tipping test is missing: the line pulls with " + fmt(cfg.pull_max_n) + " N at most until it is done.");
  if (cfg.phone_gone === "go_on") warn.push("If this phone goes away the motor goes ON to the end of its step.");
  if (cfg.cam_uncalibrated) warn.push("Rover camera NOT calibrated: ranges from the video are rough guesses.");
  $("cfg-warn").textContent = warn.join(" ");
  $("cfg-warn").classList.toggle("hidden", !warn.length);
}

// ---------------------------------------------------------------- hold-to-run (jog + dart keys)
const holds = new Map();     // id -> {kind, args}
let holdTimer = 0;
function sendHold(h) {
  if (h.kind === "jog") action("jog", h.args, true);
  else action("dart_key", h.args, true);
}
function startHold(id, h) {
  if (holds.has(id)) return;
  holds.set(id, h);
  sendHold(h);
  if (!holdTimer) holdTimer = setInterval(() => { for (const x of holds.values()) sendHold(x); }, REPEAT_MS);
}
function endHold(id) {
  const h = holds.get(id);
  if (!h) return;
  holds.delete(id);
  if (h.kind === "dart" && ![...holds.values()].some((x) => x.kind === "dart")) action("dart_stop", {}, true);
  if (!holds.size) { clearInterval(holdTimer); holdTimer = 0; }
}
function stopHolds() {
  const hadDart = [...holds.values()].some((x) => x.kind === "dart");
  holds.clear();
  clearInterval(holdTimer); holdTimer = 0;
  document.querySelectorAll("button.hold.active").forEach((b) => b.classList.remove("active"));
  if (hadDart) action("dart_stop", {}, true);
}
function bindHold(b, id, h) {
  b.tabIndex = -1;
  b.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    try { b.setPointerCapture(e.pointerId); } catch (err) { /* ignore */ }
    b.classList.add("active");
    startHold(id, h);
  });
  const up = () => { b.classList.remove("active"); endHold(id); };
  b.addEventListener("pointerup", up);
  b.addEventListener("pointercancel", up);
  b.addEventListener("lostpointercapture", up);
  b.addEventListener("contextmenu", (e) => e.preventDefault());
}
document.querySelectorAll("button[data-jog]").forEach((b) => {
  const motor = b.getAttribute("data-jog"), dir = parseInt(b.getAttribute("data-dir"), 10);
  bindHold(b, "jog" + motor + dir, { kind: "jog", args: { motor: motor, dir: dir, ms: JOG_MS } });
});
(function dartButtons() {
  const box = $("dart-keys");
  for (const [c, name] of DART_KEYS) {
    const b = el("button", { class: "hold", title: "key " + c }, name + " (" + c + ")");
    box.appendChild(b);
    bindHold(b, "btn" + c, { kind: "dart", args: { c: c, ms: DART_MS } });
  }
})();
function typing(e) {
  const t = e.target;
  return t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA" || t.isContentEditable);
}
addEventListener("keydown", (e) => {
  // STOP: Escape from anywhere (even with focus in a field), Space when not typing (a typed space stays a space).
  if (e.key === "Escape" || e.key === "Esc" || (e.key === " " && !typing(e))) {
    e.preventDefault();
    if (!e.repeat) keepSending("stop", action("stop", {}));
    return;
  }
  if (typing(e)) return;
  if ($("manual").open && DART_KEYS.some(([c]) => c === e.key)) {
    e.preventDefault();
    startHold("key" + e.code, { kind: "dart", args: { c: e.key, ms: DART_MS } });    // keyed by physical key
  }
});
addEventListener("keyup", (e) => { if (holds.has("key" + e.code)) endHold("key" + e.code); });
// Locked, or another app in front: say so at once, the rover must not wait for the silence
function tellSeen() { fetch(STATUS(!document.hidden), { keepalive: true, cache: "no-store" }).catch(() => {}); }
document.addEventListener("visibilitychange", tellSeen);
addEventListener("pagehide", () => { fetch(STATUS(false), { keepalive: true, cache: "no-store" }).catch(() => {}); });
function lost() { if (holds.size) stopHolds(); }
addEventListener("blur", lost);
addEventListener("pagehide", lost);
document.addEventListener("visibilitychange", () => { if (document.hidden) lost(); });

// ---------------------------------------------------------------- videos
function startVideo(img) {
  const cam = img.getAttribute("data-cam");
  let n = 0, timer = 0;
  const load = () => { timer = 0; img.src = "/stream/" + cam + ".mjpg?r=" + (n++); };
  img.addEventListener("error", () => { if (!timer) timer = setTimeout(load, 2000); });
  img.addEventListener("load", () => {
    // fit the box to the real picture so there are no letterbox bars (and taps land where they look)
    if (img.naturalWidth && img.naturalHeight) {
      const ar = img.naturalWidth + " / " + img.naturalHeight;
      if (img.parentElement.style.aspectRatio !== ar) img.parentElement.style.aspectRatio = ar;
    }
  });
  img.restart = load;
  // a browser opens only six connections to the rover: a page in the background gives its two video streams back, so
  // that STOP on the page in front is never waiting for a free one
  img.pause = () => { clearTimeout(timer); timer = 0; img.removeAttribute("src"); };
  if (!document.hidden) load();
}
document.querySelectorAll("img[data-cam]").forEach(startVideo);
document.addEventListener("visibilitychange", () => {
  document.querySelectorAll("img[data-cam]").forEach((img) => (document.hidden ? img.pause() : img.restart()));
});

// Rectangle of the displayed picture inside an object-fit: contain <img>, in element pixels.
function imageRect(img) {
  const W = img.clientWidth, H = img.clientHeight;
  const nw = img.naturalWidth || W, nh = img.naturalHeight || H;
  const s = Math.min(W / nw, H / nh);
  const w = nw * s, h = nh * s;
  return { x: (W - w) / 2, y: (H - h) / 2, w: w, h: h };
}
$("cam-rover").addEventListener("click", async (e) => {
  const img = e.currentTarget, r = imageRect(img), box = img.getBoundingClientRect();
  const u = (e.clientX - box.left - r.x) / r.w, v = (e.clientY - box.top - r.y) / r.h;
  if (!(u >= 0 && u <= 1 && v >= 0 && v <= 1)) return;    // tap on the letterbox bars
  const tap = { u: u, v: v };
  pendingTap = tap;
  drawCrosshair();
  await action("target_click", { cam: "rover", u: +u.toFixed(4), v: +v.toFixed(4) }, true);
  if (pendingTap === tap) pendingTap = null;     // status.target now holds the answer
  drawCrosshair();
});
function drawCrosshair() {
  const t = status && status.target;
  let p = pendingTap;
  if (!p && t && typeof t.u === "number" && typeof t.v === "number" && (!t.cam || t.cam === "rover")) p = t;
  const x = $("xhair");
  if (!p) { x.classList.add("hidden"); return; }
  const img = $("cam-rover"), r = imageRect(img);
  x.style.left = (img.offsetLeft + r.x + p.u * r.w) + "px";
  x.style.top = (img.offsetTop + r.y + p.v * r.h) + "px";
  x.classList.toggle("hidden", !img.naturalWidth);
}
addEventListener("resize", drawCrosshair);
$("cam-rover").addEventListener("load", drawCrosshair);

function renderTarget(t) {
  const box = $("target");
  box.textContent = "";
  if (!t) {
    box.textContent = "No target. Tap the rover view, use Auto target or enter a range.";
    return;
  }
  if (typeof t.range_m !== "number") {
    box.appendChild(el("div", { class: "no" }, "No target: " + (t.msg || "pick another point")));
    return;
  }
  const src = t.source === "manual" ? "Typed range" : t.source === "click" ? "Tapped on the video" :
    t.source ? String(t.source) : "";
  if (src) box.appendChild(el("div", { class: "src" }, src));
  const b = typeof t.bearing_deg === "number" ? t.bearing_deg : 0;
  let rng = "Range " + t.range_m.toFixed(1) + " m";
  if (typeof t.range_lo_m === "number" && typeof t.range_hi_m === "number") {
    rng += " (" + t.range_lo_m.toFixed(1) + " to " + t.range_hi_m.toFixed(1) + ")";
  }
  box.appendChild(el("div", {}, rng + ", bearing " + (b >= 0 ? "+" : "") + b.toFixed(1) + " deg"));
  const m = (status && status.mission) || {};
  const placed = m.state === "RUNNING" && !["PREFLIGHT", "AIM"].includes(m.step);     // too late to turn the rover
  if (typeof t.in_place === "boolean" && !placed) {
    box.appendChild(el("div", { class: t.in_place ? "yes" : "no" }, t.in_place ? "The rover stands right for this target" : t.move));
  }
  if (t.uncalibrated) box.appendChild(el("div", { class: "src" }, "Camera not calibrated: range is a rough guess"));
}

// ---------------------------------------------------------------- prompt card
let shownPrompt = null;    // key of the prompt on screen
let answered = null;       // id answered, waiting for the mission to move on
function fitPrompt() {
  const sec = $("prompt");
  const h = sec.classList.contains("hidden") ? 0 : sec.getBoundingClientRect().height;
  // on a phone the card spans the width: leave room under the page so nothing is stuck behind it
  const docked = sec.getBoundingClientRect().width > innerWidth * 0.8;
  document.documentElement.style.setProperty("--promptH", (docked ? Math.ceil(h) + 8 : 0) + "px");
}
function promptMedia(p) {
  // Pictures shown inside the card: the landing zone verdict needs the report and the mosaic.
  const files = (status && status.results && status.results.files) || [];
  const tabs = [];
  if (p.step === "LANDING_ZONE") {
    if (files.includes("landing.png")) tabs.push(["Report", "/artifact/landing.png", true]);
    if (files.includes("mosaic.png")) tabs.push(["Mosaic", "/artifact/mosaic.png", true]);
    tabs.push(["Dart camera", "/stream/dart.mjpg", false]);
  }
  return tabs;
}
function showTab(tabs, i) {
  const img = $("prompt-img"), link = $("prompt-imglink");
  const [, url, still] = tabs[i];
  img.src = url + "?v=" + Date.now();
  link.href = still ? url : "#";
  link.onclick = still ? null : (e) => e.preventDefault();
  $("prompt-tabs").querySelectorAll("button").forEach((b, j) => b.setAttribute("aria-selected", String(j === i)));
}
function renderPrompt(p) {
  const sec = $("prompt");
  if (!p) {
    if (!sec.classList.contains("hidden")) {
      sec.classList.add("hidden");
      closeSure(false);
      $("prompt-img").removeAttribute("src");     // closes a dart stream opened by the card
      fitPrompt();
    }
    shownPrompt = null;
    return;
  }
  const key = p.id + "|" + p.text + "|" + (p.choices || []).join(",");
  if (shownPrompt === key) return;
  shownPrompt = key;
  answered = null;
  closeSure(false);                             // it asked about the old card
  // something to repair before anything has moved is a problem, not a danger: save the red for what can hurt
  const problem = /failed/i.test(p.text || "") && ["PREFLIGHT", "AIM"].includes(p.step);
  const danger = !!p.danger && !problem;
  sec.classList.toggle("danger", danger);
  sec.classList.toggle("problem", problem);
  sec.classList.remove("min");
  $("prompt-min").textContent = "Hide";
  $("prompt-step").textContent = (danger ? "Danger: " : problem ? "Problem: " : "Question: ") + words(p.step || "operator");
  $("prompt-text").textContent = p.text || "";
  const tabs = promptMedia(p);
  sec.classList.toggle("media", tabs.length > 0);
  $("prompt-media").classList.toggle("hidden", !tabs.length);
  const tb = $("prompt-tabs");
  tb.textContent = "";
  tabs.forEach(([label], i) => {
    const b = el("button", { role: "tab", type: "button" }, label);
    b.addEventListener("click", () => showTab(tabs, i));
    tb.appendChild(b);
  });
  if (tabs.length) showTab(tabs, 0);
  else $("prompt-img").removeAttribute("src");
  const box = $("prompt-choices");
  box.textContent = "";
  for (const choice of p.choices || []) {
    const dangerous = danger && !SAFE_CHOICE.test(choice);
    const b = el("button", { class: dangerous ? "danger-choice" : "", type: "button" }, choice);
    b.addEventListener("click", async () => {
      if (answered === p.id) return;
      // "Fire" only opens the second question (FIRE NOW), which asks again by itself
      if (dangerous && choice !== "Fire" && !(await sure("Are you sure: " + choice + "?", choice))) return;
      if (answered === p.id || shownPrompt !== key) return;
      answered = p.id;
      box.querySelectorAll("button").forEach((x) => (x.disabled = true));
      // the text sent back is the text shown: the mission refuses it if the open prompt reads differently
      const r = await action("answer", { prompt_id: p.id, choice: choice, text: p.text || "" }, true);
      if (!r.ok) { answered = null; box.querySelectorAll("button").forEach((x) => (x.disabled = false)); }
    });
    box.appendChild(b);
  }
  sec.classList.remove("hidden");
  fitPrompt();
  // bring the video the operator needs for this decision into view above the card
  const view = PROMPT_VIEW[p.step];
  const target = view === "rover" ? $("vbox-rover") : view === "dart" ? $("vbox-dart") : null;
  if (target) {
    const r = target.getBoundingClientRect(), hdr = document.querySelector("header").offsetHeight + $("bars").offsetHeight;
    const cardTop = sec.getBoundingClientRect().width > innerWidth * 0.8 ? sec.getBoundingClientRect().top : innerHeight;
    if (r.top < hdr || r.bottom > cardTop) {
      const title = target.parentElement.querySelector("h2");
      let top = r.top + scrollY - hdr - 6;
      // keep the title too when it fits
      if (title && r.height + title.offsetHeight + 10 < cardTop - hdr) top -= title.offsetHeight + 4;
      scrollTo(0, Math.max(0, top));
    }
  }
  // vibrate only after a user tap (Chrome blocks and logs it before any user activation)
  try { const ua = navigator.userActivation; if (navigator.vibrate && (!ua || ua.hasBeenActive)) navigator.vibrate(p.danger ? [200, 100, 200] : 120); } catch (e) { /* ignore */ }
}
$("prompt-min").addEventListener("click", () => {
  const sec = $("prompt"), min = !sec.classList.contains("min");
  sec.classList.toggle("min", min);
  $("prompt-min").textContent = min ? "Show" : "Hide";
  $("prompt-min").setAttribute("aria-expanded", String(!min));
  fitPrompt();
});
$("prompt-img").addEventListener("load", fitPrompt);

// ---------------------------------------------------------------- render status
function setPill(id, ok, label, title) {
  const p = $(id);
  p.classList.toggle("ok", ok === true);
  p.classList.toggle("bad", ok === false);
  p.textContent = (ok === true ? "✓ " : ok === false ? "✗ " : "? ") + label;
  p.title = label + (ok === true ? " OK" : ok === false ? " DOWN" : " unknown") + (title ? ": " + title : "");
}
function fillTable(id, src, fields) {
  const tb = $(id).tBodies[0];
  if (tb.rows.length !== fields.length) {
    tb.textContent = "";
    for (const [, label] of fields) {
      const tr = el("tr"); tr.appendChild(el("td", {}, label)); tr.appendChild(el("td", {}, "-")); tb.appendChild(tr);
    }
  }
  fields.forEach(([f], i) => {
    const v = pick(src, f);
    const row = tb.rows[i];
    row.cells[1].textContent = fmt(v);
    if (f === "fault") row.classList.toggle("fault", !!v && v !== "none" && v !== "NONE" && v !== 0 && v !== "0");
  });
}
function stepName(h) {
  if (typeof h === "string") return h;
  if (h && typeof h === "object") return h.state || h.step || h.name || "";
  return "";
}
function renderMission(m) {
  m = m || {};
  $("m-state").textContent = fmt(m.state);
  $("m-step").textContent = m.step ? words(m.step) : "-";
  const extra = [];
  if (m.reshoots) extra.push("reshoots " + m.reshoots);
  if (m.shot && typeof m.shot.line_out_m === "number") extra.push("line out " + m.shot.line_out_m.toFixed(1) + " m");
  if (m.shot && m.shot.pull_cap_n) extra.push("gentle pull: " + m.shot.pull_cap_n + " N at most until the next shot");
  $("m-extra").textContent = extra.join(", ");
  const err = /^operator /.test(m.error || "") ? "" : m.error || m.last_error;     // your own STOP is not an error
  $("m-error").textContent = err ? (m.state === "RUNNING" ? "Last error: " : "Error: ") + fmt(err) : "";
  $("m-error").classList.toggle("hidden", !err);
  const steps = Array.isArray(m.steps) && m.steps.length ? m.steps.map(stepName) : DEFAULT_STEPS;
  const done = new Set((m.history || []).map(stepName).map((s) => String(s).toUpperCase()));
  // current step: mission.step (mission.state is IDLE / RUNNING / DONE / ABORTED / FAILED)
  const cur = String(m.step || "").toUpperCase();
  const ol = $("m-steps");
  if (ol.dataset.k !== steps.join(",")) {
    ol.textContent = "";
    ol.dataset.k = steps.join(",");
    for (const s of steps) ol.appendChild(el("li", {}, words(s).toLowerCase()));
  }
  steps.forEach((s, i) => {
    const S = String(s).toUpperCase();
    const li = ol.children[i];
    li.classList.toggle("cur", S === cur && (m.state === "RUNNING" || S === "DONE"));
    li.classList.toggle("wait", S === cur && !!m.prompt);
    li.classList.toggle("done", (S !== cur || m.state === "DONE") && done.has(S));
  });
  const running = m.state === "RUNNING";
  // the dart is out, or the launcher left drawn (only a shot empties it), after an abort or failure:
  // offer the recovery right in the mission panel
  const base = (status && status.base) || {};
  const line = pick(base, "line_m");
  const ph = pick(base, "phase");
  const drawn = ph === "COCKING" || ph === "COCKED" || ph === "FIRING";
  const dartOut = pick(base, "seated") === false || (typeof line === "number" && line > 0.3);
  $("m-recover-text").textContent = base.flew ? "The dart probably flew. Go and look first. Recover dart asks what you saw, then winds the dart home." : base.look
    ? "Go and look at the launcher first. Recover dart asks what you saw." : drawn
    ? "The spring is still drawn. Put the red safety bar in before anyone goes near. Recover dart fires it into a clear area and winds the dart home."
    : "The dart is still out. Recover dart lets it go if needed and winds it home into the carriage.";
  $("m-recover").classList.toggle("hidden", !(((base.flew || base.look) && !running) || ((m.state === "ABORTED" || m.state === "FAILED") && (dartOut || drawn))));      // (flew: also after a restart of this program)
  document.querySelectorAll('button[data-action="start"], button[data-action="preflight"]').forEach((b) => (b.disabled = running));
  renderPrompt(m.prompt || null);
}
function loadReport(img, link, url, key) {
  img.onload = () => link.classList.remove("hidden");
  img.onerror = () => link.classList.add("hidden");
  img.src = url + "?v=" + encodeURIComponent(key);
  link.href = url;
}
let lzKey = null, moKey = null, flKey = null, imgGen = 0;
function renderResults(res) {
  res = res || {};
  const files = res.files || [];
  const tr = res.terrain;
  const k1 = tr ? JSON.stringify(tr) + files.includes("landing.png") : null;
  if (k1 !== lzKey) {
    lzKey = k1; imgGen++;
    const v = $("lz-verdict");
    v.className = "verdict";
    $("lz-reasons").textContent = "";
    if (!tr) { v.textContent = "No report yet"; $("lz-info").textContent = ""; $("lz-link").classList.add("hidden"); }
    else {
      v.textContent = words(tr.verdict || "?");
      if (tr.verdict) v.classList.add(tr.verdict);
      $("lz-info").textContent = words(tr.cls) + ", score " + fmt(tr.score) + "/100" +
        (typeof tr.slope_deg === "number" ? ", slope " + tr.slope_deg.toFixed(0) + " deg" : "") +
        (typeof tr.confidence === "number" ? ", confidence " + Math.round(tr.confidence * 100) + " percent" : "");
      for (const r of tr.reasons || []) $("lz-reasons").appendChild(el("li", {}, String(r)));
      if (files.includes("landing.png")) loadReport($("lz-img"), $("lz-link"), "/artifact/landing.png", imgGen + "_" + Date.now());
      else $("lz-link").classList.add("hidden");
    }
  }
  const mo = res.mosaic;
  const k2 = mo ? JSON.stringify(mo) + files.includes("mosaic.png") : null;
  if (k2 !== moKey) {
    moKey = k2; imgGen++;
    if (!mo) { $("mo-info").textContent = "No mosaic yet"; $("mo-link").classList.add("hidden"); }
    else {
      const used = typeof mo.n_used === "number" ? mo.n_used : Array.isArray(mo.used) ? mo.used.length : mo.used;
      $("mo-info").textContent = "Frames used " + fmt(used) + (Array.isArray(mo.notes) && mo.notes.length ? ". " + mo.notes.join(". ") : "");
      if (files.includes("mosaic.png")) loadReport($("mo-img"), $("mo-link"), "/artifact/mosaic.png", imgGen + "_" + Date.now());
      else $("mo-link").classList.add("hidden");
    }
  }
  const fl = res.flight;
  const k3 = JSON.stringify([fl && fl.t_launch, fl && fl.range_m, res.errors]);
  if (k3 !== flKey) {
    flKey = k3;
    $("fl-info").textContent = !fl ? "No flight yet" :
      "Range " + num(fl.range_m, 1) + " m, flight " + num(fl.flight_time_s, 2) + " s, launch " +
      num(fl.v0, 1) + " m/s at " + num(fl.launch_pitch_deg, 1) + " deg" + (fl.source ? " (" + fl.source + ")" : "");
    const ul = $("res-errors");
    ul.textContent = "";
    for (const e of res.errors || []) ul.appendChild(el("li", {}, String(e)));
  }
  // file links: the mission log is always there, the rest when the run produced them
  const fk = files.join(",");
  const box = $("files");
  if (box.dataset.k !== fk) {
    box.dataset.k = fk;
    box.querySelectorAll("a.art").forEach((a) => a.remove());
    for (const f of files) box.appendChild(el("a", { class: "btnlink art", href: "/artifact/" + encodeURIComponent(f), target: "_blank", rel: "noopener" }, f));
  }
}
let logKey = "";
function renderLog(lines) {
  lines = Array.isArray(lines) ? lines : [];
  const k = lines.join("\n");
  if (k === logKey) return;
  logKey = k;
  const ol = $("log");
  const atBottom = ol.scrollTop + ol.clientHeight >= ol.scrollHeight - 4;
  ol.textContent = "";
  for (const s of lines) {
    const t = typeof s === "string" ? s : JSON.stringify(s);
    ol.appendChild(el("li", { class: /\b(ERROR|FAIL)/.test(t) ? "e" : /\bWARN/.test(t) ? "w" : "" }, t));
  }
  if (atBottom) ol.scrollTop = ol.scrollHeight;
}
function camTitle(c) {
  if (!c) return "no camera";
  return (c.fps ? c.fps + " fps" : "no frames") + (c.recording ? ", recording" : "") + (c.last_error ? ", " + c.last_error : "");
}
// ---------------------------------------------------------------- what happens now, is it dangerous, what is next
// [how dangerous, what happens, what to do] while the mission works by itself
const REAR_WHEELS = "Watch the rear wheels. They lift: STOP.";     // nothing on board feels the rover tip
const WORKING = {
  PREFLIGHT: ["calm", "Checking everything.", "Wait."],
  AIM: ["calm", "Working out where the dart will land.", "Wait."],
  COCK: ["danger", "LAUNCHER LOADED: spring being drawn.", "Hands off the rail. This takes about a minute."],
  ARM: ["danger", "LAUNCHER LOADED: getting ready to fire.", "Hands off the rail. Wait for the next question."],
  FIRE: ["danger", "THE SHOT IS COMING.", "Everyone behind the launcher. About 10 seconds, sometimes half a minute. STOP works until it fires."],
  FLIGHT: ["move", "The dart has been fired.", "Stay clear of the line until the dart lies still."],
  LANDING_ZONE: ["calm", "Looking at the landing pictures.", "Wait. A question comes next."],
  ANCHOR: ["move", "The dart is drilling itself in.", "Stay away from the dart and the line."],
  CHECK: ["move", "Testing the anchor with a gentle pull.", REAR_WHEELS + " Stay clear of the line."],
  TOW: ["move", "The line is pulling.", REAR_WHEELS + " Stay clear of the line."],
  RELEASE: ["move", "The dart is unscrewing itself.", "Stay away from the dart and the line."],
  RETRIEVE: ["move", "The line is winding the dart home.", "Stay clear of the line and the rail."],
};
function nowLine(st) {
  if (stopNote && stopNote.failed) return ["danger", "STOP IS NOT CONFIRMED. Sending it again.", "Stay away. Pull the yellow plug by its string to be sure.", ""];
  if (stopNote) return ["move", "STOP sent. Waiting for the launcher to confirm.", "", ""];
  if (wasLost) {
    return ["danger", st && st.base && st.base.launcher === "LOADED" ? "The launcher was LOADED when the link broke." :
      "This page cannot see what the launcher does.", "Treat it as loaded: hands off the rail.", ""];
  }
  if (!st) return ["calm", "Connecting to the rover...", "", ""];
  const base = st.base || {}, m = st.mission || {}, L = base.launcher, up = linkOk(base) === true;
  const loaded = L === "LOADED", running = m.state === "RUNNING";
  const notRest = L === "NOT_KNOWN_SAFE";        // after the shot: empty only when the launcher is back at rest
  if (!up) {
    if (L === "LOADED") return ["danger", "NO LINK TO THE LAUNCHER. It is loaded.", "Hands off the rail. Check the cable only with the red safety bar in.", ""];
    if (L === "NOT_KNOWN_SAFE" || running) return ["danger", "NO LINK TO THE LAUNCHER. Treat it as loaded.", "Hands off the rail. Check the cable only with the red safety bar in.", ""];
    return ["move", "The launcher is not connected.", "Plug its cable into the computer and switch it on.", ""];
  }
  if (base.flew) {               // STOP in the last 0.2 s before the shot: the base only knows that the carriage is at the front
    return ["danger", "THE DART PROBABLY FLEW. Go and look.", "Look from 2 m away first. Treat the launcher as loaded until you see it empty. " +
      (running ? "Then answer on the card below." : "Then press Recover dart: it asks what you saw."), running ? "" : "btn-recover-m"];
  }
  if (base.look) {               // the launcher does not know itself whether the spring is drawn
    return ["danger", "GO AND LOOK AT THE LAUNCHER.", base.look + " Look from 2 m away first. Treat it as loaded. " +
      (running ? "Then answer on the card below." : "Then press Recover dart: it asks what you saw."), running ? "" : "btn-recover-m"];
  }
  if (running && m.prompt) {
    if (loaded) return ["danger", "LAUNCHER LOADED. Hands off!", "It waits for your answer on the card below.", ""];
    if (base.state === "HOLD") return ["move", "THE LINE IS TIGHT.", "Nobody near the line. " + (m.step === "TOW" ? REAR_WHEELS + " " : "") + "It waits for your answer on the card below.", ""];
    return [m.prompt.danger ? "move" : "calm", "Waiting for your answer.", "Nothing moves until you press a button on the card below.", ""];
  }
  if (running) {
    const cap = m.shot && m.shot.pull_cap_n;
    if (cap && ["CHECK", "TOW"].includes(m.step)) return ["move", "Pulling gently, " + cap + " N at most.", REAR_WHEELS + " Stay clear of the line.", ""];
    const w = WORKING[m.step] || ["move", "Working: " + words(m.step).toLowerCase() + ".", "Stay clear of the line and the rail."];
    if (loaded && w[0] !== "danger" && (base.phase === "COCKED" || !["FLIGHT", "LANDING_ZONE"].includes(m.step))) {
      return ["danger", "LAUNCHER LOADED. " + w[1], "Hands off the rail.", ""];
    }
    if (notRest || (loaded && w[0] !== "danger")) return ["danger", w[1], "The launcher is still moving and may not be empty. Stay away from it. " + w[2], ""];
    return [w[0], w[1], w[2], ""];
  }
  if (notRest) return ["danger", "The launcher is still moving.", "It may not be empty. Stay away from it.", ""];
  if (loaded) return ["danger", "LAUNCHER LOADED. The spring is drawn.", "Hands off the rail. Red safety bar in before anyone goes near. Next: Recover dart, it fires into a clear area.", "btn-recover-m"];
  if (base.state === "HOLD") return ["move", "THE LINE IS TIGHT. The motor holds it.", "Stay clear of the line.", ""];
  if (base.state && !["IDLE", "READY", "FAULT"].includes(base.state)) return ["move", "The motor is running.", "Stay clear of the line and the rail.", ""];
  if (base.state === "FAULT") return ["move", "The launcher has stopped with a fault.", "Look at the launcher first. Then open Manual and press Clear fault.", ""];
  const ended = m.state === "ABORTED" ? "Stopped. Nothing moves." : m.state === "FAILED" ? "The mission ended with an error. Nothing moves." :
    m.state === "DONE" ? "Done. Nothing moves." : "Ready. Nothing moves.";
  if (!$("m-recover").classList.contains("hidden")) return ["calm", ended, "Next: press Recover dart.", "btn-recover-m"];
  const t = st.target;
  if (!t || typeof t.range_m !== "number") return ["calm", ended, "Next: tap the target on the rover picture.", ""];
  return ["calm", ended, "Next: press Start mission. It checks everything first.", "btn-start"];
}
let nowKey = "";
function renderNow() {
  const [cls, what, next, btn] = nowLine(status), k = [cls, what, next, btn].join("|");
  if (k === nowKey) return;
  nowKey = k;
  $("now").className = "now " + cls;
  $("now-what").textContent = what;
  $("now-next").textContent = next;
  for (const id of ["btn-start", "btn-recover-m"]) $(id).classList.toggle("next", id === btn);
}
function renderCam(id, c) {
  // the video keeps the last picture of a camera that died: say so on the picture
  const box = $(id), old = c && (linkOk(c) === false || (typeof c.age_s === "number" && c.age_s > 2));
  box.textContent = !c ? "NO CAMERA" : typeof c.age_s === "number" ? "NOT LIVE: this picture is " + Math.round(c.age_s) + " s old" : "NO PICTURE YET";
  box.classList.toggle("hidden", !!c && !old);
}
function render(st) {
  status = st;
  const cams = st.cams || {};
  setPill("ln-base", linkOk(st.base), "BASE", st.base && st.base.link && st.base.link.last_error);
  setPill("ln-dart", linkOk(st.dart), "DART", st.dart && st.dart.link && st.dart.link.last_error);
  setPill("ln-rover", cams.rover ? linkOk(cams.rover) : false, "ROVER CAM", camTitle(cams.rover));
  setPill("ln-dartcam", cams.dart ? linkOk(cams.dart) : false, "DART CAM", camTitle(cams.dart));
  fillTable("t-base", st.base, BASE_FIELDS);
  fillTable("t-dart", st.dart, DART_FIELDS);
  renderResults(st.results);       // before the prompt: the landing zone card lists results.files
  renderMission(st.mission);
  renderTarget(st.target);
  drawCrosshair();
  renderConfig(st.config);
  renderLog(st.log);
  $("t-base").classList.toggle("old", linkOk(st.base) !== true);
  $("t-dart").classList.toggle("old", linkOk(st.dart) !== true);
  renderCam("old-rover", cams.rover);
  renderCam("old-dart", cams.dart);
  $("warn").textContent = st.warn || "";
  $("warn").classList.toggle("hidden", !st.warn);
  $("now-sim").classList.toggle("hidden", !st.sim);
  renderNow();                     // last: it reads what the others show
  const sim = st.sim ? "SIMULATOR, " : "";
  if (typeof st.t === "number") $("clock").textContent = sim + "rover time " + new Date(st.t * 1000).toLocaleTimeString();
}

// Keep the link lost banner just below the sticky header (whose height changes when it wraps on a phone).
function fitHeader() {
  const h = document.querySelector("header").offsetHeight;
  document.documentElement.style.setProperty("--hdr", h + "px");
  document.documentElement.style.setProperty("--top", h + $("bars").offsetHeight + "px");
}
addEventListener("resize", () => { fitHeader(); fitPrompt(); });
fitHeader();
if (window.ResizeObserver) new ResizeObserver(fitHeader).observe($("bars"));

// ---------------------------------------------------------------- polling with back-off
let pollDelay = POLL_MS, wasLost = false;
async function poll() {
  const ac = new AbortController();
  const to = setTimeout(() => ac.abort(), 2500);
  try {
    const r = await fetch(STATUS(!document.hidden), { signal: ac.signal, cache: "no-store" });
    if (r.status === 401) { location.reload(); return; }
    if (!r.ok) throw new Error("HTTP " + r.status);
    const st = await r.json();
    const back = wasLost;
    wasLost = false;
    render(st);
    pollDelay = POLL_MS;
    $("linklost").classList.add("hidden");
    if (back) {
      document.querySelectorAll("img[data-cam]").forEach((img) => img.restart && img.restart());
    }
  } catch (e) {
    pollDelay = Math.min(POLL_MAX_MS, pollDelay * 2);
    $("linklost").classList.remove("hidden");
    if (!wasLost) {
      wasLost = true;
      stopHolds();
      closeSure(false);
      for (const id of ["t-base", "t-dart"]) $(id).classList.add("old");
      for (const id of ["old-rover", "old-dart"]) { $(id).textContent = "NOT LIVE: no link"; $(id).classList.remove("hidden"); }
      renderNow();
      for (const [id, label] of [["ln-base", "BASE"], ["ln-dart", "DART"], ["ln-rover", "ROVER CAM"], ["ln-dartcam", "DART CAM"]]) {
        setPill(id, null, label, "no link to the rover");
      }
    }
  } finally {
    clearTimeout(to);
    setTimeout(poll, pollDelay);
  }
}
poll();
