// Run with `npm test`. How a visit began (src/arrival.ts), as the counts say it.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import { arrivedBy } from '../src/arrival.ts';

const S = 'https://www.myskiruns.app';

test('an ad: by its campaign, and never by what else the address says', () => {
  const ad = `${S}/?resort=stowe&utm_source=google&utm_medium=cpc&utm_campaign=`;
  assert.equal(arrivedBy(`${ad}trail-maps-west`, 'https://www.google.com/'), 'ad: trail-maps-west');
  assert.equal(arrivedBy(`${ad}ski-run-tracker&gclid=abc`, ''), 'ad: ski-run-tracker');
  assert.equal(arrivedBy(`${S}/?resort=stowe&gclid=abc`, ''), 'ad');
  assert.equal(arrivedBy(`${ad}me%40example.com`, ''), 'ad');
});

test("every campaign's name in the ads' own links is counted by name", () => {
  const dir = new URL('../marketing/google-ads/editor/', import.meta.url);
  const names = new Set<string>();
  for (const f of readdirSync(dir)) for (const m of readFileSync(new URL(f, dir), 'utf8').matchAll(/utm_campaign=([^&",\s]+)/g)) names.add(m[1]);
  assert.ok(names.size >= 2, [...names].join());
  for (const n of names) assert.equal(arrivedBy(`${S}/?utm_source=google&utm_medium=cpc&utm_campaign=${n}`, ''), `ad: ${n}`);
});

test('a click through from a landing page, a shared day, a link, the home page', () => {
  assert.equal(arrivedBy(`${S}/?resort=stowe`, `${S}/stowe-trail-map/`), 'trail map page');
  assert.equal(arrivedBy(`${S}/?resort=stowe&trail=nose-dive`, `${S}/stowe-trail-map/?x=1`), 'trail map page');
  assert.equal(arrivedBy(`${S}/`, `${S}/trail-maps/`), 'trail map page');
  assert.equal(arrivedBy(`${S}/?resort=stowe`, 'https://other.example/stowe-trail-map/'), 'link');
  assert.equal(arrivedBy(`${S}/?recap=abc&resort=stowe`, ''), 'shared day');
  assert.equal(arrivedBy(`${S}/?resort=stowe`, 'https://www.google.com/'), 'link');
  assert.equal(arrivedBy(`${S}/`, `${S}/privacy/`), 'home page');
  assert.equal(arrivedBy(`${S}/`, ''), 'home page');
  assert.equal(arrivedBy(`${S}/`, 'android-app://com.google.android.gm'), 'home page');
});
