import assert from 'node:assert/strict';
import { makeContext, mockExtractPlace, mockGeocodePlace } from './harness.mjs';

const live = process.argv.includes('--live');
const properties = {
  SHARED_SECRET: 'test-secret',
  READ_TOKEN: 'test-read',
  ANTHROPIC_API_KEY: process.env.ANTHROPIC_API_KEY || '',
  GOOGLE_MAPS_SERVER_KEY: process.env.GOOGLE_MAPS_SERVER_KEY || '',
  META_OEMBED_TOKEN: process.env.META_OEMBED_TOKEN || ''
};
if (live && (!properties.ANTHROPIC_API_KEY || !properties.GOOGLE_MAPS_SERVER_KEY)) {
  console.error('--live needs ANTHROPIC_API_KEY and GOOGLE_MAPS_SERVER_KEY in the environment');
  process.exit(2);
}
const mocks = live ? {} : { extractPlace: mockExtractPlace, geocodePlace: mockGeocodePlace };
const ctx = makeContext({ properties, mocks });
console.log(live ? 'LIVE: Instagram + Claude + Google' : 'Instagram live; Claude + geocoding mocked');

const post = (body) => JSON.parse(ctx.doPost({ postData: { contents: JSON.stringify(body) } }).text);
const get = (parameter) => ctx.doGet({ parameter });

// Three public posts (harvested from travel blogs; captions vary) plus the share-sheet shapes.
const SAMPLES = [
  { url: 'https://www.instagram.com/p/B1-1anfoD2O/', place: live ? '' : 'Madrid' },
  { url: 'https://www.instagram.com/p/B1914BnHFpr/?utm_source=ig_web_copy_link', place: 'Grand Hotel Tremezzo, Tremezzina, Italy' },
  { sharedText: 'Check this out https://www.instagram.com/p/B00wA2BF0HM/ so pretty', place: 'Bellagio, Italy' }
];

// 1. bad secret
assert.equal(post({ url: SAMPLES[0].url, secret: 'nope' }).status, 'ERROR');

// 2. each sample: first call reads the post; NEEDS_PLACE is answered with the place; then a duplicate
for (const s of SAMPLES) {
  const body = Object.assign({ secret: 'test-secret' }, s, { place: undefined });
  let r = post(body);
  console.log('first  ', r.status, '-', r.message);
  if (r.status === 'NEEDS_PLACE') {
    r = post(Object.assign({}, body, { place: s.place }));
    console.log('retry  ', r.status, '-', r.message);
  }
  assert.equal(r.status, 'SAVED', `expected SAVED for ${s.url || s.sharedText}: ${JSON.stringify(r)}`);
  assert.ok(Number.isFinite(r.pin.lat) && Number.isFinite(r.pin.lng), 'pin has coordinates');
  assert.ok(r.pin.caption_source, 'caption source recorded');
  const dup = post(Object.assign({}, body, { place: s.place }));
  assert.equal(dup.status, 'DUPLICATE', JSON.stringify(dup));
  console.log('again  ', dup.status, '-', dup.message, `[source=${r.pin.caption_source}, thumb=${r.pin.thumbnail_url ? 'yes' : 'no'}]`);
}

// 3. the read endpoints
assert.equal(JSON.parse(get({ token: 'wrong' }).text).status, 'ERROR');
const pins = JSON.parse(get({ token: 'test-read' }).text);
assert.equal(pins.status, 'OK');
assert.equal(pins.count, SAMPLES.length);
assert.ok(pins.pins.every((p) => p.instagram_url && !('caption' in p)));
const kml = get({ token: 'test-read', format: 'kml' }).text;
assert.ok(kml.startsWith('<?xml') && (kml.match(/<Placemark>/g) || []).length === SAMPLES.length, 'kml has one placemark per pin');

// 4. canonical URLs
assert.equal(ctx.canonicalInstagramUrl('https://instagram.com/reels/AbC_1-2/?igsh=x'), 'https://www.instagram.com/reel/AbC_1-2/');
assert.equal(ctx.canonicalInstagramUrl('https://www.instagram.com/someuser/p/AbC/'), 'https://www.instagram.com/p/AbC/');
assert.equal(ctx.canonicalInstagramUrl('https://example.com/p/AbC/'), '');

console.log('\nPins sheet:');
console.table(ctx.__sheets.Pins.rows.slice(1).map((r) => ({ place: r[1], city: r[2], country: r[3], cat: r[4], kids: r[5], lat: r[7], lng: r[8], source: r[11] })));
console.log('Log rows:', (ctx.__sheets.Log || { rows: [] }).rows.length);
console.log('\nALL CHECKS PASSED');
