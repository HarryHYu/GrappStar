// The front page: the mission film, tied to scrolling, and the drawing of the three throws.
import { $, $$, clamp, smooth, calm } from './site.js';
import { startStage, nameTags } from './stage-loader.js';
import { throwsChart } from './throws.js';
import { holds } from './holds.js';

const film = $('.film'), canvas = $('canvas', film), chaps = $$('.chaps>li', film), caps = chaps.map(c => $('.cap', c));
let stage = null, spots = [], vh = 1, now = -1;
const upright = matchMedia('(max-aspect-ratio:10/11)');

const flat = () => {
  film.classList.add('flat');
  caps.forEach(c => { c.style.visibility = ''; c.style.removeProperty('--o'); });      // the scroll may have hidden some already
};

// Where each chapter begins and ends on the page. A chapter is on when the middle line of the window is inside it.
const measure = () => {
  vh = innerHeight;
  const y = scrollY;
  spots = chaps.map((c, i) => {
    const r = c.getBoundingClientRect();
    const top = i ? 0 : vh * .5, end = i === chaps.length - 1 ? vh * .5 : 0;      // the first one starts, the last one ends with the window
    return { a: r.top + y + top, h: r.height - top - end, b: r.bottom + y };
  });
  rooms();
};

// The part of the picture that no words cover: the scene keeps what each chapter is about inside it.
// First between the headline and the lines at the bottom, then right of the words, on an upright screen above them.
let words = { x: 0, y: 0 }, low = false;
const rooms = () => {
  low = upright.matches;
  const b = canvas.getBoundingClientRect(), W = b.width, H = b.height, box = q => q.getBoundingClientRect();
  const first = box(caps[0]), h1 = box($('h1', caps[0])).bottom - first.top, under = box($('.under', caps[0])).top - first.top;
  const cap = caps[1], end = W - (low ? 26 : Math.max(16, innerWidth * .024) + 52);
  words = { x: box(cap).right - b.left, y: parseFloat(getComputedStyle(cap).top) };
  stage?.room([
    [low ? 8 : W * .1, h1 + 6, end, Math.min(H, under - 10)],
    low ? [8, 72, end, words.y - 26] : [words.x + 30, 72, end, H - 24],
  ]);
};

const knots = $('.knots ol');
knots.innerHTML = chaps.map((c, i) => {
  const t = i ? $('h2', c).textContent : 'The dart';
  return `<li><button type="button" data-i="${i}" aria-label="Step ${i + 1}: ${t}"><span>${t}</span></button></li>`;
}).join('');
const goTo = i => scrollTo({ top: i ? spots[i].a + spots[i].h * .22 - vh * .5 : 0, behavior: calm ? 'auto' : 'smooth' });
knots.addEventListener('click', e => {
  const b = e.target.closest('button');
  if (b) { stop(); goTo(+b.dataset.i); }
});

const plays = $$('[data-play]', film), side = $('.play', film), root = document.documentElement;
let queued = false, playing = 0;
const update = () => {
  queued = false;
  if (film.classList.contains('flat') || !spots.length) return;
  const L = scrollY + vh * .5;
  let i = spots.findIndex(s => L < s.a + s.h);
  if (i < 0) i = spots.length - 1;
  const t = clamp((L - spots[i].a) / spots[i].h), last = caps.length - 1;
  caps.forEach((c, k) => {
    const s = spots[k], o = Math.min(k ? smooth((L - s.a) / vh, -.34, -.08) : 1, k === last ? 1 : smooth((s.b - L) / vh, .06, .34));
    c.style.setProperty('--o', o.toFixed(3));
    c.style.visibility = o < .01 ? 'hidden' : '';
  });
  film.style.setProperty('--h', (1 - smooth((L - spots[0].a) / spots[0].h, .5, .95)).toFixed(3));
  stage?.setScroll(i, t);
  knots.style.setProperty('--f', clamp((i + t) / last).toFixed(4));
  if (i !== now) {
    now = i;
    side.hidden = !i && !playing;
    $$('button', knots).forEach((b, k) => {
      b.classList.toggle('done', k < i);
      if (k === i) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
    });
  }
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
plays.forEach(p => p.addEventListener('click', () => {
  if (playing) return stop();
  const end = spots.at(-1).b - vh, begin = spots[0].a - vh * .5;
  let y = scrollY < begin || scrollY > end - 60 ? begin : scrollY, last = performance.now();
  root.style.scrollBehavior = 'auto';
  plays.forEach(p => { p.textContent = 'Stop'; });
  side.hidden = false;
  const step = t => {
    y += Math.min(60, t - last) / 1000 * vh * .27;
    last = t;
    scrollTo(0, y);
    if (y < end) playing = requestAnimationFrame(step); else stop();
  };
  playing = requestAnimationFrame(step);
}));
for (const ev of ['wheel', 'touchstart', 'keydown']) addEventListener(ev, e => { if (!e.target.closest?.('[data-play]')) stop(); }, { passive: true });

if (calm || navigator.connection?.saveData) flat();
else {
  measure();
  update();
  addEventListener('scroll', ask, { passive: true });
  new ResizeObserver(() => { measure(); ask(); }).observe(document.body);
  // the picture first, then the film: the scene starts to load when the page itself is complete
  const free = l => low ? l.y < words.y - 20 : l.x > words.x - 2 || l.y < words.y - 24;       // not under the words
  const begin = async () => {
    stage = await startStage(canvas, { fail: flat, onLabel: nameTags($('.labels', film), canvas, free), onProgress: p => film.style.setProperty('--l', p) });
    if (stage) { film.classList.add('on'); measure(); update(); }
  };
  if (document.readyState === 'complete') begin(); else addEventListener('load', begin, { once: true });
}
throwsChart($('.throws'));
holds($('#holds'), { rival: true });
