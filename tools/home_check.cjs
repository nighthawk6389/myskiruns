// Browser check of the home page (src/components/HomePage/, src/home.ts), on a desktop and a phone: someone new sees
// it, without any resort's map or data loading; its search finds a resort, a state's resorts and a trail; its
// mountains and the runs on its picture open the map; Back, a reload and the map's own logo come back to it; someone
// who has been here, a link to a resort and a shared day go straight to a map, as before.
//
//   npm run build && (node tools/serve_dist.cjs dist 4199 > work/serve.log 2>&1 &)   # its own subshell
//   PLAYWRIGHT_PATH=$(npm root -g)/playwright node tools/home_check.cjs http://localhost:4199/ [--out work/home_check]
//
// Prints PASS/FAIL lines and exits 1 on any failure. --out also gets the page's pictures, at twice their size.
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const base = (process.argv[2] || 'http://localhost:4199/').replace(/\/?$/, '/');
const out = arg('--out', path.join(root, 'work/home_check'));
fs.mkdirSync(out, { recursive: true });
const { hero, mountains } = JSON.parse(fs.readFileSync(path.join(root, 'src/components/HomePage/home.json'), 'utf8'));

const results = [];
const ok = (what, cond, extra = '') => results.push(`${cond ? 'PASS' : 'FAIL'} ${what}${extra ? ` (${extra})` : ''}`);
const DEVICES = {
  desktop: { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 },
  phone: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
};

