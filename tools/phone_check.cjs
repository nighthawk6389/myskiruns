// Browser check of what a skier meets on a phone: the home page's search stays above the keyboard; a run opened from
// the home page is shown on its map however fast the map arrives; a new trip has this resort's name and today's date
// where the skier is; a tap on a run leads with the nearest one, with the others in short rows under it; and nothing
// on the map page is too small to read or to hit with a cold finger.
//
//   npm run build && (node tools/serve_dist.cjs dist 4199 > work/serve.log 2>&1 &)   # its own subshell
//   PLAYWRIGHT_PATH=$(npm root -g)/playwright node tools/phone_check.cjs http://localhost:4199/ [--out work/phone_check]
//
// Prints PASS/FAIL lines and exits 1 on any failure. --out also gets a picture of each step.
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const base = (process.argv[2] || 'http://localhost:4199/').replace(/\/?$/, '/');
const out = arg('--out', path.join(root, 'work/phone_check'));
fs.mkdirSync(out, { recursive: true });
const { hero } = JSON.parse(fs.readFileSync(path.join(root, 'src/components/HomePage/home.json'), 'utf8'));
const RUN = hero.day.flat().find((r) => r.tag?.[0] === 'Rendezvous Trail').id;
const WIDTHS = [[390, 844], [360, 740]];
// the keyboard covers about this much of the screen
const KEYBOARD = 0.45;

const results = [];
const ok = (what, cond, extra = '') => results.push(`${cond ? 'PASS' : 'FAIL'} ${what}${extra ? ` (${extra})` : ''}`);
const mapIn = (page) => page.waitForFunction(
  () => [...document.images].some((i) => (i.getAttribute('src') || '').startsWith('/maps/') && i.complete && i.naturalWidth > 0), null, { timeout: 60000 });

async function phone(browser, [width, height], opts = {}) {
  const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, serviceWorkers: 'block', ...opts });
  const page = await ctx.newPage();
  // as on the site, where the votes are shared
  await page.route('**/api/conditions*', (r) => r.fulfill({ json: { trails: {} } }));
  page.on('pageerror', (e) => ok(`${width}: no errors`, false, e.message));
  // the map's part of the page: what holds the drawing that zooms
  await page.addInitScript(() => { window.mapArea = () => [...document.images].find((i) => (i.getAttribute('src') || '').startsWith('/maps/')).parentElement.parentElement; });
  page.shot = (name) => page.screenshot({ path: path.join(out, `${width}-${name}.png`) });
  return page;
}

/** The keyboard comes up: what's left of the screen above it is all the page can see. */
const keyboardUp = (page) => page.evaluate((part) => {
  const seen = window.visualViewport;
  Object.defineProperty(seen, 'height', { configurable: true, value: Math.round(innerHeight * (1 - part)) });
  seen.dispatchEvent(new Event('resize'));
  return seen.height;
}, KEYBOARD);

async function search(browser, size) {
  const page = await phone(browser, size);
  await page.goto(base, { waitUntil: 'networkidle' });
  const box = page.getByRole('combobox', { name: 'Search resorts and trails' });
  await box.tap();
  const line = await keyboardUp(page);
  await page.waitForTimeout(900);
  const seen = () => page.evaluate((line) => {
    const list = document.querySelector('[role=listbox]').getBoundingClientRect();
    const rows = [...document.querySelectorAll('[role=option]')].map((e) => e.getBoundingClientRect());
    return { rows: rows.filter((r) => r.top >= list.top - 1 && r.bottom <= Math.min(line, list.bottom) + 1).length, bottom: Math.round(list.bottom), tall: Math.round(Math.min(...rows.map((r) => r.height))) };
  }, line);
  const top = (await box.boundingBox()).y;
  const all = await seen();
  ok(`${size[0]}: the search box is still in sight`, top >= 0 && top < 60, `${Math.round(top)}px from the top`);
  ok(`${size[0]}: its list ends above the keyboard`, all.bottom <= line, `${all.bottom} of ${line}px`);
  await box.fill('v');
  await page.waitForTimeout(300);
  const v = await seen();
  ok(`${size[0]}: at least five results show above it`, v.rows >= 5, `${v.rows} rows`);
  ok(`${size[0]}: each is tall enough to tap`, v.tall >= 44, `${v.tall}px`);
  await page.shot('1-search');
  await page.context().close();
}

