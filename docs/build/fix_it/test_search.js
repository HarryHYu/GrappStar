// The search box. node test_search.js            every sentence of search_cases.json: is a right page among the first three hits?
//                node test_search.js --list      shows the hits
const fs = require('fs'), path = require('path'), H = fs.readFileSync(path.join(__dirname, 'fix_it.html'), 'utf8');
const T = JSON.parse(H.match(/id="tree">([\s\S]*?)<\/script>/)[1]), code = H.match(/\/\*SEARCH\*\/([\s\S]*?)\/\*END\*\//)[1];
const search = new Function('T', code + ';return search')(T), C = JSON.parse(fs.readFileSync(path.join(__dirname, 'search_cases.json'))), list = process.argv.includes('--list');
let wrong = 0; const go = new Set(T.faults.map(f => f.go));
for (const [k, L] of Object.entries(C)) {
  let n3 = 0, n1 = 0; for (const [s, right] of L) { for (const r of right) if (!go.has(r)) { console.log(`${s}: no fault leads to ${r}`); wrong++ }
    const R = search(s), p = R.findIndex(f => right.includes(f.go)); if (p >= 0 && p < 3) n3++; if (p == 0) n1++; if (list && (p < 0 || p > 2)) console.log(`  ${k}: "${s}" -> ${R.slice(0, 3).map(f => f.go + ' (' + f.t + ')').join(' | ') || 'nothing'}`) }
  console.log(`${k}: ${n3} of ${L.length} among the first three, ${n1} on top`); if (n3 < L.length * .95) wrong++ }
for (const [s, r] of [['fire', 'x_fire'], ['smoke', 'x_fire'], ['somebody is bleeding', 'x_hurt'], ['gas smell', 'x_dig'], ['it wont stop', 'x_run'], ['crank slipped', 'x_slip']]) if (search(s)[0]?.go != r) { console.log(`danger: "${s}" must show ${r} on top, shows ${search(s)[0]?.go}`); wrong++ }
for (const f of T.faults) { if (!search(f.t).some(x => x.go == f.go)) { console.log(`its own words do not find it: ${f.t}`); wrong++ } const n = T.nodes[f.go]; if (n.risk && n.k != 's' && !(f.via && T.nodes[f.via].k == 's' && T.nodes[f.via].clr == n.risk)) { console.log(`${f.t}: danger without a red page before it`); wrong++ } }
if (search('').length || search('xqzv').length || search('the it is').length) { console.log('finds something for nothing'); wrong++ }
console.log(wrong ? wrong + ' WRONG' : 'ALL PASS'); process.exit(wrong ? 1 : 0);
