// Things every page shares: the menu, the rover that winches itself along the top bar, figures that come to rest,
// slider fills, and the dart at the bottom of the hole.
import DART from './shapes-dart.js';
import { sheets } from './sheets.js';
import { foot } from './foot.js';

export const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
export const $ = (s, r = document) => r.querySelector(s);
export const $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x, a = 0, b = 1) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const mix = (a, b, t) => a + (b - a) * t;

// calls fn once, shortly before the element comes on the screen. Inside a frame from another address the margin only counts
// when the document itself is named as the root, which old browsers do not know.
export function whenNear(el, fn, margin = '60%') {
  const seen = es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); fn(); } }, rootMargin = `${margin} 0px`;
  let io;
  try { io = new IntersectionObserver(seen, { root: document, rootMargin }); } catch { io = new IntersectionObserver(seen, { rootMargin }); }
  io.observe(el);
}
// films in the text play while they are on the screen, silently, unless less motion is wanted
// (and unless data are to be saved). Before that not even their picture is loaded.
const still = calm || navigator.connection?.saveData;
// a very slow line, or somebody who saves data: big things load only when they are asked for
export const thin = navigator.connection?.saveData || /2g|3g/.test(navigator.connection?.effectiveType || '');
const phone = matchMedia('(max-width:640px)').matches;
document.querySelectorAll('video[data-play]').forEach(v => {
  if (phone && v.dataset.tall) {                                     // the tall version of a film, where there is one
    v.querySelector('source').src = v.dataset.tall; v.dataset.poster = v.dataset.tallPoster; v.width = 720; v.height = 1280; v.load();
  }
  whenNear(v, () => { if (v.dataset.poster) v.poster = v.dataset.poster; });
  if (still || v.dataset.play === 'ask') return;
  let held = false, ours = false;                                    // somebody who pressed pause keeps it paused, also after scrolling away and back
  v.addEventListener('pause', () => { if (!ours && !v.ended) held = true; ours = false; });
  v.addEventListener('play', () => { held = false; });
  new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { if (!held && !v.ended) v.play().catch(() => {}); } else if (!v.paused) { ours = true; v.pause(); }
  }), { threshold: .4 }).observe(v);
});
// the loop behind a page's head lies over the picture and shows itself once it runs
const ready = fn => document.readyState === 'complete' ? fn() : addEventListener('load', fn, { once: true });      // the picture and the words first, then the film
// the grain of the soil is decoration and weighs as much as a big picture: the bands have their colour at once, the grain comes when the page is there
ready(() => document.documentElement.classList.add('grainy'));
// a picture further down starts to load two screens before it is reached, so that on a slow line it is not an empty box when it gets there
document.querySelectorAll('img[loading="lazy"]').forEach(i => whenNear(i, () => { i.loading = 'eager'; }, '250%'));
if (!still) ready(() => document.querySelectorAll('video[data-src]').forEach(v => {
  if ('wide' in v.dataset && innerWidth <= 640) return;
  const hush = v.parentElement.querySelector('.hush');
  let held = false;
  v.addEventListener('playing', () => { v.classList.add('on'); hush.hidden = false; }, { once: true });
  // a film that does not run in a circle ends on the picture that lies under it: it rests there for a while, fades out and starts again
  if ('once' in v.dataset) v.addEventListener('ended', () => setTimeout(() => {
    v.classList.remove('on');
    setTimeout(() => { v.currentTime = 0; if (!held) v.play().then(() => v.classList.add('on')).catch(() => {}); }, 900);
  }, 4500));
  hush.addEventListener('click', () => { held = !held; hush.textContent = held ? 'Play' : 'Pause'; held ? v.pause() : v.play(); });
  new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return v.pause();
    if (!v.src) v.src = v.dataset.small && innerWidth * devicePixelRatio < 1300 ? v.dataset.small : v.dataset.src;
    if (!held && !v.ended) v.play().catch(() => {});
  })).observe(v);
}));

export function whileSeen(el, on, off) {
  const io = new IntersectionObserver(es => { for (const e of es) (e.isIntersecting ? on : off)(); });
  io.observe(el);
}

// the dart in side view. fold and leg in degrees, 49.75 = arms at work, 0 = folded
export function dartSVG({ arm = 49.75, leg = 0, body = 'currentColor', skin = body, drill = body, nose = body, legc = body, armc = drill } = {}) {
  const p = DART.pivots, g = (piv, deg, inner) => `<g transform="translate(${piv[0]} ${-piv[2]}) rotate(${deg})">${inner}</g>`;
  const d = g(p.arm, arm, `<path d="${DART.drill}" fill="${drill}"/>`), folded = arm < 9;        // folded, the drill lies on the outside of the body
  return (folded ? '' : d)
    + `<path d="${DART.covers}" fill="${skin}"/><path d="${DART.nose}" fill="${nose}"/><path d="${DART.frame}" fill="${body}" fill-rule="evenodd"/>` + (folded ? d : '')
    + g(p.leg, leg, `<path d="${DART.leg}" fill="${legc}"/>`)
    + g(p.arm, arm, `<path d="${DART.arm}" fill="${armc}" stroke="${body}" stroke-width=".5"/>`);
}

{
  document.documentElement.classList.remove('nojs');
  sheets();
  const menu = $('.menu'), nav = $('.bar nav');
  if (menu) {
    menu.onclick = null;                                             // until now a line in the page did this alone
    const set = o => { nav.classList.toggle('open', o); menu.setAttribute('aria-expanded', o); menu.textContent = o ? 'Close' : 'Menu'; };
    menu.addEventListener('click', () => set(!nav.classList.contains('open')));
    addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { set(false); menu.focus(); } });
    nav.addEventListener('click', e => { if (e.target.closest('a')) set(false); });
  }

  // reading progress: a rover on a rope
  const tow = $('.tow');
  if (tow) {
    tow.innerHTML = `<div class="rope"></div>
      <svg class="rover" viewBox="0 0 38 15" fill="currentColor"><path d="M3 9.2 5 6.4h8l1.5-2.3 9.8-3.9 1 1.7L17 6.4h13l3.4 1.8v2H3z"/><circle cx="8" cy="11.6" r="3.2"/><circle cx="19" cy="11.6" r="3.2"/><circle cx="30" cy="11.6" r="3.2"/></svg>
      <svg class="dart" viewBox="-6 -26 172 86" style="transform:scaleX(-1)">${dartSVG()}</svg>`;
    let queued = false;
    const put = () => { queued = false; const h = document.documentElement.scrollHeight - innerHeight; tow.style.setProperty('--p', h > 40 ? clamp(scrollY / h).toFixed(4) : 0); };
    const ask = () => { if (!queued) { queued = true; requestAnimationFrame(put); } };
    addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask); put();
  }

  // the filled part of a slider
  const fill = e => e.style.setProperty('--q', (e.value - e.min) / (e.max - e.min) * 100 + '%');
  addEventListener('input', e => { if (e.target.type === 'range') fill(e.target); });
  $$('input[type=range]').forEach(fill);
  window.addEventListener('refill', () => $$('input[type=range]').forEach(fill));

  // sideways strips: buttons
  $$('.arrows').forEach(a => {
    const s = document.getElementById(a.dataset.for);
    a.addEventListener('click', e => { const b = e.target.closest('button'); if (b) s.scrollBy({ left: (b.dataset.d === 'back' ? -1 : 1) * (s.firstElementChild.offsetWidth + 24), behavior: calm ? 'auto' : 'smooth' }); });
  });

  const hole = $('.hole');
  if (hole) foot(hole, dartSVG);
}