/** A run picked on the home page, its map arriving at once (a copy kept from before) or after a while. */
async function opened(browser, size, wait) {
  const page = await phone(browser, size);
  await page.route('**/maps/*.jpg', async (r) => {
    const body = fs.readFileSync(path.join(root, 'public', new URL(r.request().url()).pathname));
    if (wait) await new Promise((t) => setTimeout(t, wait));
    await r.fulfill({ body, contentType: 'image/jpeg' });
  });
  await page.goto(base, { waitUntil: 'networkidle' });
  // twice: the second time everything but the map is already in the page
  for (const again of [false, true]) {
    if (again) await page.getByRole('button', { name: 'My Ski Runs home page' }).tap();
    await page.getByRole('button', { name: /^Rendezvous Trail at/ }).tap();
    await mapIn(page);
    await page.waitForTimeout(900);
    const at = await page.evaluate(() => {
      const stage = [...document.images].find((i) => (i.getAttribute('src') || '').startsWith('/maps/')).parentElement;
      return +/scale\(([\d.]+)\)/.exec(stage.style.transform)[1];
    });
    const whole = await page.evaluate(() => {
      const img = [...document.images].find((i) => (i.getAttribute('src') || '').startsWith('/maps/')).getBoundingClientRect();
      const area = mapArea().getBoundingClientRect();
      return { x: (area.left - img.left) / img.width, y: (area.top - img.top) / img.height, w: area.width / img.width, h: area.height / img.height };
    });
    const { segments } = JSON.parse(fs.readFileSync(path.join(root, `src/data/resorts/${hero.id}/trailPaths.json`), 'utf8')).trails[RUN];
    const pts = segments.flat();
    const inside = pts.filter(([x, y]) => x / 100 >= whole.x && x / 100 <= whole.x + whole.w && y / 100 >= whole.y && y / 100 <= whole.y + whole.h).length / pts.length;
    ok(`${size[0]}: a run from the home page is shown on the map (map after ${wait} ms${again ? ', again' : ''})`, inside > 0.9, `${Math.round(inside * 100)}% of it on screen, zoom ${at}`);
  }
  await page.shot(`2-opened-${wait}`);
  await page.context().close();
}

/** An evening in Colorado, when it's already tomorrow in Greenwich. */
async function trip(browser, size) {
  const page = await phone(browser, size, { timezoneId: 'America/Denver', locale: 'en-US' });
  await page.clock.install({ time: new Date('2027-01-01T17:30:00-07:00') });
  await page.goto(`${base}?resort=vail`);
  await mapIn(page);
  await page.getByRole('button', { name: 'New trip' }).tap();
  const name = await page.getByRole('textbox', { name: 'Trip name' }).inputValue();
  const date = await page.getByLabel('Trip start date').inputValue();
  ok(`${size[0]}: a new trip is named after this resort and today`, name === 'Vail · Jan 1, 2027' && date === '2027-01-01', `${name}, ${date}`);
  await page.shot('3-new-trip');
  await page.getByRole('button', { name: 'Cancel' }).tap();
  await page.getByRole('checkbox', { name: /^Skied .* this trip$/ }).first().tap();
  const made = await page.evaluate(() => JSON.parse(localStorage.getItem('myskiruns.trips')).trips[0]);
  ok(`${size[0]}: and so is one started by marking a run`, made.name === 'Vail · Jan 1, 2027' && made.startDate === '2027-01-01', `${made.name}, ${made.startDate}`);

  // the trip's name in the header is whole, and the list under it opens from anywhere on it
  const trips = page.getByRole('combobox', { name: 'Current trip' });
  for (const name of [made.name, 'Presidents Day weekend', 'Spring break with the cousins']) {
    await page.getByRole('button', { name: 'Trip options' }).tap();
    await page.getByRole('menuitem', { name: 'Rename trip' }).tap();
    await page.getByRole('textbox', { name: 'Trip name' }).fill(name);
    await page.getByRole('button', { name: 'Save' }).tap();
    const t = await trips.evaluate((e) => {
      const [shown, r] = [e.nextElementSibling, e.getBoundingClientRect()];
      const text = shown.firstElementChild;
      const at = (x, y) => document.elementFromPoint(x, y) === e;
      return { text: text.textContent, cut: text.scrollHeight > text.clientHeight + 1 || text.scrollWidth > text.clientWidth, tall: Math.round(r.height), open: at(r.left + 6, r.top + 6) && at(r.right - 6, r.bottom - 6), list: e.selectedOptions[0].textContent };
    });
    ok(`${size[0]}: the header shows all of "${name}"`, t.text === name && !t.cut && t.tall >= 44 && t.tall <= 46, `${t.tall}px tall`);
    ok(`${size[0]}: its list opens from anywhere on it, with the trails`, t.open && t.list === `${name} · 1 trail`, t.list);
  }
  await page.shot('3-trip-name');
  await page.context().close();
}

