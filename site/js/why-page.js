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

// Where would it be a yes?  The sum of docs/report/where_is_it_a_yes/map.py: need = mass x gravity x share of the weight, level ground, wheels turning. check_physics.py compares the line.
const YES = { share: [0, 0.3, 0.8], gravity: { Earth: 9.81, Mars: 3.71, Moon: 1.62 }, dart: { Earth: 6, Mars: 2.58, Moon: 1.84 } };
{
  const LOW = .5, HIGH = 50, at = kg => (Math.log(Math.max(LOW, Math.min(HIGH, kg)) / LOW) / Math.log(HIGH / LOW) * 100).toFixed(2) + '%', f = x => x < 9.95 ? x.toFixed(1) : x.toFixed(0);
  const slider = $('#w-mass'), say = $('#w-say'), map = $('#w-map'), NAME = { Earth: 'Earth, dry sand', Mars: 'Mars, loose drift', Moon: 'Moon, soft spot' };
  const show = () => {
    const kg = LOW * (40 / LOW) ** (slider.value / 100), rover = kg < 10 ? Math.round(kg * 10) / 10 : Math.round(kg), set = +document.querySelector('input[name=w-set]:checked').value, all = rover + set;
    $('output[for=w-mass]').textContent = `${rover} kg`; slider.setAttribute('aria-valuetext', `${rover} kg`); dispatchEvent(new Event('refill'));
    const need = g => YES.share.map(r => all * g * r), yes = Object.keys(NAME).filter(w => YES.dart[w] >= need(YES.gravity[w])[2]), forty = Object.keys(NAME).filter(w => 40 >= need(YES.gravity[w])[2]), list = a => a.map(w => (w === 'Moon' ? 'the ' : '') + w).join(' and ').replace(/^(.*) and (.*) and /, '$1, $2 and ');
    say.innerHTML = `Together ${f(all)} kg. ${yes.length ? `<b>Our dart would clearly be enough on ${list(yes)}.</b>` : '<b>Our dart is clearly enough nowhere.</b>'} ${forty.length ? `An anchor that holds 40 N: yes on ${list(forty)}.` : 'Not even an anchor that holds 40 N is.'}`;
    map.innerHTML = Object.entries(NAME).map(([w, name]) => {
      const g = YES.gravity[w], q = need(g);
      return `<div class="world"><h3>${name}</h3><p class="small">Needs about ${f(q[1])} N, at worst ${f(q[2])}</p>` + [['Dart, ' + +YES.dart[w].toFixed(1) + ' N', YES.dart[w]], ['10 N', 10], ['20 N', 20], ['40 N', 40]].map(([label, p]) => {
        const ok = p >= q[2];
        return `<div class="reach"><span>${label}</span><div class="lane"><i class="sure" style="width:${at(p / g / YES.share[2])}"></i><i class="maybe" style="left:${at(p / g / YES.share[2])}"></i><i class="me" style="left:${at(all)}"></i></div><b>${ok ? 'yes' : 'perhaps'}</b></div>`;
      }).join('') + '<div class="reach axis" aria-hidden="true"><span></span><div class="lane">' + [1, 5, 20].map(k => `<span style="left:${at(k)}">${k}${k === 20 ? ' kg' : ''}</span>`).join('') + '</div><b></b></div></div>';
    }).join('');
  };
  $('#where').addEventListener('input', show);
  show();
}
