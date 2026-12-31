// Run with `npm test`. Who is asked before Google's tag runs (api/_lib/region.ts).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { handleRegion } from '../api/_lib/region.ts';

const ask = async (country?: string, region?: string) => {
  const headers: Record<string, string> = {};
  if (country) headers['x-vercel-ip-country'] = country;
  if (region) headers['x-vercel-ip-country-region'] = region;
  const res = handleRegion(new Request('https://www.myskiruns.app/api/region', { headers }));
  assert.match(res.headers.get('cache-control') ?? '', /private/, 'never kept by a shared cache');
  return ((await res.json()) as { ask: boolean }).ask;
};

test('Europe, Quebec and unknown places are asked first; the US and the rest of Canada are not', async () => {
  for (const [country, region] of [['CA', 'QC'], ['FR', 'IDF'], ['GB', 'ENG'], ['CH', 'VS'], ['NO', ''], ['AU', 'NSW'], ['CA', ''], ['', '']])
    assert.equal(await ask(country, region), true, `${country} ${region}`);
  for (const [country, region] of [['US', 'VT'], ['US', 'CA'], ['US', ''], ['CA', 'BC'], ['CA', 'AB'], ['CA', 'ON']])
    assert.equal(await ask(country, region), false, `${country} ${region}`);
});
