// The visitor's say over Google's tag (public/google-choice.js), in the real app and on a landing page, on a desktop
// and a phone: where /api/region says to ask, the question shows and nothing is asked of Google before "Allow", nor
// ever after "No thanks"; elsewhere the tag runs and "Cookie settings" turns it off, deleting its cookies; the answer
// is kept a year and reaches other tabs; Global Privacy Control is a no; a shared day's page never has the tag.
// Google and /api/region are stood in for here: nothing is sent to either.
//
// Only a build made as on Vercel has the tag:
//   VERCEL=1 npx vite build --outDir work/dist-vercel --emptyOutDir
//   (node tools/serve_dist.cjs work/dist-vercel 4198 > work/serve-vercel.log 2>&1 &)   # its own subshell
//   PLAYWRIGHT_PATH=$(npm root -g)/playwright node tools/google_choice_check.cjs http://localhost:4198 [--out work/google_choice]
//
// Prints PASS/FAIL lines and exits 1 on any failure.
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const base = (process.argv[2] || 'http://localhost:4198').replace(/\/$/, '');
const out = arg('--out', path.join(root, 'work/google_choice'));
fs.mkdirSync(out, { recursive: true });

const results = [];
const ok = (what, cond, extra = '') => results.push(`${cond ? 'PASS' : 'FAIL'} ${what}${extra ? ` (${extra})` : ''}`);
const errors = [];
const KEY = 'myskiruns.googleTag';
const DEVICES = {
  desktop: { viewport: { width: 1280, height: 800 } },
  phone: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
};
// stands in for gtm.js: keeps what the tag keeps on a site, and what it was told first
const TAG = `document.cookie='_gcl_au=1.1.1;path=/;max-age=9999';localStorage.setItem('_gcl_ls','{}');
window.tag={first:[...dataLayer[0]],told:()=>[...dataLayer].map((a)=>[...a].slice(0,2).join(' '))};`;

/** A visitor: what they've asked Google for, and pages. `ask`: /api/region's answer, or 'down'. */
async function visitor(browser, device, { ask, before, sw = 'block' } = {}) {
  const ctx = await browser.newContext({ ...DEVICES[device], serviceWorkers: sw });
  const v = { ctx, google: 0, region: 0, ask };
  await ctx.route((u) => u.hostname !== 'localhost', (r) => {
    v.google++;
    return r.request().url() === 'https://www.googletagmanager.com/gtm.js?id=GTM-P7M3VBMK'
      ? r.fulfill({ contentType: 'text/javascript', body: TAG })
      : r.abort();
  });
  await ctx.route('**/_vercel/**', (r) => r.abort());
  await ctx.route('**/api/region', (r) => {
    v.region++;
    return v.ask === 'down' ? r.abort() : r.fulfill({ json: { ask: v.ask } });
  });
  if (before) await ctx.addInitScript(before.fn, before.arg);
  v.open = async (p) => {
    const page = await ctx.newPage();
    page.on('pageerror', (e) => errors.push(`${device} ${p}: ${e.message}`));
    await page.goto(base + p, { waitUntil: 'load' });
    await page.waitForTimeout(500);
    return page;
  };
  return v;
}
const box = (page) => page.locator('#google-choice');
const kept = (page) => page.evaluate(() => document.cookie.includes('_gcl') || Object.keys(localStorage).some((k) => k.startsWith('_gcl')));
const settle = (page) => page.waitForTimeout(400);