async function run(browser, device) {
  const is = (what, cond, extra) => ok(`${device}: ${what}`, cond, extra);
  const fresh = async (opts) => {
    const ctx = await browser.newContext({ ...DEVICES[device], serviceWorkers: 'block', ...opts });
    const page = await ctx.newPage();
    page.asked = [];
    page.on('pageerror', (e) => is('no errors', false, e.message));
    page.on('request', (r) => page.asked.push(new URL(r.url()).pathname));
    return page;
  };
  const h1 = (p) => p.getByRole('heading', { level: 1, name: 'Mark every run you ski' });
  const resort = (p) => p.getByRole('button', { name: /Change resort/ });
  const opened = async (p, name) => {
    await p.locator('[data-map-ui]').first().waitFor({ timeout: 30000 });
    return (await resort(p).getAttribute('aria-label')).includes(`Resort: ${name}.`);
  };
  const box = (p) => p.getByRole('combobox', { name: 'Search resorts and trails' });

  // someone new
  const page = await fresh();
  await page.goto(base, { waitUntil: 'networkidle' });
  is('someone new sees the home page', await h1(page).isVisible());
  const heavy = page.asked.filter((u) => u.startsWith('/maps/') || /\/(trails|trailPaths)-/.test(u));
  is('no map or run list loads with it', heavy.length === 0, heavy.slice(0, 3).join(' '));
  is('the tab has the site\'s title', /^Ski Trail Maps for \d+ Resorts/.test(await page.title()), await page.title());
  const wide = await page.evaluate(() => { const e = document.querySelector('h1').closest('[class*=page]'); return e.scrollWidth - e.clientWidth; });
  is('nothing sticks out sideways', wide <= 0, `${wide}px`);
  await page.waitForTimeout(5200); // the runs are drawn
  await page.screenshot({ path: path.join(out, `${device}-first-screen.png`) });

  // every name on the picture is whole, and apart from the others (on the narrowest phones too)
  const width = device === 'phone' ? 360 : DEVICES[device].viewport.width;
  await page.setViewportSize({ ...DEVICES[device].viewport, width });
  const tags = await page.getByRole('button', { name: /: open it on the map$/ }).evaluateAll((els) =>
    els.filter((e) => e.offsetParent).map((e) => { const r = e.getBoundingClientRect(); return [e.textContent, r.left, r.right, r.top, r.bottom]; }));
  await page.setViewportSize(DEVICES[device].viewport);
  const clash = tags.some((a, i) => tags.some((b, j) => i < j && a[1] < b[2] && b[1] < a[2] && a[3] < b[4] && b[3] < a[4]));
  is('the run names on the picture are whole and apart', tags.length >= 3 && !clash && tags.every((t) => t[1] >= 0 && t[2] <= width), tags.map((t) => t[0]).join(', '));

  // everything but the picture starts at one edge, on the widest screens too, and no line of a heading is one word alone
  for (const w of device === 'phone' ? [360, 390] : [1280, 1440, 1920, 2560]) {
    await page.setViewportSize({ ...DEVICES[device].viewport, width: w });
    const { edges, last } = await page.evaluate(() => {
      const left = (e) => Math.round(e.getBoundingClientRect().left);
      const h2 = document.querySelector('h2');
      const words = [...h2.firstChild.data.matchAll(/\S+/g)].map((m) => { const r = document.createRange(); r.setStart(h2.firstChild, m.index); r.setEnd(h2.firstChild, m.index + m[0].length); return Math.round(r.getBoundingClientRect().top); });
      return {
        edges: [document.querySelector('header').firstElementChild, document.querySelector('h1'), document.querySelector('input[role=combobox]'), h2, document.querySelector('main li a') ?? document.querySelector('li a'), document.querySelector('footer').firstElementChild].map(left),
        last: words.filter((t) => t === words.at(-1)).length,
      };
    });
    is(`at ${w}px everything starts at one edge`, new Set(edges).size === 1, edges.join(', '));
    is(`at ${w}px "Start with a mountain you know" ends on more than one word`, last > 1, `${last}`);
  }
  // the hint in the search box is whole, on the narrowest phones too
  for (const w of device === 'phone' ? [320, 360, 375, 390] : [1280]) {
    await page.setViewportSize({ ...DEVICES[device].viewport, width: w });
    // (typed in at the hint's size for a moment: the browser then says whether it overflows, its clear button counted)
    const [need, room] = await box(page).evaluate((e) => {
      e.style.fontSize = getComputedStyle(e, '::placeholder').fontSize;
      e.value = e.placeholder;
      const size = [e.scrollWidth, e.clientWidth];
      e.value = '';
      e.style.fontSize = '';
      return size;
    });
    is(`at ${w}px the search box shows its whole hint`, need <= room, `${need} of ${room}px`);
  }
  await page.setViewportSize(DEVICES[device].viewport);

  // the search: open on a click, closed by Escape and a click outside
  const list = page.getByRole('listbox', { name: 'Resorts' });
  await box(page).click();
  is('a click in the search box lists every resort', (await list.getByRole('option').count()) >= 135);
  await page.screenshot({ path: path.join(out, `${device}-search.png`) });
  await page.keyboard.press('Escape');
  is('Escape closes the list', !(await list.isVisible()));
  await box(page).fill('vermont');
  const vt = await list.getByRole('option').allInnerTexts();
  is('a state lists its resorts', vt.length >= 5 && vt.slice(0, 5).every((t) => t.includes('Vermont')), vt.slice(0, 5).map((t) => t.split('\n')[0]).join(', '));
  await h1(page).click();
  is('a click elsewhere closes the list', !(await list.isVisible()));
  await box(page).fill('vail');
  await page.keyboard.press('Enter');
  is('typing a resort and Enter opens it', await opened(page, 'Vail'));
  is('the tab is titled by it', (await page.title()).startsWith('Vail Trail Map'), await page.title());

  // and back
  await page.goBack();
  await h1(page).waitFor();
  is('Back comes back to the home page', (await page.title()).startsWith('Ski Trail Maps'));
  await page.reload();
  await h1(page).waitFor();
  is('a reload there stays there', true);
  await page.goForward();
  is('Forward goes back to the map', await opened(page, 'Vail'));
  await page.reload();
  is('a reload on the map stays on it', await opened(page, 'Vail'), page.url());
  await page.goto('about:blank');
  await page.goto(base);
  is('the next visit starts at the last mountain', await opened(page, 'Vail'));
  await page.screenshot({ path: path.join(out, `${device}-map.png`) });
  await page.getByRole('button', { name: 'My Ski Runs home page' }).click();
  await h1(page).waitFor();
  is("the map's logo opens the home page", page.url() === `${base}?home`, page.url());

  // a trail found from here opens on its map
  await box(page).fill('corbet');
  const hit = page.getByRole('group', { name: 'Trails' }).getByRole('option').first();
  await hit.waitFor({ timeout: 30000 });
  await page.screenshot({ path: path.join(out, `${device}-trail.png`) });
  const found = (await hit.getAttribute('aria-label')).split(',')[0];
  await hit.click();
  const sheet = page.getByRole('dialog', { name: 'Trails here' });
  await sheet.waitFor({ timeout: 30000 });
  is('a trail found opens on its map', (await opened(page, 'Jackson Hole')) && (await sheet.textContent()).includes(found), found);

  // a run on the picture, and a mountain
  await page.getByRole('button', { name: 'My Ski Runs home page' }).click();
  const tagged = hero.day.flat().find((r) => r.tag && r.id.startsWith('gros'));
  await page.getByRole('button', { name: new RegExp(`^${tagged.tag[0]} at`) }).click();
  await sheet.waitFor({ timeout: 30000 });
  is('a run on the picture opens on the map', (await opened(page, 'Jackson Hole')) && (await sheet.textContent()).includes(tagged.name), tagged.name);
  await page.getByRole('button', { name: 'My Ski Runs home page' }).click();
  const tiles = page.locator('section[aria-labelledby=mountains] li a');
  is('the mountains are there', (await tiles.count()) === mountains.length);
  await tiles.filter({ hasText: 'Killington' }).click();
  is('a mountain opens its map', await opened(page, 'Killington'));
  is('no run is left open from before', !(await sheet.isVisible()));
  await page.context().close();

  // straight to a map, with no home page
  const link = await fresh();
  await link.goto(`${base}?resort=stowe`);
  is('a link to a resort opens it', await opened(link, 'Stowe'));
  await link.goto(base);
  is('and the next visit starts there', await opened(link, 'Stowe'));
  await link.context().close();
  const trips = await fresh();
  await trips.addInitScript(() => localStorage.setItem('myskiruns.trips', JSON.stringify({ version: 1, activeTripId: null, trips: [
    { id: 'trip-1', name: 'Alta', resortId: 'alta', startDate: '2026-12-30', createdAt: '2026-12-30T09:00:00.000Z', runs: [] }] })));
  await trips.goto(base);
  is('someone with trips starts at their mountain', await opened(trips, 'Alta'));
  await trips.context().close();

  // an ad for the site: its address is kept for the tag, and the page can be scrolled to its end by keyboard and reads in one piece
  const ad = await fresh({ reducedMotion: 'reduce' });
  await ad.goto(`${base}?utm_source=google&utm_medium=cpc&utm_campaign=ski-run-tracker&gclid=abc`, { waitUntil: 'networkidle' });
  is('an ad for the site opens the home page', await h1(ad).isVisible());
  is('with less motion asked for, the runs are there at once', await ad.getByRole('button', { name: /^Rendezvous Trail at/ }).evaluate((e) => getComputedStyle(e).opacity === '1'));
  const tall = await ad.evaluate(() => document.querySelector('h1').closest('[class*=page]').scrollHeight);
  await ad.setViewportSize({ ...DEVICES[device].viewport, height: tall });
  await ad.waitForFunction(() => [...document.images].every((i) => i.complete && i.naturalWidth > 0));
  await ad.screenshot({ path: path.join(out, `${device}-whole-page.png`) });
  await ad.setViewportSize(DEVICES[device].viewport);
  await tilesOf(ad).first().click();
  await opened(ad, 'Vail');
  is("the ad's own address is kept", ad.url().endsWith('/?utm_source=google&utm_medium=cpc&utm_campaign=ski-run-tracker&gclid=abc'), ad.url());
  await ad.context().close();
}
const tilesOf = (p) => p.locator('section[aria-labelledby=mountains] li a');

(async () => {
  const browser = await chromium.launch();
  await Promise.all(Object.keys(DEVICES).map((d) => run(browser, d).catch((e) => ok(`${d}: ran to the end`, false, e.message.split('\n')[0]))));
  await browser.close();
  for (const r of results.sort()) console.log(r);
  process.exit(results.some((r) => r.startsWith('FAIL')) ? 1 : 0);
})();
