// Speech tag picker (Studio) and tag library (Voice Lab) check. Run against a live server:
// PLAYWRIGHT_MODULE=... NV_URL=http://127.0.0.1:8772 node tests/browser_tags.cjs
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const assert = require('node:assert/strict');

const BASE = process.env.NV_URL || 'http://127.0.0.1:8772';
const SHOTS = process.env.NV_SHOTS || '/Users/dellcbyerllc/.gg/goals/voicestudio-ui';

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  try {
    await page.goto(BASE + '/studio.html');
    await page.evaluate(() => localStorage.clear());
    await page.reload();
    await page.click('#add');
    const ta = page.locator('.linecard textarea').first();
    await ta.fill('Hello there friend');
    await ta.evaluate((t) => t.setSelectionRange(6, 6));
    const btn = page.getByRole('button', { name: /Insert a speech tag into line 1/ });
    await btn.click();
    assert.equal(await btn.getAttribute('aria-expanded'), 'true');
    const list = page.locator('.tagpick [role=listbox]').first();
    await list.locator('[role=option]').first().waitFor();
    for (const g of ['Sounds', 'Delivery', 'Timing', 'Hesitations', 'Word'])
      assert.ok(await list.getByText(g, { exact: true }).count(), g);
    const off = list.locator('[data-tag="uh-huh"]');
    assert.equal(await off.getAttribute('aria-disabled'), 'true');
    assert.match(await off.textContent(), /Not available/);
    await page.locator('.tagpick input[type=search]').first().fill('laugh');
    const n = await list.locator('[role=option]').count();
    assert.ok(n >= 1 && n < 5, 'search filters: ' + n);
    await page.screenshot({ path: SHOTS + '/v3-tags-picker.png' });
    await page.keyboard.press('Enter');
    assert.equal(await ta.inputValue(), 'Hello [laugh] there friend');
    assert.ok(await ta.evaluate((t) => document.activeElement === t));
    await btn.click();
    await page.keyboard.press('Escape');
    assert.equal(await btn.getAttribute('aria-expanded'), 'false');
    await ta.fill('Hi [zzz] there');
    assert.match(await page.locator('.linecard .warn').first().textContent(), /will be removed/);

    await page.goto(BASE + '/voicelab.html#tags', { waitUntil: 'domcontentloaded' });
    await page.locator('#tagList .taggroup').first().waitFor();
    assert.equal(await page.locator('#tagList h3').count(), 5);
    await page.fill('#tagSearch', 'beat');
    const item = page.locator('#tagList [data-tag="beat"]');
    await item.getByRole('button').click();
    await page.waitForFunction(() => document.getElementById('tagStatus').textContent.startsWith('Playing'), null, {
      timeout: 120000,
    });
    assert.ok(await page.evaluate(() => /** @type {HTMLAudioElement} */ (document.getElementById('tagAudio')).src));
    await page.fill('#tagSearch', '');
    await page.screenshot({ path: SHOTS + '/v3-tags-library.png' });
    assert.deepEqual(errors, []);
    console.log('browser_tags: ok');
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