/** A resort's maps: their names whole and clear of the zoom buttons, or sliding sideways with a sign of it. */
async function tabs(browser, size) {
  const page = await phone(browser, size);
  const row = page.getByRole('group', { name: 'Trail map' });
  const look = () => row.evaluate((e) => {
    const r = e.getBoundingClientRect();
    const zoom = document.querySelector('[aria-label="Zoom in"]').getBoundingClientRect();
    const whole = (t) => { const b = t.getBoundingClientRect(); return b.left >= r.left - 1 && b.right <= r.right + 1; };
    const fade = getComputedStyle(e);
    return {
      whole: [...e.children].filter(whole).length, of: e.children.length,
      chosen: whole(e.querySelector('[aria-pressed="true"]')),
      apart: zoom.top >= r.bottom || zoom.left >= r.right, inside: r.right <= innerWidth,
      fades: [fade.getPropertyValue('--before'), fade.getPropertyValue('--after')].map((v) => parseFloat(v) > 0),
      left: [e.scrollLeft > 4, e.scrollWidth - e.clientWidth - e.scrollLeft > 4],
    };
  });
  for (const id of ['vail', 'whitefish', 'big-sky', 'big-bear', 'stevens-pass']) {
    await page.goto(`${base}?resort=${id}`);
    await row.waitFor();
    const t = await look();
    ok(`${size[0]}: ${id}'s maps are all named in full, clear of the zoom buttons`, t.whole === t.of && t.apart && t.inside && !t.fades.includes(true), `${t.whole} of ${t.of}`);
  }
  // six of them: too many for any phone
  await page.goto(`${base}?resort=snoqualmie`);
  await mapIn(page);
  for (const name of ['Summit West', 'Hidden Valley', 'Edelweiss Bowl', 'Summit West']) {
    await row.getByRole('button', { name }).evaluate((e) => e.click());
    await page.waitForTimeout(900);
    const t = await look();
    ok(`${size[0]}: Snoqualmie's ${name} comes into sight when chosen, and the row fades where there are more`, t.chosen && t.apart && t.fades.join() === t.left.join() && t.fades.includes(true), `fades ${t.fades.join('/')}, more ${t.left.join('/')}`);
    await page.shot(`8-tabs-${name.toLowerCase().replace(' ', '-')}`);
  }
  await page.context().close();
}

