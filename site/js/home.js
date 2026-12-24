// The front page: the mission film, tied to scrolling, and the drawing of the three throws.
import { $, $$, clamp, smooth, calm, thin } from './site.js';
import { startStage, nameTags } from './stage-loader.js';
import { throwsChart } from './throws.js';
import { holds } from './holds.js';
import { sound } from './sound.js';

// For each chapter: the part of it in which its words are on the screen, and how many seconds "Play the film" gives it.
// Between the words of two chapters there is a picture that says it alone: the shot, the landing, the first bite, the dart coming home.
const PLAN = [
  { id: 'hero', text: [0, .84], secs: 5, scene: [0, 0, .5] }, { id: 'ask', text: [.14, .92], secs: 9, scene: [0, .5, 1] }, { id: 'load', text: [.08, .84], secs: 5 }, { id: 'draw', text: [.08, .84], secs: 6 },
  { id: 'shot', text: [.06, .50], secs: 9 }, { id: 'flight', text: [.12, .74], secs: 9 }, { id: 'landing', text: [.24, .86], secs: 13 },
  { id: 'drill', text: [.32, .88], secs: 14 }, { id: 'pull', text: [.08, .86], secs: 13 }, { id: 'home', text: [.08, .60], secs: 15 },
];
// scene: which chapter of the 3D film it shows, and from where to where. Two of the page's chapters share the first one of the film.
PLAN.forEach((p, i) => { p.scene ||= [i - 1, 0, 1]; });
const FADE = .05;

const film = $('.film'), canvas = $('canvas', film), chaps = $$('.chaps>li', film), caps = chaps.map(c => $('.cap', c)), last = chaps.length - 1;
const gauge = $('.gauge', film), end = $('.end', film);
let stage = null, whole = false, spots = [], vh = 1, now = -1, place = 0, part = 0, names = null;
const upright = matchMedia('(max-aspect-ratio:10/11)');

const flat = () => {
  film.classList.add('flat');
  film.classList.remove('on');
  caps.forEach(c => { c.style.visibility = ''; c.style.removeProperty('--o'); });      // the scroll may have hidden some already
};

// Where each chapter begins and ends on the page. A chapter is on when the middle line of the window is inside it.
const measure = () => {
  vh = innerHeight;
  const y = scrollY;
  spots = chaps.map((c, i) => {
    const r = c.getBoundingClientRect();
    const top = i ? 0 : vh * .5, end = i === last ? vh * .5 : 0;      // the first one starts, the last one ends with the window
    return { a: r.top + y + top, h: r.height - top - end, b: r.bottom + y };
  });
  rooms();
};

// The part of the picture that no words cover: the scene keeps what each chapter is about inside it.
// First between the headline and the lines at the bottom, then right of the words, on an upright screen above them; without words the whole picture.
const sideways = matchMedia('(max-height:560px) and (min-aspect-ratio:10/11)');
let words = { x: 0, y: 0 }, low = false;
const rooms = () => {
  low = upright.matches;
  const b = canvas.getBoundingClientRect(), W = b.width, H = b.height, box = q => q.getBoundingClientRect();
  const first = box(caps[0]), h1 = box($('.state', caps[0])).bottom - first.top, under = box($('.under', caps[0])).top - first.top;
  const cap = caps[1], end = W - (low ? 26 : Math.max(16, innerWidth * .024) + 52);
  words = { x: box(cap).right - b.left, y: parseFloat(getComputedStyle(cap).top) };
  stage?.room([
    sideways.matches ? [box(caps[0]).right - b.left + 20, 76, end, H - 24] : [low ? 8 : W * .1, h1 + 6, end, Math.min(H, under - 10)],
    low ? [8, 72, end, words.y - 26] : [words.x + 30, 72, end, H - 24],
    low ? [8, 80, end, H * .82] : [W * .07, 78, end, H - 30],
    [low ? 8 : W * .07, 78, end, H - 118],                      // the last picture stands above its two buttons
  ], PLAN.filter(p => p.id !== 'ask').map(p => p.scene[2] < 1 ? [0, p.text[1] * p.scene[2]] : p.text));
};

const knots = $('.knots ol');
knots.innerHTML = chaps.map((c, i) => {
  const t = i ? $('h2', c).textContent : 'The dart';
  return `<li><button type="button" data-i="${i}" aria-label="Step ${i + 1}: ${t}"><span>${t}</span></button></li>`;
}).join('');
const goTo = i => scrollTo({ top: i ? spots[i].a + spots[i].h * (PLAN[i].text[0] + .10) - vh * .5 : 0, behavior: calm ? 'auto' : 'smooth' });
knots.addEventListener('click', e => {
  const b = e.target.closest('button');
  if (b) { stop(); goTo(+b.dataset.i); }
});

