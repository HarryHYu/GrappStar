// What the ground should hold: a hollow bar for the likely range, a tick for the best guess. A measured value is solid.
// The numbers come from the project's own soil sums for the present dart. None of ours is measured.
import { SOILS } from './physics.js';

export const kg = n => { const k = n / 9.81; return k < .75 ? 'half a kilogram' : (k < 3 ? k.toFixed(1) : Math.round(k)) + ' kg'; };

export function holds(root, { max = 78.48, rival = false, keys = ['loam', 'bed', 'damp', 'sand'] } = {}) {
  const pc = n => (n / max * 100).toFixed(2) + '%';
  const row = ([name, lo, best, hi]) => `<div class="hrow"><b>${name}</b><div class="lane"><i class="range" style="left:${pc(lo)};width:${pc(hi - lo)}"></i><i class="tick" style="left:${pc(best)}"></i><span class="say2" style="left:${pc(hi)}">about ${kg(best)}, ${lo} to ${hi} N</span></div></div>`;
  root.innerHTML = keys.map(k => row([SOILS[k].name, SOILS[k].lo, SOILS[k].hold, SOILS[k].hi])).join('')
    + (rival ? `<div class="hrow rival"><b>Not ours: a thrown plough of the same mass in dry beach sand, measured by its makers after 60 cm of dragging</b><div class="lane"><i class="dot" style="left:${pc(75)}"></i><span class="say2 left" style="right:calc(${(100 - 75 / max * 100).toFixed(2)}% + 24px)">7.6 kg on average, measured</span></div></div>` : '')
    + `<div class="hrow axis" aria-hidden="true"><b></b><div class="lane">${[0, 2, 4, 6, 8].filter(k => k * 9.81 <= max + 1).map(k => `<span style="left:${pc(k * 9.81)}">${k}${k === 8 ? ' kg' : ''}</span>`).join('')}</div></div>`;
}

// The same picture for any other list: [name, lowest, best guess, highest] in newtons, all calculated.
export function bars(root, list, { max, ticks }) {
  const pc = n => (n / max * 100).toFixed(2) + '%';
  root.innerHTML = list.map(([name, lo, best, hi]) => `<div class="hrow"><b>${name}</b><div class="lane"><i class="range" style="left:${pc(lo)};width:${pc(hi - lo)}"></i><i class="tick" style="left:${pc(best)}"></i></div><span class="n">about ${best} N${lo === hi ? '' : `, likely ${lo} to ${hi}`}</span></div>`).join('')
    + `<div class="hrow axis" aria-hidden="true"><b></b><div class="lane">${ticks.map((k, i) => `<span style="left:${pc(k)}">${k}${i === ticks.length - 1 ? ' N' : ''}</span>`).join('')}</div></div>`;
}
