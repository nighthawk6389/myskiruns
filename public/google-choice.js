// Google's tag (container GTM-P7M3VBMK, for Google Ads) and the visitor's say over it, on every page: the app's and
// the landing pages' (scripts/googleTag.ts puts it in builds made on Vercel).
//
// Nothing is loaded from Google until this script decides it may be:
//   - the visitor's own answer, kept on the device for a year, comes first;
//   - with none, a browser sending Global Privacy Control has said no;
//   - with neither, /api/region says whether this place has to be asked first (api/_lib/region.ts). If so the
//     question is shown, and the tag waits for a yes; if not, the tag runs.
// "Cookie settings" (any element with data-cookie-settings) opens the question again. Saying no deletes the cookies
// the tag set and reloads the page, so that nothing of Google's is left running in it. The yes covers measuring our
// ads and no more: ad personalization and analytics cookies stay denied. The tag never runs on a shared day's page
// (?recap=), whose address has that day's runs in it. /privacy/ tells visitors all this: keep the two in step.
// Checked by tools/google_choice_check.cjs.
(() => {
  const TAG = 'https://www.googletagmanager.com/gtm.js?id=GTM-P7M3VBMK';
  const KEY = 'myskiruns.googleTag';
  const YEAR = 365 * 24 * 3600 * 1000;
  const sharedDay = new URLSearchParams(location.search).has('recap');
  const store = (() => {
    try {
      return localStorage;
    } catch {
      return null; // blocked by the browser
    }
  })();
  let allowed = null; // null: not known yet, or being asked
  let loaded = false;
  let box = null;
  let opener = null;

  /** The visitor's answer: true, false, or null (none, or a year old). */
  function saved() {
    try {
      const a = JSON.parse(store.getItem(KEY));
      return typeof a.allow === 'boolean' && Date.now() - a.at < YEAR ? a.allow : null;
    } catch {
      return null;
    }
  }

  function load() {
    if (loaded || sharedDay) return;
    loaded = true;
    // first in the queue, before anything the page has already told the tag
    (function () {
      window.dataLayer.unshift(arguments);
    })('consent', 'default', {
      ad_storage: 'granted',
      ad_user_data: 'granted',
      ad_personalization: 'denied',
      analytics_storage: 'denied',
    });
    const s = document.createElement('script');
    s.async = true;
    s.src = TAG;
    document.head.append(s);
  }

  /** Delete what Google's tag keeps on this site: its cookies (_gcl_*, _ga*) and its localStorage copy. */
  function tidy() {
    const host = location.hostname.split('.');
    const domains = ['', ...host.slice(0, -1).map((_, i) => `; domain=${host.slice(i).join('.')}`)];
    for (const cookie of document.cookie.split('; ')) {
      const name = cookie.split('=')[0];
      if (/^_(gcl|ga|gid|gac)/.test(name)) for (const d of domains) document.cookie = `${name}=; path=/; max-age=0${d}`;
    }
    for (const k of Object.keys(store ?? {})) if (k.startsWith('_gcl')) store.removeItem(k);
  }

  /** Act on an answer, given here or in another tab. */
  function apply(allow) {
    allowed = allow;
    close();
    if (allow) return load();
    if (loaded) window.gtag('consent', 'update', { ad_storage: 'denied', ad_user_data: 'denied' });
    tidy();
    if (loaded) location.reload();
  }

  function answer(allow) {
    try {
      store.setItem(KEY, JSON.stringify({ allow, at: Date.now() }));
    } catch {
      // it lasts for this page
    }
    apply(allow);
  }

  function close() {
    if (!box) return;
    const hadFocus = box.contains(document.activeElement);
    box.remove();
    box = null;
    if (hadFocus && opener && opener.isConnected) opener.focus();
    opener = null;
  }

  function show() {
    if (box) return;
    box = document.createElement('section');
    box.id = 'google-choice';
    box.tabIndex = -1;
    box.setAttribute('aria-label', 'Cookie settings');
    const now = allowed === null ? '' : ` <b>They're ${allowed ? 'on' : 'off'} now.</b>`;
    box.innerHTML = `<style>
#google-choice{position:fixed;z-index:14;left:12px;bottom:34px;width:min(400px,calc(100vw - 24px));padding:14px 16px;border-radius:14px;
background:#1e293b;border:1px solid #64748b;box-shadow:0 12px 32px rgba(0,0,0,.5);color:#f1f5f9;
font:14px/1.45 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;text-align:left}
#google-choice p{margin:0 0 12px}#google-choice a{color:inherit;text-decoration:underline}
#google-choice div{display:flex;gap:10px}
#google-choice button{flex:1;min-height:44px;border:1px solid #94a3b8;border-radius:10px;background:#334155;color:#f1f5f9;font:inherit;font-weight:700;cursor:pointer}
@media (hover:hover){#google-choice button:hover{background:#475569}}#google-choice :focus-visible{outline:2px solid #fbbf24;outline-offset:2px}
@media (max-width:760px){#google-choice{left:0;right:0;bottom:0;width:auto;border-width:1px 0 0;border-radius:14px 14px 0 0;
padding-bottom:max(14px,env(safe-area-inset-bottom))}}
</style>
<p>We advertise on Google. Can Google set cookies here, so we can see which ads bring skiers to My Ski Runs? The app works the same either way.${now} <a href="/privacy/" target="_blank" rel="noopener noreferrer">Privacy</a></p>
<div><button type="button">No thanks</button><button type="button">Allow</button></div>`;
    const [no, yes] = box.querySelectorAll('button');
    no.addEventListener('click', () => answer(false));
    yes.addEventListener('click', () => answer(true));
    document.body.prepend(box); // first in the tab order
  }

  document.addEventListener('click', (e) => {
    const link = e.target instanceof Element && e.target.closest('[data-cookie-settings]');
    if (!link) return;
    show();
    opener = link;
    box.focus();
  });
  // opened from "Cookie settings", it can be left as it was
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && opener) close();
  });

  addEventListener('storage', (e) => {
    if (e.key === KEY && saved() !== null) apply(saved());
  });
  allowed = saved();
  // with storage blocked an answer couldn't be kept: take that as a no too, rather than ask on every page
  if (allowed === null && (navigator.globalPrivacyControl || !store)) allowed = false;
  if (allowed !== null) return apply(allowed);
  if (sharedDay) return;
  fetch('/api/region')
    .then((r) => r.json())
    .then((r) => r.ask !== false)
    .catch(() => true)
    .then((ask) => {
      if (allowed !== null) return; // answered meanwhile
      if (!ask) {
        allowed = true;
        return load();
      }
      tidy(); // cookies from before the site asked
      if (navigator.onLine) show();
    });
})();
