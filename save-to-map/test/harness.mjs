/**
 * Runs the Apps Script code in Node with stand-ins for Google's services.
 *
 *   node test/e2e.mjs                 # Instagram fetches are live; Claude + geocoding are mocked
 *   node test/e2e.mjs --live          # everything live: needs ANTHROPIC_API_KEY and GOOGLE_MAPS_SERVER_KEY in the env
 *
 * HTTP goes through curl so HTTPS_PROXY / CA settings apply.
 */
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const scriptDir = path.join(here, '..', 'apps-script');

function curl(url, opts = {}) {
  const args = ['-sS', '-m', '40', '-o', '-', '-w', '\n__STATUS__%{http_code}'];
  if (opts.followRedirects !== false) args.push('-L');
  const method = (opts.method || 'get').toUpperCase();
  if (method !== 'GET') args.push('-X', method);
  const headers = Object.assign({}, opts.headers || {});
  if (opts.contentType) headers['Content-Type'] = opts.contentType;
  for (const [k, v] of Object.entries(headers)) args.push('-H', `${k}: ${v}`);
  if (opts.payload) args.push('--data-binary', opts.payload);
  args.push(url);
  const out = execFileSync('curl', args, { maxBuffer: 64 * 1024 * 1024 }).toString('utf8');
  const i = out.lastIndexOf('\n__STATUS__');
  const body = out.slice(0, i);
  const code = Number(out.slice(i + '\n__STATUS__'.length));
  return { getResponseCode: () => code, getContentText: () => body };
}

export function makeContext({ properties = {}, mocks = {} } = {}) {
  const sheets = {};
  const logs = [];
  const sheet = (name) => {
    if (!sheets[name]) sheets[name] = { rows: [] };
    const s = sheets[name];
    return {
      appendRow: (row) => s.rows.push(row.slice()),
      getLastRow: () => s.rows.length,
      setFrozenRows: () => {},
      getRange: (r, c, n, w) => ({
        getValues: () => s.rows.slice(r - 1, r - 1 + n).map((row) => row.slice(c - 1, c - 1 + w)),
        setValues: (vals) => vals.forEach((v, i) => {
          while (s.rows.length < r + i) s.rows.push([]);
          const row = s.rows[r - 1 + i];
          v.forEach((x, k) => { row[c - 1 + k] = x; });
        })
      })
    };
  };
  const ctx = {
    console,
    PropertiesService: { getScriptProperties: () => ({ getProperty: (k) => properties[k] || null, getProperties: () => properties }) },
    SpreadsheetApp: { getActiveSpreadsheet: () => ({ getSheetByName: (n) => (sheets[n] ? sheet(n) : null), insertSheet: (n) => sheet(n) }), flush: () => {} },
    LockService: { getScriptLock: () => ({ waitLock: () => {}, tryLock: () => true, releaseLock: () => {} }) },
    ScriptApp: { getProjectTriggers: () => ctx.__triggers, newTrigger: (fn) => ({ timeBased: () => ({ everyMinutes: () => ({ create: () => ctx.__triggers.push({ getHandlerFunction: () => fn }) }) }) }) },
    Logger: { log: (m) => logs.push(String(m)) },
    UrlFetchApp: { fetch: mocks.fetch || curl },
    ContentService: {
      MimeType: { JSON: 'json', XML: 'xml' },
      createTextOutput: (t) => ({ text: t, setMimeType() { return this; }, downloadAsFile() { return this; } })
    }
  };
  vm.createContext(ctx);
  for (const f of fs.readdirSync(scriptDir).filter((f) => f.endsWith('.js')).sort()) {
    vm.runInContext(fs.readFileSync(path.join(scriptDir, f), 'utf8'), ctx, { filename: f });
  }
  if (mocks.extractPlace) ctx.extractPlace = mocks.extractPlace;
  if (mocks.geocodePlace) ctx.geocodePlace = mocks.geocodePlace;
  ctx.__sheets = sheets;
  ctx.__logs = logs;
  ctx.__triggers = [];
  return ctx;
}

/** A tiny stand-in extractor for runs without an Anthropic key: a word list, nothing clever. */
export function mockExtractPlace(text) {
  const t = text.toLowerCase();
  const userPlace = text.match(/The user says the place is: (.+)/);
  const userNote = text.match(/The user's note: (.+)/);
  const known = [
    { k: 'tremezzo', place: 'Grand Hotel Tremezzo', city: 'Tremezzina', country: 'Italy', category: 'hotel', kid_friendly: true },
    { k: 'bellagio', place: 'Bellagio', city: 'Bellagio', country: 'Italy', category: 'city sight', kid_friendly: true },
    { k: 'lisbon', place: 'Lisbon', city: 'Lisbon', country: 'Portugal', category: 'city sight', kid_friendly: true },
    { k: 'septiembre', place: 'Madrid', city: 'Madrid', country: 'Spain', category: 'city sight', kid_friendly: false },
    { k: 'tivoli', place: 'Tivoli Gardens', city: 'Copenhagen', country: 'Denmark', category: 'kids activity', kid_friendly: true }
  ];
  let hit = known.find((e) => t.includes(e.k));
  if (!hit && userPlace) {
    const parts = userPlace[1].split(',').map((s) => s.trim());
    hit = { place: parts[0], city: parts[1] || '', country: parts[parts.length - 1] || '', category: 'other', kid_friendly: false };
  }
  if (!hit) return null;
  return { found: true, place: hit.place, city: hit.city, country: hit.country, category: hit.category,
    kid_friendly: hit.kid_friendly, note: userNote ? userNote[1] : 'mock note', geocode_query: [hit.place, hit.city, hit.country].filter(Boolean).join(', ') };
}

/** Fixed coordinates for the mock extractor's places. */
export function mockGeocodePlace(info) {
  const table = {
    'Grand Hotel Tremezzo': { lat: 45.9866, lng: 9.2286, city: 'Tremezzina', country: 'Italy' },
    Bellagio: { lat: 45.9859, lng: 9.2614, city: 'Bellagio', country: 'Italy' },
    Lisbon: { lat: 38.7223, lng: -9.1393, city: 'Lisbon', country: 'Portugal' },
    Madrid: { lat: 40.4168, lng: -3.7038, city: 'Madrid', country: 'Spain' },
    'Tivoli Gardens': { lat: 55.6737, lng: 12.5681, city: 'Copenhagen', country: 'Denmark' }
  };
  const g = table[info.place];
  return g ? Object.assign({ name: info.place, formatted: '' }, g) : null;
}
