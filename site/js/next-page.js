// The Next page: the sinking wheel, three goals, the screw anchor that is set first, and the small tests.
import { SOILS, HELP } from './physics.js';
import { $, $$, calm, dartSVG, whileSeen } from './site.js';
import { machine, rover } from './rover.js';
import { bars } from './holds.js';

const block = (x, y, part = 1) => `<rect x="${x}" y="${y}" width="56" height="56" rx="4" fill="none" stroke="#d3bfa6" stroke-width="2"/><rect x="${x}" y="${y + 56 * (1 - part)}" width="56" height="${56 * part}" rx="4" fill="#d3bfa6" fill-opacity=".45"/>`;
const now = +document.body.dataset.ready;                              // kg with battery and dart; every square is one kilogram
$('#g-mass').innerHTML = `<g>${Array.from({ length: Math.ceil(now) }, (_, i) => block(4 + (i % 4) * 64, 146 - Math.floor(i / 4) * 64, Math.min(1, now - i))).join('')}${block(340, 146, .8)}</g>
  <path d="M0 204H560" stroke="#8a7a69" stroke-width="2"/><g font-size="17" color="#d3bfa6"><text x="4" y="230">today, about ${now} kg, ready to go</text><text x="340" y="230">goal, 0.8 kg</text></g>`;
const pale = { body: '#e9dcc6', skin: '#5a4c40', nose: '#6b5e52', legc: '#8d7f70', armc: '#b8a68f' };
// dry sand, N: lowest, best guess, highest. Drills: js/physics.js. Scoops: HELP in js/physics.js, out of docs/next_version/system_sum/limits.py
bars($('#g-hold'), [['Today\'s drills, if they get in', SOILS.sand.lo, SOILS.sand.hold, SOILS.sand.hi], ['The small scoop, if it digs in (1 throw in&nbsp;7)', ...HELP.thrown], ['The big scoop, laid out', ...HELP.scoop]], { max: 100, ticks: [0, 25, 50, 75, 100] });

const lean = 17 * Math.PI / 180, nx = 92 + 140 * Math.cos(lean) + 553 * Math.sin(lean), ny = 140 * Math.sin(lean) - 553 * Math.cos(lean);
$('#g-low').innerHTML = `<path d="M-400 0H1040V70H-400Z" fill="#3b2a20"/><g opacity=".22">${machine()}</g><g class="lean">${machine()}</g>
  <path class="rp" d="M${nx.toFixed(0)} ${ny.toFixed(0)}L842 -24" stroke="var(--rope)" stroke-width="7"/><g transform="translate(1000 -21) scale(-1 1)">${dartSVG({ arm: 49.75, drill: '#d3bfa6', ...pale })}</g>
  <path d="M560 -553v553M540 -553h40M540 0h40" stroke="var(--bone)" stroke-width="4"/><text x="592" y="-300" font-size="44">55 cm</text>`;

