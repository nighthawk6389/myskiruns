/**
 * Drives web/ in headless Chromium with Google Maps, the clusterer and the backend stubbed,
 * so the app's own code (filters, list, search, info windows, KML export) is exercised offline.
 *   node test/web_check.cjs
 */
const http = require('http');
const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');
const { chromium } = require(process.env.PLAYWRIGHT_PATH || execSync('npm root -g').toString().trim() + '/playwright');

const web = path.join(__dirname, '..', 'web');
const PINS = [
  { place: 'Grand Hotel Tremezzo', city: 'Tremezzina', country: 'Italy', category: 'hotel', kid_friendly: 'yes', note: 'Floating pool on the lake', lat: 45.9866, lng: 9.2286, instagram_url: 'https://www.instagram.com/p/B1914BnHFpr/', thumbnail_url: '' },
  { place: 'LX Factory', city: 'Lisbon', country: 'Portugal', category: 'city sight', kid_friendly: 'no', note: 'Street art and cafes', lat: 38.7036, lng: -9.1783, instagram_url: 'https://www.instagram.com/p/B1-1anfoD2O/', thumbnail_url: '' },
  { place: 'Praia da Marinha', city: 'Lagoa', country: 'Portugal', category: 'beach', kid_friendly: 'yes', note: 'Cliffs and caves', lat: 37.0896, lng: -8.4121, instagram_url: 'https://www.instagram.com/p/B00wA2BF0HM/', thumbnail_url: '' }
];
const posted = [];
const MAPS_STUB = `
window.google = { maps: {
  Map: class { constructor(el, o){ this.el=el; this.zoom=o.zoom; this.center=o.center; } fitBounds(){ this.fitted=true; } setZoom(z){ this.zoom=z; } getZoom(){ return this.zoom; } panTo(c){ this.center=c; } },
  InfoWindow: class { setContent(h){ this.html=h; window.__lastInfo=h; } open(){ this.opened=true; } },
  LatLngBounds: class { extend(){ } },
  marker: {
    PinElement: class { constructor(o){ this.element=document.createElement('div'); this.element.style.background=o.background; this.element.textContent=o.glyph; } },
    AdvancedMarkerElement: class { constructor(o){ this.position=o.position; this.title=o.title; this.content=o.content; this.listeners={}; window.__markers=(window.__markers||[]).concat([this]); } addListener(ev,fn){ this.listeners[ev]=fn; } }
  }
}};
setTimeout(() => window.initMap(), 0);`;
const CLUSTER_STUB = `window.markerClusterer = { MarkerClusterer: class { constructor(o){ this.markers=o.markers.slice(); window.__cluster=this; } clearMarkers(){ this.markers=[]; window.__markers=[]; } addMarkers(m){ this.markers=this.markers.concat(m); } } };`;

const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml', '.png': 'image/png' };
const server = http.createServer((req, res) => {
  let p = decodeURIComponent(req.url.split('?')[0]);
  if (p === '/') p = '/index.html';
  if (p === '/config.js') {
    res.setHeader('content-type', 'text/javascript');
    return res.end("window.SAVE_TO_MAP_CONFIG={MAPS_API_KEY:'stub',MAP_ID:'DEMO_MAP_ID',PINS_URL:'https://backend.test/exec',READ_TOKEN:'r',SHEET_URL:'https://docs.google.com/x'};");
  }
  const f = path.join(web, p);
  if (!fs.existsSync(f)) { res.statusCode = 404; return res.end('nope'); }
  res.setHeader('content-type', types[path.extname(f)] || 'application/octet-stream');
  fs.createReadStream(f).pipe(res);
});

