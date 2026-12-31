# Google Ads campaign

Google Search ads for www.myskiruns.app, as Google Ads Editor import files.
**Trail Maps**, one ad group per resort in the app, has been running since
Dec 31, 2026, at $5 a day. **Ski Run Tracker**, five ad groups for people
looking for a way to track their runs, has never been loaded into the account
(`npm run ads:build` prints the current counts). Each ad group has a
responsive search ad, and each campaign has sitelinks, callouts and a
structured snippet. The files import campaigns **paused**, so a new one costs
nothing until you enable it, but importing `1-campaigns.csv` again would
pause the one that's running (Importing, below).

| file | what |
|---|---|
| [`preview.md`](preview.md) | every ad, keyword and asset, for reading |
| `editor/1-campaigns.csv` … `editor/9-structured-snippets.csv` | the import files, in import order |
| [`build.mjs`](build.mjs) | makes all of the above (`npm run ads:build`); the ad text, keywords and settings live here |

## The plan

### Who the ads are for

| campaign | ad groups | typical search | where the ad goes |
|---|---|---|---|
| **Trail Maps** | one per resort, from Vermont to British Columbia and Alaska | "stowe trail map", "whistler piste map" | that resort's map: `?resort=stowe` |
| **Ski Run Tracker** | Ski Run Tracker, Ski Trail Checklist, Ski Trip Log, Interactive Trail Maps, Brand | "app to track ski runs" | the home page |

Most of the budget goes to **resort trail-map searches**, where the site has
its best match. Someone searching "vail trail map" wants the map. The ad takes
them to that map, with every run clickable and a count of what they've skied.
Each resort's ad uses the resort's name, its run count and its own terrain
("Back Bowls & Blue Sky Basin", "Mt. Mansfield & Spruce Peak").

The **tracker** campaign competes with GPS apps such as Slopes, so its ads
say plainly that the app works differently: "No GPS, Just Tap the Map". That
way people who want automatic tracking don't click. Searches about GPS,
watches, speed or other apps by name are blocked with negative keywords.

Trail Maps was planned as two campaigns, East and West. They had the same
settings and searches, and one small budget goes further when it can follow
whichever resorts people search for that day, so they are one campaign. An
eastern resort's ad group has its own sitelinks and snippet
(`EAST_SITELINKS`), so its ad shows other eastern resorts, not the Rockies.

### Keywords and negatives

- **Phrase and exact match only.** Broad match needs conversion data to work
  well, and there isn't any yet.
- Each resort has "trail map", "ski map", "ski trails", "trail list" and
  "run map" searches, plus the names people use for it ("breck", "smuggs",
  "canyons village", "alpine meadows", "moonlight basin", "whistler piste map").
