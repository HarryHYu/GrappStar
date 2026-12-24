// The close-up of one machine: turn it, take it apart, tap a part or its name. The names are in the page itself (build.py).
import { $, $$, calm, clamp, thin, whenNear } from './site.js';
import { startStage } from './stage-loader.js';

export async function bench(root, mode) {
  const canvas = $('canvas.gl', root), box = $('.labels', root), pick = $('.pick', root), told = $('.told', root), slider = $('input[type=range]', root), more = $('.more', root);
  const names = $$('button[data-id]', pick), main = names.filter(b => !b.hidden).map(b => b.dataset.id), idle = told.innerHTML, moreText = more.textContent;
  let held = null, stage = null, all = false;

  const show = () => {
    names.forEach(b => { b.hidden = !(all || main.includes(b.dataset.id) || b.dataset.id === held); b.setAttribute('aria-pressed', b.dataset.id === held); });
    more.setAttribute('aria-expanded', all);
    more.textContent = all ? 'Main parts only' : moreText;
  };
  const hold = id => {
    held = id;
    stage?.highlight(id);
    show();
    const b = names.find(q => q.dataset.id === id);
    told.innerHTML = b ? `<b>${b.textContent}.</b> ${b.dataset.what}` : idle;
    // the name comes into sight in its row or list; the page itself stays where it is
    if (b) pick.scrollTo({ left: b.offsetLeft - (pick.clientWidth - b.offsetWidth) / 2, top: b.offsetTop - (pick.clientHeight - b.offsetHeight) / 2, behavior: calm ? 'auto' : 'smooth' });
    tags();
  };
  // the row of names goes on to the right: an arrow says so until its end is reached
  const edge = () => pick.classList.toggle('end', pick.scrollLeft + pick.clientWidth > pick.scrollWidth - 8);
  pick.addEventListener('scroll', edge, { passive: true }); new ResizeObserver(edge).observe(pick); edge();
  pick.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b === more) { all = !all; show(); tags(); } else hold(held === b.dataset.id ? null : b.dataset.id);
  });

  // The names on the picture stand in two columns beside the machine, each with a thin line to its part, so that they cover nothing.
  const lines = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), tag = new Map();
  box.append(lines);
  let list = [], run = 0;
  const tags = (now = list) => { list = now; if (!run) run = requestAnimationFrame(place); };
  const place = () => {
    run = 0;
    const w = box.clientWidth, h = box.clientHeight, slim = w < 640;
    const seen = list.filter(l => l.visible && (held ? l.id === held : !slim && +slider.value > .35 && (all || main.includes(l.id))));
    const x0 = Math.min(...seen.map(l => l.x)), x1 = Math.max(...seen.map(l => l.x)), mid = (x0 + x1) / 2;
    for (const l of seen) {
      let t = tag.get(l.id);
      if (!t) { t = { el: document.createElement('span'), y: null, side: 0 }; t.el.textContent = l.text; box.append(t.el); tag.set(l.id, t); t.w = t.el.offsetWidth; }
      if (!t.side || (l.x - mid) * t.side < -36) t.side = l.x < mid ? -1 : 1;       // it changes its column only when the part is clearly on the other side
      if (held) t.side = l.x + 34 + t.w > w - 10 ? -1 : 1;
      t.l = l;
    }
    let moving = false, d = '';
    for (const side of [-1, 1]) {
      const col = seen.map(l => tag.get(l.id)).filter(t => t.side === side).sort((a, b) => a.l.y - b.l.y), gap = 34, top = 24, foot = h - (slim ? 84 : 40);
      let y = top;
      col.forEach(t => { t.to = y = Math.max(y, held ? t.l.y - 46 : t.l.y); y += gap; });
      for (let i = col.length - 1, lim = foot; i >= 0; i--, lim -= gap) col[i].to = Math.min(col[i].to, lim);
      for (const t of col) {
        t.y = t.y === null || calm ? t.to : t.y + (t.to - t.y) * .22;
        if (Math.abs(t.to - t.y) > .5) moving = true; else t.y = t.to;
        const edge = held ? t.l.x + side * 34 : side < 0 ? x0 - 54 : x1 + 54, x = clamp(side < 0 ? edge - t.w : edge, 10, w - t.w - 10);
        t.el.style.transform = `translate(${x.toFixed(1)}px,${(t.y - 14).toFixed(1)}px)`;
        const a = side < 0 ? x + t.w : x;
        d += `M${a.toFixed(1)} ${t.y.toFixed(1)}h${side * -10}L${t.l.x.toFixed(1)} ${t.l.y.toFixed(1)}m-2.500 0a2.500 2.500 0 1 0 5 0a2.500 2.500 0 1 0-5 0`;
      }
    }
    for (const [id, t] of tag) { const on = seen.some(l => l.id === id); t.el.classList.toggle('on', on); if (!on) t.y = null; }
    lines.innerHTML = `<path d="${d}"/>`;
    if (moving) run = requestAnimationFrame(place);
  };

  // without 3D: a film of the machine turning, and the names still work
  const fail = () => {
    root.classList.add('off');
    const img = $('.poster', root), v = document.createElement('video');
    Object.assign(v, { preload: calm || thin ? 'none' : 'auto', autoplay: !calm && !thin, src: img.dataset.film, muted: true, loop: true, playsInline: true, controls: true, poster: img.src, className: 'poster' });
    v.setAttribute('aria-label', img.alt + ', turning');
    v.addEventListener('error', () => v.replaceWith(img), { once: true });
    img.replaceWith(v);
    slider.parentElement.hidden = true;
    told.textContent = 'A film instead of the 3D model, because this browser cannot show it. The names still say what each part does.';
  };

  // the 3D model is 4 MB: it loads when it comes on the screen, on a very slow line when somebody touches it
  let asked = false;
  await new Promise(ok => {
    const go = () => { asked = true; ok(); };
    if (thin) for (const ev of ['pointerdown', 'click', 'input']) root.addEventListener(ev, go, { once: true });
    else whenNear(root, ok, matchMedia('(pointer:coarse)').matches ? '-40%' : '-12%');         // on a phone not before somebody scrolls to it
  });
  let first = told.innerHTML;
  const wait = p => { if (!asked || told.innerHTML !== first) return; told.textContent = `The 3D model is loading: ${Math.round(p * 100)} %`; first = told.innerHTML; };
  stage = await startStage(canvas, { fail, onLabel: tags, theme: 'studio', onProgress: wait });
  if (stage && asked && told.innerHTML === first) told.innerHTML = idle;
  if (!stage) return null;
  stage.mode(mode);
  stage.orbit(true);
  canvas.style.touchAction = 'pan-y';                 // a finger that moves sideways turns the machine, up and down still scrolls the page
  const open = () => { stage.explode(+slider.value); root.classList.toggle('apart', +slider.value > .25); tags(); };
  open();
  if (held) stage.highlight(held);
  root.classList.add('on');
  slider.addEventListener('input', open);

  // a tap on the machine picks the part under the finger, and lets it go when nothing is there
  let from = null;
  canvas.addEventListener('pointerdown', e => { from = e.isPrimary ? [e.clientX, e.clientY, e.timeStamp] : null; });
  canvas.addEventListener('pointerup', e => {
    if (!from || Math.hypot(e.clientX - from[0], e.clientY - from[1]) > 7 || e.timeStamp - from[2] > 600) return;
    const r = canvas.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
    let id = null;
    if (stage.pick) id = stage.pick(x, y);
    else { let best = 60; for (const l of list) { const q = Math.hypot(l.x - x, l.y - y); if (l.visible && q < best) { best = q; id = l.id; } } }
    hold(id && names.some(b => b.dataset.id === id) && id !== held ? id : null);
  });
  return stage;
}
