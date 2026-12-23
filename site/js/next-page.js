// Three goals, drawn to scale: the launcher's weight in blocks of one kilogram, the depth of the drills, the height of the rope.
import DART from './shapes-dart.js';
import { $, calm, dartSVG, whileSeen } from './site.js';
import { machine, rover } from './rover.js';

const block = (x, y, on) => `<rect x="${x}" y="${y}" width="56" height="56" rx="4" fill="${on ? '#d3bfa6' : 'none'}" stroke="#d3bfa6" stroke-width="2"/>`;
$('#g-mass').innerHTML = `<g>${[0, 1, 2, 3, 4, 5].map(i => block(4 + (i % 3) * 64, 146 - Math.floor(i / 3) * 64, false)).join('')}${[0, 1].map(i => block(340 + i * 64, 146, false)).join('')}</g>
  <path d="M0 204H560" stroke="#8a7a69" stroke-width="2"/><g font-size="17" color="#d3bfa6"><text x="4" y="230">today, about 6 kg</text><text x="340" y="230">goal, 2 kg</text></g>`;
const p = DART.pivots.arm, up = 21 + p[2], long = d => (d + up) / Math.sin(49.75 * Math.PI / 180), first = long(46.5) - 20;
const one = (x, depth, goal) => `<g transform="translate(${x} 60)"><g transform="translate(${p[0]} ${-p[2]}) rotate(49.75)"><g transform="translate(20 0) scale(${((long(depth) - 20) / first).toFixed(3)} 1) translate(-20 0)"><path d="${DART.drill}" fill="${goal ? 'var(--rope)' : '#d3bfa6'}"/></g></g>
  ${dartSVG({ arm: 49.75, body: '#e9dcc6', skin: '#5a4c40', nose: '#6b5e52', legc: '#8d7f70', drill: 'none', armc: '#b8a68f' })}
  <text class="d deep" x="0" y="194" font-size="30">${depth === 46.5 ? '38 N' : depth === 93 ? '76 N' : '138 N'}</text><text x="0" y="218" font-size="16">${Math.floor(depth)} mm${goal ? ' deep' : ', today'}</text></g>`;
$('#g-deep').innerHTML = `<path d="M0 81H560V270H0Z" fill="#3b2a20"/><g color="#f7ead7">${one(4, 46.5, false)}${one(178, 93, true)}${one(356, 140, true)}</g>`;

const lean = 17 * Math.PI / 180, nx = 92 + 140 * Math.cos(lean) + 553 * Math.sin(lean), ny = 140 * Math.sin(lean) - 553 * Math.cos(lean);
$('#g-low').innerHTML = `<path d="M-400 0H1040V70H-400Z" fill="#3b2a20"/><g opacity=".22">${machine()}</g><g class="lean">${machine()}</g>
  <path class="rp" d="M${nx.toFixed(0)} ${ny.toFixed(0)}L842 -24" stroke="var(--rope)" stroke-width="7"/><g transform="translate(1000 -21) scale(-1 1)">${dartSVG({ arm: 49.75, body: '#e9dcc6', skin: '#5a4c40', nose: '#6b5e52', legc: '#8d7f70', drill: '#d3bfa6', armc: '#b8a68f' })}</g>
  <path d="M560 -553v553M540 -553h40M540 0h40" stroke="var(--bone)" stroke-width="4"/><text x="592" y="-300" font-size="44">55 cm</text>`;

// the idea: an anchor screw set before the soft ground. The rover drives into it, sinks, and winds itself back
const ahead = $('.ahead'), WIDE = 3600, bury = 95;
const ground = x => x < 2150 ? 0 : x < 2700 ? -40 * (1 - Math.cos((x - 2150) / 550 * Math.PI)) / 2 * -1 : 40;
const screw = `<path d="M-13-150h26v22h-26z" fill="var(--brass)"/><path d="M-6-130h12V258L0 292l-6-34z" fill="#4c4138"/><path d="${Array.from({ length: 9 }, (_, i) => `M-34 ${22 + i * 27}l68-15v9l-68 15z`).join('')}" fill="#4c4138"/>`;
const slim = innerWidth < 760, from = slim ? 1250 : 0;
ahead.setAttribute('viewBox', `${from} -430 ${WIDE - from} 800`);
ahead.innerHTML = `<path d="M${from} 0H2150C2350 0 2500 40 2700 40H${WIDE}V370H${from}Z" fill="var(--loam)"/><path d="M2150 0C2350 0 2500 40 2700 40H${WIDE}V370H2600C2480 200 2260 90 2150 0Z" fill="#c99f63"/>
  <path class="line" fill="none" stroke="var(--rope)" stroke-width="9"/><g transform="translate(${slim ? 1420 : 700} 0)">${screw}</g><g class="car"></g>
  <g font-size="${slim ? 70 : 52}" style="color:var(--bone)"><text x="${slim ? 1500 : 790}" y="${slim ? 250 : 200}">30 cm</text></g>`;
const car = $('.car', ahead), line = $('.line', ahead), post = slim ? 1420 : 700;
const put = (x, turn) => {
  const sink = Math.max(0, Math.min(1, (x - 2350) / 550)) * bury, y = ground(x) + sink;
  car.setAttribute('transform', `translate(${x} ${y}) rotate(${sink / bury * -5})`);
  car.innerHTML = `<g color="#171310">${rover({ turn })}<rect x="-352" y="-140" width="70" height="52" rx="6" fill="var(--brass)"/></g>`;
  line.setAttribute('d', `M${post} -139L${x - 340} ${y - 112}`);
};
// out, stuck with spinning wheels, back: 14 seconds
const START = post + 480, END = 2920;
if (calm) put(END, 0);
else {
  let t = 0, last = 0, run = 0;
  const ease = k => k * k * (3 - 2 * k), step = now => {
    t += Math.min(50, now - (last || now)) / 1000; last = now;
    const c = t % 14, out = c < 5 ? ease(c / 5) : c < 8 ? 1 : c < 13 ? 1 - ease((c - 8) / 5) : 0, x = START + (END - START) * out;
    put(x, (x / 72 + (c > 5 && c < 7.4 ? (c - 5) * 9 : 0)) * 57.3);
    run = requestAnimationFrame(step);
  };
  put(END, 0);
  whileSeen(ahead, () => { last = 0; run = requestAnimationFrame(step); }, () => cancelAnimationFrame(run));
}

// the broom handle, 1 unit = 1 mm
$('#g-stick').innerHTML = `<path d="M0 90H700V430H0Z" fill="#2a1a10"/>${[[60, 100, 35], [290, 200, 90], [520, 300, 160]].map(([x, d, n]) => `<g><path d="M${x} 0h22V${90 + d}h-22z" fill="#d8b27a"/><path d="M${x + 22} 78H${x + 130}" stroke="var(--rope)" stroke-width="4"/><path d="M${x + 124} 70l16 8-16 8z" fill="var(--rope)"/><text class="d deep big" x="${x + 40}" y="150" font-size="38">${n} N</text><text x="${x + 40}" y="180" font-size="20">${d / 10} cm</text></g>`).join('')}`;
