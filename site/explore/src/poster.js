// The first picture a visitor sees while the model loads, taken from the page itself: node src/poster.js [FOLDER]   (needs playwright and ImageMagick)
const { chromium } = require('playwright'), path = require('path'), fs = require('fs'), { execFileSync } = require('child_process');
(async () => {
  const dir = path.resolve(process.argv[2] || '.'), b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  for (const [name, width, height, scale] of [['poster', 390, 844, 1.5], ['poster_wide', 1440, 900, 0.8]]) {
    const p = await b.newPage({ viewport: { width, height }, deviceScaleFactor: scale }), png = path.join(dir, name + '.png');
    for (const f of ['poster.jpg', 'poster_wide.jpg']) if (!fs.existsSync(path.join(dir, f))) fs.writeFileSync(path.join(dir, f), '');
    await p.addInitScript(() => { window.GS_SHOTS = true; }); await p.goto('file://' + dir + '/index.html'); await p.waitForFunction(() => window.GS && GS.full, null, { timeout: 60000 });
    await p.evaluate(() => { if (document.querySelector('#walk') && !document.querySelector('#walk').hidden) GS.buildShow(1); }); await p.addStyleTag({ content: 'header,footer,#names{visibility:hidden}' }); await p.evaluate(() => GS.settle()); await p.waitForTimeout(500);
    await p.screenshot({ path: png }); execFileSync('convert', [png, '-interlace', 'JPEG', '-quality', '56', path.join(dir, name + '.jpg')]); fs.unlinkSync(png); await p.close();
  }
  await b.close();
})();