async function asked(browser, device, where, p) {
  const at = `${device}, ${where}`;
  const v = await visitor(browser, device, { ask: true });
  let page = await v.open(p);
  ok(`${at}: asked where the place needs it`, await box(page).isVisible());
  const [no, yes] = await box(page).getByRole('button').evaluateAll((bs) => bs.map((b) => { const r = b.getBoundingClientRect(); return { t: b.textContent, w: Math.round(r.width), h: Math.round(r.height), bg: getComputedStyle(b).backgroundColor }; }));
  ok(`${at}: No and Allow are equal, and big enough to tap`, no.t === 'No thanks' && yes.t === 'Allow' && no.w === yes.w && no.h === yes.h && no.bg === yes.bg && no.h >= 44, JSON.stringify([no, yes]));
  const b = await box(page).boundingBox();
  const size = page.viewportSize();
  ok(`${at}: the question fits the screen`, b.x >= 0 && b.y >= size.height / 2 && b.x + b.width <= size.width && b.y + b.height <= size.height + 1, JSON.stringify(b));
  await page.screenshot({ path: path.join(out, `${device}-${where}-asked.png`) });
  await page.keyboard.press('Tab');
  ok(`${at}: first in the tab order`, await box(page).evaluate((e) => e.contains(document.activeElement)));
  await page.keyboard.press('Escape');
  ok(`${at}: Escape is no answer`, await box(page).isVisible());
  ok(`${at}: nothing from Google while asked`, v.google === 0 && !(await kept(page)));
  await box(page).getByRole('button', { name: 'No thanks' }).click();
  await settle(page);
  ok(`${at}: No closes it, and still nothing from Google`, !(await box(page).isVisible()) && v.google === 0);
  await page.close();
  page = await v.open(p);
  ok(`${at}: not asked again after No`, !(await box(page).isVisible()) && v.google === 0 && v.region === 1);
  await page.locator('[data-cookie-settings]').first().click();
  ok(`${at}: Cookie settings opens it again and says it's off`, (await box(page).innerText()).includes("They're off now"));
  await page.screenshot({ path: path.join(out, `${device}-${where}-settings.png`) });
  await page.keyboard.press('Escape');
  ok(`${at}: Escape leaves it as it was, and gives the focus back`, !(await box(page).isVisible()) && v.google === 0
    && await page.evaluate(() => document.activeElement?.hasAttribute('data-cookie-settings')));
  await page.locator('[data-cookie-settings]').first().click();
  await box(page).getByRole('button', { name: 'Allow' }).click();
  await settle(page);
  ok(`${at}: Allow runs the tag, once`, v.google === 1 && !(await box(page).isVisible()) && await page.evaluate(() => !!window.tag));
  const first = await page.evaluate(() => window.tag.first);
  ok(`${at}: told first that ads may be measured and not personalized`, first[0] === 'consent' && first[1] === 'default' && first[2].ad_storage === 'granted'
    && first[2].ad_user_data === 'granted' && first[2].ad_personalization === 'denied' && first[2].analytics_storage === 'denied', JSON.stringify(first));
  await page.close();
  page = await v.open(p);
  ok(`${at}: the yes is kept`, v.google === 2 && !(await box(page).isVisible()) && v.region === 1);
  await v.ctx.close();
}

async function notAsked(browser, device, where, p) {
  const at = `${device}, ${where}`;
  const v = await visitor(browser, device, { ask: false });
  const page = await v.open(p);
  ok(`${at}: elsewhere the tag runs with no question`, v.google === 1 && !(await box(page).isVisible()) && await kept(page));
  await page.screenshot({ path: path.join(out, `${device}-${where}-not-asked.png`) });
  const other = await v.open('/privacy/');
  ok(`${at}: and in a second tab`, v.google === 2);
  await page.locator('[data-cookie-settings]').first().click();
  ok(`${at}: Cookie settings says it's on`, (await box(page).innerText()).includes("They're on now"));
  await box(page).getByRole('button', { name: 'No thanks' }).click();
  await page.waitForFunction(() => !window.tag, null, { timeout: 5000 }).catch(() => {});
  await page.waitForLoadState('load');
  await other.waitForFunction(() => !window.tag, null, { timeout: 5000 }).catch(() => {});
  await settle(page);
  ok(`${at}: No takes the tag out of the page, with its cookies`, await page.evaluate(() => !window.tag) && !(await kept(page)) && v.google === 2);
  ok(`${at}: and out of the other tab`, await other.evaluate(() => !window.tag));
  await v.ctx.close();
}

