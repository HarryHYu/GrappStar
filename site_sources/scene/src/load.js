// Loads data/scene.json, data/scene.bin (dart, mission) and data/launcher.bin (tools/pack.py) with a true progress number. The dart comes first: the film can begin before the launcher is there.
const TYPES = { u1: Uint8Array, u2: Uint16Array, u4: Uint32Array, i1: Int8Array, i2: Int16Array, i4: Int32Array };

async function bytes(url, onBytes) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  if (!r.body || !r.body.getReader) { const b = new Uint8Array(await r.arrayBuffer()); onBytes(b.length); return b; }
  const rd = r.body.getReader(), parts = [];
  let n = 0;
  for (;;) {
    const { done, value } = await rd.read();
    if (done) break;
    parts.push(value); n += value.length; onBytes(value.length);
  }
  const out = new Uint8Array(n);
  let at = 0;
  for (const p of parts) { out.set(p, at); at += p.length; }
  return out;
}

async function gunzip(b) {
  if (b[0] !== 0x1f || b[1] !== 0x8b) return b;                       // a server may have unpacked it on the way
  const s = new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'));
  return new Uint8Array(await new Response(s).arrayBuffer());
}

export function column(raw, d) {                                       // one block of numbers: columns -> rows
  const T = TYPES[d.t], size = T.BYTES_PER_ELEMENT, N = d.n * d.c, out = new T(N);
  const U = size === 1 ? new Uint8Array(N) : size === 2 ? new Uint16Array(N) : new Uint32Array(N);
  for (let b = 0; b < size; b++) {
    const o = d.o + b * N, sh = 8 * b;
    for (let i = 0; i < N; i++) U[i] |= raw[o + i] << sh;
  }
  for (let c = 0; c < d.c; c++) {
    let run = 0, at = c * d.n;
    for (let i = 0; i < d.n; i++, at++) {
      const x = U[at];
      if (d.d) { run += (x >>> 1) ^ -(x & 1); out[i * d.c + c] = run; } else out[i * d.c + c] = x;
    }
  }
  return out;
}

export async function loadScene(base, files, onProgress) {
  const sizes = files.reduce((a, f) => a + f.size, 0), soon = files.filter(f => f.name !== 'launcher.bin'), later = files.find(f => f.name === 'launcher.bin');
  let got = 0;
  const tick = n => { got += n; onProgress(Math.min(0.97, got / sizes)); };
  const raw = await Promise.all(soon.map(f => bytes(new URL(f.name, base), tick)));
  const by = Object.fromEntries(soon.map((f, i) => [f.name, raw[i]]));
  const head = JSON.parse(new TextDecoder().decode(by['scene.json']));
  const bin = [await gunzip(by['scene.bin'])];
  const rest = bytes(new URL(later.name, base), tick).then(gunzip).then(b => { bin[1] = b; });
  rest.catch(() => {});
  return { head, rest, get: name => column(bin[head.toc[name].f || 0], head.toc[name]), has: name => !!head.toc[name], here: name => !!bin[head.toc[name].f || 0] };
}
