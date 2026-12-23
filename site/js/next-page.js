// The Next page: three goals drawn to scale, the screw anchor that is set first, and the three weekend tests.
import DART from './shapes-dart.js';
import { $, $$, calm, dartSVG, whileSeen } from './site.js';
import { machine, rover } from './rover.js';
import { bars } from './holds.js';

const block = (x, y) => `<rect x="${x}" y="${y}" width="56" height="56" rx="4" fill="none" stroke="#d3bfa6" stroke-width="2"/>`;
$('#g-mass').innerHTML = `<g>${[0, 1, 2, 3, 4, 5].map(i => block(4 + (i % 3) * 64, 146 - Math.floor(i / 3) * 64)).join('')}${[0, 1].map(i => block(340 + i * 64, 146)).join('')}</g>
  <path d="M0 204H560" stroke="#8a7a69" stroke-width="2"/><g font-size="17" color="#d3bfa6"><text x="4" y="230">today, about ${document.body.dataset.kg} kg empty</text><text x="340" y="230">goal, 2 kg</text></g>`;
const p = DART.pivots.arm, up = 21 + p[2], long = d => (d + up) / Math.sin(49.75 * Math.PI / 180), first = long(46.5) - 20;
const pale = { body: '#e9dcc6', skin: '#5a4c40', nose: '#6b5e52', legc: '#8d7f70', armc: '#b8a68f' };
const one = (x, depth, goal) => `<g transform="translate(${x} 60)"><g transform="translate(${p[0]} ${-p[2]}) rotate(49.75)"><g transform="translate(20 0) scale(${((long(depth) - 20) / first).toFixed(3)} 1) translate(-20 0)"><path d="${DART.drill}" fill="${goal ? 'var(--rope)' : '#d3bfa6'}"/></g></g>
  ${dartSVG({ arm: 49.75, drill: 'none', ...pale })}
  <text class="d deep" x="0" y="194" font-size="30">${depth === 46.5 ? '38 N' : depth === 93 ? '76 N' : '138 N'}</text><text x="0" y="218" font-size="16">${Math.floor(depth)} mm${goal ? ' deep' : ', today'}</text></g>`;
$('#g-deep').innerHTML = `<path d="M0 81H560V296H0Z" fill="#3b2a20"/><g color="#f7ead7">${one(4, 46.5, false)}${one(178, 93, true)}${one(356, 140, true)}</g>`;

const lean = 17 * Math.PI / 180, nx = 92 + 140 * Math.cos(lean) + 553 * Math.sin(lean), ny = 140 * Math.sin(lean) - 553 * Math.cos(lean);
$('#g-low').innerHTML = `<path d="M-400 0H1040V70H-400Z" fill="#3b2a20"/><g opacity=".22">${machine()}</g><g class="lean">${machine()}</g>
  <path class="rp" d="M${nx.toFixed(0)} ${ny.toFixed(0)}L842 -24" stroke="var(--rope)" stroke-width="7"/><g transform="translate(1000 -21) scale(-1 1)">${dartSVG({ arm: 49.75, drill: '#d3bfa6', ...pale })}</g>
  <path d="M560 -553v553M540 -553h40M540 0h40" stroke="var(--bone)" stroke-width="4"/><text x="592" y="-300" font-size="44">55 cm</text>`;

