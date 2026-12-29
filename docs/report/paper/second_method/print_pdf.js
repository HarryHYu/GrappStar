// node print_pdf.js   FORECAST_ONE_DRILL.html -> .pdf, one A4 page
const { chromium } = require('playwright'), p = require('path');
(async () => { const b = await chromium.launch(), g = await b.newPage(); await g.goto('file://' + p.resolve(__dirname, 'FORECAST_ONE_DRILL.html')); await g.pdf({ path: p.resolve(__dirname, 'FORECAST_ONE_DRILL.pdf'), preferCSSPageSize: true, printBackground: true }); await b.close(); })();