// Until the scene runs, the finished picture of the chapter stands there, and changes with the chapter.
const first = $('.poster', film), shown = { 0: first };
const picture = i => {
  if (!shown[i]) {
    const p = shown[i] = new Image();
    p.alt = '';
    p.className = 'poster over';
    p.src = $('.still', chaps[i]).getAttribute('src');
    p.decode().catch(() => {}).then(() => requestAnimationFrame(() => p.classList.toggle('now', now === i)));
    first.parentElement.after(p);
  }
  for (const k in shown) if (+k) shown[k].classList.toggle('now', +k === i && shown[k].complete);
};
const live = () => film.classList.toggle('on', !!stage && (whole || place < .46));

const plays = $$('[data-play]', film), side = $('.play', film), root = document.documentElement;
let queued = false, playing = 0;
const update = () => {
  queued = false;
  if (film.classList.contains('flat') || !spots.length) return;
  const L = scrollY + vh * .5;
  let i = spots.findIndex(s => L < s.a + s.h);
  if (i < 0) i = last;
  const t = clamp((L - spots[i].a) / spots[i].h), [a, b] = PLAN[i].text, on = (i ? smooth(t, a, a + FADE) : 1) * (1 - smooth(t, b - FADE, b));
  caps.forEach((c, k) => {
    const o = k === i && on > .5 ? 1 : 0;               // the words are there or not: whoever stops scrolling half way never reads half a caption
    c.style.setProperty('--o', o);
    c.style.visibility = o < .01 ? 'hidden' : '';
  });
  const over = i === last ? smooth(t, .86, .93) : 0;
  end.style.setProperty('--o', over.toFixed(3));
  end.style.visibility = over < .01 ? 'hidden' : '';
  side.classList.toggle('gone', over > .3);
  film.style.setProperty('--h', i || on < .5 ? 0 : 1);
  film.style.setProperty('--v', i && on > .5 ? 1 : 0);
  const [film3, from, to] = PLAN[i].scene, u = from + (to - from) * t;
  place = film3 + u;
  part = t;
  stage?.setScroll(film3, u);
  knots.style.setProperty('--f', clamp((i + t) / last).toFixed(4));
  if (i !== now) {
    now = i;
    side.hidden = !i && !playing;
    if (!whole) picture(i);
    $$('button', knots).forEach((b, k) => {
      b.classList.toggle('done', k < i);
      if (k === i) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
    });
  }
  if (!whole) live();
  names?.();                 // the words have moved: which names of parts may stand beside them now
};
const ask = () => { if (!queued) { queued = true; requestAnimationFrame(update); } };

// "Play the film": the page scrolls by itself. Any touch of wheel, key or finger stops it.
const stop = () => {
  if (!playing) return;
  cancelAnimationFrame(playing);
  playing = 0;
  plays.forEach(p => { p.textContent = 'Play the film'; });
  side.hidden = now < 1;
  root.style.scrollBehavior = '';
};
const play = from => {
  const end = spots.at(-1).b - vh, begin = spots[0].a - vh * .5;
  let y = from || scrollY < begin || scrollY > end - 60 ? begin : scrollY, then = performance.now();
  root.style.scrollBehavior = 'auto';
  plays.forEach(p => { p.textContent = 'Stop'; });
  side.hidden = false;
  const step = t => {
    y += Math.min(400, t - then) / 1000 * spots[Math.max(0, now)].h / PLAN[Math.max(0, now)].secs;
    then = t;
    scrollTo(0, y);
    if (y < end) playing = requestAnimationFrame(step); else stop();
  };
  playing = requestAnimationFrame(step);
};
plays.forEach(p => p.addEventListener('click', () => { if (playing) stop(); else play(); }));
$('[data-again]', film).addEventListener('click', () => { stop(); scrollTo({ top: 0, behavior: 'instant' }); measure(); play(true); });
for (const ev of ['wheel', 'touchstart', 'keydown']) addEventListener(ev, e => { if (e.key === 'Escape' || !e.target.closest?.('[data-play],[data-again]')) stop(); }, { passive: true });

// The two grounds of the drilling chapter: the scene, the finished picture and the words change together.
const bed = $('#drill', film), soils = $$('[data-ground]', bed);
let soil = 'dug';
const ground = k => {
  soil = k;
  soils.forEach(b => b.setAttribute('aria-pressed', b.dataset.ground === k));
  $$('[data-for]', bed).forEach(d => { d.hidden = d.dataset.for !== k; });
  const src = k === 'dug' ? 'media/film-drill.webp' : 'media/film-drill-settled.webp', i = chaps.indexOf(bed), still = $('.still', bed);
  still.src = src;
  still.alt = k === 'dug' ? 'Computer picture: two drills screwed all the way into a bare, freshly dug bed' : 'Computer picture: the dart stands on its nose and its two drills with its tail up, only the points are in the soil';
  if (shown[i]) shown[i].src = src;
  stage?.ground(k);
};
soils.forEach(b => b.addEventListener('click', () => { stop(); ground(b.dataset.ground); }));

