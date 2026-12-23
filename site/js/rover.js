// A plain test rover with the launcher on its back, side view, true to size: millimetres, 0 0 is on the ground under the main shaft.
// The launcher's outlines are the real ones, the rover is a stand-in.
import L from './shapes-launcher.js';


export function wheels(turn = 0, cls = '') {
  const w = x => `<g transform="translate(${x} -72)"><circle r="72"/><circle r="50" fill="var(--hub,#5d5247)"/><g transform="rotate(${turn})" stroke="currentColor" stroke-width="9">${[0, 60, 120].map(a => `<path transform="rotate(${a})" d="M-50 0H50"/>`).join('')}</g><circle r="15"/></g>`;
  return `<g class="${cls}" fill="currentColor">${w(-268)}${w(-88)}${w(92)}</g>`;
}

export function launcherSVG({ gears = true, dart = false, tone = 'currentColor' } = {}) {
  const q = (k, o = 1) => `<path d="${L[k]}" fill="${tone}" fill-opacity="${o}" fill-rule="evenodd"/>`;
  return `<g transform="translate(0 -315)">${q('deck')}${q('computer')}${q('box')}${q('motorplate')}${q('side')}${q('rail')}${q('stand')}${q('wframe')}${q('sled')}${q('yoke')}`
    + (gears ? ['main', 'big_full', 'i1', 'i2', 'i3', 'drum'].map(k => { const c = L.c[k] || L.c.big; return `<path transform="translate(${c[0].toFixed(1)} ${c[1].toFixed(1)})" d="${L[k]}" fill="${tone}" fill-rule="evenodd"/>`; }).join('') : '')
    + (dart ? q('dart') : '') + '</g>';
}

export function rover(o = {}) {
  return `<g fill="currentColor"><path d="M-352-150l24-34h470l46 26v30H-352z" fill-opacity=".92"/><path d="M-268-132L-88-92 92-132" fill="none" stroke="currentColor" stroke-width="15"/>${wheels(o.turn, o.cls)}</g>`;
}

export const machine = (o = {}) => rover(o) + launcherSVG(o);
