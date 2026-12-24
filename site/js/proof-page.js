// The old darts, all to the same scale, drills down as if at work.
import DART from './shapes-dart.js';
import { $ } from './site.js';
import { holds } from './holds.js';

holds($('#holds'), { rival: true });

const story = {
  v29: ['Version 29, November', 'A kick leg planted a third drill ahead of the nose. The dart could not lie on its belly by itself, and the drills had to sweep sideways through the soil. By our sums no small motor can do that.'],
  v32: ['Version 32', 'The motors moved into thick, hollow drills. So thick that they might never have unscrewed again.'],
  v33: ['Version 33', 'Slim, pointed drills. Still no way to stand up after a landing on the back.'],
  v34: ['Version 34', 'The long leg arrived, and one motor fell away. But the tips pointed forward, so by our sums the pull would have folded the arms shut: about 0.9 N m against a motor that gives 0.21.'],
  v35: ['Version 35', 'The arms turned round, tips back like a tent peg. The most important step of all. The shell of two halves still carried the load.'],
  v36: ['Version 36, December', 'One frame for all forces, longer stops. The first one printed at full size. It showed nine things that felt wrong in the hand.'],
  v37: ['Version 37, now', 'All nine answered in the drawing, not yet proven on a print. The rope runs round a post, five screws hold everything. The plastic test build is printed, but not put together yet.'],
};
$('#old').insertAdjacentHTML('afterbegin', Object.entries(story).map(([k, [h, t]]) => {
  const v = DART.hist[k];
  return `<figure><svg viewBox="-92 -44 292 144" class="draw" role="img" aria-label="${h}, side view"><path d="M-92 21.5H200V100H-92Z" fill="var(--loam)"/><g fill="#1d1713"><path d="${v.body}"/></g><path d="${v.leg}" fill="#8a7a69"/><path d="${v.drills}" fill="var(--mark)"/><path d="${v.arms}" fill="#5d4a3c"/></svg><figcaption><h3>${h}</h3><p>${t}</p></figcaption></figure>`;
}).join(''));
// the window would stay with the two launchers that were there first: back to the oldest dart
requestAnimationFrame(() => $('#old').scrollTo({ left: 0, behavior: 'instant' }));