(async () => {
  await new Promise((r) => server.listen(0, r));
  const base = 'http://127.0.0.1:' + server.address().port;
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, acceptDownloads: true });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push('pageerror: ' + e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push('console: ' + m.text()); });
  await page.route('https://maps.googleapis.com/**', (r) => r.fulfill({ contentType: 'text/javascript', body: MAPS_STUB }));
  await page.route('https://unpkg.com/**', (r) => r.fulfill({ contentType: 'text/javascript', body: CLUSTER_STUB }));
  await page.route('https://backend.test/**', (r) => {
    if (r.request().method() === 'POST') {
      const body = JSON.parse(r.request().postData());
      posted.push(body);
      if (body.secret !== 'shh') return r.fulfill({ contentType: 'application/json', body: JSON.stringify({ status: 'ERROR', message: 'Bad secret' }) });
      PINS.push({ place: body.place, city: 'Copenhagen', country: 'Denmark', category: body.category || 'other', kid_friendly: body.kid_friendly || '', note: body.note, lat: 55.6737, lng: 12.5681, instagram_url: '', thumbnail_url: '' });
      return r.fulfill({ contentType: 'application/json', body: JSON.stringify({ status: 'SAVED', message: 'Saved: ' + body.place + ', Copenhagen' }) });
    }
    const u = new URL(r.request().url());
    if (u.searchParams.get('token') !== 'r') return r.fulfill({ contentType: 'application/json', body: JSON.stringify({ status: 'ERROR', message: 'Bad token' }) });
    r.fulfill({ contentType: 'application/json', body: JSON.stringify({ status: 'OK', count: PINS.length, pins: PINS, queue: { pending: 2, needs_place: 1 } }) });
  });

  const assert = (cond, msg) => { if (!cond) throw new Error('FAIL: ' + msg); console.log('ok  ', msg); };
  await page.goto(base + '/');
  await page.waitForFunction(() => (window.__markers || []).length === 3, null, { timeout: 10000 });
  assert(await page.evaluate(() => window.__markers.length) === 3, 'three markers rendered through the clusterer');
  assert((await page.locator('.chip').allTextContents()).join('|').includes('hotel'), 'category chips rendered');

  await page.locator('.chip', { hasText: 'Kid-friendly' }).click();
  await page.waitForFunction(() => (window.__markers || []).length === 2);
  assert(true, 'kid-friendly filter leaves two markers');
  await page.locator('.chip', { hasText: 'beach' }).click();
  await page.waitForFunction(() => (window.__markers || []).length === 1);
  assert(true, 'category chip narrows to one marker');
  await page.locator('.chip', { hasText: 'beach' }).click();
  await page.locator('.chip', { hasText: 'Kid-friendly' }).click();
  await page.waitForFunction(() => (window.__markers || []).length === 3);

  await page.fill('#search', 'lisbon');
  await page.waitForFunction(() => (window.__markers || []).length === 1);
  assert(true, 'search narrows to the Lisbon pin');
  await page.fill('#search', '');

  await page.click('#toggleView');
  const headings = await page.locator('#list h2').allTextContents();
  assert(JSON.stringify(headings) === JSON.stringify(['Italy', 'Portugal']), 'list view grouped and sorted by country: ' + headings.join(', '));
  assert((await page.locator('#list .card').count()) === 3, 'list shows three cards');
  assert((await page.locator('#list .card .ig').first().getAttribute('href')).startsWith('https://www.instagram.com/p/'), 'card links to Instagram');

  await page.locator('#list .card .show').nth(1).click();
  assert(await page.evaluate(() => !document.getElementById('list').hidden === false), 'show-on-map returns to the map');
  const info = await page.evaluate(() => window.__lastInfo || '');
  assert(info.includes('Open on Instagram') && info.includes('Praia da Marinha'), 'info window has name and Instagram link (second card = Lagoa, Portugal)');

  await page.evaluate(() => window.__markers[0].listeners.click());
  assert((await page.evaluate(() => window.__lastInfo)).includes('Grand Hotel Tremezzo'), 'tapping a marker opens its info window');

  await page.click('#menuBtn');
  const [download] = await Promise.all([page.waitForEvent('download'), page.click('#kmlBtn')]);
  const kml = fs.readFileSync(await download.path(), 'utf8');
  assert(download.suggestedFilename() === 'save-to-map.kml' && (kml.match(/<Placemark>/g) || []).length === 3, 'KML export downloads three placemarks');

  const manifest = await (await page.request.get(base + '/manifest.webmanifest')).json();
  assert(manifest.display === 'standalone' && manifest.icons.length >= 2, 'PWA manifest is valid');
  assert(await page.evaluate(() => !!document.querySelector('link[rel=manifest]') && !!document.querySelector('meta[name=apple-mobile-web-app-capable]')), 'home-screen meta tags present');

  // adding a place from the map: the secret is asked once and kept in localStorage
  page.once('dialog', (d) => d.accept('shh'));
  await page.click('#addBtn');
  await page.fill('#addForm [name=place]', 'Tivoli Gardens, Copenhagen');
  await page.fill('#addForm [name=note]', 'Rides for small kids');
  await page.selectOption('#addForm [name=category]', 'kids activity');
  await page.check('#addForm [name=kid_friendly]');
  await page.click('#addForm [type=submit]');
  await page.waitForFunction(() => (window.__markers || []).length === 4);
  assert(posted.length === 1 && posted[0].secret === 'shh' && posted[0].kid_friendly === 'yes' && posted[0].category === 'kids activity', 'add form posts place, note, category, kid-friendly with the secret');
  assert(await page.evaluate(() => localStorage.getItem('secret')) === 'shh', 'secret remembered in this browser');
  assert(await page.evaluate(() => document.getElementById('addForm').hidden), 'form closes after saving');
  await page.evaluate(() => window.__markers[3].listeners.click());
  const noLink = await page.evaluate(() => window.__lastInfo);
  assert(!noLink.includes('Open on Instagram') && noLink.includes('Directions'), 'a typed place has Directions but no Instagram link');
  assert((await page.locator('#status').textContent()).includes('2 queued, 1 need a place'), 'queue counts shown after a refresh');

  await page.screenshot({ path: path.join(__dirname, 'web_check.png') });
  await browser.close();
  server.close();
  if (errors.length) { console.error(errors); throw new Error('browser errors'); }
  console.log('\nWEB CHECK PASSED');
})().catch((e) => { console.error(e); process.exit(1); });