// The screw anchor, 1 unit = 1 mm, but the screw itself is drawn three times as big: 10 cm would hardly be seen. The rover turns it in on firm ground, pulls to test it, drives on, sinks, winds itself back.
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
  <text class="cm" x="${post + 130}" y="${slim ? 200 : 180}" font-size="${slim ? 74 : 52}" style="color:var(--bone)">10 cm<tspan x="${post + 130}" dy="1.2em" font-size="${slim ? 52 : 36}">drawn 3 times as big</tspan></text>`;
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

// the small tests, not to scale
const soil = `<defs><linearGradient id="down" x2="0" y2="1"><stop offset=".45" stop-color="#2a1a10"/><stop offset="1" stop-color="#2a1a10" stop-opacity="0"/></linearGradient></defs><path d="M0 92l38-3 24 2 61-3 18 3 77-1 30 2 52-4 26 3 90 0 22-3 47 3 63-2 19 3 58-2 75 1V430H0Z" fill="url(#down)"/>`;
const pull = (x, y, to) => `<path d="M${x} ${y}H${to}" stroke="var(--rope)" stroke-width="4"/><path d="M${to - 6} ${y - 8}l16 8-16 8z" fill="var(--rope)"/>`;
const bottle = x => `<path d="M${x} 6l7-14v-9h12v9l7 14v52h-26z" fill="#9fb4bf"/><path d="M${x + 6}-22h14v6h-14z" fill="var(--rope)"/>`;
const flight = Array.from({ length: 8 }, (_, i) => `M-38 ${120 + i * 26}l76-15v8l-76 15z`).join('');

// the four first tests: these drawings stand there until the pictures are made (build.py, <!--shot-->), not to scale
const ink = '#2a1a10', big = slim ? 30 : 22, words = (a, c = ink) => a.map(([x, y, s]) => `<text x="${x}" y="${y}" font-size="${big}" style="color:${c}">${s}</text>`).join('');
const floor = (h, c) => `<path d="M0 92l38-3 24 2 61-3 18 3 77-1 30 2 52-4 26 3 90 0 22-3 47 3 63-2 19 3 41-2 92 2V${h}H0Z" fill="${c}"/>`;
const scale = (x, y) => `<path d="M${x + 86} ${y}h60" stroke="var(--rope-sky)" stroke-width="4"/><rect x="${x}" y="${y - 22}" width="86" height="44" rx="6" fill="#4c4138"/><text x="${x + 12}" y="${y + 8}" font-size="24" style="color:#f7ead7">kg ?</text>`;
const first = {
  'f-drill': () => `${floor(210, '#2a1a10')}<g transform="translate(340 108) rotate(45)"><path d="M-26-240h52v106l-12 14h-28l-12-14z" fill="var(--rope)"/><path d="M-7-126h14V-24L0 0l-7-24z" fill="var(--rope)"/><path d="${Array.from({ length: 5 }, (_, i) => `M-27 ${-104 + i * 19}l54-14v8l-54 14z`).join('')}" fill="var(--rope)"/></g>
    <g transform="translate(530 -82) rotate(45)"><path d="M-6-60h12V-18h13L0 8l-19-26h13z" fill="${ink}"/></g><path d="M446 90A90 90 0 0 0 419 29" fill="none" stroke="${ink}" stroke-width="3"/>
    ${words([[462, 64, '45 degrees'], [40, -76, 'push like 150 g,'], [40, -76 + big * 1.35, 'turn 40 times']])}${words([[40, 160, 'how deep?']], '#f7ead7')}`,
  'f-garden': () => `${floor(330, '#2a1a10')}<path d="M92 34h40V240l-20 26-20-26z" fill="#d3bfa6"/><path d="M570 34h22V240l-11 26-11-26z" fill="#d3bfa6"/><g transform="translate(300 0)"><path d="M-11 34h22V240L0 266l-11-26z" fill="var(--rope)"/><path d="${Array.from({ length: 6 }, (_, i) => `M-28 ${118 + i * 22}l56-12v8l-56 12z`).join('')}" fill="var(--rope)"/></g>
    <path d="M311 58H372" stroke="var(--rope-sky)" stroke-width="4"/>${scale(372, 58)}${words([[56, 306, 'thick stick'], [264, 306, 'screw'], [slim ? 496 : 516, 306, 'middle stick']], '#f7ead7')}`,
  'f-table': () => `<path d="M0 210H500V236H0Z" fill="#8a6a48"/><path d="M44 130H496V204H44Z" fill="#fbf6ea"/><path d="M40 96V206H500V96" fill="none" stroke="#4c4138" stroke-width="8"/>
    <g transform="translate(110 46) rotate(-14) scale(.62)" opacity=".4"><path d="M0 0L36-54L142-114L168-80Z" fill="var(--rope)" transform="translate(0 60)"/></g><path d="M178 60v40m-9-12l9 13 9-13" fill="none" stroke="${ink}" stroke-width="4"/>
    <path d="M0 0L36-54L142-114L168-80Z" transform="translate(150 172) scale(-.62 .62) rotate(12) translate(-168 0)" fill="var(--rope)"/>
    <path d="M250 122L508 82Q532 82 532 104V226" fill="none" stroke="var(--rope-sky)" stroke-width="3"/><circle cx="510" cy="100" r="17" fill="#4c4138"/><path d="M500 226h68l-10 72h-48z" fill="var(--rope)"/>
    ${words([[60, 190, 'salt'], [206, 62, '30 cm'], [582, 256, 'cup of'], [582, 256 + big * 1.25, '50 g']])}`,
  'g-cart': () => `<g transform="translate(190 104) scale(.42)" color="#4c4138"><path d="M-300-300h360v150h-360z" fill="none" stroke="#4c4138" stroke-width="12"/><g transform="translate(0 30)">${rover()}</g></g>${floor(210, '#a87f4c')}
    ${pull(262, 56, 470).replaceAll('--rope', '--rope-sky')}${scale(482, 56)}${words([[60, 140, 'sunk to the axles'], [60, 140 + big * 1.3, 'wheels blocked, then free']], '#1d120a')}`,
};
for (const [id, draw] of Object.entries(first)) if ($('#' + id)) $('#' + id).innerHTML = draw();
$('#g-turn').innerHTML = `${soil}<g transform="translate(150 0)"><path d="M-8 58h16V318L0 344l-8-26z" fill="var(--rope)"/><path d="${flight}" fill="var(--rope)"/>
  <path d="M-46 58h92v10h-92z" fill="#d8b27a"/>${bottle(-34)}${bottle(8)}</g>${pull(200, 82, 378)}
  <g font-size="20"><text x="215" y="40">press as the rover can</text><text x="402" y="89">then pull, scale</text><text x="215" y="230">10 cm screw</text></g>`;

// the scoop: it lies on the ground, is dragged to the left and goes down as it goes
const share = (x, y, a, o) => `<path d="M0 0L36-54L142-114L168-80Z" transform="translate(${x} ${y}) rotate(${a})" fill="var(--rope)" opacity="${o}"/>`;
$('#g-plough').innerHTML = `${soil}<path d="M520 88Q400 120 250 330" fill="none" stroke="#d3bfa6" stroke-width="2.500" stroke-dasharray="7 8"/>${share(508, 86, 27, .3)}${share(392, 176, 14, .55)}
  <path d="M345 246L262 92L120 84" fill="none" stroke="#d3bfa6" stroke-width="10" stroke-linejoin="round"/>${share(250, 330, 0, 1)}
  <path d="M120 84H34" stroke="var(--rope)" stroke-width="4"/><path d="M38 76l-16 8 16 8z" fill="var(--rope)"/>
  <g font-size="20"><text x="${slim ? 400 : 452}" y="282">digs itself in</text><text x="${slim ? 400 : 452}" y="${slim ? 320 : 308}">while it is dragged</text></g>`;


// How late is too late? A wheel spins on the spot in dry sand. Depths in mm and turns come out of the report point_of_no_return, seconds out of WEBCAM_ALONE.md.
// Written by  python3 site/src/check_physics.py --write.  z: for sum 1 and sum 2, for each n: lowest, best, highest. late: turns until it cannot back out
// DIG-BEGIN
const DIG = {n:[0,0.05,0.1,0.15,0.25,0.35,0.5,0.75,1,1.5,2,3,4,5],r:50.0,v:0.2,smooth:{z:[[[4.8,7.3,10.6],[5.6,8.1,11.4],[6.1,8.9,12.4],[6.5,9.4,13.1],[6.8,9.9,14.0],[7.1,10.3,14.5],[7.2,10.6,15.0],[7.4,10.9,15.4],[7.5,11.0,15.7],[7.6,11.2,16.0],[7.7,11.3,16.1],[7.7,11.4,16.3],[7.8,11.5,16.4],[7.8,11.5,16.4]],[[4.8,7.3,10.6],[4.9,7.5,11.1],[5.0,7.7,11.5],[5.1,7.9,12.0],[5.3,8.4,12.8],[5.5,8.8,13.6],[5.8,9.3,14.7],[6.2,10.2,16.4],[6.7,11.0,17.9],[7.4,12.5,20.6],[8.1,13.9,23.1],[9.4,16.2,27.4],[10.5,18.3,31.2],[11.5,20.3,34.6]]],late:[[0.01,0.01,0.01],[0.1,1.02,4.21]]},ribbed:{z:[[[4.8,7.3,10.6],[7.8,10.9,15.1],[9.7,13.6,18.5],[11.0,15.5,21.2],[12.8,18.1,25.1],[14.0,20.0,27.8],[15.2,21.8,30.7],[16.4,23.8,33.7],[17.1,25.0,35.7],[17.9,26.4,38.0],[18.4,27.2,39.3],[18.9,28.1,40.8],[19.2,28.6,41.6],[19.4,28.9,42.1]],[[4.8,7.3,10.6],[5.5,8.9,13.4],[6.1,10.2,15.8],[6.7,11.4,17.8],[7.6,13.5,21.3],[8.5,15.4,24.3],[9.7,17.8,28.3],[11.5,21.4,34.2],[13.1,24.5,39.5],[15.8,30.1,49.0],[18.3,35.0,52.5],[22.5,43.7,52.5],[26.3,51.9,52.5],[29.7,52.5,52.5]]],late:[[0.0,0.0,0.0],[0.02,0.14,0.63]]},cam:{fast:{runs:71,before:59,two:0,warn:0.2,stuck:3.2},mid:{runs:72,before:71,two:2,warn:0.9,stuck:2.9},slow:{runs:66,before:66,two:58,warn:2.6,stuck:2.4}}};
// DIG-END
{
  const slider = $('#l-turn'), spin = $('#l-spin'), figs = $$('.spin figure'), when = $('.when'), of = n => $$(`input[name=${n}]`).find(i => i.checked).value;
  const PER = DIG.v / (2 * Math.PI * DIG.r / 1000), A = +slider.min, Z = +slider.max, pc = n => ((Math.max(A, Math.min(Z, n)) - A) / (Z - A) * 100).toFixed(2) + '%';   // PER: turns in a second
  const f1 = n => n.toFixed(1), few = n => n < .95 ? n.toFixed(2) : f1(n), turns = n => `${f1(n)} ${f1(n) === '1.0' ? 'turn' : 'turns'}`, sec = n => n < .05 ? 'just as the rover stops' : `${f1(n)} s before the rover stops`;
  const depth = (t, n) => { let i = 1; while (i < DIG.n.length - 1 && DIG.n[i] < n) i++; const k = Math.max(0, (n - DIG.n[i - 1]) / (DIG.n[i] - DIG.n[i - 1])); return t[i - 1].map((a, j) => a + (t[i][j] - a) * k); };
  const fate = (n, [lo, best, hi]) => n < 0 ? ['y', 'In time: the rover still creeps'] : n === 0 ? ['o', 'It has just stopped'] : n <= lo ? ['y', 'It can still back out'] : n <= best ? ['o', 'Perhaps it can still back out'] : n <= hi ? ['o', 'Probably too late'] : ['n', 'Too late'];
  const R = DIG.r, ribs = Array.from({ length: 15 }, (_, i) => `<path transform="rotate(${i * 24})" d="M-1.500 ${-R}h3v9h-3z"/>`).join('');
  for (const f of figs) $('svg', f).innerHTML = `<path d="M-110 0H110V66H-110Z" fill="var(--drift)"/><g class="w"><path d="M-5-125H5V0H-5Z" fill="var(--machine)"/><g class="t"></g></g><path d="M-110 0H110V66H-110Z" fill="var(--drift)" fill-opacity=".45"/><rect class="r" x="-110" width="220" fill="var(--rope)" fill-opacity=".5"/><path class="b" d="M-110 0H110" stroke="#1d140e" stroke-width="1.600"/>`;
  const show = () => {
    const n = +slider.value, kind = of('l-wheel'), d = DIG[kind];
    figs.forEach((f, i) => {
      const [lo, best, hi] = depth(d.z[i], Math.max(0, n)), [v, words] = fate(n, d.late[i]), c = $('.can', f);
      $('.w', f).setAttribute('transform', `translate(0 ${(best - R).toFixed(1)})`); $('.t', f).setAttribute('transform', `rotate(${(n * 360).toFixed(0)})`);
      $('.r', f).setAttribute('y', lo); $('.r', f).setAttribute('height', Math.max(.5, hi - lo)); $('.b', f).setAttribute('transform', `translate(0 ${best})`);
      $('.deep', f).textContent = `${Math.round(best)} mm deep (${Math.round(lo)} to ${Math.round(hi)})`; c.textContent = words; c.dataset.v = v;
    });
    const text = n < 0 ? `${turns(-n)} before the rover stops` : n === 0 ? 'the rover stops here' : `${turns(n)} on the spot, ${f1(n / PER)} s`;
    $('output[for=l-turn]').textContent = text; slider.setAttribute('aria-valuetext', text); when.style.setProperty('--at', pc(n));
  };
  const plan = () => {
    const kind = of('l-wheel'), d = DIG[kind], c = DIG.cam[of('l-grow')], warn = -c.warn * PER, off = warn + PER, [, two] = d.late;
    for (const f of figs) $('.t', f).innerHTML = `<circle r="${kind === 'ribbed' ? R - 7 : R}" fill="var(--tyre)"/>${kind === 'ribbed' ? `<g fill="var(--tyre)">${ribs}</g>` : ''}<circle r="31" fill="var(--machine)"/><path d="M0-29V29M-25-14L25 14M-25 14L25-14" stroke="var(--tyre)" stroke-width="5"/><circle r="7" fill="var(--tyre)"/>`;
    const lane = (words, inner) => `<p>${words}</p><div class="lane2">${inner}</div>`, bar = (cls, a, b) => `<i class="${cls}" style="left:${pc(a)};width:calc(${pc(b)} - ${pc(a)})"></i>`, tick = (cls, a) => `<i class="${cls}" style="left:${pc(a)}"></i>`;
    when.innerHTML = lane(`<b>The webcam warns</b> ${sec(c.warn)}. Bar: one second for a person to react, a guess. Second mark: it says STUCK, ${f1(c.stuck)} s after the stop.`, bar('hand', warn, off) + tick('mark', warn) + tick('mark late2', c.stuck * PER))
      + lane(`<b>Too late by sum 1:</b> as good as at once.`, tick('mark no', Math.max(0, d.late[0][1])))
      + lane(`<b>Too late by sum 2:</b> after about ${few(two[1])} turns, anything from ${few(two[0])} to ${few(two[2])}.`, bar('span', two[0], two[2]) + tick('mark no', two[1]))
      + `<div class="lane2 axis" aria-hidden="true">${[-2, 0, 1, 2, 3, 4, 5].map(k => `<span style="left:${pc(k)}">${k === 0 ? 'stops' : k === -2 ? '-2 turns' : k}</span>`).join('')}</div>`;
    const how = `In ${c.before} of ${c.runs} made-up runs the webcam warned before the stop, in ${c.two || 'none'} at least 2 seconds before.`;
    $('#l-say').textContent = off <= 0 ? `If a person stops the wheels one second after the warning, the rover has not even come to a stop. That should be in time: both sums only begin when it stops. ${how}`
      : `If a person stops the wheels one second after the warning, they have made ${few(off)} turns on the spot. By sum 1 that is too late. By sum 2 it is ${off <= two[0] ? 'in time' : off <= two[1] ? 'perhaps still in time' : off <= two[2] ? 'probably too late' : 'too late as well'}. ${how}`;
    show();
  };
  let run = 0;
  const halt = () => { cancelAnimationFrame(run); run = 0; spin.textContent = 'Spin it at real speed'; };
  $('#late').addEventListener('input', e => { if (e.target === slider) { if (run) halt(); show(); } else plan(); });
  spin.hidden = calm;
  spin.addEventListener('click', () => {
    if (run) return halt();
    let last = 0, n = A; spin.textContent = 'Stop';
    const step = now => { n += last ? Math.min(.1, (now - last) / 1000) * PER : 0; last = now; slider.value = n; show(); dispatchEvent(new Event('refill')); if (n < Z) run = requestAnimationFrame(step); else halt(); };
    run = requestAnimationFrame(step);
  });
  plan();
}
