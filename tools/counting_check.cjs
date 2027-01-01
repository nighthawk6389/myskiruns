// What a visit sends to Vercel Web Analytics (src/analytics.ts, src/arrival.ts, scripts/landingPages.ts), in the real
// app on a desktop and a phone: the landing pages count their visits; the home page opens no resort by itself; Resort opened, Run tapped (once a visit) and Run
// marked say the resort and how the visit began. Vercel's script is stood in for here, so nothing is sent: what the
// page hands it is read instead.
//
// Only a build made as on Vercel counts anything:
//   VERCEL=1 npx vite build --outDir work/dist-vercel --emptyOutDir
//   (node tools/serve_dist.cjs work/dist-vercel 4198 > work/serve-vercel.log 2>&1 &)   # its own subshell
//   PLAYWRIGHT_PATH=$(npm root -g)/playwright node tools/counting_check.cjs http://localhost:4198 [--out work/counting]
//
// Prints PASS/FAIL lines and exits 1 on any failure.
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const base = (process.argv[2] || 'http://localhost:4198').replace(/\/$/, '');
const out = arg('--out', path.join(root, 'work/counting'));
fs.mkdirSync(out, { recursive: true });

const results = [];
const ok = (what, cond, extra = '') => results.push(`${cond ? 'PASS' : 'FAIL'} ${what}${extra ? ` (${extra})` : ''}`);
const DEVICES = {
  desktop: { viewport: { width: 1280, height: 800 } },
  phone: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
};
const AD = '/?resort=stowe&utm_source=google&utm_medium=cpc&utm_campaign=trail-maps-west';

async function run(browser, device) {
  const ctx = await browser.newContext({ ...DEVICES[device], serviceWorkers: 'block' });
  let scripts = 0;
  await ctx.route((u) => u.hostname !== 'localhost', (r) => r.abort());
  await ctx.route('**/_vercel/insights/script.js', (r) => { scripts++; return r.fulfill({ contentType: 'text/javascript', body: '' }); });
  await ctx.route('**/api/region', (r) => r.fulfill({ json: { ask: false } }));
  await ctx.route('**/api/marks', (r) => r.fulfill({ json: {} }));
  const page = await ctx.newPage();
  page.on('pageerror', (e) => ok(`${device}: no errors`, false, e.message));
  const events = () => page.evaluate(() => (window.vaq ?? []).filter((a) => a[0] === 'event').map((a) => [a[1].name, a[1].data]));
  const named = async (n) => (await events()).filter((e) => e[0] === n).map((e) => JSON.stringify(e[1]));
  const loaded = () => page.locator('[data-map-ui]').first().waitFor().then(() => page.waitForTimeout(1500));
  const is = (what, got, want) => ok(`${device}: ${what}`, JSON.stringify(got) === JSON.stringify(want.map((w) => JSON.stringify(w))), got.join(' '));

  for (const p of ['/stowe-trail-map/', '/trail-maps/', '/privacy/']) {
    scripts = 0;
    await page.goto(base + p, { waitUntil: 'load' });
    ok(`${device}: ${p} counts its visit once`, scripts === 1, String(scripts));
  }

  // from a landing page into the app
  await page.goto(`${base}/stowe-trail-map/`, { waitUntil: 'load' });
  scripts = 0;
  await page.locator('a.cta').first().click();
  await loaded();
  ok(`${device}: the app counts its visit once`, scripts === 1, String(scripts));
  is('opened from a landing page', await named('Resort opened'), [{ resort: 'stowe', from: 'trail map page' }]);

  await page.goto(`${base}/`, { waitUntil: 'load', referer: undefined });
  await loaded();
  const home = await named('Resort opened');
  ok(`${device}: opened at the last resort used, on the plain address`, home.length === 1 && JSON.parse(home[0]).from === 'home page', home.join(' '));
  await page.screenshot({ path: path.join(out, `${device}-home.png`) });

  // someone new: the home page opens no resort by itself, and the one picked there is counted as from it
  const first = await (await browser.newContext({ ...DEVICES[device], serviceWorkers: 'block' })).newPage();
  await first.context().route((u) => u.hostname !== 'localhost', (r) => r.abort());
  await first.context().route('**/_vercel/insights/script.js', (r) => r.fulfill({ contentType: 'text/javascript', body: '' }));
  await first.context().route('**/api/region', (r) => r.fulfill({ json: { ask: false } }));
  const openedThere = () => first.evaluate(() => (window.vaq ?? []).filter((a) => a[0] === 'event' && a[1].name === 'Resort opened').map((a) => a[1].data));
  await first.goto(`${base}/`, { waitUntil: 'networkidle' });
  const before = await openedThere();
  await first.locator('section[aria-labelledby=mountains] a').first().click();
  await first.locator('[data-map-ui]').first().waitFor();
  await first.waitForTimeout(500);
  const after = await openedThere();
  ok(`${device}: a resort picked on the home page`, before.length === 0 && JSON.stringify(after) === '[{"resort":"vail","from":"home page"}]', JSON.stringify(after));
  await first.context().close();

  // from an ad: two taps on runs, then one marked
  await page.goto(base + AD, { waitUntil: 'load' });
  await loaded();
  const from = 'ad: trail-maps-west';
  is('opened from an ad', await named('Resort opened'), [{ resort: 'stowe', from }]);
  // the middle of each run's line, where the map itself is on top (not a button over it)
  const map = await page.evaluate(() => [...document.querySelectorAll('svg polyline')].map((p) => {
    const box = p.getBoundingClientRect();
    if (Math.max(box.width, box.height) < 25) return null;
    const q = p.getPointAtLength(p.getTotalLength() / 2).matrixTransform(p.getScreenCTM());
    const top = document.elementFromPoint(q.x, q.y);
    return top && p.closest('svg').parentElement.parentElement.contains(top) && !top.closest('[data-map-ui]') ? { x: q.x, y: q.y } : null;
  }).filter(Boolean));
  const tap = (q) => (device === 'phone' ? page.touchscreen.tap(q.x, q.y) : page.mouse.click(q.x, q.y)).then(() => page.waitForTimeout(400));
  ok(`${device}: nothing tapped yet`, (await named('Run tapped')).length === 0 && map.length > 10, `${map.length} runs on screen`);
  const mark = page.getByRole('button', { name: 'Skied it' });
  let sheets = 0;
  for (const q of [map[Math.floor(map.length / 3)], map[Math.floor(map.length / 2)]]) {
    await tap(q);
    if (await mark.first().isVisible()) sheets++;
    if (sheets < 2) await page.keyboard.press('Escape');
  }
  ok(`${device}: taps open a run's sheet`, sheets >= 1, `${sheets} of 2`);
  is('the first tap on a run, once', await named('Run tapped'), [{ resort: 'stowe', from }]);
  await page.screenshot({ path: path.join(out, `${device}-tapped.png`) });
  if (!(await mark.first().isVisible())) await tap(map[Math.floor(map.length / 3)]);
  await mark.first().click();
  await page.waitForTimeout(300);
  is('a run marked', await named('Run marked'), [{ resort: 'stowe', from }]);
  await ctx.close();
}

(async () => {
  const browser = await chromium.launch();
  await Promise.all(Object.keys(DEVICES).map((d) => run(browser, d).catch((e) => ok(`${d}: ran to the end`, false, e.message.split('\n')[0]))));
  await browser.close();
  console.log(results.join('\n'));
  process.exit(results.some((r) => r.startsWith('FAIL')) ? 1 : 0);
})();
