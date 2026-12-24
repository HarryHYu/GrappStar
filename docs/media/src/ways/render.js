/* Draws the three meshes of export.py, one above the other, for the page "What comes next".
   python export.py WAYS.json && node render.js WAYS.json OUT.png      (needs playwright; three.js comes from kedge/vendor) */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [, , IN, OUT] = process.argv, W = 1200, H = 800;
const COL = { rail: '#8397a9', splice: '#5f7386', sled: '#e08a2b', pusher: '#f0b060', hook: '#c8372d', hook_block: '#5f7386', spring: '#333333', bumper: '#222222', rear_foot: '#5f7386', front_leg: '#6f8396', winch_box: '#3b7dc4', winch_cheek: '#6ba3dd',
  drum: '#c9a227', crank: '#e08a2b', pawl: '#2f9e6b', line_tray: '#9cc3e6', scoop: '#ff5a1f', deck: '#9a8f80', base: '#7d8a96', carriage: '#2f6f9f', motor_floor: '#7fb2d6', motor: '#222222', coupler: '#c9a227', screw: '#ff5a1f', bottle: '#a9cfe2' };
/* eye: where the camera looks from, at: the middle, high: height of the picture in mm */
const VIEW = { screw: { eye: [.28, -1.5, .42], at: [0, 0, 42], high: 330, cut: true }, scoop: { eye: [.9, -1.5, .8], at: [92, 0, 62], high: 262 }, launcher: { eye: [.62, -1.5, .75], at: [252, 0, 110], high: 412, floor: -8 } };
const draw = ({ data, COL, VIEW, W, H }) => {
  const key = n => Object.keys(COL).filter(k => n.startsWith(k)).sort((a, b) => b.length - a.length)[0], T = THREE;
  const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); r.setPixelRatio(2); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap; r.outputEncoding = T.sRGBEncoding;
  document.body.style.margin = 0;
  for (const [name, view] of Object.entries(VIEW)) {
    const s = new T.Scene(), at = new T.Vector3(...view.at), eye = new T.Vector3(...view.eye).normalize().multiplyScalar(2000).add(at), h = view.high / 2, c = new T.OrthographicCamera(-h * W / H, h * W / H, h, -h, 1, 6000);
    c.up.set(0, 0, 1); c.position.copy(eye); c.lookAt(at); s.background = new T.Color('#dcc394').convertSRGBToLinear();
    const mat = (col, o) => new T.MeshStandardMaterial(Object.assign({ color: new T.Color(col).convertSRGBToLinear(), roughness: .75, side: T.DoubleSide }, o));
    for (const [n, m] of Object.entries(data[name])) {
      let g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(m.v, 3)); g.setIndex(m.f); g = g.toNonIndexed(); g.computeVertexNormals();
      const glass = n === 'bottle', q = new T.Mesh(g, mat(COL[key(n)], glass ? { transparent: true, opacity: .5, depthWrite: false } : {})); q.castShadow = !glass; q.receiveShadow = !glass; s.add(q);
    }
    if (view.cut) {                                                   // the soil, cut open just behind the screw
      const b = new T.Mesh(new T.BoxGeometry(2400, 1200, 700), [0, 1, 2, 3, 4, 5].map(i => i === 4 ? mat('#a98a5c') : new T.MeshBasicMaterial({ color: new T.Color('#5a3823').convertSRGBToLinear() }))); b.position.set(0, 607, -350.5); b.receiveShadow = true; s.add(b);
    } else { const f = new T.Mesh(new T.PlaneGeometry(9000, 9000), new T.ShadowMaterial({ opacity: .28 })); f.position.z = (view.floor || 0) - .3; f.receiveShadow = true; s.add(f); }
    const sun = new T.DirectionalLight('#fff1da', 1.35); sun.position.copy(at).add(new T.Vector3(-500, -700, 1200)); sun.target.position.copy(at); sun.castShadow = true; Object.assign(sun.shadow.camera, { left: -500, right: 500, top: 500, bottom: -500, near: 1, far: 4000 }); sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -.0006; sun.shadow.normalBias = 1.2;
    s.add(sun, sun.target, new T.HemisphereLight('#ffffff', '#b08d5c', .8)); r.render(s, c);
    const i = new Image(); i.src = r.domElement.toDataURL(); i.width = W; i.style.display = 'block'; document.body.append(i);
  }
};
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: W, height: 3 * H } });
  p.on('pageerror', e => { console.error(e.message); process.exitCode = 1; });
  await p.setContent('<body></body>'); await p.addScriptTag({ path: path.join(__dirname, '../../../../kedge/vendor/three.min.js') });
  await p.evaluate(draw, { data: JSON.parse(fs.readFileSync(IN)), COL, VIEW, W, H }); await p.waitForTimeout(500);
  await p.screenshot({ path: OUT }); await b.close();
})();
