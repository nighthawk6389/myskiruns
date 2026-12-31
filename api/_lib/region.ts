// Whether a visitor is asked before Google's tag runs (public/google-choice.js). In the United States, and in
// Canada outside Quebec, the tag may run with a notice (/privacy/) and a way to turn it off ("Cookie settings" on
// every page). Everywhere else, Europe and Quebec above all, the law or caution wants a yes first; so does a visitor
// whose place isn't known. Vercel names the place from the request's IP address; nothing is stored.
export function mustAsk(country: string | null, region: string | null): boolean {
  if (country === 'US') return false;
  if (country === 'CA') return !region || region === 'QC';
  return true;
}

export function handleRegion(req: Request): Response {
  const ask = mustAsk(req.headers.get('x-vercel-ip-country'), req.headers.get('x-vercel-ip-country-region'));
  // the visitor's own browser may keep it for an hour; no shared cache may, since it differs by place
  return new Response(JSON.stringify({ ask }), {
    headers: { 'content-type': 'application/json', 'cache-control': 'private, max-age=3600' },
  });
}
