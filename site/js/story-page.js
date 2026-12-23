// The dart in the middle changes from version to version while the text goes by. Without a script, or when less motion
// is wanted, every step keeps its own picture and nothing here is needed.
import { $, $$, calm } from './site.js';

const box = $('.story');
if (box && !calm && 'IntersectionObserver' in window) {
  box.classList.add('live');
  const view = $('.view', box), imgs = $$('img', view), buttons = $$('[data-pick]', box), name = $('.name', box);
  const show = v => {
    for (const i of imgs) {
      const on = i.dataset.v === v;
      if (on && !i.src) i.src = i.dataset.src;
      i.classList.toggle('on', on);
    }
    buttons.forEach(b => b.setAttribute('aria-pressed', b.dataset.pick === v));
    name.textContent = `Version ${v}`;
    view.setAttribute('aria-label', `The dart, version ${v}`);
  };
  buttons.forEach(b => b.addEventListener('click', () => show(b.dataset.pick)));
  const steps = $$('.told li[data-v]', box);
  // the step that is at the reading line, three quarters down the window, gives the picture
  let now = null, queued = false;
  const read = () => {
    queued = false;
    let at = steps[0];
    for (const s of steps) if (s.getBoundingClientRect().top < innerHeight * .72) at = s;
    if (at !== now) { now = at; show(at.dataset.v); }
  };
  const ask = () => { if (!queued) { queued = true; requestAnimationFrame(read); } };
  addEventListener('scroll', ask, { passive: true });
  addEventListener('resize', ask);
  read();
  // all nine are small: fetch them once the story is near
  setTimeout(() => imgs.forEach(i => { if (!i.src) i.src = i.dataset.src; }), 1500);
}
