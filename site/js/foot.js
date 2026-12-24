// The foot of every page: a last picture between the page and the ground, another one on each page. All shapes are the real ones.
import L from './shapes-launcher.js';
import DART from './shapes-dart.js';
import { machine, rover } from './rover.js';

const soft = (share, to) => `color-mix(in srgb,var(--machine) ${share}%,${to})`;
const look = { body: 'var(--machine)', skin: soft(86, '#6b5b4c'), drill: '#c9b69c', nose: soft(62, '#7a6a5b'), legc: soft(74, '#7a6a5b'), armc: soft(50, '#8a7868') };
const rope = (d, w) => `<path d="${d}" fill="none" stroke="var(--rope)" stroke-width="${w}" stroke-linecap="round"/>`;

// what stands on the ground. w, h: the size of the picture in pixels; g: height of the ground line; slim: a phone; dartSVG from site.js
const scenes = {
  // the dart holds the rope, drills in the ground
  dart({ w, h, slim, dart }) {
    const k = slim ? w / 330 : Math.min(w / 640, h / 96), gx = slim ? w * .2 : w * .5, g = h - 58 * k, ty = g - 21 * k;
    return { g, k, flat: [gx - 9 * k, gx + 175 * k], back: rope(`M${w + 5} ${g - (slim ? 60 : 88) * k}L${gx + 156 * k} ${ty + 2 * k}`, Math.max(2.5, 1.3 * k)), front: `<g transform="translate(${gx} ${ty}) scale(${k})">${dart(look)}</g>` };
  },
  // the launcher on its rover, rope out
  launcher({ w, h, slim }) {
    const k = h * .8 / 600, x = slim ? w * .42 : w * .64, g = h * .84;
    return { g, k: 2, back: rope(`M${x + 232 * k} ${g - 553 * k}Q${x + 600 * k} ${g - 420 * k} ${w + 5} ${g - 300 * k}`, 3), front: `<g transform="translate(${x} ${g}) scale(${k})" color="var(--machine)">${machine({ dart: false })}</g>` };
  },
  // in the air
  films({ w, h, slim, dart }) {
    const k = slim ? w / 420 : Math.min(w / 900, h / 130), x = w * (slim ? .56 : .62), y = h * .42;
    return { g: h * .86, k: 2, back: '', front: rope(`M-5 ${h * .5}Q${w * .3} ${h * .1} ${x - 156 * k * .9} ${y - 6 * k}`, Math.max(2, k)) + `<g transform="translate(${x} ${y}) rotate(12) scale(${-k} ${k})">${dart({ ...look, arm: 0 })}</g>` };
  },
  // only its outline: calculated, not there yet
  proof({ w, h, slim }) {
    const k = slim ? w / 330 : Math.min(w / 640, h / 96), gx = slim ? w * .2 : w * .5, g = h - 58 * k, p = DART.pivots, a = d => `transform="translate(${p.arm[0]} ${-p.arm[2]}) rotate(49.75)" d="${d}"`;
    return { g, k, flat: [gx - 9 * k, gx + 175 * k], back: '', front: `<g transform="translate(${gx} ${g - 21 * k}) scale(${k})" fill="none" stroke="var(--on-sky)" stroke-width="${1.6 / k}"><path d="${DART.covers}"/><path d="${DART.nose}"/><path d="${DART.frame}"/><path stroke="var(--bone)" ${a(DART.drill)}/></g>` };
  },
  // the rover alone, dug in up to its axles, no rope
  why({ w, h, slim }) {
    const k = h * .55 / 190, x = slim ? w * .55 : w * .66, g = h * .74;
    return { g, k: 3, back: `<g transform="translate(${x} ${g + 62 * k}) rotate(-5) scale(${k})" color="var(--machine)">${rover()}</g>`, front: '', heap: [x - 400 * k, x + 210 * k, 16 * k] };
  },
  // the parts of the dart in a row, before it is put together
  build({ w, h, slim }) {
    const k = slim ? w / 300 : Math.min(w / 820, h / 74), g = h * .88, p = (d, x, y, f, r = 0) => `<path transform="translate(${x * k} ${g + y * k}) rotate(${r}) scale(${k})" d="${d}" fill="${f}" fill-rule="evenodd"/>`, a = slim ? 22 : 300;
    return { g, k: 2, back: '', front: p(DART.frame, a, -21, look.body) + (slim ? '' : p(DART.nose, a - 60, -21, look.nose) + p(DART.leg, a + 190, -7, look.legc) + p(DART.arm, a + 370, -13, look.armc)) + p(DART.drill, slim ? 208 : a + 370, -13, '#6d4a34') };
  },
  // a screw set in firm ground, and the rover drives on
  next({ w, h, slim }) {
    const k = h * .5 / 200, x = slim ? w * .74 : w * .72, g = h * .56, s = slim ? w * .24 : w * .44, d = (h - g) * .9;
    const thread = Array.from({ length: 9 }, (_, i) => `M-${9 * k} ${(i + .6) * d / 10}l${18 * k}-${5 * k}v${4 * k}l-${18 * k} ${5 * k}z`).join('');
    return { g, k: 2, over: `<g transform="translate(${s} ${g}) rotate(-12)" fill="#c9b69c"><path d="M-${2.4 * k} -${26 * k}h${4.8 * k}V${d}l-${2.4 * k} ${8 * k}l-${2.4 * k}-${8 * k}z"/><path d="${thread}"/></g>`,
      back: rope(`M${s - 6 * k} ${g - 24 * k}L${x - 352 * k} ${g - 104 * k}`, 3), front: `<g transform="translate(${x} ${g}) scale(${k})" color="var(--machine)">${rover()}</g>` };
  },
  // thrown: the launcher on the left, the dart on its way
  try({ w, h, slim, dart }) {
    const k = h * .66 / 600, x = slim ? w * .16 : w * .1, g = h * .86, X = x + 232 * k, Y = g - 553 * k, dx = w * (slim ? .8 : .74), dy = g - h * .42, q = slim ? w / 900 : Math.min(w / 1500, h / 220);
    return { g, k: 2, back: '', front: `<g transform="translate(${x} ${g}) scale(${k})" color="var(--machine)">${machine()}</g><path d="M${X} ${Y}Q${w * .5} ${-h * .22} ${dx} ${dy}" fill="none" stroke="var(--rope-sky)" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round"/>`
      + `<g transform="translate(${dx + 80 * q} ${dy + 40 * q}) rotate(28) scale(${-q} ${q})">${dart({ ...look, arm: 0 })}</g>` };
  },
};

