// Run with `npm test`. The Google Ads goal for marked runs (src/adGoal.ts).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { countRunMarked, RUN_MARKED_GOAL } from '../src/adGoal.ts';

test('the first run marked in a visit is counted once, and says nothing about the run', () => {
  assert.doesNotThrow(() => countRunMarked({}), 'no Google tag (a local build): nothing happens');
  const sent: unknown[][] = [];
  const page = { gtag: (...args: unknown[]) => void sent.push(args) };
  countRunMarked(page);
  countRunMarked(page);
  assert.deepEqual(sent, [['event', 'conversion', { send_to: RUN_MARKED_GOAL }]]);
  assert.match(RUN_MARKED_GOAL, /^AW-\d+\/[\w-]+$/);
});
