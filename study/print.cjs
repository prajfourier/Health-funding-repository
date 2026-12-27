// Optional print step. The HTML report embeds all four figures.
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const {resolve} = require('node:path');
const {pathToFileURL} = require('node:url');
const {mkdirSync} = require('node:fs');

(async () => {
  const out = resolve(__dirname, '../output');
  mkdirSync(resolve(out, 'pdf'), {recursive: true});
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH || undefined});
  try {
    const page = await browser.newPage({offline:true});
    await page.emulateMedia({media:'print'});
    await page.goto(pathToFileURL(resolve(out, 'maternal_health/report.html')).href);
    const spaces = await page.locator('section').evaluateAll(sections => sections.map(s => {
      const foot = s.querySelector('footer');
      return foot.getBoundingClientRect().top - foot.previousElementSibling.getBoundingClientRect().bottom;
    }));
    console.log('Clearance above footers (px)', spaces);
    if (spaces.length !== 4 || spaces.some(n => n < 5)) throw Error('Check report layout');
    await page.pdf({path:resolve(out, 'pdf/maternal_health.pdf'), preferCSSPageSize:true,
                    printBackground:true, tagged:true});
  } finally {
    await browser.close();
  }
})();