async function odd(browser) {
  // the ad goal waits for the answer (src/adGoal.ts)
  const goal = await visitor(browser, 'desktop', { ask: true });
  let page = await goal.open('/?resort=stowe&trail=nose-dive');
  await page.getByRole('dialog', { name: 'Trails here' }).getByRole('checkbox').or(page.getByRole('dialog', { name: 'Trails here' }).getByRole('button', { name: /mark|ski/i })).first().click();
  await settle(page);
  const queued = await page.evaluate(() => window.dataLayer.filter((a) => a[1] === 'conversion').length);
  ok('a run marked before the answer waits in the page', queued === 1 && goal.google === 0, `${queued} queued, ${goal.google} asked of Google`);
  await box(page).getByRole('button', { name: 'Allow' }).click();
  await settle(page);
  const told = await page.evaluate(() => window.tag?.told());
  ok('and is counted on Allow, after the consent', goal.google === 1 && told?.[0] === 'consent default' && told.includes('event conversion'), JSON.stringify(told));
  await goal.ctx.close();

  const gpc = await visitor(browser, 'desktop', { ask: false, before: { fn: () => Object.defineProperty(Navigator.prototype, 'globalPrivacyControl', { get: () => true }) } });
  page = await gpc.open('/');
  ok('Global Privacy Control is a no, without asking', gpc.google === 0 && !(await box(page).isVisible()) && gpc.region === 0);
  await page.locator('[data-cookie-settings]').first().click();
  await box(page).getByRole('button', { name: 'Allow' }).click();
  await settle(page);
  ok('unless the visitor allows it here', gpc.google === 1);
  await gpc.ctx.close();

  const old = await visitor(browser, 'desktop', { ask: true, before: { fn: () => { document.cookie = '_gcl_au=1.1.1;path=/;max-age=9999'; } } });
  page = await old.open('/trail-maps/');
  ok('cookies from before the site asked are deleted', await box(page).isVisible() && !(await kept(page)));
  await old.ctx.close();

  for (const [what, days, again] of [['a year-old yes is asked again', 366, true], ["a yes of last month isn't", 30, false]]) {
    const v = await visitor(browser, 'desktop', { ask: true, before: { fn: ([k, d]) => localStorage.setItem(k, JSON.stringify({ allow: true, at: Date.now() - d * 86400000 })), arg: [KEY, days] } });
    page = await v.open('/trail-maps/');
    ok(what, (await box(page).isVisible()) === again && v.google === (again ? 0 : 1));
    await v.ctx.close();
  }

  const down = await visitor(browser, 'desktop', { ask: 'down' });
  page = await down.open('/');
  ok('asked when the place is unknown', await box(page).isVisible() && down.google === 0);
  await down.ctx.close();

  const day = await visitor(browser, 'desktop', { ask: false, before: { fn: (k) => localStorage.setItem(k, JSON.stringify({ allow: true, at: Date.now() })), arg: KEY } });
  page = await day.open('/?resort=stowe&recap=x');
  ok("a shared day's page never has the tag", day.google === 0 && !(await box(page).isVisible()));
  await day.ctx.close();

  const blocked = await visitor(browser, 'desktop', { ask: true, before: { fn: () => Object.defineProperty(window, 'localStorage', { get() { throw new DOMException('blocked', 'SecurityError'); } }) } });
  page = await blocked.open('/trail-maps/');
  ok('with storage blocked: a no, without asking', blocked.google === 0 && !(await box(page).isVisible()));
  await blocked.ctx.close();

  const sw = await visitor(browser, 'desktop', { ask: false, sw: 'allow' });
  page = await sw.open('/');
  const cached = await page.waitForFunction(async () => (await navigator.serviceWorker.getRegistration())?.active && !!(await caches.match('/google-choice.js')), null, { timeout: 30000 }).then(() => true, () => false);
  ok('the service worker keeps the script for offline visits', cached);
  await sw.ctx.close();
}

(async () => {
  const browser = await chromium.launch();
  const jobs = [odd(browser)];
  for (const device of Object.keys(DEVICES))
    for (const [where, p] of [['app', '/?resort=stowe'], ['landing', '/stowe-trail-map/']]) jobs.push(asked(browser, device, where, p), notAsked(browser, device, where, p));
  for (const r of await Promise.allSettled(jobs)) if (r.status === 'rejected') ok('a check ran to its end', false, String(r.reason).split('\n')[0]);
  await browser.close();
  ok('no page errors', errors.length === 0, errors.join('; '));
  console.log(results.join('\n'));
  const failed = results.filter((r) => r.startsWith('FAIL')).length;
  console.log(`${results.length - failed}/${results.length} passed; screenshots in ${path.relative(process.cwd(), out)}`);
  process.exit(failed ? 1 : 0);
})();
