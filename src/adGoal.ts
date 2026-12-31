// The Google Ads goal "Run marked": the first run marked in a visit tells the Google tag in the page
// (scripts/googleTag.ts), so the ads' reports show which of them bring people who use the app. Google keeps one per
// ad click. Nothing about the run or the trip is sent. Where the visitor has said no to the tag, or hasn't answered
// yet, the message stays in the page (public/google-choice.js). The tag is only in builds made on Vercel: elsewhere
// there is no gtag and nothing happens. /privacy/ (scripts/landingPages.ts) tells visitors about it.

/** The goal's address, from its event snippet in Google Ads (Goals > Run marked). Not a secret: it is sent by every page. */
export const RUN_MARKED_GOAL = 'AW-18668137774/jAsGCOKGvtkdEK7a1MVF';

type Gtag = (command: 'event', name: string, params: Record<string, string>) => void;

let counted = false;

export function countRunMarked(page: { gtag?: Gtag } = globalThis as { gtag?: Gtag }) {
  if (counted || typeof page.gtag !== 'function') return;
  counted = true;
  try {
    page.gtag('event', 'conversion', { send_to: RUN_MARKED_GOAL });
  } catch {
    // counting must never get in the way of marking a run
  }
}