// The screw anchor, 1 unit = 1 mm. The rover turns it in on firm ground, pulls to test it, drives on, sinks, winds itself back.
// The screw leans 15 degrees away from the pull.
const ahead = $('.ahead'), acts = $$('.acts li'), WIDE = 3600, bury = 95;
const slim = innerWidth < 760, from = slim ? 1150 : 0, post = slim ? 1400 : 700;
const ground = x => x < 2150 ? 0 : x < 2700 ? 20 * (1 - Math.cos((x - 2150) / 550 * Math.PI)) : 40;
const ribs = Array.from({ length: 24 }, (_, i) => `M-34 ${-410 + i * 30}l68-17v10l-68 17z`).join('');
ahead.setAttribute('viewBox', `${from} -620 ${WIDE - from} 990`);
ahead.innerHTML = `<defs><clipPath id="wound"><rect x="-40" y="22" width="80" height="244"/></clipPath></defs>
  <path d="M${from} 0H2150C2350 0 2500 40 2700 40H${WIDE}V370H${from}Z" fill="var(--loam)"/><path d="M2150 0C2350 0 2500 40 2700 40H${WIDE}V370H2600C2480 200 2260 90 2150 0Z" fill="var(--drift)"/>
  <g transform="translate(${post} 0) rotate(-15)"><g class="core"><path d="M-6-20h12V264L0 298l-6-34z" fill="#4c4138"/><path d="M-15-34h30v22h-30z" fill="var(--brass)"/></g><g clip-path="url(#wound)"><path d="${ribs}" fill="#4c4138"/></g></g>
  <path class="line" fill="none" stroke="var(--rope)" stroke-width="9"/><g class="car"></g>
  <path d="M2150 0C2350 0 2500 40 2700 40H${WIDE}V370H2600C2480 200 2260 90 2150 0Z" fill="var(--drift)" fill-opacity=".8"/>
  <text class="cm" x="${post + 130}" y="${slim ? 250 : 210}" font-size="${slim ? 74 : 52}" style="color:var(--bone)">30 cm</text>`;
const car = $('.car', ahead), line = $('.line', ahead), core = $('.core', ahead), wound = $('#wound rect', ahead), cm = $('.cm', ahead);
const R15 = 15 * Math.PI / 180, HOME = post + 440, TEST = HOME + 230, END = 2950, UP = 312;

// high: how far the screw still stands out of the ground. motor: how high its motor sits on the mast.
const put = (x, turn, high, motor) => {
  const sink = Math.max(0, Math.min(1, (x - 2350) / 600)) * bury, y = ground(x) + sink, h = high + 12;
  core.setAttribute('transform', `translate(0 ${-high})`);
  wound.setAttribute('y', 22 - high);
  cm.style.opacity = 1 - high / UP;
  car.setAttribute('transform', `translate(${x} ${y}) rotate(${sink / bury * -4})`);
  car.innerHTML = `<g color="var(--machine)">${rover({ turn })}<g transform="translate(-440 0) rotate(-15)"><path d="M-30-560h9V-52h-9zM21-560h9V-52h-9z" fill="currentColor"/><path d="M-44 ${-150 - motor}h88v108h-88z" fill="var(--brass)"/></g>
    <path d="M-460-150h130v26h-130z" fill="currentColor"/><circle cx="-352" cy="-100" r="20" fill="var(--brass)"/></g>`;
  line.setAttribute('d', `M${(post - Math.sin(R15) * h).toFixed(1)} ${(-Math.cos(R15) * h).toFixed(1)}L${(x - 352).toFixed(1)} ${(y - 104).toFixed(1)}`);
};
const act = i => acts.forEach((li, k) => li.classList.toggle('on', k === i));

