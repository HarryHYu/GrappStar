// Every case of the ground check: name -> [options of ground_sim.mjs, number of random runs]. phi = where the nose points at the start (0 uphill, 90
// across, 180 downhill; left and right are mirror images, so the side is drawn at random; null = any direction). Roll round the long axis is random.
// Names that start with v48/ run the dart's program 4.8, all others 4.7, on the same landings. noisy/ = 4.8 with a shaking sensor (ground_sim.mjs, shaky)
export const CASES = {}; const add = (id, o, n) => { CASES[id] = [o, n]; };
const DIR = [0, 45, 90, 135, 180], N = { fw: 'kedge_fw_v48.wasm' }, shake = (rms, spikes = 2) => ({ ...N, noise: { rms, spikes } });
const both = (id, o, n, m = n) => { add(id, o, n); add('v48/' + id, { ...o, ...N }, m); };
// 1. slopes, laid down (the two that count most first)
for (const s of [15, 10, 0, 5, 7, 8, 12, 20, 25, 30, 35]) for (const d of DIR) if (s || !d) both(`slope/loam/${s}/${d}`, { soil: 'loam', slope: s, phi: d }, !s ? 200 : s === 7 || s === 8 ? (d === 90 ? 30 : 60) : s === 12 ? 30 : 40, !s ? 60 : s > 25 ? 10 : s === 7 || s === 12 ? 20 : 30);
for (const s of [5, 10, 15, 20]) for (const d of [0, 90, 180]) both(`slope/drysand/${s}/${d}`, { soil: 'drysand', slope: s, phi: d }, 20, 10);
// the same with a normal shaking sensor (2 degrees rms, 2 wrong readings a second, 50 to 150 ms late), and with a very good and a very bad one
for (const s of [0, 5, 10, 15, 20]) for (const d of DIR) if (s || !d) { add(`noisy/loam/${s}/${d}`, { soil: 'loam', slope: s, phi: d, ...shake(2) }, s ? 12 : 30); if (s === 15) for (const q of [1, 4]) add(`noisy${q}/loam/${s}/${d}`, { soil: 'loam', slope: s, phi: d, ...shake(q) }, 12); }
// thrown (6.8 m/s, path 25 to 55 deg down, as the old check) instead of laid down
for (const s of [0, 5, 8]) for (const d of [0, 45, 90, 135, 180]) if (s || !d) both(`thrown/loam/${s}/${d}`, { soil: 'loam', slope: s, phi: d, start: 'thrown' }, s ? 40 : 80, 20);
for (const s of [7, 10, 12, 15, 20, 25]) for (const d of [0, 90, 180]) both(`thrown/loam/${s}/${d}`, { soil: 'loam', slope: s, phi: d, start: 'thrown' }, s === 10 || s === 20 ? 30 : 20, 20);
// 2. uneven ground, level on average (40 mm bumps every 50 mm left out: steeper than any soil can stand)
const R = (k, id, o, n) => add((k ? k + '/' : '') + id, { soil: 'loam', rigid: true, ...o, ...(k === 'v48' ? N : k ? shake(2) : {}) }, n);
for (const k of ['', 'v48', 'noisy']) { const m = k === 'noisy' ? 10 : 20;
  for (const L of [50, 100, 200]) for (const A of [5, 10, 20, 40]) if (A < L * 0.7) R(k, `rough/bumps/${L}/${A}`, { ground: { type: 'bumps', L: L / 1e3, A: A / 1e3 } }, m);
  for (const D of [20, 40, 60]) R(k, `rough/stone/${D}`, { obstacle: { type: 'stone', D: D / 1e3 } }, 1.5 * m);
  for (const [n, W, A] of [['rut 40 deep, 150 apart', 0.15, 0.04], ['furrow 60 deep, 250 apart', 0.25, 0.06], ['furrow 100 deep, 400 apart', 0.4, 0.1]]) R(k, `rough/furrow/${n}`, { ground: { type: 'furrow', W, A } }, 1.5 * m);
  for (const side of ['flank', 'nose', 'tail']) for (const g of [0, 30]) R(k, `rough/wall/${side}/${g}`, { obstacle: { type: 'wall', side, gap: g / 1e3 } }, m);
  for (const g of [0, 20]) R(k, `rough/wall15/${g}`, { slope: 15, phi: 90, obstacle: { type: 'wall', side: 'flank', gap: g / 1e3 } }, 1.5 * m); }
// 3. soft and slippery
for (const s of ['lawn', 'loam', 'dugbed', 'dampsand', 'drysand', 'mud']) both(`soil/${s}`, { soil: s }, 60, 20);
for (const mu of [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]) add(`friction/${mu}`, { soil: 'hard', mu }, 40);
for (const mu of [0.3, 0.6, 0.9]) add(`v48/frictionup10/${mu}`, { soil: 'hard', mu, slope: 10, phi: 0, ...N }, 20);
// 4. the leg motor. Only landings on the back (roll 150 to 210) need the leg. kT = share of the documents' 0.21 N m at 7.4 V
for (const k of [0.6, 0.65, 0.7, 0.75, 0.8, 0.9, 1, 1.25]) both(`motor/flat/${k}`, { soil: 'loam', back: true, kT: k }, 30);
for (const k of [0.65, 0.7, 0.75, 0.8, 1]) for (const d of [0, 180]) add(`v48/motor/slope15/${d}/${k}`, { soil: 'loam', back: true, kT: k, slope: 15, phi: d, ...N }, 20);
for (const Vb of [8.2, 7.4, 6.9, 6.5]) for (const [g, gr] of [['warm', 0], ['cold', 0.04]]) for (const [w, k] of [['normal', 1], ['weak', 0.7]]) both(`battery/${Vb}/${g}/${w}`, { soil: 'loam', back: true, V: Vb, kT: k, grease: gr }, 30, 15);
for (const ms of [1500, 2000, 2500, 3000, 3500, 4000]) add(`v48/legtime/${ms}`, { soil: 'loam', back: true, kT: 0.7, set: { legStallMs: ms }, ...N }, 30);
add('noisy/motor/0.7', { soil: 'loam', back: true, kT: 0.7, ...shake(2) }, 30);
// 5. the line. T = steady pull (N), else a line held fast with so much slack (m)
for (const T of [0, 1, 2, 3]) { both(`line/flat/behind/${T}`, { soil: 'loam', T }, 40, 20); for (const l of ['uphill', 'downhill', 'left']) add(`line/slope5/${l}/${T}`, { soil: 'loam', slope: 5, phi: null, T, line: l }, 30); }
for (const sl of [0, 0.05, 0.1, 0.2, 0.5]) add(`line/fast/${sl}`, { soil: 'loam', T: 0, slack: sl, back: true }, 40);
