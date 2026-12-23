// Teams on the lists of the Australian Rover Challenge: every team is one small rover, stacked by year.
import { $, calm, whenNear } from './site.js';

const svg = $('.grow svg'), data = [[2023, 8], [2024, 14], [2025, 24], [2026, 30], [2027, 40]];
const one = (x, y, i) => `<g class="r" style="--i:${i}" transform="translate(${x} ${y})"><path d="M2 9.500 4.200 6.300h8.500l2-2.300 7.500-3 .8 1.400-7.300 4H27l2.500 1.700v2z"/><circle cx="7" cy="12" r="3.200"/><circle cx="16" cy="12" r="3.200"/><circle cx="25" cy="12" r="3.200"/></g>`;
svg.innerHTML = `<g fill="currentColor">${data.map(([y, n], c) => {
  const x = 18 + c * 126, cols = 3;
  return Array.from({ length: n }, (_, i) => one(x + (i % cols) * 34, 322 - Math.floor(i / cols) * 20, c * 8 + i)).join('')
    + `<text class="d" x="${x}" y="${322 - Math.ceil(n / cols) * 20 + 8}" font-size="28">${n}</text><text x="${x}" y="364" font-size="17">${y}</text>`;
}).join('')}</g><path d="M0 339H640" stroke="currentColor" stroke-width="2"/>`;
if (!calm) { svg.classList.add('wait'); whenNear(svg, () => svg.classList.remove('wait'), '-15%'); }