if (calm) put(END, 0, 0, UP);
else {
  let t = 0, last = 0, run = 0, spin = 0, was = HOME;
  const ease = (a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
  const step = now => {
    const dt = Math.min(50, now - (last || now)) / 1000;
    last = now;
    t = (t + dt) % 20;
    const high = UP * (1 - Math.min(1, t / 4)), motor = t < 4 ? high : UP * ease(4.1, 5);
    const x = HOME + (TEST - HOME) * ease(4.6, 5.6) + (END - TEST) * (ease(7.2, 11.4) - ease(13.6, 18.6));
    spin += t > 11.2 && t < 13.2 ? dt * 9 : (x - was) / 72;          // stuck: the wheels turn, the rover does not
    was = x;
    put(x, spin * 57.3, high, motor);
    line.style.strokeWidth = t > 5.8 && t < 7 ? 9 + 5 * Math.sin((t - 5.8) / 1.2 * Math.PI) : 9;
    act(t < 4.4 ? 0 : t < 7.2 ? 1 : t < 11.2 ? 2 : t < 13.6 ? 3 : 4);
    run = requestAnimationFrame(step);
  };
  put(HOME, 0, UP, UP);
  whileSeen(ahead, () => { last = 0; run = requestAnimationFrame(step); }, () => cancelAnimationFrame(run));
}

// what the 30 cm screw with 30 mm thread should hold, from docs/next_version/numbers.json, hold_c6_narrow: lowest, best guess, highest, in newtons
bars($('#g-screw'), [['Settled garden soil', 87, 250, 660], ['Damp sand', 57, 125, 335], ['Freshly dug bed', 44, 110, 265], ['Dry sand', 33, 77, 215]], { max: 700, ticks: [0, 200, 400, 600] });

// three weekend tests: the sticks are 20 mm thick and drawn at 2 units = 1 mm, the screw at 1 unit = 1 mm
const soil = `<defs><linearGradient id="down" x2="0" y2="1"><stop offset=".45" stop-color="#2a1a10"/><stop offset="1" stop-color="#2a1a10" stop-opacity="0"/></linearGradient></defs><path d="M0 92l38-3 24 2 61-3 18 3 77-1 30 2 52-4 26 3 90 0 22-3 47 3 63-2 19 3 58-2 75 1V430H0Z" fill="url(#down)"/>`;
const pull = (x, y, to) => `<path d="M${x} ${y}H${to}" stroke="var(--rope)" stroke-width="4"/><path d="M${to - 6} ${y - 8}l16 8-16 8z" fill="var(--rope)"/>`;
$('#g-stick').innerHTML = soil + [[30, 5, 34], [262, 10, 91], [494, 15, 165]].map(([x, d, n]) => `<g><path d="M${x} 0h40V${90 + d * 20}h-40z" fill="#d8b27a"/>${pull(x + 40, 80, x + 150)}<text class="d deep big" x="${x + 56}" y="150" font-size="38">${n} N</text><text x="${x + 56}" y="${slim ? 192 : 180}" font-size="20">${d} cm</text></g>`).join('');

const bottle = x => `<path d="M${x} 6l7-14v-9h12v9l7 14v52h-26z" fill="#9fb4bf"/><path d="M${x + 6}-22h14v6h-14z" fill="var(--rope)"/>`;
const flight = Array.from({ length: 8 }, (_, i) => `M-38 ${120 + i * 26}l76-15v8l-76 15z`).join('');
$('#g-turn').innerHTML = `${soil}<g transform="translate(150 0)"><path d="M-8 58h16V318L0 344l-8-26z" fill="var(--rope)"/><path d="${flight}" fill="var(--rope)"/>
  <path d="M-46 58h92v10h-92z" fill="#d8b27a"/>${bottle(-34)}${bottle(8)}<path d="M8 72h102v11H8z" fill="#d3bfa6"/></g>${pull(258, 77, 378)}
  <g font-size="20"><text x="215" y="52">10 cm lever</text><text x="402" y="84">scale</text><text x="215" y="230">25 cm screw</text></g>`;

// the plough: it lies on the ground, is dragged to the left and goes down as it goes
const share = (x, y, a, o) => `<path d="M0 0L36-54L142-114L168-80Z" transform="translate(${x} ${y}) rotate(${a})" fill="var(--rope)" opacity="${o}"/>`;
$('#g-plough').innerHTML = `${soil}<path d="M520 88Q400 120 250 330" fill="none" stroke="#d3bfa6" stroke-width="2.500" stroke-dasharray="7 8"/>${share(508, 86, 27, .3)}${share(392, 176, 14, .55)}
  <path d="M345 246L262 92L120 84" fill="none" stroke="#d3bfa6" stroke-width="10" stroke-linejoin="round"/>${share(250, 330, 0, 1)}
  <path d="M120 84H34" stroke="var(--rope)" stroke-width="4"/><path d="M38 76l-16 8 16 8z" fill="var(--rope)"/>
  <g font-size="20"><text x="${slim ? 400 : 452}" y="282">digs itself in</text><text x="${slim ? 400 : 452}" y="${slim ? 320 : 308}">while it is dragged</text></g>`;
