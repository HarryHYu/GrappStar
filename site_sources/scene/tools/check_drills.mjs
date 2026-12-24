// Do the drills of the live scene turn the way their threads go in?   node site_sources/scene/tools/check_drills.mjs
// Left drill: left-hand thread, goes in anticlockwise seen towards its tip. Right drill: the other way round (docs/media/src/check_drill_hand.py reads that from the drawing).
import fs from 'fs';
import zlib from 'zlib';
import { column } from '../src/load.js';
import { Rig } from '../src/rig.js';
const D = new URL('../data/', import.meta.url), head = JSON.parse(fs.readFileSync(new URL('scene.json', D))), b = fs.readFileSync(new URL('scene.bin', D)), raw = new Uint8Array(b[0] === 0x1f ? zlib.gunzipSync(b) : b);
const rig = new Rig({ head, get: k => column(raw, head.toc[k]) }), e = head.events, at = (n, t) => { rig.pose({ t }); return rig.joints[rig.byName[n]].val; };
let bad = 0;
for (const [n, want] of [['dart_auger_L', -1], ['dart_auger_R', 1]]) {
  const into = (at(n, e.anchored) - at(n, e.drills0)) / 360, out = (at(n, e.release1) - at(n, e.release0)) / 360, ok = into * want > 5 && out * want < 0; bad += !ok;
  console.log(`${n}: ${into.toFixed(1)} turns going in, ${out.toFixed(1)} coming out, stored the other way round: ${rig.joints[rig.byName[n]].sign < 0}: ${ok ? 'good' : 'WRONG'}`);
}
process.exit(bad ? 1 : 0);