async function sheetAndSizes(browser, size) {
  const page = await phone(browser, size);
  await page.goto(`${base}?resort=stowe`);
  await mapIn(page);
  await page.waitForTimeout(500);
  await page.shot('4-map');

  // everything a finger uses, and every letter, on the page as it opens and with a trip begun
  const small = () => page.evaluate(() => {
    const visible = (e) => e.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true }) && e.getClientRects().length;
    const controls = [...document.querySelectorAll('button, select, input:not([type=file])')].filter(visible).filter((e) => !e.closest('[class*=credit]'));
    const tiny = controls.map((e) => [e.getAttribute('aria-label') || e.textContent.trim() || e.type, e.getBoundingClientRect()]).filter(([, r]) => r.height < 44 || r.width < 36)
      .map(([n, r]) => `${n} ${Math.round(r.width)}x${Math.round(r.height)}`);
    const walk = document.createTreeWalker(document.querySelector('#root'), NodeFilter.SHOW_TEXT);
    const fine = new Set();
    while (walk.nextNode()) {
      const e = walk.currentNode.parentElement;
      if (!walk.currentNode.textContent.trim() || e.closest('svg') || !visible(e)) continue;
      const s = parseFloat(getComputedStyle(e).fontSize);
      if (s < 12) fine.add(`${walk.currentNode.textContent.trim().slice(0, 20)} ${s}px`);
    }
    const fonts = new Set([...document.querySelectorAll('button, select, input')].filter(visible).map((e) => getComputedStyle(e).fontFamily));
    return { tiny: [...new Set(tiny)], fine: [...fine], fonts: fonts.size, sideways: document.documentElement.scrollWidth - innerWidth };
  });
  const judge = async (when) => {
    const s = await small();
    ok(`${size[0]}: ${when}, every control can be hit`, s.tiny.length === 0, s.tiny.slice(0, 6).join(', '));
    ok(`${size[0]}: ${when}, no text is under 12px`, s.fine.length === 0, s.fine.slice(0, 6).join(', '));
    ok(`${size[0]}: ${when}, buttons and boxes share one typeface`, s.fonts === 1, `${s.fonts}`);
    ok(`${size[0]}: ${when}, nothing sticks out sideways`, s.sideways <= 0, `${s.sideways}px`);
    const row = await page.getByRole('group', { name: 'Difficulty' }).evaluate((e) => e.parentElement.scrollWidth - e.parentElement.clientWidth);
    const gap = await page.getByRole('group', { name: 'Difficulty' }).evaluate((e) => e.nextElementSibling.nextElementSibling.getBoundingClientRect().left - e.lastElementChild.getBoundingClientRect().right);
    ok(`${size[0]}: ${when}, the filters fit their row, apart from each other`, row <= 0 && gap >= 6, `${row}px over, ${Math.round(gap)}px apart`);
  };
  await judge('before a trip');
  const told = await page.getByText(/tap a trail/i).filter({ visible: true }).count();
  ok(`${size[0]}: one place says how to begin`, told === 1, `${told}`);

  // a tap in the middle of each name drawn on the map: that run first
  const names = await page.evaluate(() => {
    const area = mapArea();
    const a = area.getBoundingClientRect();
    return [...area.querySelectorAll('svg text')].map((t) => { const r = t.getBoundingClientRect(); return { name: t.textContent, x: r.left + r.width / 2, y: r.top + r.height / 2 }; })
      .filter((t) => t.x > a.left + 10 && t.x < a.right - 60 && t.y > a.top + 60 && t.y < a.bottom - 50);
  });
  const sheet = page.getByRole('dialog', { name: 'Trails here' });
  let first = 0;
  let shared = null;
  let tallest = 0;
  for (const n of names) {
    await page.touchscreen.tap(n.x, n.y);
    await sheet.waitFor({ timeout: 5000 });
    await page.waitForTimeout(400);
    const said = await sheet.evaluate((e) => { const b = [...e.querySelectorAll('button')].filter((x) => /^Skied it/.test(x.textContent)); return { text: e.textContent.replace(/^[^\p{L}\d]*(Which trail\?|Trail)?[^\p{L}\d]*/u, ''), marks: b.length, h: e.getBoundingClientRect().height }; });
    if (said.text.startsWith(n.name)) first++;
    tallest = Math.max(tallest, said.h);
    if (said.marks >= 3 && !shared) {
      shared = n;
      await page.shot('5-sheet');
    }
    await sheet.getByRole('button', { name: 'Close' }).first().tap();
  }
  ok(`${size[0]}: a tap on a run's name leads with that run`, names.length >= 5 && first === names.length, `${first} of ${names.length}`);
  ok(`${size[0]}: its sheet leaves the map in sight`, tallest <= size[1] * 0.58, `${Math.round(tallest)} of ${size[1]}px`);
  ok(`${size[0]}: a spot with three runs or more was among them`, !!shared, shared?.name);
  if (shared) {
    await page.touchscreen.tap(shared.x, shared.y);
    await sheet.waitFor();
    await page.waitForTimeout(450);
    const thumbs = await sheet.getByRole('button', { name: /^Good conditions/ }).count();
    ok(`${size[0]}: only the run in front has thumbs`, thumbs === 1, `${thumbs}`);
    // another of them, brought to the front
    const other = sheet.getByRole('list', { name: 'Or nearby' }).getByRole('listitem').first();
    const brought = (await other.count()) ? await other.getByRole('button').first().getAttribute('data-trail') : null;
    if (brought) {
      await other.getByRole('button').first().tap();
      ok(`${size[0]}: a tap on a nearby run brings it to the front`, (await sheet.getByRole('heading').textContent()).includes(brought), brought);
      await page.shot('6-chosen');
    } else ok(`${size[0]}: a tap on a nearby run brings it to the front`, false);
    await sheet.getByRole('button', { name: /^Skied it/ }).first().tap();
    const marked = await page.getByRole('status').filter({ hasText: 'Marked' }).textContent();
    ok(`${size[0]}: and "Skied it" marks it`, !!brought && marked.includes(brought), marked);
    await page.waitForTimeout(300);
    await page.shot('7-marked');
  }
  await judge('with a trip');
  await page.context().close();
}

(async () => {
  const browser = await chromium.launch();
  await Promise.all(WIDTHS.map(async (size) => {
    await Promise.all([search(browser, size), trip(browser, size), sheetAndSizes(browser, size), tabs(browser, size)]);
    await Promise.all([opened(browser, size, 0), opened(browser, size, 600)]);
  }));
  await browser.close();
  console.log(results.sort((a, b) => a.slice(5).localeCompare(b.slice(5))).join('\n'));
  console.log(`screenshots: ${path.relative(root, out)}`);
  process.exit(results.some((r) => r.startsWith('FAIL')) ? 1 : 0);
})().catch((e) => {
  console.log(results.join('\n'));
  console.error(e);
  process.exit(1);
});
