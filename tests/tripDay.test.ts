// Run with `npm test`. The day a trip starts on is the skier's own
// (src/trips/day.ts), not the one in Greenwich.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { dayOf } from '../src/trips/day.ts';

const inZone = (zone: string, when: string) => {
  const before = process.env.TZ;
  process.env.TZ = zone;
  try {
    return dayOf(new Date(when));
  } finally {
    if (before === undefined) delete process.env.TZ;
    else process.env.TZ = before;
  }
};

test('an evening in the mountains is still today', () => {
  assert.equal(inZone('America/Denver', '2027-01-02T00:30:00Z'), '2027-01-01');
  assert.equal(inZone('America/Vancouver', '2027-03-01T05:00:00Z'), '2027-02-28');
});

test('a morning east of Greenwich is already today', () => {
  assert.equal(inZone('Asia/Tokyo', '2026-12-31T23:30:00Z'), '2027-01-01');
});

test('in Greenwich, and with one-digit months and days', () => {
  assert.equal(inZone('UTC', '2027-02-03T12:00:00Z'), '2027-02-03');
});
