// How a visit began, from the page's own address and the page before it: sent with the counts of resorts opened and
// runs tapped and marked (src/analytics.ts), so they tell which visits use the map. Worked out on the page and kept
// nowhere. /privacy/ (scripts/landingPages.ts) tells visitors about it.

/** 'ad: <campaign>' (or 'ad'), 'shared day', 'trail map page' (our own, /<id>-trail-map/ or /trail-maps/),
 * 'home page' (an address with no resort in it), else 'link': an address that names a resort. */
export function arrivedBy(address: string, referrer: string): string {
  const url = new URL(address);
  const q = url.searchParams;
  if (q.get('utm_medium') === 'cpc' || q.has('gclid')) {
    // the ads' own campaign names (marketing/google-ads/build.mjs); anything else in the address isn't repeated
    const campaign = q.get('utm_campaign') ?? '';
    return /^[a-z][a-z-]{0,39}$/.test(campaign) ? `ad: ${campaign}` : 'ad';
  }
  if (q.has('recap')) return 'shared day';
  // (no URL.canParse: older phones don't have it)
  const from = /^https?:\/\/([^/]+)(\/[^?#]*)/.exec(referrer);
  if (from?.[1] === url.host && /^\/([a-z0-9-]+-trail-map|trail-maps)\/?$/.test(from[2])) return 'trail map page';
  return q.has('resort') ? 'link' : 'home page';
}
