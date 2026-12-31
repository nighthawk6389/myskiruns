// The Google tag (Google Tag Manager container GTM-P7M3VBMK, for Google Ads), for the <head> of every page: the app's
// (index.html, by vite.config.ts) and the landing pages' (scripts/landingPages.ts). Google's own snippet loads its
// script at once; here public/google-choice.js does, only when the visitor's answer or place allows it. Until then
// what the page tells the tag (src/adGoal.ts) waits in dataLayer and goes nowhere. What the tag measures is set up in
// the container, not here. Only builds made on Vercel have it, as src/analytics.ts: local builds and the browser
// checks must not count as visits.
export const GOOGLE_TAG = `<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
</script>
<script defer src="/google-choice.js"></script>`;

/** Opens the question again, on any page with the tag; public/google-choice.js answers its click. */
export const COOKIE_SETTINGS = '<button type="button" class="link" data-cookie-settings>Cookie settings</button>';

export const googleTag = () => (process.env.VERCEL ? GOOGLE_TAG : '');
export const cookieSettings = () => (process.env.VERCEL ? COOKIE_SETTINGS : '');