- **Ambiguous names** appear on their own only in exact searches ("keystone
  trail map") or next to "ski" ("keystone ski map"). Otherwise they appear
  only in longer forms ("keystone resort trail map"). For example:
  - Keystone, also a town in South Dakota;
  - Park City, also a summer trail network;
  - Winter Park, also a city in Florida;
  - Sugarloaf, also a mountain in Maryland;
  - Big Sky, also a college conference, a TV series and Montana's nickname;
  - Heavenly, also a word for desserts, beds and spas: it appears only next
    to "ski", "lake tahoe" or "tahoe" ("heavenly ski map", "heavenly tahoe
    trail map"), or exactly as "heavenly trail map";
  - Snowshoe, Brighton, Solitude and Beaver Creek, whose exact "trail map"
    searches can also come from people looking for snowshoe or hiking trails.
    Check these four first in the search terms report.

  Negatives block the other meanings ("south dakota", "deer valley",
  "florida", "maryland", "football", "tv", "country", "hash", "bed").
- **Campaign negatives** block what people usually want with a resort's name
  besides the winter map: summer trails and bike parks, lodging, lift
  tickets and passes, weather, webcams, snow reports, jobs, trail-map
  posters and other merchandise, and news.

### The ads

Each ad group has one responsive search ad: 15 headlines and 4 descriptions,
which Google mixes and matches. Two headlines are pinned to position 1, so
the first thing people read is always their own search: "Vail Trail Map" or
"Interactive Vail Trail Map". One way the Vail ad can show:

> Sponsored · myskiruns.app/Vail/Trail-Map
> **Vail Trail Map | 194 Vail Runs to Check Off | Works Offline on the Mountain**
> Tap any of the 194 runs on the Vail trail map to mark it skied. See what's left. A free,
> independent web app. No app download or sign-up, and it works offline once opened.
> Vail Back Bowls Map · Blue Sky Basin Map · Breckenridge Trail Map · Park City Mountain Map

Every claim matches what the app does today:

- It's free, with no app to install and no sign-up.
- It works offline once a resort has been opened.
- Conditions are rated by skiers.
- Trip recaps can be shared.

The ads don't mention syncing between devices, because accounts aren't
switched on in production yet. Once they are, add a "Syncs Across Devices"
callout. Run counts come from each resort's `trails.ts`.

### Settings

`1-campaigns.csv` and `2-locations.csv` set these values. The rows marked
"by hand" have no CSV column, so set them in Editor before posting.

| setting | Trail Maps | Ski Run Tracker |
|---|---|---|
| type, networks | Search; Google Search only (no Search Partners, no Display Network) | same |
| locations | United States, Canada | same |
| location option (by hand) | Presence or interest (the default); brings in trip planners from abroad, e.g. the UK and Australia for Whistler | **Presence**: people in the US or Canada |
| languages | English | English |
| budget | $5/day | $2/day |
| bidding | Maximize clicks, max CPC $1.00 | Maximize clicks, max CPC $1.50 |
| final URL suffix | `utm_source=google&utm_medium=cpc&utm_campaign=trail-maps-west`: the campaign's first name, kept so its visits stay under one name | `…ski-run-tracker` |
| EU political ads (by hand) | No | No |
| AI Max, automatically created assets, broad match (by hand) | Off | Off |

AI Max and automatically created assets let Google write its own headlines
and choose its own landing pages. Leave them off so no ad promises GPS
tracking or sends someone to the wrong resort. Also go to **Recommendations →
Auto-apply** and turn all of them off. Otherwise Google may add broad-match
keywords or change the bidding without asking.

### Budget and season (2026-27)

| dates | what | budget |
|---|---|---|
| Dec 31 to Jan 17 | running, in peak season; learn which resorts and searches work before MLK weekend (Jan 16-18) | $5/day |
| Jan 18 to Mar 14 | peak: Presidents' Day week (Feb 13-21), Quebec's spring break (early March) | $5/day, or more if click-through rate holds and the campaign shows "Limited by budget" |
| Mar 15 to Apr 18 | spring; pause each resort's ad group when the resort closes | $5/day |
| late April | pause the campaign until next season | $0 |

From Dec 31 to Apr 18 that's about $545 at a flat $5/day. Ski Run Tracker
would add $2 a day. Maximize clicks spends less when there are fewer
searches. Google can spend up to twice the daily budget on a busy day, but
never more than 30.4 days' worth in a month. Automated rules (**Tools →
Rules**) can change the budget on these dates for you.

Next season, launch in mid-November as resorts open.

## Launch checklist

Trail Maps is already loaded and running. These steps are for Ski Run
Tracker, or for starting over in another account.

The site's side is done: each resort's page names the resort in its tab
title, and the map says "My Ski Runs is an independent app, not affiliated
with Vail". That line supports Google's rules for informational sites that
use a trademark (the resort's name) in ad text, so keep it.

1. **Create the Google Ads account** (ads.google.com). If it pushes you into
   its guided "Smart" or Performance Max setup, choose to create the account
   without a campaign, or switch to Expert mode. Add billing. Complete
   **advertiser verification** when Google asks. It sets a deadline, and ads
   stop if it's missed.
2. **Import** the files (next section) and post them. Everything stays
   paused.
3. **Wait for ad review** (usually about a business day). Fix anything shown
   as disapproved or limited (Policy notes, below).
4. **Enable the campaigns.**
5. Optional: add **business name and logo** assets ("My Ski Runs" and
   `public/icon-512.png`) once the advertiser is verified.

## Importing with Google Ads Editor

Google Ads Editor is Google's free desktop app for bulk changes
(ads.google.com/home/tools/ads-editor). The files use the column names it
recognizes.

1. Open Editor, sign in, and download the account.
2. Go to **Account → Import → From file…** and pick `editor/1-campaigns.csv`.
   Editor previews the rows. If it shows a column it didn't recognize, choose
   the matching field in the preview's column list. Accept the changes.
3. Import the other files in order, 2 to 9. Locations and ad groups attach
   to the campaigns from file 1, so keep the campaign names as they are. In
   files 7 and 9, a row with an ad group belongs to that ad group, and a row
   without one to the whole campaign.
4. Check each campaign in the edit panel: Search type, **Google Search only**
   (untick Display Network if it's ticked), budget, Maximize clicks with its
   CPC limit, locations, languages, and the "by hand" settings above.
5. Click **Check changes**, fix anything it flags, then **Post**.

To change something later, edit `build.mjs`, run `npm run ads:build`, and
import the changed files again. Leave out `1-campaigns.csv` while a campaign
is running: its rows say Paused. Editor adds what's new, but it never deletes
anything, so remove dropped keywords, callouts and sitelinks in Editor. An
ad can't be edited in place, either: a changed ad imports as a new one
alongside the old, so remove the old ad.

## After launch

- **Daily for the first week, then weekly: Search terms report** (Insights
  and reports → Search terms). Add anything off-topic as a negative keyword.
  Expect hiking and summer searches, town maps and lift-ticket searches at
  first. Add campaign negatives to `TRAIL_MAP_NEGATIVES` or
  `TRACKER_NEGATIVES` in `build.mjs` too, so the next build keeps them.
- **Click-through rate.** For searches this specific, 5% or more is healthy.
  Under 2% means the ad doesn't match what people want: check the search
  terms first, then the headlines.
- **Budget between campaigns.** If one campaign is "Limited by budget" and
  has a good click-through rate, move budget to it from a weaker one.
- **Asset report** (Ads → Assets), after two to four weeks: replace
  headlines rated "Low" with new ones in `build.mjs`.
- **Search lost impression share (rank)** is high and the click-through
  rate is good: raise the max CPC limit by about $0.25.

### Measuring results

Maximize clicks needs no conversion tracking to run. What visitors do once
they're on the site shows in the "Run marked" goal in Google Ads (Goals): the
first run marked after an ad click, one per click, sent by the site's Google
tag (`src/adGoal.ts`). To see it per ad group or ad, segment the report by
conversion action. The goal is filed under Google's "Sign-up" category, the
closest it offers, and each one is worth $1 there only because Google asks
for a value. The site's privacy note is at `/privacy/`.

Not counted yet: installs to the home screen and shared trip recaps.

Once you have about 30 marked runs a month, consider switching to Maximize
conversions, and first take Google's own "Page view" goal out of the account
defaults, or the bids would chase page views. The final URL suffix also tags every ad visit with
`utm_source=google`, and Vercel Web Analytics records the tagged address, so
ad visits can be told apart from the rest there too.

## Policy notes

- **Resort names are trademarks.** Bidding on them as keywords is allowed.
  Using them in ad text is allowed for informational sites (Google's
  trademark policy). That's why the landing page says the app is
  independent, and the ads never say "official".
  - A resort that has filed a trademark complaint with Google can still get
    its ads marked "Eligible (limited)" or disapproved.
  - If that happens, ask Google for a review as an informational site. If
    that's refused, replace that ad group's resort-name headlines with
    generic ones, such as "Interactive Ski Trail Map".
- **"App Store" is Apple's trademark**, so the ads say "No App to Download".
- **Keep every final URL on www.myskiruns.app.** The bare myskiruns.app
  redirects there, and a myskiruns.vercel.app URL would show a different
  domain in the ad.
- **The trail maps are the resorts' artwork.** Paid ads make the site more
  visible, so keep the independent-app line on the map.

## Changing the campaign

Everything comes from `build.mjs`:

- `CAMPAIGNS`: budgets, CPC limits, languages, the name in the ad links.
- `MAX_SITELINKS`: how many sitelinks a campaign gets, biggest resorts first.
- `EAST_SITELINKS`: which resorts an eastern resort's ad links to.
- `RESORT_ADS`: each resort's short name, terrain headline, keyword names
  and negatives.
- The shared headlines and descriptions.
- `TRACKER_GROUPS`: the tracker campaign's ad groups.
- The negative lists and the assets.

Run counts and the resort list come from the app (`src/resorts.ts`,
`src/data/resorts/<id>/trails.ts`). A negative keyword that would block one
of its campaign's own keywords stops the build. So does a resort added to the
app without an entry in `RESORT_ADS`, and the error names it. Add the entry,
run `npm run ads:build`, and import the files again (Importing, above). The
run totals in the tracker ads change too, and the rounded ones in the callouts
now and then.

Not included, and worth considering later:

- **A campaign on competitors' names** (Slopes, Ski Tracks). It's allowed
  in the US and Canada as keywords but not in ad text, and those ads usually
  get a low click-through rate.
- **Image assets** from app screenshots, once the account qualifies.
- **Display, YouTube and Performance Max.** Not worth it at this budget:
  they spend mostly outside search.
