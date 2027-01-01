// When the home page shows (src/components/HomePage/), as plain functions, so tests/home.test.ts runs them without a browser.

interface Device {
  /** the last resort used on this device */
  saved: string | null;
  /** the resort of the latest trip on this device */
  tripResort: string | null;
  /** is it a resort we have? */
  has: (id: string) => boolean;
}

/** The mountain of someone who has been here before. */
export function lastResort({ saved, tripResort, has }: Device): string | null {
  return [saved, tripResort].find((id) => id && has(id)) ?? null;
}

/** Where a visit starts: a resort's id, or null for the home page. The home page is for someone new: an address that
 * names a resort we have, a shared day, or a resort or trips kept on this device go straight to a map.
 * `?home` always shows it, and so does coming back to it (`at`: the browser's own history entry). */
export function startAt(o: Device & {
  search: string;
  at?: 'home' | 'map';
  /** the map a shared day opens on when its link names no resort we have */
  first: string;
}): string | null {
  const q = new URLSearchParams(o.search);
  const named = q.get('resort');
  if (named && o.has(named)) return named;
  const known = lastResort(o);
  if (q.has('recap')) return known ?? o.first;
  if (q.has('home') || o.at === 'home') return null;
  return known;
}

/** The address of the map after the home page, or the home page's own (`home`): what an ad or a campaign put in it stays
 * (the ads' tag may read it later), what picked the page doesn't, so a reload opens the last resort used. */
export function addressOf(pathname: string, search: string, home: boolean): string {
  const q = new URLSearchParams(search);
  for (const k of ['home', 'resort', 'panel', 'trail', 'recap']) q.delete(k);
  const rest = [home ? 'home' : '', q.toString()].filter(Boolean).join('&');
  return pathname + (rest ? `?${rest}` : '');
}

/** The resort of the latest of these trips: where to start on a device that has trips and no saved resort. */
export function latestTripResort(trips: readonly { resortId?: string; startDate: string }[]): string | null {
  const last = trips.reduce<(typeof trips)[number] | null>((a, t) => (!a || t.startDate > a.startDate ? t : a), null);
  // trips from before there were other resorts are Killington's
  return last ? (last.resortId ?? 'killington') : null;
}
