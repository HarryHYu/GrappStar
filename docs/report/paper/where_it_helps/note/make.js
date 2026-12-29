// paper.html -> paper.pdf.  node make.js  (needs playwright with chromium)
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(), g = await b.newPage(); await g.goto('file://' + __dirname + '/paper.html'); await g.waitForTimeout(500);
  await g.pdf({ path: __dirname + '/paper.pdf', preferCSSPageSize: true, printBackground: true, displayHeaderFooter: true, headerTemplate: '<i></i>', footerTemplate: "<div style='font:7.5pt Arial;width:100%;text-align:center'><span class=pageNumber></span></div>" }); await b.close(); })();