export function foot(hole, dart) {
  const name = document.body.className.match(/\bp-(\w+)/)?.[1], scene = scenes[name] || scenes.dart;
  const put = () => {
    const w = hole.clientWidth, h = hole.clientHeight;
    if (!w) return;
    const s = scene({ w, h, slim: w < 700, dart }), { g, k } = s, [a, b, up] = s.heap || [0, 0, 0];
    const top = Array.from({ length: 81 }, (_, i) => {
      const x = i / 80 * w, level = s.flat && x > s.flat[0] && x < s.flat[1];
      return `${x.toFixed(0)} ${(level ? g : g + Math.sin(x / w * 9) * 1.4 * k + (i % 3) * .6 - (x > a && x < b ? Math.sin((x - a) / (b - a) * Math.PI) ** 2 * up : 0)).toFixed(1)}`;
    }).join('L');
    hole.innerHTML = `<svg width="${w}" height="${h}" aria-hidden="true">${s.back}<path d="M0 ${h}V${g}L${top}V${h}Z" fill="var(--loam)"/>${s.over || ''}${s.front}
      <path d="M0 ${h}V${h - 26}Q${w * .25} ${h - 50} ${w * .5} ${h - 24}T${w} ${h - 34}V${h}Z" fill="var(--top)"/></svg>`;
  };
  new ResizeObserver(() => requestAnimationFrame(put)).observe(hole);
}
