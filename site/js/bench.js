// The close-up of one machine: turn it, take it apart, tap a part for its name.
import { $, $$ } from './site.js';
import { startStage, nameTags } from './stage-loader.js';

export async function bench(root, mode) {
  const canvas = $('canvas.gl', root), labels = $('.labels', root), pick = $('.pick', root), told = $('.told', root);
  const slider = $('input[type=range]', root), turn = $('.turn', root);
  const idle = told.innerHTML;
  let held = null, stage = null;

  const labelsOn = nameTags(labels, canvas, l => held ? held === l.id : +slider.value > .35);
  const fail = () => {
    root.classList.add('off');
    const img = $('.poster', root); if (img.dataset.still) img.src = img.dataset.still;            // a finer picture than the one that fits the 3D view
    $('.controls', root).hidden = true;
    told.textContent = 'A picture instead of the 3D model: this browser cannot show it.';
  };

  stage = await startStage(canvas, { fail, onLabel: labelsOn, theme: 'studio', onProgress() {} });
  if (!stage) return null;
  const coarse = matchMedia('(pointer:coarse)').matches;
  stage.mode(mode);
  stage.orbit(!coarse);
  const open = () => { stage.explode(+slider.value); root.classList.toggle('apart', slider.value / slider.max > .25); };
  open();
  root.classList.add('on');
  slider.addEventListener('input', open);

  const parts = stage.parts();
  pick.innerHTML = parts.map(p => `<button type="button" data-id="${p.id}" aria-pressed="false">${p.name}</button>`).join('');
  const hold = id => {
    held = id;
    stage.highlight(id);
    $$('button', pick).forEach(b => b.setAttribute('aria-pressed', b.dataset.id === id));
    const p = parts.find(q => q.id === id);
    labelsOn();
    told.innerHTML = p ? `<b>${p.name}.</b> ${p.what}` : idle;
  };
  pick.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (b) hold(held === b.dataset.id ? null : b.dataset.id);
  });

  // on a phone a finger scrolls the page until one asks to turn the object
  if (turn && coarse) {
    let on = false;
    const put = () => {
      stage.orbit(on);
      canvas.style.touchAction = on ? 'none' : 'pan-y';
      turn.textContent = on ? 'Done turning' : 'Turn it with a finger';
    };
    turn.hidden = false;
    put();
    turn.addEventListener('click', () => { on = !on; put(); });
  }
  return stage;
}
