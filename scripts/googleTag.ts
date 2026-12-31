// The Google tag (Google Tag Manager container GTM-P7M3VBMK, for Google Ads), as Google gives it, for the <head> of
// every page: the app's (index.html, by vite.config.ts) and the landing pages' (scripts/landingPages.ts). What it
// measures is set up in the container, not here. Only builds made on Vercel have it, as src/analytics.ts: local
// builds and the browser checks must not count as visits.
export const GOOGLE_TAG = `<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-P7M3VBMK"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
</script>`;

export const googleTag = () => (process.env.VERCEL ? GOOGLE_TAG : '');
