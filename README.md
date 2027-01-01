# My Ski Runs

A web app for keeping track of the trails you ski, on each resort's own trail map: every trail is a clickable
overlay on the map, with its name and rating, so you tap the run you just skied and it's logged on your trip. It
works offline on the mountain, installs to a phone's home screen, and can sync your trips between devices with an
optional account. Live at **[www.myskiruns.app](https://www.myskiruns.app)**.

One hundred and thirty-five resorts so far, 14,389 trails: Killington, Stowe, Okemo, Sugarbush, Jay Peak, Smugglers' Notch, Bolton Valley, Pico Mountain, Mad River Glen, Magic Mountain, Mount Snow,
Stratton, Whiteface, Gore Mountain, Hunter Mountain, Windham Mountain, Belleayre, Holiday Valley, Greek Peak, Wildcat Mountain, Attitash, Cranmore, Loon Mountain, Bretton Woods, Cannon Mountain, Waterville Valley, Mount Sunapee, Ragged Mountain, Gunstock, Sunday River,
Sugarloaf, Saddleback, Snowshoe, Mount Bohemia, Boyne Mountain, The Highlands, Nub's Nob, Snowriver, Granite Peak, Lutsen, Welch Village, Vail, Beaver Creek, Breckenridge, Keystone, Arapahoe Basin, Loveland, Copper Mountain, Winter Park, Steamboat,
Snowmass, Aspen Mountain, Aspen Highlands, Buttermilk, Telluride, Crested Butte, Purgatory, Sunlight, Powderhorn, Eldora, Monarch Mountain, Ski Cooper, Wolf Creek, Taos, Ski Santa Fe, Angel Fire, Red River, Ski Apache, Sunrise Park, Park City, Deer Valley, Snowbasin, Alta, Snowbird,
Brighton, Solitude, Powder Mountain, Big Sky, Whitefish Mountain, Great Divide, Bridger Bowl, Red Lodge Mountain, Discovery Ski Area, Jackson Hole, Grand Targhee, Schweitzer,
Sun Valley, Bogus Basin, Pebble Creek, Silver Mountain, Lookout Pass, Palisades Tahoe, Homewood, Sugar Bowl, Donner Ski Ranch, Northstar, Heavenly, Mt. Rose, Kirkwood, Bear Valley, Dodge Ridge, Mammoth Mountain, Big Bear, Mountain High, Mt. Bachelor, Mt.
Hood Meadows, Mt. Hood Skibowl, Crystal Mountain, Stevens Pass, The Summit at Snoqualmie, 49 Degrees North, Mt. Spokane, Alyeska, Whistler Blackcomb, Sun Peaks, Revelstoke, Big White, SilverStar, Red Mountain, Whitewater,
Panorama, Kicking Horse, Fernie, Kimberley, Apex Mountain, Cypress Mountain, Banff Sunshine, Lake Louise, Castle Mountain, Marmot Basin, Nakiska, Mont-Tremblant, Mont-Sainte-Anne, Bromont and Mont Orford.

Most of the work in this repository is the **trail-map pipeline**: getting every trail's overlay onto its own
drawn line, with the right name, on maps that were never made to be machine-read. How it is done, resort by
resort, is in **[docs/trail-map-playbook.md](docs/trail-map-playbook.md)**: start there to add a resort or to
update one for a new season (its Part 1 has the first hour's triage and a recipe for each type of map).

**Contents:** [Quick start](#quick-start) · [Using the app](#using-the-app) · [Resorts](#resorts) ·
[How a map gets its overlays](#how-a-map-gets-its-overlays) · [Repository layout](#repository-layout) ·
[Scripts and checks](#scripts-and-checks) · [How the app works](#how-the-app-works) · [Accounts](#accounts) ·
[Trail conditions](#trail-conditions) · [Deploying](#deploying) · [Marketing](#marketing) · [History](#history) ·
[What's left](#whats-left)

## Quick start

```bash
npm install
npm run dev                    # http://localhost:5173 (serves /api/conditions from memory)
npm run build                  # typecheck + production build into dist/
npm test                       # the trip merge and sync rules, the resort search (tests/)
npx tsc -b && npx eslint .     # before every commit
```

The pipeline tools are Python 3 (`pip install "pymupdf<2" pillow numpy opencv-python-headless scikit-image scipy
fonttools`) and Node; the browser checks use Playwright (in the Claude Code sandbox:
`PLAYWRIGHT_PATH=$(npm root -g)/playwright`). `CLAUDE.md` has the rules every change follows.

## Using the app

- **Resorts.** Pick a resort with the button in the header: a search over the names, states and other places (it
  finds Heavenly by "nevada" or "lake tahoe"), grouped by state before you type. `?resort=<id>` in the URL opens
  one; the app remembers the last one on the device.
- **Trails at every resort.** The same search box finds trails by name across all the resorts ("outer limits":
  Heavenly, Killington, Mt. Hood Meadows, Palisades Tahoe, Stevens Pass, Whistler Blackcomb), each with its rating,
  resort and state; picking one opens its resort zoomed to the trail, its sheet open (`?resort=<id>&trail=<id>`
  links there too). The index (`trail-index.json`, about 80 KB compressed) is built with the app and fetched the
  first time a search is typed (`src/trailSearch.ts`). Some maps come in several panels (Vail's Front Side, Back
  Bowls and Blue Sky Basin; Big Sky's main map and two insets), with a switcher on the map (`?panel=<id>`);
  picking a trail in the list opens the panel it is drawn on.
- **Trips.** What you ski is logged per trip ("Presidents Day weekend"). Start or pick a trip in the header and
  mark a trail skied from the map or with its check box in the list; with no trip yet, the first mark starts one
  for today. The stats show this trip and all trips; trails skied on an earlier trip are drawn dashed.
- **On the map:** drag to pan, pinch or scroll to zoom (the corners button shows the whole map). A tap opens a sheet
  on the nearest trail, with a big "Skied it" button, and under it a short row for every other trail within a
  finger's width, so junctions are never guessed; a toast offers Undo. Searching the list and tapping a name zooms the map to that trail.
- **Trail conditions (👍 / 👎).** In a trail's sheet, rate today's conditions and pick up to three tags (groomed,
  powder, moguls, icy, ...); votes are shared with everyone for 24 hours, and the list opens with "Good conditions
  today". No account is involved: each device sends a random id, one vote per trail.
- **Something wrong?** Each trail in the sheet has a "Something wrong with ...?" link: wrong name, wrong line on
  the map, wrong difficulty or something else, with an optional note; the sheet also has "A trail here is missing
  from the map?". The report goes to `/api/report` for review (below).
- **Trip summary:** trails skied, new trails, days, the difficulty mix, progress by area and a day-by-day log;
  "Share as text" uses the phone's share sheet.
- **Share your day.** From the trip summary: a picture of the day, as a story (1080 x 1920) or a square post
  (1080 x 1080): the resort's map cropped to the runs skied, drawn in their colours, with the numbers, the
  difficulty mix and (on a story) the runs' names. "Share image" sends it through the share sheet (or saves it
  where there is none). "Share link" / "Copy link" give a link that opens the day for anyone as a read-only map,
  zoomed to the runs, with the list and the numbers, and "Track your own runs" into the app. The trip travels in
  the link itself (`?resort=<id>&recap=...`), so there is no server, no account and nothing stored; opening one
  never touches the visitor's own trips.
- **Offline and on the home screen.** A service worker caches the app with every resort's trail data, and each
  map once it has been shown, so the app opens without signal; "Add to Home Screen" installs it.
- **Your data stays on the device** (`localStorage`), with Export / Import backup in the ⋯ menu. **With an account**
  (optional: email and a one-time code, no password) your trips are backed up and kept in step on every device;
  changes made offline or on two devices merge rather than overwrite.

## Resorts

| resort | region | trails (lines + markers) | map | source and route | rebuild |
|---|---|---|---|---|---|
| Killington | Vermont | 139 (118 + 21) | 1 | PDF strokes, outlined names; a person's review of the 2025-26 map, carried over | `tools/trailmap/resorts/killington/regen.sh` ([history](docs/killington.md)) |
| Stowe | Vermont | 126 (114 + 12) | 1 | PDF strokes, outlined names; readers, a person's review | [`regen.sh`](tools/trailmap/resorts/stowe/regen.sh) |
| Okemo | Vermont | 128 (124 + 4) | 1 | PDF strokes, outlined names; readers, trace pass, a person's review of 23 | `tools/trailmap/resorts/okemo/regen.sh` |
| Sugarbush | Vermont | 138 (111 + 27) | 1 | PDF strokes, outlined labels; readers | `tools/trailmap/resorts/sugarbush/regen.sh` |
| Jay Peak | Vermont | 88 (65 + 23) | 1 | a painting with no lines, names as text; trace pass | `tools/trailmap/resorts/jay-peak/regen.sh` |
| Smugglers' Notch | Vermont | 82 (68 + 14) | 1 | PDF strokes, outlined names on label boxes | `tools/trailmap/resorts/smugglers-notch/regen.sh` |
| Bolton Valley | Vermont | 80 | 1 | a vector PDF: strokes down the easier runs, a white shape of its own for every slope; the middle of the slope where no line is drawn | `tools/trailmap/resorts/bolton-valley/regen.sh` |
| Pico Mountain | Vermont | 60 | 1 | a PDF of one flat picture: its lines read on crops and routed along their ink, points read down the middle of the eight gladed woods; whose a line is, by the resort's interactive map | `tools/trailmap/resorts/pico/regen.sh` |
| Mad River Glen | Vermont | 65 | 1 | one flat picture 14,758 px wide: its lines found by their ink on a copy a third the size, its dashes strung together, joined through the names read on numbered tiles | `tools/trailmap/resorts/mad-river-glen/regen.sh` |
| Magic Mountain | Vermont | 52 | 1 | one flat picture 3,000 px wide: its lines and the name tags laid on them found by their ink (Whitewater's way), read on numbered tiles | `tools/trailmap/resorts/magic-mountain/regen.sh` |
| Mount Snow | Vermont | 85 (78 + 7) | 1 | this season's map an image only; the 2023-24 export's strokes and the 2024-25 uphill map's names as text registered on it, each run rated by its name's colour | `tools/trailmap/resorts/mount-snow/regen.sh` |
| Stratton | Vermont | 116 (97 + 19) | 1 | the 2026-27 PDF's page rendered (its lines and names outlined); the 2020-21 export's strokes, text and symbols registered on it, the changes since read on crops | `tools/trailmap/resorts/stratton/regen.sh` |
| Whiteface | New York | 98 (95 + 3) | 1 | PDF strokes and text (skimap.org) | `tools/trailmap/resorts/whiteface/regen.sh` |
| Gore Mountain | New York | 108 | 1 | this season's PDF flattened; the 2022-23 export's strokes, outlined names and symbols registered on it, the runs drawn as slopes with no line traced down their middle on the export's bare painting | `tools/trailmap/resorts/gore/regen.sh` |
| Hunter Mountain | New York | 70 (66 + 4) | 1 | PDF strokes and text over a vector painting | `tools/trailmap/resorts/hunter/regen.sh` |
| Windham Mountain | New York | 58 | 1 | a vector PDF whose strokes stop at each run's name, the names outlined: a point on each part, read on numbered tiles, joined through the letters; the few runs it draws no line for down their painted slope | `tools/trailmap/resorts/windham/regen.sh` |
| Belleayre | New York | 62 | 1 | one flat picture in this season's PDF, shown from the edition before's copy, twice as large, with this season's changes laid on; its lines found by their ink, a shade apart from the names', and joined through them | `tools/trailmap/resorts/belleayre/regen.sh` |
| Holiday Valley | New York | 75 | 1 | one flat picture: the drawn lines read on crops and routed, points read down the middle of every slope it only names (Snoqualmie's way); shown from skimap.org's larger copy | `tools/trailmap/resorts/holiday-valley/regen.sh` |
| Greek Peak | New York | 56 | 1 | one flat picture with no lines for the runs: points read down each slope on crops (The Highlands' way), a curve kept through every turn of the winding glades; whose a slope is, by OpenStreetMap's runs laid over the map | `tools/trailmap/resorts/greek-peak/regen.sh` |
| Wildcat Mountain | New Hampshire | 48 (47 + 1) | 1 | an older export's strokes and text on this season's image | `tools/trailmap/resorts/wildcat/regen.sh` |
| Attitash | New Hampshire | 76 | 1 | an older web export's strokes on this season's image, joined through the names read on crops | `tools/trailmap/resorts/attitash/regen.sh` |
| Cranmore | New Hampshire | 68 | 1 | one flat picture: its lines found by their ink on a doubled copy (Monarch's way), joined through the names read on crops | `tools/trailmap/resorts/cranmore/regen.sh` |
| Loon Mountain | New Hampshire | 75 (73 + 2) | 1 | an image that draws no lines; its interactive map's SVG as the vector layer, its lines kept as they are | `tools/trailmap/resorts/loon/regen.sh` |
| Bretton Woods | New Hampshire | 104 (101 + 3) | 2 | a PDF that is one flattened image, and its Rosebrook Glades inset; every name read on crops, every line routed along the painted one | `tools/trailmap/resorts/bretton-woods/regen.sh` |
| Cannon Mountain | New Hampshire | 102 | 1 | one JPEG, lines and names painted in: each line found by its ink, named on crops, carried through its name | `tools/trailmap/resorts/cannon/regen.sh` |
| Mount Sunapee | New Hampshire | 66 | 1 | this season's picture, painted slopes with no line drawn: points read down the middle of each slope, on it and on the 2019-20 map laid over it | `tools/trailmap/resorts/mount-sunapee/regen.sh` |
| Waterville Valley | New Hampshire | 65 | 1 | a sharper 2024 copy of this season's picture with the season's changes laid on it, no line drawn: points read down the middle of each slope, on it and on the 2016 map laid over it | `tools/trailmap/resorts/waterville-valley/regen.sh` |
| Ragged Mountain | New Hampshire | 56 | 1 | a PDF of one flat picture: its lines read on crops and routed along their ink (Pico's way); whose a shared stretch is, by an older map and OpenStreetMap | `tools/trailmap/resorts/ragged/regen.sh` |
| Gunstock | New Hampshire | 57 | 1 | one flat print: its lines read on crops and routed along their ink (Pico's way); the runs it doesn't draw or name, and a slope cut since, from the resort's web map, the same painting | `tools/trailmap/resorts/gunstock/regen.sh` |
| Sunday River | Maine | 137 (116 + 21) | 1 | PDF strokes, outlined names, insets | `tools/trailmap/resorts/sunday-river/regen.sh` |
| Sugarloaf | Maine | 175 (127 + 48) | 1 | this season's flattened PDF; last season's strokes, outlined names, numbered key circles, a raster inset | `tools/trailmap/resorts/sugarloaf/regen.sh` |
| Saddleback | Maine | 74 | 1 | a PDF of runs painted as slopes with no line, its painting swapped for last season's sharper one: the middle of each slope, read on crops | `tools/trailmap/resorts/saddleback/regen.sh` |
| Snowshoe | West Virginia | 64 (54 + 10) | 1 | an image only; its interactive map's SVG as the vector layer (Steamboat's way), the Western Territory inset registered apart | `tools/trailmap/resorts/snowshoe/regen.sh` |
| Mount Bohemia | Michigan | 178 (111 + 34 + 6 + 27) | 4 | four JPEGs whose runs are painted slopes with no line drawn: every name read on crops, and points read down the middle of each slope | `tools/trailmap/resorts/mount-bohemia/regen.sh` |
| Boyne Mountain | Michigan | 65 | 1 | a PDF of one flat picture; its interactive map's SVG draws the same map: each run's line from there, moved onto the picture's own ink; the glades along their names, the terrain parks down their hatched strips | `tools/trailmap/resorts/boyne-mountain/regen.sh` |
| The Highlands | Michigan | 56 | 1 | the PDF's painting, with no lines for the runs: points read down each slope on crops (Saddleback's way), on an older PDF's sharper copy; whose a slope is, by OpenStreetMap's runs laid over the map | `tools/trailmap/resorts/the-highlands/regen.sh` |
| Nub's Nob | Michigan | 49 (23 + 38) | 2 | two pictures of painted slopes with no line drawn: points read down the middle of each slope (Discovery's way); the front shown from an older sheet's sharper copy with this season's changes laid on it | `tools/trailmap/resorts/nubs-nob/regen.sh` |
| Snowriver | Michigan | 72 (45 + 27) | 2 | the PDF's own strokes, one page with both mountains on it, a panel each; broken for their names and carried through them; checked against the resort's interactive map | `tools/trailmap/resorts/snowriver/regen.sh` |
| Granite Peak | Wisconsin | 67 | 1 | the PDF's own strokes, broken for their names and carried through them; checked against the resort's interactive map | `tools/trailmap/resorts/granite-peak/regen.sh` |
| Lutsen Mountains | Minnesota | 85 (32 + 53) | 2 | two vector PDFs, a painting each: strokes in the runs' colours and names as outlined letters, the runs around the base on both | `tools/trailmap/resorts/lutsen/regen.sh` |
| Welch Village | Minnesota | 52 (40 + 12) | 2 | the front side's picture from the trail map page and the Back Bowl's from the PDF, both flat: lines found by their ink on copies at two scales (Monarch's way), joined through the names read on numbered tiles | `tools/trailmap/resorts/welch-village/regen.sh` |
| Vail | Colorado | 194 (173 + 21) | 3 | three raster paintings (no PDF); raster line detection | `tools/trailmap/resorts/vail/regen.sh` |
| Beaver Creek | Colorado | 168 (148 + 20) | 1 | PDF strokes, outlined names, each run's symbol on its line | `tools/trailmap/resorts/beaver-creek/regen.sh` |
| Breckenridge | Colorado | 196 (157 + 39) | 1 | PDF strokes, and an older PDF's text | `tools/trailmap/resorts/breckenridge/regen.sh` |
| Keystone | Colorado | 148 (124 + 24) | 1 | PDF strokes, outlined names, CDN painting | `tools/trailmap/resorts/keystone/regen.sh` |
| Arapahoe Basin | Colorado | 148 (122 + 26) | 2 | one PDF of two paintings (the Frontside, Zuma Bowl): strokes and outlined names; the runs with no line along their printed names | `tools/trailmap/resorts/arapahoe-basin/regen.sh` |
| Loveland | Colorado | 93 | 1 | the map image, a small JPEG; the 2015-16 vector PDF of the same artwork registered on it: strokes and live text, the painting sharper under this season's changes | `tools/trailmap/resorts/loveland/regen.sh` |
| Copper Mountain | Colorado | 127 (104 + 23) | 1 | PDF lines and names both as filled outlines | `tools/trailmap/resorts/copper-mountain/regen.sh` |
| Winter Park | Colorado | 173 (114 + 59) | 1 | PDF strokes, text with no Unicode map | `tools/trailmap/resorts/winter-park/regen.sh` |
| Steamboat | Colorado | 189 (144 + 45) | 1 | the map as an image; its interactive map's SVG as the vector layer, routed onto the print's lines | `tools/trailmap/resorts/steamboat/regen.sh` |
| Snowmass | Colorado | 125 (115 + 10) | 2 | PDF strokes and filled casings, names as text on pills in the run's colour | `tools/trailmap/resorts/snowmass/regen.sh` |
| Aspen Mountain | Colorado | 129 (121 + 8) | 3 | Snowmass's kind: PDF strokes and casings, names on pills in the run's colour; no trail report | `tools/trailmap/resorts/aspen-mountain/regen.sh` |
| Aspen Highlands | Colorado | 102 (80 + 18 + 4) | 3 | Aspen Mountain's kind: PDF strokes and yellow outlines, names on pills in the run's colour; the dotted way down the only line of a few runs | `tools/trailmap/resorts/aspen-highlands/regen.sh` |
| Buttermilk | Colorado | 44 (43 + 1) | 1 | PDF strokes, names as text on pills in the run's colour (Snowmass's kind) | `tools/trailmap/resorts/buttermilk/regen.sh` |
| Telluride | Colorado | 138 (120 + 18) | 3 | PDF strokes and outlined names over a 100 dpi painting; the hike-to terrain on two inset images, read on crops | `tools/trailmap/resorts/telluride/regen.sh` |
| Crested Butte | Colorado | 161 (91 + 70) | 2 | PDF lines as filled outlines, outlined names, over an older export's sharper copy of the painting; the Extremes and the Teocalli Bowls inset as markers | `tools/trailmap/resorts/crested-butte/regen.sh` |
| Purgatory | Colorado | 120 (112 + 8) | 2 | two PDFs, the main map and its new Colorado Couloir lift's: their lines' filled outlines and strokes, every name read on crops, the lines joined through the printed names | `tools/trailmap/resorts/purgatory/regen.sh` |
| Sunlight | Colorado | 75 | 1 | the resort's own JPEG, one flat picture (Cannon's kind): lines found by their ink, joined through the names read on numbered tiles | `tools/trailmap/resorts/sunlight/regen.sh` |
| Powderhorn | Colorado | 53 | 1 | the 2022-23 vector PDF: strokes in the ratings' colours, broken at every name, joined through the names read on numbered tiles; the 2021-22 PDF's sharper copy of the same painting under them | `tools/trailmap/resorts/powderhorn/regen.sh` |
| Eldora | Colorado | 58 | 1 | a vector PDF whose lines are filled outlines that stop at each run's name (Wolf Creek's and Alyeska's tools), live text; joined through the names as read on numbered tiles; one run the map draws without its name, from the resort's own list | `tools/trailmap/resorts/eldora/regen.sh` |
| Monarch Mountain | Colorado | 79 | 3 | the 2025-26 maps, three PDFs of one flat picture each (Cannon's kind): lines found by their ink on a doubled copy, the easiest way down strung together from its green arrows, joined through the names read on numbered tiles | `tools/trailmap/resorts/monarch/regen.sh` |
| Ski Cooper | Colorado | 63 | 2 | two web JPEGs, every line read on crops and routed along the drawn one on a threefold copy (Taos's way); five runs with no line along their names | `tools/trailmap/resorts/ski-cooper/regen.sh` |
| Wolf Creek | Colorado | 152 | 1 | the PDF's own strokes, drawn whole under the names; every name read on crops; 86 of them bowls, chutes and glades with no line | `tools/trailmap/resorts/wolf-creek/regen.sh` |
| Taos Ski Valley | New Mexico | 111 (101 + 10) | 2 | one small image of two paintings, the whole mountain and its ridges larger: every name read on crops against the resort's trail list, each line routed along the painted one on a threefold copy | `tools/trailmap/resorts/taos/regen.sh` |
| Ski Santa Fe | New Mexico | 89 | 1 | the map PDF, one flattened image; the 2019-20 vector PDF of the same artwork registered on it: every name read on crops, its lines joined through the printed names | `tools/trailmap/resorts/ski-santa-fe/regen.sh` |
| Angel Fire | New Mexico | 96 | 1 | the 2026-27 map, an image; the November 2024 vector PDF of the same artwork registered on it: its strokes, its names as text on bars in the run's colour; the 18 lines redrawn or hidden since routed along the image's own | `tools/trailmap/resorts/angel-fire/regen.sh` |
| Red River | New Mexico | 67 | 3 | three vector PDFs of one drawing, the front side, the backside and the base larger: every run a stroke in its rating's colour, named by the name read on it | `tools/trailmap/resorts/red-river/regen.sh` |
| Ski Apache | New Mexico | 60 | 1 | one flat picture, taken out of its PDF: its lines read on crops and routed along their ink (Pico's way) | `tools/trailmap/resorts/ski-apache/regen.sh` |
| Park City Mountain | Utah | 345 (252 + 93) | 1 | PDF strokes, outlined names, a redrawn inset | `tools/trailmap/resorts/park-city/regen.sh` |
| Deer Valley | Utah | 213 (187 + 26) | 1 | the 2026-27 web map's strokes and outlined names on the print of it; checked against the interactive map | `tools/trailmap/resorts/deer-valley/regen.sh` |
| Snowbasin | Utah | 125 (119 + 6) | 1 | PDF strokes (a few as filled outlines) and text over a painting | `tools/trailmap/resorts/snowbasin/regen.sh` |
| Alta | Utah | 116 (81 + 35) | 1 | PDF strokes, outlined names, rounded symbols; the faces and chutes printed with no line are markers | `tools/trailmap/resorts/alta/regen.sh` |
| Snowbird | Utah | 181 (156 + 25) | 1 | one image (its PDF the same image): the map read on crops, each line routed along the painted one | `tools/trailmap/resorts/snowbird/regen.sh` |
| Brighton | Utah | 91 (81 + 10) | 1 | PDF strokes, outlined names in a font of its own; long strokes each carrying a run and the next, cut where the next starts | `tools/trailmap/resorts/brighton/regen.sh` |
| Solitude | Utah | 87 (61 + 26) | 1 | its PDF one flattened image; its interactive map's SVG as the vector layer (Steamboat's way), the runs rated by their colour | `tools/trailmap/resorts/solitude/regen.sh` |
| Powder Mountain | Utah | 151 (149 + 2) | 2 | a PDF of two flattened images, the upper map and the lower; every name read on crops, every line, most of them dashed, routed along the painted one | `tools/trailmap/resorts/powder-mountain/regen.sh` |
| Big Sky | Montana | 322 (286 + 36) | 3 | three PDFs of strokes and text | `tools/trailmap/resorts/big-sky/regen.sh` |
| Whitefish Mountain | Montana | 116 (80 + 36) | 3 | a PDF per side (skimap.org): strokes, and names as text, some as outlines read on crops | `tools/trailmap/resorts/whitefish/regen.sh` |
| Great Divide | Montana | 127 (93 + 34) | 1 | one flattened JPEG in exact colours: every name read on crops, each drawn line routed; a run with a name and no line is the stretch along it | `tools/trailmap/resorts/great-divide/regen.sh` |
| Bridger Bowl | Montana | 80 | 1 | the PDF's own strokes, whole under the names; checked against the lines of the resort's grooming map | `tools/trailmap/resorts/bridger-bowl/regen.sh` |
| Red Lodge Mountain | Montana | 69 | 1 | a PDF of flat pictures, shown from the 2024 one's sharper copy: lines found by their ink and joined through the names read on crops | `tools/trailmap/resorts/red-lodge/regen.sh` |
| Discovery Ski Area | Montana | 62 (19 + 34 + 9) | 3 | a JPEG and a PDF of one flat painting, its inset a panel of its own; painted slopes with no line drawn: names read on crops, points read down the middle of each slope | `tools/trailmap/resorts/discovery/regen.sh` |
| Jackson Hole | Wyoming | 141 (109 + 32) | 1 | one image, no PDF, thin lines blending into the snow: the map read on crops, each line routed along the painted one | `tools/trailmap/resorts/jackson-hole/regen.sh` |
| Grand Targhee | Wyoming | 93 (87 + 6) | 1 | PDF strokes and outlined names, each name in a gap of its line | `tools/trailmap/resorts/grand-targhee/regen.sh` |
| Schweitzer | Idaho | 103 (96 + 7) | 2 | two images, no PDF, runs painted with no line: each run's overlay along its printed name, the names and symbols from the interactive maps, the cat tracks routed on their navy lines | `tools/trailmap/resorts/schweitzer/regen.sh` |
| Sun Valley | Idaho | 133 (99 + 34) | 2 | two images only (Bald Mountain, Dollar Mountain); the 2023-24 vector exports of both artworks registered on them, the way down's dots the cat tracks' lines | `tools/trailmap/resorts/sun-valley/regen.sh` |
| Palisades Tahoe | California | 247 (124 + 123) | 3 | three PDFs of strokes and outlined names | `tools/trailmap/resorts/palisades-tahoe/regen.sh` |
| Kirkwood | California | 91 (78 + 13) | 1 | its map PDF draws no lines: each run's painted slope followed on the bare painting (four times as sharp in the 2022-23 PDF), read on crops with OpenStreetMap's runs laid over them | `tools/trailmap/resorts/kirkwood/regen.sh` |
| Bear Valley | California | 106 (89 + 17) | 2 | its 2025-26 map PDF, one flat picture of two paintings: lines read on crops and routed along the drawn ones | `tools/trailmap/resorts/bear-valley/regen.sh` |
| Dodge Ridge | California | 69 | 1 | this season's picture, shown from its sharper 2023 copy with this season's changes laid on it; painted slopes with no line drawn: points read down the middle of each slope | `tools/trailmap/resorts/dodge-ridge/regen.sh` |
| Sugar Bowl | California | 102 (88 + 14) | 1 | the resort's interactive map: two SVGs, a group per run numbered as its conditions page numbers it, over the painting its PDF has twice as sharp | `tools/trailmap/resorts/sugar-bowl/regen.sh` |
| Northstar | California | 101 (89 + 12) | 1 | PDF lines as filled outlines, one for the runs that meet (cut at each junction), white names haloed in the line's colour | `tools/trailmap/resorts/northstar/regen.sh` |
| Heavenly | California (and Nevada) | 134 (79 + 55) | 2 | its 2026-27 map PDF, lines and names as filled outlines | `tools/trailmap/resorts/heavenly/regen.sh` |
| Mt. Rose Ski Tahoe | Nevada | 82 (70 on the main map) | 3 | three maps, each a vector PDF some seasons old brought up to its newest small picture: the strokes joined through the names read on numbered tiles, the middles of the slopes it only names | `tools/trailmap/resorts/mt-rose/regen.sh` |
| Mammoth Mountain | California | 182 (175 + 7) | 2 | a PDF with names as text and no trail lines; its interactive maps' SVGs as the lines | `tools/trailmap/resorts/mammoth/regen.sh` |
| Big Bear | California | 93 (91 + 2) | 3 | three images, no PDF (Snow Summit, Bear Mountain, Snow Valley): Snow Summit's print's own lines; the other two paint runs with no line, their interactive maps' lines and stretches along the printed names | `tools/trailmap/resorts/big-bear/regen.sh` |
| Mountain High | California | 59 (49 + 10) | 2 | two small pictures, every line read on crops and routed along the drawn one on a threefold copy (Ski Cooper's way); shared stretches by OpenStreetMap's network | `tools/trailmap/resorts/mountain-high/regen.sh` |
| Mt. Bachelor | Oregon | 110 (72 + 38) | 1 | PDF lines and names both as filled outlines over a painting | `tools/trailmap/resorts/mt-bachelor/regen.sh` |
| Mt. Hood Meadows | Oregon | 125 (76 + 49) | 1 | the map image; last season's vector PDF registered on it: strokes, outlined names and symbols | `tools/trailmap/resorts/mt-hood-meadows/regen.sh` |
| Homewood | California | 63 | 1 | the 2026-27 map, one flat picture, with the 2017 map's vector lines registered on it and the few redrawn since found by their ink, joined through the names read on numbered tiles | `tools/trailmap/resorts/homewood/regen.sh` |
| Donner Ski Ranch | California | 52 | 1 | the resort's PDF: each run an outlined stroke, whole under the numbers on it, named by the map's key; the build checks every number against its run's line | `tools/trailmap/resorts/donner-ski-ranch/regen.sh` |
| Mt. Hood Skibowl | Oregon | 74 | 1 | the 2026-27 map, one flat picture (Cannon's kind): lines and dashes found by their ink, joined through the names read on numbered tiles | `tools/trailmap/resorts/skibowl/regen.sh` |
| Sunrise Park | Arizona | 65 | 1 | the map the resort shows this season, made for 2024-25, one flat picture (Cannon's kind): lines found by their ink, the shortest read off crops, joined through the names read on numbered tiles | `tools/trailmap/resorts/sunrise-park/regen.sh` |
| Crystal Mountain | Washington | 122 (76 + 46) | 2 | a vector PDF of strokes and text; its Northway inset image read on crops, the lines routed along the painted ones | `tools/trailmap/resorts/crystal-mountain/regen.sh` |
| Stevens Pass | Washington | 71 (55 + 16) | 2 | one PDF of two paintings (Front Side, Mill Valley) under strokes and outlined names | `tools/trailmap/resorts/stevens-pass/regen.sh` |
| The Summit at Snoqualmie | Washington | 102 | 6 | its 2026-27 maps, four flat JPEGs of six paintings: the drawn lines read on crops and routed, points read down the middle of every slope they only name | `tools/trailmap/resorts/snoqualmie/regen.sh` |
| 49 Degrees North | Washington | 95 | 1 | the resort's interactive map: an SVG with a group per run between a painting and an image of names, which are read on it; Boothill, only on the downloadable map, laid on from it | `tools/trailmap/resorts/49-degrees-north/regen.sh` |
| Mt. Spokane | Washington | 64 (53 + 23, 12 on both) | 2 | a PDF per side whose strokes stop at each run's name, the names outlined: a point on each part, read on numbered tiles, joined through the letters | `tools/trailmap/resorts/mt-spokane/regen.sh` |
| Alyeska | Alaska | 119 | 1 | a vector PDF whose lines are filled outlines drawn whole under their names, live text; names carried on one line cut where the next begins | `tools/trailmap/resorts/alyeska/regen.sh` |
| Whistler Blackcomb | British Columbia | 231 (209 + 22) | 3 | one PDF read as a main map and two insets | `tools/trailmap/resorts/whistler-blackcomb/regen.sh` |
| Sun Peaks | British Columbia | 157 (133 + 24) | 2 | a vector PDF of strokes and text, the runs' lines drawn on whole under their names; the West Bowl inset a panel of its own | `tools/trailmap/resorts/sun-peaks/regen.sh` |
| Revelstoke | British Columbia | 88 (69 + 19) | 2 | a vector PDF of strokes and text over a painting, the lines drawn on whole under their names; the North Bowl inset a panel of its own, its painting from last season's sharper copy | `tools/trailmap/resorts/revelstoke/regen.sh` |
| Big White | British Columbia | 112 | 1 | a vector PDF whose lines are filled outlines drawn whole under their names, the names outlined glyphs | `tools/trailmap/resorts/big-white/regen.sh` |
| SilverStar | British Columbia | 136 (122 + 14) | 3 | a PDF of three flattened paintings, the front, the back and an inset: every name read on crops against the resort's trail report, each line routed along the painted one | `tools/trailmap/resorts/silverstar/regen.sh` |
| Red Mountain | British Columbia | 105 (78 + 21 + 6) | 3 | a PDF of three flattened paintings, the resort from the front and Granite Mountain's south and north sides: every name read on crops, each line routed along the painted one | `tools/trailmap/resorts/red-mountain/regen.sh` |
| Whitewater | British Columbia | 119 (46 + 36 + 37 + 7) | 4 | two images of aerial photographs, the three sides of the mountain and the Short Side: every line and name label found by its exact ink, joined run by run | `tools/trailmap/resorts/whitewater/regen.sh` |
| Panorama | British Columbia | 140 (131 + 9) | 2 | a vector PDF of strokes and text over two paintings, the lines drawn on whole under their names; the Taynton Bowl from its other side a panel of its own | `tools/trailmap/resorts/panorama/regen.sh` |
| Kicking Horse | British Columbia | 149 | 2 | a vector PDF of whole strokes named only by the numbers in their symbols and a key; its eight ridge photographs, chutes drawn on, a panel of their own; an older PDF's sharper painting | `tools/trailmap/resorts/kicking-horse/regen.sh` |
| Fernie | British Columbia | 153 | 3 | an image, its lines from last season's PDF of the same artwork (every line a filled outline), runs named only by the numbers in their symbols and a key; the Cedar Bowl and Polar Peak insets panels of their own | `tools/trailmap/resorts/fernie/regen.sh` |
| Kimberley | British Columbia | 83 | 1 | one vector PDF: every line a filled outline, runs named only by the numbers in their symbols and a key; its painting swapped for an older PDF's sharper copy | `tools/trailmap/resorts/kimberley/regen.sh` |
| Apex Mountain | British Columbia | 80 | 1 | the 2023 PDF, printed flat; the 2022 vector PDF of the same drawing laid on it: every name read on crops, its lines joined through the printed names | `tools/trailmap/resorts/apex/regen.sh` |
| Cypress Mountain | British Columbia | 67 (28 + 39) | 2 | a mountain each: Black Mountain's 2026-27 PDF, its strokes the lines; Mount Strachan's flat picture, from a larger copy of last season's with this season's two changes laid on, its lines found by their ink; both joined through the names read on numbered tiles | `tools/trailmap/resorts/cypress/regen.sh` |
| Bogus Basin | Idaho | 92 | 1 | the PDF's own strokes, drawn whole under the names, and its cat tracks' bands of arrows; every name read on crops | `tools/trailmap/resorts/bogus-basin/regen.sh` |
| Pebble Creek | Idaho | 55 | 1 | one JPEG from the resort's site, cut out of its frame: its lines read on crops and routed along their ink (Ski Apache's way) | `tools/trailmap/resorts/pebble-creek/regen.sh` |
| Silver Mountain | Idaho | 73 | 1 | the resort's own picture, 1920 px wide: lines 2 px wide found by how their colour differs from the painting's, joined through the names read on numbered tiles | `tools/trailmap/resorts/silver-mountain/regen.sh` |
| Lookout Pass | Idaho | 59 (58 + 11, 10 on both) | 2 | one brochure PDF, all vectors, its inset a panel of its own: a point on each part of a stroke, read on numbered tiles, joined through the outlined names | `tools/trailmap/resorts/lookout-pass/regen.sh` |
| Banff Sunshine | Alberta | 134 | 3 | three vector PDFs, one per mountain, of whole strokes, text and numbered symbols; a run on two maps is one trail with an overlay on each | `tools/trailmap/resorts/banff-sunshine/regen.sh` |
| Lake Louise | Alberta | 171 (133 + 38) | 2 | two JPEGs, the front and the back: every name read on crops against the resort's own run list, each drawn line routed; a run with a level name under its symbol is a marker | `tools/trailmap/resorts/lake-louise/regen.sh` |
| Castle Mountain | Alberta | 123 (72 + 31 + 6 + 14) | 4 | two JPEGs of two aerial photographs each: every name read on crops against the snow report, each line routed along the painted one, across the photographs' dimmed parts too | `tools/trailmap/resorts/castle-mountain/regen.sh` |
| Marmot Basin | Alberta | 99 | 1 | the map image, a flattened JPEG; the 2017-18 vector PDF of the same artwork registered on it (strokes, every run a number), the lines redrawn since routed on the image | `tools/trailmap/resorts/marmot-basin/regen.sh` |
| Nakiska | Alberta | 75 | 1 | the 2025 vector PDF, whose artwork the 2026-27 map (an image) still is: every line a filled outline, runs named only by the numbers in their symbols and a key; this season's boxes of text laid on | `tools/trailmap/resorts/nakiska/regen.sh` |
| Mont-Tremblant | Quebec | 110 | 2 | one vector PDF of two paintings: strokes, names in outlined letters with their numbers | `tools/trailmap/resorts/mont-tremblant/regen.sh` |
| Mont-Sainte-Anne | Quebec | 72 | 3 | two vector PDFs, the south side's of December 2026 and the north and west sides' with its plan of the summit: strokes, each named by the letters printed on it | `tools/trailmap/resorts/mont-sainte-anne/regen.sh` |
| Bromont | Quebec | 122 (96 + 26) | 3 | one vector PDF of two paintings and a summit inset: strokes, names as text, every run a number in its symbol and in a key | `tools/trailmap/resorts/bromont/regen.sh` |
| Mont Orford | Quebec | 65 | 1 | the 2021-22 vector PDF of this season's drawing (strokes, names as text, every run numbered in its symbol), brought up to the 2026-27 picture | `tools/trailmap/resorts/mont-orford/regen.sh` |

"Lines" are trails drawn on their own line (or along their printed name, where the map draws no line), "markers"
are trails with no line (bowls, glades, chutes, parks) shown as a clickable marker at their name. `IMAGES=1` before
a `regen.sh` also rewrites the resort's map image; every `regen.sh` downloads its sources into `work/<id>/`
(git-ignored) and rebuilds the resort's committed files byte for byte. Stowe's starts from
last season's record (its readers' names and a person's reviews), laid on the new map's lines. The playbook's [Part 3](docs/trail-map-playbook.md#part-3-resort-by-resort) has each resort's source, scripts and
quirks.

Each resort's files:
- `src/data/resorts/<id>/`: `trails.ts` (the trail list: id, name, rating, area, glade flag), and per map
  `linePolylines.json` (the line pieces), `trailProposals.json` (each piece's name), `trailReviews.json` (decisions
  that override proposals: a person's, or Claude's marked `"by": "claude"`) and `trailPaths.json` (what the app
  draws, generated by `npm run trails:apply`; never edited by hand). A map in several panels keeps these in
  `panels/<panel>/`.
- `public/maps/<id>.jpg` (or `<id>-<panel>.jpg`): the map image the overlays are drawn on (in percent of it).
- An entry in `src/resorts.ts`: name, state or province, other places the search finds it by, its panels.
- `tools/trailmap/resorts/<id>/`: how it was built (`regen.sh`, the map's reading, the decisions settled on crops),
  with a README listing its commands and files.
- An ad group in `marketing/google-ads/build.mjs` (the build stops without one).

## How a map gets its overlays

Every map is different, and the hard part is never the drawing: it's naming. A trail's overlay must lie on that
trail's own drawn line along its whole length and show that trail's name anywhere along it, and the map prints
names beside lines, in gaps of lines, on label boxes, on numbered keys, or not at all. Fully automatic name-to-line
assignment got about 40% right on Killington. What works:

1. **Take the most the source gives you.** A resort's PDF often has the trail lines as vector strokes and the names
   as text or outlined glyphs; then the geometry and the names are exact (`extract_pdf_vectors.py`,
   `pdf_labels.py`, `pdf_glyphs.py`). With only images, lines are detected from the paint (`raster_lines.py`).
2. **Match each name to the line it is printed along or at the end of**, automatically where the map is
   unambiguous (`pdf_resort.py`), and settle the rest by looking at zoomed crops, recording every decision as a
   point on the map with the crop that settled it. On maps where names can't be extracted, parallel AI readers
   name numbered pieces on tiles.
3. **Check against the resort's own data**: its trail report (names, ratings, areas), its GIS where published, and
   OpenStreetMap's runs for which line a run follows.
4. **Audit every overlay on crops**, one cell per trail, check every printed symbol against its trail, and hover
   every trail in the real app. Pixel scores are never evidence; a test that hovers on the assigned path is
   circular.

The playbook has the routes, the tools, the checks and every resort's specifics.

## Repository layout

```
src/                     the app (React 19 + TypeScript + Vite)
  resorts.ts             the resort registry: one entry per resort, each loaded on demand
  data/resorts/<id>/     each resort's trail list and overlays (above)
  components/            ImageMap (the map, overlays, tap sheet), TrailList, TripBar, StatsPanel, TripSummary,
                         HomePage, ResortPicker, FilterBar, Account
  trips/                 trips on the device (store.ts), the merge rules (log.ts), the account sync (sync.ts)
  account/ hooks/        sign-in and session; trips, filters, conditions
  home.ts                when the home page shows and when a map does
  resortSearch.ts        the picker's search; offline.ts: when to start the service worker
  detection/             Killington's original line detector's ground truth (docs/killington.md)
public/                  the map images (maps/), the service worker (sw.js), icons, manifest
api/                     Vercel functions: conditions votes, season tallies, problem reports, link previews,
                         account deletion
middleware.ts            sends link-preview bots to api/preview.ts
supabase/migrations/     the accounts table
tests/                   npm test: trip merge and sync, resort search
scripts/                 Node pipeline scripts: trails:apply, reviews:import, Killington's line detector;
                         landingPages.ts, the resorts' search landing pages (written by the build)
tools/
  trailmap/              the trail-map pipeline (Python and Node): extraction, matching, checks
    resorts/<id>/        each resort's rebuild: regen.sh, its map's reading, its decisions
    reports/             fetching resorts' trail reports (terrain feeds, Common Crawl)
    prompts/ runs/       the AI readers' prompts and example arguments (.claude/workflows/ runs them)
    review/              the Trail Check review page
  archive/               every one-off script written along the way, indexed (not maintained)
  *.cjs                  browser checks of the app and a Vercel-like static server
docs/                    the playbook; Killington's history
marketing/google-ads/    the Google Ads campaign (generated)
work/                    git-ignored: downloads and intermediate files of the pipelines
```

## Scripts and checks

| command | what it does |
|---|---|
| `npm run dev` / `build` / `preview` | the app: dev server, production build, a local preview of the build |
| `npm test` | the trip merge and sync rules (random three-device histories), the resort search, recap links (every resort's trail ids hash apart), link previews, the search across resorts, the season tallies, problem reports and the landing pages |
| `npm run lint` | ESLint (with `npx tsc -b`, the check before every commit) |
| `npm run trails:apply -- --resort <id> [--panel <p>]` | proposals + reviews → `trailPaths.json`, the overlays the app draws |
| `npm run reviews:import -- <export dir> --resort <id>` | the Trail Check page's export → `trailReviews.json` |
| `npm run ads:build` | the Google Ads import files from `marketing/google-ads/build.mjs` |
| `npm run lines:eval` / `lines:overlay` / `lines:png` | Killington's line detector: score, overlay, the app's line image |
| `tools/trailmap/resorts/<id>/regen.sh` | rebuild one resort from its sources and decisions (`IMAGES=1`: its map image too; `FORCE=1`: on a source whose SHA-256 has changed, a new edition) |
| `tools/trailmap/regen_all.sh` | rebuild every resort and list what git sees changed: after changing a shared tool |
| `tools/trailmap/hover_all.sh [<id>[:<panel>] ...]` | build the app, serve it, hover every trail of every resort and panel |
| `python3 tools/trailmap/overlay_audit.py --resort <id> --out <dir>` | one audit cell per trail: its overlay on the map, its labels boxed |
| `node tools/app_check.cjs <url> --resort <id>` | a resort in the real app: found by the search, every panel loads with overlays, phone layout |
| `node tools/app_flows.cjs [dist]` | phone flows (tap, mark, undo, summary, panels), two tabs, backups |
| `node tools/make_og_assets.cjs` | redraw the link previews' fixed pictures (`public/og/`) |
| `node tools/home_check.cjs <url>` | the home page on a desktop and a phone: someone new sees it, its search, mountains and runs open the map, Back and reload, and everyone else goes straight to a map; saves its pictures |
| `node tools/make_home_assets.cjs` | cut the home page's pictures and run lines again (`public/home/`, `src/components/HomePage/home.json`): after one of its maps changes (`npm test` says so) |
| `node tools/search_check.cjs <url>` | the search across resorts: a trail's name lists it at every resort, picking one opens its resort on it, `?trail=` links, mark reports sent |
| `node tools/report_check.cjs <url> [--resort <id>]` | "Something wrong?": a report sent from a tapped trail (with where the tap was), a missing trail, a failed send, a `?trail=` link, on a desktop and a phone |
| `node tools/phone_check.cjs <url>` | what a skier meets on two sizes of phone: the home page's search above the keyboard, a run opened from there shown on its map, a new trip's name and day, a trip's whole name in the header, the names of a resort's maps, the nearest run first under a tap, and no text under 12px or button under 44px high on the map page |
| `node tools/recap_check.cjs <url> --resort <id>` | "Share your day": both cards drawn (saved to look at), the link copied and opened in a fresh browser, read-only, on a desktop and a phone |
| `node tools/offline_check.cjs [dist]` | offline: first visit, reload without the server, a map that couldn't load (no signal, or a weak one) loading by itself later, a deploy, the load-error screen |
| `node tools/accounts_check.cjs` | accounts: two devices sign in, sync, edit offline, delete (with `scripts/mockSupabase.cjs`) |
| `python3 tools/check_doc_paths.py` | every repo path the docs mention exists (after moving or renaming a script) |
| `python3 tools/resort_counts.py` | writes the resort and trail counts into this file, `CLAUDE.md` and the playbook (after adding a resort) |
| `node tools/serve_dist.cjs dist 4199` | serve a build the way Vercel serves it (cache headers, ETags; `THROTTLE_MBPS`, `RTT_MS`) |

Every pipeline tool (extraction, glyph reading, matching, audits, OpenStreetMap, trail reports, source finding) is
listed in the playbook's [Part 2](docs/trail-map-playbook.md#part-2-tools), with what it's for.

## How the app works

- **Resorts load on demand.** `src/resorts.ts` lists every resort with loaders for its trail list and overlays;
  each resort's data is its own chunk, so a visit downloads the resorts it opens. A resort with several map panels
  has one trail list and one overlay file per panel; a trail's area decides the panel it opens on.
- **The map** (`src/components/ImageMap/`) draws the overlays as SVG over the map image, in percent of the image,
  at a constant on-screen width. A tap or hover names the nearest trail to the pointer (the same test the hover
  check uses), and the sheet lists every trail within a finger's width.
- **Recaps** (`src/recap/`): `link.ts` packs a trip into a link (its name, first day, day count, new-run count,
  and each run as five characters of a hash of its trail id, so a link survives a resort's trail list being
  rebuilt); `card.ts` draws the card on a canvas from the map the app already shows (same origin, cached
  offline), so it works without signal. `RecapView` is the read-only page a link opens.
- **Trips** are a log of events merged, never overwritten (`src/trips/log.ts`): a trip's name and date come from the
  copy edited last, a run is kept if it was marked after it was last unmarked, and deletions stay as markers so they
  reach other devices. The merge is commutative, associative and idempotent; `npm test` checks it on random
  histories of three devices.
- **Offline:** `public/sw.js` precaches the app and every resort's data (the list is filled in by `vite build`,
  `vite.config.ts`), caches each map when it's shown (every panel of a resort once it's opened), and on a deploy
  swaps its cache while keeping the maps a phone already has. It installs only once the first map is on screen, so
  its background downloads don't compete with that map.
- **Accounts** (optional) sync the trip log to one Supabase row per person with a version check
  (`src/trips/sync.ts`); **conditions votes** go to `api/conditions.ts` (Redis). Locally, `vite` and `vite preview`
  serve both APIs: conditions from memory, accounts against the Supabase project in `.env.local`.

## Accounts

Accounts are optional: with no Supabase variables set, the app works as before, with no sign-in shown. Sign-in is
Supabase Auth's one-time email code (no passwords), sent through Resend; the trips live in one Supabase table.

1. **A Supabase project.** A new one keeps this app's users and email wording separate. Free projects pause after
   a week without use (the app keeps working on the device; sign-in and sync resume once the project is restored).
2. **The table.** In the SQL editor, run [`supabase/migrations/001_trip_logs.sql`](supabase/migrations/001_trip_logs.sql):
   one row per person (`trips`, a JSON list, and a `version`), readable and writable only by that person (row-level
   security), deleted with them.
3. **Email codes.** Authentication → Sign In / Providers → Email: on, new sign-ups allowed. Authentication → Emails →
   Templates: put the code, `{{ .Token }}`, in both "Magic Link" and "Confirm signup" (a first sign-in uses the
   second), e.g. *Your My Ski Runs sign-in code is {{ .Token }}.* The code is what works in the home-screen app; a
   link, if a template keeps one, signs in the browser it opens in (Authentication → URL Configuration → Site URL:
   the app's address).
4. **Resend as the mail server.** Authentication → Emails → SMTP settings: host `smtp.resend.com`, port `465`, user
   `resend`, password a Resend API key, sender an address on a domain verified in Resend (Supabase's own mailer
   allows only a couple of emails an hour).
5. **Vercel environment variables** (Project Settings → Environment Variables; from Supabase → Project Settings →
   API keys), then redeploy. `VITE_` values are built into the app; the service key stays on the server:

   | variable | value |
   |---|---|
   | `VITE_SUPABASE_URL` | the project URL |
   | `VITE_SUPABASE_ANON_KEY` | the anon (publishable) key |
   | `SUPABASE_SERVICE_ROLE_KEY` | the service_role (secret) key, used only by `api/account.ts` to delete an account |

   Vercel's Supabase integration sets `NEXT_PUBLIC_SUPABASE_URL` / `NEXT_PUBLIC_SUPABASE_ANON_KEY` /
   `SUPABASE_SERVICE_ROLE_KEY` instead, which work too. `.env.example` lists them for local runs (`.env.local`).

Without a Supabase project, `scripts/mockSupabase.cjs` stands in for one, and `tools/accounts_check.cjs` drives
two devices through sign-in, sync, offline edits and deletion (its header has the commands).

## Trail conditions

The 👍/👎 votes and tags are shared through `api/conditions.ts`, a Vercel function backed by a Redis hash per
resort: add Upstash Redis from the Vercel Marketplace and connect it to the project (it sets `KV_REST_API_URL` and
`KV_REST_API_TOKEN`; `UPSTASH_REDIS_REST_URL` / `_TOKEN` work too). Until then the endpoint answers 503 and the app
keeps votes on the device (the sheet says so). Votes count for 24 hours; each device sends a random id.

## Season tallies

For rankings of the season's runs across every resort, two anonymous tallies are kept in the same Redis as the trail
conditions (`api/_lib/season.ts`), each counting once per device, per trail, per day (Mountain time):
- **votes**: every 👍 / 👎 also counts toward the season (`api/conditions.ts`), where today's conditions keep them
  only 24 hours; a change of mind the same day moves the count instead of adding one;
- **run marks**: marking a run skied sends `{resort, trail, device}` to `/api/marks` (undo takes it back the same
  day), counted by season and by day (the last 15 days kept).

No trip, account or name is stored, and a device's id is kept only two days (to count it once a day). A season runs
July 1 to June 30. `GET /api/season[?season=2026-27]` ranks them: most loved (at least 5 votes, by the lower bound of
the Wilson score, so 40 up and 2 down beats 5 up and 0 down), most skied this season, and most skied in the last 7
days, with ids that the app's trail index names. Nothing in the app shows it yet: a "Top runs" page comes once a
season's data is enough to fill it.

## Problem reports

"Something wrong?" in a trail's sheet posts `{resort, panel, trailId, kind, note, x, y}` to `/api/report`
(`api/_lib/reports.ts`): `kind` is `name`, `line`, `rating`, `missing` (no trail) or `other`, `x`/`y` where the
skier tapped (percent of the map image; none when the sheet came from the list or a link). They are kept, newest
first, in a Redis list in the same store as the trail conditions (the newest 5,000). The device's id only caps a
device at 20 reports a day and is not kept with the report.

To read them, set `REPORTS_TOKEN` in Vercel (Settings → Environment Variables, 16 characters or more, e.g.
`openssl rand -hex 24`) and redeploy; until then `/api/reports` answers 404. Then:

```
curl -H "Authorization: Bearer $REPORTS_TOKEN" 'https://www.myskiruns.app/api/reports?resort=stowe&limit=100'
```

To act on one, open `/?resort=<id>&panel=<panel>&trail=<trailId>` and fix the resort's data the way the playbook
says (its section in Part 3); `x`/`y` place a missing trail on the map.

## Search landing pages

The app itself is one page, so for search engines the build also writes a plain page per resort,
`/<id>-trail-map/` ("Stowe Trail Map: All 125 Runs"): the runs by area with their ratings, each linking into the app
on that trail, the difficulty mix, a link to open the map, and the other resorts by state. `/trail-maps/` lists every
resort, `/privacy/` says what the site stores and counts, and `sitemap.xml` and `robots.txt` list them all
(`scripts/landingPages.ts`, called from `vite.config.ts`).
Their picture is the resort's link-preview image (`/api/og?resort=<id>`). After the first deploy, submit
`https://www.myskiruns.app/sitemap.xml` in Google Search Console (Sitemaps). The service worker leaves these pages
to the network.

## Link previews

A link to the app pasted into iMessage, WhatsApp, Slack, Discord and the like shows a title, a line of text and a
picture. The site's own (`index.html`, between `<!-- link preview -->` markers) uses `public/og/default.jpg`. A link
naming a resort (`?resort=stowe`) shows "Stowe Trail Map" and the resort's map; a shared day (`&recap=...`) shows
"<trip> at <resort>", its runs, new runs and date, and the map cropped to its runs, drawn in their colours.

Link-preview bots don't run the app, so `middleware.ts` (Vercel Routing Middleware, which runs before the static
files are served) sends them (by user agent, only for links with `?resort=`) to `api/preview.ts`, which returns the app's own page with those tags filled in; everyone else gets the static page as
before. `api/og.ts` draws the picture (1200 x 630, with `sharp`) from the resort's map and the preview data the build
writes to `dist/preview/<id>.json` (`vite.config.ts`). `tools/make_og_assets.cjs` redraws `public/og/` (the default
picture and the badge in a map picture's corner). To see what a service will show, paste a link into
[opengraph.xyz](https://www.opengraph.xyz) or Facebook's Sharing Debugger.

## The home page

Someone new, at an address that names no resort, gets the home page (`src/components/HomePage/`): what the site does, a
search over every resort and trail, eight well-known mountains and a real map with a day's runs marked on it. Everyone
else goes straight to a map: an address with `?resort=` (ads, search results, shared links) or a shared day, and a device
with a last resort or trips on it (`src/home.ts` has the rules, `tests/home.test.ts` checks them). The ⛷ on a map's
header goes back to it (`/?home`), and so does the browser's Back. No resort's map or data loads with it: its pictures
are small pieces cut from the maps by `tools/make_home_assets.cjs`. Its typeface is Hanken Grotesk (SIL Open Font License), served from the site.

## Analytics

Vercel Web Analytics counts page views of the app and of every landing page, with no cookies, and a few events (`src/analytics.ts`):
Resort opened, Run tapped (the first tap on a run on the map in a visit), Run marked, Trail found, Problem reported, Trip created, Summary opened, Share dialog opened, Recap shared (how: image, image saved,
link, link copied, text), Recap viewed, Recap: track your own. A shared day's link has its trip taken out of the URL
before it is counted. Only builds made on Vercel send anything, so local builds and the browser checks don't.

Resort opened, Run tapped and Run marked also say how the visit began (`from`, `src/arrival.ts`): `ad: <campaign>` (the
ads' `utm_campaign`), `trail map page` (a click through from a landing page), `shared day`, `home page` (an address with no
resort in it: a resort picked on the home page, or the last one used) or `link`
(an address that names a resort). Vercel splits page views by campaign only on a
paid add-on; these counts do it without one.
`tools/counting_check.cjs` checks what is sent.

The Google tag (`scripts/googleTag.ts`: Tag Manager container GTM-P7M3VBMK, for Google Ads) is on the app and every
landing page, also only in builds made on Vercel. `public/google-choice.js` loads it, once the visitor's answer or place
allows it:
- outside the US and Canada, in Quebec, and where the place isn't known (`/api/region`, `api/_lib/region.ts`), a
  question shows first and nothing loads from Google before "Allow";
- in the US and the rest of Canada it runs with no question; a Global Privacy Control signal is a no anywhere;
- "Cookie settings", by "Privacy" at the foot of the map and of every landing page, opens the question again. Saying no
  deletes the tag's cookies and reloads the page without it. The answer is kept on the device for a year;
- the yes covers measuring our ads only: ad personalization and analytics cookies are denied (Google's consent mode), so
  remarketing or Google Analytics would need the question, that script and `/privacy/` changed first;
- a shared day's page never has the tag, since its address has the day's runs in it.

What the tag counts is decided by the tags published in that container. The first run marked in a visit also counts
toward the Google Ads goal "Run marked" (`src/adGoal.ts`), one per ad click, with nothing about the run.

`/privacy/` (`privacyPage` in `scripts/landingPages.ts`) tells visitors what is stored and counted, and the app and every
landing page link to it. Change it when any of this changes.

To turn Vercel's counts on: Vercel dashboard → the project → **Analytics** → **Enable** (Web Analytics), then redeploy. Page views
show on every plan; the custom events show on Vercel's Pro plan (on Hobby they are dropped).

## Deploying

Vercel builds the app (`npm run build`) on every push and serves `dist/` with `api/*.ts` as functions; pushes to
`main` go to production (www.myskiruns.app). `api/` runs as Node ESM (`"type": "module"`), so its relative imports
need explicit `.js` extensions, or every request fails with a 500; `npx vercel build` reports a missing one as
TS2835. Environment variables: the accounts', the conditions store's and `REPORTS_TOKEN`, above. Nothing else to do for a new
resort: the service worker's precache list and version are filled in by the build. Push `main` on its own and check
that a Production deployment came for the commit (`gh api 'repos/nighthawk6389/myskiruns/deployments?sha=<sha>'`
lists each with its environment) before pushing the same commit to other branches: Arapahoe Basin's commit, pushed
to `main` and two branches within a second, got two Preview deployments and no Production one, so the site stayed
on the commit before until the next push to `main`.

## Marketing

`marketing/google-ads/` is the Google Search ads as Google Ads Editor import files: Trail Maps, the campaign that's
running, with an ad group per resort, and one for general run-tracker searches that isn't loaded.
`npm run ads:build` generates them from `build.mjs`, where each resort has an entry (names, keywords, negatives); its
README has the plan.

## History

The app started on Killington's 2025-26 map, a flattened raster, where a line detector (97% F1 on line pixels) and OCR
still put only about 40% of trails on the right line. Reading numbered tiles with AI readers and a person's review
fixed that, and from the fourth resort on, the resorts' own PDFs gave exact lines and names. The detector, the OCR,
the audits and the attempts on other branches are in [docs/killington.md](docs/killington.md); the lessons are in
the playbook's [Part 5](docs/trail-map-playbook.md#part-5-what-we-tried-and-what-it-taught-us).

## What's left

1. **A person's confirmation** for the forty-seven resorts Claude checked on crops instead of the review page
   (Sugarbush through Sun Valley), if wanted: the Trail Check page can be published for any resort ([playbook,
   Part 4](docs/trail-map-playbook.md#auditing-on-crops-or-the-human-review-page)).
2. **Shared tooling:** a legend file per map feeding the extraction and the readers' prompts; readers run from a
   script instead of an interactive session ([playbook, Part 5](docs/trail-map-playbook.md#scaling-to-many-maps)).
3. The hover check passes 41,603 of 41,608 points (2027-01-01, all 135 resorts). The five misses are points where
   two trails' overlays meet or share a stretch, where either name is right: Stowe 2, Beaver Creek 1,
   Mt. Bachelor 1, Park City 1 (each resort's numbers are in the playbook's Part 3).
4. Whiteface's decisions are still keyed by piece id, valid for its exact source file (the rebuild checks its
   SHA-256); every other resort's are points on the map.
5. **Areas:** Keystone, Breckenridge, Copper Mountain, Winter Park and Sunday River list every trail under one area
   for the whole map. Where a trail report groups the runs by mountain or peak (Keystone's `report.json`: Bergman,
   Dercum Mountain, North Peak, Outback), those groups would make the areas, as they do for the later resorts.
6. Vail: Cookshack's second diamond has no line of its own (its overlay is the line it is printed beside).
7. Killington's detector edge cases (3 false negatives, 1 false positive) are in `src/detection/LINES.md`.
