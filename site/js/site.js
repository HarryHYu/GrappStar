// Things every page shares: the menu, the rover that winches itself along the top bar, figures that come to rest,
// slider fills, and the dart at the bottom of the hole.
import DART from './shapes-dart.js';
import { sheets } from './sheets.js';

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
document.querySelectorAll('video[data-play]').forEach(v => {
  whenNear(v, () => { if (v.dataset.poster) v.poster = v.dataset.poster; });
  if (!still) new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? v.ended || v.play().catch(() => {}) : v.pause()), { threshold: .4 }).observe(v);
});
// the loop behind a page's head lies over the picture and shows itself once it runs
if (!still) document.querySelectorAll('video[data-src]').forEach(v => {
  const hush = v.parentElement.querySelector('.hush');
  let held = false;
  v.addEventListener('playing', () => { v.classList.add('on'); hush.hidden = false; }, { once: true });
  hush.addEventListener('click', () => { held = !held; hush.textContent = held ? 'Play' : 'Pause'; held ? v.pause() : v.play(); });
  new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return v.pause();
    if (!v.src) v.src = v.dataset.small && innerWidth * devicePixelRatio < 1300 ? v.dataset.small : v.dataset.src;
    if (!held) v.play().catch(() => {});
  })).observe(v);
});

export function whileSeen(el, on, off) {
  const io = new IntersectionObserver(es => { for (const e of es) (e.isIntersecting ? on : off)(); });
  io.observe(el);
}

// the dart in side view. fold and leg in degrees, 49.75 = arms at work, 0 = folded
export function dartSVG({ arm = 49.75, leg = 0, body = 'currentColor', skin = body, drill = body, nose = body, legc = body, armc = drill } = {}) {
  const p = DART.pivots, g = (piv, deg, inner) => `<g transform="translate(${piv[0]} ${-piv[2]}) rotate(${deg})">${inner}</g>`;
  return g(p.arm, arm, `<path d="${DART.drill}" fill="${drill}"/>`)
    + `<path d="${DART.covers}" fill="${skin}"/><path d="${DART.nose}" fill="${nose}"/><path d="${DART.frame}" fill="${body}" fill-rule="evenodd"/>`
    + g(p.leg, leg, `<path d="${DART.leg}" fill="${legc}"/>`)
    + g(p.arm, arm, `<path d="${DART.arm}" fill="${armc}" stroke="${body}" stroke-width=".5"/>`);
}

{
  document.documentElement.classList.remove('nojs');
  sheets();
  const menu = $('.menu'), nav = $('.bar nav');
  if (menu) {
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

  // figures run up once and settle
  const roll = el => {
    const end = el.textContent, m = end.match(/^([^\d]*)([\d,]+(?:\.\d+)?)(.*)$/s); if (!m) return;
    const dec = (m[2].split('.')[1] || '').length, val = +m[2].replace(/,/g, ''), t0 = performance.now(), len = 1100;
    el.style.minWidth = el.offsetWidth + 'px'; el.style.display = 'inline-block';
    const step = now => {
      const t = clamp((now - t0) / len), s = 1 - Math.exp(-5.2 * t) * Math.cos(5.4 * t) * (1 - t);
      el.textContent = t < 1 ? m[1] + (val * s).toLocaleString('en-AU', { minimumFractionDigits: dec, maximumFractionDigits: dec }) + m[3] : end;
      if (t < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };
  if (!calm) {
    const io = new IntersectionObserver(es => { for (const e of es) if (e.isIntersecting) { io.unobserve(e.target); roll(e.target); } }, { threshold: .8 });
    $$('[data-roll]').forEach(e => io.observe(e));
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

  // foot of the page: the dart holds the rope, true shape, drills in the ground
  const hole = $('.hole');
  if (hole) {
    const put = () => {
      const w = hole.clientWidth, h = hole.clientHeight, narrow = w < 700, k = narrow ? w / 330 : Math.min(w / 640, h / 96);
      const gx = narrow ? w * .2 : w * .5, gy = h - 58 * k, tx = gx + 156 * k, ty = gy - 21 * k, y = (x, a) => gy + Math.sin(x / w * 9) * a * k;
      const top = Array.from({ length: 41 }, (_, i) => { const x = i / 40 * w; return `${x.toFixed(0)} ${(x > gx - 9 * k && x < gx + 175 * k ? gy : y(x, 1.4) + (i % 3) * .6).toFixed(1)}`; }).join('L');
      hole.innerHTML = `<svg width="${w}" height="${h}" aria-hidden="true">
        <path d="M${w + 5} ${gy - (narrow ? 60 : 88) * k}L${tx} ${ty + 2 * k}" stroke="var(--rope)" stroke-width="${Math.max(2.5, 1.3 * k)}"/>
        <path d="M0 ${h}V${gy}L${top}V${h}Z" fill="var(--loam)"/>
        <g transform="translate(${gx} ${ty}) scale(${k})">${dartSVG({ body: 'var(--machine)', skin: 'color-mix(in srgb,var(--machine) 86%,#6b5b4c)', drill: '#c9b69c', nose: 'color-mix(in srgb,var(--machine) 62%,#7a6a5b)', legc: 'color-mix(in srgb,var(--machine) 74%,#7a6a5b)', armc: 'color-mix(in srgb,var(--machine) 50%,#8a7868)' })}</g>
        <path d="M0 ${h}V${h - 9 * k}Q${w * .25} ${h - 17 * k} ${w * .5} ${h - 8 * k}T${w} ${h - 11 * k}V${h}Z" fill="var(--top)"/></svg>`;
    };
    new ResizeObserver(put).observe(hole);
  }
}
