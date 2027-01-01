# Trail reports: the resort's own list of its trails

A resort's trail report (the "terrain and lift status" list on its website) names every trail with its rating and
area. It is the best check on a map's reading: names as the resort spells them (the map prints capitals and
abbreviations), the rating of each run against the symbol printed by it, the area or lift pod each belongs to, and
the runs a map leaves out or prints twice. Resorts so far took it into account in `resort.py` (`NAMES` spelled by
it, `RENAME`, `RATING`, `AREA_OF`; Smugglers' Notch, Whistler Blackcomb, Park City, Palisades Tahoe, Big Sky,
Heavenly; Keystone's `REPORT_NAMES`), and Big Sky, Heavenly, Keystone, Deer Valley, Mt. Bachelor, Steamboat, Mammoth,
Snowmass, Buttermilk, Aspen Highlands, Snowbasin, Whitefish, Northstar, Schweitzer, Alta, Beaver Creek, Big Bear, Jackson Hole, Snowbird, Arapahoe Basin, Telluride, Crested Butte, Mount Snow, Stratton, Crystal Mountain, Brighton, Solitude, Snowshoe, Loon, Sun Valley, Mt. Hood Meadows, Taos, Lutsen, Loveland, Castle Mountain, Marmot Basin, Ski Santa Fe, 49 Degrees North, Kimberley, Nakiska, Bogus Basin, Wolf Creek, Granite Peak, Bridger Bowl, Cannon, Bolton Valley, Red Lodge, Attitash, Whitewater, Sunlight, Silver Mountain, Discovery, Bear Valley, Mount Sunapee, Snoqualmie, Mont-Sainte-Anne, Red River and Monarch keep it as `tools/trailmap/resorts/<id>/report.json` (`_source`, then rows of `[name, area, rating]`). It isn't the truth
about the map: where the two differ, the map's printed symbol is kept unless the map is ambiguous (two symbols),
and each difference is listed in the resort's header.

Where to find it, by the platform the resort's site uses:

## Vail Resorts' sites (Park City, Heavenly, Whistler Blackcomb, Vail, Breckenridge, Keystone, ...)

The terrain-and-lift-status page (`/the-mountain/mountain-conditions/terrain-and-lift-status.aspx`) embeds the
data as `FR.TerrainStatusFeed = {...}`, twice: the lift widget's copy (difficulties as numbers) and the trail
widget's (labels: Green, Blue, Black, DoubleBlack, Extreme, TerrainPark). The sites refuse curl, so render the page
in headless Chromium:

```bash
PLAYWRIGHT_PATH=$(npm root -g)/playwright node tools/trailmap/reports/fetch_page.cjs \
  https://www.parkcitymountain.com/the-mountain/mountain-conditions/terrain-and-lift-status.aspx work/park-city/terrain
python3 -I tools/trailmap/reports/extract_feed.py work/park-city/terrain/page.html work/park-city/feed
python3 -I tools/trailmap/reports/feed_trails.py work/park-city/feed/<the trail widget's feed>.json
```

`tools/trailmap/reports/vail_feed.sh vail www.vail.com` does the three in one go.

Out of season the feed lists no trails. Use a capture from the season in Common Crawl instead:

```bash
# which crawls captured the page (the index server, with retries; it is often slow)
tools/trailmap/reports/cc_query.sh 'www.skiheavenly.com/the-mountain/mountain-conditions/terrain-and-lift-status.aspx*' \
  work/heavenly/cdx.jsonl CC-MAIN-2026-04 CC-MAIN-2025-51 CC-MAIN-2024-51
# or without the index server: a binary search of the crawl's cluster.idx, then the WARC records (--fetch)
python3 -I tools/trailmap/reports/cc_lookup.py CC-MAIN-2026-04 \
  'com,skiheavenly)/the-mountain/mountain-conditions/terrain-and-lift-status.aspx' work/heavenly/cc --fetch
python3 -I tools/trailmap/reports/warc_to_html.py work/heavenly/cc/<record>.warc work/heavenly/cc/page.html
python3 -I tools/trailmap/reports/extract_feed.py work/heavenly/cc/page.html work/heavenly/cc/feeds
python3 -I tools/trailmap/reports/feed_trails.py work/heavenly/cc/feeds/<feed>.json \
  --out tools/trailmap/resorts/heavenly/report.json --key trails --source "..."
```

Keystone's `report.json` is one such capture (2025-11-18, CC-MAIN-2025-47: CC-MAIN-2026-04 has none, and the index
server didn't answer for CC-MAIN-2025-51 or CC-MAIN-2026-08). Heavenly's `report.json` is two such captures
(2026-01-12, CC-MAIN-2026-04, as `trails`; 2024-12-13, CC-MAIN-2024-51, the season its map was drawn for, as
`trails_2024_25`); `feed_trails.py` rebuilds both lists exactly from them. Park City's names and ratings were
checked against a March 2026 capture. Whistler Blackcomb's against its terrain feed, together with the resort's own
GIS layer of runs (ArcGIS, `Ski_Runs_GDB`: names, ratings and run lines; the scripts that read it are in
`tools/archive/whistler-blackcomb/`).

Northstar's `report.json` is the trail widget's feed (the page's second `FR.TerrainStatusFeed`) on the live page of
2026-12-30: 105 rows, the terrain parks as their own area (`resorts/northstar/README.md` has the commands). Common
Crawl's capture of 2026-02-19 (CC-MAIN-2026-08, the page without `.aspx`) had 103, Lower Chute among the parks and not
yet Shortcut, Wagon Wheel KAZ and Lil Stash; no rating differs.

Beaver Creek's `report.json` is the trail widget's feed (`feed_04`) in Common Crawl's capture of 2026-02-07
(CC-MAIN-2026-08, `cc_lookup.py` on `com,beavercreek)/the-mountain/mountain-conditions/terrain-and-lift-status`; the
index found none in CC-MAIN-2026-04): 183 rows, the homeowner skiways (Resort Skiways) and McCoy Park among them.

## mtnfeed / mtnpowder (Palisades Tahoe, and many independent resorts)

The site's conditions widget loads its config from `https://v4.mtnfeed.com/resorts/<slug>.json` (the slug and
URL appear in the site's scripts), which gives the resort's id and a bearer token for the feed itself:

```bash
curl -sS -o work/palisades-tahoe/cfg.json https://v4.mtnfeed.com/resorts/palisades-tahoe.json
TOKEN=$(python3 -c "import json; print(json.load(open('work/palisades-tahoe/cfg.json'))['bearerToken'])")
curl -sS -o work/palisades-tahoe/feed.json "https://mtnpowder.com/feed/v3.json?bearer_token=$TOKEN&resortId%5B%5D=61"
```

Every trail with its rating and lift area (Palisades Tahoe's id is 61, in the config). `feed_trails.py` reads such a
feed into `report.json` rows (its areas are the feed's MountainAreas; the rating is read from each trail's icon, as
labels differ by resort: Deer Valley calls a single diamond "Expert"). Deer Valley's (`deer-valley.json`, resort 49)
was fetched out of season, every trail "closed for season": the season's list all the same. So was Steamboat's
(`steamboat.json`, resort 6), whose advanced-intermediate icon is BlueBlackSquare (a blue square and a black
diamond: blue in the app), and Mammoth's (`mammoth.json`, resort 60), whose uphill routes (UphillArrow), adventure
zones (PurpleStar) and halfpipes (Halfpipe) are icons of their own (`feed_trails.py` keeps them as they are).

Schweitzer's (`schweitzer.json`, resort 168) was fetched out of season too (2026-10-10): its Schweitzer Bowl and
Outback Bowl runs, and the cross-country trails (left out: no run of the alpine maps).

Crystal Mountain's (mtnfeed path `crystal-mountain`, resort 80) was fetched out of season (2026-10-11): 86 rows in five
areas (Frontside, North, High Campbell, South, Lower Mountain).

Loon's (Boyne reportpal, `resortName=lm`) was fetched out of season (2026-10-11): 93 rows in six areas, the Nordic
trails and uphill routes among them (no runs of the alpine map: `resort.py` leaves them out).

Sun Valley's is its interactive maps' (mountain.live, `public.mountain.live/interactive-map/v1/map/name/<map>` for
`SunValley-BaldMountain` and `SunValley-DollarMountain`, then each map's `/staticPoiData?lang=en`; the items whose
`data.type` is `TRAIL` and `trailType` `DOWNHILL_SKIING`, rated by `trailLevel`; `resorts/sun-valley/report_ml.py`),
fetched 2026-10-11: 140 rows, the two mountains as areas. Its runs' `paths` are drawn on another picture than the
print and don't fit it: the list only.

Stevens Pass has none to keep (2026-10-11): its status page (`/the-mountain/mountain-conditions/lift-and-terrain-status.aspx`)
lists no trail out of season, and Common Crawl's only capture of it (CC-MAIN-2025-47, 2025-11-13, before opening)
lists none either. Its printed symbols are the ratings.

Mt. Hood Meadows' is its site's trail list (`https://www.skihood.com/api/weather/trails`, plain curl: its grooming
report's, areas with their trails), empty out of season and full on 2026-12-29: `trailType` `DOWNHILL_SKIING` rows,
rated by `trailLevel`.

Snowshoe's (mtnfeed path `snowshoe`, resort 2) was fetched out of season (2026-10-11): 65 rows in two areas (Snowshoe,
Silver Creek), the glades with a Glades icon of their own.

Solitude's (mtnfeed path `solitude`, resort 65) was fetched out of season (2026-10-11): 107 rows in eight areas, the
Nordic area's cross-country and snowshoe trails among them (no runs of the alpine map: `resort.py` leaves them out).

Stratton's (mtnfeed path `stratton`, resort 1) was fetched out of season (2026-10-11): 123 rows in its six areas,
the uphill routes under Uphill Travel (no runs: `resort.py` leaves them out).

Big Bear Mountain Resort's (mtnfeed path `big-bear-mountain`, resorts 57, 58 and 173: Bear Mountain, Snow Summit,
Snow Valley, all three in one request) was fetched out of season (2026-10-10): 93 rows, each mountain an area, its
two pipes as rows with a Halfpipe icon of their own.

## Jackson Hole

Its grooming and mountain report pages (jacksonhole.com/grooming-report, a Nuxt site) load one feed,
`https://jacksonhole-prod.zaneray.com/api/all.json` (plain curl; `fetch_page.cjs` found it): snow, weather, lifts and
every winter run (`trails`: name, trailLevel GREEN_CIRCLE, BLUE_SQUARE, DOUBLE_BLUE_SQUARE, BLACK_DIAMOND,
DOUBLE_BLACK_DIAMOND, TERRAIN_PARKS), listed out of season too, with no area.
`tools/trailmap/resorts/jackson-hole/report_feed.py` reads it into `report.json` (145 rows on 2026-10-10; the double
blue square as DoubleBlue).

## Big Sky

The site's own scripts call `https://www.bigskyresort.com/api/reportpal?resortName=bs&useReportPal=true`
(`true` exactly, or nothing comes back): every trail with its lift area and rating (beginner, intermediate,
advanced intermediate, advanced, expert, high exposure). `tools/trailmap/resorts/big-sky/report.json` keeps name,
area and rating as of 2026-09-24.

Brighton's site (Boyne's too) serves the same reportpal: `https://www.brightonresort.com/api/reportpal?resortName=br&useReportPal=true`
(plain curl), every trail by lift area with its difficultyIcon and the terrain parks under their own area, listed
out of season too. `feed_trails.py` reads it (beginner Green, intermediate Blue, advanced Black, expert DoubleBlack,
the parks TerrainPark): Brighton's `report.json`, 81 rows on 2026-10-11. Other Boyne resorts' codes are their own
(Big Sky bs, Brighton br, Loon lm, Cypress cy).

Lookout Pass's (the tables of `https://skilookout.com/snow-report/`, plain curl; `resorts/lookout-pass/trail_report.py`) on 2027-01-01: 59 trails by lift, each with its one or two ratings.

Mad River Glen's (the tables of `https://www.madriverglen.com/conditions/`, plain curl; `resorts/mad-river-glen/trail_report.py`) on 2027-01-01: 60 trails by part of the mountain, with ratings.

Mt. Spokane's (the tables of `https://www.mtspokane.com/trail-maps`, plain curl; `resorts/mt-spokane/trail_report.py`) on 2027-01-01: 67 rows by lift (62 runs), no ratings.

Cypress's (`https://www.cypressmountain.com/api/reportpal?resortName=cy&useReportPal=true`, plain curl) on 2027-01-01: 64 rows by chair, the Nordic trails left out.

## Aspen Snowmass

Its grooming report page loads `https://www.aspensnowmass.com/AspenSnowmass/GroomingReport/Feed?mountain=Snowmass`
(plain curl; `mountain=` also takes the other three mountains): every trail by lift area (`areas`, each with its
`trails`), with its difficulty (beginner, intermediate, advanced, expert, extreme, terrain-park), listed out of
season too. `feed_trails.py` reads it (beginner Green, intermediate Blue, advanced Black, expert DoubleBlack, extreme
Extreme, terrain-park TerrainPark); Snowmass's `report.json` was fetched on 2026-10-09, Buttermilk's
(`mountain=Buttermilk`) on 2026-10-10, Aspen Highlands' (`mountain=AspenHighlands`) on 2026-12-30. Their uphill routes are an area of their own (Uphill Routes), left out of the
trail list. Out of season the feed for Aspen Mountain (`mountain=AspenMountain`, its page's id) lists no trails.

```bash
mkdir -p work/snowmass/report
curl -sS -o work/snowmass/report/feed.json \
  'https://www.aspensnowmass.com/AspenSnowmass/GroomingReport/Feed?mountain=Snowmass'
python3 -I tools/trailmap/reports/feed_trails.py work/snowmass/report/feed.json --source "..." \
  --out tools/trailmap/resorts/snowmass/report.json
```

## Mt. Bachelor

The lift and trail report page (`mtbachelor.com/the-mountain/lift-trail-report/`) loads its DOR trail list from
`https://api.mtbachelor.com/api/v1/dor/drupal/trails` (plain curl; `/lifts` the lifts): every trail of every season,
with its sector and rating (easiest, more difficult, most difficult, extreme). `feed_trails.py` reads such a list
(the winter alpine and terrain-park trails; its sectors are the areas), as in `resorts/mt-bachelor/README.md`.

Snowbird's lift and trail report page loads the same kind of list from
`https://api.snowbird.com/api/v1/dor/drupal/trails` (plain curl): 175 winter runs on 2026-10-10, out of season, by
sector (Gad Valley, Peruvian Gulch, Mineral Basin).

Eldora's snow report page names an address for automated readers, a Markdown table of the same list:
`https://api.eldora.com/api/v1/dor/agent-friendly/trails` (plain curl; `/lifts`, `/snow-reports`), read by
`resorts/eldora/trail_report.py`. Its sisters' sites may have one too: look in the page for `agent-friendly`.

## Snowbasin

The mountain report page (`https://www.snowbasin.com/the-mountain/mountain-report/`, plain curl) holds the trail
tables in its HTML: one per lift area (Strawberry, Needles, Porcupine, John Paul), then the access gates and the
terrain parks, each row a difficulty icon (easy, moderate, difficult, most-difficult, terrain-park), a name and a
status. Out of season it lists the summer trails, so Snowbasin's `report.json` is Common Crawl's capture of
2026-01-21 (CC-MAIN-2026-04), read by `resorts/snowbasin/mountain_report.py` (the gates left out):

```bash
python3 -I tools/trailmap/reports/cc_lookup.py CC-MAIN-2026-04 'com,snowbasin)/the-mountain/mountain-report' \
  work/snowbasin/cc --fetch
python3 -I tools/trailmap/reports/warc_to_html.py work/snowbasin/cc/CC-MAIN-2026-04_20260121160328.warc \
  work/snowbasin/cc/page.html
python3 -I tools/trailmap/resorts/snowbasin/mountain_report.py work/snowbasin/cc/page.html --source "..." \
  --out tools/trailmap/resorts/snowbasin/report.json
```

## Whitefish Mountain

`https://skiwhitefish.com/snowreport/` (plain curl) lists every run under its lift, each with its difficulty icon
(an inline SVG: a circle, a square, one diamond or two) and status, out of season too (all closed).
`resorts/whitefish/snow_report.py` reads it into `report.json` (fetched 2026-12-30; in season a groomed run has a second icon beside its rating).

## Alta

`https://www.alta.com/lift-terrain-status` (plain curl) sets `window.Alta = {...}` in the page: every lift with its runs
(name, difficulty, status), out of season too (all closed). A run under two lifts is listed under each.
`resorts/alta/status_report.py` reads it into `report.json` (fetched 2026-10-10; the Nordic track left out by
`resort.py`).

## Arapahoe Basin

Its snow report page (arapahoebasin.com/snow-report/, "Terrain & Lift Status") is server-rendered: per terrain area
its lifts, under each the zones and under those the runs, with an open/closed icon each and a difficulty icon on only a
handful. `fetch_page.cjs` saves it (`page.html`); `tools/trailmap/resorts/arapahoe-basin/status_report.py` reads the
lists into `report.json` (151 rows on 2026-10-10, out of season: every run listed, closed; the area as the report's
terrain area, the rating mostly null). The carpet and the uphill-access rows are no runs (`resort.py` leaves them out).

## Telluride

Its snow report page (tellurideskiresort.com/snow-report/, "Terrain") is server-rendered by a WordPress plugin, but
out of season it lists only some lifts' runs. The plugin also renders a plain page for scraping
(`/snow-report-scrape/`) with every lift and run, a level icon each (novice, advanced_novice, intermediate,
advanced_intermediate, expert, extreme: the map's one and two circles, one and two squares, one and two diamonds);
Common Crawl captured it in season (2026-02-12, CC-MAIN-2026-08, `cc_lookup.py` on `com,tellurideskiresort)/snow-report`).
`tools/trailmap/resorts/telluride/status_report.py` reads it (or the live page) into `report.json`: 157 rows, each
run under its lift, the hike-to terrain under the lift's own "(Hike-To Terrain)" heading.

## Smugglers' Notch

`https://www.smuggs.com/conditions/winter-report/` lists every trail with its rating and mountain (rendered by the
page; read it in headless Chromium, as above, out of the page text).

## Files here

| file | what it does |
|---|---|
| `fetch_page.cjs` | Renders a page in headless Chromium through the agent proxy; saves the HTML, its text, every JSON-ish response and the list of requests |
| `extract_feed.py` | Every `X = {json}` assignment of a TerrainStatusFeed-like variable in a page, one JSON file each |
| `feed_trails.py` | One FR.TerrainStatusFeed, mtnpowder feed, DOR trail list, Aspen Snowmass grooming feed or Boyne reportpal → report rows `[name, area, rating]`, printed or written into a `report.json` |
| `cc_query.sh` | Common Crawl's CDX index: the captures of a URL pattern in the given crawls (retries) |
| `cc_lookup.py` | The same without the index server (binary search of `cluster.idx` with range requests); `--fetch` downloads the WARC records |
| `warc_to_html.py` | One WARC response record → the page's HTML as served |
| `compare.py` | A resort's `trails.ts` against its `report.json`: runs only one of them lists, ratings that differ, names spelled otherwise |

## Crested Butte

skicb.com's status page is `/the-mountain/mountain-conditions/lift-and-terrain-status.aspx` (the other Vail Resorts
sites' `terrain-and-lift-status` answers 404 here). `report.json` is its trail widget's feed on the live page of
2026-12-30: 168 rows, Common Crawl's capture of 2026-02-12 (below) and Bubba's Way Jib Park. Out of season:

```bash
python3 -I tools/trailmap/reports/cc_lookup.py CC-MAIN-2026-08 \
  'com,skicb)/the-mountain/mountain-conditions/lift-and-terrain-status' work/crested-butte/cc --fetch
python3 -I tools/trailmap/reports/warc_to_html.py work/crested-butte/cc/CC-MAIN-2026-08_20260212224005.warc \
  work/crested-butte/cc/page.html
python3 -I tools/trailmap/reports/extract_feed.py work/crested-butte/cc/page.html work/crested-butte/cc/feeds
python3 -I tools/trailmap/reports/feed_trails.py work/crested-butte/cc/feeds/feed_04_FR_TerrainStatusFeed.json \
  --out tools/trailmap/resorts/crested-butte/report.json --source "..."
```

The rows are in six areas (Front Side, Back Side, North Face, High Lift, Ten Peaks, Learning Area), the Teocalli Bowls'
numbered runs under High Lift.

## Mount Snow

mountsnow.com's status page is `/the-mountain/mountain-conditions/lift-and-terrain-status.aspx`, as Crested Butte's and Attitash's.
Common Crawl captured it on 2025-12-14 (CC-MAIN-2025-51; the 2026 crawls hold only its other conditions pages), and
`report.json` is its trail widget's feed (`feed_03`; `feed_02` is the lifts'):

```bash
python3 -I tools/trailmap/reports/cc_lookup.py CC-MAIN-2025-51 \
  'com,mountsnow)/the-mountain/mountain-conditions/lift-and-terrain-status' work/mount-snow/cc --fetch
python3 -I tools/trailmap/reports/warc_to_html.py work/mount-snow/cc/CC-MAIN-2025-51_20251214221654.warc \
  work/mount-snow/cc/page.html
python3 -I tools/trailmap/reports/extract_feed.py work/mount-snow/cc/page.html work/mount-snow/cc/feeds
python3 -I tools/trailmap/reports/feed_trails.py work/mount-snow/cc/feeds/feed_03_FR_TerrainStatusFeed.json \
  --out tools/trailmap/resorts/mount-snow/report.json --source "..."
```

86 rows in four areas (Main Face, North Face, Sunbrook, Carinthia); Ledge is listed twice (blue and black), the
parks as TerrainPark.

## Killington (and Pico)

`https://killington.com/lifts-and-trails-status` (plain curl) has a row for every trail under the heading of its lift:
name, rating, type (glade, park) and status, out of season too.

```bash
curl -sSL -A Mozilla/5.0 https://killington.com/lifts-and-trails-status -o work/killington/report/status.html
python3 -I tools/trailmap/reports/killington_status.py work/killington/report/status.html \
  --out tools/trailmap/resorts/killington/report.json --source "killington.com/lifts-and-trails-status, 2026-12-30"
```

179 rows (Pico's too). It lists the parts of a run by name (Cascade Headwall, Cascade, Cascade Runout; Upper, Middle
and Lower Skyeburst), where the map prints the bare name by each part.

## Bretton Woods

brettonwoods.com's `snow-trail-report` page is served whole to plain curl: every trail and glade under its heading
(Mount Rosebrook, West Mountain, Zephyr Area, their glades, the Stickney System) with a rating icon.
`resorts/bretton-woods/status_report.py` reads it into `report.json` (2026-12-30: 103 rows) and stops at the Nordic
trails that follow. It has no Park Street, the terrain park the map's key names.

## Bromont

bromontmontagne.com's `en/detailed-conditions/` page is served whole to plain curl: every run under its side of the
mountain, with its number on the map and its rating's icons. `resorts/bromont/status_report.py` reads it into
`report.json` (2026-12-30: 122 runs, the same 122 as the map's key).

## Powder Mountain

powdermountain.com's `conditions` page is served whole to plain curl: every trail under its lift, the park or the
adventure terrain, a run under two headings listed twice, its rating an icon (green and blue styled spans, the diamonds
SVGs of two widths). `resorts/powder-mountain/status_report.py` reads it into `report.json` (2026-12-30: 174 rows, 151
names; the terrain park has no rating). Eleven of its names are on neither map, eleven of the maps' not in it.

## Kirkwood

A Vail Resorts site: kirkwood.com's `terrain-and-lift-status` page works as above: `report.json` is its trail
widget's feed of 2026-12-30, 110 rows, 19 of them the cross-country center's, which `resort.py` leaves out. It lists
no Corner Chute and no Bandit Park, both printed on the map; its "Terrain Parks" area is empty.

## Sugar Bowl

`https://www.sugarbowl.com/conditions` (plain curl) lists every run under its lift, open or not, with its rating and
the number (`run_id_4004`) its interactive map gives the run's group. The reader is the resort folder's own.

```bash
curl -sSL -A Mozilla/5.0 https://www.sugarbowl.com/conditions -o work/sugar-bowl/conditions.html
python3 -I tools/trailmap/resorts/sugar-bowl/status_report.py work/sugar-bowl/conditions.html \
  --out tools/trailmap/resorts/sugar-bowl/report.json --date 2026-12-30
```

105 rows [name, lift, rating 1 to 5 (5 a park), number]. It halves Rob's Run, as the map does; it shortens some names
(Sunset, Station B); three rows are on no map (Parking Return, LP Fingers, Mac Runout).

## 49 Degrees North

`https://www.ski49n.com/mountain-info/trail-status` (plain curl) lists the runs under the resort's three basins, open or
not, with no ratings. `resorts/49-degrees-north/trail_status.py` reads it into `report.json` (2026-12-31: 96 rows, 93
runs: three stand under two basins); its header has the commands.

## Lake Louise

skilouise.com's status page fills its tables from `https://status.skilouise.com/api/ski-data` (plain curl): XML with every
trail under its area, with its number on the map, its difficulty and whether it is open and groomed.
`resorts/lake-louise/run_list.py` reads it into `runs.json` (2026-12-30: 176 runs).

## Kicking Horse and Fernie

`https://kickinghorseresort.com/conditions/grooming-report` fills its tables by script from `refresh/refresh.php`
(plain curl), which holds every run by bowl with its number on the map and its rating's symbol, groomed or not. Fernie,
of the same company, has the same page with its bowls marked up another way; Kimberley's `refresh.php` has no runs (below).

```bash
curl -sSL -A Mozilla/5.0 https://kickinghorseresort.com/refresh/refresh.php -o work/kicking-horse/report/refresh.html
python3 -I tools/trailmap/reports/rcr_grooming.py kicking-horse work/kicking-horse/report/refresh.html \
  --out tools/trailmap/resorts/kicking-horse/report.json --date 2026-12-30
curl -sSL -A Mozilla/5.0 https://skifernie.com/refresh/refresh.php -o work/fernie/report/refresh.html
python3 -I tools/trailmap/reports/rcr_grooming.py fernie work/fernie/report/refresh.html \
  --out tools/trailmap/resorts/fernie/report.json --date 2026-12-30
```

Kicking Horse: 128 rows under four areas; Super Bowl's runs are not in it. Fernie: 84 rows under its bowls, the runs it
grooms and some it doesn't. Rows carry a fourth value, the run's number.

## Kimberley

Its page lists only the runs groomed that day; the PDF it links (plain curl) has every run by mountain face, with its number
on the map and its rating's symbol. The names are text, the symbols part of a picture: `rcr_grooming_pdf.py` reads both.

```bash
curl -sSL -A Mozilla/5.0 'https://skikimberley.com/pdf-view/?template=groomreport' -o work/kimberley/rep/groomreport.pdf
python3 -I tools/trailmap/reports/rcr_grooming_pdf.py work/kimberley/rep/groomreport.pdf --name Kimberley \
  --url 'https://skikimberley.com/pdf-view/?template=groomreport' --date 2026-12-30 \
  --area 'Northstar Mountain=0,140,230,720' --area 'Tamarack Ridge=230,140,400,430' \
  --area 'Vimy Ridge=230,520,400,720' --area 'Black Forest=400,140,595,540' \
  --out tools/trailmap/resorts/kimberley/report.json
```

2026-12-30: 77 rows, 70 numbers. The glades (32a to 59a) and Downshot (30a) are not in it.

## Nakiska

Neither page has every run: the grooming report's PDF lists the runs groomed that day, and the open runs report (plain curl; its tables
on the page itself) the runs open that day, with their numbers and ratings.

```bash
curl -sSL -A Mozilla/5.0 https://skinakiska.com/conditions/open-runs-report/ -o work/nakiska/rep/open.html
python3 -I tools/trailmap/reports/rcr_grooming.py nakiska work/nakiska/rep/open.html \
  --out tools/trailmap/resorts/nakiska/report.json --date 2026-12-31
```

2026-12-31: 31 runs, none of them in Monster Glades. Read again later in the season for the rest.

## Big White

`https://www.bigwhite.com/mountain-conditions/grooming-report` (plain curl) lists every run under its lift, groomed or
not, each row with its rating's icon.

```bash
curl -sSL -A Mozilla/5.0 https://www.bigwhite.com/mountain-conditions/grooming-report -o work/big-white/report/page.html
python3 -I tools/trailmap/reports/bigwhite_grooming.py work/big-white/report/page.html \
  --out tools/trailmap/resorts/big-white/report.json --date 2026-12-30
```

118 rows under twelve lifts. Runs in upper and lower parts are listed once per part.

## SilverStar

The lift and trail status page fills its tables by script, a panel per sector and one for the terrain parks, a row per
trail with its rating's icon (`black-` is the double diamond, `double-black` in `report.json`): saved from headless Chromium, read by the resort's own
script, which shows what a later page changes.

```bash
node tools/trailmap/reports/fetch_page.cjs \
  https://www.skisilverstar.com/the-mountain/weather-conditions/lift-trail-status/ work/silverstar/status_net
python3 -I tools/trailmap/resorts/silverstar/status_report.py work/silverstar/status_net/page.html --date 2026-12-30
```

## Taos Ski Valley

The lifts page carries the season's trails in its script data (`"winter": {"total", "data"}`, after the lifts' own list of
the same form): name, difficulty ("expert" is the black diamond, "extreme-terrain" two of them) and, for most, a shape in
longitude and latitude, which the resort's own script can draw as a plan.

```bash
curl -sSfL -A 'Mozilla/5.0' -o work/taos/lifts.html https://www.skitaos.com/lifts
python3 -I tools/trailmap/resorts/taos/report.py work/taos/lifts.html --date 2026-12-30 [--plan work/taos/plan.png]
```

## Panorama

The daily snow report's "Trails" table: a heading row per part of the mountain, a row per run, groomed or not, with its
rating's icons (two diamonds are a double). In the page's own HTML, read by the resort's own script, which shows what a
later page changes.

```bash
curl -sSL -A Mozilla/5.0 https://www.panoramaresort.com/panorama-today/daily-snow-report/ -o work/panorama/report.html
python3 -I tools/trailmap/resorts/panorama/status_report.py work/panorama/report.html --date 2026-12-30
```

## Ski Santa Fe

The report page (`https://www.skisantafe.com/conditions/lift-trail-report`) loads its list as plain JSON from the site's
own `/api/trails` (plain curl; `limit=200` for all of them on one page): name, rating, Upper or Lower Mountain, open or
closed. `resorts/ski-santa-fe/trail_report.py` reads it into `report.json` (2026-12-31: 89 rows, every one on the map).

```bash
curl -sSL -A Mozilla/5.0 'https://www.skisantafe.com/api/trails?limit=200' -o work/ski-santa-fe/trails.json
python3 -I tools/trailmap/resorts/ski-santa-fe/trail_report.py work/ski-santa-fe/trails.json \
  --source "..." --out tools/trailmap/resorts/ski-santa-fe/report.json
```

## Marmot Basin

`https://www.skimarmot.com/mountain/trail-map-lift-status/` (plain curl) lists the runs in four parts of the mountain, each
with its rating as an icon and open or closed. `resorts/marmot-basin/status_report.py` reads it into `report.json`
(2026-12-31: 94 rows, the map's 91 numbered runs and the three terrain parks).

```bash
curl -sSL -A Mozilla/5.0 https://www.skimarmot.com/mountain/trail-map-lift-status/ -o work/marmot-basin/lifts.html
python3 -I tools/trailmap/resorts/marmot-basin/status_report.py work/marmot-basin/lifts.html \
  --source "..." --out tools/trailmap/resorts/marmot-basin/report.json
```

## Castle Mountain

`https://www.skicastle.ca/snowreport/` (plain curl) has a table for each zone (a chairlift, or The Chutes): every trail with
its difficulty icon, open or closed, and groomed or not. `resorts/castle-mountain/snow_report.py` reads it into `report.json`
(2026-12-31: 119 trails, two of them terrain parks with no rating; the page's own total says 120).

```bash
curl -sSL -A Mozilla/5.0 https://www.skicastle.ca/snowreport/ -o work/castle-mountain/snowreport.html
python3 -I tools/trailmap/resorts/castle-mountain/snow_report.py work/castle-mountain/snowreport.html \
  --source "..." --out tools/trailmap/resorts/castle-mountain/report.json
```

## Loveland

`https://skiloveland.com/trail-lift-report/` (plain curl) has a table for each lift: every run with its difficulty icon,
grooming and side (Basin or Valley). `resorts/loveland/lift_report.py` reads it into `report.json` (2026-12-31: 94 runs,
two of them rated only as terrain parks).

```bash
curl -sSL -A Mozilla/5.0 https://skiloveland.com/trail-lift-report/ -o work/loveland/report.html
python3 -I tools/trailmap/resorts/loveland/lift_report.py work/loveland/report.html \
  --source "..." --out tools/trailmap/resorts/loveland/report.json
```

## Lutsen Mountains

`https://www.lutsen.com/mountain-info/mountain-report` (plain curl) lists every run under its mountain, "Primary Runs" and
"Sidecountry Runs", each with its difficulty icon's title. `resorts/lutsen/mountain_report.py` reads it into `report.json`
(2026-12-30: 87 rows, 29 of them sidecountry).

```bash
curl -sSL -A Mozilla/5.0 https://www.lutsen.com/mountain-info/mountain-report -o work/lutsen/mountain-report.html
python3 -I tools/trailmap/resorts/lutsen/mountain_report.py work/lutsen/mountain-report.html \
  --source "..." --out tools/trailmap/resorts/lutsen/report.json
```

## Revelstoke

`https://www.revelstokemountainresort.com/mountain/conditions/lifts-grooming/` (plain curl) has a table of runs per lift
or stretch, each row with its rating's class. In season; only the runs it grooms.

```bash
curl -sSL -A Mozilla/5.0 https://www.revelstokemountainresort.com/mountain/conditions/lifts-grooming/ \
  -o work/revelstoke/report/page.html
python3 -I tools/trailmap/reports/revelstoke_grooming.py work/revelstoke/report/page.html \
  --out tools/trailmap/resorts/revelstoke/report.json --date 2026-12-30
```

44 rows in five sections. A run in parts (The Last Spike) is listed once under each stretch it runs down.

## Bogus Basin

`https://bogusbasin.org/your-mountain/trails-grooming/` (plain curl) carries its list as JSON, HTML-escaped, in the `data-data` attribute of the
`x-filterable-lift-trail-status` element: every lift with its trails, each with `trailLevel` (GREEN_CIRCLE, BLUE_SQUARE, BLACK_DIAMOND,
DOUBLE_BLACK_DIAMOND) and `doNotCountInTotals` (the terrain parks and uphill routes). A trail is listed under every lift that serves it. 2026-12-31: 93 counted trails.

```bash
curl -sSL -A Mozilla/5.0 https://bogusbasin.org/your-mountain/trails-grooming/ -o work/bogus-basin/trails.html
python3 -I tools/trailmap/resorts/bogus-basin/trail_report.py work/bogus-basin/trails.html \
  --source "..." --out tools/trailmap/resorts/bogus-basin/report.json
```

## Wolf Creek

`https://wolfcreekski.com/grooming-report-2/` (plain curl) lists the runs the resort grooms, no bowls, glades or chutes: a table per base area with
its runs under Greens, Blues and Blacks, in `snow-report-left-text` elements. 2026-12-31: 48 runs.

```bash
curl -sSL -A Mozilla/5.0 https://wolfcreekski.com/grooming-report-2/ -o work/wolf-creek/groom.html
python3 -I tools/trailmap/resorts/wolf-creek/trail_report.py work/wolf-creek/groom.html \
  --source "..." --out tools/trailmap/resorts/wolf-creek/report.json
```

## Granite Peak

`https://www.skigranitepeak.com/mountain-info/mountain-report` (plain curl) lists the trails under each lift (`node--type-trail` elements), a trail
under every lift that serves it; the terrain parks have no difficulty. 2026-12-31: 71 rows, 68 names. The resort's interactive map,
`https://mountain.live/interactive-map/granite-peak/us`, has the same list with each trail's line (`tools/trailmap/mountain_live.py`).

```bash
curl -sSL -A Mozilla/5.0 https://www.skigranitepeak.com/mountain-info/mountain-report -o work/granite-peak/report.html
python3 -I tools/trailmap/resorts/granite-peak/trail_report.py work/granite-peak/report.html \
  --source "..." --out tools/trailmap/resorts/granite-peak/report.json
```

## Bridger Bowl

`https://bridgerbowl.com/weather/grooming-report` draws its grooming map in the browser: an SVG with a path, a symbol and a name for each of 70 runs, and
the ridge's names without either. 2026-12-31. The list under it has only the runs it grooms, without ratings.

```bash
PLAYWRIGHT_PATH=$(npm root -g)/playwright node tools/trailmap/resorts/bridger-bowl/grooming_map.cjs work/bridger-bowl/grooming.svg
python3 tools/trailmap/resorts/bridger-bowl/grooming_map.py work/bridger-bowl/grooming.svg \
  --source "..." --out tools/trailmap/resorts/bridger-bowl/report.json          # and the lines, for mountain_live.py
```

## Red Lodge Mountain

`https://www.redlodgemountain.com/mountain/snow-report/` (plain curl; its robots.txt asks for ten seconds between requests): every run under its chair, with an
icon for its level. 2026-12-31: 71 runs.

```bash
curl -sSL -A Mozilla/5.0 https://www.redlodgemountain.com/mountain/snow-report/ -o work/red-lodge/report.html
python3 -I tools/trailmap/resorts/red-lodge/trail_report.py work/red-lodge/report.html --source "..." --out tools/trailmap/resorts/red-lodge/report.json
```

## Bolton Valley

`https://snow.boltonvalley.com/alpine-map/` (plain curl; its robots.txt asks for ten seconds between requests) is the interactive map: a line, a name and a rating per
run. `https://snow.boltonvalley.com/snow-report/` is the same list. 2026-12-31: 71 runs.

```bash
curl -sSL -A Mozilla/5.0 https://snow.boltonvalley.com/alpine-map/ -o work/bolton-valley/live_map.html
python3 tools/trailmap/resorts/bolton-valley/interactive_map.py work/bolton-valley/live_map.html \
  --source "..." --out tools/trailmap/resorts/bolton-valley/report.json          # and the lines, for mountain_live.py
```

## Cannon Mountain

`https://www.cannonmt.com/trails-lifts` (plain curl) lists every trail under its part of the mountain, with its symbol. 2026-12-31: 102 trails.

```bash
curl -sSL -A Mozilla/5.0 https://www.cannonmt.com/trails-lifts -o work/cannon/trails-lifts.html
python3 -I tools/trailmap/resorts/cannon/trail_report.py work/cannon/trails-lifts.html \
  --source "..." --out tools/trailmap/resorts/cannon/report.json
```

## Mont-Sainte-Anne

The snow conditions page is filled in by `https://mont-sainte-anne.com/refresh/refresh.php?lang=en` (plain curl): every run under its side, with an icon for its
rating and a tree for a glade. 2026-12-31: 71 runs.

```bash
curl -sSL -A Mozilla/5.0 'https://mont-sainte-anne.com/refresh/refresh.php?lang=en' -o work/mont-sainte-anne/refresh.html
python3 -I tools/trailmap/resorts/mont-sainte-anne/status_report.py work/mont-sainte-anne/refresh.html \
  --date 2026-12-31 --out tools/trailmap/resorts/mont-sainte-anne/report.json
```

## Red River

`https://www.redriverskiarea.com/winter/winter-mountain/snow-report/` (plain curl) lists every run under its rating, and holds the interactive map's SVG with a path per run. 2026-12-31: 67 runs.

```bash
curl -sSL -A Mozilla/5.0 https://www.redriverskiarea.com/winter/winter-mountain/snow-report/ -o work/red-river/snow.html
python3 -I tools/trailmap/resorts/red-river/status_report.py work/red-river/snow.html \
  --date 2026-12-31 --out tools/trailmap/resorts/red-river/report.json      # --check: its paths against the built lines
```
