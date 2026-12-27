const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const {resolve}=require('node:path');
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH || undefined});
  try {
    const page=await browser.newPage({offline:true,viewport:{width:1280,height:900}});
    const errors=[];
    page.on('pageerror',err=>errors.push(err.message));
    page.setDefaultTimeout(5000);
    await page.goto(pathToFileURL(resolve('index.html')).href);
    assert.match(await page.locator('#notice').innerText(),/SYNTHETIC/);
    await page.getByRole('button',{name:'Metadata Quality',exact:true}).click();
    assert.doesNotMatch(await page.locator('#observatory').innerText(),/start_date/);
    await page.locator('a[href="pilot.html"]').click();
    await page.waitForURL('**/pilot.html');
    assert.match(await page.locator('#availability').innerText(),/788/);
    await page.selectOption('#start','1992');
    assert.match(await page.locator('#period').innerText(),/983 papers · 848 open/);
    await page.selectOption('#start','2025');
    await page.selectOption('#end','2025');
    assert.match(await page.locator('#period').innerText(),/144 papers · 137 open/);
    await page.setViewportSize({width:390,height:844});
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    assert.deepEqual(errors,[]);
    console.log('Offline pilot navigation, date filters and mobile layout passed');
  } finally {await browser.close()}
})();
