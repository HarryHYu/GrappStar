// The page's own 6 s loop (turning, coming apart), 720 x 720, for a front page or a post: node src/loop.js [FOLDER]   (needs playwright and ffmpeg)
const { chromium } = require('playwright'), path = require('path'), fs = require('fs'), os = require('os'), { execFileSync } = require('child_process');
(async () => {
  const dir = path.resolve(process.argv[2] || '.'), out = path.join(dir, 'media'), tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'loop-')); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 720, height: 720 } });
  await p.addInitScript(() => { window.GS_SHOTS = true; }); await p.goto('file://' + dir + '/index.html'); await p.waitForFunction(() => window.GS && GS.full !== false, null, { timeout: 60000 });
  for (let i = 0; i < 144; i++) { await p.evaluate(u => GS.loopFrame(u), i / 144); await p.screenshot({ path: path.join(tmp, String(i).padStart(3, '0') + '.png') }); }
  await b.close();
  execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-framerate', '24', '-i', path.join(tmp, '%03d.png'), '-c:v', 'libx264', '-preset', 'veryslow', '-crf', '25', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path.join(out, 'loop.mp4')]);
  execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-i', path.join(tmp, '000.png'), '-q:v', '4', path.join(out, 'loop.jpg')]); fs.rmSync(tmp, { recursive: true });
})();
