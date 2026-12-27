const assert = require('node:assert/strict');
const fs = require('node:fs');
const {resolve} = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

(async () => {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH || undefined});
  try {
    const page = await browser.newPage({offline:true,viewport:{width:1280,height:950}});
    const errors = [];
    page.setDefaultTimeout(5000);
    page.on('pageerror',err=>errors.push(err.message));
    await page.goto(pathToFileURL(resolve('index.html')).href);
    await page.getByRole('button',{name:'Global Health Equity'}).click();
    const view = page.locator('#equity');
    await view.locator('[data-kind=site]').click();
    assert.match(await view.innerText(),/No research location evidence/);
    await view.locator('input').setInputFiles('docs/demo-geography.json');
    await view.getByText(/5 of .* awards have a single classified/).waitFor();
    await view.locator('[data-kind=affiliation]').click();
    const [download] = await Promise.all([page.waitForEvent('download'),view.getByText('Export comparison (JSON)').click()]);
    const result = JSON.parse(fs.readFileSync(await download.path(),'utf8'));
    assert.equal(result.paired[0].affiliation,'High income');
    assert.equal(result.paired[0].site,'Lower middle income');
    assert.equal(result.dataset_type,'synthetic_demo');
    await view.screenshot({path:'docs/screenshots/equity.png'});
    await page.locator('#search').fill('DEMO-001');
    assert.match(await view.innerText(),/1 of 1 awards/);
    await view.locator('select').selectOption('all');
    await page.locator('#clear').click();
    assert.match(await view.innerText(),/180 awards in this comparison/);
    await page.setViewportSize({width:390,height:844});
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth));
    if (process.argv[2]) {
      await page.locator('#file').setInputFiles(process.argv[2]);
      await view.getByText(/397 awards in this comparison/).waitFor();
      assert.match(await view.locator('[data-kind=recipient]').innerText(),/38 \/ 397/);
      assert.match(await view.locator('[data-kind=site]').innerText(),/0 \/ 397/);
      assert.match(await view.locator('[data-kind=affiliation]').innerText(),/0 \/ 397/);
    }
    assert.deepEqual(errors,[]);
    console.log('Offline equity controls, reviewed evidence, export and mobile layout passed.');
  } finally {
    await browser.close();
  }
})();
