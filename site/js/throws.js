// The three calculated throws, drawn to scale: launcher on the rover, level ground, rope on.
import { $, clamp, calm, whenNear, dartSVG } from './site.js';
import DATA from './data-throws.js';
import { machine } from './rover.js';

export function throwsChart(svg) {
  let w = 0, k, X, Z, run = 0, started = false;
  const names = ['1 spring', '2 springs', '3 springs'];
  const draw = () => {
    w = svg.clientWidth; if (!w) return;
    const slim = w < 900, xmin = slim ? -.55 : -.75, xmax = slim ? 5.8 : 6.1, h = Math.round(w / (xmax - xmin) * 2.05) + (slim ? 66 : 58);
    k = w / (xmax - xmin); X = x => (x - xmin) * k; Z = z => h - (slim ? 64 : 54) - z * k;
    svg.setAttribute('viewBox', `0 0 ${w} ${h}`); svg.style.height = h + 'px';
    svg.innerHTML = `<path d="M0 ${Z(0)}H${w}" stroke="currentColor" stroke-width="2"/>`
      + Array.from({ length: slim ? 6 : 7 }, (_, i) => `<path d="M${X(i)} ${Z(0)}v8" stroke="currentColor" stroke-width="2"/><text x="${X(i)}" y="${Z(0) + 25}" font-size="${slim ? 13 : 15}" text-anchor="middle">${i}${i === 5 ? ' m' : ''}</text>`).join('')
      + `<g transform="translate(${X(0)} ${Z(0)}) scale(${k / 1000})" color="var(--mbody,currentColor)">${machine()}</g>`
      + DATA.map((d, i) => `<path class="tr" data-i="${i}" d="M${d.p.map(q => X(q[0]).toFixed(1) + ' ' + Z(q[1]).toFixed(1)).join('L')}" fill="none" stroke="var(--mark)" stroke-width="${slim ? 2 : 3}" stroke-dasharray="2 ${slim ? 6 : 8}" stroke-linecap="round"/>`
        + `<g transform="translate(${X(d.range)} ${Z(0)})"><circle r="${slim ? 4 : 6}" fill="var(--mark)"/></g>`
        // hollow, because calculated. Each distance stands right of its landing point: that is the only place no curve crosses. On a phone it stands under the ground line
        + `<text class="d hol" x="${X(d.range) + (slim ? 0 : 13)}" y="${Z(0) + (slim ? 53 : -13)}" font-size="${slim ? clamp(w * .034, 17, 28) : 36}"${slim ? ' text-anchor="middle"' : ''}>${d.say} m</text>`
        + (slim ? '' : `<text x="${X(d.range) + 14}" y="${Z(0) - 54}" font-size="15" opacity=".8">${names[i]}</text>`)).join('')
      + `<path class="line" fill="none" stroke="var(--rope)" stroke-width="2"/><g class="fly" visibility="hidden"><g transform="scale(${-k / 1000 * 1.15} ${k / 1000 * 1.15}) translate(-82 0)">${dartSVG({ arm: 0 })}</g></g>`;
  };
  const fly = () => {
    if (run) return; const g = $('.fly', svg), line = $('.line', svg); let i = 0, t0 = performance.now(); run = 1;
    const step = now => {
      const d = DATA[i], t = Math.max(0, now - t0) / 1000 * .8, f = t / .04, a = Math.min(Math.floor(f), d.f.length - 1), b = Math.min(a + 1, d.f.length - 1), q = clamp(f - a);
      const A = d.f[a], B = d.f[b], pa = A[A.length - 1], pb = B[B.length - 1], x = pa[0] + (pb[0] - pa[0]) * q, z = pa[1] + (pb[1] - pa[1]) * q;
      const ang = Math.atan2(-(pb[1] - pa[1]), pb[0] - pa[0] || 1e-3) * 180 / Math.PI;
      const g2 = $('.fly', svg), l2 = $('.line', svg);
      g2.setAttribute('visibility', 'visible'); g2.setAttribute('transform', `translate(${X(x)} ${Z(z)}) rotate(${ang})`);
      l2.setAttribute('d', 'M' + A.slice(0, -1).map(p => X(p[0]).toFixed(1) + ' ' + Z(p[1]).toFixed(1)).join('L') + `L${X(x)} ${Z(z)}`);
      if (a >= d.f.length - 1) { if (t > d.f.length * .04 + .5) { i++; t0 = now; } }
      if (i < DATA.length) requestAnimationFrame(step); else { run = 0; g2.setAttribute('visibility', 'hidden'); l2.setAttribute('d', ''); }
    };
    requestAnimationFrame(step);
  };
  const ro = new ResizeObserver(() => requestAnimationFrame(draw)); ro.observe(svg);
  if (!calm) whenNear(svg, () => { if (!started) { started = true; setTimeout(fly, 300); } }, '-25%');
  return { fly };
}
