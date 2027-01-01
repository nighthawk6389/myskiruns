// Run with `npm test`. When the home page shows and when a map does (src/home.ts), and that the home page's pictures
// were cut from the maps the app has now (src/components/HomePage/home.json, by tools/make_home_assets.cjs).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { addressOf, lastResort, latestTripResort, startAt } from '../src/home.ts';

const root = new URL('../', import.meta.url);
const text = (p: string) => readFileSync(new URL(p, root), 'utf8');
const has = (id: string) => ['killington', 'stowe', 'vail'].includes(id);
const start = (search: string, o: Partial<Parameters<typeof startAt>[0]> = {}) =>
  startAt({ search, saved: null, tripResort: null, has, first: 'killington', ...o });

test('someone new, at an address that names no resort, gets the home page', () => {
  assert.equal(start(''), null);
  assert.equal(start('?utm_source=google&utm_medium=cpc&utm_campaign=ski-run-tracker&gclid=abc'), null);
  assert.equal(start('?resort=nowhere'), null);
});

test('an address that names a resort opens it, whatever is saved', () => {
  assert.equal(start('?resort=stowe'), 'stowe');
  assert.equal(start('?resort=stowe&trail=bypass', { saved: 'vail', tripResort: 'killington', at: 'home' }), 'stowe');
});

test('someone who has been here goes to their last mountain', () => {
  assert.equal(start('', { saved: 'vail', tripResort: 'stowe' }), 'vail');
  assert.equal(start('', { tripResort: 'stowe' }), 'stowe');
  assert.equal(start('', { saved: 'a-resort-we-dropped', tripResort: 'stowe' }), 'stowe');
  assert.equal(start('?resort=nowhere', { saved: 'vail' }), 'vail');
});

test('the map behind the home page is the last one used (Forward, after a reload)', () => {
  assert.equal(lastResort({ saved: 'vail', tripResort: 'stowe', has }), 'vail');
  assert.equal(lastResort({ saved: null, tripResort: null, has }), null);
});

test('a shared day always opens on a map', () => {
  assert.equal(start('?resort=stowe&recap=1~x'), 'stowe');
  assert.equal(start('?recap=1~x'), 'killington');
  assert.equal(start('?recap=1~x', { saved: 'vail' }), 'vail');
});

test('the home page can be gone back to', () => {
  assert.equal(start('?home', { saved: 'vail' }), null);
  assert.equal(start('', { saved: 'vail', at: 'home' }), null);
  assert.equal(start('', { saved: 'vail', at: 'map' }), 'vail');
});

test("the addresses of the home page and of the map after it keep an ad's own parts and nothing of the last resort", () => {
  assert.equal(addressOf('/', '', true), '/?home');
  assert.equal(addressOf('/', '?home', false), '/');
  assert.equal(addressOf('/', '?resort=vail&panel=back&trail=x&recap=1~x', true), '/?home');
  assert.equal(addressOf('/', '?utm_medium=cpc&gclid=abc', false), '/?utm_medium=cpc&gclid=abc');
  assert.equal(addressOf('/', '?resort=vail&gclid=abc', true), '/?home&gclid=abc');
});

test('the latest trip names the mountain; one from before there were several is at Killington', () => {
  assert.equal(latestTripResort([]), null);
  assert.equal(latestTripResort([{ resortId: 'stowe', startDate: '2026-12-20' }, { resortId: 'vail', startDate: '2026-12-28' }]), 'vail');
  assert.equal(latestTripResort([{ startDate: '2026-02-14' }]), 'killington');
});

test("the home page's pictures, runs and counts are the maps' of today (else: node tools/make_home_assets.cjs)", () => {
  const { hero, mountains } = JSON.parse(text('src/components/HomePage/home.json'));
  const resorts = text('src/resorts.ts');
  for (const m of [hero, ...mountains]) {
    assert.ok(resorts.includes(`('${m.id}', `), `${m.id} is a resort`);
    assert.equal(createHash('sha256').update(readFileSync(new URL(`public/maps/${m.map}.jpg`, root))).digest('hex'), m.sha256, `${m.map}.jpg has changed`);
    const list = text(`src/data/resorts/${m.id}/trails.ts`).split('export const trails')[1];
    assert.equal(list.match(/\{ id: '/g)?.length, m.runs, `${m.id}: number of runs`);
    if (m !== hero) assert.ok(existsSync(new URL(`public/home/${m.id}.webp`, root)), `${m.id}.webp`);
  }
  const trails = text(`src/data/resorts/${hero.id}/trails.ts`);
  for (const run of hero.day.flat()) assert.ok(trails.includes(`id: '${run.id}'`), run.id);
});