// What the scene says about each picture: the pull in the rope for the needle, the moment of the shot for the sound.
const hum = sound($('.hear', film));
const frame = f => {
  const on = f.s > 7.1 && f.s < 7.98;
  if (gauge.classList.contains('on') !== on) { gauge.classList.toggle('on', on); names?.(); }
  if (on) {
    gauge.style.setProperty('--a', (-90 + 180 * Math.min(1, f.pull / 40)).toFixed(1) + 'deg');
    const n = Math.round(f.pull) + ' N';
    if (gauge.dataset.n !== n) gauge.dataset.n = $('.num', gauge).textContent = n;
  }
  hum(f);
};

if (calm || navigator.connection?.saveData) flat();
else {
  measure();
  update();
  addEventListener('scroll', ask, { passive: true });
  new ResizeObserver(() => requestAnimationFrame(() => { measure(); ask(); })).observe(document.body);
  // the picture first, then the film: the scene starts to load when the page itself is complete
  const free = l => gauge.classList.contains('on') && l.x > gauge.offsetLeft - 130 && l.x < gauge.offsetLeft + gauge.offsetWidth && l.y < gauge.offsetTop + gauge.offsetHeight + 14 ? false       // not under the needle
    : l.id !== 'rover' && part < PLAN[Math.max(0, now)].text[1] && part > PLAN[Math.max(0, now)].text[0] - .04
    ? low ? l.y < words.y - 20 : l.x > words.x - 2 || l.y < words.y - 24 : true;       // not under the words
  const say = $('.wait', film);
  const begin = async () => {
    film.classList.add('loading');
    names = nameTags($('.labels', film), canvas, free);
    stage = await startStage(canvas, { fail: flat, early: true, onFrame: frame, onLabel: names,
      onProgress: p => { film.style.setProperty('--l', p); say.textContent = `The 3D film is loading: ${Math.round(p * 100)} %`; } });
    if (!stage) return;
    stage.ground(soil);
    measure();
    update();
    stage.whole.then(() => { whole = true; film.classList.add('whole'); live(); update(); }, flat);
  };
  // on a very slow line the pictures of the chapters tell the story, and the 3D film loads when somebody asks for the film
  // on a phone it loads with the first touch: whoever only looks at the first screen does not pay 4 MB for it
  if (thin) plays.forEach(p => p.addEventListener('click', () => { if (!stage && !film.classList.contains('loading')) begin(); }));
  else if (matchMedia('(pointer:coarse)').matches) {
    const go = () => { for (const ev of ['touchstart', 'pointerdown', 'keydown', 'scroll']) removeEventListener(ev, go); begin(); };
    for (const ev of ['touchstart', 'pointerdown', 'keydown', 'scroll']) addEventListener(ev, go, { passive: true });
  } else if (document.readyState === 'complete') begin(); else addEventListener('load', begin, { once: true });
}
if (plays.some(p => p.dataset.early) && !film.classList.contains('flat')) play();
plays.forEach(p => { p.onclick = null; });
// "As long as a hand": the same scene in dug and in settled soil. The second picture loads when somebody goes near the buttons.
const hand = $('#hand'), over = $('.over', hand), choice = $('.pick', hand);
const fetchOver = () => { if (!over.getAttribute('src')) over.src = matchMedia('(max-width:640px)').matches ? over.dataset.tall : over.dataset.wide; return over.decode().catch(() => {}); };
choice.hidden = false;
over.hidden = false;
over.setAttribute('aria-hidden', 'true');
for (const ev of ['pointerenter', 'focusin']) choice.addEventListener(ev, fetchOver, { once: true });
let wanted = 'dug';
$$('button', choice).forEach(b => b.addEventListener('click', async () => {
  const k = wanted = b.dataset.soil, settled = k === 'settled';
  $$('button', choice).forEach(q => q.setAttribute('aria-pressed', q === b));
  if (settled) await fetchOver();
  if (wanted !== k) return;                                 // somebody was quicker than the picture
  over.classList.toggle('on', settled);
  over.setAttribute('aria-hidden', !settled);
  $$('[data-made]', hand).forEach(p => { p.hidden = p.dataset.made !== k; });
}));

throwsChart($('.throws'));
holds($('#holds'), { rival: true });
