// Every case of the ground check: name -> [options of ground_sim.mjs, number of random runs]. phi = where the nose points at the start (0 uphill, 90
// across, 180 downhill; left and right are mirror images, so the side is drawn at random; null = any direction). Roll round the long axis is random.
export const CASES = {}; const add = (id, o, n) => { CASES[id] = [o, n]; };
const DIR = [0, 45, 90, 135, 180], Q = { fw: 'kedge_fw_q.wasm' };   // Q = the same program with fw/proposal.patch
// 1. slopes: the present program, and the proposal on the same landings; loam and dry sand
for (const s of [0, 5, 10, 15, 20, 25, 30, 35]) for (const d of DIR) if (s || !d) {
  add(`slope/loam/${s}/${d}`, { soil: 'loam', slope: s, phi: d }, s ? 40 : 200); add(`fixQ/loam/${s}/${d}`, { soil: 'loam', slope: s, phi: d, ...Q }, s ? 40 : 100);
  if (s && d % 90 === 0) add(`slope/drysand/${s}/${d}`, { soil: 'drysand', slope: s, phi: d }, 20); }
for (const s of [7, 8, 9, 11, 12]) add(`slope/loam/${s}/90`, { soil: 'loam', slope: s, phi: 90 }, 30);
// how far the claim for gentle slopes reaches: every direction, both soils, laid down and thrown
for (const s of [6, 7, 8]) for (const d of [0, 45, 90, 135, 180]) { if (d !== 90 || s === 6) add(`slope/loam/${s}/${d}`, { soil: 'loam', slope: s, phi: d }, 60); if (s === 8) add(`slope/drysand/${s}/${d}`, { soil: 'drysand', slope: s, phi: d }, 30); }
for (const s of [5, 6, 8]) for (const d of [0, 45, 90, 135, 180]) add(`thrown/loam/${s}/${d}`, { soil: 'loam', slope: s, phi: d, start: 'thrown' }, 40);
for (const d of [0, 45, 90, 135, 180]) { add(`thrown/drysand/5/${d}`, { soil: 'drysand', slope: 5, phi: d, start: 'thrown' }, 40); add(`thrownQ/loam/15/${d}`, { soil: 'loam', slope: 15, phi: d, start: 'thrown', ...Q }, 40); }
// thrown (6.8 m/s, path 25 to 55 deg down, as the old check) instead of laid down
for (const s of [0, 10, 20, 30]) for (const d of [0, 90, 180]) if (s || !d) { add(`thrown/loam/${s}/${d}`, { soil: 'loam', slope: s, phi: d, start: 'thrown' }, s ? 30 : 80); add(`thrownQ/loam/${s}/${d}`, { soil: 'loam', slope: s, phi: d, start: 'thrown', ...Q }, s ? 30 : 80); }
// 2. uneven ground, level on average (40 mm bumps every 50 mm left out: steeper than any soil can stand)
for (const L of [50, 100, 200]) for (const A of [5, 10, 20, 40]) if (A < L * 0.7) for (const [k, q] of [['', {}], ['Q', Q]]) add(`bumps${k}/${L}/${A}`, { soil: 'loam', rigid: true, ground: { type: 'bumps', L: L / 1e3, A: A / 1e3 }, ...q }, L > 50 ? 30 : 40);
for (const D of [20, 40, 60]) for (const [k, q] of [['', {}], ['Q', Q]]) add(`stone${k}/${D}`, { soil: 'loam', rigid: true, obstacle: { type: 'stone', D: D / 1e3 }, ...q }, 60);
for (const [n, W, A] of [['rut 40 deep, 150 apart', 0.15, 0.04], ['furrow 60 deep, 250 apart', 0.25, 0.06], ['furrow 100 deep, 400 apart', 0.4, 0.1]]) for (const [k, q] of [['', {}], ['Q', Q]]) add(`furrow${k}/${n}`, { soil: 'loam', rigid: true, ground: { type: 'furrow', W, A }, ...q }, 40);
for (const side of ['flank', 'nose', 'tail']) for (const g of [0, 30, 100]) add(`wall/${side}/${g}`, { soil: 'loam', rigid: true, obstacle: { type: 'wall', side, gap: g / 1e3 } }, 30);
// 3. soft and slippery
for (const s of ['lawn', 'loam', 'dugbed', 'dampsand', 'drysand', 'mud']) add(`soil/${s}`, { soil: s }, 60);
for (const mu of [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]) add(`friction/${mu}`, { soil: 'hard', mu }, 40);
for (const mu of [0.3, 0.6, 0.9]) add(`frictionup10/${mu}`, { soil: 'hard', mu, slope: 10, phi: 0 }, 40);
// 4. the leg motor. Only landings on the back (roll 150 to 210) need the leg. kT = share of the documents' 0.21 N m at 7.4 V
for (const k of [0.6, 0.65, 0.7, 0.75, 0.8, 0.9, 1, 1.25]) { add(`motor/flat/${k}`, { soil: 'loam', back: true, kT: k }, 30); for (const d of [0, 180]) add(`motor/slope20/${d}/${k}`, { soil: 'loam', back: true, kT: k, slope: 20, phi: d, ...Q }, 20); }
for (const Vb of [8.2, 7.4, 6.9, 6.5]) for (const [g, gr] of [['warm', 0], ['cold', 0.04]]) for (const [w, k] of [['normal', 1], ['weak', 0.7]]) add(`battery/${Vb}/${g}/${w}`, { soil: 'loam', back: true, V: Vb, kT: k, grease: gr }, 30);
for (const s of ['dugbed', 'drysand', 'mud']) add(`motor/soil/${s}`, { soil: s, back: true, kT: 0.85 }, 30);
// 5. the line. T = steady pull (N), else a line held fast with so much slack (m)
for (const T of [0, 1, 2, 3]) { add(`line/flat/behind/${T}`, { soil: 'loam', T }, 40); for (const l of ['uphill', 'downhill', 'left']) add(`line/slope5/${l}/${T}`, { soil: 'loam', slope: 5, phi: null, T, line: l }, 30); }
for (const sl of [0, 0.05, 0.1, 0.2, 0.5]) add(`line/fast/${sl}`, { soil: 'loam', T: 0, slack: sl, back: true }, 40);
// a rover uphill that holds the line on a steep slope, with the proposal
for (const s of [25, 30, 35]) add(`linehold/${s}`, { soil: 'loam', slope: s, phi: 180, T: 0, slack: 0.02, line: 'uphill', ...Q }, 40);
// 6. other cheap ideas: numbers in the program only, no new code, and both proposals together
for (const [n, set] of [['leg current limit 175', { legOutStallMa: 175 }], ['leg stall time 4 s', { legStallMs: 4000 }]]) for (const k of [0.7, 0.75]) add(`idea/${n}/${k}`, { soil: 'loam', back: true, kT: k, set }, 30);
const P = { rollLevelDeg: 30, rightAcceptDeg: 35 }, B = { ...Q, set: { legStallMs: 4000 } };
for (const s of [0, 10, 20, 30]) for (const d of DIR) if (s || !d) add(`fixP/loam/${s}/${d}`, { soil: 'loam', slope: s, phi: d, set: P }, s ? 20 : 60);
for (const [n, W, A] of [['rut 40 deep, 150 apart', 0.15, 0.04], ['furrow 60 deep, 250 apart', 0.25, 0.06]]) add(`furrowP/${n}`, { soil: 'loam', rigid: true, ground: { type: 'furrow', W, A }, set: P }, 30);
// both changes together (B: the slope change and 4 s before the leg counts as stuck)
add('both/flat', { soil: 'loam', ...B }, 100); for (const k of [0.6, 0.65, 0.7, 0.75]) add(`both/motor/${k}`, { soil: 'loam', back: true, kT: k, ...B }, 30); for (const d of [0, 90, 180]) add(`both/slope15/${d}`, { soil: 'loam', slope: 15, phi: d, kT: 0.75, ...B }, 30);
for (const Vb of [7.4, 6.5]) add(`both/battery/${Vb}/cold/normal`, { soil: 'loam', back: true, V: Vb, grease: 0.04, ...B }, 30);
