// The photo-like picture of the motor lead: small things on a white table, drawn with three.js. window.shoot() returns the label places.
const T = THREE, W = 1800, H = 490;
const r = new T.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}); r.setSize(W, H); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap; document.body.appendChild(r.domElement);
const s = new T.Scene(); s.background = new T.Color(0xffffff);
const cam = new T.PerspectiveCamera(12.8, W / H, 1, 3000); cam.position.set(4, 420, 540); cam.lookAt(4, 0, -26);
s.add(new T.HemisphereLight(0xffffff, 0xd8d8d8, .75));
const sun = new T.DirectionalLight(0xffffff, .75); sun.position.set(-120, 300, 120); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 5;
Object.assign(sun.shadow.camera, {left: -260, right: 260, top: 160, bottom: -160, near: 50, far: 700}); s.add(sun);
const M = (c, k = .55, m = 0) => new T.MeshStandardMaterial({color: c, roughness: k, metalness: m});
const floor = new T.Mesh(new T.PlaneGeometry(2000, 2000), new T.ShadowMaterial({opacity: .28})); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; s.add(floor);
function add(g, m, x, y, z, ry = 0, p = s) { const q = new T.Mesh(g, m); q.position.set(x, y, z); q.rotation.y = ry; q.castShadow = q.receiveShadow = true; p.add(q); return q; }
const box = (x, y, z, w, h, d, m, ry, p) => add(new T.BoxGeometry(w, h, d), m, x, y, z, ry, p);
function cyl(x, y, z, rad, len, m, axis = "x", p = s, seg = 40) { const q = add(new T.CylinderGeometry(rad, rad, len, seg), m, x, y, z, 0, p); if (axis == "x") q.rotation.z = Math.PI / 2; if (axis == "z") q.rotation.x = Math.PI / 2; return q; }
function wire(pts, rad, m) { const c = new T.CatmullRomCurve3(pts.map(p => new T.Vector3(...p)), false, "centripetal"); add(new T.TubeGeometry(c, 160, rad, 14), m, 0, 0, 0); }
function text(lines, w, h, fg, bg, size) { const c = document.createElement("canvas"); c.width = w * 12; c.height = h * 12; const g = c.getContext("2d"); g.fillStyle = bg; g.fillRect(0, 0, c.width, c.height); g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle"; g.font = `bold ${size * 12}px 'Liberation Sans'`; lines.forEach((l, i) => g.fillText(l, c.width / 2, c.height * (i + 1) / (lines.length + 1))); const t = new T.CanvasTexture(c); t.anisotropy = 8; return new T.MeshStandardMaterial({map: t, roughness: .6}); }
function flat(mat, x, y, z, w, d, ry = 0) { const q = add(new T.PlaneGeometry(w, d), mat, x, y, z); q.rotation.set(-Math.PI / 2, 0, ry); q.castShadow = false; }
const RED = M(0xc8201c, .45), BLK = M(0x1c1c1c, .5), YEL = M(0xf0b91a, .45), CU = M(0xc77b3a, .35, .12), TIN = M(0xd4d7db, .3, .12), PCB = M(0x1f5b3a, .6), CHIP = M(0x161616, .6), BRASS = M(0xd9b75a, .35, .12), TAPE = M(0xe9e2c8, .8);
// battery
box(-196, 12, 0, 74, 24, 34, M(0x27486f, .5)); flat(text(["11.1 V   3S", "battery"], 56, 26, "#fff", "#27486f", 8), -196, 24.2, 0, 56, 26);
wire([[-159, 14, -6], [-150, 14, -8], [-142, 8, -5]], 2, RED); wire([[-159, 14, 6], [-150, 14, 8], [-142, 8, 5]], 2, BLK);
// yellow plug, a little apart: it is the switch
box(-135, 8, 0, 14, 9, 17, YEL); box(-116, 8, 0, 15, 9, 17, YEL); for (const z of [-4, 4]) cyl(-126, 8, z, 1.6, 7, BRASS);
// fused lead
wire([[-109, 8, -5], [-100, 6, -14], [-92, 6, -16]], 2, RED); box(-79, 7, -16, 26, 12, 12, BLK); box(-79, 14, -16, 15, 5, 5, new T.MeshStandardMaterial({color: 0xd22a2a, roughness: .2, transparent: true, opacity: .85})); flat(text(["10"], 9, 4.6, "#fff", "#b51f1f", 4), -79, 16.7, -16, 9, 4.6);
wire([[-66, 6, -16], [-56, 4, -15], [-46, 5, -13]], 2, RED); wire([[-109, 8, 5], [-96, 4, 14], [-70, 3, 15], [-46, 5, 13]], 2, BLK);
cyl(-42, 5, -13, 1.1, 8, CU); cyl(-42, 5, 13, 1.1, 8, CU);
function clip(x, z, dir, m) { // crocodile clip in a coloured sleeve, the jaws point to dir
  const g = new T.Group(); g.position.set(x, 5, z); if (dir < 0) g.rotation.y = Math.PI; s.add(g); 
  const sl = new T.Mesh(new T.CylinderGeometry(2.6, 4.2, 17, 28), m); sl.rotation.z = -Math.PI / 2; sl.scale.z = 1; sl.castShadow = true; sl.position.x = 0; g.add(sl);
  for (const k of [-1, 1]) { const j = new T.Mesh(new T.BoxGeometry(11, 1, 3.6), TIN); j.position.set(12, k * 1.5, 0); j.rotation.z = -k * .16; j.castShadow = true; g.add(j); for (let i = 0; i < 4; i++) { const t = new T.Mesh(new T.ConeGeometry(.6, 1.2, 6), TIN); t.position.set(10 + i * 2, k * .7, 0); if (k > 0) t.rotation.z = Math.PI; g.add(t); } } return g; }
// clip leads battery wire -> converter
for (const [z, m] of [[-13, RED], [13, BLK]]) { clip(-24, z, -1, m); wire([[-15.500, 5, z], [-8, 6, z * 1.05], [-1, 4.5, z * .8]], 1.3, m); }
// converter
const C = new T.Group(); C.position.set(17, 4, 0); s.add(C); box(0, 0, 0, 34, 1.6, 26, PCB, 0, C); box(-2, 3.6, -4, 11, 6, 11, M(0x5a5d61, .5), 0, C); box(-8, 1.6, 7, 6, 1.8, 5, CHIP, 0, C); cyl(9, 2.6, 6, 3.2, 3.6, M(0x3568a8, .4), "y", C); cyl(9, 4.6, 6, 1.7, .5, BRASS, "y", C); box(9, 4.95, 6, 3, .3, .5, CHIP, 0, C); box(8, 1.8, -7, 5, 2, 3, M(0xb79b6c), 0, C); for (const x of [-15, 15]) for (const z of [-10.500, 10.5]) { cyl(x, .9, z, 1.7, .3, TIN, "y", C); }
box(-1, 1, 15.5, 30, .5, 6, TAPE, 0, C); { const q = new T.Mesh(new T.PlaneGeometry(29, 5.6), text(["8.0 V"], 29, 5.6, "#000", "#e9e2c8", 4.8)); q.rotation.x = -Math.PI / 2; q.position.set(-1, 1.35, 15.5); C.add(q); }
for (const [z, m] of [[-10.5, RED], [10.5, BLK]]) { wire([[32, 5.4, z], [38, 7, z * 1.05], [48, 5, z * 1.2]], 1.1, m); cyl(51, 5, z * 1.2, .8, 7, CU); clip(68, z * 1.2, -1, m); wire([[76, 5, z * 1.2], [92, 3, z * 1.7], [110, 4, z * 1.5], [124, 8, z * .75]], 1.2, m); { const g = clip(135, z * .56, 1, m); g.position.y = 9; } }
// motor: round can, gear box, long thread, tape across
box(153, 9, -5, 5, 5, .7, BRASS); box(153, 9, 5, 5, 5, .7, BRASS); cyl(170, 10, 0, 9.5, 32, TIN, "x", s, 60); box(192, 10, 0, 13, 20, 19, BRASS); cyl(222, 10, 0, 2.2, 48, TIN); for (let i = 0; i < 30; i++) { const t = new T.Mesh(new T.TorusGeometry(2.25, .35, 6, 22), TIN); t.rotation.y = Math.PI / 2; t.position.set(200 + i * 1.52, 10, 0); s.add(t); }
{ const sh = new T.Mesh(new T.CylinderGeometry(10, 10, 11, 40, 1, true, 0, Math.PI), new T.MeshStandardMaterial({color: 0xe9e2c8, roughness: .8, side: T.DoubleSide})); sh.rotation.set(0, 0, Math.PI / 2); sh.position.set(170, 10, 0); s.add(sh); for (const z of [-19, 19]) box(170, .4, z, 11, .5, 20, TAPE); for (const z of [-9.9, 9.9]) box(170, 5, z, 11, 10, .4, TAPE); }
r.render(s, cam);
window.shoot = a => a.map(([x, y, z]) => { const v = new T.Vector3(x, y, z).project(cam); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; });
