// The paper sheets, opened inside the page: #sheet-test-day-card shows that sheet over whatever page is open.
// On a wide screen the pages stand side by side (buttons, arrow keys), on a phone one under the other. A tap zooms.
// The pictures come out of src/build.py and load only once a sheet is opened.
import SHEETS from './data-sheets.js';
const STACK = 4;                                                          // pages in one picture, the same number as in src/build.py

export function sheets() {
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, wide = matchMedia('(min-width:801px)');
  let box = null, strip, zoom, big, name = '', at = 0, zoomed = false, y = 0;
  const q = s => box.querySelector(s), leaves = () => [...strip.children];
  const wanted = () => { const m = location.hash.match(/^#sheet-([\w-]+)$/); return m && SHEETS[m[1]] ? m[1] : ''; };
  const file = i => `papers/${name}-${String(Math.floor(i / STACK) + 1).padStart(2, '0')}.webp`;
  const many = i => Math.min(STACK, SHEETS[name].pages.length - Math.floor(i / STACK) * STACK);      // how many pages its picture holds
  const frame = ([w, h], i) => `--r:${(w / h).toFixed(4)};--n:${many(i)};--k:${i % STACK}`;

  const make = () => {
    box = document.createElement('dialog');
    box.className = 'sheets';
    box.setAttribute('aria-labelledby', 'sheet-title');
    box.innerHTML = `<div class="sheetbar"><h2 id="sheet-title"></h2><p aria-live="polite"></p>
      <div><button class="btn line sheet-prev" type="button">Back</button><button class="btn line sheet-next" type="button">Next</button><button class="btn hot sheet-shut" type="button">Close</button></div></div>
      <div class="sheetrow" tabindex="-1"></div><div class="sheetzoom" tabindex="-1" hidden><span class="leafpic"><img alt=""></span></div>`;
    document.body.append(box);
    strip = q('.sheetrow'); zoom = q('.sheetzoom'); big = q('.sheetzoom img');
    q('.sheet-shut').addEventListener('click', () => box.close());
    q('.sheet-prev').addEventListener('click', () => go(at - 1));
    q('.sheet-next').addEventListener('click', () => go(at + 1));
    let queued = false;
    strip.addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; look(); }); } }, { passive: true });
    strip.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      const i = leaves().indexOf(b.parentElement), r = b.getBoundingClientRect();
      if (wide.matches && i !== at) return go(i);
      grow(i, e.detail ? (e.clientX - r.left) / r.width : .5, e.detail ? (e.clientY - r.top) / r.height : 0);
    });
    zoom.addEventListener('click', shrink);
    document.addEventListener('keydown', e => {                             // the whole page listens: a click beside the sheet must not make the keys dead
      if (!name) return;
      const to = { ArrowRight: at + 1, PageDown: at + 1, ArrowLeft: at - 1, PageUp: at - 1, Home: 0, End: SHEETS[name].pages.length - 1 }[e.key];
      if (to === undefined || e.altKey || e.ctrlKey || e.metaKey || (!wide.matches && !zoomed && !e.key.startsWith('Arrow'))) return;
      if (zoomed && e.key.startsWith('Page')) return;                    // inside a big page these keys scroll
      e.preventDefault(); go(to);
    });
    box.addEventListener('cancel', e => { if (zoomed) { e.preventDefault(); shrink(); } });       // Esc: first out of the zoom, then out of the sheet
    box.addEventListener('close', () => {
      strip.innerHTML = ''; big.removeAttribute('src'); name = ''; zoomed = false; zoom.hidden = true;
      if (wanted()) location.replace(location.href.split('#')[0] + '#papers');                   // a plain name that is nowhere on the page: nothing jumps
      scrollTo({ top: y, behavior: 'instant' });
    });
  };

  const tell = () => {
    const n = SHEETS[name].pages.length;
    q('p').textContent = n > 1 ? `Page ${at + 1} of ${n}` : 'One page';
    q('.sheet-prev').hidden = q('.sheet-next').hidden = n < 2;
    q('.sheet-prev').ariaDisabled = !at; q('.sheet-next').ariaDisabled = at === n - 1;     // not "disabled": that would throw the focus away
    leaves().forEach((l, i) => l.classList.toggle('now', i === at));
  };
  // which page is in the middle of the window
  const look = () => {
    if (!name || zoomed) return;
    const s = strip.getBoundingClientRect(), side = wide.matches, line = s.top + s.height * .25;
    const far = r => side ? Math.abs((r.left + r.right) / 2 - (s.left + s.right) / 2) : Math.max(r.top - line, line - r.bottom, 0);
    const d = leaves().map(l => far(l.getBoundingClientRect()));
    const i = !side && strip.scrollTop > 4 && strip.scrollTop + strip.clientHeight > strip.scrollHeight - 4 ? d.length - 1 : d.indexOf(Math.min(...d));
    if (i !== at) { at = i; tell(); }
  };
  const place = (i, how) => {
    const l = leaves()[i];
    strip.scrollTo(wide.matches ? { left: l.offsetLeft + l.offsetWidth / 2 - strip.clientWidth / 2, behavior: how } : { top: l.offsetTop - 12, behavior: how });
  };
  const go = i => {
    if (i < 0 || i >= SHEETS[name].pages.length) return;
    if (zoomed) { at = i; tell(); picture(); zoom.scrollTo(0, 0); place(i, 'instant'); } else place(i, calm || Math.abs(i - at) > 2 ? 'instant' : 'smooth');
  };
  const picture = () => {
    big.parentElement.style = frame(SHEETS[name].pages[at], at);
    big.src = file(at); big.alt = `Page ${at + 1}, large`;
  };
  const grow = (i, x, z) => {                                             // the place under the finger stays under the finger
    at = i; zoomed = true; zoom.hidden = false; tell(); picture();
    zoom.scrollTo(x * zoom.scrollWidth - zoom.clientWidth / 2, z * zoom.scrollHeight - zoom.clientHeight / 2);
    zoom.focus({ preventScroll: true });
  };
  const shrink = () => { zoomed = false; zoom.hidden = true; leaves()[at].firstElementChild.focus({ preventScroll: true }); };

  const open = n => {
    if (!box) make();
    if (!box.open) y = scrollY;
    name = n; at = 0; zoomed = false; zoom.hidden = true;
    const s = SHEETS[n];
    q('h2').textContent = s.title;
    strip.innerHTML = s.pages.map(([w, h], i) => `<div class="sheetleaf" style="${frame([w, h], i)}"><button type="button"><span class="leafpic"><img src="${file(i)}" loading="lazy" decoding="async" alt="${s.title}, page ${i + 1} of ${s.pages.length}. Zoom in"></span></button></div>`).join('');
    if (!box.open) box.showModal();
    strip.scrollTo(0, 0); place(0, 'instant'); tell();
    q('.sheet-shut').focus({ preventScroll: true });
  };
  const follow = () => { const n = wanted(); if (n) { if (n !== name) open(n); } else if (box?.open) box.close(); };
  // by hand, so that it also works where the page has another base address
  document.addEventListener('click', e => { const a = e.target.closest('a[href^="#sheet-"]'); if (a) { e.preventDefault(); y = scrollY; location.hash = a.hash; follow(); } });
  addEventListener('hashchange', follow);
  addEventListener('resize', () => { if (name && !zoomed) place(at, 'instant'); });
  follow();
}
