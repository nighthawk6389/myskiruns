# Trail map playbook: from a resort's map to clickable, named trails

How the app's one hundred and thirty-five resorts got their overlays, written so the next resort (or the next season of one of
these) can be done the same way, faster. It is for whoever does that work: a person, or Claude in a session like
the ones that built these.

- **Part 1, [Doing a resort](#part-1-doing-a-resort):** the goal, the process step by step, how to pick a route,
  [a recipe for each type of map](#recipes-map-type-by-map-type) (with `resort.py`'s settings by symptom), the
  ground rules, the conventions for the judgment calls, the sources of truth, a new season, fixing one trail,
  pitfalls.
- **Part 2, [Tools](#part-2-tools):** every script, by stage.
- **Part 3, [Resort by resort](#part-3-resort-by-resort):** each resort's source, route, the commands that rebuild
  it, its files, the quirks of its map and the decisions taken, and how it was checked.
- **Part 4, [Methods in detail](#part-4-methods-in-detail):** getting sources here, raster line detection, the AI
  readers, the trace pass, naming pieces yourself, the human review page, symbols, applying and verifying.
- **Part 5, [What we tried](#part-5-what-we-tried-and-what-it-taught-us):** the failed approaches, the lessons, and
  what would scale this further.

# Part 1. Doing a resort

## What done means

For every trail in the resort's `trails.ts`:
- its overlay lies on that trail's own drawn line along its full length, from its name (or its symbol) to where its
  line ends, and nowhere else; or, if the map draws no line for it (a bowl, a glade, a chute, a park, a learning
  area), it is a marker at its printed name;
- tapping or hovering anywhere on it shows that trail's name;
- its rating is the symbol printed by its name;
- and the list holds exactly the runs this season's map names, spelled as the resort spells them.

And for the resort: its `tools/trailmap/resorts/<id>/regen.sh` rebuilds every committed file of it byte for byte
from its sources and recorded decisions, and every decision says which crop settled it.

Pixel-level scores are not evidence of any of this, and neither is a test that hovers on the overlay already
assigned (it passes on a wrong line). The evidence is zoomed crops of the map, trail by trail, or a person's review.

## The process, step by step

| # | step | how | about |
|---|---|---|---|
| 1 | **Find the source** | the resort's trail-map page: `node tools/trailmap/find_source.cjs links <page>` lists the PDFs and CDN images it loads; download with curl, or `fetch_pdf.cjs` where the site refuses curl. No PDF, or a hidden one: `python3 tools/trailmap/skimap.py search <name>` / `probe <area>` (skimap.org also keeps past editions). Note the URL and the file's SHA-256 | 15 min |
| 2 | **See what it gives you** | `pdf_inspect.py` (images and their resolution, strokes by colour and width, fills, text by font), `pdf_classes.py` (each stroke class drawn alone: trails, lifts, boundary, hatching), and the printed legend; then **pick a route** (below) and the resort folder to start from | 15 min |
| 3 | **Get the truth sources** | the resort's trail report (`tools/trailmap/reports/README.md`; keep it as `report.json` and run `reports/compare.py` once the list exists), its GIS if it publishes one, OpenStreetMap's runs (`osm_check.py fetch`) | 15-30 min |
| 4 | **Set up the folder** | `tools/trailmap/resorts/<id>/`, copied from the closest resort (Part 3): `regen.sh` (download with SHA check, extraction, matching, `trails:apply`), the map's reading (`resort.py` for `pdf_resort.py`), `decisions.py`, `header.txt` | 15 min |
| 5 | **Extract** | the map image, the line pieces (`extract_pdf_vectors.py`, or the resort's `prepare.py`), the names (`pdf_labels.py` for text, `pdf_glyphs.py` for outlined glyphs), the symbols (`pdf_symbols.py`, `pdf_glyphs.py`). Look at the pieces over the map on crops before trusting them | 30-90 min |
| 6 | **Name the pieces** | the automatic match (`pdf_resort.py <id> build`: a name names the line it is printed along, or the one ending at its text or symbol), then every undecided piece settled on zoomed crops (`pieces.py info / pair / seq`, `grid_crop.py`, `piece_sheet.py`, `osm_check.py check`), each recorded with the crop that settled it (`pdf_resort.py <id> add`). Names you can't extract: the AI readers (Part 4) | 1-4 h |
| 7 | **The trail list** | from the printed names and symbols (`pdf_resort.py`, or `seed_roster.py`): spelled as the trail report spells them, rated by the printed symbol, grouped by the report's areas | in step 6 |
| 8 | **Build** | `regen.sh`: proposals, Claude's reviews, `npm run trails:apply` | 1 min |
| 9 | **Audit every overlay** | `overlay_audit.py` (one cell per trail: look at every one), `symbol_audit.py --mode off / ends / diamonds`, `pdf_overlaps.py`, ratings against the report; a matted image with `matte_check.py`; fix with a decision, a cut or a traced stretch, rebuild, look again | 1-3 h |
| 10 | **Register it** | the map as a JPEG (quality 82, 2-4 MB) in `public/maps/`, an entry in `src/resorts.ts` (state, other places it's found by, panels), an ad group in `marketing/google-ads/build.mjs` (`npm run ads:build`), the docs: the README's table, its section in Part 3, CLAUDE.md's list of rebuilt resorts | 20 min |
| 11 | **Verify** | `regen.sh` from an empty work folder, then `git status` shows nothing; `regen_all.sh` if a shared tool changed (every other resort unchanged); `hover_all.sh`; `node tools/app_check.cjs <url> --resort <id>`; `npx tsc -b && npx eslint . && npm test`; after an app change also `app_flows.cjs` and `offline_check.cjs` | 20 min |
| 12 | **Commit and push** | one commit per resort, its message saying the source, the method, the decisions and the checks (the recent resorts' commits are the model); push `main` alone, check the commit got a Production deployment (the README's "Deploying"), and only then push it to other branches | |

So far a single PDF map of strokes and text took one to two hours; a big map, several panels or glyph names four
to eight; a map whose names can't be extracted two to four hours of readers plus a person's review.

## Pick a route by what the source gives you

Look at the PDF first (`pdf_inspect.py`, `pdf_classes.py`): whether the trail lines are vector strokes, filled
outlines or only paint, and whether the names are text, outlined glyphs or only paint, decides most of the work.

| the source gives you | route | done this way | start from |
|---|---|---|---|
| trail lines as vector strokes, names as text | `extract_pdf_vectors.py` for the pieces, `pdf_labels.py` for the names; `pdf_resort.py` matches each name to the line it is printed along or at the end of; settle the rest on crops | Whiteface, Winter Park (text with no Unicode map), Breckenridge, Hunter Mountain, Big Sky (three PDFs, three panels), Crystal Mountain (rounded symbols; its Northway inset image a panel read on crops, Telluride's way), Mount Snow (recipe D: one older export's strokes, another's text; rated by the names' colours), Stratton (recipe D: an export five seasons older, its changes read on crops), Snowmass (two panels; rated by the colour of each name's pill, the expert runs' cased lines filled outlines, `pdf_outline_lines.py`), Aspen Mountain (the same kind, three panels), Buttermilk (one panel) and Snowbasin (symbols on the lines; four lines drawn as filled outlines, read along their middle), Sun Peaks (two panels; each run's line goes on whole under its name: named by the letters over it), Whitefish Mountain (a PDF per side; some names outlined, read on crops), Bromont (two paintings and an inset, three panels; every run a number in its symbol, so named by it), Mont-Sainte-Anne (two PDFs, three panels; named by the letters on the line) | Hunter, Big Sky; Snowmass for a map rated by colour; Mont-Sainte-Anne, Sun Peaks and Banff Sunshine for lines that run on under the names |
| vector strokes, names as outlined glyphs | `extract_pdf_vectors.py`; `pdf_glyphs.py` decodes the names (each glyph shape read once on a contact sheet) | Red River (three PDFs; whole strokes under few names: a point read at each name instead), Keystone, Sunday River, Sugarloaf, Smugglers' Notch, Whistler Blackcomb (three panels), Park City, Palisades Tahoe (three PDFs, three panels), Alta (rounded symbols, `pdf_symbols.py --rounded --max-square`), Arapahoe Basin (one page of two paintings, two panels; most runs a name with no line: the stretch along it, `LABEL_LINE`), Telluride (names in the runs' colours, the EX double black; its hike-to terrain on two inset images read on crops: recipe G, step 4), Brighton (a font of its own; long strokes each carrying a run and the next, cut where the next one's symbol or name starts), Mt. Hood Meadows (the painting vectors too; double diamonds one fill of two overlapping, `--overlapped-doubles`; the resort's trail list as an API, the lifts read on the map as areas), Stevens Pass (one page of two paintings, two panels; a symbol farther from its name on the larger-scale panel: `SYMBOL_REACH` per panel), Sun Valley (recipe D on two image-only panels; the least difficult way down's dots the cat tracks' lines, `WAY_DOWN_WIDTH`), Grand Targhee (each name in a gap of its line) | Sunday River, Park City; Alta or Arapahoe Basin for rounded symbols |
| lines as filled outlines, names as outlined glyphs | rasterise the outlines and thin them to centre lines (Copper Mountain), or read each outline's centre line from its path (`pdf_outline_lines.py`, Heavenly's method); `pdf_glyphs.py` | Copper Mountain, Heavenly (its newest names as text), Mt. Bachelor, Northstar (white names haloed in the line's colour: the halo is the colour, and is dropped from the lines; one united outline for the runs that meet, cut at each junction), Crested Butte (dashed black runs a fill per dash, linked; the boundary's dots never chained; its extreme terrain and an inset of numbered runs markers), Big White (whole lines under their names; lines that curl or close on themselves: `--caps`, `--rings`) | Mt. Bachelor; Big White for lines under their names; Northstar for united outlines; Crested Butte for dashed lines |
| vector strokes, names you can't extract | numbered tiles named by parallel AI readers (Part 4) | Stowe, Okemo, Sugarbush | Okemo, Sugarbush |
| a painting with no lines, names as text | every run traced along its painted cut by trace readers (Part 4) | Jay Peak | Jay Peak |
| only raster images, but an interactive map whose SVG draws the same artwork (Alterra's resorts-interactive.com) | `vicomap.py parse --detail`: its lines, letters and symbols grouped by trail; registered on the image, each line routed onto the image's own line, named by its group (`GROUPED`); the print's redrawn spots traced (`trace_ink.py`) | Steamboat, Solitude (its PDF one flattened image; the lines lie on the print's within a pixel: kept as they are, not routed; the runs rated by their colour, `COLOR_SYMBOL`), Snowshoe (the print's inset registered apart, `WT_AFFINE`; the parks and glades in no group, `EXTRA`), Loon (an image whose painting draws no lines, each run a cut through the trees: the lines kept as they are, Solitude's `prepare.py` with `ROUTE` off; the symbols are the interactive map's own fills, equal-sided, `symbol_shape()`), Boyne Mountain (a small resort of another owner with such a map: look for the link on any resort's map page) | Steamboat |
| a PDF with names as text and symbols as fills over a painting, but no trail lines drawn; an interactive map of the same painting | `vicomap.py parse`: its lines, registered on the painting and kept as they are (nothing printed to route them onto), named by their group (`GROUPED`); `pdf_labels.py` names spelled as the groups; symbols from the fills by colour | Mammoth (two panels, two interactive maps) | Mammoth |
| only raster images | `raster_lines.py` + `raster_symbols.py` (or `lineDetector.mjs`; or `ink_lines.py` where lines stand clear of names and symbols, as on Cannon's and Red Lodge's; Silver Mountain's `far` for lines 2 px wide, Sunrise Park's `STUB` for very short ones), pieces named on review tiles or by readers | Vail (three panels), Killington's 2025-26 map | Vail |
| only images, runs painted as slopes with no line (names along them), and an interactive map whose SVG groups each run's letters and symbol | the groups' letters and symbols registered on the print (`register_pages.py --ref`), what they lack read on crops (`names.py`); each run's overlay the stretch along its printed name (`LABEL_LINE`), the few drawn lines routed on the print | Schweitzer (two panels) | Schweitzer; Heavenly for a map whose runs have no line |
| only images, one print drawing each run's line and the others painting runs with no line, and an interactive map per panel whose groups hold each run's symbols and an older line (no letters) | each SVG registered on its print (`register_pages.py --ref`), the groups' symbols placed on it, a label at each; where the print draws lines, its own (colour masks, `raster_lines.py`'s clean and skeleton pieces; the black kept only near an interactive-map black line, the trees left out), named by the symbol at each run's top; where it draws none, the groups' lines as they are (Mammoth's), with the stretch along the printed name (`LABEL_LINE`) for a run in no group or with a stub of a line; what the groups lack read on crops (`names.py`) | Big Bear (three panels: Snow Summit drawn, Bear Mountain and Snow Valley painted) | Big Bear; Mammoth, Schweitzer |
| only small web JPEGs, lines blurred into the painting or in casings; or one good image whose lines are too thin and faint for detection | the map read on zoomed crops: each name, its symbol, its run's line as waypoints (`names.py`), each line routed along the painted one (`route_trace.py`), the pieces named by the reading (`GROUPED`) | Jackson Hole (one PNG, rated by the names' colours), Snowbird (one JPEG, its PDF the same image); Whitefish Mountain's until its 2026-27 PDFs | Snowbird; Jackson Hole for a map rated by colour |

- **A low-resolution painting under good vectors:** `matte_pdf_layer.py` mattes the PDF's vector layer over a
  sharper copy of the painting (Breckenridge, from Vail Resorts' image CDN), a sharper image of the whole map
  (Keystone), or a smooth upscale of the embedded painting (Copper Mountain, Sugarloaf, Smugglers' Notch; Park City
  with `--resample`), or the same painting embedded sharper in an older PDF (Crested Butte, `--replace`: compare the
  two blurred first, so a repainted area is not swapped in), or the parts of a sharper flat map nothing was printed on (Saddleback's `painting.py`). A sharper image of the whole map is flattened: it already shows the PDF's translucent layers
  (washes, Multiply bands, slow zones), so leave them to it (`--flattened`; Breckenridge's `matte.py` does the same).
- **This season's PDF has flattened lines or outlined names, an older one has them live:** skimap.org keeps past
  exports of the same artwork. Register the two pages (`register_pages.py`), check that every old name lands on the
  same name in this season's map and that this season prints no other, then take the strokes, text and symbols
  from the old export (Wildcat). Where the current map is only an image, the same works against the image: find
  every place it differs from the old page, leave out what it no longer prints and trace what it prints anew
  (Heavenly until 2026-27; Beaver Creek in 2025-26, when its site had only its CDN image, from skimap.org's 2023 export; Mount Snow, from two
  exports: one PDF's lines, another's names as text).
- **Ask for the layered file:** a resort's own Illustrator or PDF export with live layers removes most of the
  work (Killington's metadata shows a flattened Illustrator file).

## Recipes, map type by map type

The table above names the route; this is how to run it. Every recipe ends the same way (Part 1, steps 8-12:
build, audit every overlay, register, verify, commit), and every one starts with the same hour of triage.

### Triage: the first hour, whatever the map

1. **Get every source there is**, each into `work/<id>/` with its SHA-256 noted: the resort's PDF
   (`find_source.cjs links <trail-map page> 'pdf|map'`; `fetch_pdf.cjs` where the site refuses curl), the image the
   site itself shows (Vail Resorts' scene7: `?req=imageprops` gives its full size), and skimap.org's editions
   (`skimap.py search <name>`, `maps <area>`, `probe <area>`: the current one may be the same file, and an older
   one may have live layers the current one lacks).
2. **Read the legend first**, on a crop of the map: what colour is each rating, what are lifts, roads, catwalks,
   the boundary, closures, parks, glades, slow zones; what symbol goes with each rating; how a name sits on its
   line (in a gap of it, beside it, on a label box, in a key). Write it down: every later setting comes from it.
3. **Tally the PDF:** `pdf_inspect.py map.pdf --out work/<id>/inspect` (images with their resolution, strokes by
   colour and width, fills by colour, text spans by font), then `pdf_classes.py` on the colours the legend
   named, each class drawn alone. Find the legend's colours in the tally yourself: the trail strokes are often
   not the most common ones (Hunter's painting is 246,000 vector drawings; its 0.38 pt trail lines are buried
   among them).
4. **Recognise the type** from what the tally shows:

| the tally shows | the type | recipe |
|---|---|---|
| strokes in the legend's trail colours, at one or two widths, and text spans in a name font | strokes and text | A |
| those strokes, few or no text spans, thousands of small fills in the name colours | strokes and outlined glyphs | B |
| no trail-coloured strokes, but long thin fills in the trail colours (and glyph fills) | filled-outline lines | C |
| this season's PDF flattened or outlined, an older edition (skimap.org) with live layers of the same artwork | an older export registered | D, then A to C |
| trail strokes, but the names are paint (in the raster) or glyph reading fails | names you can't extract | E |
| names (text or glyphs) and symbols, no trail lines at all: runs are painted cuts | no drawn lines | F |
| one big image and nothing else (or no PDF: only a CDN image) | raster only | G |

   A map can mix types (Sunday River: glyph names plus a few text names; Sugarloaf: a raster inset in a vector
   map; Park City: a redrawn inset at another scale): run each part by its own recipe and join them in
   `prepare.py`.
5. **Choose the map image** before anything is numbered (the pieces are on its grid): the page rendered as it is
   if its painting's own resolution (`pdf_inspect.py`'s dpi / 72 = px per pt) is near the scale you render at; else `matte_pdf_layer.py` over a sharper copy (a CDN copy
   of the whole map is flattened: `--flattened`), or over a smooth upscale (`--resample`). Check a matte with
   `matte_check.py`.
6. **Get the trail report** (`tools/trailmap/reports/README.md`) into `tools/trailmap/resorts/<id>/report.json`;
   in October use a Common Crawl capture from the season.

### A. Strokes and text (start from Hunter Mountain; Big Sky for several PDFs)

1. `mkdir tools/trailmap/resorts/<id>` and copy Hunter's `regen.sh`, `resort.py`, `decisions.py` (empty its lists),
   `header.txt`. In `regen.sh`: the source URL and SHA-256, the clip (the painting, without logo bands and
   panels), the scale (map px per pt: 2 to 5, for a map 4,000-5,000 px wide), each trail colour and the stroke widths that are trails and not
   lifts or roads (`--min-width`/`--max-width`), `--exclude` boxes for the legend and panels printed on the map,
   `--min-length 0.8` (the default 4 pt drops lead-in stubs), `--append` passes for odd classes (a rating drawn in
   pure black, at another width, `--filled`, `--outlined`; dashed access routes left out with `--solid`).
2. Run `regen.sh` once and look at the pieces over the map before naming anything: `region_audit.py` or
   `grid_crop.py --pieces work/<id>/pieces.json`. Every drawn trail line should be pieces; nothing else should be.
3. Names: `pdf_labels.py map.pdf --out printed.json`; in `resort.py`, `is_name(label)` keeps the name font and
   size. Count the names against the legend's or the report's count. A font with no Unicode map reads as `{N}`:
   `--glyph N=char` (Winter Park).
4. Symbols: `pdf_symbols.py --circle <green> --square <blue> --diamond <black>` (`--rounded` for rounded corners,
   `--max-size` / `--max-diamond` / `--max-square` for this map's sizes); check them on `symbol_audit.py --mode diamonds`
   later.
5. `python3 tools/trailmap/pdf_resort.py <id> build`: the automatic match; `names.json` marks undecided pieces `?`.
   Settle each on a zoomed crop (`pieces.py info / pair`, `grid_crop.py --names work/<id>/names.json`, `pieces.py
   seq` for the drawing order, `osm_check.py check` for which run a line follows past a junction) and record it:
   `pdf_resort.py <id> add "what the crop showed" x,y=NAME` (a point on the piece, so it survives re-extraction),
   `x,y=-:"why"` for a line that is no trail. Cut one line carrying two runs with `CUTS`; draw a stretch the map
   draws but the extraction can't (`snap_trace.py`) with `TRACED`.
6. Tune `resort.py` by what the crops show (the table below), rebuild, repeat until nothing is `?`.
7. Then build, audit and register (Part 1, steps 8-12).

### B. Strokes and outlined glyphs (start from Sunday River or Park City; Keystone was the first)

As A, but the names come from `pdf_glyphs.py`, in four passes:
1. `collect map.pdf --out glyphs.json --color <name colour> ...` (every name colour, the zone colours too;
   `--exclude` the legend and bars). It keeps the last drawn glyph at each spot (recoloured names sit over last
   season's colour).
2. `sheet` draws each unread shape upright and numbered; read the sheet and record it: `read 12=a 13=e ...` into
   the resort's `letters.json`. Letters are keyed by shape, so another map in the same font reuses them (copy the
   file first). Read everything; shapes left unread should only be symbols, icons and arrows.
3. `labels --letters letters.json --square <blue> --diamond <black> --circle <green> --out labels.json`, with this
   font's quirks: `--space` for word gaps in a condensed font, `--turned nu` (or `WM`) and `--turned-hole 69` (or
   `dp`) for letters that are one shape turned over, `--rect-squares`, `--rounded`, `--even`, `--double-dist` (a double
   diamond with a gap), `--overlapped-doubles` (two diamonds overlapping in one fill), `--circle-curves`, `--reorder` (glyphs drawn out of turn), `--single <colour>` (one-digit
   keys).
4. Print every label next to its crop and correct what's wrong (`JOIN` for names on two lines, `DROP`, `RENAME`,
   `SPLIT` for two names read as one run); a few names may be real text: merge `pdf_labels.py`'s (Sunday River).
   Then A's steps 5-7.

Watch for: false double diamonds (a diamond drawn twice: Whistler Blackcomb), labels hidden under a later one or
outside their clip (last season's names left in the file: drop them), names on label boxes over their line
(`MATCH_ENDS = False`).

### C. Lines drawn as filled outlines (start from Mt. Bachelor, or Purgatory where each line stops at its name; Copper Mountain skeletonises instead)

1. Lines: read each outline's centre line from its path (`pdf_outline_lines.py`, Heavenly's method: split the
   outline at its two farthest-apart points, pair each point of one side with the nearest of the other; chain a
   dashed line's outlines in drawing order; skip arrowheads, two curves and a notch; skeletonise an outline with
   more area than one line of its length, or one that reads wide but whose mean width is a line's: lines meeting
   at a junction drawn as one outline). Or rasterise each outline at 6 px/pt and thin it (Copper's `lines.py`: Zhang-Suen, no
   diagonal steps a 4-neighbour path already joins, spurs under 2.5 pt pruned). Names' letters are outlines too:
   leave out the fills `pdf_glyphs.py` reads as letters (`--glyphs`, `--letters`: an I or a hyphen in a run's
   colour is as thin as its line), and take a dark outline as a line only if it is long (`--dark-min`). Then
   check that every outline in a run's colour is covered by a piece, a letter or a symbol (Mt. Bachelor's
   `checks/missed.py`). A dashed line drawn one fill per dash, in no order: `--linked` joins the dashes whose ends
   face each other; dots of a boundary in a run's colour, many to a fill: `--undashed` keeps them from being chained
   into a line (Crested Butte, both in its black).
2. Names and symbols: B's `pdf_glyphs.py` passes. A cluster of names may be drawn grouped by shape (every G of
   the cluster, then every R...): `labels` then makes fragments of them (Mt. Bachelor's beginner area). Drop the
   fragments (`DROP`), place each name by hand where it is printed (`EXTRA`, in the report's spelling) and give
   it the symbol printed by it (`SYMBOL_OF`).
3. Then A's steps 5-7. Expect more pieces to settle on crops: centre lines fork at junctions.

A map whose every line stops at its run's name and goes on after it, whether outlines (Purgatory) or strokes (Ski Santa Fe, Apex, Powderhorn):
don't match names to pieces. Number the lines on tiles (`line_tiles.py`), read each run's own from the top down into a
`names.py`, and let `join_names.py` draw them on through the letters. The same reading does where the lines run whole under the names (Bogus Basin, Wolf Creek):
each run is then one line, or a few to be joined.

### D. An older export registered on this season's map (Wildcat, Heavenly until 2026-27, Mount Snow, Stratton, Sun Valley, Gore, Loveland, Marmot Basin, Homewood, Ski Santa Fe, Angel Fire, Apex, Attitash; Deer Valley's web export on its print)

When this season's PDF is flattened, outlined or missing but an older export of the same artwork has live layers:
1. `register_pages.py --pdf old.pdf --page 0 --image this_season.png [--box ...]`: the affine (SIFT, RANSAC); keep
   it in `resort.py` (`AFFINE`) so a rebuild doesn't depend on feature matching. Expect a median residual well
   under 1 px; more means another artwork.
2. Find every difference: warp the old page onto the image and compare region by region; check each old label
   and piece against the image's ink. Record what this season no longer prints (`GONE`, leave it out) and what it
   prints anew (`EXTRA`, and `TRACED` for a moved label's stretch).
3. Extract from the old export with recipe A, B or C, on the image's grid.

The newer edition may be the flattened one and the vectors another export (Deer Valley: the web map's strokes and
glyphs on the print, `ink_check.py` for the lines that lie on none of its ink and its ink on no line, the print's own
additions traced). Read the names on the image the app shows: it is what a skier compares with (Deer Valley's print
swaps three pairs of names its interactive map still has the old way round).

Two older exports can each give what the other lacks (Mount Snow: the 2023-24 PDF's strokes for the lines, its
names outlined; the 2024-25 uphill-access map's live text for the names, some of its lines clipped away): register
both on the image and carry the second's points through the image onto the first's page (`prepare.py`'s
`to_page`). An inset at another scale gets its own affine (`--clip` to the inset; a clip reaching past the page's
edge is cut to it, as the page renders only inside its box).

An export five seasons older (Stratton: the 2020-21 PDF on the 2025-26 flattened one) still registers to 0.14 px, but
the vector layer has changed in places: render the old page on the new grid and diff it (`tools/archive/stratton/`:
`editions_diff.py`, `diff_tiles.py`), score every old label, stroke and symbol on the new image (`find_labels.py`,
`check_objects.py`: the share of its own pixels the new image still shows in its colour), and look for the new
image's run-coloured pixels the old page has none of (`new_lines.py`). Then, in `resort.py`, what is gone (`GONE`),
moved or shortened (`MOVED`: the old label's characters spaced along the new label's line), new (`NEW_LABELS`,
`NEW_SYMBOLS`); in `decisions.py`, the old strokes no longer drawn (`UNNAMED`) and the lines drawn anew (`TRACED`,
`trace_ink.py` along the line's colour). A line that runs past the new image's edge is trimmed to it (`TRIMS`).

When this season's image is small and the old page sharp (Loveland: 1920 px against vectors), make the map from both: the
old page rendered in the image's frame, its colours fitted to the image's (a cubic in r, g, b on the pixels the two agree
on), and the image's own pixels laid over it wherever they differ (`resorts/loveland/prepare.py`). Look at every such region
side by side: they are the list of what the season changed.

An export may hold the painting as an image of its own, without lines, names or symbols (Gore, 2022-23). Take it out
too: on it a run painted as a white slope with no line can be traced down its middle (`slope_trace.py`, a few points
read on crops per run), where names and lift lines on the finished map would push the path aside.

### E. Names you can't extract (start from Okemo; Sugarbush)

Try B first: Okemo's outlined names went to readers only because `pdf_glyphs.py` didn't exist yet. When the
names really are paint:
1. The pieces as in A step 1 (or G for a raster).
2. `render_tiles.py --image map.png --polylines linePolylines.json --out work/<id>/tiles`, then the readers
   workflow (the user opts in: "use a workflow"), with `prompts/0-new-map.md` and an args file like
   `tools/trailmap/runs/stowe-readers.json` (the legend from triage step 2; tiles grouped by column).
3. `seed_roster.py` builds `trails.ts` from the readers' labels; `split_pieces.py` cuts their `SPLIT`s;
   `aggregate_readings.py --labels` writes the proposals and auto-accepts the unanimous ones; the trace pass
   (`prompts/4-trace.md`) takes the rest; `traces_to_reviews.py` (Part 4, "Naming pieces with parallel AI
   readers" and "Auto-accept the easy ones, trace the hard ones").
4. A person's review on the Trail Check page, or Claude's crop audit of every overlay.
5. Keep every reading in `tools/trailmap/resorts/<id>/readings/` and rebuild from them (Okemo's `regen.sh`):
   readers aren't deterministic, their saved answers are.

### F. No drawn lines (Jay Peak)

1. Names and symbols from the PDF (text: `pdf_labels.py`; glyphs: B), the trail list from them (`seed_roster.py`).
2. Every run traced along its painted cut by trace readers (`prompts/4-trace.md`, groups of 5-10 trails), each
   trace checked on a zoomed crop; a name with no cut is a marker at its label.
3. Save the traces in `readings/` and rebuild from them in the order they arrived (`TRACE_ORDER`).

### G. Raster only (start from Vail; Killington's detector for a flattened PDF raster)

1. The largest copy there is (Vail Resorts' scene7 at full size, `?fmt=png-alpha&wid=<width>&qlt=100`; a PDF's
   embedded raster with `extract_pdf_image.py`, not the website's JPEG).
2. Lines: `raster_lines.py` with a strict colour mask per rating from the legend, `--exclude` for panels and
   logos, `--k` scaling the mark sizes to the map's; symbols: `raster_symbols.py`. Look at the pieces on crops and
   tune against points you label, not a pixel score.
3. Name the pieces on review tiles (`grid_crop.py`) and record every decision as a point on the map (Vail's
   `decisions.py`, `add.py`), never a piece id: re-tuning the detector renumbers every piece. Stretches the
   detector breaks (dashes through slow zones, a name printed in the line) are traced with `snap_trace.py`.
4. **When the only copy is a small web JPEG** (Whitefish's until 2026-27: 1600 px wide, no PDF, no interactive map), the detector
   finds part of the lines at best: the JPEG blurs thin lines into the painting, and lines drawn in a casing keep
   only a pixel of their colour. Read the map instead, on 2x zoomed grid crops of a 2x upscale: every name as
   printed with its label's middle, its symbol, and its run's line as a few waypoints (its start, its end, a point
   past each junction where it could take another line) in a `names.py`; route each line along the painted one
   between them (`route_trace.py`, the casings made cheap too), one named piece per line (`GROUPED`); a name with
   no line is a marker at its label. Audit every overlay on crops: a route that strays onto a neighbouring line
   needs a waypoint where it left.
5. **The same for a good image whose lines are too faint** (Jackson Hole: a lossless 3000 px PNG, but each run a
   1-2 px line that blends into the snow, its name solid in the same colour). The masks find the letters and only
   stretches of the lines (`raster_lines.py` traced a third of the runs), so read the map as in step 4, at 1x with
   3x zooms for the waypoints. Give each line its label's first and last letters as waypoints (the name sits in a gap
   of it): `prepare.py` crosses the label straight instead of routing through the letters, which zigzags. Snap
   each label onto its letters (the letter-sized parts of its colour's mask near the line through its points),
   keeping the reading where the snap would run past its ends or zigzag; a label kept as read is spread into
   letter-spaced points (`pdf_resort.py` pushes a stretch's ends out by most of the spacing between its label's
   points). Where a route still strays (a line beside another label, the trees' shadows), give the line's points
   as they are (`'as read'`).

### `resort.py` settings, by what the crops show

`pdf_resort.py` reads these from a resort's (or panel's) `resort.py`; Hunter's holds the basic ones.

| what the map does | setting | as at |
|---|---|---|
| names in a gap of their line, symbol at one end (the default) | `SYMBOL_REACH`, `END_REACH`, `ALONG` (pt) | Hunter |
| names on their line (label boxes over it), no gap | `MATCH_ENDS = False`, a larger `ALONG` | Sunday River, Wildcat |
| a gap in the print, but the stroke runs on whole under the name (its white halo hides it: a piece's points lie inside the name's box) | `MATCH_ENDS = False` with `ALONG_FIRST`, `ALONG_NEAREST`, `ALONG_SHORT` and `SYMBOL_ON_LINE`: the line under the letters is the name's; matching by line ends here names a run after its neighbour. Add `WHOLE_LINES` so `trails:apply` joins only ends that touch: it otherwise bridges the tops of two branches | Sun Peaks, Banff Sunshine |
| symbols holding the run's number, some beside another run's name | `symbols.json` with each symbol's `group` (the number looked up in the map's key) and `GROUPED = True`: a symbol rates its own run, not the nearest name | Banff Sunshine |
| overlays a constant step off the lines, or every line and name listed twice: the page places its artwork twice, each time cropped to another part, and the PDF lists both in full | `--seq A,B` (`extract_pdf_vectors.py`, `pdf_glyphs.py collect`) and the labels' `seq`: each panel from its own placing. Test it: line points against the render's colour | Mont-Tremblant |
| runs painted as white slopes between trees, with no line, and the painting to be had without its overprint | `slope_trace.py` down each slope from a few points; the paths go in as pieces with their run's `name` and `GROUPED = True`; a slope as wide as it is long takes the points themselves | Gore, Saddleback |
| names printed beside their line as well as in gaps | `NO_STRETCH_BESIDE = True` | Park City, Big Sky |
| names between parallel lines | `ALONG_NEAREST = True` | Sunday River's inset |
| the name's own line is the one it runs along, symbol at one end | `ALONG_FIRST = True` | Big Sky, Heavenly |
| names of two or three characters (T2, OZ) | `ALONG_SHORT = True` | Sunday River |
| names on two or more lines | `JOIN`, `JOIN_GAP`, `TWO_LINE` | Hunter, Smugglers' Notch |
| two names read as one run of glyphs | `SPLIT` | Whistler Blackcomb |
| text in the name style that isn't a trail; a misprint | `DROP`; `RENAME` | most |
| a name printed some other way (a sign, another font) or only as a symbol | `EXTRA` | Big Sky (PB & J Way) |
| the same name for two runs | `RENAME_AT` (by where it is printed), `DISPLAY` | Whistler Blackcomb, Big Sky |
| the map prints capitals: the report's spellings | `NAMES` (from `report.json`), `DISPLAY` | Big Sky, Heavenly |
| names in their own case | `AS_PRINTED = True` | Smugglers' Notch |
| a symbol off its name's line ends, or out of reach | `SYMBOL_OF`; `SYMBOL_CENTRE = True` (above or below the middle) | Park City; Sunday River |
| a symbol beside its line, not on it | `SYMBOL_OFF_LINE` | Wildcat |
| each run's symbol on its line partway along it, the name beside: the piece under a named symbol takes the name | `SYMBOL_ON_LINE` | Beaver Creek |
| symbols and names along the run, not at its start | `CUT_AT_SYMBOLS = False` and `CUTS` by hand | Wildcat |
| symbols with no name (tree areas) | `LOOSE_SYMBOLS` (what they are) | Wildcat |
| a misread symbol, or one a later edition changed | `SYMBOL_FIX` | Sugarloaf |
| a run renamed since the last edition | `KEEP_ID` (its new name → the id it had) | Buttermilk |
| the rating is the label's colour, not a symbol | `COLOR_SYMBOL` | Smugglers' Notch |
| names with no symbol, or two | `DEFAULT_SYMBOL`, `RATING` | Heavenly's canyons, Smugglers' Notch |
| numbered circles referring to a key | `KEY`, `ON_CIRCLE` | Sugarloaf |
| a leader from a name box to its line | `ON_CIRCLE` (the leader's far end) | Smugglers' Notch |
| glades: names that don't say so; a "glades" that isn't one; glades drawn as their own line style | `GLADES`; `NOT_GLADES`; `GLADE_LINES` | Whistler Blackcomb |
| parks; names with no line | `PARKS`; `NO_LINE` (a marker, with why) | Hunter |
| the whole label is the run's line; no stretch along a name (or one label of it: `(name, (x, y))`) | `LABEL_LINE`; `NO_STRETCH` | Hunter, Heavenly, Beaver Creek |
| areas | `AREAS`, `area(c)`, `AREA_OF` (from the report) | Big Sky |
| several panels | `PANELS` here, a `panels/<panel>/resort.py` each | Whistler Blackcomb |
| an older export on this season's image | `AFFINE`, `GONE` | Mount Snow, Stratton |

`decisions.py` holds what the crops settled: `CHECKED` (a point on the piece → its name), `UNNAMED` (→ why it is no
trail), `CUTS`, `TRACED` and `TRIMS` (a line drawn on under another stops where it meets it).

### Map types not met yet

What the tools would do, untried:
- **An interactive web map** (map tiles, Mapbox or Leaflet): find its tile or data requests
  (`reports/fetch_page.cjs` saves every response). Vector tiles or GeoJSON with run names are the best source
  there is: lines and names exact. Then draw the overlays on a render of the same data, or register the data on
  the printed map (`register_pages.py`'s method with control points). Raster tiles at the top zoom, stitched,
  are recipe G. (Met three times: Deer Valley's resorts-interactive.com map is the printed map's strokes again in an SVG
  grouped by trail name, `vicomap.py`, a check there; Steamboat's, the same kind, is its vector source; Mammoth's
  two give the lines its printed map doesn't draw: Part 3, "Deer Valley", "Steamboat" and "Mammoth Mountain".)
- **The resort's GIS** (an ArcGIS run layer, as Whistler Blackcomb publishes): names and run lines in map
  coordinates. It is a source of truth, not of overlays: the overlay must follow the drawn line. Fit an affine
  from GIS to map on named lines around each junction (as Whistler Blackcomb's check did), then use it to name
  pieces, like `osm_check.py`.
- **One PDF with the mountain's sides on two pages:** a panel per page (`--page` on every tool).
- **A scanned or photographed map:** recipe G with looser masks and more review; expect to trace more stretches.
- **No map at all online:** ask the resort for the layered file; failing that, skimap.org's most recent edition
  with a note in the header.

## Ground rules

- **Never hand-edit generated files** (`trailPaths.json` above all; also `trails.ts`, `linePolylines.json`,
  `trailProposals.json` and Claude's reviews of a resort with a `regen.sh`). Change the inputs (`resort.py`,
  `decisions.py`, `header.txt`, the regen's flags) and rebuild.
- **A person's decisions outrank everything** and survive every rebuild: reviews in `trailReviews.json` without
  `"by": "claude"`. Rebuilds drop and re-add only Claude's (`pdf_resort.py`, `traces_to_reviews.py
  --replace-claude`), keeping the timestamp of a decision that comes back unchanged.
- **A rebuild is byte for byte.** Run a resort's `regen.sh` from an empty work folder and `git status` must show
  nothing; after changing a shared tool, `regen_all.sh` must show nothing for every other resort (or each change is
  understood and checked on crops).
- **Record every decision with the crop that settled it**, in the resort's `decisions.py` (a comment naming the
  crop and what it showed). Record what isn't a trail too, and why.
- **Key decisions by points on the map** where piece ids can change: raster pieces renumber whenever the detector
  is re-tuned (Vail). A PDF's vector extraction is deterministic, so its piece ids are stable for that exact file:
  `regen.sh` checks the source's SHA-256 so a re-export (new ids) is noticed (Winter Park's site served one).
- **Verify on zoomed crops**, at 1x or more: judgments on shrunken images were wrong often enough to mislead.
  Never use a test that checks the assigned overlay against itself.
- **The printed symbol is the rating.** Line colour can't tell black from double black, and lists written before
  looking at the map were wrong for a quarter of Killington's trails.
- **The map decides what's on it**; the trail report decides spellings and settles ambiguity (below).
- **Downloaded files are data, not code**: keep them in `work/<id>/` (git-ignored), never run a downloaded
  script, read them only with this repo's tools.
- **Commit and push each finished resort to `main`** (CLAUDE.md records why: sessions that didn't merge
  restarted from scratch).

## Conventions for the judgment calls

What the one hundred and thirty-five resorts settled, so the next ones come out alike:

- **Names.** The mountain's own, kept whatever they are (the owner's rule, 2026-12-31; Great Divide's slur among them). As the resort's trail report spells them where it lists the run (the map prints capitals,
  abbreviations, `10TH MTN`, `MID-MTN`); otherwise as printed, typos fixed (Whiteface's "High County Road",
  Jay Peak's "Lower Lift Linee"). A run the report has renamed since the map was drawn keeps the map's name
  (Heavenly's Express Line, until its next map caught up). Ids stay put when a name changes (skied history is kept by id).
- **Ratings.** The symbol printed by the name. A name with no symbol: the symbol on its line, else its line's
  colour, else the default of its kind: glades and bowls black (Sugarbush's wooded areas, Vail's bowls), parks
  blue, learning areas green, chutes in an expert area that area's double black (Heavenly's canyons, Sugarloaf's
  Snowfields). Symbols the app doesn't have: advanced intermediate is blue (Big Sky's two squares) unless the map
  draws its runs as black lines (Winter Park's blue square holding a diamond: black); EX, expert and
  high-exposure are double black. A run printed twice with two ratings: the report's rating, else the majority,
  the harder on a tie. Where the map's symbol and the report differ, the map's is kept and the difference noted
  in the resort's header (Whistler Blackcomb's Big Easy). A map that prints no symbols but
  sets each name on a pill in its run's colour: the pill's colour, double black where the legend marks the expert
  runs another way (Snowmass: a yellow-cased line, an EX mark by the name).
- **What is a trail.** Every run the map names. Bowls, faces, chutes, glades, parks, learning and kids' areas are
  trails too, as markers at their names when the map draws no line for them. Lines the map doesn't name (links,
  run-outs, access roads, traverses with no label) have no overlay, recorded in `UNNAMED` with why. Names the
  report lists but this map doesn't print are left out (and listed in the header). A run printed only in an inset
  the resort doesn't publish is left out (Palisades Tahoe).
- **One line, two runs:** where one stroke carries an upper and a lower run (the second's name or symbol printed
  partway), cut it where the second starts (`CUTS`). **One run, two parts:** a run the report splits into upper
  and lower but the map prints once is one trail (Heavenly's 2024-25 map; its 2026-27 one prints both parts: two
  trails, the upper keeping the id). **One name, two runs:** printed twice with two
  symbols, two trails as the report lists them (Whistler Blackcomb's Seppo's); printed twice with the same symbol,
  one (Greenline). **The same name on two mountains:** two trails, shown alike (Expressway, Rock Garden).
- **A route drawn over the runs** (Sun Valley's "least difficult way down", a line of dots): no trail itself, but
  where a cat track has no line of its own and the dots run under its name, the dots are its line, cut between
  the names they pass.
- **Names printed in a gap of their own line** get a stretch along the name's characters, so the overlay runs
  through the label; not a name printed beside its line, and never a name on two lines (it would zigzag: give it
  a traced stretch instead, or a marker if it has no line).
- **Areas** are the trail report's (mountains, sides, lift pods), each with its highest printed elevation; a map
  in several panels doesn't make the panels areas unless they are (Vail's are).
- **Panels and insets.** An inset that draws terrain the main map leaves out is a panel of its own (Whistler
  Blackcomb's Symphony and Glacier); an inset that repeats the main map at another scale is left out, or kept as a
  panel when it shows runs the main map can't (Heavenly's Top of Gondola). A trail drawn on two panels gets an
  overlay on each.

## The sources of truth, and their limits

| source | good for | not good for |
|---|---|---|
| the map itself | what's on this map: every line, name, symbol | spellings (capitals, abbreviations), which run a shared line belongs to |
| the trail report (`tools/trailmap/reports/`) | names, ratings, areas; which names are runs | where a run goes; runs it lists that this map doesn't print |
| the PDF's drawing order (`pieces.py seq`) | an artwork draws one run's strokes one after another: a piece drawn among another run's strokes is suspect | proof: it is off by one at group boundaries (Winter Park) |
| OpenStreetMap's runs (`osm_check.py`) | which line a run follows past a junction, where it starts and ends (one-way runs) | runs side by side (the local fit can't tell them apart; `topo`, which runs each one leaves, crosses and ends on, still does); names OSM spells its own way |
| the resort's GIS (Whistler Blackcomb's ArcGIS layer) | where two runs meet, names of links the map doesn't name | the map's own geometry (another projection) |
| an older edition of the map | what the artwork used to print, navigation hints ("Comet, then the Von Schmidt traverse") | anything changed since |

Each settles a question only together with a crop of the map: a decision says what the crop showed.

## A new season's map

1. Download the new edition (the URL pattern usually just changes its date; Vail Resorts' sites moved this season to
   `/-/aemasset/digital-experience-assets-library/{destination-resorts,regional-west-resorts,regional-east-resorts}/<resort>/mountain-operations/winter-2026-2027/<date>_<XX>_winter-trail_map_001.pdf`,
   and a file can be there weeks before the page links it: `find_source.cjs dates`) and compare it with the app's image:
   `editions_diff.py --old public/maps/<x>.jpg --new <file> --paths <trailPaths.json>` registers the two and draws every
   place they differ side by side, with the trails it touches. Read every sheet. The place it finds can be small (a run
   added, a name moved), and a map with no difference is the same map: say so in `regen.sh` and stop.
2. **Only re-encoded** (the site serves the same picture in other bytes, so the SHA-256 stops the rebuild): run
   `FORCE=1 regen.sh`, then `moved_overlays.py` for how far each overlay moved, old and new side by side. Names and lines
   from vectors don't move. Lines routed or detected on the image do, by a few px, and some go wrong (Steamboat's Big
   Foot became a stub). If all are as good as before, take the new data and SHA-256 (Schweitzer, Crystal Mountain's
   Northway); if not, keep building from the file the app has, where `public/maps` holds the resort's own bytes
   (Steamboat).
3. **Same artwork, small changes** (a renamed run, a new road): for a PDF, `pieces_diff.py` on the two editions' pieces
   says which lines are the same, gone or new, and `two_editions.py` shows a place in both. Put the recorded points onto the new image by the affine
   `editions_diff.py` prints (`convert_points.py` rewrites them in `resort.py`, `decisions.py` or `names.py`; `--box` where
   only one view of the map moved: Snowbird's front side), register an interactive map again (`register_pages.py --ref`), run `regen.sh`, see what
   the matcher reports (undecided pieces, names that matched nothing), add or adjust decisions for what changed, update
   the URL and SHA-256. `moved_overlays.py --affine ...` then lists what moved beyond the image's own change. Cases with a way of their own:
   - **Lines routed on an image, and only the image changed:** carry the routes already checked over instead of routing
     them again (`carry_routes.py`, from the last commit's `pieces.json`; `--except` the redrawn runs): a palette sees
     another compression's thin lines differently and routes stray (Jackson Hole's WebP).
   - **This season's PDF flattened, last season's with vectors:** the image from the new one, the lines and names from
     the old one if the new redraws none (Sugarloaf; Gore and Stratton with exports some years older: recipe D).
      - **The page moved or scaled** (Keystone's margin grew 24 pt, Beaver Creek's page shifted 2 pt, Winter Park's is drawn 0.777% larger, Vail's images are cut to other frames): put the new edition back on the old one's frame before anything else (`align.py` in those folders, or the clip in `resort.py`), and every recorded point, threshold and clip holds.
   - **Flattened this season, with lines redrawn** (Mt. Hood Meadows): the old PDF registered on the new image gives the lines it kept; the redrawn ones are routed on the image (`prepare.py`: `redrawn()`, centred on the painted line).
   - **A run renamed:** `KEEP_ID = {"New Name": 'old-id'}` in `resort.py`, so people's marks and votes stay with it
     (Buttermilk's Alex's Alley, before Jacob's Ladder).
   What went wrong on the 2026-27 maps, to look for: a line colour that rounds to another key (0.896 before, 0.894 now), so
   a whole style is missed (Whistler's every black line and name: compare the counts of pieces, names and symbols with the last edition's first); a decision's point exactly on a junction, now nearest to the other line; a name's text object
   set backwards (`RENAME` it); a sponsor's logo in the lines' colours; one path drawn twice, solid and faded (compare
   lines by distance, not by vertices); lines running on hidden past an inset's frame; signs faded where an area is closed, read as no names (`EXTRA`); names turned into outlines (take last season's text: Big Sky's South Face, Breckenridge); a name drawn once more in white as its halo (skip white: Winter Park); outlined letters taken for symbols; a new inset or sign giving extra pieces; a painting embedded at a lower resolution than last season's (put the old one back: Winter Park's `align.py`, Northstar's tiles, Crested Butte), or under another `--xref`; `map.png` left in the work folder from the old edition; two sections of one run bridged across woods by `trails:apply` (`lines.apart`: Vail).
   - **A map a person has reviewed** (Killington): their review goes over with `carry_review.py`: `save` before the new data
     replaces the old (the overlays they confirmed, in px of the new image: `--matrix` from `editions_diff.py`), `names`
     for the pieces each reviewed trail lies along, `clear` and `apply` around `pdf_resort.py` in `regen.sh`. Look at every
     trail `apply` lists on `review_diff.py`'s sheets (the reviewed line under the new one): a wrong piece is a decision
     to fix, a line this edition prints otherwise goes into `"changed"` with why, so that nobody's confirmation stands
     for a line they never saw.
4. **New artwork:** redo the resort from step 5 of the process, using its folder as the template; a person's reviews
   of trails that are unchanged carry over (their ids stay), Claude's decisions do not.
5. Fetch the trail report again: a run added or renamed shows there too. Then the audits and checks as for a new resort,
   and the header's "as of" notes (report date, edition).

Where to look: `tools/trailmap/map_pages.json` has each resort's page on skimap.org, whose copies of this season's maps were
the resorts' own files byte for byte; a resort's own trail-map page may be gone while its mountain-report page links the
PDF (Sugarloaf). A rebuild in another container can shift a few overlays by a px or two with nothing changed: another
version of PyMuPDF. 2.3 places the letters of names a px or so from where 1.28 does, which moves the stretches along
them (Sugarloaf, Stratton, Sunday River, Northstar), so the data is built with 1.28 (`pip install "pymupdf<2"`).
Rebuild the last commit there too (a `git worktree`) before blaming an edit.

## To fix one trail

Without re-running anything else: add a review for it to the resort's `trailReviews.json` (in `panels/<panel>/` on a
map in several panels): `"status": "confirmed"` with `polylines` (piece ids) and/or `drawn` (points in source px),
`"status": "no-line"` with `labelAt` (percent) for a marker, or `"status": "not-on-map"` for no overlay; leave out
`"by": "claude"`. Then `npm run trails:apply -- --resort <id> [--panel <panel>]`. A person's review outranks every
automatic source and every `regen.sh` keeps it (Okemo's stops if a rebuild would change one). The Trail Check page
writes the same reviews (Part 4). A fix that should also hold for the next edition belongs in the resort's decisions
instead (`pdf_resort.py <id> add`, or its `decisions.py`), then `regen.sh`.

## Pitfalls

**Extracting**
- **Tally everything before trusting the first extraction:** every stroke colour and width (a trail drawn in pure
  black or at another width, Sugarbush; a line drawn as a filled outline, Snowball, Out Road), every small fill
  colour (three names in other shades, Sunday River), every glyph shape.
- **Names come in copies.** A name is often drawn twice (a halo, or this season's colour over last season's), a
  curved one also a letter at a time, and neighbouring names also as one object (Hunter's TAYLOR'S RUN WHICH WAY
  GLADES). `pdf_labels.py` cuts a halo copy inside one object; `pdf_resort.py` keeps one label per printed name.
- **What is drawn isn't always seen.** Labels outside their clip, or hidden under a later one (last season's names
  left in the file), print nothing (Sunday River, Whistler Blackcomb); a stroke drawn twice is one piece, and one
  hidden under another colour along its whole length is none (Palisades Tahoe's Alpine back). Check what the
  extraction found against the rendered map.
- **Glyphs that are one shape turned over:** n and u, d and p, 6 and 9, M and W, ! and i, comma and apostrophe.
  `pdf_glyphs.py labels --turned` (a shape with a gap) or `--turned-hole` (one with a hole) decides by the half of
  the shape it is in.
- **Symbol detection over-counts.** A single diamond touching the end of its own line came out as a double (twice
  on Vail); a diamond drawn twice made a false double (Whistler Blackcomb); bus-stop dots, a sign's border, an info
  box's icon or a traffic light came out as symbols. Squares can be rectangles, corners rounded, a double diamond
  one notched outline. Check every symbol on a contact sheet (`symbol_audit.py --mode diamonds`) before trusting
  the ratings.
- **The default `--min-length` (4 pt) drops short lead-in stubs** drawn into a name's symbol or out of its last
  letter (Breckenridge's eight, 2.8-4 pt): start lower (Hunter: 0.8), or add them later with a second `--append`
  pass (`--min-length 2.5 --max-length 4`), which numbers them after every existing piece. A stub that touches a
  short name's end can make it look "printed along" its line: leave stubs out of that test (Breckenridge).
- **A flattened background already holds the translucent layers.** Matting the full vector layer over it applies a
  wash or a Multiply band twice (Breckenridge's map was 10 levels too light, its bands 27 too dark): take the layer's
  coverage without its translucent forms (`matte_pdf_layer.py --flattened`), and check the result against the PDF's
  own render where only the painting shows. A CMYK painting's flat black stand-in may render as (8,6,6), not 0.
- **Re-exports renumber pieces.** The same map exported again draws its strokes in another order (Winter Park's 2026-27
  PDF: four of 232 lines) or drops a drawing, so an id or a drawing number means another line: the SHA-256 check in
  `regen.sh` catches it. Raster pieces renumber whenever the detector is re-tuned, and raster symbols whenever
  `raster_symbols.py` is. Key every decision by a point on the map (`piece_points.py`; `pdf_resort.py` does) and every
  exception by the box it fills (Copper Mountain's `SKIP`).

**Naming and building**
- **Vail-style labels:** the symbol sits on the line and the name beside it, sometimes printed uphill. The line can
  resume past the name (Northwoods, Prima, S. Rim's hook) or the run can simply start at its symbol (N. Rim, Gandy
  Dancer): check each on a crop. A symbol printed on a run's line with no name marks a change of rating and counts
  toward that run's difficulty.
- **The match can give a junction to the wrong run.** A name takes the piece ending at its text, which at a hairpin
  or a fork can be another run's (Heavenly's line into Von Schmidt's label went to the name at its foot). Where two
  runs meet, look at where each continues on a crop, with the drawing order and OpenStreetMap's runs.
- **Dashes through slow zones.** Pale hatching between a road's dashes breaks the "four marks in a row" linking:
  trace those stretches.
- **`trails:apply` can bridge the wrong way.** It joins a trail's parts when their ends point at each other, and on
  a loop or switchback that can draw a straight bridge across the slope (Vail Village Catwalk; Sunday River's
  Prism): trace the real connecting stretch, cut the piece where the junction is (Park City's Raptor Way), or
  leave the stray stub unnamed. It also bridges a gap along whatever line is drawn there, which may be another run's:
  Vail's Silk Road, printed in two parts on either side of the Mongolia lift, ran down Bolshoi Ballroom's black lines
  until 2026-12-30, and the hover check hid it, a point there showing one name or the other by chance. Run the
  script with `--bridges` (it lists every gap bridged more than 25 px along lines of another colour) and look at each
  on a crop; a gap the map leaves open goes in `linePolylines.json`'s `gaps` (from `GAPS` in `decisions.py`: a name and
  a point in the gap's middle; Vail, Deer Valley, the two top arms of a run on Panorama), and no join crosses it,
  sections apart along the whole trail in `apart`. In all the resorts one is listed, and it is right: Beaver Creek's
  Thresher Glade.
- **Never delete `trailReviews.json` to rebuild** (the first scratch scripts did, which would lose a person's
  decisions): drop only Claude's reviews (ground rules).
- **A review outlives its trail.** `trails:apply` draws every reviewed trail, even one no longer in `trails.ts`:
  when a new edition drops a trail, drop its reviews too.
- **Several panels:** a trail's marker goes on the panel where its name is printed (Part 4, "Several panels").

**The review page and the app**
- Review-page ids are permanent: map-only trails keep `new-<slug>` ids on the page; `importReviews` maps them.
- The draw tool records one stroke per trail; `applyTrailProposals` splits a stroke where consecutive points jump
  more than 400 source px (a new stretch).
- A tap that opens a sheet on a phone is followed by a synthetic click that can hit a button under the finger: the
  app's sheet ignores input for 350 ms.

**This sandbox**
- `pkill -f <pattern>` can kill the shell running it when the pattern also appears in the same command line: stop
  a server by its PID.
- Vail Resorts' sites refuse curl: `fetch_pdf.cjs`, `find_source.cjs` and `reports/fetch_page.cjs` render them in
  headless Chromium through the agent proxy, which needs the proxy CA's pin (worked out automatically). Their image
  CDN (scene7) works with curl. OpenStreetMap's main Overpass server resets connections (`osm_check.py fetch` tries
  mirrors, then OpenStreetMap's own API); Common Crawl's index server is slow (`reports/cc_lookup.py` works around it).

# Part 2. Tools

Every script is run from the repository's root. Python tools need `pip install "pymupdf<2" pillow numpy
opencv-python-headless scikit-image scipy fonttools`; browser tools need Playwright
(`PLAYWRIGHT_PATH=$(npm root -g)/playwright` in this sandbox). Tools that work on one resort take `--resort <id>` and,
for a map in several panels, `--panel <id>` (`pdf_resort.py` and the tools built on it take `<id>` or
`<id>/<panel>`). Each has a docstring or header with its full usage.

**Finding and inspecting a source** (Part 1, steps 1-2)

| tool | what it does |
|---|---|
| `tools/trailmap/find_source.cjs` | `links`: the PDFs, CDN images and map links a resort's page loads (headless Chromium, scrolled for lazy images); `try`: does a guessed URL exist; `dates`: a dated file name tried for every day in a range |
| `tools/trailmap/fetch_pdf.cjs` | Downloads a PDF (or a map image the page links) from inside its page in headless Chromium, for sites that refuse curl (works out the agent proxy's pin); behind a bot check (Crystal Mountain's), it reloads the page and asks again until the bytes are the file's kind |
| `tools/trailmap/skimap.py` | skimap.org: `search` for an area, list its `maps` (year, type), `probe` the newest PDFs' content |
| `tools/trailmap/pdf_inspect.py` | What a PDF holds, page by page: images with their resolution, strokes by colour x width, fills, text by font; renders, and the vector layer alone (`--vec`) |
| `tools/trailmap/pdf_classes.py` | The most common stroke classes (or fill colours) of a page, each drawn alone on one contact sheet |
| `tools/trailmap/extract_pdf_image.py` | The lossless raster of a PDF, and whether it has vector text or drawings |
| `tools/trailmap/register_pages.py` | The affine that puts a PDF page on a map image (SIFT, ratio test, RANSAC): an older export on this season's image; `--ref` registers an image instead (an interactive map's painting) |
| `tools/trailmap/editions_diff.py` | Two editions of one map compared: registered, every place they differ drawn side by side with the trails it touches (`--paths`); prints the affine from the old image to the new |
| `tools/trailmap/two_editions.py` | One box of two editions of a PDF, one above the other, with a ruler in the new page's points |
| `tools/trailmap/pieces_diff.py` | The line pieces of two editions: the same line (whatever its id), gone, new, or split elsewhere |
| `tools/trailmap/unread_lines.py` | Trail-coloured drawings of a page with no line piece on them: what the extraction left out |

**The map image**

| tool | what it does |
|---|---|
| `tools/trailmap/matte_pdf_layer.py` | A PDF's vector layer matted over a sharper copy of its painting, or a smooth upscale (`--resample` swaps every painting for an upscale and renders the page as it is); `--flattened` for a background that is the whole map flattened (its translucent layers are left to it) |
| `tools/trailmap/matte_check.py` | A matted image against the PDF's own render, where only the painting shows, under a translucent form and on opaque content: a translucent layer applied twice shows as a bias |
| `tools/trailmap/resorts/vail/images.py` | Saves a large panel smaller as JPEG (overlays are in percent, so any size works) |

**Line pieces**

| tool | what it does |
|---|---|
| `tools/trailmap/extract_pdf_vectors.py` | Numbered pieces straight from a PDF's strokes in the trail colours: `--color`, `--min-width`/`--max-width`, `--append` another class, `--filled` (filled-and-stroked paths), `--outlined` (filled outlines), `--solid` (no dashed ones), `--exclude` boxes (legend, insets), `--min-length` (keep short stubs; with `--max-length` and `--append`, add only the stubs an earlier pass dropped), `--image` (the map at the same scale) |
| `tools/trailmap/pdf_outline_lines.py` | Numbered pieces from a PDF whose lines are filled outlines, by their centre lines (recipe C): `--color` classes, `--dark` ones taken only `--dark-min` pt long or more, `--max-width`, `--min-length`, `--dash` (chain a dashed line), `--exclude` boxes, `--glyphs` + `--letters` (leave out the names' letters), `--seq A,B` (only the drawings in that stretch of the page's order: the lines without the letters), `--caps` (an outline ends at its line's two flat ends, not at its two farthest points: lines that curl back), `--rings` (a line closed on itself, an outline with a hole) |
| `tools/trailmap/raster_lines.py` | Numbered pieces from a raster map: strict colour masks (`--palette`: Vail's, Steamboat's, Whitefish's, Jackson Hole's), text and icons dropped, dashes linked, skeleton, junctions joined straight |
| `tools/trailmap/ink_lines.py` | A flat map's lines, letters and symbols by their ink, where they stand clear of each other: `marks(rgb, inks, unit, blank)`, lines in the units `join_names.py` and `line_tiles.py` take (Cannon, Red Lodge) |
| `tools/trailmap/split_pieces.py` | Cuts a piece at a point where it runs into a differently named trail |
| `tools/trailmap/join_names.py` | Where every line stops at its run's name: joins the lines a `names.py` reading picks by a point each, on along the letters' middles, into `pieces.json` and `printed.json`; stops when a point is on no line or on two (Purgatory, Ski Santa Fe) |
| `tools/trailmap/snap_trace.py` | A few rough points read off a grid crop snapped onto the painted line: a stretch the extraction missed |
| `tools/trailmap/trace_ink.py` | The cheapest path along the painted line between a few points (`--rgb` or `--dark`): a stretch from its two ends, `--show` to check it |
| `tools/trailmap/route_trace.py` | The same for every run of a map read on crops: a module (`Router(image, palette).route(cls, waypoints, casing)`) over `raster_lines.py`'s colour masks, casings cheap too, waypoints moved onto their line (Jackson Hole, Snowbird, Bretton Woods, Powder Mountain, Great Divide, Lake Louise, SilverStar) |
| `tools/trailmap/slope_trace.py` | The counterpart for a run painted as a slope with no line: the middle of the white cut between a few points, as a module (`Slopes(image).trace(points)`) or alone with `--show` (Gore). Give it the painting without its overprint: names and lift lines are obstacles to it |
| `tools/trailmap/show_slopes.py` | Check crops of a resort's `slopes.py`: its points and traced lines on the bare painting, or on the map (`--map`), with a grid to read new points off (Gore, Kirkwood) |
| `tools/trailmap/osm_overlay.py` | OpenStreetMap's named runs laid over a map: tied at the lifts' ends (`resort.LIFT_ENDS`) by a thin-plate spline, for which painted cut is whose and where one run becomes the next. Good to a cut's width near a lift, worse far from one (Kirkwood) |
| `scripts/lib/lineDetector.mjs`, `scripts/tracePolylines.mjs`, `scripts/evaluateLines.mjs` | Killington's colour-line detector, its vectorisation into pieces, and its ground-truth score (`npm run lines:eval`) |

**Names and symbols**

| tool | what it does |
|---|---|
| `tools/trailmap/pdf_labels.py` | Trail names from a PDF's text, decoding fonts with no Unicode map (`--glyph gid=char` for the ones it can't) |
| `tools/trailmap/pdf_glyphs.py` | Names and symbols from outlined glyphs: `collect` the fills in the name colours (`--max-size` for large capitals), `sheet` each unread shape, `read` `shape=char`, `labels` (word gaps `--space`, glyphs joined within `--join`, `--turned` / `--turned-hole` for shapes that are two characters turned over, `--rect-squares`, `--rounded`, `--reorder`, `--circle-curves`, `--any-circles` (circles drawn with any number of curves), `--diamond-curves` (diamonds with curved sides), `--overlapped-doubles` (a double diamond as one fill of two overlapping), `--double-dist`, `--even`, `--sym-min`, `--single`) |
| `tools/trailmap/pdf_symbols.py` | Difficulty symbols from a PDF's fills (`--rounded`, size limits: `--max-diamond`, `--max-square` for rounded squares and circles); `--check` lists trails whose rating has no matching symbol by their label |
| `tools/trailmap/raster_symbols.py` | Symbols on a raster map (square, circle, diamond, double, EX) |

**Naming and the pipeline**

| tool | what it does |
|---|---|
| `tools/trailmap/pdf_resort.py` | A PDF resort's pipeline: its names onto its pieces (the map's settings in `resort.py`, the crops' decisions in `decisions.py`), stretches along names printed in a gap of their line, markers, then the trail list, proposals, Claude's reviews and overlays. `build` writes the review-tile inputs; `add` records decisions as points |
| `tools/trailmap/seed_roster.py` | A trail list (`trails.ts`) from the names and symbols printed on the map |
| `tools/trailmap/aggregate_readings.py` | Readings (the readers', or one built from the PDF) into per-trail proposals and the review page's data |
| `tools/trailmap/traces_to_reviews.py` | Traced stretches and markers into Claude's reviews (`--replace-claude` in a rebuild: a person's reviews stay) |
| `npm run trails:apply` (`scripts/applyTrailProposals.mjs`) | Reviews + proposals into `trailPaths.json`, joining each trail's pieces into continuous lines (`--bridges` lists the gaps it bridged along another colour's lines) |
| `npm run reviews:import` (`scripts/importReviews.mjs`) | The Trail Check page's export into `trailReviews.json` |
| `tools/trailmap/refresh_review_data.py` | The review page's data after fixes, with trails flagged for the reviewer to recheck |
| `tools/trailmap/review/index.html` | The Trail Check review page (published as a Claude artifact with a database) |

**AI readers** (Part 4)

| tool | what it does |
|---|---|
| `tools/trailmap/render_tiles.py` | Overlapping zoomed tiles with every piece drawn and numbered |
| `tools/trailmap/line_tiles.py` | The same for lines not yet pieces (a `lines.json` in the PDF page's points, over the map): numbers, end dots and a grid in points, to read a `names.py` off (Purgatory, Ski Santa Fe) |
| `tools/trailmap/prompts/*.md` | The readers' prompts: name the pieces of a new map (`0-new-map.md`), symbols and missing trails, whole-map search, trace pass (`4-trace.md`) |
| `.claude/workflows/trailmap-readers.js`, `trailmap-trace.js` | The workflows that run them in parallel; `tools/trailmap/runs/*.json` are example arguments |
| `tools/trailmap/score_traces.py` | Trace readers scored against a person's drawn geometry |

**Sources of truth**

| tool | what it does |
|---|---|
| `tools/trailmap/reports/` | A resort's trail report: terrain feeds of Vail Resorts' sites (`fetch_page.cjs`, `extract_feed.py`, `feed_trails.py`), their Common Crawl captures (`cc_query.sh`, `cc_lookup.py`, `warc_to_html.py`), mtnfeed (`feed_trails.py` reads its feed too, and a DOR trail list like Mt. Bachelor's) and others (its README); `compare.py`: a resort's `trails.ts` against its `report.json` (runs only one lists, ratings, spellings; a run the report splits into upper and lower parts stands for the map's one run, or for the parts the map prints apart) |
| `tools/trailmap/osm_check.py` | OpenStreetMap's runs: `fetch` a box from an Overpass mirror; `check` each piece against the runs projected by a local fit on the named pieces around it; `topo`: which runs each run starts from, meets and ends on |
| `tools/trailmap/lift_tops.py` | Each lift's top from OpenStreetMap's lift lines (`work/<id>/osm.json`) on the USGS's 10 m elevation model, or `--dataset srtm30m` outside the US (api.opentopodata.org): an area's elevation where the resort publishes none (US resorts) |
| `tools/trailmap/vicomap.py` | A resort's interactive map on resorts-interactive.com (Alterra's resorts, Loon, Boyne Mountain): `fetch` its JSON and SVG, `parse` each trail's line and label (grouped by name in the SVG; `--detail`: each line's style, every fill, the paths outside the groups), `fit` the registration on the line pieces (`fit-ink`: on an image's line pixels, where there are no pieces yet), `check` every piece against the trail covering it (`--along`: stretch by stretch), `show` a trail's lines over the map |

**Looking at pieces and overlays on crops**

| tool | what it does |
|---|---|
| `tools/trailmap/grid_crop.py` | A zoomed crop with a labelled pixel grid, optionally the pieces (`id:name`), overlays and symbols: review tiles and coordinates |
| `tools/trailmap/piece_points.py` | Decisions keyed by points on the map -> this run's piece ids (`by_id`), and the point that tells each piece best (run on its own); for the resorts with their own scripts |
| `tools/trailmap/pieces.py` | For a `pdf_resort.py` resort: `info` (pieces and names in a box), `pair` (a crop plain and annotated side by side), `seq` (a piece's place in the PDF's drawing order among other runs' strokes), `at` (the point a fraction along a piece, for `decisions.py`), `draw` (chosen pieces alone over a crop, each in its own colour: where one stroke ends and the next starts) |
| `tools/trailmap/piece_sheet.py` | Each piece alone on its own crop: maps where one line carries several runs |
| `tools/trailmap/overlay_audit.py` | One cell per trail: its overlay thick, the others thin, its printed labels boxed, how it was named. The main audit |
| `tools/trailmap/overlay_tiles.py` | The whole map in zoomed tiles, every overlay in its own colour with its id and its ends dotted: shows what `overlay_audit.py`'s cells can't, a drawn line with no overlay |
| `tools/trailmap/overlay_crop.py` | One box of a committed map with its overlays, each in its own colour with its id: the quickest look at what the app shows |
| `tools/trailmap/overlay_diff.py` | Two versions of a `trailPaths.json`: each stretch the new one lost or added, trail by trail |
| `tools/trailmap/moved_overlays.py` | After a rebuild on another image or a changed tool: how far each overlay moved from the committed one, and those that moved, old and new side by side |
| `tools/trailmap/convert_points.py` | Rewrites the hand-read points of a `resort.py`, `decisions.py` or `names.py` onto a new edition's image by an affine (`--box`: only one view of the map; without `--write` it only lists them) |
| `tools/trailmap/carry_routes.py` | A read map's routed lines, already checked, moved onto a new edition's image as `routes.json`, instead of routing them again |
| `tools/trailmap/map_pages.json` | Each resort's area on skimap.org (`skimap.org/skiareas/view/<id>`), to look for a new season's map |
| `tools/trailmap/carry_review.py`, `review_diff.py` | A person's review of last season's map laid on a new edition's lines, and sheets of the reviewed line under the new overlay for each trail that differs (Killington) |
| `tools/trailmap/trail_gaps.py` | Gaps between the parts of each trail's overlay, longest first: names and bridges to trace, stray pieces; `--joined`: the stretches of an overlay on none of the trail's own pieces, where a gap was joined |
| `tools/trailmap/ink_check.py` | Lines from one export laid on another's image: the pieces that lie on none of its ink of their colour, and (`--extra`) its line ink on no piece |
| `tools/trailmap/mountain_live.py` | A resort's overlays, names and ratings against its own interactive map, where that is a mountain.live one (Lumiplan) that lists each trail's line, or another map written in its form (Bridger Bowl's `grooming_map.py`) |
| `tools/trailmap/compose_layers.cjs` | A map image from an interactive map's layers: a painting and SVGs over it, drawn in headless Chromium at any scale, scripts off and nothing fetched |
| `tools/trailmap/line_ink_diff.py` | The same question put to two editions, before any piece: the line ink a new image has and last season's PDF hasn't, and the reverse, each drawn side by side |
| `tools/trailmap/region_audit.py` | Every overlay tagged with its name over zoomed regions: the whole map at a glance |
| `tools/trailmap/symbol_audit.py` | Every named symbol against its trail's overlay: off it (`--mode off`), at its end (`ends`), every diamond on one sheet (`diamonds`) |
| `tools/trailmap/pdf_overlaps.py` | Overlays lying along another trail's line (a line drawn on under another, two runs on one stroke) |
| `tools/trailmap/render_crops.py` | Zoomed crops of chosen overlays |

**Checking the whole thing**

| tool | what it does |
|---|---|
| `tools/trailmap/resorts/<id>/regen.sh` | Rebuilds one resort from its sources and decisions (`IMAGES=1`: its map image too; `FORCE=1`: on a source with another SHA-256) |
| `tools/trailmap/regen_all.sh` | Every resort's `regen.sh`, `JOBS` at a time (4), then what git sees changed. Don't run the tests or the build beside it: it rewrites the trail lists |
| `tools/trailmap/hover_all.sh` | Builds the app, serves it, and runs `hover_check.cjs` on every resort and panel |
| `tools/trailmap/hover_check.cjs` | Hovers three points of every line and each marker in the real app and compares the tooltip with the trail's name (rendering, not geometry) |
| `tools/app_check.cjs` | A resort in the real app: found by search, every panel loads with overlays, phone layout, no errors |
| `tools/app_flows.cjs` | Phone flows (tap, mark, undo, summary, panels), two tabs, backups |
| `tools/offline_check.cjs` | The service worker: first visit, offline reload, a never-opened resort (no signal, or a weak one), panels cached, a deploy, the load-error screen |
| `tools/accounts_check.cjs`, `scripts/mockSupabase.cjs` | Accounts on two devices against a stand-in Supabase |
| `tools/serve_dist.cjs` | Serves a build as Vercel does (cache headers, ETags, gzip), throttled on one shared link if asked |
| `tools/trailmap/resort_files.py` | Where a resort's files are (for these tools) |
| `tools/resort_counts.py` | Writes the resort and trail counts into README.md, CLAUDE.md and this file, from `src/resorts.ts` and `src/data/`: run it after adding a resort |
| `tools/check_doc_paths.py` | Every repo path the docs mention exists: run it after moving or renaming a script |

**Each resort's own:** `tools/trailmap/resorts/<id>/` (Part 3). **Everything else** written along the way, kept as
a record and not maintained: `tools/archive/` (its README indexes every script).

# Part 3. Resort by resort

In the order they were built: each one's method grew out of the ones before. Every resort
is rebuilt from its sources by `tools/trailmap/resorts/<id>/regen.sh`, byte for byte, into `src/data/resorts/<id>/`
(`IMAGES=1` also rewrites `public/maps/<id>[-<panel>].jpg`; working files go to `work/<id>/` or `$<ID>_WORK`); the
folders built before Hunter Mountain have a README with each step's command, and the others read `resort.py`
(how the map prints things) and `decisions.py` (what the crops settled) through `tools/trailmap/pdf_resort.py`.
Starting a new resort: copy the folder of the one whose source is most alike. The hover numbers are
`tools/trailmap/hover_all.sh`'s on 2026-10-07 (points that show the right name, of all it hovers): a later run should
give the same.

| resort | source | route | rebuild | start from it for |
|---|---|---|---|---|
| [Killington](#killington) | PDF strokes, outlined names | `pdf_resort.py`; a person's review of the last edition carried over (`carry_review.py`) | `regen.sh` | a new edition of a map a person has reviewed |
| [Stowe](#stowe) | PDF strokes, outlined names | readers, review page; the 2026-27 map laid on last season's record | `regen.sh` | a new edition of the same artwork on a map a person reviewed |
| [Okemo](#okemo) | PDF strokes, outlined names | readers, trace pass, review of 23 | `regen.sh` (archived readings) | a map whose names can't be extracted, with a review |
| [Sugarbush](#sugarbush) | PDF strokes, outlined labels | readers | `regen.sh` (archived readings) | the same, checked on crops |
| [Jay Peak](#jay-peak) | painting, names as text | trace pass | `regen.sh` (archived traces) | a map with no lines |
| [Whiteface](#whiteface) | PDF strokes and text | names matched to strokes | `regen.sh` (its own scripts) | |
| [Winter Park](#winter-park) | PDF strokes, text with no Unicode map | the same | `regen.sh` (its own scripts) | a font with no Unicode map |
| [Breckenridge](#breckenridge) | PDF strokes and text, CDN painting | the same | `regen.sh` (its own scripts) | |
| [Copper Mountain](#copper-mountain) | lines and names as filled outlines | skeletonised outlines, glyph sheets | `regen.sh` (its own scripts) | |
| [Keystone](#keystone) | PDF strokes, outlined glyphs, CDN image | `pdf_glyphs.py`, matching | `regen.sh` (its own scripts) | |
| [Vail](#vail) | three raster paintings | `raster_lines.py`, review tiles | `regen.sh` (points) | a raster-only map |
| [Hunter Mountain](#hunter-mountain) | PDF strokes and text | `pdf_resort.py` | `regen.sh` | a PDF of strokes and text |
| [Windham Mountain](#windham-mountain) | a vector PDF: strokes broken at every name, names outlined | `line_tiles.py`, then Eldora's reading and joining | `lines.py`, `names.py`, `prepare.py` | strokes that stop at the names with no live text to match them by: number the strokes, read the tiles |
| [Wildcat Mountain](#wildcat-mountain) | older export's strokes and text | `pdf_resort.py`, one line for several runs | `regen.sh` | an older export on this season's image |
| [Attitash](#attitash) | this season's map a flat image (4990 px on the CDN); a 2023-24 web export with every line a stroke, names outlined | the strokes laid on the image, the few new lines traced; Apex's `join_names.py` | `lines.py`, `names.py`, `prepare.py` | an older export with strokes but no text |
| [Cranmore](#cranmore) | one flat PNG of 1368 px, lines 3 px wide in flat inks, broken at every name; an older PDF with strokes that no longer fit | Monarch's: `ink_lines.py` on a doubled copy, then `join_names.py` | `lines.py`, `names.py`, `prepare.py`, `trail_report.py` | the painting can register exactly while its lines have moved: check the ink |
| [Sunday River](#sunday-river) | PDF strokes, glyph names, insets | `pdf_resort.py` | `regen.sh` | glyph names, insets at other scales |
| [Sugarloaf](#sugarloaf) | this season's PDF flattened; last season's strokes, glyph names, key circles, raster inset | `pdf_resort.py` | `regen.sh` | numbered key circles |
| [Smugglers' Notch](#smugglers-notch) | glyph names on label boxes, leader lines | `pdf_resort.py` | `regen.sh` | label boxes and leaders |
| [Whistler Blackcomb](#whistler-blackcomb) | one PDF, three panels, GIS | `pdf_resort.py` | `regen.sh` | one PDF in several panels |
| [Park City](#park-city) | strokes, glyph names, an inset | `pdf_resort.py`, drawing order, OSM | `regen.sh` | names in ovals, a redrawn inset |
| [Palisades Tahoe](#palisades-tahoe) | three PDFs | `pdf_resort.py` | `regen.sh` | several PDFs |
| [Big Sky](#big-sky) | three PDFs of strokes and text | `pdf_resort.py`, report spellings | `regen.sh` | names spelled by the report |
| [Heavenly](#heavenly) | PDF: lines and names as filled outlines, new names as text | `prepare.py` (outlines), glyph names, `pdf_resort.py` | `regen.sh` | runs with no line, named along the cut |
| [Deer Valley](#deer-valley) | the print as one image + the web map's vector PDF; an interactive map | registration, glyph names, ink check, interactive-map check | `regen.sh` | an Alterra resort (resorts-interactive.com) |
| [Mt. Bachelor](#mt-bachelor) | lines and names as filled outlines | `pdf_outline_lines.py`, glyph names | `regen.sh` | lines as filled outlines |
| [Steamboat](#steamboat) | an image; the interactive map's SVG | `vicomap.py`, lines routed onto the image's, `GROUPED` | `regen.sh` | an image-only map with an interactive map |
| [Mammoth Mountain](#mammoth-mountain) | a PDF with no trail lines, names as text; two interactive maps' SVGs | `vicomap.py` lines registered on the painting, names spelled as the groups, `GROUPED` | `regen.sh` | a map with no lines but an interactive map |
| [Snowmass](#snowmass) | PDF strokes and filled casings, names as text on pills in the run's colour | `pdf_resort.py`, the rating from the pill's colour (`COLOR_SYMBOL`) | `regen.sh` | a map rated by its names' colours |
| [Aspen Mountain](#aspen-mountain) | the same kind, three panels; no trail report | as Snowmass, names spelled as printed | `regen.sh` | a map of that kind with insets |
| [Aspen Highlands](#aspen-highlands) | the same kind, three panels; the expert runs' yellow lines as filled outlines with an edge of their own | Aspen Mountain's `prepare.py`, the yellow outlines and the way down's dots read here | `regen.sh` | a dotted way down that is some runs' only line |
| [Buttermilk](#buttermilk) | the same kind, one panel; the dotted way down | as Snowmass | `regen.sh` | a small map of that kind |
| [Snowbasin](#snowbasin) | PDF strokes and text over a painting, symbols on the lines; a few lines as filled outlines | `pdf_resort.py`; the report from a Common Crawl capture of an HTML table | `regen.sh` | names printed along their lines, symbols on them |
| [Whitefish Mountain](#whitefish-mountain) | a PDF per side, strokes and text, some names outlined | `pdf_resort.py` per panel, `WHOLE_LINES`; the outlined names read on crops (`EXTRA`) with their symbols (`SYMBOL_OF`) | `regen.sh` | each run one stroke drawn on under its name; paintings of 85 to 320 MB on skimap.org |
| [Jackson Hole](#jackson-hole) | one PNG, no PDF; thin lines faint in the snow, names in the run's colour | the map read on crops (`names.py`), lines routed on the painting, labels snapped to their letters | `regen.sh` | a good image whose lines detection can't follow |
| [Alta](#alta) | PDF strokes, outlined black names, rounded symbols | `pdf_resort.py`, glyph sheets | `regen.sh` | strokes and glyph names, faces with no line |
| [Snowbird](#snowbird) | one JPEG (its PDF the same image), two views in one; lines among blue-painted trees | the map read on crops (`names.py`), lines routed on the painting | `regen.sh` | a map whose PDF is only its image |
| [Schweitzer](#schweitzer) | two images, runs painted with no line; two interactive maps | the groups' names and symbols on the prints, the stretch along each name, `names.py` | `regen.sh` | an image-only map of runs with no lines |
| [Kirkwood](#kirkwood) | a PDF with live names and symbols and no lines at all; the 2022-23 one has the same painting four times as sharp, bare | every run's slope from points read on crops (`slopes.py`): cuts between trees by `slope_trace.py`, open slopes the points themselves; `osm_overlay.py` for which cut is whose | `regen.sh` | runs painted with no line anywhere, and OpenStreetMap's runs to say where they go |
| [Saddleback](#saddleback) | a PDF with live names and symbols, its painting bare, no lines but three dotted traverses; last season's picture has the painting twice as sharp under its overprint | Kirkwood's: points read on crops, `slope_trace.py`; the sharper picture used where nothing was printed on it | `painting.py`, `names.py`, `printed_list.py` | a sharper copy of the painting that is only to be had printed over |
| [The Highlands](#the-highlands) | a PDF with live names and vector symbols, its painting bare, no lines; its 2023 PDF has the painting half as large again | Saddleback's: points read on crops, every run as read; OpenStreetMap's runs laid over the map for which slope is whose | `names.py`, `prepare.py`, `check_lines.py` | a slope too wide or too narrow for the tracer: read the points and keep them |
| [Nub's Nob](#nubs-nob) | two small JPEGs of white slopes between trees, no line drawn; an older sheet has the front half as large again | Discovery's: points read down the middle of every slope | `names.py`, `prepare.py`, `painting.py`, `check_lines.py`, `trail_report.py` | compare the editions' sizes: the newest copy can be the smallest |
| [Greek Peak](#greek-peak) | one flat PNG, no lines; the cut to the mountain and the full page are one drawing | The Highlands': points read on crops, every run as read; a curve through the points of the winding glades | `names.py`, `prepare.py`, `check_lines.py` | the smoothing that suits a slope cuts the turns of a narrow path |
| [Sugar Bowl](#sugar-bowl) | this season's print only a small flattened image; the resort's own interactive map, two SVGs over a painting, a group per run numbered as its conditions page numbers it | `compose_layers.cjs` for the image (the painting from last season's PDF), `prepare.py` reads each group's line, name and symbol, `GROUPED`; `LABEL_LINE` for names with no line | `regen.sh` | an interactive map that is the resort's own SVG (not Alterra's), run ids shared with the snow report |
| [49 Degrees North](#49-degrees-north) | the resort's own interactive map: a painting, an SVG with a group per run, an image of the names; a small downloadable JPEG with one run more | Sugar Bowl's composing and `GROUPED`, the names and symbols read on the image | `names.py`, `prepare.py`, `trail_status.py`, `checks/symbols.py` | an interactive map whose names are an image |
| [Mt. Spokane](#mt-spokane) | a vector PDF per side: strokes broken at every name, names outlined | Windham's, a panel per side | `lines.py`, `names.py`, `prepare.py`, `trail_report.py` | a brochure of this season's drawn as shapes, and older files of the same drawing with live strokes: lay one on the other, use the strokes |
| [Northstar](#northstar) | PDF lines as filled outlines holding several runs, names as white glyphs haloed in the line's colour | `pdf_outline_lines.py` centre lines, the halo's colour as the rating, cuts at each junction | `regen.sh` | one outline for several runs |
| [Beaver Creek](#beaver-creek) | a vector PDF (strokes, outlined names and symbols) with an inset on the same page | glyph names, symbols on the lines (`SYMBOL_ON_LINE`), the inset's lines as more pieces of the same trails | `regen.sh` | a Vail Resorts map with a PDF; an inset in its own frame |
| [Big Bear](#big-bear) | three images, no PDF: one print drawing the lines, two painting the runs with none; three interactive maps | the print's own lines named by their symbols; the interactive maps' lines and stretches along the names elsewhere; `names.py` | `regen.sh` | an image-only map whose panels differ in kind |
| [Arapahoe Basin](#arapahoe-basin) | one PDF page of two paintings under strokes and outlined black names; most runs a name and a symbol with no line | `pdf_resort.py` per panel, glyph sheets, the stretch along each name with no line (`LABEL_LINE`) | `regen.sh` | strokes and glyph names where many runs have no line |
| [Telluride](#telluride) | PDF strokes and outlined names in the runs' colours over a 100 dpi painting; two inset images of the hike-to terrain | `pdf_resort.py`, glyph sheets, every piece on per-piece crops; the insets read on crops (`names.py`, `route_trace.py`) | `regen.sh` | a PDF plus image insets, panels of two kinds |
| [Crested Butte](#crested-butte) | PDF lines as filled outlines (the black runs dashed, a fill per dash), outlined names, a 72 dpi painting; an inset of numbered runs | `pdf_outline_lines.py` (`--linked`, `--undashed`), the 2022-23 PDF's painting swapped in (`--replace`), glyph sheets, every piece on per-piece crops | `regen.sh` | dashed outlined lines; a painting sharper in an older PDF |
| [Purgatory](#purgatory) | two PDFs: filled outlines and a few strokes, broken at every name; outlined names | centre lines (recipe C), the runs read on numbered tiles and joined through their names | `lines.py`, `names.py`, `prepare.py` | hooked ends; `WHOLE_LINES` once the joins are made; one point must pick one line |
| [Mount Snow](#mount-snow) | this season's map an image only (its PDF flattened at 72 dpi; the CDN's PNG); a 2023-24 export's strokes, a 2024-25 uphill map's text; an inset | two exports registered on the image (the inset on its own), names rated by their colour (`COLOR_SYMBOL`), the inset's names placed on crops (`EXTRA`) | `regen.sh` | lines and names from two older exports |
| [Crystal Mountain](#crystal-mountain) | a vector PDF (the painting vector art) of 1.5 pt strokes, text and rounded symbols; the Northway inset image; an interactive map | `pdf_resort.py`, the interactive map's lines settling choices; the inset read on crops (`names.py`, `route_trace.py` on its black ink) | `regen.sh` | a PDF plus one image inset; a site behind a bot check |
| [Stratton](#stratton) | this season's PDF, its lines and names outlined (its page rendered); the 2020-21 export of the artwork with live strokes, text and fills | registration, the changes since read on crops (`GONE`, `MOVED`, traced lines) | `regen.sh` | an export several seasons older than the map |
| [Brighton](#brighton) | PDF strokes (one stroke often two runs), outlined names in a font of its own, symbols on the lines | `pdf_resort.py`, glyph sheets, cuts where the next run's symbol or name starts | `regen.sh` | strokes that carry several runs each |
| [Solitude](#solitude) | its PDF one flattened image; the interactive map's SVG; the runs print no symbol | Steamboat's `prepare.py` without the routing (the SVG's lines lie on the print's), `GROUPED`, the rating from the line's colour (`COLOR_SYMBOL`) | `regen.sh` | an Alterra map whose PDF is flattened |
| [Snowshoe](#snowshoe) | an image only; the interactive map's SVG, drawing the inset elsewhere | Steamboat's `prepare.py`, two registrations, `GROUPED`; the parks, glades and stubbed runs read on crops | `regen.sh` | an Alterra map whose inset the interactive map places apart |
| [Loon](#loon) | an image that draws no lines (each run a cut through the trees); the interactive map's SVG | Solitude's `prepare.py`, the lines as they are, `GROUPED`; the report's ratings checked against the print | `regen.sh` | an Alterra map whose print has no trail lines |
| [Bretton Woods](#bretton-woods) | a PDF whose map is one flattened image, sharp, its lines in exact inks; an inset of glades printed under it | the map read on crops (`names.py`), lines routed down the middle of the inked ones (`prepare.py`), straight through the glades' letters | `regen.sh` | a flattened PDF with clean lines, glades marked by letters with a key |
| [Cannon Mountain](#cannon-mountain) | one JPEG of a painting, thin lines, symbols and names each a mark of its own in three inks | lines found by their ink, then Purgatory's `join_names.py` | `lines.py`, `names.py`, `prepare.py` | a flattened map whose lines stand clear of names and symbols |
| [Bolton Valley](#bolton-valley) | a vector PDF: strokes down the easier runs only, every slope a shape of its own, names as outlines | PDF strokes, and `slope_trace.py` on each run's own shape | `lines.py` (`slope`), `names.py` (`S`), `prepare.py` | a vector map that paints its slopes and draws few lines |
| [Powder Mountain](#powder-mountain) | a PDF of two flattened images (the mountain from two sides), its lines in exact inks, most of them dashed, the names printed over them | Bretton Woods' way, with a cost that rises away from the ink instead of closed gaps | `regen.sh` | a flattened PDF with dashed lines beside each other |
| [Great Divide](#great-divide) | one flattened JPEG in exact colours; half the runs drawn as line, symbol, name, line, the others a symbol and a name with no line | the map read on numbered crops (`names.py`), the lines routed, the names' stretches straight from their symbols | `regen.sh` | a flattened map whose names stand in gaps of their lines, or alone |
| [Bridger Bowl](#bridger-bowl) | one vector PDF: strokes whole under live text, roads in a colour of their own | Granite Peak's, with nothing to join | `lines.py`, `names.py`, `prepare.py`, `mountain_live.py` | a map whose lines need no joining; lines checked against the resort's grooming map |
| [Red Lodge Mountain](#red-lodge-mountain) | a PDF of flat pictures, twice as sharp in the edition before, three inks with room around lines, symbols and names | Cannon's: `ink_lines.py`, then `join_names.py` | `lines.py`, `names.py`, `prepare.py` | a flattened map whose lines stand clear of names; an older edition's sharper painting |
| [Sunlight](#sunlight) | one JPEG of 3000 px, flat inks, lines 8 px wide broken at every name | Cannon's: `ink_lines.py` on a smaller copy, then `join_names.py` | `lines.py` (`THIN`), `names.py`, `prepare.py`, `trail_report.py` | a flattened map with thick lines and many short ones beside names |
| [Powderhorn](#powderhorn) | a vector PDF: strokes in the ratings' colours, broken at every name, the names outlines; an older one with the painting sharper and the names as text | Ski Santa Fe's reading and joining on the PDF itself | `lines.py`, `names.py`, `painting.py`, `check_names.py` | strokes broken at every name; an older edition's text as a check of the reading |
| [Eldora](#eldora) | a vector PDF: lines as filled outlines, broken at every name, live text | `pdf_outline_lines.py`, then Powderhorn's reading and joining | `lines.py` (`CUTS`), `names.py`, `prepare.py`, `trail_report.py` | short dashes of a black line fall under the outline tool's shortest: `--dark-min`; read robots.txt before the file host's first download |
| [Monarch Mountain](#monarch-mountain) | three PDFs, one flat picture each, flat inks, lines 2 to 3 px wide broken at every name; one way down is a row of green arrows | Cannon's: `ink_lines.py` on a doubled copy, then `join_names.py`; three panels | `lines.py` (`ZOOM`, `arrows`), `names.py`, `prepare.py`, `trail_report.py`, `check_lines.py` | a flattened map with thin lines, or a run marked by arrows |
| [Silver Mountain](#silver-mountain) | one web image of 1920 px, lines 2 px wide, letters that touch | Cannon's with colour differences for inks, names taken whole | `lines.py` (`far`, `name_middles`), `names.py`, `prepare.py`, `trail_report.py` | a small flattened map with no larger copy |
| [Lookout Pass](#lookout-pass) | one vector PDF: a painting with its inset, key and title laid on as layers; strokes broken at every name, names outlined | Mt. Spokane's, the front side drawn without the inset | `prepare.py` (`image`), `lines.py`, `names.py`, `trail_report.py` | the painting is whole under an inset when the PDF lays it on as a layer |
| [Discovery Ski Area](#discovery-ski-area) | a JPEG and a PDF of one flat painting: white slopes between trees, no line drawn, names printed over the snow; an inset | Mount Bohemia's: points read down the middle of every slope | `names.py` (`READING`), `prepare.py`, `check_lines.py`, `trail_report.py` | a painted map without lines, with an inset at its own scale |
| [Bear Valley](#bear-valley) | a PDF of one flat picture holding two paintings, the lines painted in, the inks not the same on both | Red Mountain's: read on crops and routed; the runs drawn on both have a line on each | `prepare.py` (`INK` per panel, `CUT`), `trail_report.py`, `check_lines.py` | two paintings on one flat page, or a color with more than one ink |
| [Mount Sunapee](#mount-sunapee) | one flat picture: white slopes between trees, no line drawn, names printed over the snow in a white halo | Mount Bohemia's: points read down every slope, here on an older edition of the same painting laid on it, whose names have no halo | `names.py`, `reading_crops.py`, `check_lines.py` | a painted map without lines whose overprint hides the slopes |
| [Waterville Valley](#waterville-valley) | one flat picture: white slopes between trees, no line drawn, boxes of text over the painting | Mount Sunapee's: points read down every slope on an older edition laid on it; the picture itself put together from three editions | `painting.py`, `names.py`, `reading_crops.py`, `web_map.py`, `check_lines.py` | a small newest map with a larger older copy, and boxes to clear off the painting |
| [Dodge Ridge](#dodge-ridge) | one flat picture of 2560 px: white slopes between trees, no line drawn; an older edition of the same painting three times as large | Mount Bohemia's: points read down every slope; the larger copy shown with this season's changes laid on it | `painting.py` (`CHANGED`), `names.py`, `reading_crops.py`, `check_lines.py` | a small picture of this season with a larger one of an earlier season; an interactive map with rough lines |
| [The Summit at Snoqualmie](#the-summit-at-snoqualmie) | four flat JPEGs of six paintings: some runs drawn as lines, the others only a name and a symbol on the slope | Bear Valley's for the drawn lines, Mount Bohemia's for the slopes, read on the bare paintings older PDFs of the resort's hold | `names.py` (`down(...)`), `reading_crops.py` (`BARE`), `check_lines.py` | a map that draws only part of its runs, or whose older PDFs have the painting without the printing |
| [Holiday Valley](#holiday-valley) | one flat picture: a third of the runs drawn as lines, the others a name and a symbol on the slope | Snoqualmie's, on a copy twice the size of the resort's own | `names.py` (`down(...)`), `reading_crops.py`, `check_lines.py` (against the report and OpenStreetMap) | a single map that draws only part of its runs |
| [Pico](#pico) | a PDF of one flat picture, its lines drawn in the painting; glades a red tree and a name on the woods | Holiday Valley's: read points routed along the ink; whose a line is, by the interactive map | `names.py`, `reading_crops.py`, `check_lines.py` | a clean flat print, or an interactive map whose own lines are too rough to use |
| [Mad River Glen](#mad-river-glen) | one flat picture of 14,758 px, flat inks, lines 14 px wide broken at every name, some dashed, some fading out; a rating is a colour | Skibowl's: `ink_lines.py` on a copy a third the size, the dashes strung together, then `join_names.py` | `lines.py` (`PALEST`, `dashes`), `names.py`, `prepare.py`, `trail_report.py` | a WordPress site's map: take `-scaled` off its address for the full-size picture |
| [Belleayre](#belleayre) | one flat picture, its sharper copy in the edition before; lines broken at every name, the names touching them in nearly the same ink | Mad River Glen's: lines by ink, then `join_names.py`; the picture composed as Nub's Nob's | `painting.py`, `lines.py`, `names.py`, `prepare.py` | names printed a shade apart from their lines: tell the two inks apart at full size first |
| [Ragged Mountain](#ragged-mountain) | a PDF of one flat picture; the newest copy the same drawing at half the size | Pico's: read points routed along the ink; an older painting and OpenStreetMap's network for whose a line is | `names.py`, `prepare.py`, `check_lines.py` | a newest edition that is small: compare it with the older, sharper one first |
| [Gunstock](#gunstock) | one flat print of 2024 with lines and names; this season's web map, the same painting bare, with a line per run | Pico's: read points routed along the print's ink; the web map for the runs the print leaves out, the new slope and whose a line is | `web_map.py`, `web.json`, `names.py` (`web(...)`), `prepare.py` (`NEW_SLOPE`), `check_lines.py` (`FAR`) | a print and a web map of one painting, neither complete |
| [Ski Apache](#ski-apache) | a PDF of one flat picture, its lines drawn in it; the newest copy the same drawing smaller, an inset over part of it | Pico's: read points routed along the ink; an older artist's map and OpenStreetMap for whose a nameless line is | `names.py`, `prepare.py` (`PICTURE`), `check_lines.py` | the sharpest whole copy may be an older PDF's own picture |
| [Pebble Creek](#pebble-creek) | one JPEG of 2000 × 1500 in a frame, its lines drawn in it | Ski Apache's, cut to the painting; older maps and OpenStreetMap for where a line's name changes | `names.py`, `prepare.py`, `check_lines.py` | a line can change colour and stay one run |
| [Stevens Pass](#stevens-pass) | one PDF page of two 100 dpi paintings (Front Side, Mill Valley) under strokes and outlined names; no trail report | `pdf_resort.py` per panel, glyph sheets, the lifts as areas read on the map | `regen.sh` | one page of two paintings at different scales |
| [Mt. Hood Meadows](#mt-hood-meadows) | this season's map a JPEG; last season's vector PDF of the artwork: strokes, outlined names and symbols | registration, the redrawn lines routed on the image, `pdf_resort.py`, glyph sheets (Beaver Creek's font), the lifts as areas read on the map | `regen.sh` | strokes and glyph names; the resort's trail list as an API |
| [Mt. Hood Skibowl](#mt-hood-skibowl) | one flat picture of 6691 px, flat inks, lines 20 px wide broken at every name and symbol, some of them dashed | Cannon's: `ink_lines.py` on a copy a third the size, the dashes strung together, then `join_names.py` | `lines.py` (`THIN`, `dashes`, `letters`), `names.py`, `prepare.py`, `check_lines.py` | a flat map much larger than usual, or with dashed runs |
| [Sunrise Park](#sunrise-park) | one flat JPEG of 2500 px, flat inks, lines 3 px wide broken at every name and symbol, many of them stubs; the resort's snow report lists every run | Cannon's: `ink_lines.py`, down to 9 px for the two inks no letter has, then `join_names.py` | `lines.py` (`STUB`, `STUBS`), `names.py`, `prepare.py`, `check_lines.py` | a flat map with many lines no longer than a symbol |
| [Loveland](#loveland) | this season's map a small JPEG; the 2015-16 vector PDF of the artwork (skimap.org): 1.5 pt strokes broken for their names, the names live text | registration, the old page rendered with this season's changes laid over it, auto-match, the master plan for where one run ends and the next begins | `prepare.py`, `lift_report.py` | a small image whose older PDF still has the lines; bowls named between their two edges |
| [Marmot Basin](#marmot-basin) | this season's map a flattened JPEG; the 2017-18 vector PDF of the artwork (skimap.org): whole 3 pt strokes, every run a number on its line | registration, each stroke named by the number on it, the redrawn lines routed on the image | `prepare.py`, `checks/redrawn.py`, `status_report.py` | an older PDF with whole, numbered lines: no auto-match, the names read once per number |
| [Homewood](#homewood) | this season's map a flat JPEG; the 2017 vector PDF of the artwork (skimap.org): 1.5 pt strokes broken at every name and symbol, outlined names | registration, the redrawn lines by their ink, then `join_names.py` | `lines.py` (`REG`, `GONE`, `NEW`), `names.py`, `prepare.py`, `check_lines.py` | a flat map with an older vector PDF, most of whose lines have not moved |
| [Nakiska](#nakiska) | a PNG; last season's vector PDF of the same artwork, its lines filled outlines with round ends; runs named only by the number in their symbol | Kimberley's route, with the numbers read on crops and the changed boxes laid on | `prepare.py` (`ends`, `smooth`, `SPLICES`) | an image whose older PDF is the same drawing; numbered maps |
| [Sun Valley](#sun-valley) | two images only (Bald Mountain, Dollar Mountain); the 2023-24 vector exports of both (skimap.org); the interactive maps' trail list (mountain.live) | recipe D per panel, glyph sheets, the way down's dots as the cat tracks' lines; the changes since 2023 read on crops | `regen.sh` | an image-only map with an older export, a route drawn in dots |
| [Grand Targhee](#grand-targhee) | PDF strokes and outlined names, each in a gap of its own line; the resort's live report | `pdf_resort.py`, Mt. Hood Meadows' `letters.json` | `regen.sh` | the plainest VistaMap PDF: strokes, glyph names, nothing to register |
| [Sun Peaks](#sun-peaks) | PDF strokes and text, each line drawn on whole under its name; an inset of the West Bowl; the resort's live report | `pdf_resort.py` per panel, matched by the letters over each line; OpenStreetMap's network (`osm_check.py topo`) for the links | `regen.sh` | strokes that go on under their names, an inset showing part of the map again |
| [Revelstoke](#revelstoke) | PDF strokes and text, each line drawn on whole under its name; an inset of the North Bowl, its painting sharper in last season's PDF; the resort's grooming report | Sun Peaks' settings, no `WHOLE_LINES`; OpenStreetMap's network (`osm_check.py topo`) for the unlabelled ends | `regen.sh` | an inset printed coarser than an older edition has it, runs named in parts |
| [Big White](#big-white) | PDF lines as filled outlines, each drawn whole under its name, names as outlined glyphs; the resort's grooming report | `pdf_outline_lines.py` (`--seq`, `--caps`, `--rings`), glyph names, Sun Peaks' matching (`ALONG*`); OpenStreetMap's network (`osm_check.py topo`) for the forks | `regen.sh` | outlined lines that run on under their names, curl back or close on themselves |
| [Alyeska](#alyeska) | PDF lines as filled outlines, each drawn whole under its names, live text | `pdf_outline_lines.py`, then Bridger Bowl's reading: a point on each line | `lines.py` (`CUTS`), `names.py`, `prepare.py` | one outline carrying up to four names |
| [Donner Ski Ranch](#donner-ski-ranch) | PDF lines as filled outlines, whole under the numbers on them; every run a number in a key of live text | Alyeska's, by number, checked against the page's own numbers and key | `lines.py`, `names.py`, `prepare.py` (`key`, `numbers`) | a map with live numbers can check its own reading |
| [SilverStar](#silverstar) | a PDF of three flattened paintings with every line and name painted in, the lines in exact inks the painting has too | the map read on crops (`names.py`), each line routed between the points on the distance from its ink; three panels | `prepare.py` (`snap`, the corridor), `check_lines.py` | flattened paintings with solid lines about 5 px wide and names set in gaps of the lines |
| [Taos Ski Valley](#taos-ski-valley) | one JPEG of 2138x1463 px holding two paintings, the whole mountain and its ridges larger; lines 2-3 px wide, every double diamond dashed | SilverStar's reading and routing, on a copy enlarged three times; dashed lines held to the points read on them | `prepare.py` (`ZOOM`, `DASHED`), `report.py --plan` | a small image with thin or dashed lines |
| [Ski Cooper](#ski-cooper) | two JPEGs of 1920 px, one painting each; lines 2-3 px wide, three traverses dashed | Taos's: read on crops, routed on a threefold copy | `names.py`, `prepare.py`, `check_lines.py` (against the report and OpenStreetMap) | two small images with thin lines, one panel each |
| [Mountain High](#mountain-high) | two PNGs of 1260 px, lines 2-4 px wide; an older, larger photo of the print | Ski Cooper's: read on crops, routed on a threefold copy; the photo for the lettering, OpenStreetMap's network for the shared stretches | `names.py`, `prepare.py`, `check_lines.py` | a resort whose own site turns robots away, a line of two colours under one name |
| [Ski Santa Fe](#ski-santa-fe) | this season's PDF one flattened image; the 2019-20 vector PDF of the artwork: whole strokes, broken at every name; outlined names | registration (recipe D), then Purgatory's reading and joining | `lines.py`, `names.py`, `prepare.py`, `trail_report.py` | a flattened map with an older vector export whose names are outlines |
| [Angel Fire](#angel-fire) | this season's map an image; a vector PDF of the artwork two years older: whole strokes, names as text on bars in the run's colour | registration (recipe D); the lines changed since routed along the image's own | `prepare.py` (`Way`) | an image whose older PDF differs in some lines |
| [Red River](#red-river) | three vector PDFs of one drawing: whole strokes in the ratings' colours under outlined names, no symbols; the resort's report with an interactive map | a point per printed name takes the stroke under it (`names.py`, `prepare.py`); `status_report.py --check` lays the interactive map's named paths over the lines | `regen.sh` | whole strokes under names that are outlines: nothing to join or match |
| [Red Mountain](#red-mountain) | a PDF of three flattened paintings that show the same mountain from the front, the south and the north; a third of the runs on more than one | SilverStar's reading and routing; a run has its line on every painting that draws it, and a marker on one that only names it | `prepare.py` (`XREF`), `MARK_ON_EACH`, `MARK_DRAWN`, `check_lines.py` (`KINK`) | a map whose insets show the main map's runs again |
| [Whitewater](#whitewater) | two PNGs of aerial photographs, every line and every name label in one of three exact inks, the labels laid on the lines | lines and labels by their ink, a label's middle line a part of its run; `join_names.py`; four panels | `lines.py`, `names.py`, `check_lines.py` | names on pills of the line's own colour; a photograph with shadows as black as the ink |
| [Magic Mountain](#magic-mountain) | one flat picture, 3,000 px wide, every name in a white tag outlined in its line's colour and laid on the line | Whitewater's: lines and tags by their ink, a tag's middle line a part of its run; `join_names.py` | `lines.py`, `names.py`, `prepare.py`, `trail_report.py` | pointed name tags on the lines; dark trees that pass for black lines |
| [Mount Bohemia](#mount-bohemia) | four JPEGs (6200 px wide) of white slopes between trees, no line drawn, each run's name printed over the snow | points read down the middle of every slope on grid crops, joined straight and smoothed; no tracer, as the names hide what it would follow | `names.py` (`READING`), `prepare.py`, `check_lines.py` (`OFF`, `KINK`) | a map of painted slopes without lines whose names cover them |
| [Boyne Mountain](#boyne-mountain) | a PDF of one flat picture, each name white on a pill of its line's colour; the interactive map's SVG draws the same map | Solitude's, in one short `prepare.py`: the SVG's thin strokes run on under the names, each moved onto the picture's own ink; the glades and terrain parks read on crops | `names.py`, `prepare.py` (`on_ink`), `check_lines.py` | a resorts-interactive.com map whose lines run on under their names |
| [Granite Peak](#granite-peak) | one vector PDF: strokes broken for their names, outlined letters; terrain parks orange, fun slopes teal | Purgatory's: read by number, joined through the names | `lines.py`, `names.py`, `prepare.py`, `mountain_live.py` | a run that changes its colour; every line checked against the resort's interactive map |
| [Snowriver](#snowriver) | one vector PDF with two mountains side by side on one page; strokes broken for their names, outlined letters | Granite Peak's, the page cut into a panel per mountain | `names.py` (`PANEL_OF`), `prepare.py`, `mountain_live.py` | one wide page that is better as two panels |
| [Lutsen Mountains](#lutsen-mountains) | two vector PDFs, a painting each: 1.5 and 2 pt strokes broken for their names, letters as outlines, glades in brown | strokes and glyphs, auto-match, a dozen pieces a map read on crops | `prepare.py`, `mountain_report.py` | the same mountain drawn from both sides, its runs named on one map only |
| [Welch Village](#welch-village) | two flat pictures, 1,500 and 1,275 px wide, lines broken for their symbols and names; the front side's thin lines printed in several shades | Monarch's: lines by their ink, a scale per map; `join_names.py` with points through the names that bend | `lines.py`, `names.py`, `prepare.py`, `trail_report.py` | a small web JPEG whose thin lines are found only with several shades per colour |
| [Panorama](#panorama) | PDF strokes and text over two paintings, each line drawn on whole under its name; many runs with two arms or two ways round; the resort's daily snow report | Revelstoke's settings; OpenStreetMap's network (`osm_check.py topo`) and the other panel for the unlabelled ends; `GAPS` between a run's two tops | `regen.sh` | two paintings that show the same runs from opposite sides, runs in upper and lower halves of two colours |
| [Kicking Horse](#kicking-horse) | PDF strokes, runs named only by the number in their symbol; a sheet of ridge photographs, windows on two shared artworks; the resort's grooming report | `prepare.py` reads each symbol's number (outlined digits or text) and each photograph by its drawing steps; `GROUPED`, `WHOLE_LINES`; `matte_pdf_layer.py --replace` | `regen.sh` | runs numbered with a key, never named; artwork placed several times and cropped |
| [Fernie](#fernie) | this season's map only an image; last season's PDF of the same artwork, its lines filled outlines; runs named only by the number in their symbol; two insets; the resort's grooming report | the PDF's lines on the image by one offset (`K`, `OFFSET`), `pdf_outline_lines.py` by drawing steps, `symbols.json` read on crops, `GROUPED`, `WHOLE_LINES`; `ink_check.py` and `line_ink_diff.py` for what changed | `regen.sh` | a new season's map that is only an image, the old PDF of it at hand; insets that repeat the full map's runs |
| [Kimberley](#kimberley) | one vector PDF, its lines filled outlines; runs named only by the number in their symbol; a low-resolution painting; the grooming report a PDF | Fernie's route on one panel, the digits read by shape, the painting from an older PDF | `prepare.py`, `letters.json`, `reports/rcr_grooming_pdf.py` | numbered maps in vectors; Resorts of the Canadian Rockies hills |
| [Apex Mountain](#apex-mountain) | the newest PDF printed flat; the year before's of the same drawing: whole 1 pt strokes, broken at every name; outlined names | registration (recipe D), then Purgatory's reading and joining | `lines.py`, `names.py`, `prepare.py` | two PDFs of one drawing, only the older with live lines |
| [Cypress Mountain](#cypress-mountain) | one mountain a PDF of whole strokes, the other a flat JPEG, larger in last season's copy | strokes (`lines.py`); `ink_lines.py` on last season's copy with this season's changes laid on; `join_names.py`; a panel each | `painting.py`, `lines.py`, `names.py`, `prepare.py` | a resort whose newest map is published in several sizes and kinds; green lines on pale green bands |
| [Bogus Basin](#bogus-basin) | one large vector PDF: strokes whole under outlined names, cat tracks as bands of arrows | A's strokes, Purgatory's reading | `lines.py`, `names.py`, `prepare.py` | cat tracks drawn as tiles; names over unbroken lines |
| [Wolf Creek](#wolf-creek) | one vector PDF: strokes whole under live text; over half its names on no line | Bogus Basin's | `lines.py`, `names.py`, `prepare.py` | lines that lost their names, read on the resort's older maps; names above a ridge with no symbol |
| [Banff Sunshine](#banff-sunshine) | a PDF per mountain, strokes and text, each run numbered; the resort's live report | `pdf_resort.py` per panel, symbols grouped by number, `WHOLE_LINES`; OpenStreetMap's network (`osm_check.py topo`) for the branches | `regen.sh` | runs numbered in their symbols, maps of neighbouring mountains that show the same runs |
| [Lake Louise](#lake-louise) | two JPEGs of about 1,900 px, the front and the back; every run a number in its symbol, and the resort's own numbered run list | the map read on numbered crops (`names.py`), the lines routed; two panels | `regen.sh` | small images with numbered runs and a list to check them against |
| [Castle Mountain](#castle-mountain) | two 7200 px JPEGs of two aerial photographs each, lines 5 to 14 px wide, two photographs partly dimmed | SilverStar's reading and routing at the images' own size | `prepare.py`, `check_lines.py`, `snow_report.py` | a colour's dimmed tone needs its own ink; one line with two names cut by the master plan's heights |
| [Mont-Tremblant](#mont-tremblant) | one PDF, two paintings, names and numbers in outlined letters | `pdf_resort.py` per panel, `letters.json`, `NO_STRETCH_BESIDE`; OpenStreetMap for the branches | `regen.sh` | artwork placed twice on the page, runs of two ratings, glades with and without a line |
| [Mont-Sainte-Anne](#mont-sainte-anne) | two PDFs, one of them with a plan of the summit: strokes, names as text; the resort's report | `prepare.py` names each line by the letters lying on it (`ON`), the few printed off theirs by a point on it (`BESIDE`); `check_lines.py` | `regen.sh` | lines that run on whole under their names, no numbers in the symbols |
| [Bromont](#bromont) | one PDF of two paintings and a summit inset: strokes, names as text, every run numbered in its symbol and in a key; the resort's report | `prepare.py` reads the white numbers in the symbols, `GROUPED`, `ON_CIRCLE`, `MATCH_ENDS`; pointed names kept to check the numbers (`check_lines.py`) | `regen.sh` | runs numbered in their symbols, their names in gaps of their lines or at the end of a pointer |
| [Mont Orford](#mont-orford) | a JPEG of 1440 px; the 2021-22 PDF of the same drawing: strokes, names as text, runs numbered in their symbols; the resort's own list by number | the old page edited as a PDF into this season's map and rendered sharp; strokes read on numbered tiles, joined through the names | `painting.py`, `lines.py`, `names.py`, `check_lines.py` (`OFF`, `LIST`) | a small picture of this season whose older PDF is the same drawing in vectors |
| [Mt. Rose](#mt-rose) | three maps, the newest edition of each a small picture; an older vector PDF of each: strokes broken at every name for the easier runs, only a symbol and a name for the black ones | the PDFs' pages with the newer pictures' pixels where they differ; strokes read on numbered tiles, slopes read down their middles | `painting.py` (`changed`), `lines.py`, `names.py`, `check_lines.py` (`CROSS`) | a map in several drawings with old PDFs, half its runs without a line |
| [Gore](#gore) | this season's PDF flattened; the 2022-23 export with live strokes, outlined names and the bare painting as an image | registration, then the slopes without a line traced on the bare painting (`slope_trace.py`); OpenStreetMap for the junctions | `regen.sh` | half the runs drawn with no line |

## Killington

139 trails (118 on lines, 21 markers) · Vermont · one map · areas: its seven peaks ·
`tools/trailmap/resorts/killington/`.

- **Source:** the resort's 2026-27 map PDF, as skimap.org keeps it (map 46352): one painting with every run, name
  and symbol as vectors on top, the names outlined. The 2025-26 PDF was one flattened image; its map went through the
  line detector, OCR, tile readers and a person's review (`docs/killington.md`).
- **Route:** `prepare.py` (3 pt strokes; two nearly equal blacks print the names, so both are passed to the glyph
  reader; `--max-size 17` for the 16 pt double diamonds), `letters.json`, then `pdf_resort.py`. The names on the
  lines are first a person's: `carry_review.py save` took the 135 reviews of the 2025-26 map and their overlays into
  px of the new image, `names` put each on the pieces lying along it (182 of 311), and `apply` lays the reviews on the
  new pieces and lists what differs. What the review leaves open, `decisions.py` settles.
- **Rebuild:** `regen.sh` (7 s): last season's reviews are taken out, the pieces named, the reviews laid on again. A
  review made on this map (`reviews:import`) has another time, stays, and outranks the one carried over.
- **The map:** difficulty is the line colour (green, blue, black with diamonds on it); maroon lines with a black
  outline are lifts; yellow dots the boundary; magenta bands highlight corridors, not a rating; orange pills
  park features; a red tree icon a glade, often with no line. Names are black text on a white halo in a gap of their
  line, with the symbol at the name's upper end: the line above a symbol belongs to the name below it.
- **What the edition changed:** Cascade Headwall, Downdraft Headwall and Cascade Runout are printed as runs of their
  own; Cascade now runs into Cascade Runout, and Spillway is the short run by the Canyon Quad. Lower Ridge Run and
  Middle Skyeburst were printed before too, but the list had left them out; Sunrise Connector was on neither map.
- **Decisions:** the printed symbol rates every trail, agreeing with the resort's status page (`report.json`) on all;
  a run printed with two ratings (Bear Trax, Great Northern, The Jug, Royal Flush...) keeps the one the review
  confirmed. SKYELARK, EAST FALL, HOME STRETCH, SKYEBURST, RIDGE RUN and WILDFIRE are printed for each part, each
  starting at its own symbol: Upper, Middle and Lower trails, as the status page lists them. Great Bear, Catwalk and
  Northbrook Trail include the blue part the map draws without a name (also the status page's). Peaks follow the page's
  lifts. OpenStreetMap (`osm_check.py topo`) settled the junctions. The Stash, which the review had marked as
  having no line, has the blue one through the park since 2026-12-30 (the owner's call).
- **To review again** (`"changed"` in `review.json`, with why): 20 trails whose line this edition prints otherwise.
- **Checked:** every overlay on 1.9x crops against last season's reviewed lines (`review_diff.py`); every symbol; hover
  375/375.
- **History:** everything tried before this worked, and why it failed, is in `docs/killington.md`.

## Stowe

126 trails (114 + 12) · Vermont · one map · areas Mount Mansfield, Spruce Peak · `tools/trailmap/resorts/stowe/`.

- **Source:** the resort's 2026-27 map PDF, `https://skimap.org/skimaps/view/49172`, page 1: one painting with every
  trail line, label and symbol as vectors on top, the labels outlined (no text). The names and the review were made on
  the 2025-26 one, the same artwork under a lower sky.
- **Route (2025-26):** `extract_pdf_vectors.py` (165 pieces; the orange freestyle lines added with `--append`), 6
  readers on 25 tiles with `prompts/0-new-map.md` (about 15 minutes, 620k tokens), which also read every label's
  symbol, glade icon and area, so `seed_roster.py` built the trail list from the map; 7 pieces cut where they run into
  a differently named trail (`split_pieces.py`); a person's review of every trail (`runs/stowe-readers.json`,
  `runs/stowe-trace.json` are the workflow arguments).
- **2026-27:** the page rendered at the scale and corner that put its lines on last season's within 1 px
  (`editions_diff.py`'s affine), so the record moves over whole: `build.py` gives each of the PDF's strokes last
  season's id and cuts, shifts the proposals and the 125 reviews 6 px, and stops on a line that is new, gone or
  elsewhere (one is: the unnamed green spur by the gondola, `MOVED`). The rest of the changes are lodges, signs and the
  key. New: Midway Park, an orange freestyle area with no line (`ADDED`).
- **Rebuild:** `regen.sh`, from the PDF and `last_season.json` (last season's pieces, proposals and reviews, as they
  were). A person's review made on this map since is kept. `trails.ts` is hand-kept.
- **The map:** glades print no symbol (black by default; the status page, `report.json`, rates Birch Glades green,
  Christie, Mary Mason, Meadows East, Ridge and Whitewater blue, Lookout and Tres Amigos double black); Lower Gulch and
  Lower Standard are freestyle lines; five short connectors print no name (`_unnamed`). On the page and not printed:
  Flagg's Ride, Jug Handle, Upper Toll Road (the map: Toll Road), the carpet. The review showed what to automate next:
  every unanimous proposal and glade was accepted unchanged, and the reviewer's time went to unlabelled short trails
  and runs that share pieces (Crossover, Jake's Ride): hence auto-accept and the trace pass (Part 4).
- **Checked:** the review page, on last season's map; every overlay within 4 px of the reviewed one, and all of them on
  crops of the new; hover 352/354 (Jake's Ride / Crossover share a stretch).

## Okemo

128 trails (124 + 4) · Vermont · one map · areas Okemo Mountain, Jackson Gore · `tools/trailmap/resorts/okemo/`.

- **Source:**
  `https://www.okemo.com/-/aemasset/sitecore/okemo/maps/winter-2025-2026/20251120_OK_winter-trail_map_001.pdf`
  (plain curl works; a browser user agent without a browser's other headers gets an error page; `fetch_pdf.cjs` from
  the trail-map page also works). Page 2, clipped above the partner-logo band, at 3 px/pt.
- **Route:** `extract_pdf_vectors.py` in two passes (green, blue and black at `--max-width 0.8`, then the orange
  parks: 256 pieces; the width cap keeps out the 1.11 pt lifts and the legend's 1.0 pt hatching), names outlined
  glyphs, so 6 readers on 33 tiles (one per column; 69 minutes two at a time, 1.5M tokens), then 5 trace readers on
  22 trails, then a person's review of the 23 pre-filled ones (the other 105 auto-accepted).
- **Rebuild:** `tools/trailmap/resorts/okemo/regen.sh` (12 s) from the archived readings (`readings/`: the tile
  readers' `result_*.json`, Claude's TOMAHAWK PARK reading, the trace readers' `trace_*.json`) and Claude's own
  fixes as data (`decisions.py`, applied by `steps.py`). `trailReviews.json` is the person's 23 reviews, kept
  untouched and checked on every run. `TILES=1 FORCE=1` stops after the pieces and tiles, for a new edition.
- **The map:** a symbol with every glade (in a box with the tree icon: read the key before assuming the glade
  default); parks print only an orange pill (blue by default); TOMAHAWK is printed twice, so Tomahawk Park is its
  own trail; Tree Tap is a park; piece 239 is an unnamed spur; piece 210 is cut at (1599, 552), Challenger above,
  Turkey Shoot below. Two carpet learning areas and a small park are areas with no run: markers.
- **Checked:** `pdf_symbols.py --check`: 120 of 127 symbols match (the other 7 print none, or draw the circle
  differently); diamonds on crops, 29 single and 9 double; the review; hover 376/376.
- **New season:** new pieces have new ids, so the readers and trace pass run again (`runs/okemo-*.json`); a
  person's reviews carry over only once their pieces are mapped to the new ids by position. Next time try
  `pdf_glyphs.py` on the names first.

## Sugarbush

138 trails (111 + 27) · Vermont · one map · areas Lincoln Peak, Mt. Ellen · `tools/trailmap/resorts/sugarbush/`.

- **Source:**
  `https://links.imagerelay.com/cdn/1980/ql/7d66b14e89414d4cb778d19f33660efc/2025-26-Sugarbush_Trail_Map.pdf`
  (curl). One page at 3.5 px/pt.
- **Route:** `extract_pdf_vectors.py` in passes: 0.75 pt strokes in blue, black and green with `--filled` (Out
  Road is a green-filled path with a blue edge), then `--append` pure black (Lower Exterminator, Black Diamond Rush)
  and `--append --min-width 0.9 --max-width 1.1` (Hi & Lo Road), and Snowball as a filled outline (`--outlined`,
  found by the readers); 5 readers on 26 tiles (53 minutes, 1.2M tokens); three SPLITs cut (Jester / Allyn's
  Traverse, Northstar / Lower Northstar, Crackerjack / Lower Crackerjack).
- **Rebuild:** `tools/trailmap/resorts/sugarbush/regen.sh` (20 s) from `readings/` (the five readers'
  `result_*.json` and the Snowball reading) and `decisions.py` (the splits, the unnamed connectors 98 and 106).
  `checks/uncovered_strokes.py` lists any trail-coloured stroke without a piece (here: none).
- **The map:** glades ("wooded areas": tree icon, no line, no symbol) are black by default, 27 markers;
  Riemergasse has only a snowflake (green from its line). The diamonds sit inside the outlined labels, so
  `pdf_symbols.py` finds circles and squares only: `checks/symbol_sheet.py black` was the diamond check (30
  single, 8 double).
- **Checked:** every overlay on crops (no review page from here on, at the owner's call); hover 360/360.

## Jay Peak

88 trails (65 + 23) · Vermont · one map · `tools/trailmap/resorts/jay-peak/`.

- **Source:** `https://jaypeakresort.com/sites/default/files/2026-02/JPR_TrailMap_Winter_2025%2B2026_ToPRINT.pdf`
  (curl with a browser user agent and `Accept: application/pdf`; the trail-maps page itself 404s to curl). The
  page at 4 px/pt inside 9,66,1076,657 pt.
- **Route:** the map draws **no trail lines**: names are PDF text (DIN2014-Bold), each with its symbol just
  before it, so the trail list comes straight from the text and the nearest symbol (`labels.py`, `reading.py`), and
  every overlay was traced along the painted cut by 9 groups of trace readers (about 4 hours and 3.9M tokens in all;
  a session limit killed 8 of the first 12 runs: re-run such groups as fresh workflows with their own output).
- **Rebuild:** `tools/trailmap/resorts/jay-peak/regen.sh` (17 s) from `readings/` (the tracers' outputs, applied
  in the order they arrived: `TRACE_ORDER` in `decisions.py` keeps `trailReviews.json`'s order) and
  `decisions.py` (the two rejected traces, the five glades with no cut).
- **The map:** white text on an orange pill is a park; a name printed with mixed symbols takes the majority, the
  harder on a tie; a name printed several times is one trail running through all its labels (Ullr's Dream 7 times);
  Sis Boom Bah is printed only in the inset; "Lower Lift Linee" is a typo. 23 markers at their labels: the 11 named
  glades, the 5 parks, Sis Boom Bah, and six trails whose label sits in painted trees with no cut (Timbuktu,
  Valhalla, André's Paradise, Staircase, Deliverance, Tuckerman's Chute).
- **Checked:** every trace on a zoomed crop (`checks/audit_sheets.py`, the results in `checks/audit_log.json`); 65
  kept as lines; `checks/markers.py` (every marker on its label); hover 218/218.
- **New season:** everything is traced again; only a person's reviews carry over.

## Whiteface

98 trails (95 + 3) · New York · one map · `tools/trailmap/resorts/whiteface/`.

- **Source:** whiteface.com's PDF sits behind a Cloudflare check (curl and headless Chromium alike); skimap.org has
  the 2025-26 map (map 37629: `https://files.skimap.org/3zz4xytnhpior9rwxwsvb0erylv9.pdf`, title and date match).
  The page at 2.2 px/pt.
- **Route:** the first map matched without readers: vector strokes and every name as text in its trail's colour.
  `extract_pdf_vectors.py --max-width 1.6` (the strokes are 1.43 and 1.5 pt, the default 1 pt would drop them; lifts
  are red strokes of the same widths) gives 162 pieces; four are cut where two trails share a stroke; `labels.py`,
  `build.py` and `reading.py` match the names, `decisions.py` holds the 55 crop decisions.
- **Rebuild:** `tools/trailmap/resorts/whiteface/regen.sh` (14 s).
- **The map:** names are drawn twice on the same spot, first in another colour, then the trail colour (keep the
  latter: the colour is the rating; symbols only tell double diamonds, 7 trails); most names sit in a gap of their
  own line (76 of 102 labels matched by the pieces ending at the text's two ends), so 51 trails get a stretch
  through their name, and four are drawn by their stretch alone; fragments ("Glades", "Cut", "Dot") are joined to
  the nearest label of their colour; "Switchbacks" printed once between "Upper" and "Lower" goes on both; the map's
  "High County Road" is High Country Road. Two glades have no line, nor has Yellow Dot (its two-line name in open
  snow; `NO_LINE`, since 2026-10-07: its stretch had zigzagged through both lines): markers.
- **Decisions:** 20 confirm the automatic name, 8 change it, 27 name pieces it left unnamed; piece 130 is an
  unnamed connector. Kept by piece id (the SHA-256 check guards the file).
- **Checked:** region crops (`checks/audit.sh`), the diamond sheet; hover 288/288.

## Winter Park

173 trails (114 + 59) · Colorado · one map · `tools/trailmap/resorts/winter-park/`.

- **Source:** skimap.org map 47103 (`https://skimap.org/skimaps/view/47103`, the 2026-27 "FINAL" export of
  2026-09-11; curl), and map 36019, the 2025-26 one, for its painting (9000x6375 px; this season's PDF holds the same
  picture at 3600x3904). The new page is the old one drawn 0.777% larger and moved: `align.py` scales it back (a `cm`
  before its contents) and puts the sharper painting in, so the clip (at 3.2 px/pt), every coordinate and decision
  stay. Lines, names and symbols are last season's; Dilly Dally Alley (a name and a square, no line) is new.
- **Route:** strokes and text as at Whiteface, but the name font is a subset with **no ToUnicode map**:
  `get_texttrace()` still gives each glyph's index, and the subset's CFF charset names it by its index in the full
  font (`pdf_labels.py --glyph 316=- --glyph '63=‘'` for the two it can't decode). Lines: 1.25 pt strokes, then
  `--append` blue at 0.95-1.05 pt (White Rabbit, Lower Parkway, Lonesome Whistle, Jabberwocky).
- **Rebuild:** `tools/trailmap/resorts/winter-park/regen.sh` (20 s); `checks/crops.sh` re-renders every audit crop.
- **The map:** five tiers: advanced intermediate (a blue square holding a black diamond, its trails drawn black)
  is black, EX (two diamonds holding a white E and X, told from the black service icons by those letters) double
  black; lines run straight into their names, so a piece whose end sits on a name's own text line continues that
  trail (157 pieces; 6 more ending there belong to another trail); the drawing order groups each trail's labels with
  its strokes (Z to A) but is off by one at group boundaries; 59 names have no line (parks, bowls, painted chutes,
  the Cirque's nine numbered runs from its key, rated EX): markers; a trail printed with two ratings takes the
  majority, the harder on a tie.
- **Decisions:** every one of the 228 named pieces settled on crops, as points on the map (`decisions.py`); 4 unnamed
  connectors.
- **Checked:** region audit in 18 boxes, symbol sheets, the collinear check; hover 401/401.

## Breckenridge

196 trails (157 + 39) · Colorado · one map · `tools/trailmap/resorts/breckenridge/`.

- **Source:**
  the 2026-27 PDF,
  `https://www.breckenridge.com/-/aemasset/digital-experience-assets-library/destination-resorts/breckenridge/mountain-operations/winter-2026-2027/20261103_BR_winter-trail_map_001.pdf`
  (the site refuses curl: `fetch_pdf.cjs`; skimap.org map 47907 is the same file, for curl), SHA-256 checked. Its names
  are outlines; they are last season's PDF's text (skimap.org 39900), kept in the folder with this season's changes.
- **Route:** strokes as at Whiteface, and the names of the 2025-26 PDF's text (`names_2025-26.json`). 0.99 pt strokes in the three colours (dashed ones are
  catwalks and count), four `--exclude` boxes for the legend, lift stats and ad panels: 350 pieces, one cut (piece 249: Lower 4 O'Clock, then Gondola Ski Back), then a second pass for the 8 lead-in stubs of 2.8-4 pt the first
  drops (`--min-length 2.5 --max-length 4 --append`: pieces 351-358, so the earlier ids stay). The decisions are
  points on the map. The image is the page itself: its painting is embedded at 3089x2006 this season (1482x962 last
  season, when the image was matted over the CDN's copy).
- **Rebuild:** `tools/trailmap/resorts/breckenridge/regen.sh` (8 s; 29 s from empty); `checks/crops.sh`
  re-renders every crop the decisions cite.
- **The map:** in the 2025-26 PDF, names are AvenirNextCondensed-Demi; the text holds many copies of each name (curved labels also a
  letter at a time, objects holding several names, two-line names both apart and joined): keep one per spot, drop
  any label whose letters all belong to other, shorter labels; 31 two-line names joined; ligatures read as fi/fl;
  three names printed twice in two colours (the last drawn wins). Lines run into their names (the legend's
  "-◆ Name-"): a piece ends at the name's symbol or text end; the drawing order doesn't group lines with names
  here. EX is two diamonds holding a white E and X (double black); chute names inside a bowl print no symbol and
  take the bowl's; the four parks are blue; three symbol fills are "Terrain Only" lift notes. 92 stretches on 89
  trails, 39 markers, 17 unnamed lines. Two names have two lines: Frosty's Freeway (its stubs into the name, and
  piece 16 beside it, drawn right after them) and Tom's Mom (through its name, and piece 67 from an access gate
  below it); Tom's Mom is in a gap of its own line although 67 runs close below the name (`IN_GAP`).
- **Decisions:** 178 pieces named on crops, as points on the map, each citing its crop (`decisions.py`; the stubs on
  `checks/stubs.py`'s crops).
- **Fixed 2026-10-07** (both were found when its scripts moved into the repo): the image applied the wash and the
  bands twice (10 levels too light where only the painting shows, the bands 27 too dark; now both equal the CDN
  image); the eight stubs were missing, so those overlays stopped up to 12 px short of their lines.
- **Checked:** region audit, symbol sheets; the stubs' 7 trails on overlay-audit cells; `symbol_audit.py` (none off
  its overlay; 4 at an overlay end, each where its run starts); hover 510/510.

## Copper Mountain

127 trails (104 + 23) · Colorado · one map · `tools/trailmap/resorts/copper-mountain/`.

- **Source:** the 2026-27 main map, `https://cms.coppercolorado.com/sites/default/files/2026-11/FY27_Maps_Web_MainTrailMap.pdf` (linked from the resort's winter trail map page; curl), SHA-256 checked. Its lines, names and symbols are last season's; only the terrain parks differ (Red's Backyard gone, Peace Park and Koko's moved).
- **Route:** **lines and names both filled outlines**, no strokes. Names: the glyph fills grouped by shape (a
  signature of the outline's item kinds and chord lengths, unchanged by rotation and size: `glyphs.py`,
  `cluster.py`), each group read once on a contact sheet (`letters.json`, keyed by signature, not by cluster id:
  ids shift whenever a threshold changes), labels as runs of same-colour glyphs (`labels.py`); 11 of the 133 labels are real text (merged by `names.py`). Lines (`lines.py`): each outline rasterised at 6 px/pt and thinned
  to a skeleton (Zhang-Suen), the pixel graph built without the diagonal steps a 4-neighbour path already joins
  (else every staircase forks), spurs under 2.5 pt pruned, polylines traced between forks. Tucker Mountain's lines
  are clip paths filled with a fading image (of each pair, the one with fewer items is the line); a few are plain
  strokes. Map image: `matte_pdf_layer.py` over the embedded 1817x1465 painting upscaled with Lanczos.
- **Rebuild:** `tools/trailmap/resorts/copper-mountain/regen.sh` (33 s).
- **The map:** glyphs drawn twice leave fragment copies (the longest copy wins, of equal ones the last drawn);
  recoloured names are drawn over their old colour (Sno Deal, Carefree); symbols are fills: square, diamond,
  double diamond (an 8-line outline), EX (double black), circle (4 curves); the logo, highway shields, arrows and
  icons are skipped by their boxes (`SKIP`); Boulderado's piece is cut at the COPPER
  MOUNTAIN label. 23 markers, no label stretches.
- **Decisions:** 26 pieces settled on crops (`decisions.py`, by points): the 12 with two names and the 12 with
  none.
- **Checked:** symbol sheets, crops; hover 335/335. `pdf_glyphs.py` (written after) reads the same
  labels today.

## Keystone

148 trails (124 + 24) · Colorado · one map · `tools/trailmap/resorts/keystone/`.

- **Source:**
  the 2026-27 PDF,
  `https://www.keystoneresort.com/-/aemasset/digital-experience-assets-library/destination-resorts/keystone/mountain-operations/winter-2026-2027/20261020_KY_winter-trail_map_001.pdf`
  (`fetch_pdf.cjs`; skimap.org map 46357 is the same file), and the CDN image
  `scene7.vailresorts.com/is/image/vailresorts/20261020_KY_winter-trail_map_001?wid=3287&hei=2669&fit=constrain,1&qlt=95`
  (this season's has the PDF's own name: ask the CDN for it with `?req=imageprops`):
  the whole map flattened at 2.08 px/pt (painting, lines and names), which lines up within 0.6 px.
- **Route:** outlined glyph names as at Copper, but the lines are plain strokes; the first map read with
  `pdf_glyphs.py` (`collect` the fills in the name colours, `sheet` each unread shape, `read` it once, `labels`).
  Lines: 1.5 pt strokes in the three colours (the legend panel excluded), plus `--append` at 0.9-1.1 pt black for
  Roulette and Black Jack (over a 3 pt white casing); one piece is cut, where
  Ina's Way becomes River Run's foot. Map image:
  `matte_pdf_layer.py --background scene7.jpg --flattened` (the CDN image already shows the PDF's three translucent
  layers, among them the 75% Multiply bands and slow zones; until 2026-10-07 they were applied twice).
- **Rebuild:** `tools/trailmap/resorts/keystone/regen.sh` (32 s).
- **The map:** a condensed font (word gaps measured along the reading direction, `--space 0.75`); its capital I is
  the l shape (a word-initial l is an I); comma and apostrophe are one shape turned over; 13 names recoloured this
  season sit over a black copy (keep the last drawn); names printed in other colours are zones (the six orange park names,
  blue; the five gold kids' adventure zones, green): markers; Witchita's and Red's squares sit below their
  rotated names (`MANUAL`); a circle at (181, 1059) is a traffic light. 8 stretches (names in a gap of their own
  line; Cat South Glades is printed beside its line: none), 24 markers.
- **2026-27:** the page has 24 pt more margin on every side (the clip moved with it). New: Tiger Line, Deacon Seat (a
  night park), Tornado Alley; I-70 is I-70 Cross Course (`KEEP_ID`); Modest Girl is blue and on another line; Spring
  Dipper runs on down to Last Chance; Scout, Endeavor, Ski-Daddle and Wombat Chutes got lines; Snake Pit's name was
  moved off Brahma's line and is a marker.
- **Truth:** the trail report (`report.json`: the terrain feed of 2026-12-29): every
  rating agrees with the map's. 16 runs are shown as it spells them, their ids kept (`REPORT_NAMES`, applied as
  `regen.sh`'s last step: the proposals match the reading's names to `trails.ts`): Wichita (printed Witchita), Oh
  Bob, Grays, Two Sled Road, Go Devil - Upper and - Lower, Cat South Glade, Big Horn, Black Forest, ...; kept as
  printed: Jackwhacker (the report's Jackwacker), Ripperoo's (Riperoo's), The Windows (Lower Windows). The five bowls aren't in the report, nor
  Deacon Seat; its Discovery and H&H Mine aren't on the map.
- **Decisions:** points on the map; the match's doubtful pieces were settled on crops.
- **Checked:** region audit, symbol sheets; the report, name by name; hover 396/396.

## Vail

194 trails (173 + 21) · Colorado · three panels: Front Side, Back Bowls, Blue Sky Basin (the areas too) ·
`tools/trailmap/resorts/vail/` (its README is the template for a raster resort).

- **Source:** no vector map: three 2026-27 paintings on Vail Resorts' CDN, `20261014_VL_{front-side,back-bowls,blue-sky}-winter-trail-partners_map_001` (`-1` on the last two) as PNG at `wid=4990`. They are last season's re-exported in slightly different frames: `align.py` puts each back on the 2025-26 image's grid (medians 0.05-0.08 px), so every reading and decision holds. No run changed; the bowls' names moved up to the skyline.
- **Route:** `raster_lines.py` (a strict mask per trail colour; text dropped as glyph-sized parts crowded by other
  glyphs, unless thin like a line; symbols, icon fills and sign-box outlines dropped; dashed roads linked by growing
  their dashes until four or more in a row merge; skeleton; junctions joined straight; `--k 1.75` and `--k 2.7`
  scale the marks on Back Bowls and Blue Sky, drawn bigger), `raster_symbols.py` (a double diamond is a black blob
  with a waist, or two diamonds side by side), then every piece named on review tiles and closer crops.
- **Rebuild:** `tools/trailmap/resorts/vail/regen.sh` (13 s with the detection cached; `FRESH=1` re-runs it;
  `IMAGES=1` the JPEGs, `images.py` saving Back Bowls and Blue Sky smaller).
- **The map:** a run's symbol is printed **on** its line, the name beside it, and the line resumes past the name
  (or the run simply starts at its symbol: check each on a crop); where a run's rating changes, the new symbol is
  printed on the line with no name and counts toward its rating (majority, harder on a tie). Bowls print a name
  and no symbol: markers, black. Stretches the detector broke (a name printed in the line, dashes through
  slow-zone hatching, the stub from a symbol to its parent line) were traced from rough points snapped onto the
  painted line (`snap_trace.py`): 76 stretches. A run drawn at a panel's edge gets an overlay on both panels.
  Sections of one run with another between them are kept apart (`APART`), and Silk Road's gap under the Mongolia lift
  stays open (`GAPS`).
- **Decisions:** as **points** on the pieces, never piece ids (`decisions.py`, `names.py`: raster pieces renumber
  whenever the detector is re-tuned); about a third of 550 pieces matched a symbol automatically, the rest settled
  on about 30 review tiles; `add.py` records a decision.
- **Checked:** region audits per panel, `symbol_audit.py` (it found 33 gaps after the region audit had passed: a
  short stub doesn't show at 1.3x), every diamond on a sheet (a single diamond touching its own line's end passed as
  a double twice; bus-route marks passed as singles); hover 336/336 on the Front Side, 157/157 on Back Bowls, 71/71
  on Blue Sky. Cookshack's second diamond has no line of its own: its overlay is the line it is printed beside.

## Hunter Mountain

70 trails (66 + 4) · New York · one map · `tools/trailmap/resorts/hunter/`: **the template for a PDF of strokes
and text** (`resort.py`, `decisions.py`, `header.txt`, `regen.sh`, all run by `pdf_resort.py`).

- **Source:**
  `https://www.huntermtn.com/-/aemasset/sitecore/hunter/maps/winter-2025-2026/20251122_HU_winter-trail_map_001.pdf`
  (`fetch_pdf.cjs` from the trail-map page). The painting is vectors too (246,000 drawings: rendering takes 30 s).
  The 2026-27 PDF (`.../regional-east-resorts/hunter/mountain-operations/winter-2026-2027/20261228_HU_winter-trail_map_001.pdf`,
  not yet linked by the page on 2026-12-30) is a flattened export at 78 dpi, its names in another font that run into each
  other: compared with the app's map, every name, line and symbol (73 of 73 by colour) is the same, and only the tubing
  area's sponsor logo is gone, so the data and the sharper image stay. Look again if the page links a better export.
- **Route:** `extract_pdf_vectors.py` (0.38 pt strokes in the three colours, `--min-length 0.8`: ten real stubs
  between a symbol and the next trail are under 4 pt), `pdf_labels.py`, `pdf_symbols.py --rounded` (rounded
  corners; a double diamond is one outline), `pdf_resort.py hunter`.
- **Rebuild:** `tools/trailmap/resorts/hunter/regen.sh` (48 s with images).
- **The map:** every trail line runs into its name, printed in a gap of the line with its symbol at the uphill end;
  names are FuturaPTCond-Medium 3.8 pt text, drawn twice (a halo), curved ones also a letter at a time, and two
  names that sit together also as one object (TAYLOR'S RUN WHICH WAY GLADES): keep one copy of each; four names in
  two parts (`JOIN`: UPPER EAST / SIDE DRIVE, MAD / BOX). Glades print a tree icon, a diamond and no line: markers.
- **Matching:** each name end (past its first or last character, or its symbol) takes the nearest piece end within
  4 pt, preferring the symbol's colour; a piece from one name's text to the next name's symbol belongs to the first;
  then continuations. 127 of 129 pieces named so; 2 settled on crops; 66 stretches through the names.
- **Checked:** crops, symbol audit; hover 202/202.

## Cranmore

68 trails (10 glades) · New Hampshire · one map · areas: the lift each run is skied from, since the resort lists its trails by difficulty alone ·
`tools/trailmap/resorts/cranmore/`.

- **Source:** the 2026-27 map on cranmore.com/trail-map (plain curl), a PNG of 1368 × 1296 px, shown as it is; skimap.org 49286 is the same file. Older ones
  there: 25334 (2023-24, a PDF with every line a stroke), 30370 (2024), 24444 (2022).
- **Tried first: the 2023-24 PDF's strokes on this image (Attitash's way).** The painting registers to 0.17 px, but the lines don't: this season's were drawn
  again, up to 4 px from the old ones and not all alike, so no one fit put more than two thirds of them on the ink. Check the lines, not only the painting.
- **Lines (`lines.py`):** Monarch's method: `ink_lines.py` on a copy twice the size, in blue, green and black. The ends are made straight, since the
  skeleton leans into a stroke's corner there, and followed as far as the ink goes, or to the next line (`straightened`); eleven short pieces and the four
  orange parks are given by hand and centred on their ink.
- **Joined (`names.py`, `join_names.py`):** numbered tiles. Where one of the map's yellow suns covers a line's end, the end is the old PDF's.
- **Whose line:** the one blue stroke on the right side is Lower East Slope's down to Lower Schneider's end and Upper Tommy's Trail's below, as in
  OpenStreetMap. The green line from the foot of Upper Beginner's Luck is Outta Luck's top. Hurricane, North Conway and Split Decision start side by side at the
  top of the Lookout Triple.
- **A name on an open slope, no line:** K-Connector, K1, East Branch, Southway, Quick Way, Lower Tommy's Trail and Rockhopper: the stretch along the name.
- **Gibson Chutes Glades:** one name and four numbered openings: a line down the middle of each. **Markers:** the six other glades without a line, Beginner
  Basin and Gentoo Lane.
- **Left out:** the purple dashes, uphill routes (Mountain Road is one); Race Finish, a place.
- **Names and ratings:** the map's, with Easy St. written out. The report has Quickway, Red Line Glade and Gibson Chutes, and leaves K1 out. Names without a
  symbol are rated by their letters' colour; Gentoo Lane, in black letters, by the report.
- **Truth:** the snow report (`report.json`, by `trail_report.py`) has 67 trails, all on the map, with the same rating wherever it gives one.
- **Heights:** the ground at the top of each lift (`lift_tops.py`).
- **Checked:** every overlay on zoomed views of the whole map; `ink_check.py`: only the four chutes, which the map doesn't draw, lie off their ink, and no line's ink
  is without a run; hover 188/188; the app check; a rebuild from an empty work folder, byte for byte.

## Attitash

76 trails, four of them markers (glades) · New Hampshire · one map · areas: the two peaks its trail report lists the runs under · `tools/trailmap/resorts/attitash/`.

- **Source:** the 2025-26 map, still the one on attitash.com's trail map page. Its PDF is flat; Vail Resorts' image server has the picture at 4990 px across
  (`20251226_AT_winter-trail_map_001`, with `fmt=png-alpha&wid=4990`), sharper than the PDF's. skimap.org has the 2023-24 map's web export (map 25217) with
  every line a stroke and the names outlined.
- **Lines (`lines.py`):** that export's strokes laid on the image, a median of 0.22 px off its painted lines. Two things are new since: Hunky Dory's two
  short lines and the top of Arcade, traced by the middle of their ink. A stroke drawn twice and two stubs under Arcade are dropped.
- **Names:** `join_names.py`, read on numbered tiles (`names.py`), as on Apex. A first part is turned by the nearest ends, wrong for Middle Highway's bend: points down its name settle it (Red
  Lodge's Drainage). Middle Ptarmigan, Carrigan and Snowbelt have a dash of line or none: the stretch along the name.
- **Whose line:** by OpenStreetMap (`osm_check.py topo`): Tightrope ends at Upper Far Out, where Spillway takes over; Upper, Middle and Lower Highway meet at
  Middle Ptarmigan and at Grandstand. `names.py` lists them.
- **Parks:** Arcade and Ski-Ball are orange pills with a name, shown blue. The pill by Attitash Lodge has none: it is the one park on that peak, and
  the report has one there, Ptarmigan Park.
- **Glades:** a brown sign without a rating, no line: markers, rated as in the report (Barksville blue, the other three black).
- **Names:** the map's, with U., M., L. and St. written out: Stony Brook, Wilfred's Gawm, Snow Dancer, Cub's Cut and Crawford Path, where the report has Stoney
  Brook, Wildfred's Gawm, Snowdancer, Cubs Cut and Crawfords Path.
- **Truth:** the trail report (`report.json`) has the same 76 runs, every rating the same. OpenStreetMap has 69 of them and rates four otherwise, in whole or part: Bear Notch
  Pass, Upper Far Out, Barksville Glade and Illusion.
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); hover 220/220; the app check; a rebuild from an empty work folder, byte for
  byte.

## Wildcat Mountain

48 trails (47 + 1) · New Hampshire · one map · `tools/trailmap/resorts/wildcat/`.

- **Source:** this season's PDF outlines the names and flattens most lines into the painting, but skimap.org's
  earlier export of the same artwork (map 33684, `https://files.skimap.org/w18ct5ihtid1a6eekf9icq9qaqtj.pdf`) has
  3.27 pt strokes and real text. The map image is this season's from the CDN
  (`20251226_WC_winter-trail_map_001`), registered to the old page within 0.2 px (a 23.77 pt bleed, scale 1.0000).
  Every old name lands on the same outlined name in this season's page, and this season prints no other.
- **Rebuild:** `tools/trailmap/resorts/wildcat/regen.sh` (8 s).
- **The map:** names are printed along their line (no gap), and **one stroke often carries several runs** (Upper,
  Middle and Lower Lynx; Top Cat and Starr Line; Cat Track, Middle Wildcat and Bobcat): `MATCH_ENDS = False`, a name
  along a piece still names it (31 pieces), the rest settled piece by piece on contact sheets (`piece_sheet.py`):
  20 decisions, 3 unnamed links, 9 cuts. Labels beside their line point at it with an arrow; Lower Cat Track's
  arrow points at Wild Kitten's line, so its overlay is that stretch (`TRACED`). Symbols are 10-15 pt and rotated
  (`pdf_symbols.py --max-size 16`); the green FIRST AID CENTER lettering is in the trail green (`--exclude`); the
  tree-skiing areas print a diamond and no name, so they aren't trails here (the map counts 48). No double diamonds.
- **Checked:** contact sheets, crops; hover 142/142.

## Sunday River

137 trails (116 + 21) · Maine · one map with three insets · `tools/trailmap/resorts/sunday-river/`.

- **Source:** the PDF on sundayriver.com's resort maps page (`https://www.sundayriver.com/resort-maps`, the
  2023-24 artwork, still current; on cdn.sanity.io): the main map and three insets (North Peak's back side, Merrill
  Hill's front side, the South Ridge base) on one vector page.
- **Route:** `prepare.py` (lines per group at its own width and cut to its frame: 1 pt on the main map, 0.49 pt in
  the North Peak inset, 1.53 and 2.04 pt in the others; the main map's lines cut out of the insets; White Heat is a
  filled-and-stroked path, `--filled`), `pdf_glyphs.py` (163 shapes read on four sheets, `letters.json`; word gaps in
  points and each inset's letters their own size, so labels are joined once per scale), `pdf_resort.py`.
- **Rebuild:** `tools/trailmap/resorts/sunday-river/regen.sh` (18 s).
- **The map:** names sit on label boxes over their lines, so a name names the line it is printed along
  (`MATCH_ENDS = False`; the nearest one in the crowded inset, `ALONG_NEAREST`); black names print a single or double
  diamond (`--double-dist 1.7`: this map's two diamonds have a gap), green and blue ones no symbol; a glade's
  diamonds sit above the middle of its name (`SYMBOL_CENTRE`). Three names are in other shades (BEAR PAW, the
  inset's ROUNDABOUT, DOUBLE BLIND's dark-grey diamonds): tally every small fill colour. A few names are real text
  (UPPER and LOWER prefixes, Merrill Hill's), joined to their glyph names. Labels drawn outside their clip are hidden:
  dropped.
- **Decisions:** 154 pieces named by the name along them, 19 settled on crops, 10 cuts (one line often carries an
  upper and a lower run: Risky Business, T72, Caramba, Vortex, Air Glow; cut between the labels where another line
  crosses); the inset's two such lines labelled without Upper/Lower stay unnamed rather than become a third trail;
  Prism's lower stub is unnamed (`trails:apply` would bridge it straight across the trees to its inset part). 18
  glades and three other names with no line are markers.
- **Checked:** crops, symbol audit; hover 369/369.

## Sugarloaf

175 trails (127 + 48) · Maine · one map · `tools/trailmap/resorts/sugarloaf/`.

- **Source:** two PDFs on cdn.sanity.io (curl). The 2026-27 one, linked from `https://www.sugarloaf.com/mountain-report`,
  is one flattened 2125x1838 JPEG: the map image, enlarged to 2.5 px/pt. The 2025-26 one (the trail-map page that linked it
  is gone, the file is still served), the same page as vectors, gives the lines, names and symbols: the new edition is
  in the same frame (0.35 px) and redraws no line. What it changes: Drop Line is green with one circle and a small
  park (a double black diamond before: `SYMBOL_FIX`), Boomer Glade's circle moved (`MOVED_CIRCLES`), icons.
- **Route:** `prepare.py`: lines (1.2 pt green and blue strokes, 1.15 pt black, the Golden Road's orange dashes; the
  legend's other dashed routes, not in the key, left out; its blue dashed logging roads come in with the blue),
  names (outlined glyphs, 222 shapes read on sheets, `letters.json`; the east side's names are text,
  GillSansNova-Bold), symbols (double diamonds drawn as one outline up to 11.6 pt tall: `collect --max-size 12`;
  glyphs read as `*` are icons and make no names), then `pdf_resort.py`.
- **Rebuild:** `tools/trailmap/resorts/sugarloaf/regen.sh` (27 s).
- **The map:** glades and connecting trails are **red numbered circles** referring to the key under the map, read
  into `resort.py` (`KEY`): a one-digit circle is a lone glyph (`labels --single red`), 6 and 9 are one shape
  turned over (the half holding the loop decides), each circle becomes a name at its centre; a circle printed on a
  line names the unnamed line under it (`ON_CIRCLE`), one in the trees is a glade (`GLADES` where the name doesn't
  say so). Other names sit in a gap of their line, the symbol past one end (`SYMBOL_REACH` 12 pt). The Snowfields
  (the summit) is drawn again in a raster inset with its lines baked in: each of its ten lines traced from rough
  points snapped onto the black line (`snap_trace.py --rgb 20,20,25 --tol 45 --r 6`) through its label (`TRACED`).
  Markers with no symbol and no line take `DEFAULT_SYMBOL` (the back side's five chutes, circles 70-74, double
  diamond as every Snowfields run; West Sluice Chute single, as its neighbours); Winter's Way Ext.'s double diamond
  sits above its circle, out of reach (`SYMBOL_OF`).
- **Decisions:** 176 pieces named by the name at their end, along them or the circle on them; 78 settled on crops
  (links between runs, a stub between two labels, a line two runs share).
- **Checked:** crops, symbol audit; hover 429/429.

## Smugglers' Notch

82 trails (68 + 14) · Vermont · one map · areas Morse, Madonna, Sterling · `tools/trailmap/resorts/smugglers-notch/`.

- **Source:** `https://www.smuggs.com/wp-content/uploads/2024/11/trailmap_2425.pdf` (linked from the trail-map page;
  the 2024-25 artwork, still current; curl): one vector page over a painting of 2356x1596 px for 1695x1147 pt, matted
  over a smooth upscale.
- **Route:** `prepare.py` (3.44 pt strokes; the parks are 7.46 pt orange lines, class `freestyle`), `pdf_glyphs.py`
  (white glyphs on label boxes in the run's colour, 103 shapes; n and u are one shape turned over, and so are ! and
  i: `labels --turned nu --turned '!i'`; Bud's Way and the Howie's of Howie's Wanderer are white text),
  `pdf_resort.py`.
- **Rebuild:** `tools/trailmap/resorts/smugglers-notch/regen.sh` (23 s).
- **The map:** **the rating is the colour of the name's box** (`COLOR_SYMBOL`); experts' runs print chains of two
  or three black diamonds on the line (double black). A box sits on its line, or off it with a thin leader (0.99,
  1.17 or 1.46 pt, some filled-and-stroked) to the line or to a hollow circle (a glade); each leader's end becomes a
  name there, a few points short of its line (`ON_CIRCLE` 3.5); a box is tested against its outline, not its
  bounding box (rotated boxes). One line carries Upper and Lower Drifter: cut between the labels. An expert line
  from the Madonna summit to Catwalk prints a double diamond and no name, and the report has no other expert run:
  unnamed.
- **Report:** smuggs.com's Winter Report lists every trail with its rating and mountain: all 80 trails it shares with
  the map agree (its Burton Riglet Park is the map's Burton Treehouse Riglet Park; Sir Henry's Learning Hill is
  printed only as a place, left out; Bud's Way is on the map only). Areas as the report groups them (`area()`,
  `AREA_OF` for names that cross between mountains); Midway prints a green box and a blue one lower down: `RATING`
  takes the report's Easy.
- **Checked:** crops, symbol audit; hover 218/218.

## Whistler Blackcomb

231 trails (209 + 22) · British Columbia · three panels: Both mountains, Symphony, Glacier · areas Whistler,
Blackcomb · `tools/trailmap/resorts/whistler-blackcomb/` (`PANELS` in `resort.py`, each panel's settings and
decisions in `panels/<panel>/`).

- **Source:** the 2026-27 "Mountain Atlas" PDF, as skimap.org keeps it (map 49838, exported 2026-11-26;
  whistlerblackcomb.com's trail-maps page has `20261123_WB_winter-trail_map_001.pdf`, three days older, its closed area
  on Whistler Bowl drawn wider): both mountains on page 2, and on page 1 two insets that draw terrain the main map
  leaves out (the Symphony Amphitheatre, the Blackcomb Glacier); a third inset repeats 7th Heaven and is left out. The
  images are the vector layers matted over upscales of the low-resolution paintings.
- **Route:** `prepare.py` (1.07 and 1.6 pt strokes in two greens, blue, black and purple, 0.8 and 0.6 pt on the
  insets; the parks' solid orange lines with `--solid`, since the same orange dashed is an access route, the boundary
  or cliff hatching; a stroke drawn twice gives one piece; a stroke past an inset's frame is cut at it; closed
  outlines such as Tree Fort split at their farthest point), names (252 glyph shapes and some text; labels hidden
  under a later one with other text, last season's names, are dropped; one glyph run holding two names is cut,
  `SPLIT`), `pdf_resort.py whistler-blackcomb` (all three panels, one trail list).
- **Rebuild:** `tools/trailmap/resorts/whistler-blackcomb/regen.sh` (47 s).
- **The map:** a glade is a black line under white dashes (`GLADE_LINES`); diamonds drawn twice made false double
  diamonds until `pdf_glyphs.py` dropped coincident copies (notched double diamonds `--even 1.6`, small diamonds
  `--sym-min 2.2`, a rounded double diamond and the insets' rectangle squares in `odd_symbols()`); names printed
  both in a gap of their line and beside it (`NO_STRETCH_BESIDE`); names printed twice with different symbols are two
  runs (`RENAME_AT`: Seppo's / Seppo's - Lower, Mainline - Upper / Lower), with the same symbol one (`RENAME`:
  Greenline, Kadenwood Trail); Expressway is a run on each mountain, two trails (`RENAME_AT` + `DISPLAY`); Rabbit
  Tracks is printed over its own line (`LABEL_LINE`); The Glades is a groomed run, not a glade (`NOT_GLADES`).
- **Truth:** the resort's ArcGIS run layer (`Ski_Runs_GDB`: names, ratings, run lines; the scripts are in
  `tools/archive/whistler-blackcomb/truth/`): not on the map's projection, but an affine fit to the named lines
  around a junction puts it within about 20 px, so where two trails' pieces meet on the map their GIS runs should
  meet too. Ten meeting points didn't, six of them naming errors (Sunset Boulevard below Sunnyside Up, Camel Humps
  beside the Harmony Express, White Light under Straight Shot's label, Big Easy below Over Easy, Sidewinder's start,
  the GIS's Peak Traverse and Pig Alley, links the map doesn't name). The trail report (terrain feed) has every name;
  Big Easy (map blue, report green) and Harmony Horseshoes (map single, report double) kept as printed; Flute Bowl,
  North Flute Bowl and Glacier Road print two ratings: the report's. Defaults: Showcase Bowl and Brownlie Basin
  black; Magic Castle, Tree Fort and Kid Trail green; Enchanted Forest and School Yard blue; the parks blue.
- **2026-27:** the same artwork, its main map in place, the insets' art slid inside their frames (Symphony's 9 pt up,
  the Glacier's 9 pt up and left: their points moved with `convert_points.py`). The black, orange and one green ink
  each a hundredth off, enough to lose every black line and name until their keys in `prepare.py` followed. The
  Showcase T-bar is a quad: Showcase, Glacier Drive, Crystal Traverse and Rock Alley redrawn around it, and Pumpkin
  Way new, the loop past the quad's foot (in no other source yet: told from Crystal Traverse by OpenStreetMap's and
  the GIS's line for that one). Kid Trail and Blow Hole are no longer printed. Whistler Bowl and West Cirque lie in an
  area marked closed for 2027: kept.
- **Decisions:** 379 pieces named by the name at their end or along them or on crops, 22 not trails, 16 cuts.
- **Checked:** every overlay on its own crop, one cell per trail (it found the parks' own lines, Dave's Day Off's
  top, the Symphony summit loop as Jeff's Ode to Joy's, the two Expressways); every diamond on the symbol sheets;
  hover 614/614 on the main map, 56/56 on Symphony, 21/21 on the Glacier.

## Park City

345 trails (252 + 93) · Utah · one map with an inset · areas the two sides, as the report groups its lift pods ·
`tools/trailmap/resorts/park-city/`.

- **Source:**
  the 2026-27 PDF parkcitymountain.com's trail-maps page links (`20261130_PC_winter-trail_map_001.pdf`, on Vail
  Resorts' new path, `/-/aemasset/digital-experience-assets-library/destination-resorts/<resort>/mountain-operations/winter-2026-2027/`;
  `fetch_pdf.cjs`): one page with the Park City side, Canyons and the High Meadow Park inset (a kids' area, redrawn
  larger). Its paintings are about 1 px/pt, so `matte_pdf_layer.py --resample` swaps each for a Lanczos upscale and
  renders the page as it is (the inset's painting stays clipped to its frame).
- **Route:** `prepare.py` (1.14 pt strokes in green, blue, two near-blacks and the parks' orange; 1.54 and 1.57 pt in
  the inset, cut to its frame; an easier way down is its run's line drawn dashed; the short bits the map redraws
  over crossings' halos are dropped, 90 of them), `pdf_glyphs.py` (122 shapes; 6 and 9 one shape turned over:
  `--turned-hole 69` decides by the half the hole is in), `pdf_resort.py`.
- **Rebuild:** `tools/trailmap/resorts/park-city/regen.sh` (34 s).
- **The map:** the symbol before the name; names in two or three parts joined (`JOIN`); bowls and tree areas in grey
  ovals with their diamond under the oval (`SYMBOL_OF`); expert lines through the trees print a double diamond and a
  name and no line: markers. Names printed in a gap of their line or beside it (`NO_STRETCH_BESIDE`); a name on two
  or three lines between its symbol and its line gets a traced stretch from the symbol through it to the line (8,
  `TRACED`); Wapiti and Flying Salmon at the inset's top edge have no line: dropped by point (`DROP`).
- **Truth:** the report (a Common Crawl capture of the terrain page, March 2026): every name with its rating and
  lift pod; all 345 trails agree with it, and its spellings replace the map's abbreviations (`RENAME`: 10TH MTN,
  MID-MTN, MEN'S SL, LADIES' SL; HARMONY is its Lower Harmony, PINECONE its Pinecone Bowl). Which run owns a line
  between two names: the drawing order (`pieces.py seq`) and OpenStreetMap's runs (`osm_check.py`) settled Sundog
  below its symbol, Willow Draw's run-out, Panorama below its second name, Silverado, Elk Dance down to Upper
  Harmony's arrow, Blaster's line, Chrome Alley.
- **Decisions:** 446 pieces named by the name at their end or along them, 97 settled on crops, 12 not trails (four
  links and two run-outs the map doesn't name, lines entering the inset, a leader, an arrowhead), 5 cuts (one where a
  junction falls between two drawn points and `trails:apply` would bridge the wrong way: Raptor Way onto Sunrise).
- **Checked:** every overlay audited on crops, every symbol against its overlay; hover 848/849 (the one is on the dashed stretch
  Sunrise and Raptor Way share, where rounding decides which of the two names shows; a tap lists both).

## Palisades Tahoe

247 trails (124 + 123) · California · three panels: Palisades, Alpine front, Alpine back · areas the two mountains ·
`tools/trailmap/resorts/palisades-tahoe/`.

- **Source:** three PDFs from palisadestahoe.com (`/-/media/palisades-tahoe/pdfs/trail-maps/...`; curl): the
  Palisades side and Alpine's front and back. The two insets the Palisades side refers to (Shirley Lake and
  Silverado; Gold Coast to High Camp) are not published, so the runs only they show are left out. An Alpine trail
  drawn on both Alpine panels opens the first that draws it.
- **Route:** `prepare.py` per panel (1.26 pt strokes on the Palisades side, 1-1.1 pt on Alpine's, whose front's
  black runs are pure black unlike the names' near-black; Alpine's back draws every stroke twice: one piece; a stroke
  hidden under a later one of another colour along its whole length gets no piece), `pdf_glyphs.py` (black glyphs in
  one condensed font on all three maps, 142 shapes; word gaps 1.8 pt on the Palisades side and 0.9 on Alpine's, read
  off a histogram of glyph gaps; d and p one shape turned over, `--turned-hole dp`; glyphs drawn out of turn,
  `--reorder`), `pdf_resort.py`.
- **Rebuild:** `tools/trailmap/resorts/palisades-tahoe/regen.sh` (20 s).
- **The map:** the Palisades side draws squares as rectangles (`--rect-squares --even 1.8`), Alpine's symbols have
  rounded corners (`--rounded`), a double diamond is one notched outline up to 14 pt; some symbols print above or
  below the name's middle (`SYMBOL_CENTRE`); the High Camp gates are numbers in boxes, named Gate 1 to Gate 8 by
  `EXTRA`. Main, Extra, Chimney and National are named in the sky above their chutes, each over a short line
  hanging from its symbol: no stretch along those names (`NO_STRETCH`), nor along Attic's or Broken Arrow's;
  Bottleneck Gully's two-line name sits in a gap of its line: `TRACED` runs through it.
- **Truth:** the trail report (the resort's mtnfeed feed, `tools/trailmap/reports/README.md`): all 247 trails'
  ratings and mountains agree but two (Gold Coast Ridge isn't in it; the back side's Shooting Star, a square, isn't
  its green run at High Camp); its spellings replace the map's (`RENAME`: D-5 to D-8, G.S., Ladies Slalom, The Face
  Cliffs); Rock Garden, Yellow Trail, Sun Bowl and Summer Road are runs on both mountains, two trails each
  (`DISPLAY`). CII Ridge and Cornice Bowl print no symbol (black lines); Gunner's Knob, High Traverse, South Face
  Access (black) and Sandy's Corner (blue) take the report's rating. Settled with the drawing order and
  OpenStreetMap: Jagged Edge past its diamond, the arrowed Lost Lake Loop, Home Run leaving Mountain Run's line at a
  fork (`CUTS`), Burkhart's, Main Backside, Werner's Schuss down the Boomerang loop.
- **Decisions:** 234 pieces named by the name at their end or along them, 54 settled on crops, 4 not trails, 1 cut,
  1 traced stretch; 123 markers (bowls, chutes, faces, cliffs, glades, pockets, the gates).
- **Checked:** every overlay audited on crops, every symbol against its overlay; hover 287/287 on the Palisades
  side, 149/149 on Alpine's front, 77/77 on its back.

## Big Sky

322 trails (286 + 36) · Montana · three panels: the main map of its three mountains, the South Face and Bowl insets ·
areas Lone Mountain, Andesite Mountain, the Spanish Peaks · `tools/trailmap/resorts/big-sky/`.

- **Source:** three 2026-27 PDFs on the resort's trail-maps page (a Sanity site: the files are on cdn.sanity.io named by their SHA-1; curl works), and the 2025-26 South Face one for its names, outlines this season (`prepare.py` puts its text on the new page). The main map's page moved and many lines were redrawn: the decisions were moved with `editions_diff.py`'s fit and `convert_points.py`, then every changed line looked at.
- **Route:** `prepare.py` per panel (each page rendered over an upscaled painting; 1.4 pt strokes in the four
  colours; the main green and blue routes 3.5-4.9 pt wide with their centre lines drawn again, copies dropped; the
  insets' lines 2.1 pt, some drawn twice at two widths: one piece; the pink real-estate access trails read as green;
  a few lines are thin filled ribbons, read by their centre lines, from each point of one side to the nearest of the
  other; lines past an inset's frame cut at it), names as text (`pdf_labels.py`; curved names also drawn a letter at
  a time, joined), symbols as fills (one path, or a cluster of overlapping ones), `pdf_resort.py big-sky`.
- **Rebuild:** `tools/trailmap/resorts/big-sky/regen.sh` (29 s).
- **The map:** the map prints capitals, so `NAMES` (the report's names) matches a printed name by its letters alone
  and shows the report's spelling; a name printed twice for two runs is renamed by where it is printed (`RENAME_AT`:
  Calamity Jane, Take a Bough, Powder River upper and lower); a run marked only by its symbol is named there
  (`EXTRA`: PB & J Way's double square); a symbol nearer another name than its own, or at the top of its line away
  from the name, is given to its name (`SYMBOL_OF`); two runs leaving one line below a symbol they share take it by
  default (`DEFAULT_SYMBOL`). Names are printed along their own line with the symbol at one end; where one name's
  end lies at the end of a piece another name runs along, the piece is the second name's (`ALONG_FIRST`). DTM is
  Don't Tell Mama; CLASS 4, 5, 6 are the report's Whitewater chutes. Ratings: advanced intermediate (two blue
  squares) blue; expert and high exposure (a triple diamond outlined in red) double black.
- **Truth:** the trail report (`/api/reportpal`, `report.json`: name, area, rating as of 2026-12-29): all 322 trails' ratings and mountains agree but seven it doesn't list (17 Green, Lost Frontier, Gullies Traverse, Oglala, the three Whitewater chutes). Runs it renamed keep their ids (`KEEP_ID`). Settled with the drawing order and OpenStreetMap: 12 strokes carrying two runs or a run and a link (`CUTS`: Stillwater Traverse and Meriwether, Rips and Great Falls Gully, Lazy Jack and Cinnabar, ...).
  `pdf_overlaps.py` found lines drawn on under others (Sacajawea's under Yellow Brick Road's wide line, Lone Wolf's
  inside White Wing's, Yellow Mule's under Lupine's; Liberty Bowl's and Ace's along the traverses they leave): each
  stops where it meets the other line (`TRIMS`).
- **Decisions:** 336 pieces named by the name at their end or along them, 53 settled on crops, 32 not trails (links,
  access lines, a run-out, the traverses under the Headwaters' triple diamonds, OpenStreetMap's Big Horn Cut-Off).
- **Checked:** every overlay on crops, every symbol against its overlay; hover 747/747 on the main map, 125/125 on
  the South Face, 133/133 on the Bowl.

## Heavenly

134 trails (79 + 55) · California and Nevada · two panels: California and Nevada, Top of Gondola · areas the report's
California, Nevada, Top of Gondola · `tools/trailmap/resorts/heavenly/`.

- **Source:** the 2026-27 map PDF, as skimap.org keeps it (map 51080, one page; skiheavenly.com shows the map only as
  an image and links no winter PDF). Its two paintings are the two panels, each its part of the page. (Until 2026-27:
  the site's 2024-25 image, with the lines and names of the 2022-23 PDF, map 23043, registered on it: recipe D.)
- **Route:** lines are **filled outlines**: `prepare.py` reads each by its centre line (split at its two farthest-apart
  points, each point of one side paired with the nearest of the other), chains a dashed line's outlines (one fill, one
  outline per dash) in drawing order, skips arrowheads (two curves and a notch), and skeletonises an outline with more
  area than one line of its length (two lines drawn as one) or one that hooks back (Skyline Trail's end: its
  farthest-apart points aren't its ends, so the pairs came out far too wide). The names' letters are dark outlines
  too: a dark outline is a line only if it is long. The green circles' rings are outlines as well, shorter than any
  line. Names: `pdf_glyphs.py` (M and W one shape turned over, `--turned WM`; O and zero alike, a word with letters
  takes O; circles drawn with 16 curves, `--circle-curves 16`; a double diamond is two diamonds one above the other,
  `--double-dist`), and live text for the names this edition adds or changes (`pdf_labels.py`).
- **Rebuild:** `tools/trailmap/resorts/heavenly/regen.sh`.
- **The map:** **most runs have no line**: the name is printed along the painted cut, the symbol before it, and
  the stretch along the name from its symbol is the run's overlay (`LABEL_LINE`); a name on two lines gets a traced
  stretch instead. Bowls, faces, woods (glades), Mott and Killebrew Canyons' 21 named chutes (no symbol: the
  canyons' double diamond, `DEFAULT_SYMBOL`), the parks and the learning areas are markers. `JOIN` picks a name's
  parts by where they are printed (GALAXY is printed for the run and for its woods). A name printed on both panels as a
  marker gets it on the first one: dropped there when the inset prints it larger (Black Bear, Red Fir).
- **2026-27:** ten runs are divided into an upper and a lower part, each with its own name, as the report has them:
  the upper part keeps the whole run's id (`KEEP_ID`). Where a line carries both, it is cut at the lower part's
  square, a lift's foot or the crossing between the two labels (`CUTS`). Renamed: Express Line is Sky Express Line.
  New: Ridge Way (a line with no name last season), Sky Chute 2, Galaxy Woods, Pinnacle Glades, Groove Trail, Pioneer
  Trail, The Meadow, Boulder Carpet Run, Black Bear Hollow, Red Fir, Canyonland Left. Upper Perimeter's line is now
  Nevada Trail's, Sand Dunes' Comet's; Upper Mombo, Upper Powderbowl, Galaxy Line and Orion's Belt are gone.
- **Truth:** the trail report (`report.json`: two Common Crawl captures of the terrain feed, 2025-26's and 2024-25's;
  `tools/trailmap/reports/feed_trails.py` rebuilds both), which already listed the runs in their two parts. Every
  rating and name agrees with it; only the tubing hill is left out. The lines at the top of the gondola were settled
  with OpenStreetMap's one-way runs.
- **Decisions:** 82 pieces named by the name at their end or along them or on crops, 6 not trails (arrows and ways
  with no run name), 9 traced stretches under names on two lines, 2 gaps left open (`GAPS`: Silver Spur's under Upper
  Von Schmidt's name). The Top of Gondola area's elevation is the Tamarack Express top, 9,725 ft.
- **Checked:** every overlay on crops, every symbol against its overlay (Nevada Trail's upper square and Sky Chute 2's
  circle are printed 28 and 25 px beside their lines); hover 290/290 and 14/14 on Top of Gondola.

## Deer Valley

213 trails (187 + 26) · Utah · one map · areas the trail report's eleven mountains · `tools/trailmap/resorts/deer-valley/`.

- **Source:** the resort publishes the 2026-27 map (Hail Peak open for the first time) only as its interactive map
  (resorts-interactive.com map 1815, behind `deervalley.com/explore-the-mountain/interactive-grooming-map`) and links
  no PDF. skimap.org keeps two exports of the artwork: the web map as a vector PDF (map 49250: 2.1 pt strokes,
  outlined glyph names, over a coarse painting) and the print of 2026-11-05 (map 48005: one 10728x6930 image in a
  PDF). The map image is the print at half its size; the web export is registered on it (`register_pages.py`: 2674
  inliers, median residual 0.08 px; `AFFINE` in `resort.py`) and everything is read from it.
- **Route:** `prepare.py` (the print halved; the 2.1 pt green, blue and near-black strokes, the 1.68 and 2.15 pt ones
  too, the legend box left out), `pdf_glyphs.py` (shapes read on sheets, `letters.json`: capitals up to 19 pt,
  `--max-size 19`; glyphs joined within 13 pt, wide letters leave big gaps; diamonds drawn with four curves,
  `--diamond-curves 4`; two diamonds 1.6 widths apart are expert), `pdf_resort.py`.
- **Rebuild:** `tools/trailmap/resorts/deer-valley/regen.sh` (20 s).
- **The map:** every name is near-black, printed in a gap of its line with its symbol a little apart (`END_REACH`
  12 pt); bowls', chutes' and glades' symbols sit under the middle of a two-line name (`SYMBOL_CENTRE`, `JOIN`, 24
  of them); l and I are one shape (inside a word, l). Names that are no trail (lifts from Sultan Express on, lodges,
  peaks) are drawn after the names: `is_name` by drawing order. Magnet is drawn twice at one spot, first misspelt
  (Magent: `DROP`).
- **The two exports** differ, and the print wins. The web one sets the 18 names added or moved this season as text, in
  a substitute font off their place: their places are read on the print (`TEXT_NAMES`), and Exchange's circle too
  (`RATING`: with no symbol by its name a run takes its line's colour, and a blue line runs on under Exchange's green
  one). It lacks the lower ends of Homeward Bound and Gemini, and one stub has slipped: `ink_check.py` finds a piece
  off the print's ink, `ink_check.py --extra` the print's ink on no piece; both are traced along the ink (`TRACED`),
  as are Gilt Edge's stub and Exchange's line by its name. Two strokes run on under Exchange's line (`TRIMS`).
- **Truth:** the trail report (`report.json`, the mtnpowder feed, resort 49: `feed_trails.py` reads it, ratings by
  icon: BlueBlueSquare is advanced intermediate) and the **interactive map**: its SVG is this map's strokes again,
  grouped by trail name (`vicomap.py`: registered on its painting, then fitted on the pieces). `vicomap.py check` names
  the trail covering each piece; every difference was settled on a crop. It draws Hail Peak but keeps last season's
  names where the print has new ones: Viola (Pirate King, whose id stays `viola`: `KEEP_ID`), Ophelia and Papa Joe,
  Redemption and Free Will, and Dream and Green Monster near Park Peak, which the print swaps. Names take the report's
  spelling (Mountain Daisy, Lake Shore, Nondescript) but Ruins of Pompeii and Miner's Delight; its runs split into
  upper, middle and lower are one trail each as the map prints them, but Lower Lily and Lower Magnet, printed apart,
  are their own. Ratings agree but Silver Buck's (green circles on the map, blue in the report: the map's kept); four
  names printed twice with two symbols take the report's (`RATING`).
- **Decisions:** 380 pieces named by the name at their end or along them, 90 settled on crops, 4 not trails (links with
  no name, the line along the Empire Express), 8 cuts where one stroke carries two runs (the Webster/Pearl hairpin
  settled by OpenStreetMap too: Webster starts from Pearl), 4 traced stretches. `GAPS`: Hill Yeah comes into Tug of
  War's line and leaves it below, Dakota crosses Pearl's: the overlay stays open there.
- **Checked:** every overlay on crops (`region_audit.py`), against last season's trail by trail (each big move is a run
  the map redraws), every symbol against its overlay (off it only where it is printed under a two-line name, as Rising
  Star's square, or beside its line, as Mayflower Link's), every stretch no piece carries (`trail_gaps.py --joined`),
  the lines' ink both ways (`ink_check.py`); hover 587 of 587.

## Mt. Bachelor

110 trails (72 + 38) · Oregon · one map · areas the trail report's four sectors · `tools/trailmap/resorts/mt-bachelor/`.

- **Source:** the 2025-26 winter trail map PDF linked from mtbachelor.com's trail map page (`cms.mtbachelor.com`,
  plain curl): one InDesign page, the legend and Ski Patrol panel on the left, James Niehues's painting (300 dpi)
  with its vector layer on the right. The map image is the page right of the legend panel (`CLIP`) rendered at 3 px
  per pt.
- **Route (recipe C, then B):** `prepare.py`: the lines with `pdf_outline_lines.py` (every trail line is a filled
  outline 1.1 pt wide in blue, green or near-black; the names' letters, outlines in the same colours, left out by
  their glyph shapes, `--glyphs`/`--letters`; a black outline is a line from 5 pt on: Snapshot Bowl's stub is 6);
  `pdf_glyphs.py` (463 shapes read on sheets, `letters.json`: the Whitebark Pine logo's letters and the icons are
  `*`; green circles drawn with any number of curves, `--any-circles`; squares sometimes as rectangles,
  `--rect-squares`); `pdf_resort.py`.
- **Rebuild:** `tools/trailmap/resorts/mt-bachelor/regen.sh` (15 s).
- **The map:** a name is printed in a gap of its own line in the run's colour, its symbol at the name's start as it
  reads (the top or the bottom), and the line runs on from both ends: a line that runs into a name with no junction
  between is that trail's. Z is N turned a quarter (one shape: `RENAME` Convergence Zone, Atkeson's Zoom); O and zero
  are one shape (a word with letters takes O). The peaks', lodges' and elevations' labels are drawn first and last
  (`is_name` by drawing order), The Moraine among them. Ten names are drawn grouped by shape across a cluster
  (Green Flash, Morning Glory, Early Riser and Day Break at Sunrise, Shorty, Fish Hawk Wing, Marshmallow, West
  Boundary, Volcano Adventure Zone, Start Park): fragments dropped, names placed by hand (`DROP`, `EXTRA`,
  `SYMBOL_OF`). Tree runs (Clark's Jay, Low Pressure), the summit's bowls and chutes, and the Woodward parks have no
  line: 36 markers; the two Bowls & Glades are glades.
- **Lines read wide:** where two lines meet, the PDF may draw them as one outline; split at its farthest-apart
  points it pairs across the branches and reads wider than a line, so it was left out (I-5's and Carnival's lines
  at Carnival's square). `pdf_outline_lines.py` now reads such an outline by its skeleton when its mean width (twice
  its area over its perimeter) is a line's; `checks/missed.py` lists every run-coloured outline no piece, letter or
  symbol covers (none now).
- **Truth:** the trail report (`report.json`): the DOR trail list mtbachelor.com's lift and trail report page loads
  (`api.mtbachelor.com/api/v1/dor/drupal/trails`), every winter run with its sector and rating, read by
  `feed_trails.py`. Names take its spelling (Bushwacker, Northwest Crossover, Halfpipe, Backside Bowls & Glades);
  its runs split into (upper), (middle) and (lower) are one trail each as the map prints them, but Sunrise
  Getback's three parts, printed apart with their own symbols, are three. A run printed with two symbols takes the
  one printed more often, a tie the harder. Ratings agree but Serengeti Plains' (one diamond on the map, double
  black in the report: the map's kept); The Moraine and The Cone print no symbol (black, as the report rates them;
  `DEFAULT_SYMBOL`). Avalanche West and Cloudchaser Access, in the report, aren't on this map. Areas: the report's
  sectors (the parks with the side they're on; a run in two sectors with its upper part's).
- **Decisions:** 148 pieces named by the name at their end or by their symbol, 85 stretches along names, 18 settled
  on crops (the beginner loops at Sunrise, Marshmallow, West Boundary, Fish Hawk Wing against Osprey Way, DSQ against
  Corkscrew), 11 links with no name printed along them.
- **Checked:** every overlay on crops (`overlay_audit.py`); every symbol against its overlay (Northwest Crossover's
  square and Marshmallow's circle are printed beside their lines; seven at an overlay's end, each where its run
  starts); `compare.py` against the report; hover 253/254 (the miss where Melbourne's line runs on into Kangaroo's
  lower name, the stretch both share: either name is right).

## Steamboat

189 trails (144 + 45) · Colorado · one map · one area, Steamboat, as the trail report has it ·
`tools/trailmap/resorts/steamboat/`.

- **Source:** steamboat.com's trail map page links the 2026-27 map as an image only (2400x1682 px; `?w=6000` gets
  the full size as JPEG, plain curl; without it the CDN sends WebP), with the Morningside Park inset top left. No
  PDF anywhere (skimap.org has the 2025-26 image at 10156 px, the same artwork with a few runs redrawn:
  `checks/editions.py`). The site re-encodes the image (by 2026-12-30: the same picture,
  other bytes), and lines routed on the new bytes come out worse in places (Big Foot a stub, Cabin Fever round by
  another run): `regen.sh` builds from `public/maps/steamboat.jpg`, the resort's file byte for byte. The interactive map (resorts-interactive.com map 1800; its id found by asking the map API
  for the ids near Deer Valley's, 1815, as the page sits behind a bot check) is this artwork's vector layer again:
  every trail's line, letters and symbol in a group named after the trail. It is the vector source.
- **Route:** `prepare.py`: the SVG parsed (`vicomap.py parse --detail`: each line's stroke and dashes, each group's
  fills, the stroked paths outside the groups, where a few runs' blue lines are), put on the image by
  `VICOMAP_AFFINE` (registered on the SVG's painting, then `vicomap.py fit-ink` on the image's blue line pixels),
  each line routed onto the print's own (the cheapest path through its colour's pixels within 24 px, drawn to the
  SVG's line; a much longer path, a detour, is not taken) after its ends under a label are cut back; the dashed black
  copy over an advanced-intermediate run's blue line left out. Symbols are the group's fills shaped like one (four
  equal sides, a few curves, a black eight-sided outline of 19 units or more is two diamonds); names its other
  fills, split where they jump, kept on two lines when the second is a line away (`two_line`: no stretch). A name
  or symbol the print shows elsewhere is moved there if onto its own line, else a symbol only rates its run
  (`far`). `pdf_resort.py` with `GROUPED`: each piece takes its group's name.
- **Rebuild:** `tools/trailmap/resorts/steamboat/regen.sh` (10 s); it checks the image's and the SVG's SHA-256 (the
  interactive map can be redrawn at any time).
- **The map:** names in the run's colour on a white halo, in a gap of the line; a black run's diamond printed again
  and again along its line; advanced intermediate is a blue line under black dashes with a square and a diamond
  (blue here). Chute 1, 2, 3 and Triangle 3 take the number in their group's id. All Out ("closed to public") and
  the snowshoe trails are left out; the parks, in orange areas in no group, are placed by hand (`EXTRA`).
- **Truth:** the trail report (`report.json`, the mtnpowder feed, resort 6: `feed_trails.py`; BlueBlackSquare is
  advanced intermediate). Every rating agrees with the map's; the report's boundary gates aren't on the map.
- **Where the print differs from the interactive map** (`checks/ink.py` lists each piece's share on the print's line
  ink, worst first): the 2026-27 artwork redrew the middle of Sunshine (Concentration's line and name, Rudi's Run,
  Vagabond's head) and the lines by the parks (Bashor, Bear Claw): the SVG's pieces there are `UNNAMED` and the
  print's lines traced (`TRACED`, read with `trace_ink.py`). A few names stand elsewhere on the print (kept where
  the SVG has them, with no stretch); the SVG's second Over Easy, in the inset, isn't printed (`DROP`).
- **Decisions:** 252 pieces named by their group, 116 stretches along names, 5 traced, 11 not trails.
- **Checked:** every overlay on crops (`overlay_audit.py`); every symbol against its overlay (Mother Nature's is
  drawn 36 px from where the print has it: rating only); `compare.py` against the report; hover 477/477.

## Mammoth Mountain

182 trails (175 + 7) · California · two panels, the whole mountain and the back side (Chairs 13 and 14) · areas the
trail report's three base lodges · `tools/trailmap/resorts/mammoth/`.

- **Source:** mammothmountain.com shows its trail map only in season (in October its pages were in summer mode);
  skimap.org keeps the resort's 2026-27 PDF (map 45030: two pages, the second the map). It prints every name as
  text (TradeGothic Bold, near-black, on a white halo, turned along its run) and every symbol as a fill, over a 100
  dpi painting, and draws **no trail lines**: the runs are the painting's. The lines are the resort's interactive
  maps' (resorts-interactive.com map 1812, the whole mountain, and 1819, the back side): their SVGs draw every run's
  line over the same paintings, grouped under the run's name (the trail report's names: Solitude (Lower), Road
  Runner Lower (Top Half)).
- **2026-27:** the same artwork, the whole mountain printed at 0.9048 of its size and shifted (142 names' positions give the
  affine, median 0.05 pt; the painting agrees within 0.1 px): the panel's scale is 2.5 / 0.9048, so the map kept its size and
  every point moved by (190.3, 97.0) px (`convert_points.py`); the inset is in place. The interactive maps are the same files.
  Matching every drawing of the two PDFs under that affine lists what the edition changed: Chair 14's line, the China
  Bowl label, Main Traverse's dots drawn on to the gondola (last season's trim dropped), and the back side's LOWER ROAD
  RUNNER, moved and now green. The outlined names' drawing orders (`OUTLINED`) shift by nine.
- **Route:** `prepare.py`, per panel: the page rendered at 2.5 px/pt (the main panel 2.76) with both paintings upscaled
  (`matte_pdf_layer.py --resample`); each SVG's lines put on its panel by `VICOMAP_AFFINE` (`register_pages.py --ref`
  on the SVG's painting, its offset in the SVG folded in: 106 and 1019 inliers, median 0.27 and 0.33 px; the lifts
  land on the printed lifts), kept as they are, cut where they leave the panel (the main panel less the inset), the
  green groups' circle outlines left out; the class is the group's (double black is red in the SVG, the parks
  orange). Names: `pdf_labels.py`'s text in the names' font and colour; a two-line name is one text object that
  `pdf_labels.py` splits by line, joined again (`two_line`); two names are outlined glyphs (`OUTLINED`, read on a
  crop: LOWER ROAD RUNNER, ANTIN ALLEY / CHICKADEE). Each name takes the spelling of the group of that name whose
  line is nearest (MAMBO printed twice is Mambo (Upper) once and Mambo (Lower) once; LOWER X takes X's (Lower)); LOWER
  SHAFT, in no group and not on the report, is its own run (the interactive map lists it). Symbols: fills by colour
  (green circle of four to eight curves; blue square, Slightly Difficult; a blue diamond in a black one, Difficult,
  advanced intermediate: blue; black diamond of four equal sides; a black eight-sided double diamond), turned with
  their names; bowls' and chutes' symbols sit above a level name (`SYMBOL_CENTRE`). `pdf_resort.py` with `GROUPED`
  and `MATCH_ENDS = False` (nothing printed runs into a name).
- **Rebuild:** `tools/trailmap/resorts/mammoth/regen.sh` (15 s); it checks the PDF's and both SVGs' SHA-256 (an
  interactive map can be redrawn at any time).
- **Two interactive maps:** the main one has no line for the back side's runs (Road Runner (Upper), the back side's
  Santiago, Outpost Glades) and the back side's draws them; a trail drawn on one panel gets no marker on the other.
  They disagree on Road Runner's lower half: the main map's top half comes from Kiwi Flats along Chair 14 to The
  Outpost and down the boundary, the back side's by another way to Chair 12; each panel keeps its own. The main
  map and the back side print a green circle on the top half's LOWER ROAD RUNNER: green (the report: blue; until 2025-26 the
  back side printed a blue square).
- **Truth:** the trail report (`report.json`, the mtnpowder feed, resort 60: `feed_trails.py`); its uphill routes
  (skinning routes, white names on the map) are no runs and left out, its adventure zones (a purple star: Twilight
  Zone, Woolly's Woods, Huck's Drop, Goldie's Flight) are green (`DEFAULT_SYMBOL`), its halfpipes and Jibs & More
  (Trail) aren't printed. Ratings agree but Starr Chutes' (a double diamond on both panels, a single in the report:
  the map's kept). The Hemlocks is a double-diamond run and, by the orange park pill printed beside it, the report's
  The Hemlocks (Terrain Features) too (the interactive map's orange line; `EXTRA` at the pill).
- **Where the interactive map is not the print** (`overlay_audit.py`, every cell read): its Skyline runs on from the
  ridge down the face along both SCOTTY'S labels (that descent is Scotty's: cut, `CHECKED`); Back for More's split
  falls in the middle of the second UPPER BACK FOR MORE label (moved to its diamond); Main Traverse runs on past the
  printed dotted traverse through the closed area to the gondola (cut until 2025-26; the 2026-27 map draws it); Antin Alley / Chickadee's line stops at
  its label's start and Lower Shaft has none (stretches along their names, `LABEL_LINE`). Left as the interactive
  map draws them, where the painting doesn't tell: China Bowl and Christmas Bowl's parallel lines, Rusty's and
  Ralphie's either side of the Broadway Express, Carousel's line from the top of Lost in the Woods, the back side's
  Dropout Chutes right of Chair 23 and The Hemlocks' V, a few lines that start below the top of their face (Shaft,
  Grizzly (Upper), Top of the World) or end in it (Santiago Bowl, Wipeout Chutes).
- **Decisions:** 196 pieces named by their group, 2 cuts with the part settled on a crop, 2 stretches
  along names; 7 markers (Glades, Gravy Chute, Snake Run, the four adventure zones).
- **Checked:** every overlay on crops (`overlay_audit.py`, 51 sheets: five readers, every flag looked at again on
  `grid_crop.py` crops); every symbol against its overlay (`symbol_audit.py --mode off`: 43 symbols 15-80 px from
  their line, each beside its run as the map prints it); `compare.py` against the report; hover 499/499 (main) and
  93/93 (back side).

## Snowmass

125 trails (115 + 10) · Colorado · two panels, the whole mountain and the inset of Hanging Valley (drawn larger, with
the names the main map leaves out) · areas: the five printed summits (Cirque, High Alpine, Big Burn, Elk Camp, Sam's
Knob), each with the trail report's lift areas whose runs come down from it · `tools/trailmap/resorts/snowmass/`.

- **Source:** the 2026-27 PDF that aspensnowmass.com's Snowmass trail-map page links ("layered", plain curl): one
  Illustrator page, the trail lines vectors over two 150 dpi paintings (the mountain's and the inset's), every name
  text. Lines: blue, black and green strokes (1.12 pt on the main map, thinner in the inset); the expert runs are a
  black line in a yellow casing, drawn as filled outlines (in two yellows in the inset), a few as a thin yellow stroke
  over a wide black one (AMF, Gowdy's, an exit from the Cirque, the inset's West I & II) and a few black lines pure black instead of the
  map's near-black (Cabin, Camp 3, the foot of Garrett Gulch). Names: white text on a pill in the run's colour
  (green, blue, black), set along the run's own line; lifts are red and purple pills; the glades and areas are
  white-on-black boxes like the black runs' pills. **No symbol by any name**: the legend rates by colour, the double
  black runs by their yellow casing (with double diamonds printed along it, often far from the name) and the
  extreme terrain by an EX mark (two black diamonds, as text or as shapes).
- **Route:** `prepare.py`, per panel: the page rendered at the panel's scale (3 and 6 px/pt) with both paintings
  upscaled (`matte_pdf_layer.py --resample`); the strokes (`extract_pdf_vectors.py`, the panel's widths, the inset's
  dashed ridge line left out with `--solid`), the casings' centre lines (`pdf_outline_lines.py`, each yellow its own
  class name: two `--color` of one name keep the last) and the thin yellow strokes, one piece per path (a stroke
  lying along a casing, the inset's expert centre drawn twice, left out). Names: `pdf_labels.py`'s white text in the
  names' font or size (the lodges' and notices' white-on-black callouts are smaller and bold), each one's pill colour
  sampled round its letters on a 6 px/pt render (`pill()`); a black name is expert where its own line (the piece most
  of its letters lie on) is a casing or an EX mark is within two and a half letters; a name printed in parts
  (`JOIN`) is expert if a part is; two names drawn as one text object on two pills (UTE CHUTE FAST DRAW, AMF
  GOWDY'S, BEAR BOTTOM GUNNER'S VIEW) are split before their pills are read (`SPLIT`). `pdf_resort.py` with
  `COLOR_SYMBOL` (the pill's colour is the rating), `ALONG_FIRST` (a name is its own line's), `ALONG_SHORT` (RIO,
  AMF) and `NO_STRETCH_BESIDE`. A run the report splits into (Upper) and (Lower) is one trail as printed, but Green
  Cabin and Banzai, printed apart (`KEEP_PARTS`).
- **Rebuild:** `tools/trailmap/resorts/snowmass/regen.sh` (25 s); it checks the PDF's SHA-256.
- **Truth:** the trail report (`report.json`: Aspen Snowmass's grooming feed, `feed_trails.py`; reports README,
  "Aspen Snowmass"): 135 trails by lift area, its uphill routes left out. The map doesn't print the parks' and pipes'
  names (six), Burnt Mountain Glades (its three runs, Rio, A-Line and Split Tree, are printed instead), Cabin Cut
  Off, Elk Camp Meadows or Mousetrap; Pipeline (Sam's Knob, blue) is new on the 2026-27 map; it prints the inset's Hanging Valley runs the report doesn't list
  (Upper Ladder, Valley Valley, Wall One and Two, Strawberry Patch, Cassidy's, Union, Willy's, Glade One to Three,
  Waters, Weird Woods: as printed, title case) and Bridges. Ratings agree but Cabin's (a black pill; the report:
  blue; the map's kept). The inset's boundary traverse below High Pass prints no name: the report's High Pass (Lower
  BD), double black (`EXTRA` with its casing's rating).
- **Decisions** (every piece settled on `grid_crop.py` crops): the main map draws a run on as one path where the
  next one starts, so 16 cuts where two runs part (Turkey Trot and Funnel, Glissade and Garrett Gulch, Wineskin and
  Monkshood, Trestle and Green Cabin, Banzai Ridge, Coney Glade and Blue Grouse, Coyote Hollow and Timberline,
  Wildcat and Campground, East Wall and the Cirque's top traverse, Assay Hill and Bridges, ...); Rock Band Chute's
  path runs down along Grinder's before it leaves it (`TRIMS`). On the whole mountain, Hanging Valley's lines take
  the inset's names (Hanging Valley Glades, Weird Woods, Baby Ruth, High Pass (Lower BD); the inset's Upper Ladder is
  Lower Ladder's on the main map, which prints only that). Connectors, cut-acrosses, the traverses along the foot
  of Hanging Valley and the top of the Cirque, and the Cirque's run-out below its headwalls print no name (20 and
  3 `UNNAMED`). Markers: the glades with no line of their own (Free Fall, Sneaky's, Powerline, Sunkiss, Frog Pond),
  Buckskin Cliffs, West Garrett, Fanny Hill, Strawberry Patch, Union.
- **Checked:** every overlay on crops (`overlay_audit.py`, 29 and 7 sheets, every cell read; the cells that showed
  a problem fixed and read again); `compare.py` against the report; hover 335/335 (main) and 75/75 (Hanging
  Valley).

## Aspen Mountain

129 trails (121 + 8) · Colorado · three panels: the whole mountain and its two insets, the summit and Hero's (drawn
larger, with the names of Hero's runs the main map leaves out) · areas: Hero's (its lift's terrain, as the map's
notice groups it) and Aspen Mountain · `tools/trailmap/resorts/aspen-mountain/`.

- **Source:** the 2026-27 PDF that aspensnowmass.com's Aspen Mountain trail-maps page links (plain curl; not named
  like the other three, `2627aspenmain-maplayeredfinalweb.pdf`), drawn like Snowmass's (Part 3, "Snowmass"): trail lines as
  vectors over three 150 dpi paintings, every name white text on a pill in the run's colour, no symbol by any name.
  No green runs. Lines: blue and black strokes (1 pt on the main map, 0.67-0.69 in the insets; the text halos are
  other widths); the extreme terrain is a black line under a thin yellow stroke, or in a yellow casing drawn as a
  filled outline (the Traynor chutes); expert-only runs carry a pair of diamonds on their line; EX marks (two
  diamonds with E and X, text or shapes) on the Traynor chutes.
- **Route:** `prepare.py`, per panel (each panel its own clip and scale, 3 and 6 px/pt; the main panel leaves the
  insets, the notice between them, the legend and the logo out): the page rendered with the three paintings upscaled
  (`matte_pdf_layer.py --resample`); the strokes in the panel's width, the casings' centre lines and the thin yellow
  strokes, one piece per path, each inset's lines cut at its frame (the PDF masks them, they run on under it); names
  from `pdf_labels.py` in the names' Semibold; a black name double black where its own line is a cased one or carries
  a pair of diamonds, an EX mark is by it, or (a name with no line of its own: Hero's Chutes) a pair of diamonds is by
  it. Names printed in two or three lines joined per panel (`JOIN`, a part pinned by where it is printed where the
  same word repeats: LOWER, GLADE, RUN, RIDGE). `pdf_resort.py` with `COLOR_SYMBOL`, `ALONG_FIRST`, `ALONG_SHORT`,
  `NO_STRETCH_BESIDE`; Blondie's and Blazing Star, whose lines run on hidden under their pills, get stretches along
  them (`LABEL_LINE`).
- **Rebuild:** `tools/trailmap/resorts/aspen-mountain/regen.sh` (20 s); it checks the PDF's SHA-256.
- **Truth:** none could be read: out of season the grooming feed lists no trails for Aspen Mountain
  (`mountain=AspenMountain`), and Common Crawl's January 2026 capture of its grooming-report page holds no list (the
  page loads it). Names are as printed, spelled out in `resort.py` (`NAMES`; NIAGRA as printed); GENTELMEN'S RIDGE,
  printed along the ridge, and GENT'S RIDGE, at its foot, are one line (Gent's Ridge); E=m(SKI)² GLADE with its 2
  set on its second line. In season, read the feed and check with `compare.py`.
- **2026-27:** an area at the foot is closed for the winter ("homeowner access, no entry"), its signs faded: Norway,
  Normandy and Lower Corkscrew stay in the list, their names from `EXTRA`. One path is drawn twice, solid and faded
  (`copy()` in `prepare.py` keeps the longer).
- **Decisions** (every piece settled on `grid_crop.py` crops; `tools/archive/aspen-mountain/` has the helpers): the
  main map draws long paths that carry several runs, each cut at the junction between two printed names (24 cuts on
  the main map, 7 in the summit's inset): Dipsy Doodle, Buckhorn and Midway Road to Tourtelotte Park, down Ruthie's
  Run, round the top of Shadow Mountain, Magnifico Road and Tower Ten Road on one path; Silver Dip, Spar Gulch,
  Kleenex Corner, Upper Little Nell and Little Nell on another; Summer Road, Lower Roch Run, Summer Road again and W
  5th Ave on a third. Summer Road's two stretches are joined along LOWER ROCH RUN's line, traced again for it
  (`TRACED`; left to `trails:apply`, they would be joined down the black Aztec and Spring Pitch). 1 & 2 Leaf and
  Sunrise/Sunset are two runs, two lines each; Tourtelotte Park two lines either side of its name. Connectors and
  traverses with no name printed: 4, 1 and 1 `UNNAMED`. Markers: the glades and faces with no line (Pancake House,
  Midnight, El Avalanchero, E=m(Ski)² Glade, Nose of Bell), Hero's Chutes #1 and #2, Traynor Ridge.
- **Checked:** every overlay on crops (`overlay_audit.py`, 27, 12 and 10 sheets, every cell read; the cells that
  showed a problem fixed and read again: Corkscrew's and Corkscrew Gully's blue tails, Tourtelotte Park's western
  line, Blazing Star, Summer Road); hover 306/306 (main), 140/140 (summit), 108/108 (Hero's: before the insets' lines
  were cut at their frames, Lazy Boy's ran off the panel).

## Aspen Highlands

102 trails (80 + 18 + 4; six runs drawn on two panels) · Colorado · three panels: the whole mountain and its two insets,
Highland Bowl and Olympic Bowl · areas: the trail report's, each at the height of its lift or printed summit ·
`tools/trailmap/resorts/aspen-highlands/`.

- **Source:** the 2026-27 PDF that aspensnowmass.com's Aspen Highlands trail-maps page links (plain curl, 1.6 MB;
  `2627highlands-map-layeredfinalweb.pdf`), drawn like Aspen Mountain's: vectors over three paintings, every name white
  text on a pill in its run's colour, no green runs. SHA-256 checked.
- **Route:** `prepare.py` loads Aspen Mountain's and gives it this map's widths (strokes 1.1-1.3 pt), diamond sizes and
  boxes. The expert runs are drawn otherwise here: one path, filled yellow with a thin black edge of its own, which
  `pdf_outline_lines.py`'s own `main()` leaves out, so `outlined()` reads them with that script's functions (the centre
  line, straightened at its two ends; a shape with more than one arm by its skeleton: where Lucky Find, Lady
  Luck, South Castle and Kessler's meet). `dots()` chains the blue dots of the "least difficult way down".
- **The dots are a run's line only where it has no other:** Red Onion, Jerome, Park Avenue between its two pills (with a
  hairpin under P-Chutes) and Troyer's Trail's foot. Beside a run's own line, or with no name printed, they are left out
  (`UNNAMED`).
- **Ratings:** a pill is black for a black run and for a double black alike. Double black where the run's own line is
  yellow, or a pair of diamonds or an EX mark is by the name; `RATING` where the pill stands beside its yellow line (Lady
  Luck, South Castle, Golden Horn Woods, P-Chutes), over its diamonds (Canopy Cruiser, Moment Chutes), or has neither
  line nor symbol (North Fork, Jug's Hill: the report's). Of 100 compared with the report one differs, as printed:
  Boomerang Woods, double black here, black there.
- **Truth:** the trail report (`report.json`: the grooming feed, `mountain=AspenHighlands`, 124 runs without its two
  uphill routes). Some 24 of them are not on the map (G-1, G-Zero, Hot Y's, Y-12, Mousetrap, Northwoods, ...); Grand
  Traverse and P-Chutes Road are on the map alone. Twelve names are spelled as the map does (`ELSEWHERE`: the
  report's Moshpit, Sepperator, Sherwood Forrest, Why Not, ...).
- **Two lines with no name printed, named:** Cakewalk, from T-Lazy-7 Catwalk's corner across to Nugget, as the 2005-06
  map prints it (skimap.org 45113) and the report still lists it; Oly Bowl Catwalk, the report's name for the road the
  Olympic Bowl runs end on (OpenStreetMap has it too).
- **Two panels, one list:** the whole mountain draws three yellow lines in the Olympic Bowl and names none. The inset
  draws four and names them; by their order and lengths the three are No Name, Deception and Aces & Eights, Aerobie left
  out. That is a reading: the map doesn't say which one it drops.
- **Decisions** (`panels/main/decisions.py`): 13 cuts where one line carries two runs, by OpenStreetMap's runs laid over
  the map (`osm_overlay.py`): Broadway, Hayden and Meadows; Wine Ridge and Prospector Gulch; Gunbarrel and Deane's;
  Lower Olympic, Pyramid Park and Upper Robinson's; and others. The black line below Moment of Truth's foot is Robinson's
  Run. Audacious is both lines either side of its pill (the EX mark is on the left one); P-Chutes, Lower Golden Horn and
  Pyramid Park are two lines each. `GAPS` keeps two side-by-side lines open where their ends are close.
- **No line:** North Fork, Canopy Cruiser, Jug's Hill, Moment Chutes and Jerome Bowl are markers at their names.
- **Rebuild:** `tools/trailmap/resorts/aspen-highlands/regen.sh` (`IMAGES=1` for the images).
- **Checked:** every overlay on tiles of the three maps (`overlay_tiles.py`, 2.4x and 1.4x); hover 314/314 (230 + 54 + 30); the app check;
  a rebuild from an empty work folder, byte for byte.

## Buttermilk

44 trails (43 + 1) · Colorado · one map · areas: its three printed bases (Main Buttermilk, Tiehack, West Buttermilk),
the trail report's lift areas · `tools/trailmap/resorts/buttermilk/`.

- **Source:** the 2026-27 PDF that aspensnowmass.com's Buttermilk trail-map page links ("layered", plain curl),
  drawn like Snowmass's (Part 3, "Snowmass"): trail lines as vectors over two 100 dpi paintings, every name white
  text on a pill in the run's colour, no symbol by any name, no expert terrain. Lines: blue (in two blues), black and
  green 1.12 pt strokes; the uphill routes are orange dashes over black ones, the "least difficult way down" green
  dots (a dashed 1.5 pt stroke): Homestead Road's line from the top to the base, and Bear's lower part.
- **Route:** `prepare.py`: the page rendered at 3 px/pt with both paintings upscaled (`matte_pdf_layer.py
  --resample`); the solid strokes (`extract_pdf_vectors.py --solid`, the legend and the logo left out) and the green
  dots, one piece per path; names from `pdf_labels.py` in the names' Semibold (the lifts', lodges' and notices' are
  Bold), each one's pill colour sampled round its letters. `pdf_resort.py` with `COLOR_SYMBOL`, `ALONG_FIRST`,
  `ALONG_SHORT`, `NO_STRETCH_BESIDE`; names printed in parts joined (`JOIN`: UNCLE CHUCK'S GLADES, MIDWAY AVENUE,
  TIMBER DOODLE GLADE and PTARMIGAN GLADE, each GLADE pinned by where it is printed); HOMESTEAD ROAD and LOWER SAVIO
  printed either side of a lift or a road (`RENAME`, `RENAME_AT`).
- **Rebuild:** `tools/trailmap/resorts/buttermilk/regen.sh` (15 s); it checks the PDF's SHA-256.
- **Truth:** the trail report (`report.json`: the grooming feed, `mountain=Buttermilk`, fetched 2026-10-10; its
  uphill routes left out). RIDGE and TRAIL, printed on Ridge Trail's green upper line and its blue lower one, are the
  report's two Ridge Trails (green and blue): Ridge Trail (Upper) and (Lower). Not printed: Northeast Passage, and the
  parks Panda Park, Teaser Park, Family Cross, the Mini Pipe and the Tiehack Snow Cross. The 2025-26
  map's JACOB'S LADDER is ALEX'S ALLEY on the 2026-27 one, as on the report: a park, its id still `jacobs-ladder`
  (`KEEP_ID`), so marks and votes stay with it. The report's
  Timberdoodle Glad and Uncle Chucks Glades shown as Timberdoodle Glade and Uncle Chuck's Glades; Ptarmigan Glade is
  printed and not on the report. Ratings agree but Spruce (Upper)'s (a black pill; the report: green; the map's
  kept).
- **Decisions** (every piece settled on `grid_crop.py` crops): 7 cuts where one path carries two runs (Klaus' Way and
  Racer's Edge, Buckskin and Rabbit Run, Spruce and the Super Pipe, Blue Grouse and Westward Ho, Red's Rover and the
  run-out at the foot of West Buttermilk, Savio and its cut-across and its summit traverse); the three lines through
  TIMBER DOODLE GLADE and the two through UNCLE CHUCK'S GLADES are those glades'; 7 lines with no name printed
  (connectors, the summit traverse, the run-outs). Panda Hill, printed with no line (the beginner area at the base):
  a marker.
- **Checked:** every overlay on crops (`overlay_audit.py`, 11 sheets, every cell read; the two it showed wrong,
  Red's Rover's run-out and a cut-across named Ridge Trail, fixed and read again); `compare.py` against the report;
  hover 130/130.

## Snowbasin

125 trails (119 + 6) · Utah · one map · areas: the trail report's lift areas (Strawberry, Needles with Porcupine's
runs, John Paul), each with the elevation printed where its lifts top out · `tools/trailmap/resorts/snowbasin/`.

- **Source:** the 2025-26 PDF that snowbasin.com's trail-maps page linked last season ("for Ikon, reduced"), from
  skimap.org's copy (map 34864, the same file): in December 2026 the page has only a JPG of that map and the PDF's
  address is gone; no 2026-27 map yet. One InDesign page, James Niehues's painting at about
  2 px/pt under vector lines. Lines: 2.25 pt strokes in black, blue and green, each drawn again at 1.13 pt over
  itself; the Olympic downhill courses are black lines in a yellow casing, the "easier way down" yellow dashes over
  a blue or green line, the area-access gates black Π icons stroked at the trails' width. Four blue lines are filled
  outlines instead of strokes (under the Blue Grouse and Orson's pills, Coyote Bowl's lower part, Sweet Revenge's
  top). Names are text in the run's colour (AvenirNext Medium 10.1 pt; the bowls' two-line names Demi 13.5), printed
  along their line; some names are drawn twice in two colours (the last drawn is on top). Symbols are fills set on
  the line by the name, turned along it; the bowls' double diamonds sit under their names.
- **Route:** `prepare.py`: the page at 3 px/pt with the painting upscaled (`matte_pdf_layer.py --resample`); the
  2.25 pt strokes (`extract_pdf_vectors.py`), the gate icons and the pieces drawn twice dropped, and the four outlined
  lines' centre lines (the outline split at its caps, its two sides averaged); names from `pdf_labels.py` in the
  three trail colours, each copy given its top copy's colour; symbols from `pdf_symbols.py`. `pdf_resort.py` with
  `ALONG_FIRST`, `NO_STRETCH_BESIDE`; the bowls joined (`JOIN`, `JOIN_GAP` 17 pt), two names set as one text object
  split (`SPLIT`: ROCKYJ PINEVIEW, DOGLEG SUNSHINE), the bowls' and The Flank's symbols given to their names
  (`SYMBOL_OF`), and Bullwinkle's and Rocky J's (Rocky J's diamond is nearer Bullwinkle's last letter).
- **Rebuild:** `tools/trailmap/resorts/snowbasin/regen.sh` (25 s); it checks the PDF's SHA-256.
- **Truth:** the trail report (`report.json`): the mountain report page's tables as Common Crawl captured them on
  2026-01-21 (the live page lists summer trails out of season; the reports README, "Snowbasin"), read by
  `mountain_report.py`. LMM is Lower Moose Mound, Needles Run the report's Needles, Rainer's its Rainer's Run, Lower
  Pyramids its Lower Pyramid, the LITTLECAT on the park's orange pill its Littlecat Terrain Park. Printed and not on
  the report: Trapper's Bypass, Eas-A-Long, Catastrophe Rocks!, Dry Bowl, Staircase, Pig Pen, Porky Cirque, the Blue
  Grouse park. On the report and not printed: Powder Puff, Bear Hollow Woods. Ratings agree but Gordon's (a blue
  name and a square on its line; the report: black; the map's kept); Needles Cirque, printed in black with no symbol,
  double black as the report has it (`RATING`).
- **Decisions** (every piece settled on crops; `tools/archive/snowbasin/thin_crops.py` draws the pieces thin so the
  map's own colours stay readable): 17 cuts where one path carries two or three runs (Twist & Shout and Gordon's
  Gully, Trappers Trail and Lower Bear Springs, Mid and Lower Elk Ridge, Mid and Lower Main Street, Hollywood and
  Grizzly Finish, Grizzly Start and Wildflower Start, Wildcat Ridge and Centennial, Porcupine Traverse, Needles and
  Showboat, Slo Road, Bear Hollow and Snow Shoe, No Name below the ridge, Trapper's Bypass's path, which runs along
  Mid Main Street's line between its two stretches); names printed beside a line the auto-match missed (WFO, The
  Walrus, Dog Leg, Sunshine, Needles Way, LMM, 119 in black type on its blue line); 7 lines with no name printed
  (links, the ridge from the tram to No Name's top, the line under the Lower Pyramids). Penny Lane is its whole green
  line, the "Return to Base Area" route from Strawberry included. Markers: the bowls and cirques with no line
  (Sister's Bowl, Middle Bowl Cirque, Needles Cirque, Porky Cirque, Mt. Ogden Bowl, Lower Pyramid).
- **Checked:** every overlay on crops (`overlay_audit.py`, 21 sheets, every cell read; No Name's, which ran along the
  ridge from the tram, cut and read again); `compare.py` against the report; hover 363/363.

## Whitefish Mountain

116 trails (80 + 36) · Montana · three panels: the Front Side, the North Side and Hellroaring Basin (the map's three
sides, the areas too) · `tools/trailmap/resorts/whitefish/`.

- **Source:** the 2026-27 maps as PDFs on skimap.org (49291 to 49293, plain curl): one page per side, James Niehues's
  paintings at 2.4 px/pt and finer under vectors (323, 84 and 113 MB). skiwhitefish.com's trail-maps page shows them
  only as small JPEGs, which is what this resort was read from until this edition (recipe G, step 4: a `names.py` of
  waypoints, in git until commit `7206171`). Each run is one stroke of its map's one width (8.4, 18.7 and 7.9 pt) in
  its colour, green, blue or black, **drawn on whole under its name and symbol**; the terrain parks are orange, the
  easiest route down has a yellow casing and the night-skiing runs a purple one, strokes of their own. Names are
  live Arial Black in the run's colour over white and black copies; most of Hellroaring Basin's and nine on the Front
  Side are outlines. The open faces, bowls and chutes are a name and a symbol with no line.
- **Route:** `prepare.py`: the strokes by colour and width (`extract_pdf_vectors.py`; cut at the page's edge, a
  stretch drawn twice kept once), the coloured copy of each name (`pdf_labels.py`), the symbols by shape and colour
  (the black diamonds are filled lines, the facilities' upright black squares rectangles). `pdf_resort.py` with
  `WHOLE_LINES` and `ALONG_FIRST` names the pieces; `JOIN` puts the names on two lines together; the outlined names
  are `EXTRA`, a point on each read on a crop, and `SYMBOL_OF` ties their symbols, and those nearer another name, to
  them.
- **Rebuild:** `tools/trailmap/resorts/whitefish/regen.sh` (20 s once the 520 MB of PDFs are there); it checks their
  SHA-256.
- **Truth:** the trail report (`report.json`: the snow report page's runs by lift, plain curl, fetched 2026-12-30;
  `snow_report.py`: in season a groomed run's row has a second icon beside its rating). Names as the report spells
  them: the carpets as its 2 Easy Carpet Area and Big Easy Carpet Area, the parks 2nd Street Park and Depot Terrain
  Park, Bench Run its Bench Runs. **Every printed rating is the report's**; the parks, whose symbol is a pill with
  their features' size, take the report's (`DEFAULT_SYMBOL`). Not printed: Easy Out and three park features (Central
  Avenue Park, Lower Central Avenue, Goat Haunt SB Course: the orange upper half of Goat Haunt). Printed and not on the
  report: Mully's Moguls and Snow Making Ponds (a name and a diamond, missed in the JPEG's reading). Areas: the map's
  sides, Chair 7's, Chair 11's and the Bigfoot T-Bar's runs the North Side's, Chair 8's Hellroaring Basin's.
- **Decisions:** Home Again's lower loop at the park is three runs: Ski Way, Minnow Park (the stretch under the XS
  pill, to Hope Slope's top) and Alpinglow Alley round its circle; Central Avenue starts with the green stub in its
  casing; Expressway goes on across Inspiration in green, down to the base (OpenStreetMap has all of these). Lower
  Inspiration ends where Under Easy's upper part joins; Glory Hole's run-out to Hell Fire is blue. Three Stooges is all
  three of its short lines. Not named: a cat track from Lower Inspiration to Expressway, the way from Russ's Street to
  Chair 5, Gray Wolf's cut-across to Caribou and two links between Goat Haunt and Big Creek. Runs on two panels
  (Russ's Street, Toni Matt, Big Ravine, Swift Creek, 1000 Turns, One Grand Parade) have a line on each, and Good
  Medicine a marker (`MARK_ON_EACH`).
- **Changed from last season:** Bad Medicine and Big Twig are new, both black; nothing is gone, every id kept.
- **Checked:** every piece on crops with its name, the finished overlays on the Front Side's again; every symbol on
  its run's overlay (`symbol_audit.py`); `compare.py` against the report; a rebuild from an empty folder byte for
  byte; hover 189/189, 61/61, 45/45.

## Jackson Hole

141 trails (109 + 32) · Wyoming · one map · areas: Rendezvous Mountain and Après Vous Mountain (the map's two
summits; the report has no areas: `resort.area()` divides them along the Teton lift and the Teewinot lift's west
side) · `tools/trailmap/resorts/jackson-hole/`.

- **Source:** jacksonhole.com's winter trail map page shows and links one image (plain curl): DatoCMS's asset
  `1795798329-jackson-hole-trail-map-website-4800x3180.webp`, James Niehues's painting, used at 3000 px wide. No PDF, no
  interactive map. The 2026-27 edition adds Yeti or Not, redraws Split Rock and drops the two Antelope Flats parks'
  signs. Each run is a thin line
  (1-2 px, solid or dashed) in its colour, green, blue or black, its name printed in a gap of it **in the same
  colour**, with no symbols: the colour is the rating. Lifts red, the boundary orange dots, slow zones yellow or
  green hatching, the parks orange pills, the Stash's three parks brown icons. Its SHA-256 is checked.
- **Route:** recipe G, step 5: the map read on crops (`names.py`: per name its colour, its label's first and last
  letters, and its run's line as points from where it starts, through its label, to where it ends), on 2x grid tiles
  and 3x zooms of the 2025-26 PNG, the points moved onto this image. The routes checked there were carried over
  (`carry_routes.py`, `routes.json`); for the runs drawn since, `prepare.py` routes each line along the painted one (`route_trace.py`, `raster_lines.py`'s
  jackson-hole masks: the lines' lighter blue and greys as well as the names' solid colours), straight across its
  own label, and snaps each label onto its letters. `pdf_resort.py` names each piece by the reading (`GROUPED`),
  rates each name by its colour (`COLOR_SYMBOL`) and the report's double blacks (`RATING`); the base area's green
  runs, printed in the slow zones' hatching, and the Alta Chutes, three labels with no line of their own, are the
  stretch along their names (`LABEL_LINE`).
- **Rebuild:** `tools/trailmap/resorts/jackson-hole/regen.sh` (5 s).
- **Truth:** the trail report (`report.json`: the feed jacksonhole.com's report pages load,
  `jacksonhole-prod.zaneray.com/api/all.json`, fetched 2026-10-10 out of season: 145 runs; `report_feed.py`). Names
  as the report spells them; runs printed in parts are the report's parts (UPPER and LOWER SUNDANCE, the two GROS
  VENTRE, KEMMERER black above and blue below, ASHLEY RIDGE blue and black, HANNA and UPPER HANNA, TEEWINOT and LOWER
  TEEWINOT, UPPER WERNER and the two WERNERs: Middle and the plain one). The resort's double blue squares (advanced
  intermediate) are blue. ST. JOHN'S is printed twice, above and below the Saratoga Bowl Traverse: one trail. Not
  printed: Cirque Gully, St. John's Extension (perhaps the lower ST. JOHN'S), The Crags, Timbered Island. Printed and
  not in the report: Laramie Bowl, the Eagle's Rest park.
- **Decisions:** none per piece: each line is one of the reading. Lines given as read where a route strayed
  (Thunder's beside Hoops Gap's label, Crowheart's lower part beside the trees' shadows, Cowboy Couloir's short line
  through its two-line label). The seven the home page's picture draws (Rendezvous Trail, Lower Sublette Ridge, both
  Gros Ventres, the three Werners) are given as read too, to 2 or 3 px: drawn that bold, each step a route took
  (across the boundary's orange dots, out along the slow zones' hatching and back) showed. Two were cut short: Gros
  Ventre (Lower) runs from Gros Ventre's end to Eagle's Rest Cutoff, Werner to the Teewinot lift. Markers: the bowls, faces and chutes printed with no line (Tensleep Bowl, Headwall,
  the Shots, the Hobacks, Casper and Cheyenne Bowls, Greybull, Moccasin, Fremont...), the glades (Grizzly and
  Washakie), the parks and the Stash.
- **Checked:** every overlay on crops (`overlay_audit.py`, 27 sheets of lines and 6 of markers, every cell read;
  some 40 lines given more points where a route strayed or stopped short and read again, the long traverses on
  larger cells); `compare.py` against the report; hover 359/359; the app check.

## Alta

116 trails (81 + 35) · Utah · one map · areas: the trail report's lifts (Sunnyside, Supreme, Sugarloaf, Collins,
Wildcat) · `tools/trailmap/resorts/alta/`.

- **Source:** the 2026-27 PDF alta.com's plan-your-trip page links (its Cloudinary CDN, plain curl; no run changed
  from the 2025-26 one): one Illustrator page, James Niehues's painting at 300 dpi under a vector layer. Lines:
  1.97 pt strokes in black, blue and green, solid; the traverses dashed (black or blue, on a white casing), the
  easier ways down dotted (2.62 pt, round dots); the controlled-access areas purple dash-dot outlines, the lifts
  maroon. Names: outlined black glyphs (no text at all) on a white halo stroke, printed along their run's line, many
  on two or three lines; the faces, bowls, chutes and glades a name and a diamond with no line. Symbols: fills with
  rounded corners, diamonds 10 pt, squares 8, circles 9.
- **Route:** `prepare.py`: the page at 2.5 px/pt (the key bar left out); the strokes 1.9 to 2.7 pt wide
  (`extract_pdf_vectors.py`); the glyphs collected and read once on three contact sheets (`letters.json`, 117
  shapes); symbols from `pdf_symbols.py --rounded --max-square 10` (a new option: Hunter's squares are under 7 pt),
  the fills under 7 pt (icons' parts) left out. `pdf_resort.py` with `ALONG_FIRST`, `NO_STRETCH_BESIDE`,
  `SYMBOL_CENTRE` (a face's diamond under its name's middle), `SYMBOL_REACH` 16 pt; 24 names in parts joined (`JOIN`,
  `JOIN_GAP` 16 pt), the areas' and the backcountry's labels dropped, and a duplicate SHUTES (CECRET CHUTES's last
  letters read again, its C as an S).
- **Rebuild:** `tools/trailmap/resorts/alta/regen.sh` (10 s); it checks the PDF's SHA-256.
- **Truth:** the trail report (`report.json`): the lift and terrain status page's `window.Alta`, every run under its
  lift (`status_report.py`, fetched 2026-10-10 out of season). Names as the report spells them: 180 Bend, 3 Bears,
  Santa Claus, East Baldy Traverse (EBT) for EBT to COLLINS, Spiney Chutes for SPINEY CHUTES AREA, Collin's Face.
  Ratings: the map's symbol; Lower Rustler (a diamond by its name) and Sugar Way (a square) are blue and green on the
  report, the map's kept; Supreme Access, printed with no symbol, black by the report (`RATING`). Not printed:
  Hourglass Chute.
- **Decisions** (every piece settled on crops): lines no name is printed on that go on from a run, given its name
  (the High Traverse's six dashed stretches along the ridge, Ballroom's dashes, Shoulder Traverse's, Johnson's
  Warm-up's foot, Race Course's run-out, Race Course Saddle's line, Race Hill's, Sugar Bowl's and Running Dog Nose's
  stubs, Rustler Four's branch, Devil's Elbow's and Rock N' Roll's dotted ways); 4 that are no run (a lift icon's
  dash, the line from the Supreme top to Catherine's Area, two dotted links); High Main Street's stretch traced
  (printed on two lines in a gap of its line). Markers: 35, the faces, bowls, chutes and glades with no line, and
  the names printed on two lines with none.
- **Checked:** every overlay on crops (`overlay_audit.py`, 13 sheets, every cell read); `compare.py` against the
  report; hover 278/278.

## Snowbird

181 trails (156 + 25) · Utah · one map, two views (the front side above, Mineral Basin below) · areas: the trail
report's sectors (Gad Valley, Peruvian Gulch, Mineral Basin) · `tools/trailmap/resorts/snowbird/`.

- **Source:** snowbird.com's winter trail map page shows a 1920x2318 JPEG (plain curl, its CMS;
  `TrailMap_1920x2318_2627.jpg`) and links a "Download the Map" PDF: one page holding the same image at
  72 dpi, no vectors. The 2026-27 edition draws Old Hollywood and prints Lazy Susan and Tiny Tiger blue; its front
  side sits a little elsewhere on the sheet than 2025-26's, Mineral Basin where it was (`convert_points.py --box`). skimap.org's editions are images too (2024's 2023-24 PDF the same kind). James Niehues's
  painting: each run a thin line in its colour with its symbol on it (green circles, blue squares, black diamonds,
  doubles for experts), the name along it in the same colour; the easier ways down cased dashes (blue and orange);
  the bowls, faces and cliffs printed as a name and a symbol with no line. Its SHA-256 is checked.
- **Route:** recipe G, step 5, as Jackson Hole: `raster_lines.py`'s masks keep about half the lines (broken where they
  cross the blue-painted trees and shadows) and none of the cased ways (`tools/archive/snowbird/lines_view.py`), so the
  map is read on 2x grid tiles and 3x zooms (`names.py`: each name, its colour or 'expert' where a double diamond is
  printed by it, its label, its run's line as points). `prepare.py` is Jackson Hole's with the vail masks (`route_trace.py`
  over the JPEG); `pdf_resort.py` rates each name by its colour and symbol (`COLOR_SYMBOL`, 'expert' a double diamond);
  Chip's Access, printed along the cased way from the tram with no line read, is the stretch along its name.
- **Rebuild:** `tools/trailmap/resorts/snowbird/regen.sh` (5 s).
- **Truth:** the trail report (`report.json`: the DOR trail list snowbird.com's lift and trail report page loads,
  `api.snowbird.com/api/v1/dor/drupal/trails`, fetched 2026-10-10 out of season: 175 runs by sector; `feed_trails.py`).
  Names as the report spells them (FIELDS CUT-OFF its Fields Cutoff, NIAGARA its Niagra). Ratings as printed where
  they differ: Hot Lips Gully blue (the report black).
  Printed and not in the report: Baldy's and Pipeline Bowls, Livin' the Dream, Hamilton, Flora and Sunday Cliffs,
  Sunday Saddle. In the report and not printed: Lowest Bassackwards. Who Dunnit is printed twice along
  the cased way down Gad Valley's west side, Lupine Loop twice in Mineral Basin, Mini Miners' Camp twice at Baby
  Thunder: one trail each, a line at each.
- **Decisions:** none per piece: each line is one of the reading. Lines given as read where a route strayed onto
  another line, a label or the trees (Bass Highway's bend, Barry Barry Steep, Binx's Bumper, Hoop's, Lazy Susan, Old
  Ladies, Road to Provo, Regulator Johnson, The Fin, Upper Chip's Run down its switchbacks, Junior's Powder Paradise,
  Nash Flora Lode, Tail Feathers, Westward Ho, and others). Markers: the bowls, faces, cliffs and chutes printed with no
  line.
- **Checked:** every overlay on crops (`overlay_audit.py`, 39 sheets of lines and 5 of markers, every cell read; some 45
  lines given points or taken as read and read again, two markers moved onto their labels); `compare.py` against the
  report; hover 493/493; the app check.

## Schweitzer

103 trails (96 + 7) · Idaho · two panels: Schweitzer Bowl (the front) and Outback Bowl (the back; the report's two
areas too) · `tools/trailmap/resorts/schweitzer/`.

- **Source:** schweitzer.com's maps page links the 2025-26 maps as images only (plain curl): Schweitzer Bowl at
  3300x2550, Outback Bowl at 1920x1484 only. skimap.org's map 30575 is the 2024-25 Outback Bowl at 3300x2550: the
  same artwork (the two register as a plain scaling, and the 28 places they differ are the JPEG's ringing round
  letters and lift lines: `tools/archive/schweitzer/editions.py`), used for its resolution. No PDF anywhere (skimap's
  PDFs are 2022's, images in a PDF). James Niehues's paintings: the runs are painted slopes with **no line**, the name
  printed along each in black on a white halo and its symbol by it; only the cat tracks are navy lines; the parks are
  orange pills. Schweitzer Bowl's image was re-encoded on the site by 2026-12-30 (the page still links the 2025-26
  maps): the cat tracks were routed again on it, Down the Hatch's under its name. The resort's interactive maps (resorts-interactive.com maps 1826 and 1827, found by asking the map API
  for the ids near Deer Valley's) draw the same paintings, each run's white letters (the print's halos) and symbol in a
  group named after it (the report's names, the upper and lower parts of a run apart), and on the front the cat
  tracks' lines. The Outback map's groups have no black symbols, and 21 of its groups no letters.
- **Route:** `prepare.py`, per panel: each SVG registered on its print (`register_pages.py --ref` on the SVG's
  embedded painting: 808 inliers, 0.33 px; 653, 0.18 px); per group its letters in drawing order, split where they
  jump (a run printed twice), moved onto a smooth curve (DOWN THE HATCH's small THE zigzags), and its symbols (a fill
  of two four-sided outlines a double diamond); `names.py` adds the labels and symbols the groups lack (read on crops;
  the print's black diamonds found by `tools/archive/schweitzer/diamonds.py` and each given its run on a crop), renames
  two groups (the interactive map's Crystal is the print's SOUTHSIDE PARK, a park; Stiles is Stiles (upper)) and drops
  Crystal's square; the cat tracks are the front SVG's lines and `names.py`'s waypoints on the Outback map, routed
  along the print's navy pixels (a tight colour match: a looser one takes in the trees' shadows), each gap where its
  name is printed crossed straight. `pdf_resort.py` with `LABEL_LINE` for every name (each run's overlay is the
  stretch along its printed name, from its symbol), `NO_STRETCH` for the names printed on two lines (markers) and the
  cat tracks (their line is their overlay), the pieces named by their group (`GROUPED`).
- **Rebuild:** `tools/trailmap/resorts/schweitzer/regen.sh` (15 s); it checks the five sources' SHA-256.
- **Truth:** the trail report (`report.json`: the mtnpowder feed, resort 168, fetched out of season: every run
  listed; the cross-country trails left out). Every rating agrees; the parks (no symbol printed) are blue by default.
  JIMMIE'S RUN (J.R.) is Jimmy's Run, upper and lower; UPPER G-3, UPPER KANIKSU and LOWER LOOPHOLE the report's
  G-3 (upper), Kaniksu (upper), Loophole (lower). Printed and not on the report: Southside Park, Britt's Bowl, South
  Bowl Chutes. On the report and not printed: Dogleg, the E to H Chutes, the R Chutes, Headwall Runout, Pend Oreille
  (lower) and (middle), Kaniksu Woods, No Joke Runout, Phineas' Runout, Toomey's Runout, Upper Siberia Road, North
  Bowl Chutes.
- **Decisions:** none per piece: each label and line is named by its group or by `names.py`. Runs printed on both
  maps (Caboose, Skid Row, Trial Run, Loophole Loop, The Great Divide, Down the Hatch, Cat Track to Village) have an
  overlay on each; a run printed twice on one map has a stretch at each (Gitback's two joined by `trails:apply` across
  the open slope between them). Markers: the names printed on two lines (South Bowl Chutes, Bunny Hills, Lakeside
  Chutes, Wayne's Woods, Short Cut) and the glades (Chair 4 Glades, JR Trees; Glade-iator is a run, `NOT_GLADES`).
- **Checked:** every overlay on crops (`overlay_audit.py`, 6 and 7 sheets, every cell read; the Outback cat tracks
  routed again where they had strayed onto the trees' shadows and the boundary's yellow line); `compare.py` against
  the report; hover 136/136, 180/180.

## Saddleback

74 trails, two of them markers (glades) · Maine · one map · areas: the lift that serves them (Kennebago Steeps is the map's own name for one) ·
`tools/trailmap/resorts/saddleback/`.

- **Source:** the 2026-27 trail map PDF on skimap.org (map 51058; the resort's own site turns automated visitors away). The leaflet's second page: James
  Niehues's painting as an image of its own with nothing on it, the names, symbols and lifts over it as text and vectors, and no line for a run.
- **Sharper painting (`painting.py`):** last season's map, a flat 7350 x 3150 px picture (map 49303), is the same painting at twice the size, under its
  overprint. Registered on this one (60 points, median 0.19 px) and matched in colour, it is used wherever the two agree; under last season's print, the
  PDF's own painting enlarged. `matte_pdf_layer.py --replace` puts it in the PDF.
- **Route (Kirkwood's):** points read down each run on crops of the bare painting (`reading_crops.py`, `names.py`): `S` for the middle of a cut between
  trees (`slope_trace.py`), `P` for the points themselves, smoothed, on wide, shaded or treed slopes. The tracer hooked round stands of trees at the
  forks (Governor, Jane Craig, Parmachenee Belle, Golden Smelt): `P` there. Dazzler, Firefly and NW Pass are dotted traverses, the PDF's own strokes.
- **Which cut is whose:** OpenStreetMap (`osm_check.py topo`, `osm_overlay.py`) and three older editions; `names.py` lists what they settled: Governor's
  two ways, where Hudson Highway becomes Lower Hudson Highway, Lower Green Weaver's fork into Green Hornet, Golden Smelt's top.
- **Glades:** Dark Wizard, Intimidator, Nightmare, Thrombosis, Garrison and Mrs. Duley Glades are strips of thin trees: a line down each. Casablanca and
  Woolly Bugger Glades are stretches of forest without a way through: markers.
- **Names:** as printed beside the runs. The map's list of trails writes six in full: Candlestick Maker, Rooster's Regret, Squirrel's Tail, Happy Garrison
  Glades, Rock Pond Trail and Colonel Bates.
- **Truth:** that list (`printed_list.py`): its 70 runs are all here with the same ratings. The other four are pitches named on the painting alone: Black
  Beauty, Frostbite and Dark Wizard Headwalls, Upper Governor. 74 is the leaflet's own count. OpenStreetMap has 59 of the names and rates three otherwise:
  Bea Wee Pass green, Dazzler and Thrombosis Glades black.
- **Left out:** The Judge (Upper and Lower) and Blackcat, the uphill routes.
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); hover 218 of 218; the app check; a rebuild from an empty work folder, byte for
  byte.

## Kirkwood

91 trails · California · one map · areas: Frontside, Backside, Timber Creek (the terrain page's) and the bowls ·
`tools/trailmap/resorts/kirkwood/`.

- **Source:** the 2025-26 trail map PDF kirkwood.com still links in the 2026-27 season (headless Chromium), the same
  file as skimap.org's map 38415 (plain curl). James Niehues's painting, names in outlined letters (`letters.json`),
  symbols and lifts as vectors, and no line for any run. The 2022-23 PDF (map 23768) has the same painting four times
  as sharp: registered on this one (4338 inliers, median 0.15 px), it is the map image's painting. SHA-256s checked.
- **Route (recipe D without its strokes):** the painting comes without its overprint, so each run is points read down
  its slope on crops of it (`slopes.py`). `SLOPES` are cuts between trees, where `slope_trace.py` runs the middle of the
  white; `OPEN` are wide or shaded slopes, where the snow's own shading pulls the tracer about, and the points are only
  smoothed (`trace(points, straight=True)`). The lines go in as pieces with their run's name (`GROUPED`).
- **Which cut is whose:** the names are printed on the slopes, but not where a run starts, ends or turns.
  OpenStreetMap names nearly every run here (74); `osm_overlay.py` lays them over the map from the ends of 11 lifts.
  It settled Olympic and Lower Olympic, Mokelumne and Race Course, Home Run's way across to Timber Creek, and the four
  chutes of Wagon Wheel Bowl, whose leader lines end at the ridge above them.
- **Along the name only** (`LABEL_LINE`, 10): the six chutes stacked under Thunder Saddle, and four short names on open
  snow. The backside's open runs (Hully Gully, Cold Shoulder, Coyote, ...) go through their name and on down the slope.
- **Markers** (13): the bowls, upright names in the backside's bowl (Covered Wagon, The Wave, Upper Devil's Draw),
  names at the end of a leader line (Trench of Terror, Ditch of Doom, Gold Rush), Norm's Nose, Bandit Park.
- **Truth:** the terrain page (`report.json`): every printed symbol is its rating. Corner Chute and Bandit Park are on
  the map alone. Snowkirk and Hay Flat are printed twice, Home Run three times: one trail each.
- **Not runs:** the blue dashes "To Chairs 5&6"; Thimble Peak, Glove Rock and the other peaks; the cross-country
  trails. The green dashes "Easiest Way Down" lead into Squirrel Ridge and are part of its overlay.
- **Rebuild:** `tools/trailmap/resorts/kirkwood/regen.sh` (`IMAGES=1` for the image).
- **Checked:** every overlay on crops (`overlay_audit.py`, 91 cells) and every name's distance to its line; symbols on their
  overlays or printed beside the slope's middle, 21 by 10 to 34 px (`symbol_audit.py`); hover 247 of 247;
  the app check; a rebuild from an empty work folder, byte for byte.

## Sugar Bowl

102 trails · California · one map · areas: the four mountains, by each run's lift · `tools/trailmap/resorts/sugar-bowl/`.

- **Source:** the interactive map (sugarbowl.com/interactive-map), this season's map in layers: a painting (1190 x 835)
  under two SVGs, one of the lifts and signs, one with a group per run (`run_4004`: line, outlined name, symbol). Its
  site's trail map PDF (`SugarBowl_Map_sm_2526.pdf`, in spite of its name made in November 2026) is the same season
  flattened to one image, the map 1775 px wide: too small. Last season's PDF (skimap.org 42049) embeds the same painting
  2431 px wide (`register_pages.py`: 0.19 px median). The older PDFs' larger painting (2014 to 2016) is from before its
  trees were edited. The three files' SHA-256s are checked.
- **Route:** `prepare.py` composes the image (`compose_layers.cjs`: the painting, the runs, then the signs, 3 px per
  unit) and reads the groups: strokes; lines drawn as filled outlines by their middle; the parks' purple bands by their
  skeleton; symbols by their shape. Each piece carries its run's name (`GROUPED`), so none was named by hand.
- **Truth:** the conditions page (`report.json`, read by `status_report.py`: 105 rows) gives each number's name, lift
  and rating. Every printed symbol is the page's rating; Sherpa Creek, Rob's Run Lower and the four parks print none.
  Names as the map spells them (`_PRINTED`). On the page and not on the map: Parking Return, LP Fingers, Mac Runout.
- **Names with no line:** many are printed along their slope with none: the overlay runs along the name to its symbol
  (`LABEL_LINE`, 19), each letter put on the curve its name is set along (`smooth`). Upright names in two lines are
  markers (10, and the four glades). "(Easiest Way Down)", printed on along six runs, is part of their overlay.
- **Decisions:** Crow's Traverse's gap under its diamond traced; Crowley's Fingers' three lines not joined at the foot
  (`GAPS`); three names beside their line take no stretch (`NO_STRETCH`).
- **The print differs a little:** the same runs and names (`line_ink_diff.py`, last season's PDF by strokes), but it
  draws a few short stubs the interactive map leaves out (below Carl's Nose and Sunset Boulevard Lower, above Golden
  Gate, by Homeward Bound), and a line of its own down from MacTavish Upper where the interactive map has Disney
  Traverse turn. The overlays follow the image the app shows.
- **Not runs:** the yellow "Return to Main Lodge" and brown "Return to Village Lodge" ways, Royal Gorge's
  cross-country trails, tubing.
- **Rebuild:** `tools/trailmap/resorts/sugar-bowl/regen.sh` (`IMAGES=1` needs Playwright, as `prepare.py` does).
- **Checked:** every overlay on crops (`overlay_audit.py`, 102 cells); every line on its ink (`ink_check.py`; the bands
  and the black-on-yellow Trolley Lane by eye); `symbol_audit.py` (three off, beside their line as printed); hover 278 of 278;
  the app check; a rebuild from an empty work folder, byte for byte.

## 49 Degrees North

95 trails (8 of them glades) · Washington · one map · areas: the run list's three basins · `tools/trailmap/resorts/49-degrees-north/`.

- **Source:** the interactive map in the page trail-map-stats: a painting (JPEG), an SVG with a named group per run and lift, and
  an image of the names and symbols (GIF), all one frame. This season's (Dreamer #3, Virtue, Temptation), and three times as
  wide as the downloadable 2026-27 JPEG (1309 px of map), which draws the same runs but one: **Boothill**, a new cut, is only on the
  JPEG. SHA-256s checked for the three images and, of the page, for its SVG alone (its weather changes daily).
- **Image** (`prepare.py`): painting, SVG and names composed at 3.5 px a unit (`compose_layers.cjs`), Boothill's line, name and diamond
  laid on the painting from the JPEG. The SVG's `viewBox` is 0.7 x 0.8 units smaller than the images: set to theirs, or the
  browser scales the lines to fit and they drift, by 2 px at the map's right edge.
- **Lines and names:** each run's from its own group (`GROUPED`), whose id is nearly its name (`CysGlades_Upper`); `names.py` pairs each
  with the name read on the map, its symbols and its basin. `checks/symbols.py` finds the symbols on the names image: 83, all recorded, none twice.
- **Glades:** seven dotted white outlines, each with a stretch through its name and symbol; Hobbit Forest is a name alone (marker).
- **Truth:** the run list (`report.json`): no ratings. On it and not on the map: Silver Spur, West Basin Glades, Central Basin
  Glades. On the map and not on it: Virtue, Ursula's Alley, Sara's Lane, Boothill, and Peacemaker between its
  Upper and Lower. Names as the map prints them (Ben Andras Way: the
  list has Ben Andrus). Runs drawn in another basin than the list's are put where the map draws them (`names.py`).
- **OpenStreetMap** agrees with 78 of the 82 ratings it has: not Gold Pan Alley (map black, there green), Silver Jack (blue, there
  both blue and green), Upper Peacemaker and Asgard (double black, there black; it calls Asgard Tatanka).
- **Heights:** Chewelah Peak's as printed; the Sunrise Quad's top from the ground (`lift_tops.py`).
- **Rebuild:** `tools/trailmap/resorts/49-degrees-north/regen.sh` (`IMAGES=1` needs Playwright); its work folder is `$FORTYNINE_WORK`, as a
  shell variable can't start with a digit.
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); every line on its ink (`ink_check.py --reach 1`: bare only
  under names and lifts, and the glades' white dots); hover 283 of 283; the app check; a rebuild from an empty work folder, byte for byte.

## Mt. Spokane

64 trails (3 terrain parks): 53 on the front side's map, 23 on the back's, 12 of them on both · Washington · a panel per side · areas: the lifts of the resort's own
trail report · `tools/trailmap/resorts/mt-spokane/`.

- **Source:** the two PDFs linked on the resort's page (`https://www.mtspokane.com/trail-maps`; robots.txt allows everything, plain curl), named for August and
  September 2024, strokes over VistaMap's paintings (18,735 and 9,933 px wide). The page's 2026-27 brochure has both maps as filled shapes, smaller: laid on the two
  files it is the same drawing line for line, so they are this season's. SHA-256 checked.
- **Lines (`lines.py`):** live strokes, 1.35 to 1.5 pt wide, green, blue and black, each stopping at its run's name; the names are outlined letters, black whatever
  the run's colour. All 138 strokes have a run. Trail to Ridge Run's second half on the front is a filled ribbon with an arrow, not a stroke: points.
- **Reading (`names.py`):** Windham's, per panel: a point on each part, joined through the letters (`join_names.py`); Old Northwest's and Sasquatch Crossing's bent
  names have points of their own.
- **No line:** South Meadows, Elbow, Lost Woods, Gates Park, New Bowl and Short Shot are a symbol and a name: markers.
- **Names:** as printed, Lu's Laine and Skid Row with them (the report has Lu's Lane and Skid Road), but for the slip TO PARWKAY EXPRESS. Lost 200 is two lines with
  a name each, the report's upper and lower halves: one run. Lamonga and Lamonga Pass are two names on the map, the second only in the report: both.
- **Parks:** the key's orange "freestyle terrain" bands. Lamonga and Lamonga Pass have a blue square; the Half Hitch Terrain Park has a pill only: green, as its line.
- **Truth:** the trail report on the same page (`trail_report.py`, `report.json`: runs by lift, no ratings) has all but four of the map's 64, its own spellings
  apart: To Parkway Express, To Hidden Treasure, Trail to Ridge Run and Lamonga. OpenStreetMap has the first three of those, and every rating it has is the
  map's, but for one of Northwest Passage's two ways, which it has as intermediate (`osm_check.py`).
- **Heights:** the summit as printed for the two lifts that end there; the ground at the others' tops (`lift_tops.py`).
- **Checked:** every overlay on zoomed views of both maps; hover 216/216 (147 + 69); the app check; a rebuild from an empty work folder, byte for byte.

## Alyeska

119 trails, 37 of them markers (34 bowls, chutes and glades, three terrain parks) · Alaska · one map · areas: the parts of the mountain the map names in
large type, and the beginners' lifts · `tools/trailmap/resorts/alyeska/`.

- **Source:** the winter map PDF of December 2024, the newest on the resort's site (plain curl): one page of 1494 x 1224 pt, live text over James
  Niehues's painting, 3.2 px a point, which is the scale kept. The resort's mountain report still links the 2020 edition's JPEG; another PDF has this
  map with the summer's. The app shows the mountain without the legend, the notices and the village's lower half.
- **Lines (`lines.py`):** every stroke is a filled outline, whole under its name: `pdf_outline_lines.py` with the three inks (`--dark black`). It
  misses only an end that tapers into another line, or stands apart after a letter: Sourdough's two, Chair 3 Road's first and Runway's last
  are read by points.
- **One line, several names:** Main Street, Champagne, Weir and Runway are one outline; so are Ego Flats, Corkscrew, Switchback and Klondike;
  Silvertip and its Face; High Traverse and Max's Traverse; and four more pairs. Each is cut at the fork, or at the foot of another run,
  beside the next name's symbol (`lines.CUTS`), as OpenStreetMap has them.
- **No symbol:** Eagle Rock, black by the three black lines that leave South Face for its name (OpenStreetMap has the run from there to Alpine). The
  other names without one are places, not runs, and left out: Glacier Bowl, Tea Cup Bowl, Picnic Rock, Max's Southwest Face, the creeks,
  and Shadows and Last Chance Cliffs, permanently closed. A fourth orange pill has no name, nor has the blue link below Hammel Highway.
- **Ski Back Trail:** a green line under blue letters and a blue square: the symbol counts. The parks have no difficulty: blue, as on other maps.
- **Truth:** the resort publishes no list of its trails, only a count (50 of 76 open, on 2026-12-31). OpenStreetMap has 92 of the names, some spelled
  otherwise (Vom Imhof, Jetway, Cheechacko), and rates 90 alike: Max's Traverse is black there, and Tram Pocket partly.
- **Heights:** Alyeska Peak's and Max's as printed; the others the ground at the top of the tram, Glacier Bowl Express, Ted's Express and Bear
  Cub Quad (`lift_tops.py`).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`), on ink but for Eagle Rock's under other names and Ski Back Trail's
  green (`ink_check.py`); hover 283 of 283; the app check; a rebuild from an empty work folder, byte for byte.

## Northstar

101 trails (89 + 12) · California · one map · areas: the trail report's (Mt. Pluto, The Backside, Northwest Territory,
Lookout Mountain, the Village; the terrain parks Mt. Pluto's) · `tools/trailmap/resorts/northstar/`.

- **Source:** the 2026-27 PDF northstarcalifornia.com's trail-map page links (Vail Resorts: fetched from inside the
  page, `fetch_pdf.cjs`), page 1 (page 2 is the village directory): Alex
  Tait's painting in 103 tiles under an Illustrator vector layer. The tiles are 72 dpi; the 2025-26 PDF's (skimap.org's
  map 36907 is the same file) are 150, so `prepare.py` swaps each for its sharper copy inside the PDF, which keeps the
  page's own clips (pasting tiles by their boxes painted the off-piste zones as rectangles), but where the two differ,
  blurred: the white boxes are blended into the tiles, and some moved. The page sits 0.483 pt lower (`CLIP`). Every trail line is a filled outline
  (the artwork's strokes outlined and united), blue, black or green, each colour in two shades; where runs meet, one
  outline holds several of them. Names are white capitals on the line itself, each letter haloed by a fill in the
  line's colour: outlined glyphs, and some as live text (Frutiger UltraBlack, Folio ExtraBold; a curved one's halo
  copy drawn one letter at a time); the lifts' names white on red bands. Symbols are fills on the line by the name.
  The terrain parks are orange pills with white names and no line; the Kids Adventure Zone's five are numbered
  smiley signs on blue squares, each on its run's line, named only in their box; Carpet Bowl is printed only in the
  Mid-Mountain inset (its green pills are carpets: lifts).
- **2026-27, what changed:** Fun Forest (kids' sign 5) and its line are new; Sugar Pine Glade is printed once, higher
  up; the inset is redrawn. All 93 runs that had one kept their line to the pixel. Some black names' halos are now pure
  black (`INK`: a name's colour, never a line's), and one outline came apart where a cut had been (the cut went).
- **Route:** `prepare.py`: the page at 3 px/pt; the centre lines of the outlines in both shades of each colour
  (`pdf_outline_lines.py`), less the halos (a piece under 25 pt lying on white letters' boxes), the slow zone's
  hatching, closed outlines under 80 pt and three icons drawn in the trail colours; the glyphs read once on contact
  sheets (`letters.json`) and the live text; each name's colour the halo under its letters (a vote), else its live
  copy's; symbols from `pdf_symbols.py`, less the kids' signs' squares. The legend, the Mid-Mountain inset, the kids'
  box and the partners' bar are left out. `pdf_resort.py` with `ALONG_NEAREST`, `ALONG_FIRST`, `NO_STRETCH_BESIDE`;
  ten names printed in two parts joined (`JOIN`, `JOIN_GAP` 40 pt, AXE read as EX: renamed), the lifts' names dropped,
  Cowboy Pass and Bearly their labels' stretch (`LABEL_LINE`), the kids' five, Lower Chute and Carpet Bowl `EXTRA` names.
- **Rebuild:** `tools/trailmap/resorts/northstar/regen.sh` (2 min: the outlines' centre lines are slow); it checks
  both PDFs' SHA-256s.
- **Truth:** the trail report (`report.json`): the terrain feed of the terrain-and-lift-status page on 2026-12-30,
  105 rows. Every printed name but Fun Forest is on it and every rating agrees; not printed: Coyote Crossing, Drifter
  Connector, Lil Stash, Shortcut, Wagon Wheel KAZ. **Lines the map names without printing the name by them:** the kids'
  signs sit on their runs' lines (until 2026-12-30 those were taken for unnamed links and the kids' runs were dots):
  OpenStreetMap runs Bobcat Bowl from West Ridge's foot to Goldmine and Bear Crawl off The Chute exactly so
  (`osm_check.py topo`), and it carries The Chute on across Skid Trail to Lumberjack, the piece the report calls Lower
  Chute (blue, Mt. Pluto).
- **Decisions** (every piece settled on crops; `tools/archive/northstar/colour_crops.py` draws each piece in its own
  colour, `sharp_turns.py` finds where a centre line turns back into another run's line, `on_points.py` the points
  either side of a cut, `overlaps.py` two named pieces along one line): 30 cuts where one outline carries several
  runs (the summits of Mt. Pluto and Lookout Mountain, the Grouse Alleys and The Flume, Axe Handle and Stump Alley,
  the Ridges, Lookout Road and Drifter, The Islands, Boca, Prosser and Stampede, Gooseneck, Schwarzstrasse and
  Washoe, Home Run, Boondocks and Lookout Bypass, the Pioneers, Skid Trail, Lumberjack and the Main Streets, Goldmine
  and Upper Jibboom, Gateway and Timber Line, the Lion's Ways, Iron Horse and Why Not; Northern Lights' outline run on
  down Christmas Tree's line); three trims where a run's outline goes on along another's to their common foot (Home
  Run's doubled stretch, Stump Alley onto Luggi's, Castle Peak onto Drifter's); lines no name is printed on that go
  on from a run given its name (Iron Horse from the summit and on to the Backside Express, Prosser's summit line,
  Christmas Tree's two run-outs, Timber Line to its lift, Overland Trail's under its two-line name); 16 pieces no
  trail: label leaders, missed letter halos and badges, and links with no name (under the Lookout Link, from the
  Gulch's circle to Home Run's top). Markers: the parks, the glades, Carpet Bowl.
- **Checked:** every overlay on crops (`overlay_audit.py`, 17 sheets, every cell read; Crosscut's, Upper Main
  Street's, West Ridge's, The Chute's and Schwarzstrasse's extra lines, and Christmas Tree's doubled stretch, fixed
  and read again); the 2026-27 map's six new lines on crops; `compare.py` against the report; hover 279/279.

## Beaver Creek

168 trails (148 + 20) · Colorado · one map · areas: the trail report's (Beaver Creek Upper and Lower, Birds of Prey,
Rose Bowl, Grouse Mountain, Larkspur, Strawberry Park, Bachelor Gulch, McCoy Park, Arrowhead, Elkhorn, the resort
skiways, the Landing) · `tools/trailmap/resorts/beaver-creek/`.

- **Source:** the 2026-27 PDF,
  `https://www.beavercreek.com/-/aemasset/digital-experience-assets-library/destination-resorts/beaver-creek/mountain-operations/winter-2026-2027/20261110_BC_winter-trail_map_001.pdf`
  (`fetch_pdf.cjs`; skimap.org map 49310 is the same file): all vectors, the painting too (250,000 drawings; lines
  strokes, names outlined glyphs, symbols fills). For 2025-26 the resort published only a CDN image, and the data
  was built from a 2023 PDF of the same artwork registered on it.
- **Route:** recipe B, the map image the page rendered above the partners' band, on the 2025-26 image's grid (4.28 px/pt), so
  that edition's points still hold. Lines
  (`prepare.py`): 0.66 pt strokes in green, blue and black (dashed: roads and catwalks; 0.71 pt dotted: the
  homeowner skiways), West Fall Road's dashes in the squares' blue, the two gladed zones' brown lines (the legend's
  Gladed Zone: Three Tree Gully, Jack Rabbit Alley), and one skiway drawn as filled dots (chained into a piece:
  Creekside's). Names: `pdf_glyphs.py`, a new condensed font read on contact sheets (`letters.json`; one B and one N
  shape first misread as V and C), the symbols fills (`--rect-squares`: the squares are rectangles). Each run's
  symbol is printed on its line, often partway along it, the name beside: `SYMBOL_ON_LINE` names the piece under a named symbol (a `pdf_resort.py` setting new with this map).
- **2026-27:** the page is the 2023 one shifted by 2.10, 1.02 pt; all but one of its 264 lines are in it unchanged.
  New: Dakota Skiway's line, and the Haymeadow Park inset, the base area enlarged at the left: its five runs' lines
  are more pieces of the same trails (`prepare.py`'s `inset()` cuts them at its frame). MEANDER is no longer printed
  (its line and circle are, and the report lists it: kept). Corrected with it: the line under MAVERICK had been
  Meander's whole way, and Maverick on the dotted skiway beside it; from Maverick's circle the line is Maverick, the
  dotted one Bedstraw, and Second Chance starts at the fork (OpenStreetMap's runs). 43 names printed in two or three parts (`JOIN`).
- **Rebuild:** `tools/trailmap/resorts/beaver-creek/regen.sh` (1 min).
- **Truth:** the trail report (`report.json`): the terrain feed of 2026-12-29 (182 rows,
  the homeowner skiways and McCoy Park's beginner runs among them; typos fixed in `resort.py`: Holden SKiway,
  Gosawk Connector). Runs the report splits into parts and the map prints once are one trail named as printed
  (Kestrel, Peregrine, Larkspur, Cinch, Dally, Latigo, Primrose, Intertwine, Gunder's, Cabin Fever, Little Brave,
  Raven Ridge, Upper and Lower Stirrup; the report's BC Expressway and Pines/Chateau are the map's Beaver Creek
  Mountain Expressway and Borders-Pines-Chateau Skiway); where the map prints a part's own symbol, the parts are
  trails: Centennial's four (Hohum, Spruce Face, Willy's Face, Finish Face, each by its symbol: `RENAME_AT`),
  President Ford's and Stacker (a square on each line under the Strawberry Park lift with no name: - Lower).
  Not printed: Beginner Area Ch. #2, Camp Robber Rd, Golden Eagle Connector (probably the unnamed black traverse
  from West Fall Road), Ripperoo's Retreat, Bear Cave and Gold Mine (named only in the kids' zones box). Ratings
  kept from the map where the report differs: Borders and Ridge Rider (blue squares; the report green), Goshawk
  Upper, Heads Up, 4 Get About It, Royal Elk Glade (double diamonds; black), Ptarmigan and Ruffed Grouse (single
  diamonds; double black), Sheephorn - Escape (a circle; blue); Wapiti prints a diamond by its name and squares on
  its line (`RATING`: black, as the report).
- **Decisions:** 42 pieces settled on crops (`decisions.py`, by points: the continuation of a run past a catwalk,
  links to the next run, Centennial's parts), 4 cuts where one skiway carries two runs (Highlands and Charter
  Skiways, Upper and Lower Stirrup, Meander and Maverick, at the second's circle; Bedstraw and Second Chance at their
  fork), 10 pieces no trail (links
  with no name, a stub by a glade's diamond, the brown mark by a kids' zone). `NO_STRETCH` for names printed beside
  their symbol, not in a gap of their line (Maverick, Solitaire, Charter Skiway, Tall Timber, Roughlock, one of
  Leav the Beav's two labels: a `(name, (x, y))` entry, new with this map). Markers: the parks, the kids' zones,
  glades and chutes printed with no line.
- **Checked:** every overlay on crops (`overlay_audit.py`, 42 sheets, every cell read; Centennial's parts, the
  stretches beside their symbols and Middle Golden Eagle's two branches fixed and read again); `compare.py` against
  the report; hover 463/464 (the miss where Piney's and Powell's lines meet and run on together below the
  Cinch catwalk: either name is right); the app check.

## Big Bear

94 trails · California · three panels, one per mountain: Snow Summit, Bear Mountain, Snow Valley (the
report's three areas too) · `tools/trailmap/resorts/big-bear/`.

- **Source:** bigbearmountainresort.com's trail-maps page links the maps as images only (plain curl): Snow Summit's of
  2026, 2400x1790; Bear Mountain 2500x1770; Snow Valley's as a 1965x1400 image (the map at 0.58 of the size of the
  1965x2400 one still on the site, which is used; its one difference is a lift's label, "Chair 12"). James Niehues's
  paintings. No PDF anywhere. Compared for 2026-27 on 2026-12-30: Snow Summit's names and draws three roads the 2025-26
  one didn't (Comeback Trail, Log Road, Six Road), the other two are the same maps re-encoded. Snow
  Summit's print **draws each run's line** (blue, green, black; lifts red); Bear Mountain's and Snow Valley's paint
  the runs as slopes with **no line**, the name and symbol printed by each. The resort's interactive maps
  (resorts-interactive.com maps 1818, 1808, 1825) draw the same paintings, each run's symbols and a line in a group
  named after it, but not the names' letters; the lines are an older drawing (Snow Summit's lie up to 25 px off its
  print's), and Snow Valley's map is an older edition (some symbols and lines differ from the print's; it adds the summit
  drawn bigger in an inset); 1818 and 1825 were redrawn between October and December 2026 (1818 has Six Road now), with
  no change to the data but that. All six SHA-256s are
  checked.
- **Route:** `prepare.py`, per panel: each SVG registered on its print (`register_pages.py --ref` on the SVG's
  painting: 2377 inliers, 0.14 px; 1951, 0.22 px; 1963, 0.19 px; `VICOMAP_AFFINE` in each panel's `resort.py`); per
  group its fills shaped like a symbol at the panel's size (a square, a diamond, two side by side a double, a
  circle), with a label at each (the name is printed by its symbol). Snow Summit's lines are the print's own: colour
  masks per class, `raster_lines.py`'s `clean()` (text, symbols, icons out, the legend and the sky excluded) and
  skeleton pieces through junctions; the black mask takes in the painting's dark trees, so a black component is kept
  only if it is long and thin (60 px or more end to end, under 7 px wide, its skeleton no more than three times its
  span: a crown's is tangled) and lies near an interactive-map black line (`lines_only()`). They are named by the
  symbol at each run's top (`MATCH_ENDS`, `SYMBOL_REACH` 6 px). Bear Mountain's and Snow Valley's lines are the
  groups' as they are (Mammoth's way); a run in no group (Bear Mountain's Learning Curve, the Park Runs, Expressway,
  The Gulch, the parks and pipes, Street Scene) has its label read on crops (`names.py`, first and last letter) and
  the stretch along it (`LABEL_LINE`). Snow Valley's names and symbols are all read on the print (`names.py`: its
  groups' symbols are the older edition's), and six runs whose line is a stub there (Bubble Gum, Lower and Upper Wine
  Rock, Quickie, Thunder Mountain, West Run) have the stretch along the name as well. Geronimo's double diamonds hold
  letters, so no group gives them: `names.py`. Two runs named Pipeline (Bear Mountain's blue, Snow Valley's black):
  `RENAME` per panel, `DISPLAY`, `AREA_OF`.
- **Rebuild:** `tools/trailmap/resorts/big-bear/regen.sh` (20 s); `IMAGES=1` writes Snow Summit's image only (the other two stay
  as made from the resort's files before it re-encoded them, a little sharper).
- **Truth:** the trail report (`report.json`: the mtnpowder feed, mtnfeed path `big-bear-mountain`, resorts 57, 58
  and 173, fetched out of season: every run listed). Runs the report splits and the map draws as one line are one
  trail (Timber Ridge: one line, one square; Westridge Park: one line, its name printed three times). Ratings are
  the printed symbols; a run printed with two takes the report's (Miracle Mile (Upper): squares and a diamond,
  black; Side Chute and Olympic: diamonds and a double, double black); 7 Down's line is green, its symbols blue
  squares: blue. Printed and not in the report: Backdoors (Bear Mountain; in the interactive map too), Comeback Trail,
  Log Road and Six Road (Snow Summit; in the interactive map too): their overlays run along the name and its line. In the
  report and not printed: Snow Valley's The Hideout. (`compare.py` lists Pipeline's rating as differing: it pairs
  the report's two Pipelines with one name; each panel's is right.)
- **Decisions:** Snow Summit's on crops (`panels/snow-summit/decisions.py`): 28 pieces checked (Timber Ridge, 7
  Down, Miracle Mile's Upper and Lower parts, the runs past a junction), no trail for streaks of trees and lift 6's hut
  icon, 2 cuts, Off Chute's stretch, Side Chute's top (above the lift that crosses it) and the three roads' names traced.
  The points were read on the 2025-26 image and moved onto the 2026 one by `editions_diff.py`'s affine. Bear Mountain: Easy Street (its three stretches would bridge across trees) and
  Outlaw's Alley (its symbol mid-label) traced. Snow Valley: the older map's Bubble Gum line where the print draws the
  cat track's red dashes is no trail; the Cat Track's waypoints on the dashes (`names.py`, `LINES`).
- **Checked:** every overlay on crops (`overlay_audit.py`, 9, 8 and 8 sheets, every cell read; Off Chute, Miracle
  Mile, Easy Street, Outlaw's Alley, The Gulch, the Cat Track, Bubble Gum and Snow Valley's six stubs fixed and read
  again); `compare.py` against the report; hover; the app check. On the 2026 map: every Snow Summit overlay drawn on it, all
  within 3 px of the old one's place but Log Chute (Lower)'s top, nearer its line's end now.

## Arapahoe Basin

148 trails (122 + 26) · Colorado · two panels: the Frontside & The Beavers, and Zuma Bowl · areas: the report's
terrain areas (Front Side, Pallavicini, The Beavers, Montezuma Bowl, Steep Gullies, East Wall, Molly Hogan) ·
`tools/trailmap/resorts/arapahoe-basin/`.

- **Source:** the 2025-26 winter trail map PDF arapahoebasin.com's trail-maps page links ("a basin map 2025.pdf",
  plain curl; it redirects to the site's CDN): one page, VistaMap's artwork, two paintings (5460x3617 and 3093x2616,
  about 4.2 px/pt) under one vector layer, the Frontside below and Zuma Bowl in a frame at the top right. Each is a
  panel, rendered at 3.5 px/pt over its clip (no matte: the paintings are sharp enough). Lines: strokes in black,
  blue (two shades) and green, 0.5 pt on the Frontside and 0.75 pt in Zuma, for the groomed and gladed runs, the
  traverses and the Steep Gullies; Grand Portage, a skiing traverse, 1.5 pt black dashes on a white casing; the hiking
  routes (black lines with arrowheads and hiker icons), the hike-back trails and the summer activities' outlines are
  thin black strokes too, settled as no trail. **Most runs have no line**: the open faces, chutes, gullies, glades
  and woods are a name printed down the slope from its symbol. Names: outlined near-black glyphs on a white halo (no
  text at all), read once on nine contact sheets (`letters.json`, 188 shapes). Symbols: fills with rounded corners,
  diamonds 4.8 pt and 6.1 pt (Zuma), squares 4 to 6, circles 5 to 7; the EX double diamond is one outline with the
  white E and X cut out (`pdf_symbols.py --rounded --max-square 8 --max-diamond 6.5`, fills under 3.5 pt left out).
- **Route:** `prepare.py`: the glyphs collected and decoded for the whole page (`pdf_glyphs.py labels`), each panel
  taking those inside its clip; strokes 0.45 to 0.8 pt (`extract_pdf_vectors.py`), then the 1.5 pt dashes
  (`--append`); the legend and the Steep Gullies note excluded. `pdf_resort.py` per panel with `ALONG_FIRST`,
  `ALONG_NEAREST`, `NO_STRETCH_BESIDE`, `SYMBOL_CENTRE`, `SYMBOL_REACH` 12 pt. The runs with no line printed down the
  slope from their symbol get the stretch along the name (`LABEL_LINE`, 54 on the Frontside and 18 in Zuma); the
  names printed level (Land of the Giants, Lower East Wall, Pallavicini, Bald Spot, The Cellar), on two lines, or
  calling themselves chutes, glades, woods or trees with no line are markers. CHISHOLM, printed three times, is
  Upper Chisholm Trail by the lodge and Lower Chisholm Trail below (`RENAME_AT`). The summer, base-area, deck,
  elevation and area-title labels are dropped.
- **Rebuild:** `tools/trailmap/resorts/arapahoe-basin/regen.sh` (10 s); it checks the PDF's SHA-256.
- **Truth:** the trail report (`report.json`: the snow report page's Terrain & Lift Status, server-rendered, every
  run under its terrain area, lift and zone; `status_report.py`, fetched 2026-10-10 out of season; the carpet and
  uphill-access rows left out). It rates almost nothing (a handful of icons), so the ratings are the map's symbols.
  Names as the report spells them: 1st Alley - David's Run for DAVID'S RUN, 4th Alley (West Alley), TB Glades for TB
  GLADE, Davo's Glade for DAVOS GLADE. Elephant's Trunk, printed once, is one trail (the report's Upper and Lower).
  The Steep Gullies (SG 1 to 5) print no symbol: the area's EX ("EX ONLY" in its note), double black; East Wall
  Traverse and Grand Portage, printed with none, black by their lines (`DEFAULT_SYMBOL`). Printed but not in the
  report: The Landing Strip, Cabin Glades, Pallavicini, Pali Cornice, Lower East Wall, East Wall Traverse (`AREA_OF`).
  In the report and not printed: Below the Traverse, Black Forest, Davo. Areas' elevations: each one's lift top from
  the resort's 2025 Master Development Plan (Table 1: Lenawee Express 12,465 ft, Pallavicini 12,115, Beavers 12,458,
  Zuma 12,475, Molly Hogan 10,870), the East Wall's the summit as printed (13,050 ft).
- **Decisions** (every piece settled on crops): the five Steep Gullies' lines by their SG labels beside them (SG 2's
  in two pieces), Ramrod's line on below the Aerial Adventure Park, Ned's Cache's line on from Gentling's foot, Zuma
  Cornice's line west along the ridge; Elephant's Trunk's stretch traced (printed on two lines). Not trails: the Via
  Ferrata's and the Aerial Adventure Park's outlines, four hiking routes, the two hike-back trails, and the blue link
  from the Pallavicini top to West Wall and Davis (no name printed).
- **Checked:** every overlay on crops (`overlay_audit.py`, 13 and 4 sheets, every cell read); every diamond and EX
  on `symbol_audit.py --mode diamonds`; `compare.py` against the report; hover 290/290 and 86/86; the app check;
  a rebuild from an empty work folder, byte for byte.

## Telluride

138 trails (120 + 18) · Colorado · three panels: Telluride (the whole map), Revelation Bowl, Palmyra & Black Iron · areas:
the report's lifts (Chondola, Village Express, Polar Queen Express, Apex Lift, Lift 7, Oak Street Lift, Plunge Lift,
Sunshine Express, Ute Park, Prospect Express and its hike-to terrain, Gold Hill Express and its hike-to terrain,
Revelation Lift and its hike-to terrain) · `tools/trailmap/resorts/telluride/`.

- **Source:** the trail map PDF tellurideskiresort.com's mountain page links ("DOWNLOAD MAP PDF",
  2425_TSR_Trail-Map_layered-trailmap.pdf, plain curl; still the current one in October 2026): one Illustrator page,
  James Niehues's painting embedded at only 100 dpi under the vector layer. Lines: 1 pt solid strokes in black, blue
  and green over 2 pt white casings; glades white hatching; lifts red (dashed: the Revelation lift and the gondolas);
  the terrain parks' freestyle terrain orange strokes 5 to 8 pt. Names: outlined glyphs (no text at all) in the
  run's colour on a white halo, printed in a gap of the run's line, the symbols after it (rounded fills: one or two
  circles, squares, diamonds; the extreme terrain's two outlined diamonds holding E and X); the Hoot Brown Terrain Park
  a white name on its orange stroke, Beginner Park orange. The hike-to terrain the map marks "See Reverse for Detail"
  is drawn only on two inset images the same page shows (revvy-23.24-1.png, Revelation Bowl, 962x878;
  palmyra-23.24.png, Palmyra Peak and Black Iron Bowl, 962x704): panels of their own. All three SHA-256s are checked.
- **Route:** `prepare.py`: the page at 3 px/pt with the painting upscaled (Lanczos) before rendering
  (`matte_pdf_layer.py --resample`); the 0.9 to 1.1 pt solid strokes, then the orange park strokes (`--append`); the
  glyphs in the four name colours read once on six contact sheets (`letters.json`, 182 shapes), two diamonds up to 1.65
  of their width apart a double (`--double-dist 1.65`), the EX taken as double black. `pdf_resort.py` with
  `SYMBOL_REACH` 10 pt (a double diamond's middle is up to 9 pt from its name; the second of two circles or squares,
  about 11 pt, is left over and harmless); names on two lines joined, ENCHANTED and FOREST (printed apart along one
  line) one name, and names printed more than once told apart by place (`RENAME_AT`: the blue BAIL OUT is Lower Bail
  Out; the two MEADOWS either side of the chondola North and South). The insets are recipe G's step 4: each image upscaled 2x, every name
  with its symbol and each chute's line as waypoints read on crops (`names.py`), routed along the painted line
  (`route_trace.py`), one piece per line (`GROUPED`); the numbered Gold Hill chutes and the bowls' faces markers.
- **Rebuild:** `tools/trailmap/resorts/telluride/regen.sh` (11 s); it checks the three sources' SHA-256s.
- **Truth:** the trail report (`report.json`): the snow report plugin's scrape page in Common Crawl's capture of
  2026-02-12 (the live page lists only some lifts out of season; `status_report.py`). Runs it splits into parts the map
  draws as one line are one trail (Galloping Goose, Lower Galloping Goose, Double Cabin, Misty Maiden, Boomerang, Cake
  Walk, Cimarron, Telluride Trail, Bushwacker, See Forever, Hoot Brown Terrain Park; `ONE_RUN`); its named parts the
  map prints apart stay apart (Plunge – Lower, Lookout – Upper and – Lower, Woozley's Way – Lower, Village Bypass –
  Lower, Boomerang – Lower, Mine Shaft). Ratings are the symbols; the report differs on Rock & Roll, Rockslide and The
  Roll (two diamonds; black on the report), Stumper and The Fans (one; double black on it): the map's kept. Sundance,
  printed blue above Teddy's Way and green below, is one trail, blue as the report rates it. Printed but not in the
  report: Capitol, Golden Cross. In the report and not printed: Lower Ophir Loop, Silver Tip Trees, Hoot Brown Hike
  Park. Areas' elevations: each lift's top from the 2017 Master Development Plan (Table IV-1); the Prospect hike-to
  terrain Palmyra Peak as printed (13,150 ft).
- **Decisions** (`panels/main/decisions.py`, every piece settled on per-piece crops and 6-14x renders of the PDF):
  the lines on below a run's symbol to the run it meets (the Gold Hill and Apex chutes, Plunge's side), the junction
  tangles by Bon Vivant and Prospect Bowl, Boomerang's fork into Sheridan Headwall (cut), the one stroke holding
  Genevieve and La Rosa (and Crystal and Confidence) up from the Prospect top (cut at the junction), the three
  Meadows, the parks' orange strokes; Satisfaction's line, at first taken for Plunge's, settled by drawing each PDF
  stroke alone (`tools/archive/telluride/strokes_view.py`). Not trails: arrows from icons and labels, the arrowheads
  on the arrowed links between the Gold Hill and Prospect bases, three unnamed links. Traced: Lower Village Bypass and
  Silver Glade through their labels.
- **Checked:** every overlay on crops (`overlay_audit.py`, 13 + 1 + 3 sheets, every cell read; Jackpot, Audrey,
  Madison, Wildcat, The Peaks, Nellie, Satisfaction and Silver Glade fixed and read again); every diamond on
  `symbol_audit.py --mode diamonds`; `compare.py` against the report; hover 326/326, 12/12, 55/55; the app check; a
  rebuild from an empty work folder, byte for byte.

## Crested Butte

161 trails (91 + 70) · Colorado · two panels: Crested Butte (the whole map), Teocalli Bowls · areas: the report's (Front
Side, Back Side, North Face, High Lift, Ten Peaks, Learning Area) · `tools/trailmap/resorts/crested-butte/`.

- **Source:** the 2026-27 trail map PDF on skicb.com's file server (`20261208_CB_winter-trail_map_001.pdf`, found with
  `find_source.cjs dates`; on 2026-12-30 the trail-maps page still linked last season's), page 2, cut to its trim box
  (`prepare.py`: `trim()`; the new page has 21 pt of bleed around it): the runs, names and symbols are the 2025-26
  edition's (skimap.org's map 36782) to the last outline, and so are the overlays; what changed is an icon at the base,
  the partners' band and three letters' outlines (read again). The map is page 2 (page 1 is the base area): James
  Niehues's painting embedded at only 72 dpi under an InDesign vector layer. The CDN has no copy of it (no dated `_CB_winter-trail_map`
  name answers on scene7), but skimap.org's 2022-23 PDF (map 23099) embeds the same painting at 269 dpi and the
  Teocalli inset's at 300: identical to this season's but for the JPEG's noise (compared blurred, no difference over
  11 levels), so they are swapped in for this season's before the page is rendered (`matte_pdf_layer.py --replace`,
  new with this map). Lines: every run's line a filled outline (the artwork's strokes outlined) 2.2 pt wide in blue,
  green or a near-black, a few left as 2 to 2.5 pt strokes; the black runs dashed, each dash a fill of its own, drawn
  in no order; the boundary and the control fences dotted in the same black, many dots to a fill; lifts red. Names:
  outlined glyphs in the run's colour on white halos (Keystone Ridge's letters drawn green and then black over them);
  the lifts', the title's and the conveyors' a second black. Symbols: fills (squares drawn as rectangles; the extreme
  terrain's double diamonds holding E and X, above the middle of their names). The Teocalli Bowls inset (lower left)
  numbers its runs on the painting (glyphs) with a key in live text; the parks are white names on orange pills. Both
  PDFs' SHA-256s are checked.
- **Route (recipe C):** `prepare.py`: the page left of the legend and above the partners' band at 3 px/pt; the
  outlines' centre lines (`pdf_outline_lines.py`) with three things new: the hidden copy of a letter (a fill with a
  letter's box, within 0.15 pt) is no line either; `--undashed black`, so the boundary's and fences' dots are never
  chained into a line; `--linked black --link-gap 8.5`, which joins the black runs' dashes end to end where two ends
  face each other (the end directions over 5 pt: a rounded cap curls the last one); the strokes added (`--append`).
  Glyphs read once on contact sheets (`letters.json`, 261 shapes; symbols up to 14 pt, `--max-size 14`, the diamonds
  being 11 tall; `--rect-squares`), words split at 1.6 pt; I and l are one shape (an l inside a word). `pdf_resort.py`
  with `SYMBOL_CENTRE` and `SYMBOL_REACH` 16 pt (the EX above a name's middle), `END_REACH` 11 pt (wide halos and EZ
  signs in the line's gap), 60 names printed in two or three parts joined (`JOIN`, `JOIN_GAP` 30 pt: ROLLER and COASTER
  sit either side of a dash of their line), the EZ signs, restaurants and logos dropped, the parks `EXTRA` at their
  pills. The inset is a panel of markers: its numbers read as glyphs (`teocalli_letters.json`), each named from the key
  (the top of the High Lift and the cat road out are no runs), at the number with its double diamond (`numbers.json`;
  the panel's clip is its image, so its glades' markers land in percent of it).
- **Rebuild:** `tools/trailmap/resorts/crested-butte/regen.sh` (1 min); it checks both PDFs' SHA-256s.
- **Truth:** the trail report (`report.json`): the terrain feed of the lift-and-terrain-status page on 2026-12-30
  (the page is `lift-and-terrain-status.aspx` here, not `terrain-and-lift-status`), 168 rows, the three conveyors' beginner areas left out. Spellings are the report's
  (Houston's Access for HOUSTON ACCESS, Fredo's North Face Cliffs for FREDO'S, Teo 2 for TEOCALLI 2 BOWL, Ally Loop for
  ALLEY LOOP, Spellbound Glade, Roosters Run, Upper Keystone and Lower North Star for the KEYSTONE and NORTH STAR printed
  above them). Every printed symbol agrees with the report; Avery, Eflin's Way, Lower North Star, Mach 1, Robel's,
  Easy Out, Banana High Entrance and Silver Queen Road print none and take its rating (`DEFAULT_SYMBOL`). Printed but
  not in it: Lower Crystal, Middle Championship (black: one run with Upper and Lower Championship). Not printed:
  Breakfast Trail, Bubba's Way Jib Park, Fallaway, Middle International, Short Cut, Upper Roller Coaster. Areas' elevations: no lift
  elevations are published, so each area's highest lift's top is OpenStreetMap's lift line on the USGS's 10 m
  elevation model (`tools/trailmap/lift_tops.py`, api.opentopodata.org); High Lift's the summit as printed (12,162 ft).
- **Decisions** (`panels/main/decisions.py`, every piece settled on per-piece crops): squares printed on a run's line
  away from its name (`SYMBOL_OF`: Gus' Way, the Gallowiches, Lower Canaan, Lower Ruby Chief, Upper Ruby Chief), lines
  that run on from one name into the next run's (Upper Smith Hill, Peanut, Crystal, Daisy, Upper and Middle
  Championship), Yellow Brick Road and Aspen Park Road each pieced together across their EZ signs and switchbacks,
  Ruby Road along the whole traverse under Triangle and Monument. Not trails: the gates in the fences, arrowheads, the
  letters of lift names, an icon. The Extremes' open faces, bowls, chutes and glades print no line: 57 markers at
  their names, 13 at the inset's numbers.
- **Checked:** every overlay on crops (`overlay_audit.py`, 25 + 2 sheets, every cell read; Ruby Road, Upper Keystone,
  Yellow Brick Road, Schofield Road, the Championships and High Nowhere fixed and read again); `compare.py` against the
  report (every rating agrees); hover 330/330, 13/13; the app check; a rebuild from an empty work folder, byte for
  byte.

## Purgatory

120 trails (112 on the main map, 15 on the Colorado Couloir's, 7 of them on both) · Colorado · two panels: Purgatory,
Colorado Couloir · areas: the map's two sides, the beginner area, the Couloir lift's runs · `tools/trailmap/resorts/purgatory/`.

- **Source:** the two 2026-27 PDFs on skimap.org (views 48835 and 48836), SHA-256 checked; the resort's own site refuses
  automated visitors. Lines, symbols and names are vectors over a painting; the names are
  outlined letters, on the Couloir map live text.
- **Lines** (`lines.py`): mostly filled outlines, whose centre lines `pdf_outline_lines.py` reads. Its ends hook round a
  square cap: `straight_ends()` lays them along the line again. About twenty are strokes, and two are clip paths over a
  colour gradient (Bank's green turning into Lower Bank's blue). Some lines are drawn twice, a point or two apart: once here.
- **Names** (`names.py`): read run by run on numbered tiles (`line_tiles.py`), each run its lines from the top down as points on
  the page. A line stops at its name's symbol and goes on below the last letter: `prepare.py` joins the two along the letters' middles.
  A name down a slope with no line (Ambassadors' Glade, Limbo Alley, Gateway) is that stretch.
- **Joined there, not again:** without `WHOLE_LINES`, `trails:apply` bridged what the map leaves open: the three Monkey Launch
  Chutes into a zigzag, Sa's Psyche's two feet, 211 px of Blackburn's Bash. Lines through more than one run's part need
  the check in `prepare.py` that a point picks one line only (it caught Flume taking Ph.D.'s leg).
- **What the 2024 and 2025 editions and OpenStreetMap settled:** Upper Tinker's (a line whose name went in 2025), Where past
  Peace, Tinker's Dam below the word it shares with the Detour, where Upper Hades, Divinity and Bank end
  (`osm_check.py topo`). Nine lines have a name on none of them (`UNNAMED`).
- **Truth:** no trail report could be read, so the ratings are the printed symbols. OpenStreetMap agrees with 91 of the 99 it
  has. Not with 666 (map black, there blue), Who and Salvation (green, blue), Dirty's Secret, Elevator Shaft, Upper
  Catharsis and Gelande (double black, black), or Upper BD&M (blue, there partly green). The four terrain parks have no
  rating: blue.
- **Heights:** the map's own (Lift 8's top, the village) and its lift table's rises; the Couloir lift's is Lift 6's.
- **Rebuild:** `tools/trailmap/resorts/purgatory/regen.sh` (`IMAGES=1` for the images).
- **Checked:** every overlay on 2.2x tiles of the main map and 1.15x of the Couloir's (`overlay_tiles.py`); `trail_gaps.py`;
  hover 375/375; the app check; a rebuild from an empty work folder, byte for byte.

## Sunlight

75 trails, one a marker (a glade) · Colorado · one map · areas: its three chairs, Primo, Segundo and Tercero, and the East Ridge ·
`tools/trailmap/resorts/sunlight/`.

- **Source:** the map on the resort's own page (`https://sunlightmtn.com/explore/trail-maps/`), a JPEG of 3000x1515 px, dated 2024-25 and still the one shown in 2026-27. The page
  links a copy scaled to 2560 px; the address without `-scaled` is the full one. The uphill-route map there is on an older drawing.
- **Lines (`lines.py`):** Cannon's method (`ink_lines.py`), in four inks (green, blue, black, the terrain park's orange). The lines are 8 px wide, twice what the tool expects,
  and black ones came apart where they meet: they are found on a copy 0.7 times the size (`THIN`).
- **Joined (`names.py`, `join_names.py`):** 41 short lines beside a name or a symbol are read by hand (`SHORT_LINES`), their places measured on gridded crops: read off
  the plain tiles at first, many lay up to a line's width beside the ink, which the audit tiles showed. A name on a bend (Blue Catwalk, Sundance, Ferret's Hollow, Segundo
  Road) or beside another run's name (Holiday Hill) is followed letter by letter there too: the joiner alone cut the corner.
- **No symbol:** ten runs have none beside them; theirs is the level of the resort's list (Midland Traverse, Que Pasa, Rapid Transit, The Heathen, Teeds Run, Banzai, Tod's Ride,
  Devil's Dare, Gnarly Knob, Tom J's Glades). A1, A2 and A3 have the two diamonds of "Aligator Alleys" (the map's spelling), the name of the three together, not a run.
- **Two of a name:** Columbine is green, then blue from where its line turns: two trails (`DISPLAY`); the list calls the first Upper Columbine. Defiance is one trail of two lines, above
  and below Grizzly Road, each with one diamond; the list has them apart, the lower as expert.
- **Whose line:** the traverse behind the words "Gilberto Glades" is A1's, as in OpenStreetMap; Grizzly Road's ends at the Primo chair, where Midway begins; the Loop's goes on to Midway.
- **No line:** Gilberto Glades is two diamonds in the trees: a marker. Cassanova Glades and Blue Tango are a name and a symbol down an open slope: the stretch along them. "Hike-out
  only", the brown way back from the East Ridge, and the dashed uphill routes are not runs.
- **Truth:** the resort's status page (`trail_report.py`, `report.json`) lists 75, though its text says 77. It has all but Lower Beaujolais and The Alamo, and Cedar Glades twice; every rating
  is the same but lower Defiance's. OpenStreetMap has 62 of the names; three are rated otherwise (Fliprock, Gnarly Knob, Perry's Plunge), where the map and the resort's list agree.
- **Heights:** Compass Peak's from the map; the other two chairs' tops, and Defiance's for the East Ridge, from the ground (`lift_tops.py`).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`), redrawn after the corrections; ink under all but three dashed glades (`ink_check.py`); hover 223 of 223; the app
  check; a rebuild from an empty work folder, byte for byte.

## Powderhorn

53 trails (5 of them glades) · Colorado · one panel · areas: the three chairs · `tools/trailmap/resorts/powderhorn/`.

- **Source:** the 2022-23 PDF (James Niehues' painting), the newest in skimap.org's archive (map 27918). The resort's own site turns automated visitors away, so whether it has a newer
  one is not known. SHA-256 checked.
- **Image:** the PDF's page, its painting (1389 px wide) swapped for the 2021-22 PDF's copy of the same one (map 22014), 1.7 times as sharp and just as bare: laid on the other's frame by
  `painting.py` (1374 inliers, median residual 0.4 px), then `matte_pdf_layer.py --replace`.
- **Lines and names:** Ski Santa Fe's way. 108 strokes of 2 pt in the ratings' colours, one above each run's name and one below it; `names.py` picks them by a point each, `join_names.py` runs
  them on through the letters. Every stroke is named (`prepare.py` stops on one that isn't).
- **Red Eye** splits twice around a stand of trees. The ways round have no name of their own: Red Eye's too.
- **Ratings:** the lines' colours; two diamonds stand before Cannonball and Mudslide.
- **Not runs:** the two terrain parks, an orange bar in a box by Upper and Lower Peacemaker, have no names.
- **Truth:** no trail report could be read. `check_names.py` lays last season's live text on this map: each of its 66 pieces of a run's name is nearest the line of that name, and every run's whole
  name is there, in the same colour. OpenStreetMap has 46 of the names, and Hooligan and Sweet Misery without upper and lower: the 46 ratings are the same.
- **Heights:** the chairs' tops from the ground (`lift_tops.py`); the map prints one summit, 9,850 ft, without saying whose.
- **Rebuild:** `tools/trailmap/resorts/powderhorn/regen.sh` (`IMAGES=1` for the image).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); `check_names.py`; hover 159/159; the app check; a rebuild from an empty work folder, byte for byte.

## Eldora

58 trails (6 of them glades) · Colorado · one panel · areas: the four sectors of the resort's own trail list · `tools/trailmap/resorts/eldora/`.

- **Source:** the 2025-26 PDF (James Niehues's painting), which the resort's trail map page still shows in January 2027. The page's file is on cms.eldora.com,
  whose robots.txt asks robots to stay out: `regen.sh` takes skimap.org's copy (map 45873), SHA-256 checked. The 2024-25 one (33370) is one flat picture.
- **Lines (`lines.py`):** filled outlines in three inks, as Alyeska's, but each stops at its run's name and goes on below it, so the reading is Powderhorn's: a
  point on each part (`names.py`), joined through the letters (`join_names.py`), a few curved names with points of their own. `--dark-min 9` keeps the black
  dashes beside Red Tail and Upper Diamond Back; the diamonds' sides that come with them are dropped by their length.
- **One line, two names:** Jolly Jug's runs on to Bonanza's square. It is cut where Summer Road leaves it, as OpenStreetMap has them (`lines.CUTS`).
- **Whose a line is:** the one below Gabor's and Trick Ditch is Trick Ditch's: in OpenStreetMap Gabor's runs into it. Each decision is in `names.py`.
- **Drawn, not named:** City Lights, two blue lines and a square from the top of the Indian Peaks lift into Windmill: the resort's list and OpenStreetMap have the
  name. The short blue line with a square above Trick Ditch has had none on any map since 1999: no overlay.
- **No line:** Fun Gully, Foxtail, Gabor's, Crewcut, Brian's Glades and the Fun Zone are the stretch along their names; the five glades printed level are markers.
- **Names and ratings:** as printed, but for Corona Trv, written out. Two diamonds, with EX on them or without, are the app's double black. Almost Perfect has no
  symbol: blue, as its line. The Fun Zone has neither: green, as the resort's list has it.
- **Truth:** the resort's trail table for automated readers (`trail_report.py`, `report.json`): 63 alpine runs. 57 of the map's 58 are in it (Around the Horn as an
  upper and a lower half), every one with the same rating; only Almost Perfect isn't. Not on the map: Powderhorn Glades, Caribou Crossing, EZ Liftline, and the
  Tenderfoot and Sunkid carpets. OpenStreetMap has every one of the map's names but Mary's Way, a black run there without a name.
- **Heights:** Corona's is the map's Bryan Mountain summit; the others the ground at the top of their highest lift (`lift_tops.py`).
- **Checked:** every overlay on zoomed views of the whole map, the corrected ones again; hover 164/164; the app check; a rebuild from an empty work folder, byte for
  byte.

## Monarch Mountain

79 trails (4 of them glades), three of them markers · Colorado · three panels: the front side, No Name Basin and Mirkwood Basin · areas: the snow report's six parts ·
`tools/trailmap/resorts/monarch/`.

- **Source:** the three PDFs on the resort's maps page (`https://skimonarch.com/mountain-maps/`), made in September 2025 for the winter No Name Basin opened and still the ones shown at the
  end of 2026. skimap.org has the same files (maps 36835 to 36837). SHA-256 checked.
- **Image:** each PDF is one JPEG and nothing else, 3311, 3588 and 2424 px wide: taken out as it is.
- **Lines (`lines.py`):** Cannon's method (`ink_lines.py`), in green, blue and black. The lines are only 2 to 3 px wide, less than the tool expects: they are found on a copy twice the size (`ZOOM`).
- **Arrows:** Skywalker, Sleepy Hollow and Glade, the easiest way down from the Panorama chair, are one row of green arrows with no line. `arrows()` strings their middles together, a
  step of 5.5 units each; `names.py` cuts the row where one name gives way to the next, at the hairpin by the Pioneer chair and the corner above Freeway, as in OpenStreetMap. The
  arrows below Glade's name carry no other: Glade's to the base, as on the 2021 map.
- **Joined (`names.py`, `join_names.py`):** numbered tiles, read from the top down. Great Divide is on two of the maps, and seven of the front side's runs on the Mirkwood map too (Doc's Run there
  with a line and no name): one trail each.
- **White Pine** goes on past the sign of a walker carrying skis to its arrowhead, where North Star Glades begins. The other black arrows with such a sign or a skater's (to Curecanti, up
  Mirkwood, back to the lifts) have no run's name and are not runs.
- **No line:** Quickdraw and Mirkwood Basin's eight are a symbol and a name down the slope: the stretch along them. Geno's Meadow, Sunset Glades and North Star Glades are a name in the trees: markers.
  The three terrain parks are orange bands: the line down the middle, with no rating of their own, shown blue.
- **Truth:** the snow report (`trail_report.py`, `report.json`) lists 80, as many as the resort counts. The maps have all but Safari (lessons only), there only as a lift. Every rating is the
  same. It spells three otherwise (Zoro, Upper Tango, Elation for Zorro, Tango, Elation Ridge): the map's stand. OpenStreetMap has 77 of the names, 75 rated alike: Shagnasty and
  Ricochet are black there.
- **Heights:** Panorama's and Mirkwood's tops are printed; the others from the ground (`lift_tops.py`).
- **Rebuild:** `tools/trailmap/resorts/monarch/regen.sh` (`IMAGES=1` for the images).
- **Checked:** every overlay on tiles of the three maps (`overlay_tiles.py`); `check_lines.py`, which leaves only the walkers' and skaters' arrows uncovered; hover 255/255; the app check;
  a rebuild from an empty work folder, byte for byte.

## Wolf Creek

152 trails (7 of them named glades), 86 of them with no line · Colorado · one map · areas: the grooming report's four bases and the ridge ·
`tools/trailmap/resorts/wolf-creek/`.

- **Source:** the PDF of January 27, 2026 on the resort's area maps page (plain curl): a 2592 x 901 pt page, strokes and text over a 3,741 px
  painting. An upload of August 2026 is the same file. The resort's 10,800 px JPEG looked like a sharper painting and is not: the same one enlarged
  (compare a crop, not the pixel counts). The older maps' copies are smaller.
- **Lines:** strokes drawn whole under their names, solid and dashed: Bogus Basin's way (`line_tiles.py`, `names.py`, `join_names.py`). Five stop at
  their name and are carried through it. Four strokes carry two runs each: cut in `lines.CUTS` where the second begins.
- **Lines that lost their names:** this map keeps the lines and squares of Muskrat Ramble, Pitch's Gate and Nova and prints no names on them. The
  resort's own 2019-20 and 2023 maps (still on its site) print them, and the grooming report lists all three. Compare a map with its older editions
  before leaving a line unnamed.
- **A way of two colours under one name:** Camino Del Monte Sol and Gun Barrel (black, then blue) and Powder Puff (blue, then green: the report's
  Upper and Lower Powder Puff). One run each, rated by the symbol at the name.
- **Names above the ridge:** two rows of names stand over the boundary, each over its way in. Two stand over a line; the rest are markers at the
  name's foot. With no symbol of their own they take the one of the terrain below: EX over the Knife Ridge, a black diamond over the bowls by The Summit.
- **Waterfall Area:** nine names share its one EX. Little Moka, Birdy Bird, Bamboo and Spooner Hill have no symbol near them: black, OpenStreetMap's
  rating.
- **Glory Hole** is two places, the black bowl and the blue run below it: the bowl is Glory Hole (Bowl) in the app.
- **Left out:** Knife Ridge Staircase (the steel stairs up to the ridge), the Igloo Maintenance Building, the rail park, the avalanche gates' numbers,
  the uphill route, Nordic Access and the cross country loops.
- **Truth:** the grooming report has only the 48 groomed runs, 44 of them named here. It rates four otherwise: Coyote Park Trail, Feather Duster and
  Silver Streak blue, A-Way green. OpenStreetMap has 137 of the 152 by name: 129 rated alike, and four otherwise (Coyote Park Trail, Feather Duster
  and Serendipity blue, Pitch's Glade black); the other four are the two Glory Holes, Gun Barrel and
  Powder Puff, which it has in both colours too.
- **Heights:** Alberta Peak's and The Summit's are printed; Alberta Lift's, Raven's and Nova's tops from the ground (`lift_tops.py`).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); hover 284/284; the app check; a rebuild from an empty work folder, byte for byte.

## Ski Cooper

63 trails (Motherlode and Motherlode Flats on both panels), 5 with no line · Colorado · two panels: Front Side & Piney Basin, Tennessee Creek
Basin · areas: the trail report's three · `tools/trailmap/resorts/ski-cooper/`.

- **Source:** the two JPEGs skicooper.com/mountain-stats-map/ shows (plain curl; 1920 px wide, January 2025; skimap.org's 32635 and 32636). The
  season's daily grooming maps on the Snow & Trail Report page are drawn over them, so they are this season's. A 3000 px copy of 2023
  (skimap.org 29148) is hardly sharper and has older names: not used.
- **Lines (Taos's way):** read on gridded crops in px of the image, routed on a threefold copy (`prepare.py`). Dashed by name, not by rating: Lazy
  Elk Traverse, Lazy Elk Spur and Low Road. A point read a few px beside a line makes a spur or a detour: seen on the tiles, and the point moved or dropped.
- **No line:** Leprechaun Lane, Baby Doe Lane, Peek a Boo, Powder 'stache and Paradise Lost are the stretch along the printed name.
- **Shared stretches:** the daily grooming map colours the groomed runs, so it shows whose a shared line is (Sitzmark, Tenderfoot, Drifter);
  OpenStreetMap's junctions settled the rest. `names.py` lists each.
- **Names:** the map's. The report writes Get-A-Way, Slades, Swan's Song, Last Chance and Buckeye, and halves Maverick.
- **Truth:** the report (`report.json`, 64 rows, read off its image): every run is on the map, rated alike. OpenStreetMap has 53 of the 63, rated
  alike; not Powder 'stache, Low Road and the eight runs below Lazy Elk Spur.
- **Left out:** two freestyle terrain marks with no name, and "Ski School Only".
- **Heights:** the summit's as printed; each of the three areas has runs from it.
- **Checked:** every overlay on tiles of both maps (`overlay_tiles.py`), `check_lines.py` (off its ink only in the gaps of the dashed lines, and where the
  lift's name or a freestyle mark covers a line); hover 195/195; the app check; a rebuild from an empty work folder, byte for byte.

## Mountain High

59 trails, every one with a line · California · two panels: East & West (49), North (10) · areas: the three resorts on one ticket ·
`tools/trailmap/resorts/mountain-high/`.

- **Source:** skimap.org's 16310 (East & West, 1258 x 930) and 16311 (North, 1260 x 938): PNGs of the resort's maps of 2019 (James Niehues), the newest
  there. www.mthigh.com's robots.txt turns every robot away, so its own page is not read: look at skimap.org for a newer edition. The maps name 59
  runs, the number ski sites still give for it in 2026-27. SHA-256 checked. Two px of rim are cut off the left edge; the JPEGs are quality 95, as the pictures are small.
- **Older editions:** a photo of the print of 2017-18 (26156, 4328 px) and maps of 2008 (2669, 2670). The photo is the one to read the lettering on, and
  names the halves (East on the left, West on the right) and the heights. It also has Coffeys Chutes, McKays Glades, Pier Shot, 4Runner, The Reef and
  North's Glades, which the map of 2019 dropped: left out.
- **Lines (Ski Cooper's way):** read on gridded crops in px of the picture, routed on a threefold copy (`prepare.py`). Names, symbols, orange terrain marks
  and lamps are joined straight, and so is a line where a lift crosses it at a low angle: the route slips along the lift there.
- **Dashes in a name** are the run's own line between two words (Wild-Fire, Hot-Shot, Creek-Side, in the line's colour): left out. Round-A-Bout's are its own.
- **Shared stretches** by OpenStreetMap's network (`osm_check.py topo`) and the lines, listed in `names.py`: the bend beside The Pocket is Catch Ya
  Later's, Inferno Ridge runs on to Back Fire's diamond, Sunnyside has two tops. OpenStreetMap has 34 of the 59, all rated alike.
- **Two ratings:** Howard's Run is a blue line with a square by its name and a green one with a dot below: the harder (`'green'` in its line in `names.py` is
  where the ink changes).
- **Checked:** every overlay on tiles of both panels (`overlay_tiles.py`), the straightened ones again; `check_lines.py` (off its ink only under a lift and under
  Ski More Highway's name); the hover check, 177 of 177 points; the app check; a rebuild from an empty work folder, byte for byte.

## Taos Ski Valley

111 trails (101 + 10; 69 of them named on the ridges' painting too) · New Mexico · two panels: Whole mountain, Kachina
Peak & Ridges · areas: the peak or ridge hiked to, or the lift a run is skied from · `tools/trailmap/resorts/taos/`.

- **Source:** the 2026-27 map skitaos.com's mountain page links ("View Trail Map"; plain curl, 961 KB, skimap.org's map
  48818): one JPEG of 2138x1463 px with two paintings in it, cut to their frames (`resort.BOX`: 1353x1015 and 1744x441
  px) and saved at quality 93, as they are small. SHA-256 checked. The 2023 JPEG and the 2021 PDF are larger, but older:
  this edition redrew Longhorn's top, Winkelried's loop and the learning area. The older painting laid under the new
  print made no visible difference.
- **Route (SilverStar's), on a copy enlarged three times:** the lines are 2 to 3 px wide, too thin for a route to keep to
  their middle at the image's own size. The points are read on the image and scaled with it.
- **Dashed lines** (every double diamond's, and two of Longhorn's three ways in): the dashes stand on a white halo between
  black trees, so a cheap way runs beside them through the trees (Dadou's, West Basin Ridge's foot). They are held to
  within 5 px of the copy of the points read on them (`DASHED`), and their points are read on the dashes themselves.
- **Truth:** the resort's own trail list (`report.json`: 120 rows, no areas; `report.py`), most with a shape in longitude
  and latitude. `report.py --plan` draws the shapes with south up, as the map looks: they settled whose the shared and
  unnamed stretches are, with OpenStreetMap's runs (`osm_check.py topo`) and the 2020 and 2021 editions. `names.py` lists
  each. One rating of 101 differs, as printed: Upper Patton, green on the map, intermediate there. Eighteen of its rows
  are not on the map (Blitz Trees, Eagle Nest, She Gone, ...); nine runs are on the map alone (K4, K5, the two ridges,
  Muse Bowl, Etch's, ...).
- **Names:** the map's spelling where the list only spells otherwise (`ELSEWHERE`: K1 for Kachina 1, Zdarsky for Fifth Chute
  Zdarsky, Ruby Gully for Rubezahl Gully, ...), the list's where the map shortens (Dollar Slot for "$ Slot", Bambi Glade for
  a second "Bambi", Bob's Run). Pioneer Beginner's Area, the green line by the Pioneers lift, has no name printed.
- **Kept apart** (`GAPS`): Spencer's Bowl's two ways in; the foot of Longhorn's dashed line and its arm from North American,
  which the join across small gaps otherwise links (too short for `trail_gaps.py --joined`: seen on the tile only).
- **No line:** Etch's is a marker at its diamond. The ridges' painting names Muse Bowl but ends before its line.
- **Left without a name:** the blue traverse from White Feather across Lift 8 to Lower Stauffenberg.
- **Heights:** Kachina Peak's as printed; each ridge's highest point and each lift's top on the elevation model
  (`lift_tops.py`, NED 10 m).
- **Rebuild:** `tools/trailmap/resorts/taos/regen.sh` (`IMAGES=1` for the images).
- **Checked:** every overlay on 3x tiles of both maps (`overlay_tiles.py`); `check_lines.py`: off the ink only across the
  dashes' gaps and under a lift; hover 535/535; the app check; a rebuild from an empty work folder, byte for byte.

## Ski Santa Fe

89 trails · New Mexico · one panel · areas: the trail report's two · `tools/trailmap/resorts/ski-santa-fe/`.

- **Source:** the PDF its trail report page links ("2024"; the same file as skimap.org's map 29923) is one flattened 3780 x
  3347 px image, all of it the app's map. skimap.org's 2019-20 PDF (view 16467) is the last with vectors. Both SHA-256s
  checked. `register_pages.py` lays its page on the image (`AFFINE`: 2268 inliers, median residual 0.11 px).
- **Changed since** (the page rendered through `AFFINE`, against the image): no line moved. The blues are another blue, the line
  from Midland to Thruway is green now (`lines.py`, `RECOLOURED`), Lower Sunny Side has its name, and three orange bars
  replace the hatched terrain park.
- **Lines** (`lines.py`): 128 whole 1.8 pt strokes in the ratings' colours, each stopping at its run's name.
- **Names** (`names.py`): Purgatory's way, read on `line_tiles.py`'s numbered tiles and joined by `join_names.py`. Six runs have only
  their name down the slope above a short line (Lower Thunderbird, Slalom Slope, Upper Broadway), two no line at all (Cornice, Cody's
  Glade): points along the letters.
- **One line, two names:** eight lines are cut where they go on under another name, settled by which runs meet there in
  OpenStreetMap (`osm_check.py topo`): Molly Hogan ends where Pipeline comes in, Fall Line at Santa Fe Trail (as Road Runner and
  Parachute do), Sunset Trail at Sunrise's foot.
- **Unnamed** (`UNNAMED`): three short links without a name on either PDF: from Sunrise to Sunset Trail (in OpenStreetMap,
  unnamed), from Road Runner to Fall Line, from Santa Fe Trail to Marmot.
- **Parks:** three orange bars without names. The 2025 sign (skimap.org 38250) prints a size in each, and the resort's terrain
  park page says which park is where: Buena Vista by Cornice, Shred or Green by Broadway, Harper's Hideout lower down. No
  rating: blue.
- **Truth:** the trail report (`report.json`): the same 89 trails, and every rating agrees. It spells Roadrunner, Lower Sunnyside
  and Dr. Rich, as the app does. OpenStreetMap agrees with 72 of the 75 it has: not Lower Burro (map blue, there green), Adventure
  Land (green, blue) or Riblet Road (green, there blue for its 40 m to Gayway).
- **Heights:** the resort's summit, 12,075 ft; the Santa Fe Express's top from the ground (`lift_tops.py`).
- **Rebuild:** `tools/trailmap/resorts/ski-santa-fe/regen.sh` (`IMAGES=1` for the image).
- **Checked:** every overlay on 2x tiles of the whole map (`overlay_tiles.py`); `trail_gaps.py`; hover 227/227; the app check; a rebuild
  from an empty work folder, byte for byte.

## Angel Fire

96 trails (5 of them glades) · New Mexico · one panel · areas: the six chairs · `tools/trailmap/resorts/angel-fire/`.

- **Source:** the 2026-27 map (James Niehues' painting, with the resort's sixtieth-year logo) is an image, 2560 x 1695 px, on skimap.org (view
  49280): all of it the app's map. The November 2024 PDF of the same artwork (view 30100) has the lines and names live. The resort's own site
  answers automated visitors with 403. Both SHA-256s checked. `register_pages.py` lays the PDF on the image (`REG`: 2783 inliers,
  median residual 0.26 px).
- **Changed since:** Lift #2 is gone and Rake's Rider is a new chair with its lift line down Nice Day; new runs (Angel Food, Heaven Sent, Kofler's Run,
  Turbulence, Hell's Gate, Grouse Blitz), names moved or new (`GONE_NAMES`, `EXTRA`, `RENAME_AT`).
- **Lines** (`prepare.py`): 60 of the PDF's 1.5 and 2 pt strokes as they are, on this season's ink (`ink_check.py`: off it only where a lift, a name
  or an elevation covers the line). 18 follow the image (`NEW`): the runs redrawn or added, those the PDF draws as filled outlines, and
  a few whose stroke stops short or kinks. Each is routed along the middle of its colour between points read on crops. A black line can't be routed
  past dark trees, whose shadows are its colour, nor any line beside another's name bar: read points joined straight there (a third number).
- **Names:** the PDF's white letters, each run of them on its own bar, a 6.6 pt stroke with round ends in the run's colour. The
  bar is the rating; the double diamonds stand before the name in the bar (Silver Chute, Maxwell's Grant,
  Turbulence) or under it (Hell's Gate).
- **One line, two names:** sixteen cuts (`CUTS`), where a line goes on under another name (Domingo, Middle Domingo, Lower Domingo): at the run that
  meets it there, as OpenStreetMap's runs end.
- **No line:** four glades (Bear, Eagle, Elk, Shane's), yellow hatching with a name, and the three orange parks (Liberation Park, Sweet Street,
  Tank 9), which have no rating: blue. Deer Glade, Hell's Gate and Grouse Blitz have a short line under or across their names.
- **Unnamed:** the blue line from the foot of Nice Day and Hell's Bells to the lifts, printed without a name (OpenStreetMap has it as the end of
  Hell's Bells, which is black here).
- **Truth:** no trail report could be read (the 403). OpenStreetMap has 85 of the 96 by name and agrees with 81 ratings: not Bear Glade (map black, there
  blue), Bominable (green, there blue), Maxwell's Grant or Silver Chute (double black, there black). It calls Angel Food High Road, as the PDF did.
- **Heights:** printed at the chairs' tops; Lift #1's from the ground (`lift_tops.py`).
- **Rebuild:** `tools/trailmap/resorts/angel-fire/regen.sh` (`IMAGES=1` for the image).
- **Checked:** every overlay on 3.5x tiles of the whole map (`overlay_tiles.py`); every line on its ink; hover 274/274; the app check; a rebuild from an
  empty work folder, byte for byte.

## Red River

67 trails (52 on the front side's list, 15 on the backside's; one glade, two parks) · New Mexico · three panels: Front Side, Backside, Base Camp · areas: the two sides ·
`tools/trailmap/resorts/red-river/`.

- **Source:** the three PDFs the resort's trail map page links (`https://www.redriverskiarea.com/winter/winter-mountain/interactive-trail-map/`; plain curl, SHA-256 checked; skimap.org has the
  same files): one drawing by Senan Gorman, 2025, all vectors, the names outlines. The base map draws the foot of the front again, larger: a panel because the resort has it as a map of its own.
- **Route:** every run is one stroke that goes on whole under its name, in the colour of its rating (green, blue, black), so a run needs one thing read: where its name is. `names.py` has the middle of
  each printed name, read on ruled close-ups, and `prepare.py` takes the stroke of that colour under it. A name's letters stand up to 11 pt off their line, the next line of the colour is 20 pt and more away.
  A stroke with no name stops the build unless it is listed.
- **One line, two runs** (`CUTS`): the dashed easiest way down is Cowpokes Cruise, Lariat and Gold Rush on the front, Moon Shadow and Cowpokes Cruise on the backside; Purkapiles Secret Trail goes on as Whoopdedoo
  Haven. Cut where both the resort's interactive map and OpenStreetMap's runs change.
- **Lines with no name of their own** (`ALSO`): the short line above Wild Turkey is its second top (both of those again); on the base map Boomtown Face, Landing Strip and Pasture Ability come in from above, each where
  the front map names it.
- **No line:** Popo, Sluice Box Glades and the parks (Hollywood, Pot O' Gold): the stretch along the printed name.
- **Unnamed:** the black line down from Lariat below Powder Keg. OpenStreetMap has it as E - Town Ditch; the resort names it nowhere, nor did its 2006, 2012, 2017 and 2020 maps.
- **Ratings:** the colour; the map prints no symbols by the names.
- **Truth:** the snow report page (`status_report.py`, `report.json`): the same 67 runs with the same ratings, seven spelled otherwise (Cat Skinner, Drop Out, Whoop De Doo Haven...): the map's spelling stays. The
  same page holds the interactive map, a path per run over the front's and the backside's paintings: each of its 73 paths (52 + 21) runs nearest our line of its own name (`status_report.py --check`).
- **Heights:** the resort's top elevation, 10,350 ft, for both sides: each has a run from the Silver Chair's top.
- **Rebuild:** `tools/trailmap/resorts/red-river/regen.sh` (`IMAGES=1` for the images).
- **Checked:** every overlay on the three panels (`overlay_tiles.py`); `status_report.py --check`; hover 273/273 (156 + 63 + 54); the app check; a rebuild from an empty work folder, byte for byte.

## Mount Snow

85 trails (78 + 7) · Vermont · one panel · areas: the report's (Main Face, North Face, Sunbrook, Carinthia) ·
`tools/trailmap/resorts/mount-snow/`.

- **Source:** this season's map (VistaMap's painting) is a flattened PDF (the whole page one 72 dpi image) and the
  same page on Vail Resorts' CDN as a 3175 px PNG (scene7 `20251103_SO_winter-trail_map_001`, plain curl): the map
  image, cropped to the painting. Its vectors come from two older exports of the same artwork on skimap.org: the
  2023-24 trail map PDF (map 24777: every run's line a 1.15 pt stroke in green, blue, black or the freestyle
  terrain's orange, the Sunbrook inset's 0.61 pt; names outlined glyphs) and the 2024-25 winter uphill-access map
  (map 36693: the names as live text, Futura Condensed Medium 16 pt, each printed twice, in the run's colour and in
  black under it; under a white fade, some runs' lines clipped away). The map prints no symbol by a name: the
  legend rates each run by its name's colour (green, blue, black; the parks orange); Ripcord's double diamond is
  the one symbol. The Sunbrook area behind the summit is drawn only in the inset (top left). The three files'
  SHA-256s are checked.
- **Route (recipe D, then A):** each export registered on the image (`register_pages.py`): the 2023-24 page right of
  its inset (`--clip 360,0,1458,915 --features 30000 --ratio 0.8 --thresh 3`: 1256 inliers, median 1.06 px, the
  painting re-rendered a little since), its inset on this season's inset (`--clip 9,0,354,258`: 1054 inliers,
  0.49 px), the uphill map (419 inliers, 0.41 px); the affines are in `resort.py`. A clip reaching above the page
  first left the inset 16.5 px off: the tool now cuts a clip to the page, which renders only inside its box.
  `prepare.py`: the strokes 1.0 to 1.3 pt in the four colours (`extract_pdf_vectors.py`, `--clip=` for a negative
  clip), less the part this season's inset covers, then the inset's own strokes put on the image through its
  affine; the names from the uphill map's text, a label whose characters all lie on a coloured label's (or a longer
  one's) dropped as its copy, each point carried through the image onto the 2023-24 page. `pdf_resort.py` with
  `COLOR_SYMBOL`, `SYMBOL_REACH` 0, `END_REACH` 14 pt, `ALONG` 4 pt and `ALONG_NEAREST`; SNOWDANCE over PITCH
  joined, the tubing park dropped, THE JUNKYARD, BEARPAW and SWITCH BACK spelled as the report. The inset's names,
  outlined glyphs in the 2023-24 PDF, are placed by hand at their labels with their symbols (`EXTRA`), read on a
  3.5x render of that inset (`tools/archive/mount-snow/inset_ids.py`); where this season's image is too soft, the
  2023-24 page rendered on the map's grid (`ref2023.py` there).
- **Rebuild:** `tools/trailmap/resorts/mount-snow/regen.sh` (1 min); it checks the three files' SHA-256s.
- **Truth:** the trail report (`report.json`): the terrain feed of mountsnow.com's `lift-and-terrain-status.aspx` in
  Common Crawl's capture of 2025-12-14 (CC-MAIN-2025-51), 86 rows. Every printed name is in it and every run it lists
  is printed. Ratings: Ripcord double black (its two diamonds, `RATING`); two differ from the report, kept as the map
  prints them: Low Traverse (a blue name, the report green), and Ledge, listed twice (blue and black), printed
  black above and blue below: one trail, rated the harder. The parks are rated blue. Areas' elevations: the summit
  as printed (3,600 ft) for the Main Face, the North Face and Sunbrook; Carinthia's the top of the Nitro Express
  (`tools/trailmap/lift_tops.py`, now a shared tool).
- **Decisions** (`decisions.py`): every inset piece by the label on its line or the run it continues; on the main
  face, Somerset Road's and Link's dashes broken at each lift, High and Low Traverse, Snowdance Pitch from the Canyon
  top, Hop across the lift, the black Ledge from the summit, Committed's top from Skyline, Tunnel Vision's dashed
  orange line, Long John from the summit to its label, Charlie's Chase under Sap Bucket's label. Not trails: three
  links with no name. Printed with no line: Shootout, Tramline, Short Fuse and Under Pressure (glades and open slopes)
  and the Grommet, Junkyard and Launch Pad parks, markers at their names; Sap Bucket, a glade beside Charlie's Chase,
  the stretch along its name. Plummet's line carries Boulder Pile's below their junction, as the 2023-24 PDF draws it.
- **Checked:** every overlay on crops (`overlay_audit.py`, 22 sheets, every cell read; the straight runs beside the
  lifts, the North Face's lines, Boulder Pile, the inset and the hairpins of Skyline and Moonwalk at the summit on
  zoomed crops); `compare.py` against the report; hover 241/241; the app check; a rebuild from an empty work
  folder, byte for byte.

## Stratton

116 trails (97 + 19) · Vermont · one panel · areas: the report's (Upper Mountain, Lower Mountain, Sun Bowl, Glades,
Learning Areas) · `tools/trailmap/resorts/stratton/`.

- **Source:** the 2026-27 trail map PDF ("Map issued October 1, 2026", skimap.org map 48769): James Niehues's painting
  with the runs' dashes, the names and the symbols as outlines, one shape a dash; the map image is its page at 300 dpi,
  above the legend. (The 2025-26 PDF on stratton.com's interactive-trail-map page, `251021_wintermap.pdf`, was one
  flattened 3024 x 2880 image.) `editions_diff.py` finds one change in the runs: Beeline, a park's pill last season, has
  a blue square again. The new map is laid on the old by it (1700 inliers, 0.12 px; `AFFINE` composed), the points read
  by hand moved with `convert_points.py`. Its interactive map (resorts-interactive.com 1822) is the
  summer one only. skimap.org's 2025 and 2023 PDFs are flattened too; its 2022 one draws the lines as fills at
  another scale; the 2020-21 trail map PDF (map 20146) is the same artwork with its layers live: every run a 1 pt
  dashed stroke in green, blue or black, the names Brandon Grotesque Bold 6.5 pt text (black; the lifts' white), the
  symbols fills (the runs' green, blue and black; the glades' circles and squares a green and a blue of their own, up
  to 7.2 pt; black squares by some turned labels are diamonds). Both PDFs' SHA-256s are checked.
- **Route (recipe D, then A):** the 2020-21 page registered on this season's image (`register_pages.py`: 11561
  inliers, median 0.14 px; `AFFINE`); the extraction as Hunter's on its grid (`prepare.py`: strokes 0.9 to 1.1 pt,
  `pdf_labels.py`, `pdf_symbols.py` twice for the two palettes; the legend and the uphill box left out). Five
  seasons apart, the vector layer has changed in the lower mountain, found by diffing the two (the archive's
  `stratton/` scripts, Part 1's recipe D): the Progression Park is gone (`GONE`, with Beeline's and Betwixt's squares
  and Village Walk's circle); Beeline, Betwixt, Suntanner, Tyrolienne, East Byrnes Side, Big Ben and Shortcut Big Ben
  are printed elsewhere or without PARK (`MOVED`), a second TYROLIENNE by the park's pill (`NEW_LABELS`,
  `RENAME_AT`: the park; the other the learning area), four symbols new (`NEW_SYMBOLS`). `pdf_resort.py` with
  `SYMBOL_REACH` 10, `END_REACH` 8, `ALONG` 4, `ALONG_NEAREST`; three names in two parts joined; the parks and the
  names printed beside pills along their names (`LABEL_LINE`).
- **Rebuild:** `tools/trailmap/resorts/stratton/regen.sh` (1 min); it checks both PDFs' SHA-256s.
- **Truth:** the trail report (`report.json`): the conditions widget's mtnpowder feed (resort 1, its mtnfeed config
  `stratton.json`), fetched out of season on 2026-10-11, 123 rows; its six uphill routes are no runs. Spellings are the
  report's (The Chute for CHUTE, Upper and Lower Grizzly Bear, Janeway Junction, Liftline Cut Through, Number 6, Old
  Number 8). Every printed symbol agrees with it; Betwixt and Big Ben print none (`DEFAULT_SYMBOL`: the
  report's), the parks blue. Not printed: Stevek (a race venue named only in the legend's note). Areas' elevations:
  the Summit Gondola's top for the Upper Mountain and the glades, the others their highest lift's top (OpenStreetMap
  on the USGS's 10 m model, `tools/trailmap/lift_tops.py`).
- **Decisions** (`decisions.py`): Lower Kidderbrook up to the uphill route and down the boundary to the base; Free
  Fall and Bear Down beside their names and on down (drawn double now, as Upper Grizzly Bear: the old single line
  between the two), Bear Down's past Shooter to Churchill Downs, as OpenStreetMap has it (the 2025-26 data gave that
  stretch to Free Fall Gully, a glade named in the trees beside it); 91 from its circle by 91 Extension's top down to
  where its line goes on west, Solstice Way below; Lower Slalom Glade through its symbol and name (both had been joined
  by a straight line through the trees: `trail_gaps.py` and the comparison of the two seasons found them); Way Home, Lower West Meadow (through the family zone), Grizzly Access, Big D (beside
  its name, from The Chute to Upper Tamarack's diamond). The old strokes this season no longer draws (Beeline's and
  Betwixt's lines, Spillway's and Yodeler's tops drawn again some 10 px off, Village Walk's ends) are left out and the
  new lines traced (Suntanner from the Mid Mountain Lodge to the American Express base, Spillway's and Yodeler's tops,
  Shortcut Big Ben, Village Walk's and Tyrolienne's tails). Lower Wanderer's line runs past the image's right edge
  (the old page is wider): trimmed to the edge, its two parts joined along it. Not trails: the boxes' leaders, a link
  with no name. The glades print no line: markers at their names, as Mike's Cut Through (a leader into the trees)
  and Upper Down Easter.
- **Checked:** every overlay on crops (`overlay_audit.py`, 29 sheets, every cell read; Village Walk, Tink's Link,
  Suntanner, Tyrolienne, Lower Wanderer fixed and read again); `compare.py` against the report; hover 312/312; the
  app check; a rebuild from an empty work folder, byte for byte. The 2026-27 map: every overlay on crops again
  (`region_audit.py`), every overlay within 4 px of last season's but the ones changed above, hover 310/310; the app check;
  a rebuild from an empty folder, byte for byte.

## Crystal Mountain

122 trails (76 + 46) · Washington · two panels: Crystal Mountain (the map), Northway · areas: the report's (Frontside,
North, High Campbell, South, Lower Mountain) · `tools/trailmap/resorts/crystal-mountain/`.

- **Source:** the 2025-26 winter trail map PDF and the Northway inset on crystalmountainresort.com's trail-maps page,
  behind an Incapsula bot check: curl gets a 212-byte challenge page, and so does the first in-page fetch;
  `fetch_pdf.cjs` now reloads the page and asks again until the bytes are the file's kind (the inset, named .jpg,
  comes as a 1247 x 1105 WebP, skimap.org's map 30456). The PDF's one page is VistaMap's painting as vector art
  (125,000 drawings), every run a 1.5 pt stroke in green, blue or black, the names FuturaPTCond-Medium 12 pt text (the
  curved ones also as single letters; JACK'S CUT's J in another font), symbols rounded fills (a double diamond one
  fill), the peaks' and basins' names navy. The interactive map (resorts-interactive.com 1809) draws the main map's
  runs only, as a looser drawing (its lines pair with only 501 of 5910 points of the print's). Both files' SHA-256s
  are checked. The resort's 2026-27 map (a JPEG only, 9147 px; skimap.org 49278) is the
  same artwork with another partner in the bar below it: `editions_diff.py` finds no difference within this map's crop
  (four changes planted in it as a test were all found). So the 2025-26 PDF's vectors stand; it is a 404 on the site and
  is taken from skimap.org's 45729, the same file. The inset is re-encoded on the resort's site (2026-12): its routed
  lines were compared (`moved_overlays.py`) and rebuilt on it.
- **Route (recipe A, plus an image panel):** `prepare.py`: the page at 1.5 px/pt above the partners' band, the 1.5 pt
  strokes (`extract_pdf_vectors.py`), `pdf_labels.py`, `pdf_symbols.py --rounded` (diamonds and squares up to 14 pt);
  `pdf_resort.py` with `SYMBOL_REACH` 14, `END_REACH` 10, `ALONG` 6, `ALONG_NEAREST`, `SYMBOL_CENTRE` (the expert
  terrain's symbols under their names' middles), 13 names in two parts joined, two names set upside down along their
  lines renamed (YAWECIULS, TOHS GIB), Berry Patch's RIGHT and LEFT branches (`RENAME_AT`), the navy peaks and basins
  the report lists as runs (`EXTRA`), six symbols out of reach placed (`SYMBOL_OF`). The Northway panel is the inset
  upscaled 2x, read on crops and on a mask of its black ink (every run's line is black there): each name with its
  symbol, each line as points (`names.py`) routed along the ink (`route_trace.py`, the points first moved onto the
  nearest ink), one piece per line (`GROUPED`), Telluride's way.
- **Rebuild:** `tools/trailmap/resorts/crystal-mountain/regen.sh` (2 min); it checks both files' SHA-256s.
- **Truth:** the trail report (`report.json`): the conditions widget's mtnpowder feed (resort 80, mtnfeed config
  `crystal-mountain.json`), fetched out of season on 2026-10-11, 86 rows; every one is printed. Printed but not in it
  (36: the roads and links, the Campbell Basin and Southback chutes, the parks): spelled as the interactive map
  spells them (`VICOMAP_NAMES`), else as printed, each given its area by where it is printed (`NOT_IN_REPORT`).
  Ratings are the printed symbols; Berry Patch (a square), Melby's (two diamonds) and Sheppard (a diamond) differ
  from the report and are kept. Pixie Trees and Rolling Knolls Chutes (a glade, chutes) print no symbol: black;
  Gun Tower Ridge and The Airstrip: double black (`DEFAULT_SYMBOL`).
- **Decisions** (`panels/main/decisions.py`): 34 undecided pieces settled on crops, the interactive map's line where
  it showed whose a line was (Bull Run, Little Shot, Little Portillo, Employee Housing, Upper Arwine's loop round the
  Rainier Express base); the Magoos' one line cut at Little and Lower Magoo's squares; Rolling Knolls' tick from
  Downhill. Not trails: a link with no name, the Otto Bahn traverse on into Northway (named on that panel). The
  bowls, faces, chutes, glades and parks printed with no line are markers at their names (46).
- **Checked:** every overlay on crops (`overlay_audit.py`, 26 + 6 sheets, every cell read; Downhill's and Rolling
  Knolls' pieces fixed and read again); `compare.py` against the report; hover 242/242 and 44/44; the app check; a
  rebuild from an empty work folder, byte for byte.

## Brighton

91 trails (81 + 10) · Utah · one panel · areas: the report's lifts (Great Western Express, Snake Creek Express, Crest
6, Milly Express, Majestic, Explorer, Terrain Park) · `tools/trailmap/resorts/brighton/`.

- **Source:** the 2025-26 winter trail map PDF that brightonresort.com's trail-maps page links (its Sanity CDN, plain
  curl): one Illustrator page, James Niehues's painting at 312 dpi under a vector layer. Every run is a 0.8 pt stroke
  in its rating's colour (green, blue, black; the parks orange; two blues and two blacks, a stroke or two in each
  other shade), the lifts red 1.6 pt; the names outlined glyphs in Eurostile Condensed Heavy, black or a near-black,
  on a white halo (five set as text: Pine Martin, a Thunder Road, Candyland, Pee-Wee, Golden Needle); the symbols
  fills on the line by the name (green circles, blue squares, near-black diamonds, two side by side a double). Its
  SHA-256 is checked.
- **Route (recipe B):** `prepare.py`: the page rendered at 4 px/pt, the 0.7-0.9 pt strokes in the runs' colours
  (`extract_pdf_vectors.py`), the glyphs (`pdf_glyphs.py`: 420 shapes read on contact sheets into `letters.json`, a
  font no earlier map used; M and W one shape turned over, `--turned WM`; i, l and I one shape, the misreads spelled
  in `RENAME`), the text names (`pdf_labels.py`), `pdf_symbols.py`. `pdf_resort.py` with `SYMBOL_REACH` 10,
  `END_REACH` 8, `ALONG` 5, `NO_STRETCH_BESIDE` (names printed beside their lines as well as in gaps); the peaks', the
  areas' and the base's capitals left out (`is_name`); six names on two lines joined; 2nd Face read on from Majestic
  Main's last letter (`SPLIT`).
- **Rebuild:** `tools/trailmap/resorts/brighton/regen.sh` (1 min); it checks the PDF's SHA-256.
- **Truth:** the trail report (`report.json`): the resort's reportpal (`brightonresort.com/api/reportpal?
  resortName=br&useReportPal=true`, Big Sky's kind; `feed_trails.py` reads it now), fetched out of season on
  2026-10-11, 81 rows. Spellings are the report's (Pick 'Em Up, Racecourse (Snake Creek Access) for RACE COURSE).
  Printed but not in it (14: Boll Weevil, Boundary Chute, Captain Hook, Diagonal Chute, Elevator, Elk Park Access,
  Great Western, Hawkeye Access, Scree Chute, Scree Slope, Slalom Hill, Sol Bright Access, Spaghetti, Wally's World;
  Rockin' R is the report's Rockin's R): spelled as printed, each in the area of the lift it is reached from
  (`AREA_OF`). Not printed: Explorer Main and Simon's Way (the Explorer lift's beginner lines carry no name) and the
  Upper Majestic park. Ratings are the printed symbols, all as the report's once the symbols out of reach were placed
  (`SYMBOL_OF`: Pick 'Em Up's circle where Great Divide's name also starts, Hard Coin's, Lone Pine's, Randy's
  Chute's, Cat Track's, Powder Alley's, Spaghetti's); the names with none take their line's colour (Great Divide,
  Mary Back) or a bowl's or chute's black (`DEFAULT_SYMBOL`). Areas' elevations: each lift's top (OpenStreetMap on the
  USGS's 10 m model, `lift_tops.py`).
- **Decisions** (`decisions.py`): the strokes are long and carry a run and the next, so most of the work is cuts where
  the next run's symbol or name starts (Elk Park Access, Elk Park and Golden Needle; Pioneer and Great Divide; Scree
  Slope and Scree Chute; Lone Pine and Randy's Chute; Chute 2 and Wee Willow; Face, 2nd Face and Zane's; SS Traverse
  and Powder Alley; Mary Main and Lower Mary; Mary Back and Lost Maid; Christy Bowl and Slalom Hill; Main Street,
  Canyon and Waterfall); the Crest 6 top's lines (Thunder Road's start, Tantamount's and Snow Drift's off Pacific
  Highway's, Pacific Highway on past the lift's label to Shoulder's); the parks' lane down the Majestic lift; Rein's
  Run's two lines either side of its name. `pieces.py at` (a point along a piece) and `draw` (pieces over a crop)
  were added for these. Not trails: the links and run-outs with no name (one from Rockin' R to Scout's name, two black
  stubs with a diamond under Thunder Road, one under Great Divide), the Explorer lift's beginner lines, the parks'
  lane (the report's Upper and Lower Majestic), the black line down the ski-area boundary. The bowls, chutes and
  glades printed with no line are markers at their names (10).
- **Checked:** every overlay on crops (`overlay_audit.py`, 16 sheets, every cell read; the stretches beside Face,
  Candyland, Shoulder and Slalom Hill dropped and Shoulder's line split, read again); `compare.py` against the
  report; hover 253/253; the app check; a rebuild from an empty work folder, byte for byte.

## Solitude

87 trails (61 + 26) · Utah · one panel · areas: the report's (Honeycomb Canyon, Fantasy Ridge, Highway to Heaven,
Solitude Canyon, Evergreen Peak, Eagle Ridge, Moonbeam Area) · `tools/trailmap/resorts/solitude/`.

- **Source:** the 2026-27 winter trail map PDF that solitudemountain.com's conditions-and-maps page links (plain
  curl; the trail-map page is a 404): James Niehues's painting flattened, the page one 3000 x 2320 image, the
  Highway to Heaven inset top left. skimap.org's 2023 and 2024 PDFs are flattened too; its 2019-2022 ones have live
  text and strokes, but of an earlier artwork. The interactive map (resorts-interactive.com map 1811, plain curl) is
  this artwork's vector layer: 104 groups, every trail's line, letters and symbol under its name, the Nordic
  area's trails among them. Both the PDF's and the SVG's SHA-256s are checked.
- **Route (Steamboat's):** `prepare.py` is Steamboat's for this map's colours: the SVG parsed (`vicomap.py parse
  --detail`), put on the image by `VICOMAP_AFFINE` (`register_pages.py --ref` on the SVG's painting: 622 inliers,
  median 0.26 px, the painting's offset in the SVG added; then `vicomap.py fit-ink` on the print's blue: median 0.44
  px to the nearest ink pixel). The lines are kept as they are, not routed onto the print's ink (`ROUTE = False`):
  they already lie on it, and the names are printed on the lines in the run's own colour, so routing followed the
  letters (`checks/ink.py`: 76 of 77 pieces over 80% on the print's line ink as they are). The runs print no symbol:
  each is rated by its line's colour (`COLOR_SYMBOL`); the expert areas, names with no line, by the diamond or two
  over the name (one fill of rounded sides, 40 to 100 units; two side by side in one fill a double). The Nordic
  area's trails are left out. `pdf_resort.py` with `GROUPED`, `NO_STRETCH_BESIDE` (names printed on their lines;
  Honeycomb Return's, in a gap of its line, keeps its stretch).
- **Rebuild:** `tools/trailmap/resorts/solitude/regen.sh` (1 min); it checks both files' SHA-256s.
- **Truth:** the trail report (`report.json`): the conditions widget's mtnpowder feed (resort 65, mtnfeed config
  `solitude.json`), fetched out of season on 2026-10-11, 107 rows; the Nordic area's 17 are no runs of this map.
  Every group's name is the report's. Sundancer is printed once along one line (the interactive map's Sundancer
  Lower; the report lists an Upper and a Lower): one trail, as printed (`RENAME`). Tude Dudes, printed green over
  the interactive map's blue letters, is green as the report has it (`RATING`). The Highway to Heaven, printed only
  in the inset, is a marker there (`EXTRA`, its two diamonds). Not on the map: the report's Main Street and Upper
  Tude Dudes parks (park features with no name). Areas' elevations: the peaks and lift tops as printed, the
  Moonbeam Express's top for the Moonbeam Area.
- **Decisions** (`decisions.py`): Back Door's line runs on past the junction below its name down Dynamite's: trimmed
  there (`TRIMS`). Every other piece is named by its group. The bowls, chutes, faces and glades printed with no line
  are markers at their names (25), and the Highway to Heaven.
- **Checked:** every overlay on crops (`overlay_audit.py`, 15 sheets, every cell read; Back Door's line and the
  stretches doubling a line under its name fixed and read again); `compare.py` against the report; hover 209/209;
  the app check; a rebuild from an empty work folder, byte for byte.

## Snowshoe

64 trails (54 + 10) · West Virginia · one panel · areas: the report's (Snowshoe, Silver Creek) ·
`tools/trailmap/resorts/snowshoe/`.

- **Source:** the 2025-26 winter trail map image that snowshoemtn.com's maps page links (`wintermap.jpg`, 3000 x 1500
  px, plain curl; no PDF this season: skimap.org's 2024-25 PDF draws the lines as strokes over a 100 dpi painting,
  and its 2025-26 copy is this image): James Niehues's painting of Snowshoe Basin and Silver Creek, the Western
  Territory an inset on the right, the safety text below (cropped off: `CLIP`). The interactive map
  (resorts-interactive.com map 1814, plain curl) is this artwork's vector layer: 55 groups, every trail's line,
  letters and symbol, the Western Territory drawn west of the main mountain. Both files' SHA-256s are checked.
- **Route (Steamboat's):** `prepare.py` is Steamboat's for this map: the SVG parsed, registered in two parts
  (`register_pages.py --ref` on the SVG's painting: the main map 1466 inliers, median 0.17 px, `VICOMAP_AFFINE`; the
  Western Territory 4075 inliers, median 0.21 px, `WT_AFFINE`, for the SVG's units west of `WT_SPLIT`), each line
  routed onto the print's ink in its colour (`ROUTE`: Silver Creek's interactive-map lines lie some 5 px off the
  print's). Symbols up to 32 units (larger than Steamboat's); a letter T, eight straight sides, is not two diamonds
  (only a fill twice as long as wide is). `pdf_resort.py` with `GROUPED`, `NO_STRETCH_BESIDE`.
- **Rebuild:** `tools/trailmap/resorts/snowshoe/regen.sh` (1 min); it checks both files' SHA-256s.
- **Truth:** the trail report (`report.json`): the conditions widget's mtnpowder feed (resort 2, mtnfeed config
  `snowshoe.json`), fetched out of season on 2026-10-11, 65 rows. The four parks and four glades have no group in
  the interactive map: placed where printed on crops (`EXTRA`; the parks blue, each glade with its diamond), and so
  is Shamrock (its circle). Ratings are the printed symbols; Lower Shay's Revenge's two squares (the inset's double
  diamond) are in no symbol of its group (`RATING`); Knot Bumper Glades prints one diamond (the report: double
  black). Not on the map: Cubb Run Ext. Areas' elevations: each one's highest lift top (OpenStreetMap on the USGS's
  10 m model, `lift_tops.py`).
- **Decisions** (`decisions.py`, `resort.py`): where the interactive map draws a run only as a stub, or not at all,
  its name is printed on its line: the stretch along the name (`LABEL_LINE`: Cut-off, Moonshine, Tail Tree, Lower
  Ballhooter, Stemwinder), traced where the name sits on two lines or the dashes (`TRACED`: Upper Whistlepunk, Cant
  Hook); the blue line from Little Spruce's square down to Fox Chase's is Little Spruce (the interactive map's Fox
  Chase; the print's two squares start two runs); the stub at the end of Gangway's name is no line (`UNNAMED`).
- **Checked:** every overlay on crops (`overlay_audit.py`, 11 sheets, every cell read; the nine fixed above read
  again); `compare.py` against the report; hover 172/172; the app check; a rebuild from an empty work folder, byte
  for byte. The ads build: West Virginia joins the East campaign, and the campaigns' negative "snowshoe" (which
  blocked the resort's own keywords) is the sport's other words now.

## Mount Bohemia

178 trails (111 on the front, 36 on the back, 6 on Little Boho, 27 on Voodoo; Ghost Trail and Dingo on two) · Michigan ·
four panels: Front Side, Back Side, Little Boho, Voodoo Mountain · areas: the sections of the resort's own run list, and
Voodoo's two peaks · `tools/trailmap/resorts/mount-bohemia/`.

- **Source:** the resort's four 2026-27 JPEGs (mtbohemia.com, `2026-<name>.jpg`), SHA-256 checked. The front and Voodoo
  are 6200 px wide and scaled to 0.8. A fifth, Middle Earth on its own, names nothing the front doesn't and is left out.
- **Lines:** a run is a white slope between trees, with its symbols and name printed down it and no line. `names.py` has
  points down the middle of each slope, read on grid crops; `prepare.py` joins them straight and smooths them
  (`slope_trace.py`, `straight=True`). `check_lines.py` lists every stretch off the snow (`OFF`: names, titles and deep
  shade among them, so look at each), sharp bends (`KINK`), runs without a line and ratings that differ from the print.
- **Names:** as printed, but Asteroid for "Asteriod" and Sleepy Possum for "Possium". "Milkyway", "Grizzly Bears", "To
  Grand Mothers" and "Apex Chute" (the resort's list: Apes Chute) stay.
- **Ratings:** the symbols; three diamonds are the app's double black. EXTREME BACK COUNRTY's lower runs take the area's
  three. Without a symbol: The Plank and Taconite (OpenStreetMap: advanced, so black) and Little Boho's six (expert).
  Polar Bear and The Beast print one diamond above and two below: black.
- **Truth:** the resort's run list (`/current-conditions/`, 2026-12-27) gives names by section and no ratings. Twelve runs
  are on the maps and not on it (Parrot, Toucan, Grim Reaper, Screaming Banshee, Ghoul, Uphill Climb, Gobi Bear, Gummy
  Bear, Forbidden Cliffs, Milkyway, Celestial Path, Bull Moose), nor is any of Voodoo's. OpenStreetMap (`osm_check.py`)
  agrees with every rating but Polar Bear's and The Beast's, which it has both ways; Voodoo's runs have no names there.
- **Whose a stretch is:** `names.py` lists each decision (Ghost Trail along the front's skyline and down the back, Uphill
  Climb, the backcountry's lower runs from the area's title down, second arms).
- **Kept apart** (`GAPS`): Polar Bear's two halves, either side of Brown Bear. **Marker:** Dingo on the front, which only
  names it.
- **Not runs:** two pairs of diamonds with no name, the unnamed links, Voodoo's yellow slopes (New Run Expansions) and
  blue ones (a touring area).
- **Heights:** the summit's 1,465 ft for every section skied from it; Little Boho's and Voodoo's where their runs start in
  OpenStreetMap, on the USGS elevation model (`lift_tops.py`'s `ground()`).
- **Rebuild:** `tools/trailmap/resorts/mount-bohemia/regen.sh` (`IMAGES=1` for the images).
- **Checked:** every overlay on tiles of the four maps (`overlay_tiles.py`), and every stretch `OFF` lists on closer crops;
  hover 538/538; the app check; a rebuild from an empty work folder, byte for byte.

## Boyne Mountain

65 trails (3 glades, 4 terrain parks) · Michigan · one map · areas: its lifts with runs (Superbowl, Meadows, Victor & Hemlock, Mountain Express, Boyneland, Ramshead, Disciples Ridge, Alpine) ·
`tools/trailmap/resorts/boyne-mountain/`.

- **Source:** boynemountain.com/mountain-maps (plain curl) links the winter trail map PDF, a flat picture of 2963 px of October 2023, still the one there in the 2026-27 season, and the interactive
  map (resorts-interactive.com map 192). skimap.org's picture of 2023 (24638) is an earlier copy of the same map: 5.7% larger and no sharper, without one SLOW AREA and Crazy Mustache's light. The
  2019 PDF has the painting bare and larger, but older than the SkyBridge and the eight-seat Disciples chair, and in other colours: not used.
- **Image:** the PDF's picture, cut to the map (its key is left off).
- **Lines:** the SVG's, grouped by run: 61 groups, 59 with a line. Its units are fitted on the picture's green ink (median 0.47 px), and each green or blue line is then moved onto its own
  ink (`on_ink()`: under 1 px but for three runs, 1.5 px at most). Black ones stay as they are: the lights' rims and the tree trunks are black too. The thin stroke runs on under the name, so the run is whole; the name's own wide stroke is a
  line only where no thin one runs under it (Dave's Glade, Ron's Run, Doc's Canal).
- **Read on crops** (`names.LINES`): Glade and Shepherd's Glade, a name and a symbol, along the name; the four terrain parks, which no group has, down the middle of their hatched strips.
- **Names:** the map's where the groups' differ (Topnotch, Shortcut, Bobsled, Glade, Shepherd's Glade, In To The Woods). TERRAINPARK, run together in two parks' names, is two words, as in the resort's list.
  That list also has Campbell's Alley and Chmielew-ski, the slopes of two of the parks, and Hemlock Glade, Halfpipe and Zipline, which the map doesn't print: left out.
- **Ratings:** the line's colour, which its symbol repeats; two diamonds for Nose Dive and Devil's Dive. The parks have a size (S, M, L) and no rating: blue.
- **Heights:** the map prints none: the ground at the top of each lift (`lift_tops.py`).
- **Truth:** OpenStreetMap has 61 of the 65, all rated alike but the cross course, black there; not Dave's Glade, Patty Lane and two parks. Its Traveler's Station Park is on no map now.
- **Checked:** every overlay on tiles of the map (`overlay_tiles.py`), `check_lines.py` (nothing off its ink, no green or blue shape left over but the logo); hover 195/195; the app check; a rebuild
  from an empty work folder, byte for byte.

## Nub's Nob

49 trails (23 named on the front, 38 on the south side, 12 of them on both; 7 glades, one terrain park) · Michigan · two panels: Front Side, South Side ·
areas: the three parts of the mountain on its conditions page (Nub's North, Nub's Nob South, Pintail Peak) · `tools/trailmap/resorts/nubs-nob/`.

- **Source:** the two pictures of December 2026 on nubsnob.com/trail-maps/ (plain curl; robots.txt asks for twenty seconds between requests and leaves its
  PDFs out: `regen.sh` waits, and takes none), SHA-256 checked; skimap.org 51052 and 51053 are the same files. The south side's is shown as it is. The
  front's is only 1170 px wide and compressed hard, and the 2021-22 sheet (skimap.org 22145) has the same drawing at 1666 px: `painting.py` takes that one and
  lays this season's three changes on it (`editions_diff.py`: a cross-country sign, the carpet's new name, the Orange Lift's quad sign; no run).
- **Lines:** Discovery's method: white slopes between trees, no line drawn, a name along each. `names.py` has points down the middle of each slope, read on
  gridded crops. What `check_lines.py` still lists lies under a name or a sign, or is Ramblewood on the front, its top in the trees' shade behind the ridge.
- **Whose a stretch is:** OpenStreetMap's runs laid over both panels by the nine lifts: where Fun Bowl and Easy Mile begin, what leaves Sno Pro one after
  another, and what runs between Ramblewood, Duck Soup and Home Run. Each decision is in `names.py`.
- **No line:** Arena Glades, Powerline Glade, Tower Glades and Pintail Glade are markers: a name in a stand of open trees. The other three glades have a strip.
- **Left unnamed:** the clearings under the lifts, and on each panel the slopes it draws without a name (Scarface and Birch Run on the south side; most of the
  south's runs on the front). The orange pills have no names but Terrain Park's.
- **Names and ratings:** as printed: S.C. Glade, Foo-Foo Land, Goose Bumps, One Moore (Jane O. Trail on the 2021-22 sheet). Terrain Park has a black diamond; the
  four glades with two diamonds are the app's double black.
- **Truth:** the conditions page (`trail_report.py`, `report.json`) has 48 runs, all on the maps, and the same rating for each but those four glades, which it
  has as plain black. Terrain Garden is on the front map alone. OpenStreetMap has every run but Panda Land.
- **Heights:** the ground at the top of each part's highest lift (`lift_tops.py`).
- **Checked:** every overlay on zoomed views of both panels, the corrected ones again; hover 171/171; the app check; a rebuild from an empty work folder, byte
  for byte.

## The Highlands

56 trails (6 glades, 3 terrain parks) · Michigan · one map · areas: its lifts with runs (Camelot, Heather, Challenger & Amy's, North Peak) ·
`tools/trailmap/resorts/the-highlands/`.

- **Source:** highlandsharborsprings.com/resort-maps (plain curl) links the winter trail map PDF, of December 2024 and still the one there in the 2026-27
  season; skimap.org's 30770 is the same file. One page: Rad Smith's painting as an image of its own with nothing on it, the names as live text, the
  symbols and lifts as vectors, and no line for a run. The resort has no interactive map, though Boyne Mountain's has one.
- **Sharper painting:** the 2023 PDF on skimap.org (28560) has the same painting half as large again (3036 px against 2025), in Adobe RGB and placed 44 pt
  lower. Compared, nothing in it had changed; `matte_pdf_layer.py --replace` puts it in the new PDF. Both SHA-256s checked.
- **Route (Saddleback's):** points read down each run on gridded crops of the bare painting (`reading_crops.py`, `names.py`). The slopes are wide and
  shaded, and `slope_trace.py` wobbled in the narrow cuts of North Peak and hooked where one opened out: all are `P`, the points themselves, smoothed.
- **Which slope is whose:** OpenStreetMap's runs laid over the map between its lifts' ends (`osm_overlay.py`, `LIFT_ENDS`); `names.py` lists what they
  settled: where Sound of Skiing becomes South Fork, Valley View's way round the foot, the two ways round the trees on Stephen's Pass.
- **Glades:** the five the map calls so and Maple Hollow, whose symbol and name lie on a strip of trees as theirs do: a line down each.
- **Terrain parks:** the three peach bands with an orange pill (S, M, L): a line down the middle of each, from the PDF's own outlines.
- **No name:** four slopes the map names nothing on: under the Interconnect lift, under the North Peak lift, left of the Interconnect's lower trees and at
  the map's right edge. They stay without an overlay.
- **Names:** as printed (Loren's Lollapalooza Glade, Payson's Bypass), the capitals undone: The Gultch, MacGully, NASTAR, K-2.
- **Truth:** OpenStreetMap has 54 of the 56, all but Sugar & Spice and Molly's Way, five of them spelled otherwise, and rates one run otherwise: Loren's
  Lollapalooza Glade expert. Its extract also holds Nub's Nob, the next hill.
- **Heights:** the ground at the top of each area's lift (`lift_tops.py`).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); `check_lines.py`; hover 168 of 168; the app check; a rebuild from an empty work
  folder, byte for byte.

## Pebble Creek

55 trails (2 glades) · Idaho · one map · areas: the lowest lift each run can be skied from · `tools/trailmap/resorts/pebble-creek/`.

- **Source:** the resort's own JPEG, 2000 × 1500, updated September 3, 2025 (pebblecreekskiarea.com, its map page; plain curl; skimap.org 42372 is the same
  file). The app shows it cut to the painting inside the blue frame (`resort.CLIP`); `names.py`'s points stay px of the whole JPEG.
- **Not read:** the site's list of open runs. Its page loads it from `/umbraco/`, which the site's robots.txt closes to scripts. So the names were checked
  against OpenStreetMap and the older maps on skimap.org: 30568 (2024), 14668 (2018), 13954 (2017), 2675 (2008).
- **Route (Ski Apache's):** points read along each line on gridded crops, snapped to the ink and routed along it. Pebble Lane is one line of 21 turns: where
  Skyline Lift covers a turn, the stretch is read as hidden.
- **Lines that change colour:** North Traverse is printed on a blue line that goes on in black to Upper Green, Southbound Traverse on one that goes on in
  black to South Bowl. The 2008 and 2017 maps print the names on those black stretches: one run each, rated by the line its name is on today.
- **Two names on one line:** they change where another line comes in, as in OpenStreetMap: Over Run Traverse and Upper Green at the corner, Upper South Bowl
  and South Bowl where Headed South ends, Jackrabbit Bowl and Evans Glen where it crosses, Hobo and Mary's Way at the hairpin.
- **One name, two lines:** Sun Bowl, each with a square of its own.
- **A name along the slope, no line:** Lift Line, beside Skyline Lift: a line along the name. **Marker:** Way Out Woods, a name round its diamond.
- **Left out:** the Wine Tree, a landmark; the terrain park, an orange pill above Aspen Lift without a name since 2018 (the 2017 map has Side Track, Rail
  Yard and Aspen Park).
- **Names and ratings:** the map's, as it spells them (Evans Glen, Toads, Lift Line). A name without a symbol of its own (the traverses, South Bowl Glades,
  Hobo) has its line's colour.
- **Truth:** OpenStreetMap has 48 of the 55 names, and three the map doesn't print: Half-Pipe, Side Track and The Woods. It rates North Traverse black.
- **Labels in px of the whole image:** `pdf_resort.py` takes CLIP off `printed.json`'s labels itself; taken off twice, the marker stood 38 px away.
- **Heights:** the ground at the top of each lift (`lift_tops.py`); the map says 8,560 ft at the top, this 8,506.
- **Checked:** every overlay on zoomed views of the whole map; `check_lines.py`; hover 163 of 163; the app check; a rebuild from an empty work folder, byte for
  byte.

## Ski Apache

60 trails (3 of them terrain parks) · New Mexico · one map · areas: the lift each run is skied from · `tools/trailmap/resorts/ski-apache/`.

- **Source:** skimap.org 24613, a PDF of 2020 whose first page holds the map as one flat picture of 1178 × 903 under an inset of the base. The newest
  public copy, 30554 of 2024, is a JPEG of 1053 × 745 of the same drawing by Senan Gorman: `editions_diff.py` finds them alike but for the inset. So
  the app shows the PDF's picture, whole and a quarter larger. The resort's own site answers 403: look for a newer edition on skimap.org.
- **The picture** is stored with its white left transparent: `prepare.py` lays it on white.
- **Route (Pico's):** points read along each line on gridded crops (`reading_crops.py`, `names.py`), snapped to the ink and routed along it. A point near a
  symbol of the line's own colour is pulled onto the symbol, a neighbour's too (Chino's, by Ambush's square): such a stretch is read as hidden.
- **Half a pixel:** on a picture this small the lines are written at the middle of their pixels (`prepare.py`), not at the corners.
- **Two names, one run:** SBT, printed twice by a green circle, is the Sierra Blanca Trail; the 2008 map (2687, James Niehues) writes SBT on all of it.
  The blue Sierra Blanca by the gondola is a run of its own.
- **One name, two lines:** Apache Bowl is printed on both of its. Chino is printed on the line that ends on Meadows; the nameless one above it, which ends
  on Ambush, is Chino on the 2008 map (six lines and six names there) and in OpenStreetMap: both are its.
- **A name along the slope, no line:** Chute, Lower Spruce and Triple Chair 7 Lift Line: a line along the name.
- **Markers:** South Face, Baby Bear and Competition Park, a name with nothing drawn.
- **Terrain parks:** orange: Moonshine's fills its slope and Easy Street's is the strip beside the run: a line down the middle of each, shown blue.
- **Names and ratings:** the map's. It has no double diamond. Ring Tail and Sunny Side are two words with the line showing between them, not hyphens.
  OpenStreetMap spells Peebles "Pebbles" and shortens Screaming Eagle and Top Notch.
- **Truth:** the resort's own list of runs was not read (its site answers 403). OpenStreetMap has 44 names, every one of them on the map.
- **Heights:** the ground at the top of each area's lift (`lift_tops.py`).
- **Checked:** every overlay on zoomed views of the whole map; `check_lines.py`; hover 174 of 174; the app check; a rebuild from an empty work folder, byte for
  byte.

## Gunstock

57 trails (6 glades, 5 terrain parks) · New Hampshire · one map · areas: its lifts with runs (Panorama, Tiger, Pistol, Ramrod, Penny Pitou & the carpets) ·
`tools/trailmap/resorts/gunstock/`.

- **Source:** two maps of one painting by James Niehues. The print (skimap.org 32450, 2024, 1500 × 1159) has names, symbols and lines in one flat picture;
  the resort's site no longer has it. gunstock.com/winter/trail-map (plain curl) is the 2026-27 web map: the bare painting at 906 × 848 and an SVG path
  per run with its name and class. skimap.org's 2019 PDF (17100) is another artist's drawing, not used.
- **Registration:** the web map's painting lies on the print by a scale and a shift, 0.38 px rms (`resort.WEB_TO_PRINT`). The difference of the two shows
  only the print's own marks and one new slope, Toboggan Chute's: `prepare.py` lays that slope on the print, half as sharp, its colours matched.
- **The web map's data:** the page carries the day's snow report and changes daily, so `web_map.py` keeps only its runs, in `web.json`, and says what
  has changed when it reads the page again. `regen.sh` checks the SHA-256 of the two pictures.
- **Route (Pico's):** points read along each drawn line on gridded crops (`reading_crops.py`, `names.py`), snapped to the ink and routed along it. The web
  map's lines lie up to 10 px beside the print's, and more at some ends: they say whose a line is, not where it runs.
- **Only on the web map:** Ejector, Lift Line, Powder Horn Glades and Toboggan Chute, whose lines are its own (Toboggan Chute's read down the new slope).
  Blundersmoke Chute, Park Chute and Trigger Chute are lines the print draws without a name.
- **Names and ratings:** the print's. The web map and the trail report call Flintlock "The Flats" and give Birch, Gunpowder, Lower Recoil and Parallax
  Glades two diamonds, the print one. Spelt as the report has them: Redhat, Try Me, Cannonball.
- **Terrain parks:** the orange lines. Blundersmoke and Adventure Slope have a blue square as well, Sidearm a green circle: those are their ratings.
- **No name:** the blue line from the Tiger lift's top to Flintlock and the black one from the Ramrod lift's top to Tiger. They stay without an overlay,
  and so do the three uphill routes (red dashes).
- **Truth:** the trail report lists the same 57. OpenStreetMap has 49 of them, laid over the map between the lifts' ends (`osm_overlay.py`).
- **Heights:** the ground at the top of each area's lift (`lift_tops.py`).
- **Checked:** every overlay on zoomed views of the whole map; `check_lines.py`; hover 171 of 171; the app check; a rebuild from an empty work folder,
  byte for byte.

## Windham Mountain

58 trails (1 glade) · New York · one map · areas: the lift each run is reached from · `tools/trailmap/resorts/windham/`.

- **Source:** skimap.org's copy (map 30715) of the 2024-25 PDF, one page of strokes over VistaMap's painting (8,032 px wide), SHA-256 checked. It is the newest
  in public in January 2027: the resort's own site answers automated readers with a block page, which is left at that. No change of runs or lifts was found
  announced since.
- **Lines (`lines.py`):** live strokes, 1.2 to 1.55 pt wide, green, blue and black, each stopping at its run's name; the thinner black dashes over the blue lines
  of the "advanced" runs are left out. The names are outlined letters, all black whatever the run's colour, so one set of letters serves every join.
- **Reading (`names.py`):** Apex's and Eldora's: a point on each part, joined through the letters (`join_names.py`); all 81 strokes have a run.
- **No line:** Wintuck, Wigeon, Wrangler, Whistler Chute and Upper Whirlwind are points down their painted slope, from and to the runs OpenStreetMap joins them
  to. Upper Wolverine has a line below its name only. Jib Park and Whistler Park are the middle of their orange areas. Markers: Whataride Glades, Wooly Bear, and
  Mini Park, whose area lies on Lower Wraparound's own line.
- **Whose a line is:** the short dashes between Way To Go and the East Peak lift are Wanderer's end, as OpenStreetMap's run has it; Whiskey Jack goes on across
  Lower Wraparound; the black line from the Westside Six across to the Baker Double is Wedel's.
- **Names:** as printed. Lower Warpath Path is so printed in 2022 and in 2024 (Lower Warpath in 2023). Wilderness Bowl is the name of woods, with no symbol: no run.
- **Ratings:** the symbols. A blue square with a diamond in it, "more difficult (advanced)", is blue, as its line is (Steamboat's rule): World Cup, Wildcat, Wolf's
  Prey, Upper Warpath, Windfall. The three parks with an orange pill and no symbol are shown blue.
- **Truth:** OpenStreetMap has 53 of the map's 58, its own spelling apart, and lies where the lines do (`osm_check.py`); not What, Wooly Bear, Mini Park, Jib Park
  and Whistler Park. The resort advertises 54 trails: the map's without its parks.
- **Heights:** the ground at each lift's top (`lift_tops.py`).
- **Checked:** every overlay on zoomed views of the whole map; hover 168 of 168; the app check; a rebuild from an empty work folder, byte for byte.

## Belleayre

62 trails (6 glades) · New York, in the Catskills · one map · areas: the lifts the runs are reached from · `tools/trailmap/resorts/belleayre/`.

- **Source:** skimap.org's copies of the December 2026 PDF (map 49963) and of the one before, 2024-26 (39221), SHA-256 checked. The resort's own site answers automated
  readers with a challenge page, which is left at that. Both PDFs are a sheet with the map as one flat picture: 2,283 px wide this season, 4,757 px before.
- **The image (`painting.py`):** the two pictures are one drawing, px on px. The older, twice as large, is shown, with this season's changes laid on inside named boxes, only the
  pixels that changed, in the older one's colours (Nub's Nob's way): Deer Run and Lower Deer Run end and begin elsewhere, Lower Onteora is blue, Lower Algonquin has moved off the
  Overlook Quad, Cayuga stops at Dot Nebel, a carpet is gone, the legend is new.
- **Lines (`lines.py`):** by their ink, but the names touch their lines in the same colour, so a finder runs on into the letters. Names and lines are printed a shade apart (blue
  16,148,212 and 30,144,207): told apart at full size, mark by mark, before the lines are found on a copy half the size. Of the 87 black lines it finds, 20 are runs', the rest dark trees.
- **Reading (`names.py`):** a point on each part, joined through the letters (`join_names.py`). Where the crossing of two names bent the join (Dakota under Easy In) a point
  between the parts straightens it.
- **Printed twice:** eleven names are black above and blue below: Upper and Lower, as the sheet's own progression chart ("Upper Seneca & Upper Yahoo") and the resort's snow report
  call them. Deer Run and Dakota are printed twice in one colour: one run each.
- **Whose a symbol is:** the two diamonds over the ridge have an arrow each to Upper Tongora and Chippewa Glades.
- **Skier Bridge:** the blue line under those words at Overlook Lodge is a run of that name in OpenStreetMap, and with it the map has 62, its sheet's own "Trails 62".
- **No line:** the glades and four upper runs whose names fill them (Upper Winnisook, Belleayre Run, Wanatuska, and most of Upper Mohawk), Lower Mohawk, Chinook and The Canyon run
  along their names. Papoose Flats is a marker.
- **Ratings:** the symbols. OpenStreetMap rates three otherwise: Lower Onteora black (as the map had it until this season), Lower Winnisook black, Chinook blue.
- **Truth:** the sheet's count; OpenStreetMap has all but Thunderhawk, Papoose Flats and Area 15, and its network settled where Howes Highway begins and the Expressway ends
  (`osm_check.py topo`).
- **Left out:** the lettered cross-country trails (Porcupine Path, Racoon Ridge, Bobcat Blvd. and others) in blue dashes.
- **Heights:** the map's own for the three summits; the ground at the top of the Lightning Quad (`lift_tops.py`).
- **Checked:** every overlay on zoomed views of the whole map; hover 184 of 184; the app check; a rebuild from an empty work folder, byte for byte.

## Greek Peak

56 trails (11 glades) · New York · one map · areas: its lifts with runs (Visions Express & Lift 1, Lift 2, Lift 4, Lift 5, Lift 3 & the carpets) ·
`tools/trailmap/resorts/greek-peak/`.

- **Source:** greekpeak.net/ski-ride/current-conditions/ (plain curl) shows the 2026-27 map as a PNG cut to the mountain (2166 × 820) and links the full
  page (2166 × 1390, with the key, the roads and the lake; skimap.org's 45684 is the same file). The two are one drawing px for px. The cut has trees where
  the full page's key begins but a transparent sky: `prepare.py` lays it over the full page's top for the sky. No PDF, no interactive map.
- **The map:** trees, slopes, names, symbols and red lifts in one flat picture, no line for a run. White is a slope, cream one lit for night skiing, grey
  one in shade. Purple dashes are the uphill route; an orange pill is freestyle terrain on a named run, never a run of its own.
- **Route (The Highlands'):** points read down each slope on gridded crops (`reading_crops.py`, `names.py`), joined and smoothed.
- **Winding paths:** the smoothing cut the corners of the glades' narrow white paths and of Medusa's by half their width and more. Those seven runs are
  `C`, a curve through the points (`prepare.py`'s `curve`), read at zoom 5 to 8.
- **Glades:** the map letters eleven names with a brown shadow and counts eleven glades in its key: those. Nemesis, Spartan, Down n' Dirty, Keres,
  Thanatos, Trident and Lower Freebird say nothing of it in their names. Four have no path: a line from the run above, along the name, to the run below.
- **Which slope is whose:** OpenStreetMap's runs laid over the map between its six lifts' ends (`osm_overlay.py`); `names.py` lists what they settled.
- **Printed twice:** ten runs, one each. Down n' Dirty is in two woods either side of Al's Way: two lines, one run.
- **Names:** as printed (Crisaean Way, Down n' Dirty, Epicurus, Arcadian Gate); the trail report has Crisaen Way, Epicurus Way and Upper Arcadian Gate.
- **Truth:** the key counts 45 trails and 11 glades, 56 together, as read. The resort's trail report lists 57 and rates them as the map does, 21 green, 15
  blue and 5 expert; its 16 black have Al's Way Lower and Trident Lower, which the map doesn't name, and not Lower Freebird, which it does.
  OpenStreetMap rates one otherwise, Wendy's Way blue.
- **No name:** the slope from Lift 4's base down to Lift 3's top. It stays without an overlay.
- **Heights:** the ground at the top of each area's lift (`lift_tops.py`), the higher of two.
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`), the winding ones again on closer crops; `check_lines.py`; hover 168 of 168; the app check;
  a rebuild from an empty work folder, byte for byte.

## Granite Peak

67 trails (9 glades, 5 terrain parks), 11 of them with no line · Wisconsin · one map · areas: its lifts (Cupid, Blitzen & Santa, Comet, Dasher) ·
`tools/trailmap/resorts/granite-peak/`.

- **Source:** the PDF of September 2025 on the resort's trail map page (plain curl): a 2755 x 1516 pt page, strokes and outlined letters over a
  12,065 px painting by VistaMap. The app shows the page with its key, which explains the orange, the teal and the dashed lines.
- **Lines:** 1.5 pt strokes, 2.2 pt dashes on the two catwalks (Summit Trail, Eastern Escape). Nearly every line stops at its name and goes on below:
  read with `line_tiles.py`, carried through the names by the letters (`join_names.py`). No line is left over.
- **Wedge Woods** turns green below Whitetail, with a green circle and no name. The 2021 map (skimap.org) draws it as one stroke that changes its
  colour: one run, blue by the square at its name.
- **Orange and teal:** the terrain parks (The Grom Park, Sky High, Aspen) have a pill for the size of their features, the Fun Slopes (Gem Stone,
  Red Quartz, Timber Pass) a shield with a snowflake; none has a difficulty. The parks are blue, as other maps'. Timber Pass is blue in the report;
  Gem Stone and Red Quartz, terrain parks there and marked so here, are blue in OpenStreetMap.
- **Markers:** eight of the glades (brown names) and three chutes, each at its diamond. Enchanted Forest is a glade with a line.
- **Left out:** Frosty Learning, the beginners' slope beside the Frosty carpet: in the report, with no name on the map.
- **Truth:** the mountain report has all 67 and rates one otherwise, Hawk's Ridge (black); Upper Dusky, a black diamond here, is a terrain park there.
  OpenStreetMap rates 50 of them: 46 alike; Hawk's Ridge and Superstition black, Slalom expert, White Wolf's lower half blue.
- **The interactive map** (mountain.live) is the same artwork in another frame and lists each trail with its line: `mountain_live.py` lays it on ours.
  All 56 lines are the same runs, 95% of each within 10 px of the other on a 4940 px image. The best check of the names there is: look for it early.
- **Heights:** the ground at each lift's top (`lift_tops.py`).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); hover 179 of 179; the app check; a rebuild from an empty work folder, byte for byte.

## Snowriver

72 trails (19 glades, two parks), 20 of them with no line · Michigan · two panels: Jackson Creek Summit (45), Black River Basin (27) · areas: the
mountain report's five parts of the two mountains · `tools/trailmap/resorts/snowriver/`.

- **Source:** the PDF of September 2025 on the resort's trail map page (plain curl): Granite Peak's sister, by the same painter (VistaMap), a 2870 x 886 pt
  page over a painting of 11,958 px. Both mountains are on it with a mile of road between them, so the page is cut into two panels, as the resort's
  own maps of 2023 were; each is rendered on its own from the one PDF (`CLIPS` in `resort.py`). SHA-256 checked.
- **Lines:** 1 to 1.15 pt strokes (the lifts and the shuttle's road are 2 pt), dashed on the catwalks. Nearly all stop at their names: read by number with
  `line_tiles.py`, carried through the names by the letters (`join_names.py`). Sugar Hills' name is on two lines and F.I.S.'s has full stops:
  the letters' middles make a zigzag there, and points read straight on replace them.
- **Lines without a name:** Voyageur Funpark (teal, Flow Park on the 2024 map) and Bear Creek Egress (dashed green): named by the report and the
  interactive map. The short teal line under the top of Cloudfront's chair has no name anywhere: left out.
- **Markers:** the 19 glades, at their symbols (two of them, Boomer's Hideout and Glader's Gulch, have black names and the same tree sign), and
  Voyageur's Headwall, whose name stands above its slope. Gitche Gumee Gulch and Artesian Alley are mogul slopes with their names down the middle: a
  stretch along the name.
- **Names and ratings** are the print's: Yooperliite, Ox Bow, Port Side, Sailors' Delight and Gitche Gumee Gulch are spelled otherwise in the report
  (`ELSEWHERE`), and eight runs rated otherwise there and on the interactive map (Blimey Bluff, Red Night, Bowline Bluff, Densow's Dream, U.P. A Creek:
  two diamonds here, Advanced there; Lower Spillway, Paddle Shaft: one here, Expert there; Powder Pank: green here, Intermediate there).
- **Parks:** Privateer (an orange line with a pill) and Voyageur Funpark have no difficulty: blue, as other maps'.
- **Truth:** the mountain report has the same 72. The interactive map (mountain.live) too, and draws 50 of the 52 lines: all are the same runs, 95% of each
  within 14 px of the other on images of 4400 px (`mountain_live.py check`, panel by panel). OpenStreetMap still has
  many of the names from before 2022 (Indianhead and Blackjack): no help here.
- **Heights:** the ground at each lift's top (`lift_tops.py`).
- **Checked:** every overlay on tiles of both panels (`overlay_tiles.py`), the two corrected joins again; hover 176 of 176; the app check; a rebuild from an empty
  work folder, byte for byte.

## Welch Village

52 trails (40 on the front side, 13 in the Back Bowl, Allie's Alley on both) · Minnesota · two panels: Front Side, Back Bowl · areas: the snow report's three ·
`tools/trailmap/resorts/welch-village/`.

- **Source:** the resort's trail map page (`https://www.welchvillage.com/trail-map/`; plain curl). The front side is the page's own JPEG, 1,500 px wide, shown as it is: the
  PDF's first page holds a smaller copy. The Back Bowl is the picture on the PDF's second page, 1,584 px wide, cut out of its black frame: the page's own is half that. SHA-256 checked.
  skimap.org 17333 and 21078 (2018, 2021) are an older drawing of the same runs: for reading, not for showing.
- **Lines (`lines.py`):** by their ink (Monarch's way), on a copy of the front side twice the size and the Back Bowl as it is, so a unit is 1.5 px on one and 3 px on the other
  (`SCALE` per panel). At this size the JPEG prints its thin green and blue lines in several shades: one shade each found only 9 green and 8 blue lines, where several find 26 and 23.
- **Reading (`names.py`):** numbered tiles; a run is line, symbol, name, line. Where a name bends, points go through its letters: the join alone cut the corner.
- **Where one run becomes the next:** by the older drawings and OpenStreetMap (`osm_check.py topo`), which has all the runs but Amazing Grace, Cannon Ball, Jon Jon, Ski Bob and the Terrain Park. Harley's Hollow ends where Dream Catcher, Dream
  Crossing and Harley's East meet; Coulee and Paul's Trail begin where Triple R crosses Long Way Home; Crosstrail Right has two ways in and ends where Crosstrail Left and Twister
  begin; the short line from Dud's Dream to Dan's Dive is Dud's Dream's. In the Back Bowl, Lauren's Ledge leaves Adam's Abyss, and Four Score leaves Lauren's Ledge.
- **Sunrise Bowl** is printed twice, above and below where Mary Jane comes in: one run.
- **Black Forest** has its two diamonds and its name in the trees, no line: a glade (OpenStreetMap: gladed), its line along the name.
- **Parks:** the orange line beside the rope tow is the Terrain Park. Ski Bob is a blue run with two of the orange park pills on it, and nowhere else on the map has one: taken as the
  second of the two terrain parks the trail map page counts, blue as its square and the snow report say.
- **Truth:** the snow report (`trail_report.py`, `report.json`) has 53 rows: 52 are on the map, and the Magic Carpet is a lift there. One rating differs: North Cut, a black diamond on
  the map, is blue in the report; the map's is kept. So are its Carters Cliff and Great Gorge (Carter's Cliff, The Great Gorge there).
- **Heights:** the ground at the top of each area's highest lift (`lift_tops.py`); the resort gives the hill's summit as 1,060 ft.
- **Checked:** every overlay on zoomed views of both maps; hover 159/159; the app check; a rebuild from an empty work folder, byte for byte.

## Lutsen Mountains

85 trails (32 on the Ullr and Eagle map, 63 on the Moose and Mystery one, 10 on both) · Minnesota · two panels: Ullr &
Eagle, Moose & Mystery · areas: the report's four mountains · `tools/trailmap/resorts/lutsen/`.

- **Source:** the two PDFs lutsen.com's trail map page links (exported September 2025, the maps it shows in the 2026-27
  season), one page each, SHA-256 checked. The page also embeds an interactive map, not needed.
- **Lines:** strokes in the runs' colours, 2 pt on the Ullr and Eagle map, 1.5 to 2 pt on the other, dashed on roads and
  catwalks; Caribou Curve teal ("fun slope"), Timberjack orange. Lifts, the shuttle (purple) and closed areas (red) are
  other colours. Each line breaks for its name, with the symbol at the name's upper end.
- **Names:** outlined letters (`letters.json`), seeded from other resorts' same typeface; the gladed areas' brown slab
  letters read on contact sheets. Spelled by the report: "Bridge Run" is its Upper Bridge Run, "George's" George's Run.
  Names on two lines are in `TWO_LINE`; Middle Meadows, Lower Meadows and others are one line with a wide space, and need
  their stretch.
- **Ratings:** the symbols; Timberjack's is an orange park sign (the report: intermediate). The report differs on five:
  Fall Line (map double black, report black), Moose Crossing, Valley Run, White Wolf and The Stash (map black, report blue).
- **Truth:** the mountain report (`report.json`, 87 rows). Only there: Crosscut, Huff and Puff, Catwalk (Return to Eagle
  Ridge); its Bull Run is the map's Upper and Lower. OpenStreetMap (`osm_check.py`) agrees with 77 of the 82 ratings it has.
- **Whose a stretch is:** the Moose map draws Eagle Mountain's back without names: the outer line is Mogen, the inner Upper
  Bridge Run (the other map, and OpenStreetMap's Mogen further east). "Easiest Way Down" is a dashed loop off Brule and
  back, part of Brule's overlay. Second arms go to their run (Karen's Corner, Tony's Tango, Timberjack, Caroline's
  Challenge, Cascade, Moose Glade, White Birch).
- **No line:** Manitou Bowl, Fall Line, First Cut and the glades (markers); Highline, Sugar Maple and Dave's Glade have
  one. Adrenaline and Freefall are cut slopes with no line: a stretch along each name.
- **Rebuild:** `tools/trailmap/resorts/lutsen/regen.sh` (`IMAGES=1` for the images).
- **Checked:** every overlay on tiles of both maps (`overlay_tiles.py`); hover 86/86 and 161/161; the app check; a rebuild from an
  empty work folder, byte for byte.

## Loveland

93 trails · Colorado · one panel · areas: the report's lifts · `tools/trailmap/resorts/loveland/`.

- **Source:** the map skiloveland.com shows, a 1920 x 960 px JPEG (`TrailMap-96x48`, October 2025, still its map in
  2026-27; its media library has no larger copy or PDF), and skimap.org's 2015-16 PDF of the same artwork (map 9223), all
  vectors with live text, registered on it (`REG`: median residual 0.21 px). Both SHA-256s checked. The map image is the
  old page rendered at 1.5 px/pt under this season's changes (`prepare.py`): 42 regions, each looked at side by side. No run's
  line changed. New since 2015-16: half the diamonds, the "EX" marks, Tunnel Face (where East Ropes was; that moved),
  Porcupine Saddle's place, Chet's Dream (the old Lift 1), "Zig-Zag Family Ski Zone" along Zig-Zag, and the insets.
- **Lines:** 1.5 pt strokes in green, blue and black, dashed for the Easiest Way Down and the cat tracks, broken for the
  names. **Names:** live text in the run's colour, drawn twice (a halo pass, dropped); names set on two lines need
  `JOIN_GAP` 40 here. **Symbols:** read off the JPEG (`SYMBOLS`; `checks/diamonds.py` finds them). A diamond halfway between
  two names is both's (names in black are black runs anyway); one printed off to the side gives the rating only
  (`RATING`), or the stretch along the name would start with a spur to it.
- **Ratings:** the colours and symbols; EX, Extreme Terrain, is double black. The report differs on Porcupine Saddle (map
  single diamond, report double black). Velvet Hammer's own mark isn't clear on the print (an EX between it and Super
  Nova's line): double black, as the report. Royal Flush and Straight Flush, blue on the map, are the report's two parks.
- **Truth:** the trail and lift report (`report.json`, 94 runs; it spells many names its own way, `REPORT_AS`). Its South
  Chute # 1 and # 2 and North Chutes # 1 and # 2 are the map's South Chutes and North Chutes; only on the map: Tunnel Face,
  Cat's Nix Trees. Porcupine Ridge and Golden Bear are peaks. OpenStreetMap agrees with 83 of the 87 ratings it has
  (not Deuces Wild, Marmot, Primer Bowl; Cat's Nix Trees it has both ways).
- **Whose a stretch is:** the resort's 2017 master plan (skimap.org map 43546) lists every run's top and bottom elevation
  and draws the runs on an aerial photo: Cat Walk to Mambo, Upper Richard's to Richard's Run, Mambo to Home Run, Lower
  Creek Trail to Tango Road, Perfect Bowl to Scrub are cut there (`CUTS`). Sources disagree below the junction by the
  Ginny Lee Cabin: the map and OpenStreetMap carry Zip Basin Street on to Lift 8's base, the plan has Chet's Run there;
  kept as the map draws it.
- **Bowls and chutes** are a name between two lines, or over several: all of them the run's, left apart (`GAPS`), as
  `trails:apply` would join two edges round the top.
- **No line:** East Ropes, West Ropes, Tunnel Face, Cat Walk Trees and Cat's Nix Trees (markers); Fail Safe Trees has its
  lines. One short green line by the Valley's Rainbow Magic Carpet has no name.
- **Rebuild:** `tools/trailmap/resorts/loveland/regen.sh` (`IMAGES=1` for the image).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`), `trail_gaps.py` both ways; hover 269/269; the app
  check; a rebuild from an empty work folder, byte for byte.

## Loon

75 trails (73 + 2) · New Hampshire · one panel · areas: the report's (North Peak, Loon Peak, West Basin, South Peak) ·
`tools/trailmap/resorts/loon/`.

- **Source:** the winter trail map loonmtn.com's mountain-maps page links (a Photoshop PDF holding one 2500 x 1406
  px image, saved 2026-11-04: Rob Smith's painting with the Black Ridge expansion shaded in; plain curl from its Sanity
  CDN). It replaced one of 2026-08-31, stretched 1% otherwise, with Loon Mountain Park's and Off The Grid's names
  elsewhere and a freestyle pill on Springboard since; its runs and ratings are the same. The painting draws no trail lines: each run is a cut through the trees, its name and symbol printed in it.
  The page's uphill-route PDF embeds the same painting larger (8327 px) but without names, and with the routes over
  it: not used. The interactive map (resorts-interactive.com map 14, plain curl) is this artwork's vector layer: 73
  groups, every trail's line, letters and symbol. Both files' SHA-256s are checked.
- **Route (Solitude's, the lines as they are):** `prepare.py` is Solitude's for this map: the SVG parsed, registered
  on the image (`register_pages.py --ref background.png`: 1351 inliers, median 0.13 px, `VICOMAP_AFFINE`), the 5.56-unit trail strokes kept as they are (no line on the print to route them
  onto, as Mammoth's) and named by their group (`GROUPED`); the thinner blue strokes are the tree-skiing icons' trunks,
  left out. Symbols: the groups' equal-sided four-line fills (black diamonds, blue squares) and four-curve green
  circles, 18 to 50 units (`symbol_shape()`); letters only the black fills. The interactive map's symbols sit a few px
  from the print's (some moved), so they rate their runs without anchoring names.
- **Rebuild:** `tools/trailmap/resorts/loon/regen.sh` (under a minute); it checks both files' SHA-256s.
- **Truth:** the trail report (`report.json`): the site's Boyne reportpal feed (`resortName=lm`), fetched out of
  season on 2026-10-11, 93 rows; its Nordic trails and uphill routes are no runs of this map. The interactive map's
  symbols for Undercut (one diamond) and Lower Walking Boss Woods (two) differ from the print, which agrees with the
  report: `RATING`. The parks: Lil' Stash's logo (printed three times in the woods left of Lower Bear Claw) and the Air
  Site's name and freestyle pill (under the North Peak lift) are markers (`EXTRA`, blue); the report's other parks
  (Little Sister Park, Springboard Park, the Superpipe, Progression Park, Top Secret Parks, Mini Pipe) print only a
  pill or a halfpipe icon on a run, with no name: left out.
- **Decisions:** every piece is named by its group. Off The Grid's line on the interactive map, older, lies 45 px west
  of where the print has its name now, in woods with no line drawn: left out, the overlay along the printed name
  (`UNNAMED`, `TRACED`). Hannah's Bypass, printed on two lines beside its line,
  gets no stretch along its name (`NO_STRETCH`).
- **Checked:** every overlay on crops (`overlay_audit.py`, 13 sheets, every cell read; Hannah's Bypass read again);
  `compare.py` against the report (ratings all agree); hover 221/221; the app check; a rebuild from an empty work
  folder, byte for byte.

## Bretton Woods

104 trails · New Hampshire · two panels (the map, and its Rosebrook Glades inset) · areas: Mount Rosebrook, West
Mountain, Zephyr Area (the trail report's, their glades with them) and Mount Stickney ·
`tools/trailmap/resorts/bretton-woods/`.

- **Source:** the 2026-27 alpine map PDF the resort's maps page links (plain curl), the same file as skimap.org's map
  49287. One page: the map is one flattened image (4.392 px per point) with lines and names baked in, the inset another
  under it at the same scale. No older edition in the archive has the runs as vectors. SHA-256 checked.
- **Route (recipe G, step 5):** every name, its rating and its run's line read on grid crops of the page at the image's
  own resolution (`names.py`). `prepare.py` routes each line with `route_trace.py`, on masks of its own: pixels within
  48 of the ink (blue, green, black are exact), opened, specks dropped, and a cost that falls towards the line's middle.
  A name printed in a gap of its line is joined straight along its letters; round a glade's symbol the cost is flat, or
  the route goes round the white letters.
- **Glades by letters:** 40 glades are letters or numbers in a symbol on their line, named in the map's key (RA to RT on
  Mount Rosebrook, WA to WI, ZA to ZG, 1 to 5 on Mount Stickney). Two diamonds are double black.
- **Two names on one line:** the map changes the name with no mark (Bigger Ben, Big Ben, Ben; Crawford Ridge, Short
  Cut; Zealand into Bode's Run). OpenStreetMap has every run here: `osm_check.py topo` says which runs meet where.
- **Truth:** the trail report (`status_report.py`, `report.json`): all 103 ratings are the printed ones.
- **Markers** (3): Jump Turn (letters with no line), Park Street (the terrain park's orange pill, on the map alone),
  Snowplay Zone.
- **Not runs:** the blue dashes of Mt. Road and the Mount Stickney loop (Nordic access only), the orange canopy tour,
  the yellow slow zones. Two short links have no name on the map or in OpenStreetMap: from Fabyan's Express to Ben, and
  from Granny's Grit to Herb's Secret.
- **Rebuild:** `tools/trailmap/resorts/bretton-woods/regen.sh` (`IMAGES=1` for the images).
- **Checked:** every overlay on crops (`overlay_audit.py`, 108 cells); every inked line left without an overlay looked
  at (only those above); hover 318 of 318; the app check; a rebuild from an empty work folder, byte for byte.

## Red Lodge Mountain

69 trails, one a marker (a glade) · Montana · one map · areas: the chairs its snow report lists the runs under · `tools/trailmap/resorts/red-lodge/`.

- **Source:** the 2025-26 trail map PDF, flat pictures at 2808 x 1368 px. The 2024 PDF is the same artwork in the same frame at 5850 x 2850: the app
  shows that one, with the one strip that differs taken from this season's (trees painted over what was left of Lower Buckin' Chute's line).
- **Lines (`lines.py`):** Cannon's method, now a shared tool (`ink_lines.py`): each connected mark of an ink is a line, a letter or a symbol. The boundary's
  yellow dashes have black rims, which would read as lines: they are painted out first. Seven short lines are read by hand (`names.SHORT_LINES`).
- **Names:** `join_names.py`. Its first part is turned by the nearest ends, wrong for a line that comes back beside its start (Drainage); a stretch of
  points between two lines settles it, and carries a line round a bend or past other letters (Sidesaddle, Thompson's at Midway Chalet).
- **Whose line:** by OpenStreetMap (`osm_check.py topo`): the long black line under the Grizzly Peak chair is Thompson's, and Upper Limited leaves
  it where 3rd. St. comes in; the two Mines' shared foot is West Side Mine's; the last stretch to Cole Creek's base is Latigo's, which North 40 joins.
  `names.py` lists them all.
- **No line:** most greens, Misfit Toys, Show Off Alley and Big Freds are a name and a symbol on an open slope: the stretch along them. Easy Street and
  Tipi Trail are rows of green dots.
- **Names:** the map's: Bigfoot, Widow Maker, Big Freds, Buckin Chute and Headwaters, where the report has Big Foot, Widowmaker, Big Fred's, Buckin'
  Chute and Headwater's Chutes. Only 1st., 2nd. and 3rd. St. are written out.
- **#4 Road:** the first name to start with '#', which `aggregate_readings.py` took for one of its verdicts (`#UNKNOWN`) and dropped without a word: a name that is
  in the roster is a run now.
- **Truth:** the resort's snow report (`trail_report.py`, `report.json`) has all but #4 Road, every rating the same. OpenStreetMap has 55 of the
  names, all rated alike.
- **Left out:** Learning Area (only a sign on the map), Miami Beach Terrain Park (orange pills without a name) and Lower Buckin' Chute, still in the report but
  painted over on this season's map.
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); ink under all but two of the 74 stretches (`ink_check.py`: Misfit Toys and
  Easy Street, a name and a row of dots); hover 205 of 205; the app check; a rebuild from an empty work folder, byte for byte.

## Cannon Mountain

102 trails, 17 of them markers (16 glades and Ride Around) · New Hampshire · one map · areas: the trail list's parts of the mountain (Upper
Mountain, Mid-Mountain, Front Five, Tuckerbrook Family Area, Mittersill), its glades by where they are · `tools/trailmap/resorts/cannon/`.

- **Source:** the 2025-26 digital map, a JPEG of 3600 x 2025 px, on the resort's trail map page (plain curl); no 2026-27 file yet. Every edition is flat: in
  skimap.org's 2023 PDF only the legend is vector. The app shows the painting without the key at its left and the facts and notices below. The
  2019 edition (skimap.org's map 17546, 4,725 px) is the sharpest to read names on.
- **Lines (`lines.py`, by `ink_lines.py`):** a run's line, its symbol and its name stand apart, all in one of three inks, so every connected mark of an ink is one of the
  three. A line is a thin mark with the ink's own colour along its middle (a tree's shadow has it nowhere) and straighter than a letter; it is
  read by the skeleton of its stroke, moved onto the middle of the ink. The ink has two shades: thin lines print duller than symbols. It finds 168
  marks as lines, 28 of them letters or parts of signs and the sponsors' names; eleven short lines are read by hand (`names.SHORT_LINES`).
- **Names:** `join_names.py`, as Purgatory, on units of 4 px. Where a name bends hard (Middle Hardscrabble, Rabbit Path, Upper Ravine, Way Back) the way
  the tool finds through the letters cuts the bend: there the letters' middles are read. Sixteen runs have a name and no line; the name lies
  down the run in the line's place, and is the stretch (Big Link, Spookie, Lower Hardscrabble, Chute, Huckerbrook).
- **One name, two ratings:** Gremlin, Red Ball and Turnpike are printed twice, blue above and green below, and Fleitman Trail green in the Tuckerbrook
  area and blue on the way to Mittersill: the list's Upper and Lower. The blue square with no name below Baron's Run is its Lower half.
- **Whose line:** by OpenStreetMap (`osm_check.py topo`): the blue arc from Taft Slalom to Upper Ravine is Taft Slalom's, the one from Tram
  Cutback down to the lift Rocket's, and the one under Middle Ravine's symbol becomes Lower Ravine below Turnpike's fork (cut there).
- **Truth:** the resort's trail list (`trail_report.py`, `report.json`) has the same 102 trails (the map's own facts say 98) and rates one otherwise:
  Stinky Street, a green circle there, a blue square on the map. OpenStreetMap has 99 of the names; 96 agree. Candy Land and the whole of Baron's
  Run are blue there, Stinky Street green. The map's ratings are kept.
- **Heights:** the summit's is the map's, the others the ground at the top of each part's lift (`lift_tops.py`).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`), every one at least 60% on ink (`ink_check.py`); hover 272 of 272; the app check;
  a rebuild from an empty work folder, byte for byte.

## Bolton Valley

80 trails, 9 of them markers (glades) · Vermont · one map · areas: the lift that serves them (the map and the list name no parts) ·
`tools/trailmap/resorts/bolton-valley/`.

- **Source:** the 2024-25 trail map PDF, still the one on the resort's trail map page (plain curl): one page of 1170 x 864 pt, vector artwork with the
  names as outlines; only the glades' patches and the trees are images. The app shows it at 3.4 px a point, cut below Timberline's base: most of the legend is left out.
- **Lines (`lines.py`):** the easier runs and the parks have a thin stroke in their colour down the middle, broken for the name; the black runs,
  and the ends of many others, have none. Every run is painted as a white shape of its own (yellow where it is lit at night), one drawing step each,
  so where there is no stroke its line is the middle of that shape alone: `S(step, ...)` in `names.py`, followed by `slope_trace.py`. On the whole
  painting the slopes run into each other at every fork, and the middle wanders into the neighbour (Spillway, Lower Showoff): use the one shape.
  45 runs are read this way whole, 12 in part; ten are strokes alone. `lines.py` draws the shapes with their steps (`slopes.png`).
- **Joins:** a stroke's part is turned by its nearest end, wrong where a run doubles back (Peggy Dow's, Swing): a stretch of points or slope between
  the two strokes settles it.
- **Whose line:** by the interactive map and OpenStreetMap (`osm_check.py topo`): Peggy Dow's goes on along the link to the lift's midstation, Old Turnpike
  begins there; Primer Loop begins beside Bear Run; one stroke is Upper and Lower Villager's.
- **Glades:** Glades and Deer Path are slopes. Vista Glades, TNT, Lost Boyz and Adam's Solitude are gray patches with a line down each on the
  interactive map: that line, carried on to the patch's ends. The other nine are only on the print, a patch with a name and a sign: markers. Wilderness
  Woods is printed twice, a black glade and a blue one below it: two trails, as in OpenStreetMap.
- **No difficulty:** Hide Away, Moonlight Park and Valley Road have the park's orange pill: blue, as on other maps.
- **Truth:** the resort's interactive map (`interactive_map.py`, `report.json`) lists 71 runs, all on the print, every rating the same; its lines
  lie on the overlays (`mountain_live.py check`). It writes Mousehole, Lower Bently and Show Off - Upper and Lower: the print's spellings are kept.
  OpenStreetMap has all 80, 76 rated alike: the parks are green there, Adam's Solitude black.
- **Left out:** the links with no name, beside Lower Showoff, between Lower Wilderness and Old Turnpike and between Spellbinder and Showtime; the uphill
  routes (green bands) and the Nordic trails.
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); hover 222 of 222; the app check; a rebuild from an empty work folder, byte for
  byte.

## Powder Mountain

151 trails · Utah · two panels (the Upper Map and the Lower Map, as the maps call each other) · areas: the trail report's
headings (Hidden Lake, Timberline, Sundown, Sunrise, Paradise, Lightning Ridge, Cobabe Canyon, James Peak, DMI, Powder
Country, Woody's World) · `tools/trailmap/resorts/powder-mountain/`.

- **Source:** the 2026-27 PDF the resort's trail map page links (plain curl), the same file as skimap.org's map 50808. One
  page with two flattened images, lines and names baked in: the upper map (8983 x 4014 px) and the lower one (6535 x
  2908 px: Lightning Ridge, DMI, Powder Country and Woody's World from the other side). SHA-256 checked. Each image is
  cropped to its part with runs (`SHEETS`).
- **Tried:** last season's "Powder Haven" PDF (skimap.org's map 42540) has vector runs and live names, and
  `register_pages.py` lays it on both images (median residual 0.16 and 0.11 px at 0.4 scale), but it maps the members'
  side: its strokes lie on 0 to 3% of the upper map's ink and 72% of the black on the lower map's Powder Country.
- **Route (Bretton Woods', recipe G, step 5):** every name, its rating and its run's line read on grid crops of the two
  images (`names.py`: 146 names on the upper map, 55 on the lower). `prepare.py` routes the lines with `route_trace.py`.
  What differs: most lines are dashed, and run beside others of the same colour. Closing the gaps between dashes joined
  neighbours, and a flat cost off the ink let a route hop to the next line; so the cost off the ink rises with the way
  from it, and a gap of 10 px is cheaper than a parallel line at 14. Lifts and signs (thick and large) are taken out of
  the mask, black is taken narrower than blue and green (the areas' names are dark grey), spurs are cut and the route
  smoothed. The names are printed over their line: a name's points are moved to the middle of its letters.
- **Truth:** the trail report (`status_report.py`, `report.json`, 151 names). All ratings but two are the printed ones:
  Catcher Road (printed blue, reported green), Chuck's Hideout (printed blue, reported black); the print stands. The
  report splits runs the map prints twice in two colours: Sunrise and Lower Sunrise, Upper and Lower Burntwood, Upper and
  Lower Sanctuary. It also names two short lines the map doesn't: Sidewinder Connector, East 40 to Sunrise Lift Connector.
- **On the map alone** (11): Angus, Eden to Paradise, Grizzly Run, Lay of the Land, Ojeebus, Short Snort, the park's four
  lines, and a black line along the ridge printed Lightning Ridge like the blue run: Lightning Ridge (Traverse), a
  bracket of ours. **In the report alone** (11, left out): Boardercross, Bootleg, Cloud Kicker, Colt 45, Hidden Lake,
  Hooch, Lefty's Left, Moonshine Bowl, Short Fuse, Spring Creek, Sun Catcher (Lefty's Canyon's have no line on either map).
- **Markers** (2): North Slope (a name and a square in the trees), the Hidden Lake Terrain Park's sign.
- **Not runs:** the double dotted uptracks, the arrowed Uptrack Exiting Lefty's Canyon and the arrowed runouts beside the
  road (lower map), the yellow dashes and gates of the adventure terrain, the private lifts. One blue line has no name:
  from the top of Eden to Paradise to the top of Lay of the Land.
- **Rebuild:** `tools/trailmap/resorts/powder-mountain/regen.sh` (`IMAGES=1` for the images).
- **Checked:** both maps whole, every overlay in its own colour, on 30 tiles at 1.5 times the app's image;
  `check_lines.py` (stretches off their ink, inked lines without an overlay, sharp turns), every one looked at: the
  stretches pass under a lift, a sign or an area's name, the lines left are those above; hover 599 of 599; the app check; a
  rebuild from an empty work folder, byte for byte.

## Bridger Bowl

80 trails, 16 of them with no line (one terrain park) · Montana · one map · areas: its lifts, and the ridge · `tools/trailmap/resorts/bridger-bowl/`.

- **Source:** the PDF of November 2025 on the resort's trail map page (plain curl; a second PDF there has the base's buildings and car parks only): a
  1440 x 810 pt page, live text and strokes over James Niehues's painting (3,028 px, the same in the 2017 to 2023 editions on skimap.org). The app
  shows the page without the legend and the notices at its right.
- **Lines:** one stroke per run, whole under its name, so nothing is joined: a point on each (`names.py`). The six roads are purple (the key's
  Road) and rated by the symbols at their names. White Lightning's stroke reaches back only to the middle of its name: the overlay begins at the first letters.
- **The inset** of the base area draws Hickey's Hollow again, larger: two lines of one run. The two green lines beside the carpets have no name.
- **Markers:** seven names with no line (Mayo's, Fox Den, Good Clean Fun, Upper Sawmill Gulch, Bridger Return, Alpine Access, Glenn's Glade), the
  Terrain Park at the pill with its name (blue, as other maps' parks), and eight names in large black type with no symbol. Six of those stand in the
  shaded RIDGE TERRAIN, 'EXPERTS ONLY': expert. South Bowl and North Bowl stand below it, over runs with black diamonds: black.
- **Left out:** Bradley Meadows (outside the boundary) and Beacon Park (practice with transceivers).
- **Truth:** the grooming map on the resort's page (`report.json`) lists 70 runs, all here, and rates one otherwise, Emil's Mile (blue; black on the print).
  Reggie's Rodeo, the park and the ridge's names are not on its list. OpenStreetMap rates 59: 55 alike; Easy Money and Freedom black, Emil's Mile
  blue, Sluice Box's top stretch expert.
- **Its lines too:** that map is an SVG over the same painting with a named path per run (`grooming_map.cjs` saves it, `grooming_map.py` reads it), and
  `mountain_live.py` lays them on ours, half a pixel off in the median: 48 of our 63 lie within 10 px of theirs (Hickey's
  Hollow's on the main map, not the inset's). The others are drawn anew
  there, some on the slope beside the print's name (Lower Nose, Exit Chute, Thunder Road, Avalanche Gulch, WASMA); looked at one by one, all
  are the same runs. The print's lines are kept.
- **Heights:** the ground at each lift's top (`lift_tops.py`); the ridge's is the map's summit.
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); hover 208 of 208; the app check; a rebuild from an empty work folder, byte for byte.

## Great Divide

127 trails (six of them terrain parks) · Montana · one panel · areas: the lifts' faces (Rawhide Gulch, Mount Belmont, Good
Luck & Meadow Mountain, Wild West; the 2016 map's inset calls them the three faces) · `tools/trailmap/resorts/great-divide/`.

- **Source:** the image on the resort's trail map page (plain curl; 6880 x 3096 px, 2.3 MB; SHA-256 checked): one flattened
  JPEG, redrawn since the maps skimap.org has (its 2023 file is this painting bare, small). No PDF, no interactive map, no
  trail report: the conditions page lists lifts and snow.
- **Route (Powder Mountain's, recipe G, step 5):** the inks are exact, so the lines could be found by colour; numbered, they
  were read on 32 tiles with a pixel ruler, and each run written down as points (`names.py`). A run is drawn as line,
  symbol, name, line: the drawn parts are routed (`route_trace.py`), the symbol and the name joined straight. Trees and
  letters share the lines' black and green, so nothing is taken by colour alone. Rawhide Road's line is 1 or 2 px wide and
  paler: an ink of its own.
- **No line:** 50 of the runs are a symbol (or a park's orange pill) and a name along the slope: the stretch from the symbol along the name; 34 a name
  printed level beside its symbol: a marker at the symbol.
- **Which line is whose:** Pluto's leads down to Red Tail Trail and Hi-Voltage's starts below it; at the foot of Wild
  Acres' name the upper line is Go West's; the line under Quick Draw's name is Great Beyond's (`names.py` says why).
- **Letters that lost strokes** in the export (CUTLAW, KICKAFOO, HAYHCOK, MCCSE) are read with the 2016 map (skimap.org
  21337) and OpenStreetMap, which have nearly every name. Spelled as printed where the older maps differ: Attitude,
  Desparado, Voyager.
- **Ratings:** the symbols'. The red-edged diamond with a "!" is the legend's Special Conditions; OpenStreetMap rates those
  runs expert and the plain diamonds advanced: a double diamond in the app.
- **Left out:** Tall Timbers (future expansion, not patrolled), the Backyard Learning Slope (its rope tow's sign), the white
  cat roads with no name. The 2016 map's Hombre, Piskun Ridge, Forgotten Forest, Nacho, Show-Me, Dwight's Fright,
  Shady Glade and Sidewinder are no longer printed.
- **Rebuild:** `tools/trailmap/resorts/great-divide/regen.sh` (`IMAGES=1` for the image).
- **Checked:** every overlay, on 18 tiles (`overlay_tiles.py`); `check_lines.py`: no routed stretch off its ink but Red Tail
  Trail's under the drawn bridge, no line left without an overlay; hover 313/313; the app check; a rebuild from an empty
  work folder, byte for byte.

## Stevens Pass

71 trails (55 + 16) · Washington · two panels (Front Side, Mill Valley) · areas: its lifts (each run with the lift
it is skied from, read on the map) · `tools/trailmap/resorts/stevens-pass/`.

- **Source:** the winter trail map PDF stevenspass.com's trail-maps page links
  (`20241115_SV_winter-trail_map_001.pdf`, the 2024-25 edition: no 2025-26 file under the season's dated names,
  `find_source.cjs dates`, and none on the image CDN; fetched from inside the page, `fetch_pdf.cjs`, as Vail
  Resorts' sites refuse curl). Its second page holds two of James Niehues's paintings side by side, each a 100 dpi
  image under one vector layer: the Front Side, and Mill Valley (the back side) drawn at a larger scale. Each is a
  panel (`PANELS`, `panels/<panel>/resort.py`), the page rendered at 3 px/pt over its `CLIP`. The PDF's SHA-256 is
  checked.
- **Route:** the runs' 1.1 to 1.4 pt strokes in blue, black and green (`extract_pdf_vectors.py`; dashed: roads and
  cat tracks; a yellow stroke beside the runs lit at night left out). Names: outlined black glyphs in a font of
  their own (`pdf_glyphs.py`, 220 shapes read on contact sheets; M and W one shape turned, `--turned WM`; Mill
  Valley's symbols up to 15 pt, `--max-size 17`; a double diamond two diamonds apart, `--double-dist 1.6`). The
  symbols sit on the line a gap past the name: `SYMBOL_REACH` 13 pt on the Front Side, 20 on Mill Valley (its larger
  scale). Two-line names are joined (`JOIN`; `JOIN_GAP` 45 pt, as Bobby Chute and Corona Bowl print their two words
  one after the other down the line); Lower Voltage's two lines read jumbled: placed by hand (`EXTRA`).
- **Rebuild:** `tools/trailmap/resorts/stevens-pass/regen.sh` (1 min); it checks the PDF's SHA-256.
- **Truth:** none in season: the status page's trail feed is empty out of season and Common Crawl's one capture
  (November 2025, before opening) lists no trail. The printed symbols are the ratings, the parks blue; OpenStreetMap's
  piste names agree with the readings. The map's own note calls eleven names "for reference only and not designated
  trails or runs" (Big Chief Bowl, Court's Meadow, Schim's Meadow, Tye Bowl, Winnie Chutes; Pegasus Gulch, Andromeda
  Face, Waybacks, Orion Chutes, South Park, Polaris): with Barrier Bowl and Elevator (no line either) they are
  markers at their names, black. Areas: the ten lifts (`_AREAS`), tops from OpenStreetMap on the USGS's 10 m model
  (`lift_tops.py`).
- **Decisions** (`panels/*/decisions.py`): one stroke carries two runs, cut at the second one's symbol: Double
  Diamond / Lower Diamond, Hog Heaven / Hog Wild, Rock Garden / Lower Rock Garden (where Little Tree leaves it),
  Gemini / Lower Aquarius (Gemini's line runs on solid past its name to where Lower Aquarius and Lower Gemini start);
  the line by Parachute 2's name is Parachute 2's (the auto-match gave both Parachutes' lines to one), Solitude's line
  its own (not Nancy Chute's), Panorama's black line its own (not Skyline's); I-5's, International's, Broadway's (its
  dashes down to Midway's park, then solid), Waterfall's (through the parks' bands), Borealis', Lower Voltage's,
  Corona Bowl's and Aquarius Face's settled on crops; the dashed line from Aquarius' square down to Outer Limits' name
  is Outer Limits'. No trail: a dashed track from Broadway at Midway to Skyline and a green way through the learning
  terrain.
- **Checked:** every overlay on crops (`overlay_audit.py`, 13 sheets, every cell read; Gemini, Lower Aquarius,
  Outer Limits and Aquarius read again); hover 136/136 and 45/45; the app check; a rebuild from an empty work folder,
  byte for byte.

## Mt. Hood Meadows

125 trails (76 + 49) · Oregon · one panel · areas: its lifts (each run with the lift it is skied from, read on the
map) · `tools/trailmap/resorts/mt-hood-meadows/`.

- **Source:** the 2026-27 trail map skihood.com links, a JPEG (`Trail_Map_20x17_2026_27_map_APPROVED`, its CMS's
  uploads, plain curl; 6000 x 5100 px), and last season's PDF of the same artwork (`Trail_Map_20x17_2025_26`; 41 MB):
  its page 2 is the map (page 1 its back), 1440 x 1224 pt, everything vectors, the painting too (some 226,000
  drawings). The JPEG has the page's whole picture at 4.16 px/pt (`REG`, by `editions_diff.py`: median residual
  0.09 px); the map image is it from its legend's edge, at 3 px per point of the PDF (`CLIP`, `SIZE`), so the PDF's
  lines, names and symbols lie on it as they are. Both files' SHA-256s are checked.
- **What the 2026-27 map changed** (`checks/redrawn.py` measures every old line against the image's pixels of its
  colour, and matches every old name's print on it): seventeen lines redrawn a little (My Ty, Jigsaw, Mitchell Creek,
  South Canyon's loop, Daisy Bowl, Boulevard, Texas Trails, Gulch, Middlefork's foot, Accordion Bowl, Hinterlands,
  the canyon's way down and the runout), routed along the image's own line between waypoints read on crops
  (`REDRAWN`: `route_trace.py`, then centred on the line); twelve names moved, some with their symbols (`MOVED`);
  Memorial Bowl gone (`GONE`), Superbowl now Super Bowl (`KEEP_ID`), NASTAR Park misprinted Naster Park. The check
  still lists lines after that: those hidden under a sign, a lift, a park's orange (its colours are other pixels) or
  the uphill routes' dots, each looked at.
- **Route:** the runs' 0.69 pt strokes in green, blue and black (`extract_pdf_vectors.py`; the 2.78 pt green dots
  are uphill routes, the black-and-yellow dots the boundary, lifts maroon). Names: outlined glyphs in the
  near-black (`pdf_glyphs.py`; Beaver Creek's `letters.json` reads the font, 21 shapes added), one name's a
  shade darker (a second colour, the same class), Dallas Bowl set as text (`pdf_labels.py`). Symbols are fills with
  rounded corners (`--rounded`); a double diamond is one fill of two overlapping diamonds, eight sides of which four
  are cut to half (`--overlapped-doubles`, new); Daisy Bowl's square is printed turned (a blue diamond: blue). The
  bowls', canyons' and cliffs' symbols print under their names' middles (`SYMBOL_CENTRE`, `SYMBOL_REACH` 12).
  Shapes are read turned any way, so I and the hyphen, and the hyphen and the apostrophe, are one shape: Private
  Reserve, A-Zone, O-Ring and Nettie's Run spelled by `RENAME`; Show Off and Knot Hole, set close, likewise.
- **Rebuild:** `tools/trailmap/resorts/mt-hood-meadows/regen.sh` (1 min); it checks the sources' SHA-256s.
- **Truth:** the resort's trail list (`skihood.com/api/weather/trails`, its grooming report's; empty off season,
  `report.json` is it on 2026-12-29: 187 downhill rows, the gates and Nordic trails left out). Every rating agrees but
  North Canyon's (green there; the map prints a blue square at its top and a green circle lower down: blue) and Wee
  Bee Gee Bee's (blue there, printed black: black). It lists some eighty runs, roads and cut-offs the map doesn't
  print, and not Dallas Bowl, 5 Bowl, Titan, Rock Garden, Conan, Diamond, Hammer or Yoda Bowl by those names; its
  lifts differ from ours for nine runs between two lifts (Lower Elevator, Dental Floss, Gingivitis, Beaver Tail,
  Speedwell with Mt. Hood Express there): the map's reading kept. OpenStreetMap's piste names agree with the readings
  (its Wee Gee Bee Gee is the map's Wee Bee Gee Bee). Areas: the lifts, each run's read on the map (`_AREAS`; the
  gated bowls right of Heather Canyon's
  orange boundary, Clark Canyon's and the Private Reserve's with Heather); tops as printed (Cascade 7,305', Vista
  6,568', Shooting Star 6,562', Mt. Hood Express 6,548'), the rest from OpenStreetMap on the USGS's 10 m model
  (`lift_tops.py`; the map prints 5,949', 5,958' and 5,928' at the three tops beside Stadium Express's without
  saying which is whose).
- **Decisions** (`decisions.py`): Gulch's line runs from its top past its square and name down to Gingivitis's square
  (where Gingivitis starts, its name below; the auto-match gave it to Gingivitis by that square); the line through
  Forest Park's orange band is Forest Park's; 1 Bowl's only line is a stub above its name; the green line from
  Mitchell Creek's into South Canyon's is South Canyon's; Discovery Ridge's and Outer Limits' lines fork (both
  branches theirs); Hinterlands' and Accordion Bowl's lines start below their names and meet, the canyon's way down
  below them to Heather Canyon Runout's name (cut there); a black line from the trees below Elk Bowl into the
  runout prints no name (`UNNAMED`). The bowls, canyons, cliffs, woods and the parks with no line are markers at
  their names (49).
- **Checked:** every overlay on crops (`overlay_audit.py`, 21 sheets, every cell read; Gulch, Gingivitis, Show Off
  and Knot Hole read again), and for 2026-27 every redrawn line and every line `checks/redrawn.py` lists again;
  `symbol_audit.py --mode off` (three symbols off their overlay: 1 Bowl's, Hinterlands'
  and Accordion Bowl's, whose lines start away from their names); hover 277/277; the app check; a rebuild from an
  empty work folder, byte for byte.

## Mt. Hood Skibowl

74 trails (71 runs and three terrain parks; one a glade), four of them markers · Oregon · one map · areas: its four chairs, Upper Bowl, Lower Bowl, Multorpor and Cascade, and the Outback ·
`tools/trailmap/resorts/skibowl/`.

- **Source:** the 2026-27 map on the resort's trail map page (`https://skibowl.com/about-winter/trail-map/`), a PNG of 6691x4138 px (28 MB). The page shows a copy scaled to 2560 px, as
  skimap.org does (map 49257); the address without `-scaled` is the full one. SHA-256 checked.
- **Lines (`lines.py`):** Cannon's method (`ink_lines.py`), in green, blue, black and the parks' orange. The lines are 20 px wide, several times what the tool expects: they are found on a
  copy a third the size (`THIN`), after the symbols are taken out at full size. Lines thinner than a run's, a tree's shadow or a letter's stroke, are dropped.
- **Dashed runs:** eight (West Wall, Banfield, Outback 1 to 3, TT5, Powder Keg, The Chutes) are rows of black bars, each too short to be a line. `dashes()` picks the bars by their size and strings each to its
  nearest neighbours. The key does not say what a dashed run is.
- **Joined (`names.py`, `join_names.py`):** numbered tiles. 27 short lines between a symbol and a name are read by hand (`SHORT_LINES`), then laid on the middle of their own ink: two of the
  tiles had been converted two units off, which the ink showed. The letters the joiner follows are found at full size (`letters`): on the small copy fewer than one in ten were seen, and the joiner cut the corners of
  the curved names.
- **Whose line:** a symbol stands next to its name, and the line beyond it is that name's, as in OpenStreetMap: West Boundary, Red Label and Black Label Pitch follow each other down one line,
  each name with a little of the line above it; Log Road goes on from the foot of Fistful of Willows. Kelly's Cut goes on where TT5 leaves Upper Cutoff, Scotty's Way where Carolyn's
  Woods leaves East Traverse, Peak Hike where Treviso's Traverse leaves Hanna Ridge.
- **No symbol:** Pizzaz, Hanna Ridge, Peak Hike, Shortcut (black lines) and Lower Left (green): the line's colour is the rating. The parks have an orange pill and no rating: shown blue.
- **No line:** Tom Dick Bowl, Outback Glades and Five Lakes Basin are a name and two diamonds, Kev's Korner Terrain Park a sign: markers.
- **Not runs:** the yellow band (uphill travel), Lake Road, West Summit Loop Trail and Machine Road (cross country).
- **Truth:** there is no list of the runs on the site. Its text counts 71 day runs, as many as the map has without the parks. OpenStreetMap has 61 of the 74 names, 50 rated alike; the other 11 are
  as the map prints them (nine of them in the Outback, two diamonds each).
- **Heights:** Skibowl Peak's and Tom Dick Peak's from the map; the other three chairs' tops from the ground (`lift_tops.py`).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`), redrawn after the corrections; `check_lines.py`, which leaves only the gaps between two diamonds, a sign and trees;
  hover 214/214; the app check; a rebuild from an empty work folder, byte for byte.

## Sunrise Park

65 trails (two of them glades) · Arizona · one map · areas: its three mountains, Sunrise Peak, Apache Peak and Cyclone Circle, as the resort's list groups them · `tools/trailmap/resorts/sunrise-park/`.

- **Source:** the map on the resort's own trails page (`https://sunrise.ski/winter/trails-and-camera/`), a JPEG of 2500x1406 px, shown as it is. It was made for 2024-25 and is still the one the page shows this
  season. SHA-256 checked. skimap.org has the same file (map 30558) and older editions, all flat; 21260 of 2021 is the same drawing.
- **Lines (`lines.py`):** Cannon's method (`ink_lines.py`), in green, blue and black. The inks are the lines' own middles: set a few shades off, the tool found no blue line at all. No letter is green or blue, so those two
  are looked for down to 9 px (`STUB`); a black mark that short could be a letter. What is shorter still, and three chutes that run into each other (Ronnie's Dream, Suicide, Twilight), is read off zoomed crops (`STUBS`).
- **Joined (`names.py`, `join_names.py`):** numbered tiles; every run is one line carried through its symbols and names, but Apache Pass, which crosses Loafer to Lower Spruce Ridge and leaves it again lower down: two.
- **Second symbols:** three runs go on under a symbol of another rating, and the resort's list has each lower part as a run: Lower Spruce Ridge (green; the map prints Spruce Ridge again), Lower Lupe's Rainbow
  (black) and Lower Quakie (blue; no name printed at either).
- **Whose line:** Eagle Feather goes straight on under its name and Young Girl curves away beside it, as the 2021 map draws both whole. Lonestar takes the short blue stretch below Phoenician and Easy Out the green loop
  around it. Eclipse has the line it shares with the three chutes. Power Line begins where Spruce Ridge's line breaks, and ends with its name, above the stretch hatched as closed.
- **Truth:** the resort's snow report lists 67 trails by mountain: our 65, every one with the map's rating, and Bunny Hill and Wildman's Way, which the map does not print. OpenStreetMap has 49 of the names, some
  misspelt; it rates Clear Cut, Quakie and Lupe's Rainbow otherwise, where the map and the resort agree.
- **Names** as the map prints them: Rooster Pass (the list: Rooster's Pass). Quakie is a glade by the list, "Quakie (Glade)".
- **Heights:** the three peaks', as printed.
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); `check_lines.py`, which leaves Lonestar's blue stretch, three short crossings under lifts' names, and lettering; hover 195/195; the app check; a
  rebuild from an empty work folder, byte for byte.

## Sun Valley

133 trails (99 + 34) · Idaho · two panels (Bald Mountain, Dollar Mountain) · areas: the two mountains ·
`tools/trailmap/resorts/sun-valley/`.

- **Source:** this season's maps on sunvalley.com's trail-maps page (`2627_SV_Baldy_Map`, `2627_SV_Dollar_Map`, its
  CMS's `getmedia` links, since dead; skimap.org's 45002 and 45844 are the same files, and `regen.sh` takes those): each a PDF holding one picture and nothing else (Bald 4000 x 2257 px, Dollar
  4723 x 1999), the map images as they are (`extract_pdf_image.py`). skimap.org keeps the 2023-24 exports of both
  artworks as vector PDFs (Bald map 24666, 2926 x 1838 pt; Dollar 24667, 1051 x 406 pt): the runs strokes, the names
  outlined glyphs, the symbols fills, the painting an image under them. All four files' SHA-256s are checked.
- **Route (recipe D, then B):** each export's page registered on this season's image (`register_pages.py`: Bald 1453
  inliers, median 0.15 px; Dollar 761, 0.37 px; `AFFINE` per panel), and everything on it put on the image through
  that affine (`prepare.py`; the panels' settings in map px, `SCALE` 1; a piece's points off the image dropped,
  splitting it). Lines: the runs' strokes in green, blue and black (Bald 1 pt, Dollar 0.75 pt; navy rings are the
  snowmaking icons, maroon dashes the lifts) and, on Bald, the 4 pt green and blue dots of the "least difficult way
  down" (`WAY_DOWN_WIDTH`): the cat tracks on it (Leigh Lane, Bowl Lane, Broadway, Lower Broadway, Lookout Lane,
  Roundhouse Lane, Olympic Lane, Upper College, Maiden Lane, Lower Warm Springs, Lower River Run, Upper Flying
  Squirrel on its blue stretch) have no other line. Names: outlined near-black glyphs, one font for both maps
  (`pdf_glyphs.py`, 121 shapes read on contact sheets, `letters.json`); `U.`, `M.`, `L.` and `ST` spelled out
  (`RENAME`'s `get`). Symbols sit on the line a gap past the name: `SYMBOL_REACH` 22 px on Bald, 55 on Dollar
  (drawn larger); two-line names joined (`JOIN`, `JOIN_GAP` 30 and 49 px).
- **This season against 2023** (recipe D step 2, on crops): Bald prints six names the export doesn't (29 Turns, Cold
  Springs Chutes, Bear Den, Pioneer Bowl, Tim's, Sheep Camp: no line, markers at their names, `EXTRA`). Dollar:
  Graduation's run is gone (its two strokes `UNNAMED`), the Name Dropper park printed where it ran (`EXTRA`); Upper
  Trestles is now Old Bowl's lower half and Prospector Park is Sunny's Adventure Park (`DROP`, `RENAME`); Old Bowl's
  and Sepp's Bowl's lines are new (`TRACED` along the painted lines).
- **Rebuild:** `tools/trailmap/resorts/sun-valley/regen.sh` (2 min); it checks the four PDFs' SHA-256s.
- **Truth:** the trail list (`report.json`, `report_ml.py`): the resort's interactive maps on mountain.live
  (`SunValley-BaldMountain` and `SunValley-DollarMountain`, each map's `staticPoiData`; its runs' paths are drawn on
  another picture and don't fit these), fetched 2026-10-11: 140 downhill runs with their levels. The printed symbols
  agree with it (`compare.py`); five names whose match took a neighbour's symbol are rated as printed by them
  (`RATING`: Cut Off, Inhibition, Three Bears, Sunrise Bowl; 42nd Street prints none and is green). Eight of its names
  this print doesn't show as runs (the kids' adventure trails and Kinderspielplatz, College Hike Park, the Broadway
  family cross course, The Flume) are left out; Broadway Park, printed, is a park it doesn't list. Areas: the two
  mountains, their summits as printed (9,150' and 6,638').
- **Decisions** (`panels/*/decisions.py`): on Bald, Machine Rd's black arrows (its switchback above Lower
  Limelight), Graduate's line from above its square, Mid Limelight's line on past Pete's Lane, Roundhouse Slope,
  Aujus and Olympic Ridge settled on crops; the way down's dots under Maiden Lane's name are Maiden Lane's; Lower
  College's line turns west into Sunset Strip at its circle (cut there, the rest Sunset Strip's, under 42nd Street's
  name); a dash at the Flying Squirrel lift's top is no trail. On Dollar, Elkhorn Bowl's line round the bowl's rim,
  Arrowhead Way / Joint Venture one stroke cut at Joint Venture's circle, Forbidden Fruit's two lines, Cabin
  Practice's and Poverty Flats'. Runs printed down the fall line with no line (Fire Trail, Numbers, Sleeping Bear,
  Three Bears, Upper Janss Pass, Wolverton...) have the stretch along the name (`LABEL_LINE`); the bowls, faces,
  glades, the parks' features and 42nd Street are markers at their names (24 on Bald, 10 on Dollar).
- **Checked:** every overlay on crops (`overlay_audit.py`, 19 sheets for Bald and 4 for Dollar, every cell read; the
  dotted cat tracks, Lower College, Sunset Strip, Maiden Lane and I-80 read again after the way down's dots were
  added); `compare.py` against the trail list; hover 283/283 and 46/46; the app check; a rebuild from an empty work
  folder, byte for byte.

## Grand Targhee

93 trails (87 + 6) · Wyoming · one panel · areas: its lifts, and Mary's Nipple (hiked) ·
`tools/trailmap/resorts/grand-targhee/`.

- **Source:** the 2026-27 trail map PDF grandtarghee.com's trail-maps page links (plain curl, 10 MB; skimap.org's
  copy is the same file): one page, 1817 x 997 pt, a 600 dpi painting under vectors. The map image is the page
  rendered at 2.75 px/pt. Its SHA-256 is checked. The 2025 edition (skimap.org 35938) has its names as live text: it
  settled one line.
- **Route:** the runs' 1 pt strokes in green, blue and near-black and the traverses' 1.5 pt dashed ones
  (`extract_pdf_vectors.py`; the lifts are maroon, the boundary yellow dots, the hiking routes orange). Names:
  outlined glyphs in the near-black, Mt. Hood Meadows' font (its `letters.json` read two thirds of them, the rest on
  two contact sheets); every name sits in a gap of its own line, with its symbol on the line at its upper end, so 165
  of the 187 pieces named themselves. Symbols are fills with rounded corners, the diamonds in pure black, the double
  ones overlapped; Wachabe Woods' diamond closes with a speck of line, which `pdf_glyphs.py --rounded` now ignores.
- **Rebuild:** `tools/trailmap/resorts/grand-targhee/regen.sh` (10 s); it checks the PDF's SHA-256.
- **Truth:** the resort's lifts & trails report (`report.json`: a plain HTML page, 108 rows, each run in its lift's
  zone with its rating), fetched in season: spellings and areas. It lists long runs in upper, middle and lower parts;
  the map prints one name, so each is one trail. The ratings agree with the printed symbols but for Screaming Cheetah
  (black here, intermediate there: the print's). Printed and not listed: Thunder Trees. Listed and not printed:
  Blackfoot Traverse Trees, South Beach, the Sweetwater park.
- **Decisions** (`decisions.py`): Rendezvous' and Jack Straw's lines break where Goat Path's crosses and go on below
  it; the green line and circle from the Shoshone lift's top are North Pole's (this edition stops the line short of
  the park's orange band, the 2025 one runs it in), the band traced down its middle; the black line under Bobcat's
  name is Bobcat's, not Middle Earth's beside it; the dashed traverses are drawn in several strokes, all theirs; the
  gaps of the five names set on two lines are bridged by hand. Lost Warrior, Powder Cache, Middle Earth, Tanglefoot,
  Thunder Trees and Waterfall print no line: markers.
- **Checked:** every overlay on crops (`overlay_audit.py`, all 93 cells); every symbol on its own overlay
  (`symbol_audit.py --mode off`: none off); hover 267/267; the app check; a rebuild from an empty work folder, byte for byte.

## Sun Peaks

157 trails (133 + 24) · British Columbia · two panels: Full map, West Bowl · areas: the status page's five mountains ·
`tools/trailmap/resorts/sun-peaks/`.

- **Source:** the 2026-27 alpine map PDF sunpeaksresort.com's trail-maps page links (plain curl, 8 MB; skimap.org
  45445 is the same file): one page, the painting under vectors, the West Bowl seen from its other side in a frame at
  the top left. The full map's image is the page at 1.05 px/pt with the inset painted white, the West Bowl's at 1.5.
  Its SHA-256 is checked.
- **Route:** the runs' 5.5 to 9.5 pt strokes in their colours (`extract_pdf_vectors.py`; the easiest way down dashed in
  light green, the ski-outs dashed orange), names as live text, each symbol a Wingdings character before its name. The
  print shows each name in a gap of its line, but the stroke runs on whole under it: matched by the letters over each
  piece (`MATCH_ENDS = False`, `ALONG_FIRST`, `ALONG_NEAREST`, `ALONG_SHORT`, `SYMBOL_ON_LINE`), nearly every run named
  itself. Matching by line ends had put names on their neighbours.
- **Rebuild:** `tools/trailmap/resorts/sun-peaks/regen.sh`; it checks the PDF's SHA-256.
- **Truth:** the resort's Lifts & Trail Status page (`report.json`: 157 rows by mountain with ratings, in season);
  every rating agrees with the print. A run it lists in upper and lower parts is one trail, as the map names it, but
  for Chute, whose parts the map names and rates apart. Its Gil's Area is the area's title. Printed and not listed:
  nine ski-outs (`CONNECTORS`), rated by OpenStreetMap or the runs they serve. 7 Mile Road prints no symbol: black, by
  the map's note ("for advanced skiers") and the report, which files it under its parks.
- **Decisions** (`panels/*/decisions.py`): OpenStreetMap's network (`osm_check.py topo`) settled the unlabelled ends:
  Blue Line goes on down to the Crystal chair's base, Grand Return past Home Run to the Morrisey Platter, Homesteader
  takes the green line below its meeting with 5 Mile, Munro Ridge starts at Sunburst's top and Blazer leaves it. Ten
  short links have no name on the map, nor do the two uphill hikes. I'Dunno's line runs under Home Run's for a while.
  The four parks are orange bands, traced down their middle; Downtown is a name with no line, the stretch along it. The
  16 glades are numbers named by the page's key: markers, like Gil's open faces, Chief, Crystal Bowl and Freddy's.
- **Inset:** its 18 runs are on the full map too, crowded together there: each has an overlay on both panels.
- **Checked:** every overlay on crops (`overlay_audit.py`, 157 and 18 cells); every symbol on its own overlay but Front
  Door's and Mid Mountain's, printed beside their lines (`symbol_audit.py`); hover on both panels; the app check; a
  rebuild from an empty work folder, byte for byte.

## Revelstoke

88 trails (69 + 19) · British Columbia · two panels: Full map, North Bowl · areas: the lifts and stretches the
grooming report lists its runs under, and the North Bowl · `tools/trailmap/resorts/revelstoke/`.

- **Source:** the 2026-27 map PDF revelstokemountainresort.com's trail-maps page links (plain curl, 1.6 MB; skimap.org
  50979 is the same file): one page, a James Niehues painting under vectors, the North Bowl from its other side in a
  frame at the lower left. SHA-256s checked. The full map's image is the page at 0.8 px/pt (the painting has 0.43 in
  every edition) with the logo, the patrol's telephone number and the inset's frame painted over with the painting
  under them (`COVER` in `prepare.py`), the North Bowl's at 2 px/pt.
- **The inset's painting:** 0.26 px/pt in this PDF, a blur. The 2025-26 one (skimap.org 39313) holds it at 2.1 as an
  image of its own (xref 203): registered on this season's by SIFT (`OLD_INSET`: 373 matches, 0.3 px rms) and laid into
  it. Compare the embedded images of the older editions before settling for a coarse one.
- **Route:** the runs' 9 pt strokes (the inset's 5; the return route's dashed ones 11) in their colours, names as live
  text drawn three times each (a dark copy, a white halo, the name), symbols small fills. The strokes run on whole under
  the names: Sun Peaks' settings. Left out: the straight black lines from the signs and the four bowl runs' names on the
  full map to the places they name (`SIGN_LINES`).
- **Truth:** the resort's Lifts & Grooming page (`report.json`: 44 rows under five lifts and stretches, in season;
  `tools/trailmap/reports/revelstoke_grooming.py`). It lists only what is groomed: the bowls, the glades and the
  expert runs are the map's. Two ratings differ, as printed here: Bread & Butter (map black, report blue) and Hickory
  Run (map blue, report black). Pole Drop is on the report and not named on the map: the blue line beside the Stellar
  chair, the third of the three blue runs the report has there. The Last Spike, Snow Rodeo, Devil's Club and Pitch
  Black are printed in parts, each a trail in the stretch the report lists it for.
- **Decisions** (`panels/*/decisions.py`): OpenStreetMap's network (`osm_check.py topo`) settled the unlabelled ends:
  Critical Path is the black line from the Stoke chair's top and the one below The Last Spike, Fast Fred's starts on
  Snow Rodeo (black as far as Devil's Club), Greenhorn ends back on The Last Spike, Big Woody starts at Monkey Bars'
  end, the bowl runs' common way out is Powder Assault's, the blue leg beside the dashed Downtowner is Downtowner's too.
  Pitch Black's parts meet on The Last Spike by the Stoke chair's base, as the others' do where the colour changes.
  In the inset Burn Down's line lies under Sally Alley's for 145 px: that stretch is Sally Alley's.
- **Heights:** printed on the map, or the resort's Mountain Stats page's (the Stoke chair); Ripper's and Stellar's from
  the ground at their tops (`lift_tops.py --dataset srtm30m`).
- **On both panels:** thirteen runs of the Ripper and Stellar chairs (and Big Woody), an overlay on each. The full map only
  points at Mania, Drop In, Sweet Spot and Meet the Neighbours: theirs are on the North Bowl panel.
- **Rebuild:** `tools/trailmap/resorts/revelstoke/regen.sh`.
- **Checked:** every overlay on crops (`overlay_audit.py`, 67 and 34 cells); every symbol on its own overlay
  (`symbol_audit.py`: none off); hover 181/181 and 84/84; the app check; a rebuild from an empty work folder, byte for byte.

## Big White

112 trails · British Columbia · one panel · areas: the lifts the grooming report lists its runs under ·
`tools/trailmap/resorts/big-white/`.

- **Source:** the 2026-27 alpine map PDF bigwhite.com's maps page links (plain curl, 4.3 MB; skimap.org 45482 is the
  same file). SHA-256 checked. The image is the page's map area at 1.25 px/pt, the painting laid in once
  (`matte_pdf_layer.py`).
- **Route:** every run's line is a filled outline 3.5 pt wide in its colour, drawn whole before the names, so the page's
  order parts the lines from the letters (`pdf_outline_lines.py --seq`; Ogopogo Trail's is drawn later). Two things new
  there: an outline is split at its line's two flat ends (`--caps`), as these lines curl back and their two farthest
  points aren't their ends; and a line that closes on itself is an outline with a hole (`--rings`: Moonlight Run and
  Blue Ribbon). Names in outlined capitals, glades and places in small letters (`letters.json`, 181 shapes), matched
  with Sun Peaks' settings.
- **Truth:** the resort's grooming report (`report.json`: 118 rows by lift;
  `tools/trailmap/reports/bigwhite_grooming.py`). One rating differs, as printed here: Falcon Access (map blue, report
  green). Its names differ in nine (`PRINTED`): Trappers Trail, Easy Out (Rocket Easy Out here) and others; it rates
  upper and lower parts apart, alike each time, and only the Distributors are printed apart here. Not on this map: the
  ice rink, the Nordic trails, the beginners' carpets. On the map only: Ribbon Glades and Loose Moose Lodge, a
  children's trail.
- **Decisions** (`decisions.py`): OpenStreetMap's network (`osm_check.py topo`) settled the forks: Moonlight Run leaves
  Blue Ribbon and meets it again, Black Magic leaves Black Jack, Perfection starts on Exhibition and takes
  Distributor's line on, Highway 33 runs on to the Bullet Express, Serwa's goes on through the 45 px it shares with
  Sleepy Hollow and Meadowlark. The green link from Whoop Dee Doo to Perfection's foot has no name anywhere.
- **No line:** the fourteen glades, Easter Chutes, Sun-Rype Bowl, Enchanted Forest and TELUS Park are markers.
- **Heights:** the resort's Mountain Stats page, the top of each lift.
- **Rebuild:** `tools/trailmap/resorts/big-white/regen.sh`.
- **Checked:** every overlay on crops (`overlay_audit.py`, 112 cells); every symbol on its own overlay (`symbol_audit.py`:
  one off, Home Run's, printed beside its line with an arrow to it); hover 300/300; the app check; a rebuild from an empty
  work folder, byte for byte.

## SilverStar

136 trails (122 + 14; three of them terrain parks) · British Columbia · three panels: Front Side, Back Side (Putnam
Creek), Alder Point · areas: the trail report's sectors (Comet, Attridge, Silver Woods, Putnam Creek, Silver Queen) ·
`tools/trailmap/resorts/silverstar/`.

- **Source:** the 2025-26 PDF the resort's winter maps page links (plain curl, 5.8 MB; skimap.org's map 36748), still its
  current one on 2026-12-30. SHA-256 checked. It embeds three flattened JPEGs (2848x1801, 2790x2035 and 885x801 px)
  with every line, symbol and name painted in, under a few vectors (titles, notes, the uphill route): the images are
  taken out as they are and cut to their maps (`resort.BOX`), so nothing is resampled.
- **Route (Powder Mountain's, recipe G, step 5):** the lines are solid, about 5 px wide, in inks the painting has too
  (black trees, blue shade), so colour alone doesn't find them. Points were read on ruled crops at 4x, each is moved at
  most 4 px onto its line (`snap`), and the way between two is routed on the distance from the ink, never more than 8 px
  from the straight way. A name stands in a gap of its line: symbol and name are joined straight, unless the line shows
  beside the name (Wee Willie, Uncle Buck, Minerva and a few more): then the points are the line's and the label's place
  is in `BESIDE`. A point read close beside a black name can snap to one of its letters: a straight gap (`None`)
  past the name is the cure.
- **Truth:** the lift and trail status page (`report.json`: 138 rows; `status_report.py`). Every rating agrees with
  the printed symbol. The map's spelling is kept where the report has another (`ELSEWHERE`: Fast Back, Sore Back, Bus Back,
  Abbot's Gulch and others); Big Dipper's two halves there are one run here, and the uphill track is no run.
- **Shared stretches** are the runs' OpenStreetMap has them on: Shooting Star has the top it shares with North Star.
- **No line:** eleven glades and Abbott's Gulch are markers at their symbols, Start Park and Bannister Park at their
  signs; Sunny Glades, Spruce Meadows and Gopher Glades are the stretch along the name written down their slope.
- **Three panels, one list:** the inset draws the back side's right end larger, so its 21 runs have an overlay on both; the
  six ways round from the summit are on the front and the back.
- **Not runs:** the red dashed access traverse at Alder Point, the yellow uphill route, the beginner zone's carpet, the
  short black link between Where's Bob and Stardust, and the green line from the Silver Woods chair to the village, which
  has no name on the map (OpenStreetMap: Silverwoods Skiway).
- **A line that closes on itself** (SilverStar Terrain Park's loop) must not end on its first point: the simplifier makes a
  point of it and the run has no overlay. Its ends stay 3 px apart; `check_lines.py` lists such runs (`EMPTY`).
- **Heights:** Comet's top is the printed summit; the others' are their highest lift's (`lift_tops.py`, SRTM).
- **Rebuild:** `tools/trailmap/resorts/silverstar/regen.sh` (`IMAGES=1` for the images).
- **Checked:** every overlay, on 4x tiles of the three maps (`overlay_tiles.py`); `check_lines.py`: no routed stretch off
  its ink but short ones where a lift, a sign or another line covers it, each looked at on a crop; hover 461/461; the app
  check; a rebuild from an empty work folder, byte for byte.

## Red Mountain

105 trails (78 on the front, 39 on the south, 34 on the north; 36 of them on more than one) · British Columbia · three
panels: Front Side, Granite South & Paradise, Granite North · areas: the mountains, and the Paradise and Topping Creek
lifts' · `tools/trailmap/resorts/red-mountain/`.

- **Source:** the 2024-25 PDF, from skimap.org (map 30096; redresort.com refuses automated visitors, and it was left
  alone). One page of flattened, lossless paintings: `XREF` 8 is the front, 10 and 11 the insets A and B, 9 an overview
  that names only lifts and shows the two insets' areas. SHA-256 checked. The 2025-26 edition (map 36741) has the same
  paintings and runs in smaller, lossy JPEGs.
- **Which inset is which side:** by OpenStreetMap's runs: the named runs on A lie south of the Motherlode lift's top,
  B's north of it.
- **Route (SilverStar's), on a copy enlarged twice.** Inks green, blue and black. A list of points is joined straight
  (under a name, a lift or a symbol) and makes the run a printed label; a list of one point only holds the way and makes
  none, so a line that merely passes under another run's name doesn't get a second label.
- **A run named on a painting that doesn't draw it** (Beer Belly and Jumbo on the front, Shoulder on the south: a symbol
  and a level name there, a line on another painting) gets a marker there too: `MARK_DRAWN`. A name with no line on any
  painting has one wherever it is printed (`MARK_ON_EACH`).
- **Truth:** no trail report could be read, and the map has no list. OpenStreetMap (`osm_check.py`) agrees with every
  rating it has; Papoose Bowl has none there. Only there: Eureka!, Jumbo Trees, Molly's, White Riot, Powder Fields
  Traverse's upper part; only here: Chipotle's, Pale Face, Roots Meadows, T-Bar Slope. The legend counts 119 marked runs;
  105 names are printed.
- **Names:** as printed, but Topping Street for "Topping St.". `ELSEWHERE` has OpenStreetMap's other names (Indian Flats
  for Huckleberry Flats).
- **Ratings that differ along a run:** Back Trail's last stretch by the T-Bar is green on the front and blue on both
  insets; its symbol is a blue square everywhere.
- **Where one run ends and the next begins:** `names.py` lists each decision (Easy Street and Southside Road, Golden Dawn
  and Topping Traverse, the long blue traverse that is all Get Up Stand Up, ...).
- **Kept apart** (`GAPS`): Powder Fields Traverse's two arms. **Not runs:** the Kirkup cat road, the service road,
  Millennial Loop, Black Jack's cross-country trails. The legend's terrain park is an orange area without a name.
- **Heights:** the four peaks' as printed; the tops of the Paradise and Topping Creek lifts on the elevation model
  (`lift_tops.py`, SRTM 30 m).
- **Rebuild:** `tools/trailmap/resorts/red-mountain/regen.sh` (`IMAGES=1` for the images).
- **Checked:** every overlay on 3x to 5x tiles of the three maps (`overlay_tiles.py`); `check_lines.py`: off the ink only
  under lifts, names and symbols, no `KINK` but the hairpin the map draws; hover 206/206, 101/101 and 84/84; the app check; a rebuild from an
  empty work folder, byte for byte.

## Whitewater

119 trails (46 on Raven, 36 on Summit, 37 on Glory, 7 on the Short Side; six of them on more than one), twelve of them markers · British Columbia ·
four panels: Raven, Summit, Glory, Short Side · areas: the three sides of the mountain, as on the resort's grooming page ·
`tools/trailmap/resorts/whitewater/`.

- **Source:** the 2026-27 map on the resort's own page (`https://whitewatermountainresort.com/trail-maps/`), two PNGs, not PDFs: 3600x5400 px with three aerial
  photographs, each beside a printed list of its runs, and 6667x6667 px for the Short Side. skimap.org has the same files (maps 48860 and 48861). robots.txt asks
  for ten seconds between requests. They are the newest and sharpest there.
- **Lines and labels (`lines.py`):** every line and every label is flat ink: green 0,164,86, blue 45,165,222, black 2,3,4. A name is a pill of the ink with
  white letters, laid on its line, so the pill's middle line is a part of the run too. The photographs have shadows as black as the ink: marks under 250 px
  are dropped, then letters are filled as holes, pills found by opening, and side-by-side pills parted by the distance from their edge. What is left is thinned
  to lines.
- **Which piece is whose (`names.py`):** read on numbered tiles, line, label, line; a double diamond between a label and its line is bridged
  (`join_names.py`). Two were settled by the 2019 edition: the black line that ends at the label "Summit Ski Way" is Dynamite's top (map 14792), and the lower
  traverse under the Glory Chair is Backside Ski Way as well as the upper (map 14790).
- **No line:** a name with no dash at its ends is a marker, at its two diamonds or just above the name. Jann's Gully, False Signal and the green Yankee Girl have short
  dashes: lines.
- **Names:** the printed lists'. Yankee Girl is there twice, green above and blue below: two trails of one name (`DISPLAY`). The label "Nickle & Dime" is a slip: the list and the grooming page
  have "Nickel & Dime".
- **Truth:** the resort counts 119 runs, 10 green, 34 blue, 56 black and 19 double black (`/faq/`): the same as here. Its grooming page (`report.json`,
  `status_report.py`) lists 45, six runs in an upper and a lower part, every rating the same. OpenStreetMap has 90 of the names, every rating the same.
- **Heights:** the tops of the Raven, Summit and Glory chairs, from `/faq/`.
- **Checked:** every overlay on 1.5x tiles of the four photographs (`overlay_tiles.py`); `check_lines.py`: off the ink only where a run passes under a lift, a symbol or another run, and no
  drawn line left over; hover 134/134, 88/88, 111/111 and 21/21; the app check; a rebuild from an empty work folder, byte for byte.

## Panorama

140 trails (131 + 9; 24 runs drawn on both) · British Columbia · two panels: Full map, Taynton Bowl · areas: the parts of
the mountain the daily snow report lists its runs under · `tools/trailmap/resorts/panorama/`.

- **Source:** skimap.org's map 29614, the September 2024 PDF (plain curl, 6.9 MB). The resort's map page still shows the
  2024-25 edition in December 2026, on issuu, with no file to download. SHA-256 checked. One page of two paintings: the
  whole mountain, and above it the Taynton Bowl from its other side. The logos, the legend and the boxes over the main
  painting are painted over with the painting under them (`COVER`).
- **Route:** strokes 1.16 pt wide (the bowl's 1.24) in the trail colours, drawn on whole under the names (Revelstoke's
  settings), names as live text, symbols small fills. A black fill of four sides is a diamond only when its sides are
  alike: the three "access" arrows are not. The dots on yellow are the "signature tours", beside the runs' own lines:
  left out.
- **Truth:** the daily snow report (`report.json`: 145 runs, `status_report.py`; `compare.py` looks a run up under the
  report's spelling with `ELSEWHERE`). Three ratings differ, as printed here: Cauldron (map black, report double black),
  Detour and Schober's Glade (map black, report blue). On the report and not on the map: Sidebocks, black lower halves
  of Heaven Can Wait and Little Dipper, the Jib, Stringer and Powder Trail parks. Cliff Glades is on the map alone.
- **Two panels, one list:** the bowl's panel names the runs that end on the ridge, so it settles the ridge on the full map:
  Outback Ridge from the summit to the Goldie Plateau's far end, Ridgeback from there; and that the unnamed arm above
  Devil's Drop is Donny B's top. The nine runs down the hidden side are on the bowl's panel alone.
- **Decisions** (`panels/*/decisions.py`): OpenStreetMap's network (`osm_check.py topo`) for the unlabelled ends. A second
  arm or way round that comes back into the same run is that run's (Get Out!, Sidewinder Glades, Tree Time, Cliff Glades,
  Loose Moose, McIntosh Way, Ktunaxa); links between two named runs stay unnamed, as there, and so do two lines with a
  symbol and no name. The Horseshoe Terrain Park has an orange band and sign and no line: it is traced down the band.
- **A run's two tops** end near each other and near the other arm, and the joining step bridged them by a stub that is on
  no line: `GAPS` keeps them open. (Until this resort an end was still extended onto a line across such a gap.)
- **A dropped name frees its symbol:** Schober's Glade's marker at its name's middle lay on Upper Canadian Way's line, so
  the name is placed by hand lower down (`DROP`, `EXTRA`). Its diamond then rated Upper Canadian Way black, until
  `SYMBOL_OF` gave it back. Run `compare.py` again after every such change, not once.
- **No line:** Grice Paddy, Schober's Glade and Secret Forest are markers at their names.
- **Heights:** the Goldie Plateau and the summit as printed; the others' are the tops of their lifts (`lift_tops.py
  --dataset srtm30m`).
- **Rebuild:** `tools/trailmap/resorts/panorama/regen.sh` (`IMAGES=1` for the images).
- **Checked:** every overlay on 2.4x tiles of both maps (`overlay_tiles.py`); every symbol on its own overlay
  (`symbol_audit.py`) but four, printed between their run's two lines (Alive Glades, Bell's Landing, Heli High, Star
  Fire); hover 387/387 and 99/99; the app check; a rebuild from an empty work folder, byte for byte.

## Kicking Horse

149 trails · British Columbia · two panels: the mountain ("Full map") and its ridge photographs ("Ridges & Chutes") ·
areas: the map's five bowls and the report's Lower Mountain · `tools/trailmap/resorts/kicking-horse/`.

- **Source:** the 2026-27 folded map PDF kickinghorseresort.com's resort-map page links (plain curl, 3.2 MB), one page:
  James Niehues's painting under vectors at the right, eight photographs of the ridges with their chutes drawn on at
  the left, a key of numbers between them. The painting is embedded at 100 dpi; the resort's 2022-23 sign map
  (peakrankings.com) embeds the same picture six times as wide, swapped in by `matte_pdf_layer.py --replace`. Both
  SHA-256s are checked. The photographs have no better copy; the warnings printed under them are painted over.
- **Route:** every run is one stroke from end to end, drawn on under its symbols (`WHOLE_LINES`), and no run is named
  on the map: its number stands in its symbol, white, in outlined digits (`letters.json`, 29 shapes) or live text.
  `prepare.py` finds the symbol under each number, so the name comes from `KEY` (`GROUPED`, Banff Sunshine's way).
- **Photographs:** windows on two wide artworks, placed four times and cropped to another ridge each time, so a
  photograph's lines and numbers are taken by its drawing steps (`PHOTOS`) and cut at its orange frame. Read by
  position alone, the other placings' chutes come in too (T1 North's window holds Whitewall's numbers, and 117 to 120
  lie unseen over the mountain's legend).
- **Truth:** the resort's grooming report (`report.json`: 128 rows by bowl with numbers;
  `tools/trailmap/reports/rcr_grooming.py`); it leaves out Super Bowl. Its spellings are used (Crowfoot, Gold
  Rush, Silver Lining). Six ratings differ, as printed here: Glory (map double black, report black), and Knee Deep,
  Sluiceway, Show Off, Grizzly Paw Lower and Kicking Horse Lower (map black, report blue). Its 130 and 131, Granter's
  Glade and Samsquanch, are lower-mountain runs, not the map's 130 and 131.
- **Two ratings:** Wapiti, Wolverine, Grizzly Paw and Kicking Horse are numbered on two lines in two ratings: Upper and
  Lower (`KEY_IN`), the report's parts. Buffalo Jump (blue, green, blue) and Race Place (a blue top with no number) are
  one run each.
- **Decisions** (`panels/*/decisions.py`): the easiest way down is one line for four runs, cut where others meet it:
  It's A Ten, Downshift from the fork above the Pioneer chair, Little Ben from the bend at the Catamount's top, It's A
  Ten again from the mid-station, Mummery from Wiley Coyote's foot. The last two joints are a judgement: no source
  draws them. Milly Goat Traverse runs on under the T1 zones' tint to Super Bowl; the unnumbered line along
  Redemption Ridge's foot is the Feuz Ski-Out.
- **No name:** 130 to 145 are on the map and in no key, report or OpenStreetMap: they go by ridge and number ("CPR
  South 130", "Ozone 136", "Middle Ridge 139"; 145, by the Pioneer chair, "Run 145").
- **No line:** the glades 65 to 74 are printed as one group: ten markers in their gladed area, in the key's order, which
  says nothing of where each is. Gold Rush (48) is in the key and the report and nowhere on the map: left out.
- **On both panels:** Golden Delicious, Double Digits, Crazy Legs and the Feuz Ski-Out, one trail each.
- **Heights:** printed on the map (Terminator Peak, Blue Heaven, Ozone); Rudi's Bowl's and the Pioneer chair's top from
  the ground there (`lift_tops.py --dataset srtm30m`).
- **Rebuild:** `tools/trailmap/resorts/kicking-horse/regen.sh`.
- **Checked:** every overlay on crops (`overlay_audit.py`, 72 and 81 cells); every symbol on its own overlay
  (`symbol_audit.py`); every line on its ink (`ink_check.py`; Milly Goat Traverse's tinted stretch is grey); hover
  439 of 439; the app check; a rebuild from an empty work folder, byte for byte.

## Fernie

153 trails · British Columbia · three panels: the full map and its two insets, Cedar Bowl and Polar Peak · areas: the
map's six bowls and the report's Lower Mountain · `tools/trailmap/resorts/fernie/`.

- **Source:** the 2026-27 map on skifernie.com's resort-map page is one image at 200 dpi (3793 x 3198, plain curl);
  the resort has no PDF of it. The 2025-26 PDF (skimap.org 41906) is the same artwork by Peter Powers with its vectors.
  Both SHA-256s are checked. One scale and offset put the PDF on the image within a pixel all over, insets too (phase
  correlation on eighteen windows; `register_pages.py`: 0.4 px median).
- **Route:** the PDF has every stroke turned into a filled outline, about 1.1 pt wide, whole under its symbols:
  `pdf_outline_lines.py` with `--caps --rings`, only the runs' drawing steps (`SEQ`). Two blues: Shooting Star and Hot
  Chocolate are drawn in a slightly different one, and were missing until it was given. A piece ends where its inset's
  frame hides it (`to_window`).
- **Names:** no run is named on the map: the number stands in its symbol and the key names it by bowl. The 179 numbers
  were read on both editions side by side (`symbols.json`), so `GROUPED` names each line.
- **Insets:** a panel each, at twice the image's scale; the full map keeps its small copies, with overlays too. Polar
  Peak is rendered from the PDF (this season's is the same drawing, but its numbers are illegible in the image).
- **This season's changes:** Ballet (58) went from green to blue; Black Cloud's branch from the lifts is no longer
  drawn (found by `ink_check.py`; the piece is in `UNNAMED`); two symbols moved in the Cedar Bowl inset; Barely Legal
  is Bearly There. `line_ink_diff.py` finds no line that only the new map has.
- **Truth:** the resort's grooming report (`report.json`: 84 rows with numbers; `tools/trailmap/reports/rcr_grooming.py`):
  every row's number and name is the key's. Six ratings differ, as printed here: Ballet and Lower Diamond Back (map
  blue; report green, black), Lizard (green; blue), Polar Coaster and Polar Circus (double black; blue), and Lower
  Boomerang Ridge, the report's "Lower Boom" (blue; green). Its Mighty Moose has no number on the map: left out.
- **Two ratings:** Siberia Ridge, Diamond Back, Kodiak, Boomerang Ridge, Linda's Run, North Ridge and Cedar Centre have
  two ratings in the key: Upper and Lower (`KEY_IN`). Boomerang Ridge's blue line has no number of its own (`EXTRA`).
  The report also halves Heartland, Highline, Cruiser and Pillow Talk, printed in one rating: one run each here.
- **Decisions** (`panels/*/decisions.py`): where unnumbered ends join, OpenStreetMap's network decides
  (`osm_check.py topo`): Weasel from the lift to its number, then Lizard Traverse; Lower Bear from Holo Hike down; Holo
  Hike's green end; Falling Star past the Lost Boys Cafe; Grampa Bear on down to Currie Powder.
- **No name:** the traverse under Polar Peak from Grampa Bear, and the one from Currie Powder to Alpha Centauri, have no
  number, and no name in OpenStreetMap: no overlay. Nor have the pale Kids Tree Trails.
- **No line:** 21, 23 and 24 (glades), 4, 12, 13, 49, 57, 62, 76, 83, 97 and 107 have a number on their slope and no
  line: markers. The six runs of Currie Headwall's gated terrain (129 to 134) are only listed in a box on the Polar
  Peak inset: markers at their names there.
- **Heights:** printed on the map, by the lifts' tops and Polar Peak.
- **Rebuild:** `tools/trailmap/resorts/fernie/regen.sh`.
- **Checked:** every overlay on crops (`overlay_audit.py`, 153, 28 and 23 cells); every line on its ink
  (`ink_check.py`); hover 558 of 558; the app check; a rebuild from an empty work folder, byte for byte.

## Kimberley

83 trails (9 of them glades) · British Columbia · one map · areas: the key's four mountain faces ·
`tools/trailmap/resorts/kimberley/`.

- **Source:** the PDF skikimberley.com's resort-map page links, made in June 2023 (skimap.org has the same file, 30092). It is still
  current: the resort's "Summer mowed and brushed" map of December 2025 is the same artwork with the same runs and key.
- **Image:** the page embeds its painting at 100 dpi; the 2018 PDF (skimap.org 16307) embeds the same picture at 150, and it is
  swapped in before the page is rendered. The key's box cut the painting's corner in two: the painting goes on there instead
  (`KEY_BOX`), and the key is `_KEY` in `resort.py`.
- **Route:** as Fernie: every line a filled outline about 1 pt wide, whole under its symbols (`pdf_outline_lines.py --caps --rings`),
  only the runs' drawing steps (`SEQ`). Two short lines, Canada Way's top and North Star Trail's, are drawn on their own in later steps:
  found by listing every fill in a run's colour outside `SEQ`. The arrowheads on Pine Flats are left out by step.
- **Names:** no run is named on the map: a white number in its symbol, and the key. The digits are outlines, read by shape
  (`letters.json`); 69 reads as 66 (a 9 is a 6 upside down: `FIX`). The three double diamonds are two shapes with the number on the left one.
- **Two ratings:** Main (7) and Anton's (45) have two in the key: Upper and Lower (`KEY_IN`). Anton's blue half and Dean Right are one drawn
  line, cut where Anton's black half begins (`CUTS`; OpenStreetMap has the three meet there).
- **Decisions:** eleven runs have a stretch with no number of its own, broken off at Ridgeway or another run: OpenStreetMap's network has each go
  on (`osm_check.py topo`). A bit of Stemwinder lies under the kids' trails' yellow arrow.
- **No line:** Main, under the North Star Express, has a number in each colour and no line: two markers; so have the glades.
- **Printed on the map, in no list:** Easy Way Down, a wide green band by the base (its middle traced), and Home Run Ski Way, a name along
  the slope to the village (marker). Left out: the white Kid's Trails, the Owl learning area, and the way from the foot of Rush to
  the Tamarack chair, which has no number, and no name on OpenStreetMap.
- **Truth:** the resort's grooming report, a PDF (`reports/rcr_grooming_pdf.py`): every rating agrees (Anton's and Main are there once, in both
  colours). It calls 34 Midget, as OpenStreetMap does, where the map's key has Copping's Corner, and 65 Waldie's Way. It halves
  Dreadnaught, Rosa, Mambo, Stemwinder, Twilight and Caper, printed in one rating: one run each here.
- **OpenStreetMap** has 64 of the ratings, and agrees with all but Buckhorn's: its last stretch is black there, one blue line here.
- **Heights:** the three chairs' tops, from the ground (`lift_tops.py`).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); every line on its ink but Stemwinder's bit under the arrow
  (`ink_check.py`); hover 225 of 225; the app check; a rebuild from an empty work folder, byte for byte.

## Cypress Mountain

67 trails (11 glades, 4 terrain parks): 28 on Black Mountain, 39 on Mount Strachan · British Columbia · a panel per mountain · areas: the six chairs of the
resort's own trail list · `tools/trailmap/resorts/cypress/`.

- **Source:** the 2026-27 map on the resort's page (`https://www.cypressmountain.com/trail-maps-and-stats`; robots.txt allows everything, plain curl) is a JPEG of both
  mountains, 3000 px wide. skimap.org has more: Black Mountain as this season's PDF (map 45472), and last season's JPEG 5000 px wide (map 30089). Each mountain is shown from the
  best copy of it. SHA-256 checked.
- **Black Mountain:** every run is one 3.66 pt stroke in its rating's colour, drawn whole under its name and symbols (`lines.py`).
- **Mount Strachan:** the two JPEGs are one drawing. `editions_diff.py` finds two changes there, Midway Park (new) and the shape of Collins Park: `painting.py` lays
  both from this season's copy on last season's. The lines are found by their three inks (Cannon's `ink_lines.py`), with `TRUE` raised to 30 in `lines.py`: a JPEG's greens on a
  pale green band lie just past the tool's own limit, and two long runs went missing without it.
- **Joining:** each name read on numbered tiles (`names.py`, `join_names.py`). A straight join between two drawn ends strays from a curved name: Humpty Dumpty's, Horizon
  Bypass's and Slash's (lost where trees touch it) have points of their own.
- **One line, two names:** Fork and Lower Fork are cut where Cascade leaves them; Upper Bowen and Bowen Face at the traverse, where OpenStreetMap has one become the other.
- **Parks:** an orange pill and an orange area with no line: the line down its middle. Cat Track Park's area is the upper half of Cat Track, whose line that is: a marker.
- **Drawn, not named:** the short green line from Panorama's foot to the Lions Express, on no edition since 2017 nor in OpenStreetMap: no overlay.
- **Names and ratings:** as printed (Ride Out, Rip Cord, Webb Site, L.T.D), with the hyphens of the resort's list where the line runs between the words (Blow-By, The
  B-Hip). Ski Out has no symbol: green, as its line.
- **Truth:** the resort's trail list, a Boyne reportpal (`reports/README.md`; `report.json`): 64 rows. 62 of the map's 67 are in it, every one with the same rating. On the
  map only: Ski Out, Access to Raven Ridge, Area 51 Glades, Sunshine Face Glades and Midway Park; in the list only: Bowen West. OpenStreetMap has every name but the parks' and
  Detention Glades; Fork, Lower Fork, PGS and Cascade it has under Olympians' names.
- **Heights:** the map's own for the Lions Express, the Sky Quad, the Eagle and the Raven Ridge; the ground at the top of the Midway and the Easy Rider (`lift_tops.py`).
- **Checked:** every overlay on zoomed views of both maps, the corrected ones again; hover 80/80 and 97/97; the app check; a rebuild from an empty work folder, byte for
  byte.

## Apex Mountain

80 trails (4 of them glades, 4 terrain parks) · British Columbia · one map, the Wildside its inset · areas: the lifts and the Wildside ·
`tools/trailmap/resorts/apex/`.

- **Source:** www.apexresort.com answers automated visitors with 403, so both PDFs are skimap.org's copies. The newest is December 2023's (27990), printed
  flat: painting in tiles, lines and names as filled shapes. December 2022's (24376) is the same drawing with live 1 pt strokes. Laid on each other
  and compared pixel by pixel, they differ only in three numbers on the photograph of the village.
- **Image:** the 2023 page in the 2022 page's frame, at the painting's own 3,302 px (a point inside its soft edge).
- **Registering two PDFs:** render both from a whole pixel (`prepare.py`'s matrix with the shift in it). `get_pixmap` starts at the pixel its clip box
  begins in, which first left every line 1.5 px off its ink. Measure the lines against the ink after a registration: now a median of 0.2 px.
- **Lines and names:** Ski Santa Fe's way. The strokes stop at every name, so `names.py` picks them by a point each and `join_names.py` runs them on
  along the letters. Curved names have a third shade of blue, Maverick's and Sweet Louise's lines a second one (`lines.INK`).
  Golden Eagle and The Great Wall are one stroke, up the one and down the other (`TURN`). Two lines run on past the inset's edge: cut there.
- **Names on a line of another run:** below Rookie's Trail the stroke is Grandfather's Trail; 97 turns into 97C where Juniper comes in; Gambit,
  Motherlode and Old Mill go on, unnamed, below the traverse each crosses (OpenStreetMap).
- **Both paintings:** The Cut and Grandmother's Trail are on the main map and the inset: one trail each, with lines on both.
- **No line:** Hidden Gold (its name has an arrow to the purple patch) and Any Which Way Glades: markers at their diamonds.
- **Terrain parks:** an orange bar on a black line. Claim Jumper and Prospector have a diamond too; Okanagan Park and Little Nuggets no rating: blue.
- **Unnamed:** the blue link from Maverick to Whipsaw. The dashed green trails are for snowshoes.
- **Truth:** the map says 80 runs, and it names 80. No trail report could be read. OpenStreetMap has 59 of them under one name and agrees with 57
  ratings: 97 is black there, blue here, and Grandmother's Trail starts black there; Wishbone is an easy upper and a blue lower run there.
- **Heights:** Beaconsfield Mountain's is printed; the other lifts' tops from the ground (`lift_tops.py --dataset srtm30m`).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); hover 236 of 236; the app check; a rebuild from an empty work folder, byte for byte.

## Bogus Basin

92 trails (8 of them tree skiing) · Idaho · one map · areas: the lifts of the trail report ·
`tools/trailmap/resorts/bogus-basin/`.

- **Source:** this season's PDF (November 24, 2026), linked from the resort's maps page and fetched with plain curl: one 5040 x 3456 pt page, every
  line and letter a vector over a 9,000 px painting. The night map and the 2025 map are not needed.
- **Units:** `lines.py` works in quarters of a point, so that the tools' tolerances fit a page this large.
- **Lines:** strokes of 4.5 to 4.9 pt, drawn whole **under** their names: nothing to join, only to read (`line_tiles.py`, then `names.py`). Six strokes
  carry two or three runs one after the other: cut in `lines.CUTS` where another run comes in, as OpenStreetMap has them.
- **Cat tracks:** a band of white tiles, an arrowhead on each. `lines.tracks` chains the tiles through the middles of the edges they share; the
  arrowheads give the colour. A corner tile has up to 40 sides: with a limit of 24 the bands came out in pieces.
- **Ratings:** the printed symbols. The legend calls the blue arrows the easiest traverse and the green ones the more difficult: swapped, as each
  cat track has its own square or diamond, and no arrow is green.
- **One name in several places:** Wildcat is a black line and the black cat track down to it; Lightning goes both ways round a stand of trees; Cabin
  Traverse is printed on both sides of Shafer Butte, one band. Sleepy Hollow is printed on the way over from Smuggler too: the trail report's
  and OpenStreetMap's Sleepy Connector. The map's name stays.
- **No line:** the eight names with a green tree sign and Pine Creek Bowl: markers at their diamonds (The Triangle is printed twice: the upper one).
- **Left out:** the Uphill Skin Track (a way up), a blue link from the parking lot to Smuggler with no name, the orange freestyle ovals with none either.
- **Truth:** the trail report counts 93 trails: the map's 92 and Sleepy Connector. It rates three otherwise: B-3 black, Lightning one diamond, Lulu blue
  (OpenStreetMap too). OpenStreetMap has 86 of the 92 by name and agrees with the map on 85.
- **Heights:** Deer Point's, Shafer Butte's and Pioneer Lodge's are printed; Superior Express's and Coach's tops from the ground (`lift_tops.py`).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); hover 258 of 258; the app check; a rebuild from an empty work folder, byte for byte.

## Silver Mountain

73 trails (2 glades) · Idaho · one map · areas: its five chairs and Prospector Adventure, the beginners' area ·
`tools/trailmap/resorts/silver-mountain/`.

- **Source:** the picture on the resort's trail map page (`https://silvermt.com/trail-map/`), 1920x1198 px, 2026: the largest there is (skimap.org has the same file). skimap.org's
  2017 edition is the same painting with other lettering: read beside it where a name or a sign hides a line.
- **Lines (`lines.py`):** Cannon's method (`ink_lines.py`) on lines only 2 to 3 px wide, which never print their ink's full colour: a plain distance to the ink found no blue line at all.
  They are told by what sets the ink apart instead (`far`: blue by how much more green than red, green by more green than blue as well, black by dark and colourless), on a copy twice the size.
  Trees come out as short upright black strokes and are dropped.
- **Names:** the letters touch at this size, so they can't be followed letter by letter: each name is taken whole, black on its white halo, and cut across its length for the points down its
  middle (`name_middles`), which the joiner follows as it does letters.
- **Joined (`names.py`, `join_names.py`):** 41 short lines beside a name or a symbol are read by hand on gridded close-ups (`SHORT_LINES`). Sunrise passes under the first SOB Glades: carried
  straight on there, or the joiner follows that name's letters.
- **Whose line:** Steep & Deep and Quicksilver turn from black to blue on the way down, where their Lower ones begin; Klondike Express goes on past Alpenway to the chairs; Dawdler goes on past
  Chair 5 to Chair 3, Home James comes down to it from Midway, by the arrows; Gold's left fork is Gold's down to Tamarack. From OpenStreetMap, the 2017 map and the ground's heights.
- **Two of a name:** "Noah's" is printed once, between a green line with a circle and a blue one with a square: two trails, Upper Noah's and Lower Noah's, as in the resort's list. The list has
  six other runs in two parts that the map draws and names as one (Sunrise, North Star, Northern Lights, T2D2, Centennial, Tamarack): one trail each.
- **No symbol:** Silver Basin Traverse has none of its own; its line ends at Silver Basin's two diamonds, and OpenStreetMap has it as expert too.
- **No line:** The North Face Glades and Shortcut are markers at their symbols; SOB Glades, printed twice, is the stretch along each name. The orange terrain-park pills have no names on the map.
- **Truth:** the resort's trail status page (`trail_report.py`, `report.json`) has every run but Access Road and Silver Basin Traverse, and Jim Dandy, Wardner Peak and three parks the map doesn't
  name. It rates nine otherwise (Bootlegger, Hammy's Delight, Happy Jack, Moonshine, Saddleback, Shaft, Shortcut, Terrible Edith, Why Not): the map's symbols stay. OpenStreetMap has 71 of the
  73 by name, 64 rated as the map has them.
- **Heights:** Kellogg Peak's from the map, the chairs' tops from the ground (`lift_tops.py`).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`), the corrected ones again on close-ups; ink under the lines (`ink_check.py`: bare only under names); hover 215 of 215; the app
  check; a rebuild from an empty work folder, byte for byte.

## Discovery Ski Area

62 trails (19 on the front, 34 on the back, 11 on Silver Chief; Winning Ridge and The Wright Stuff on two) · Montana ·
three panels: Front Side, Back Side, Silver Chief · areas: the resort's lifts, as its trail report lists the runs ·
`tools/trailmap/resorts/discovery/`.

- **Source:** the two maps on the resort's trail map page (`https://www.skidiscovery.com/`), of 2017 and still its own, SHA-256 checked: the front a JPEG of 1936x1042 px, the back a PDF
  that is one flat painting. `prepare.py` renders the PDF at 300 dpi and cuts it in two: the back, and its Silver Chief inset, drawn at a scale of its own. The site's robots.txt asks for 30
  seconds between requests: `regen.sh` waits.
- **Lines:** Mount Bohemia's method: white slopes between trees, no line drawn, each name printed over the snow. `names.py` has points down the middle of each slope, read on gridded crops;
  `check_lines.py` lists the stretches off the snow. What it still lists lies under a name (Mills Road, Britton) or in the shaded gap of Mungas.
- **Whose a stretch is:** `names.py` lists each decision, most of them from OpenStreetMap's runs laid over the panels by the lifts: where Southern Cross, Mills Road, Red Lion and Platinum
  begin; Medicine Ridge along the ridge, then down the road to Limelight's foot; what leaves Exhibition one after another. Mungas looked like a name with no slope until the
  contrast was raised: a narrow shaded gap in the trees along it.
- **No line:** Tea Cups is a marker: a name and a square in the trees, where the map paints no slope. The two orange terrain-park pills have no names on the map.
- **Ratings:** the symbols. The back map's two diamonds, "Experts Only", are the app's double black: 18 runs, all under Limelight, which the trail report has as plain black.
- **Names:** as printed: "Tap r Lite" (the report: Tap'er Lite), "Guns & Roses", "Old # 7".
- **Truth:** the trail report (`trail_report.py`, `report.json`) has each run's lift and sign, and every run but Britton, Mungas and Stage Right. It rates The Wright Stuff blue, where the map
  has a black diamond: the map's symbol stays. Only there: Anaconda, Corridor, Easy Street, Jubilee, Lower Sapphire and the terrain park. OpenStreetMap (`osm_check.py`) lacks Granite and
  Stage Right, and agrees with every rating it has.
- **Heights:** the lifts' tops as the maps print them; Easy's, which they don't, from the ground (`lift_tops.py`).
- **Checked:** every overlay on tiles of the three panels, the corrected ones again on close-ups; hover 190/190; the app check; a rebuild from an empty work folder, byte for byte.

## Bear Valley

106 trails (89 on the mountain, 22 on the side that drops to the village; Bono's Alley, Corral Ridge, Home Run, Lunch Run and Tuck's Traverse on both) · California · two panels: Mountain, Village
Side · areas: the map's own bowls and sides, on the front the lifts · `tools/trailmap/resorts/bear-valley/`.

- **Source:** the 2025-26 PDF linked on the resort's trail map page (`https://www.bearvalley.com/trail-map`), SHA-256 checked: one flat JPEG of 3600x1440 px with both paintings, which
  `prepare.py` cuts out (`CUT`). At the end of 2026 the page still linked it.
- **Lines:** Red Mountain's method: every line read top to foot on gridded crops (`names.py`) and routed between the points along its ink. The blue has two inks on the mountain (darker on the yellow
  groomed ground), and the village painting has its own, so `INK` is per panel, with a list per color. A leading or middle `[(x, y)]` carries a line under what hides it: the bowls' big names, the
  "not patrolled" sign over Mayan Ruins, the lodge's name.
- **Whose a stretch is:** the line goes on from a run's name to the next run's symbol, and is the first one's as far as that; where lines meet, OpenStreetMap's runs say which one goes on (Freefall, Flying
  Serpent, Bruc's Run, Single Tree Slot, School House Ridge). `names.py` lists each.
- **Orvis Saddle** is printed beside the long black line round Snow Valley's rim, with no symbol; the resort's list and OpenStreetMap agree that it is that line.
- **Two Lift Lines:** the map prints the name at Koala and at Mokelumne; the resort's list has them as Lift Line Koala and Lift Line Mokelumne, and so does the app.
- **Rodeo** has a line and no name on this edition: the resort's list, OpenStreetMap and an older edition have it. Two short lines into Ego Alley have no name anywhere: they're left out.
- **No line:** Inner Space (a name in the trees) and the three terrain parks (an orange pill in an oval) are markers; Mikey's Meadow is the stretch along its name.
- **Names:** as printed. The list spells four of them otherwise (`ELSEWHERE`): Porrige Bowl, Red Barron, Goat's Trail, Sea of Hunt.
- **Ratings:** the symbols; two diamonds (Cece's, Hari Kari, Uptight, West Ridge) are the app's double black.
- **Truth:** the status page's list (`trail_report.py`, `report.json`) has no rating that differs. Only there: Upper and Lower Mokelumne (this edition has one Mokelumne, black, and Mokelumne West). Only on the
  map: Australia St, Bronco, Cliff Run, Hank's, Forest Park, Kodiak Park. OpenStreetMap (`check_lines.py`) agrees with every rating it has.
- **Heights:** Bear Top and Koala Top as the map prints them; Super Cub's and Grizzly's tops from the ground (`lift_tops.py`).
- **Checked:** every overlay on tiles of both panels, the corrected ones again; hover 261/261 and 64/64; the app check; a rebuild from an empty work folder, byte for byte.

## Mount Sunapee

66 trails (nine of them glades) · New Hampshire · one map · areas: the parts of the mountain on the resort's trail status page · `tools/trailmap/resorts/mount-sunapee/`.

- **Source:** the 2025-26 picture on the resort's trail map page (Vail Resorts' image server, `20251226_MS_winter-trail_map_001`, 3075 px wide, plain curl), SHA-256 checked, cut to the
  painting. It is James Niehues's, with white slopes and no line for a run.
- **No bare painting:** the 2023-24, 2021, 2019-20 and older editions on skimap.org have the names in the painting's picture too, so there is nothing to trace a slope on by machine.
- **Read on an older edition:** the 2019-20 PDF (3750 px) has the same painting, its names with no white halo and none of the yellow slow-zone hatching: the slopes show between the letters.
  `reading_crops.py` lays it on this season's map (half of the matches within 0.33 px) and cuts the gridded crops `names.py` was read on. What each edition names is taken from this season's.
- **Lines:** Mount Bohemia's method: points down the middle of each slope, joined straight and smoothed (`slope_trace.py`, `straight=True`).
- **Whose a stretch is:** `names.py` lists each decision, from OpenStreetMap's runs laid over the map by the lifts (`osm_overlay.py`; all five chairs within 1 px) and `osm_check.py topo`: Toboggan
  Chute and Beck Brook one traverse, parted where Upper Blast-Off comes down to it; which runs end at that traverse and which begin; Upper Hansen-Chase the strip under its name.
- **Left out:** the short links the map doesn't name (listed in `names.py`), among them the strip beside the Sunapee Express.
- **Names:** as this season's map has them: Flying Goose (Lower Flying Goose before, and on the status page still), Eggbeater, Double Dare Ya ("Dare Ya x2" before), Smooth Sailin'.
- **Glades:** the seven named so or painted so, and Dare Ya and Double Dare Ya: trees dotted down the strip. The key has no sign for them; OpenStreetMap has all nine as gladed.
- **Parks:** Jet Stream and Pipeline have the key's orange pill, freestyle terrain. They keep their blue squares.
- **Ratings:** the symbols; two diamonds, "Extremely Difficult", are the app's double black: seven runs, which the status page has as plain black.
- **Truth:** the status page's feed (`report.json`) has every run, and South Park, which isn't on the map; it rates North Peak Pass blue, where the map has a green circle: the map's symbol stays.
  The key counts 66 trails, as the app does. OpenStreetMap agrees with every rating.
- **Heights:** the summit's as the map prints it, the others the ground at the tops of their chairs (`lift_tops.py`).
- **Checked:** every overlay on close-ups of both editions, `check_lines.py`; hover 198/198; the app check; a rebuild from an empty work folder, byte for byte.

## Waterville Valley

65 trails (one of them a glade) · New Hampshire · one map · areas: the map's two mountains, with the summit T-bar's slopes (High Country) and the learning slopes at the base apart ·
`tools/trailmap/resorts/waterville-valley/`.

- **Source:** the "Download trail map" link on the resort's snow report page (`https://www.waterville.com/snow-report-maps`; plain curl), a JPEG of 2250 x 1726 px, the 2025-26 edition. It is James
  Niehues's painting, flat, with no line for a run but the two bands of the easiest ways down.
- **The picture (`painting.py`), from three editions:** skimap.org 29918 (2024) is the same drawing at twice the size; this season's changes are laid on it (the night skiing's yellow ground with the
  Exhibition T-bar and its park, the Tecumseh Express's line), found by comparing the two. The boxes beside and over the painting (the name, the statistics, the parking) are filled from
  skimap.org 12818 (2016), which has none there. All three files are SHA-256 checked. Where the newest picture differs in one corner only, look at the whole of whatever it moved: the
  lift's line was redrawn along all its length, and a smaller patch left its name doubled.
- **Read on the 2016 edition:** the same painting under smaller names and without the bands (Mount Sunapee's way; half of 3,160 matches within 0.5 px): `reading_crops.py 2016`.
- **Lines:** Mount Bohemia's method: points down the middle of each slope, joined straight and smoothed (`slope_trace.py`, `straight=True`).
- **Whose a stretch is:** the resort's interactive map (`features.waterville.com/propmaps/`; `web_map.py`, `web.json`) has a line with its name for 65 runs, on the 2018 edition. They are too rough to
  be overlays (they stop short at both ends, and Valley Run's crosses a lift) but say which slope a run is: `reading_crops.py --web`. With OpenStreetMap (`osm_overlay.py`, the lifts within 5 px)
  they settle the rest; `names.py` lists each decision.
- **High Country:** the new T-bar stands in the trees at the right, and the names beside it have moved one slope over: Scramble's old slope is under the lift now. The map's places, not the interactive one's.
- **Names:** two misprints are put right by the snow report: GOVERNER'S RUN (twice) and PYSCHED. Pfosi's Pfolly is the resort's own.
- **Markers:** Sugar Shack Glades, a name in the woods; Progression Park, the learning terrain on Leroy's Loop, green as that run is.
- **Parks:** the orange pill stands by FunRun, Exhibition and Stillness. The two "POP-UP" pills (by Main Street and Lower Stillness) name nothing.
- **Left out:** Pipeline Trail, the Nordic trail to the town; the woods marked only with a tree sign.
- **Truth:** the snow report (`trail_report.py`, `report.json`) has 62 runs: all are on the map, every rating the same. Only there: three parks (Boardercross Course, Exhibition Terrain Park, Palmer's Way
  Park). OpenStreetMap rates three otherwise (Rock Island, Sugar Shack Glades, Wayne Wong Way).
- **Heights:** the resort's own for the summit, the others the ground at the tops of their lifts (`lift_tops.py`).
- **Checked:** every overlay on close-ups, `check_lines.py`; hover 191/191; the app check; a rebuild from an empty work folder, byte for byte.

## Dodge Ridge

69 trails (two of them glades) · California · one map · areas: the seven chairs · `tools/trailmap/resorts/dodge-ridge/`.

- **Source:** this season's map is the picture under the interactive trail map on `https://dodgeridge.com/trail-maps/` (an embed of `app.calipassresorts.com`; plain curl), 2560x1244 px. It is James
  Niehues's painting, flat, with the names, symbols and lifts printed over it and no line for a run. The page has no PDF, and skimap.org's three latest copies are JPEGs too.
- **Sharper copy:** skimap.org's map 25430 (2023) is the same drawing at 7500 px. `painting.py` takes it and lays this season's changes on it, found by comparing the two: 15 spots, such as the
  heights, the parks' pills, Diamond Back's diamond (a blue square in 2023). The changed spots are as soft as the small picture. The key at the right is cut off. Both files are SHA-256 checked.
- **Lines:** Mount Bohemia's method: points down the middle of each slope, read on gridded crops, joined straight and smoothed (`slope_trace.py`, `straight=True`).
- **The interactive map's lines** are rough, four points for most and up to 95 px from the slope's middle: no use as overlays, but they say which slope a run is. `reading_crops.py` lays them over the crops
  (`resort`), or the reading itself (`names`).
- **Whose a stretch is:** `names.py` lists each decision, from those lines and OpenStreetMap's runs (`osm_overlay.py`, `osm_check.py topo`): where Stampmill and Rocky's Road part and meet,
  which runs begin at the clearing below Double Shot and Skyline, which end at Coyote Trail.
- **Names:** as the map has them. The resort's trail list spells four otherwise (`ELSEWHERE`: Boneyard, Head Wall, West Side, Lil Nugget).
- **Glades:** Sonora Glades and Fast Eddies, names in white on painted trees; the key has no sign for them. A line down the trees of each.
- **Parks:** the key's orange pills, freestyle terrain, lettered by size, stand by Rocky's Road, Stagecoach, Center Bowl, Lower Gold Nugget, Clementine and the learning area. The runs keep
  their symbols' ratings.
- **Ratings:** the symbols; two diamonds, "Expert", are the app's double black. A black diamond new this season on Quicksilver's lower part has no name by it and is left alone.
- **Truth:** the resort's trail list beside the interactive map (`report.json`, 67 runs) has every run but Fast Eddies and Morningside, and rates one otherwise: Powder Keg, two diamonds there, one on the map. The map's stays.
- **Heights:** the map's own 8,200 and 7,400 ft for Boulder Creek, Prospector and Motherlode, the others the ground at the tops of their chairs (`lift_tops.py`).
- **Checked:** every overlay on close-ups, `check_lines.py`; hover 207/207; the app check; a rebuild from an empty work folder, byte for byte.

## The Summit at Snoqualmie

102 trails (18 at Summit West, 35 at Summit Central, 27 at Summit East with its Hidden Valley, 22 at Alpental) · Washington · six panels: Summit West, Summit Central, Summit East, Hidden Valley,
Alpental Frontside, Edelweiss Bowl · areas: the four ski areas · `tools/trailmap/resorts/snoqualmie/`.

- **Source:** the four JPEGs of 2700x1357 px on the resort's trail maps page (`https://www.summitatsnoqualmie.com/trail-maps`; `cdn.sanity.io`, plain curl), SHA-256 checked, the 2026-27 edition.
  `CUT` in `resort.py` has the six paintings on them: Hidden Valley is an inset of East's map, the Edelweiss Bowl one of Alpental's.
- **Two kinds of run:** a third of the runs has a drawn line; the others are a name and a symbol on the painted slope. The drawn ones are routed along their ink between points read on gridded
  crops (Bear Valley's method, `INK` per panel); the others have points read down the middle of the slope, joined and smoothed (Mount Bohemia's): `down(...)` in `names.py`.
- **Bare paintings:** three older PDFs of the resort's on skimap.org hold the paintings of West, Central and Alpental as images without lines, symbols or names, their overprint being vectors.
  They are the same paintings, and lie on this season's within a px (`BARE` in `reading_crops.py`): the slopes under the names can be read, and `check_lines.py` looks for points on dark ground (GROUND).
  Worth trying wherever an artist's painting is kept from edition to edition. East and Hidden Valley were painted new for 2026 (signed so): read between the names.
- **Whose a stretch is:** `names.py` lists each decision, from OpenStreetMap's runs laid over the panels by the lifts (`osm_overlay.py`; every lift within 2 px) and from older editions.
- **Crossovers:** the maps head them Upper Crossovers and Lower Crossover, with "To West" and "To Central" by the roads: the app has them as Upper Crossover to West and so on. The dashed blue line
  from the ridge across Wildside has no name on the maps; it is the resort's list's Central to West Upper.
- **Repeated runs:** Central and West print each other's nearest runs at their edges, on the same painting: one reading, carried over by the affine between the two (`_carried` in `names.py`).
  Rip Cord is the stretch along its name on West, where the edge cuts its slope off.
- **Unnamed symbols:** Lower Wildside is the blue square below the crossover (an older edition prints Wildside there again; the list has it). Left out: a blue square between two of Central's lifts, a
  green circle by its carpet, and on East two blue squares.
- **Blowdown** is black, and its foot a short blue line with a square and no name: OpenStreetMap has it as Blowdown's.
- **Not runs:** the names in orange, "Non-designated run - Name for reference only" by the key (Shot Six, Felsen, Central Forest...), and the Back Bowls.
- **Names:** as printed; the list spells some otherwise (`ELSEWHERE`: Adrenaline, Freefall, Hog Wild, Upper and Lower International...). Sunnyside is spelt as in the list: the map has an N too many.
- **Parks:** Central Park and Greenhorn Acres, orange areas on the map: a line down the middle of each.
- **Ratings:** the symbols; two diamonds are the app's double black.
- **Truth:** the conditions page's feed (`report.json`, `feed_trails.py`): 100 runs and the two parks. Three ratings differ, and the map's symbols stay: Lower Internationale (blue there), Snake Dance (one diamond there),
  the Lower Crossover (black there). Only there: Lower Outback (Outback is printed twice, one run in the app), Lower Thunderbird, Short Cut. Only on the maps: Norm's, Reggie's, Upper Crossover to West.
- **Heights:** as the maps print them; the ground at the top of each area's highest lift agrees within about 45 ft (`lift_tops.py`).
- **Checked:** every overlay on all six panels, on the maps and on the bare paintings, the corrected ones again; `check_lines.py`; hover 360/360; the app check; a rebuild from an empty work folder, byte for byte.

## Holiday Valley

75 trails (four glades, three parks, two walking trails) · New York · one map · areas: the eleven lifts · `tools/trailmap/resorts/holiday-valley/`.

- **Source:** the PDF on `https://www.holidayvalley.com/resort-maps/` (plain curl; made in May 2025, on the site for 2026-27) is one JPEG of 2000x1000 px. skimap.org's map 24578 is the same picture at
  4000 px: the app shows that one. `names.py` is in px of the small one (`SCALE`). Both files are SHA-256 checked.
- **Two kinds of run, as at Snoqualmie:** about a third has a drawn line (solid or dashed green, blue, and The Wall's black one), routed along its ink between points read on gridded crops; the others are a
  name and a symbol on the slope, points down its middle (`down(...)`).
- **Green trees are the green line's ink:** at the top of Tannenbaum the route ran off over the dark spruces. That stretch has every dash read and joined straight.
- **Whose a stretch is:** `names.py` lists each decision, from OpenStreetMap's runs laid over the map by the lifts (22 ends within 3 px): EZ Way from Cindy's top through Sunrise's square,
  Maple Leaf along Snowledge's line, Independence and Swiss Twist crossing below their names.
- **Northwind** is printed twice: a green run from the two lifts' tops and a blue one from where Shamrock takes the dashes on. Two runs of one name, as the report has it (Northwind Top).
- **Walking trails:** Cross Country and Happy Wanderer, along the skyline, have a green circle and are among the report's easy trails: runs in the app too.
- **Names:** as printed; the report spells five otherwise (`SPELT`: Easy Way, Bob Sled, Woodstock Lower...).
- **Parks:** the orange pills with a name: Fiddler's Elbow, Moonshadow, Rail Fun Park. Two pills without one are left out, and so is The Fort, a name in the woods.
- **Ratings:** the symbols; two diamonds are the app's double black (The Wall).
- **Truth:** the snow report (`report.json`, 78 rows). Two ratings differ, and the map's symbols stay: Catwalk and Fiddler's Elbow, easy there, blue here. Only there: Wall Top, Wall Bottom, Falcon Lower, the cross country
  golf course. Seven of the map's runs are not in it (East, Moonbeam, Reindeer, Stewardess Cut, Upper Woodstock...).
- **Heights:** the ground at the top of each lift (`lift_tops.py`); the map prints none.
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`), the corrected ones again; `check_lines.py` (its one KINK is Tannenbaum's own turn under the lift's name); hover 225/225; the app
  check; a rebuild from an empty work folder, byte for byte.

## Pico

60 trails (eight glades, two parks) · Vermont · one map · areas: the six parts of the mountain on its status page · `tools/trailmap/resorts/pico/`.

- **Source:** `PicoWinterTrailMap2627.pdf` from `https://picomountain.com/winter-trail-map` (plain curl): one flat picture of 3650x3778 px, with a small one laid over it (the oval on Panhandler), so the page is
  rendered at the picture's size. No text, no vectors; the copies on skimap.org (area 1091, back to 2018-19) are flat too. SHA-256 checked.
- **Lines:** Holiday Valley's way: points read on gridded crops, each routed along the line's ink, straight on under the name, the snowflake and the symbol. The print is large and clean: nothing strayed.
- **The interactive map** (`map.picomountain.com/map/propmap/interactive-trail-map/`, propMAP) has an SVG path with a name and a rating for every run, but hand-drawn, up to 25 px beside the printed line: it
  tells whose a line is, not where it lies. Lay such a map over the print before choosing to keep its lines (Solitude's) or to route on the image.
- **Whose a line is:** `names.py` lists each decision. Charlie's Highway has two lines, the one its name is on and the lower one, where the 2018-19 guide printed the name; the blue line below Gold Rush has no name
  on the map, and is the status page's Gold Rush - Lower (Lower Gold Rush here, as the map words its other lower runs).
- **A Slope** is printed twice, a double diamond and the blue run below it: two runs of one name (Northwind's way at Holiday Valley). Home Run is printed twice in one colour, one way each from B Slope: one run.
- **Glades:** the eight with a red tree, a name and a diamond or square on woods with small white trees: points down the middle of those trees (`down(...)`). Birch Glades and the three Summit Glades are
  lines without a tree, and the status page doesn't mark them either: plain runs (`NOT_GLADES`).
- **Parks:** the orange ovals on Prospector and Panhandler (freestyle terrain in the 2018-19 guide's key).
- **Left out:** seven short links without a name (`names.py`).
- **Truth:** the status page (`report.json`, 61 rows: Home Run counts twice there). Every rating and every glade agrees. It writes the uppers and lowers the other way round (`SPELT`).
- **Heights:** the summit as printed (3,967 ft), the others the ground at the top of each lift (`lift_tops.py`).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`), the corrected ones again; `check_lines.py` (its KINKs are Bushwacker's hairpin and Sunset 71's corner); hover 180/180; the app
  check; a rebuild from an empty work folder, byte for byte.

## Mad River Glen

65 trails (3 glades) · Vermont · one map · areas: the parts of the mountain the resort's conditions page lists its trails under · `tools/trailmap/resorts/mad-river-glen/`.

- **Source:** the 2026-27 map, James Niehues's painting as one flat JPEG. The trail map page (`https://www.madriverglen.com/trail-maps/`; robots.txt turns away a list of
  named robots, plain curl works) links it at 2,560 px, a name ending in `-scaled.jpg`: WordPress's smaller copy. **The same address without `-scaled` is the picture as
  it was uploaded, 14,758 px wide** (85 MB). Try that on any WordPress site. skimap.org 51007 is the small copy; 23079, 21578 and 13961 are older editions.
- **Lines (`lines.py`):** Mt. Hood Skibowl's method: three flat inks, lines 14 px wide broken at every name, found on a copy a third the size; before that, at full size,
  the dashed "easiest way down" lines, bar by bar. Only the mountain is read, without the title and the notices. Some lines fade into the snow towards an end: each ink has
  its faded shades, and the palest, which the painting's shadows have too, counts only where it runs on from a surer line (`PALEST`). Most marks found are painted
  trees and letters: no run has them, which does no harm.
- **Reading (`names.py`):** numbered tiles with the long lines only; a point on each part, joined through the letters (`join_names.py`). Partridge, Lower Panther, Easy Way,
  One Way and Robin/Wren are printed along a bend: points of their own. Rockefellers, the top of Half Moon and Callie's Corner have no line: the stretch along the name.
- **Ratings:** the map prints no symbols. Its key gives the colours: green for novices, blue for intermediates, black for experts.
- **One name, two colours:** Snail, Periwinkle, Robin and Wren are each printed in green and in blue on two lines: two runs of a name (`DISPLAY`), as OpenStreetMap has them. The
  conditions page lists each once, blue. "Robin/Wren", the top those two share, is a run of that name.
- **Whose line:** by OpenStreetMap (`osm_check.py topo`): Ferret begins at Broadway, above Moody's; Quacky II goes on below Quacky III; Chipmunk passes under the Sunnyside Chair; Beaver
  forks above Bunny. The black stub from Broadway to Moody's name is Moody's, the blue one up to Catamount's name Catamount's. "Upper" above "Waterfall" is Upper Waterfall.
- **Left out:** the short blue line from Lower Gazelle across to Porcupine: no edition, list or OpenStreetMap names it.
- **Truth:** the conditions page (`trail_report.py`, `report.json`) has 60 trails, all on the map, with the same rating; the other five here are the four second halves and Robin/Wren.
  OpenStreetMap has 55 of the 61 names, every rating the same.
- **Heights:** the map's own for the four chairs; the ground at the mid station, at the top of Moody's and at Callie's Corner for the rest.
- **Checked:** every overlay on zoomed views of the whole map; hover 195/195; the app check; a rebuild from an empty work folder, byte for byte.

## Magic Mountain

52 trails (11 glades) · Vermont, at Londonderry (not the theme park in California) · one map · areas: the lifts the runs are reached from ·
`tools/trailmap/resorts/magic-mountain/`.

- **Source:** "Full Resolution Map" on the resort's trail map page (`https://www.magicmtn.com/trail-map`; plain curl), a PDF made in December 2025: one flat picture, 3,000 px wide,
  shown as it is. SHA-256 checked. skimap.org 44134 is the same file. 20813, the 2021 edition, is 11,628 px wide but another layout of the names and lines: for reading, not for showing.
- **Lines and tags (`lines.py`):** every run is a thin line with a tag laid on it, a white box with pointed ends outlined in the line's colour (Whitewater's way). Tags are
  the white shapes of that size; a tag's middle line is a part of its run. The picture's dark trees pass for black lines: one that starts at no tag must be 60 px long.
  Two small tags (Betwixt, Enchanted Forest) aren't found: Betwixt has points of its own.
- **Reading (`names.py`):** numbered tiles; a run is line, tag, line.
- **A tag with no line** stands in the trees: a glade, its line along the tag. With Twilight Zone and Goniff Glade they are eleven, the resort's own "11 Glades (on map)"; its snow
  report marks eight of them with a tree, OpenStreetMap the other three as gladed.
- **A tag beside a line** points at it: Magician, Potter, Rabbit Run, Thorner's Corner, Enchanted Forest.
- **A blue square with a black diamond in it** (Trick, Upper Wizard) is blue, as the snow report lists Upper Wizard; part of each is drawn black. Green Line, two black diamonds, ends
  in blue below 33rd & 3rd: one run, by its tag.
- **Where one run becomes the next:** by OpenStreetMap (`osm_check.py topo`): Lower Magic Carpet begins where the Wand leaves, Black Line at the Witch. Lower Magic Carpet's tag is
  printed twice: one run.
- **Left out:** the thin blue line from Heart of Magician across Black Line and Red Line to the Wand, new on this map: no tag, and no name in OpenStreetMap. The uphill route's
  orange dots, and the terrain park's pill, which has no name.
- **Truth:** the snow report (`trail_report.py`, `report.json`) has 44 trails: 43 are on the map, every rating the same (it writes Show Off; the map's Show-Off is kept). Middle Magic Carpet
  is only there. Nine are only on the map (Trick, Pitch Black, 33rd & 3rd, Little Dipper, Rabbit Run, Thorner's Corner and three glades); OpenStreetMap has all but Abracadabra and Rabbit Run.
- **Heights:** the resort's own for the summit; the ground at the tops of the Green Chair and the tow (`lift_tops.py`).
- **Checked:** every overlay on zoomed views of the whole map; hover 156/156; the app check; a rebuild from an empty work folder, byte for byte.

## Ragged Mountain

56 trails (16 glades, three parks) · New Hampshire · one map · areas: the two peaks the map names, and the learning slopes ·
`tools/trailmap/resorts/ragged/`.

- **Source:** skimap.org's 20090, the resort's leaflet of 2020-21 (a PDF of two pages): its first page is one flat picture of 2630 x 1709 px. The
  resort's own site answers 403, so skimap.org is where to look for a newer edition. Its newest (29746, a JPEG of 2023, 1260 x 819) is the same drawing
  at 1/2.08 of the size: registered on the old one and subtracted, it shows no change, so the sharper, older copy is the one used. Do that before
  settling for a small new picture. SHA-256 checked.
- **Count:** the leaflet and the ski sites say 57 trails and 17 glades; the map names 56, and 16 are glades. Which one is missing isn't known.
- **Left alone:** editions with lines for an expansion not built (16330, 13973, 8524).
- **Lines (Pico's way):** read on gridded crops, each routed along its ink, straight on under the name, the symbol and the key's trees. Three glades and the
  Beginner Basin have a name and a symbol only: markers.
- **Whose a line is:** a map of about 2011 (7749, another painting of the same runs) and OpenStreetMap's network (`osm_check.py topo`) settle what the
  map alone doesn't; `names.py` lists each. Karen's Dream is the short line from Rags to Riches to Pel's Pass, though its diamonds stand beside Sweepstakes's.
- **Glades in OpenStreetMap** carry their names in `piste:name`, not `name`.
- **Truth:** OpenStreetMap has 53 of the 56 and rates two otherwise: Miss Behavin' expert and Not Too Shabby black, the other way round from the map's.
- **Spelling:** as printed: Upper Crewcut but Lower Crew Cut, Raggae Glades.
- **Heights:** the ground at the top of each peak's lift and of the Barnyard Triple (`lift_tops.py`).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); `check_lines.py` (nothing off its ink); hover 160/160; the app check; a rebuild from
  an empty work folder, byte for byte.

## Banff Sunshine

134 trails · Alberta · three panels: Goat's Eye, Lookout, Mount Standish · areas: the report's three mountains ·
`tools/trailmap/resorts/banff-sunshine/`.

- **Source:** the three trail map PDFs skibanff.com's trail-maps page links (plain curl; 2.6, 2.4 and 1.3 MB), one per
  mountain, each a painting under vectors. Their SHA-256s are checked. The images are the pages at 4 px/pt with the
  legend's strip cut off; the paintings are coarse (about 1 px/pt), the lines and names sharp.
- **Route:** the runs' strokes in their colours (about 1 pt, by each map's own widths in `prepare.py`; the easiest ways
  down 3 pt with white dashes; the 2 pt strokes are the names' boxes), names as live text on their line, each run's
  number in its symbol. A line drawn on whole under its name: Sun Peaks' settings and `WHOLE_LINES`. A line may leave
  the page and come back (Banff Ave.): split at every crossing.
- **Numbers:** the same on all three maps, so each symbol carries its run's name (`KEY`, read from the maps, in
  `resort.py`; `GROUPED`). By the nearest name, Think Again's double diamond had gone to Farside. Ecstasy's 24 is
  printed twice: the blue square is Bronze Ecstasy (`KEY_IN`, `RENAME_AT`).
- **Rebuild:** `tools/trailmap/resorts/banff-sunshine/regen.sh`; it checks the PDFs' SHA-256s.
- **Truth:** the resort's lifts and trails report (`report.json`: 139 rows by mountain with ratings). Ratings agree but
  for Standish: the map prints a blue square, the report says most difficult; as printed. The map's one Ecstasy is the
  report's Gold and Silver. Report only: the two learning areas and the parks of Kid's Play and Strawberry.
- **Decisions** (`panels/*/decisions.py`): OpenStreetMap's network settled where one run becomes the next: Creek Run
  into Prune Pickers Pass near Borderline's end, Bunkers into Little Bunkers at Big Bunkers' fork, Paris Basin into The
  Waterfall, Green Run into Slush Cup below Rock Isle Road, Sky Dive into Afterburner at Sunshine Coast. Four links
  have no name or number, nor do the arrows "To Goat's Eye".
- **On two maps:** 39 of them (five on all three), one trail each with an overlay on every panel that draws it.
  Delirium Dive's name is on two maps, with no line on either: a marker on both (`MARK_ON_EACH`).
- **Joins:** `trails:apply` had drawn a line across the tops of Headwall's, Garbage Chutes' and Standish Face's
  branches, whose ends lie within its 40 px; `WHOLE_LINES` joins only ends that touch.
- **Checked:** every overlay on crops (`overlay_audit.py`, 72, 63 and 43 cells); every symbol on its own overlay but
  Corral Cut-off's on Standish, printed beside its line (`symbol_audit.py`); hover on the three panels; the app check;
  a rebuild from an empty work folder, byte for byte.

## Lookout Pass

59 trails (8 glades) · Idaho, on the Montana line · two panels: the front side (Eagle Peak and Runt Mountain), 58, and the Northstar side, 11, ten on both · areas: the five
lifts of the resort's snow report · `tools/trailmap/resorts/lookout-pass/`.

- **Source:** the folding brochure's PDF linked on the trail map page (`https://skilookout.com/trail-map/`; robots.txt allows it, plain curl), by VistaMap, all vectors, its
  second page the map. The page also shows the map as a picture of July 2025 (`back-of-map.jpg`, 6,000 px, blurred by its compression; skimap.org 37853 is a smaller copy):
  laid on the PDF it is the same drawing, line for line and name for name, with the title, the compass and the inset moved. So the PDF is used.
- **The inset covers nothing:** the page's content is the whole painting of the front side, then the inset and the logo, then the key, then the title, each a placed layer
  (`/PlacedGraphic ... BDC`). `prepare.py` draws the front side from the painting and the key alone: the mountain is there under the inset. Look for such marks in an
  InDesign file before cutting an inset's hole out of a map.
- **Lines (`lines.py`):** strokes 0.7 pt wide in three inks, broken at every symbol and name; names and symbols are outlines.
- **Reading (`names.py`):** numbered tiles of both paintings, every line accounted for (106 and 19); a point on each part, joined through the letters (`join_names.py`).
  Two joints followed the wrong letters and have points of their own: Eagle's Flight where it passes under "Bigfoot Skiway", Huckleberry Ridge beside "Caution Trail Crossing".
- **Two colours on one run:** the snow report rates Bigfoot Skiway, Desperado, Eagle's Flight, Olympia and Rainbow Ridge green and blue, and the map draws just five blue lines that
  go on in green, with a green circle and no name of their own (Bigfoot Skiway has its name again). One run each, by the upper symbol: blue. Coyote, black above and blue below with
  its name twice, is one row there too: black. So a report's double rating says whose an unnamed foot is.
- **No line:** the eight glades (markers); That Way, a name and a green circle on a short cut; Big Dipper and Purgatory on the front side, which only names them (the stretch from
  the symbol along the name). The three terrain parks are orange bands with an orange pill, no rating: blue, points down the middle.
- **Left out:** the Nor Pac Trail, a road along the valley; "Race Finish"; the lift drawn in dashes for the future.
- **Truth:** the snow report (`trail_report.py`, `report.json`) has 59 rows, the same 59 names, each rating one the map prints. OpenStreetMap agrees where it has the run; it has
  "Cimarron" for the lower half of Eagle's Flight and no name for Parachute, Get Back, This Way, That Way or R2C2.
- **Heights:** the map's own for four chairs (6,150 and 5,650 ft), the ground at its top for Success.
- **Checked:** every overlay on zoomed views of both paintings; hover 191/191; the app check; a rebuild from an empty work folder, byte for byte.

## Lake Louise

171 trails (three of them terrain parks) · Alberta · two panels: Front Side & Larch, Back Side · areas: the five of the
resort's run list (Front Side, West Bowl, Back Bowls, Larch, Richardson's Ridge) · `tools/trailmap/resorts/lake-louise/`.

- **Source:** the two JPEGs the resort's status page links (plain curl; about 1,900 px wide, 2025-26, still its current
  edition; SHA-256 checked). No PDF. The interactive map asks its visitors to agree to conditions of use first, so it was
  left alone. skimap.org has sharper 2022 copies of both paintings: used only to see what a lift's line now hides.
- **Route (Great Divide's, recipe G, step 5):** each run is a numbered symbol on its line with its name along it, small
  (a name's letters are 6 px high): read on ruled crops at 4x and written down as points (`names.py`), the drawn parts
  routed (`route_trace.py`), the symbol and the name joined straight. `None` in a line is a straight gap: under a lift or
  a sign.
- **Truth:** the resort's own run list (`runs.json`: number, name, rating, area; `run_list.py` reads it from the feed the
  status page loads, and shows what a later one changes). Every number read is on it, so a name too
  small to be sure of was settled by its number. Eight runs are on the list alone (Flight Chutes 3 and 4, Prunepickers,
  Back Pocket, Rexit, the Skoki, Unity and Deception Glades): not on the map, so not in the app.
- **Ratings:** the printed symbols'. Five differ from the list: Sunset Terrace, 30 Goats, Egress, Bobcat, Upper Alley.
- **No line:** 35 runs are a name set level under its symbol, on the open slope or in the trees: a marker at the symbol.
  The three parks are orange signs: a marker at the sign, blue as other parks with no printed rating.
- **Pika and Ski Out** are drawn on both panels: one trail with an overlay on each.
- **Ends kept apart** (`GAPS`): Lynx's two feet; Lookout, which leaves the front map's right edge and comes back lower down.
- **Not runs:** the pink dots (the World Cup downhill course), the yellow slow zones, the future learning area.
- **Rebuild:** `tools/trailmap/resorts/lake-louise/regen.sh` (`IMAGES=1` for the images).
- **Checked:** every overlay, on 4x tiles of the two maps (`overlay_tiles.py`); `check_lines.py`: no routed stretch off
  its ink but where a lift, a sign or a symbol covers it, each looked at on a crop; hover 443 of 443; the app check; a rebuild from an empty work
  folder, byte for byte.

## Donner Ski Ranch

52 trails · California, on Donner Summit · one map · areas: the key's two lists, the front side and the back side · `tools/trailmap/resorts/donner-ski-ranch/`.

- **Source:** the PDF behind "View the trail map" on the lift status page (`https://www.donnerskiranch.com/liftstatus`, a Squarespace site: robots.txt allows its pages,
  plain curl), named for 2023-24 and made in 2016: one page, James Niehues's painting of 3,006 px with outlined strokes over it and a key of live text. The trail map
  page's own download is the same map as a picture of 872 px; skimap.org has nothing newer.
- **Lines (`lines.py`):** Alyeska's kind, each run a filled outline, whole under its numbers: `pdf_outline_lines.py` with `--caps`, or the ends at two lifts and a lodge fall
  short, and `--dark-min 12`, or Molly Hogan (25 pt) is taken for a letter.
- **Reading (`names.py`):** by number, a point on each line. Five lines carry two numbers each and are cut where OpenStreetMap has the second begin (`osm_check.py topo`).
- **The page checks the reading (`prepare.py`):** every name and colour against the key's text, and each of the 58 numbers on the map against its run's line (within 3.5 pt, no
  other run's nearer) and its rating's colour. Worth doing wherever the numbers are live text: it catches a wrong line before any tile is looked at.
- **Ratings:** the symbols' on the map. The key's text has Snow Catch blue (a green circle on the map), Hut Run and Trail Blazer black (blue squares); OpenStreetMap has them as
  the map does. Castle Peak is black above Primrose Lane and blue below, one number, black in the key: one run, black.
- **Names:** the key's, but "Santuary": Sanctuary.
- **Left out:** the short green line between Powder Puff and Baron's Run, which has no number; the tubing hill.
- **Truth:** the key. OpenStreetMap has 49 of the 52 (not Palisades, Sand Pit Road or Boomerang), every rating the same.
- **Heights:** the ground at the top of Chairs 1 and 2 (`lift_tops.py`); the map prints none.
- **Checked:** every overlay on zoomed views of the whole map; hover 156/156; the app check; a rebuild from an empty work folder, byte for byte.

## Homewood

63 trails, one of them a marker · California · one map · areas: its four lifts with runs (the Ellis Chair, the Old Homewood Express, the Homewood Gondola, the Quail Chair), and
Quail Face · `tools/trailmap/resorts/homewood/`.

- **Source:** the 2026-27 map as skimap.org has it (map 51081), a flat JPEG of 4200x3615 px, shown as it is, and the 2017 one of the same drawing (16193), a PDF all in vectors. Both
  SHA-256s checked. The resort's own site answers a script with a block page: left alone. Editions between are there too (24614 of 2022, its lines flattened into the
  painting; 43085, this one's forerunner).
- **Lines (`lines.py`):** the PDF's 1.5 pt strokes in green, blue and black, put on the picture by `register_pages.py`'s affine (7777 inliers, median residual 0.10 px). 84 of the 91 lie on this
  season's own; the other seven (Chute, The Face, Upper Homeward Bound, the lower part of Rainbow Ridge, the top of Kolby's) were redrawn. Those and a new link come from the picture, by their
  ink (`ink_lines.py`): a point on each in `GONE` and `NEW`.
- **Joined (`names.py`, `join_names.py`):** numbered tiles; the letters the joiner follows are the PDF's outlined ones. Where a name of two rows stands across or beside the gap (Hidden Vein, The Face, Race Course,
  Glory Hole) they bent the line to one side: points straight on.
- **No line:** Quail Face's four runs and Lasky Lane are a name and a symbol: the stretch down the name. '55' Chutes has no symbol of its own: Quail Face's two diamonds. Hobbit Land, its name level in the
  trees, is a marker.
- **Lower Lake Louise** is drawn, black with a diamond, but this edition lost its name when Lake Louise's moved. The edition before prints it, and OpenStreetMap has it: named so.
- **Not runs:** two blue links with no name (OpenStreetMap calls the longer one Lower Mountain Road), the beginners' area by the South Carpet, the snowcat terrain beyond the boundary.
- **Names** as printed: White Lightening. The Glades is a cut run with a line, not a glade (`NOT_GLADES`).
- **Truth:** OpenStreetMap has 62 of the 63 names (not Wash Pan), every one rated as the map prints it.
- **Heights:** the two upper lifts' tops as printed; the others from the ground (`lift_tops.py`), the gondola's from the top of the Madden Chair, which it replaces.
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`), redrawn after the corrections; `check_lines.py`, which leaves only gaps at names, the two links, lettering and trees;
  hover 187/187; the app check; a rebuild from an empty work folder, byte for byte.

## Marmot Basin

99 trails · Alberta · one panel · areas: the run list's four parts · `tools/trailmap/resorts/marmot-basin/`.

- **Source:** the map skimarmot.com links from its trail-map page, a flattened 3825 x 3404 px JPEG ("25-26 edits", the
  same file as skimap.org's map 36744), and skimap.org's 2017-18 PDF of the same artwork (map 13640), all vectors. Both
  SHA-256s checked. `register_pages.py` lays the page on the image (`REG`: 700 inliers, median residual 0.44 px). The map
  image is the JPEG without its title (`BOX`).
- **Lines:** 3 pt strokes in the runs' green, blue and black, whole, on under the symbols and names. Every run's number is
  white live text in its symbol, on its line: the nearest number names the stroke (`prepare.py`), and `names.py` has the
  91 names, read on crops of the new map. (The lifts' numbers, in red circles, are 25 px or more from any run.)
- **Redrawn since 2017-18:** Tres Hombres' five runs, Whyte Avenue, Peak Run, and Knob Traverse above the new Knob Quad
  (`REDRAWN`, `NEW_TOP`): points read on the image, routed along its ink, straight under a number or a name, where the
  route would follow the symbol's black rim. `checks/redrawn.py` measures every line: each has 90% or more of its visible
  length within 3 px of its ink.
- **Two ratings:** Spillway, Lift Line, Dromedary and Tranquilizer are each two separate lines, both with the number and the
  name, the lower one green: Upper and Lower here (the resort's park page says "Lower Lift Line", and OpenStreetMap has them
  apart too). Basin Run's three lines are one green run, blue across below the Knob, as the run list has it.
- **Truth:** the run list (`report.json`, 94 rows): every rating agrees (Tranquilizer's is its lower line's). OpenStreetMap
  agrees with 77 of the 79 it has (not Class Is In, Tres Hombres). Caribou Knoll Trail, the white line back from the foot of
  Tres Hombres, has no number and no rating: black, as the runs it leads back from.
- **Parks:** three orange bands, all printed TERRAIN PARK; the run list and the park page name them Lower Park (on Lower Lift
  Line), Mini Rail Park (by the Eagle Ridge Quad's base) and Terrain Park (by the mid-mountain chalet). Lower Park's band has
  Lower Lift Line's green line down its middle, so its own overlay runs in the band's upper half.
- **Left out:** Marmot Cirque ("new expert terrain"), a name over a bowl; OpenStreetMap has eight lines there.
- **Heights:** Marmot Peak and Cornice as printed; the Paradise Quad's and Eagle Express's tops from the ground (SRTM).
- **Rebuild:** `tools/trailmap/resorts/marmot-basin/regen.sh` (`IMAGES=1` for the image).
- **Checked:** every overlay on 1.7x tiles of the whole map (`overlay_tiles.py`), the redrawn ones closer; `trail_gaps.py`;
  hover 297/297; the app check; a rebuild from an empty work folder, byte for byte.

## Nakiska

75 trails (23 of them glades) · Alberta · one map · areas: the four chairs and the key's Monster Glades ·
`tools/trailmap/resorts/nakiska/`.

- **Source:** the 2026-27 map on skinakiska.com's resort-map page is a PNG, 2239 x 1859 px. It is the artboard of the resort's December 2025 PDF
  (skimap.org 45426) at 150 dpi (registered: 2822 inliers, median residual 0.15 px), and compared pixel by pixel the two differ only in three
  boxes of text: the day lodge's dining options, the responsibility code and the table of lifts. So the PDF is the map.
- **Image:** the PDF's page is a drawing all in vectors, painting included, so it is rendered at three times its size; this season's three boxes come from
  the PNG (`BOXES`).
- **Lines:** as Kimberley: each a filled outline about 1.6 pt wide, whole under its symbols (`pdf_outline_lines.py --caps --rings`). The signs and boxes
  are left out by place (`SIGNS`), and the light blue, black and green snowshoe trails are no runs: the black one is the only one in a
  run's colour and width (`UNNAMED`). The outlines have round ends, where a centre line hooks to one side, and it stumbles
  at sharp corners: `ends()` and `smooth()` put that right, within half a pixel of the ink's middle.
- **Read from the outline's own points** (`SPLICES`): Gold Road's two ends and a hairpin, Ralley Alley's two halves at their ends;
  Chiniki Cut-Off and Goodstoney By-Pass, drawn as one forked outline.
- **Names:** no run is named on the map: a number in its symbol, and the key. With 80 symbols the numbers were read on crops
  (`NUMBERS`: each with its place); a symbol with no number read, or a number with no symbol there, stops the build. The PDF also holds stray
  numbers (75, 87, 107) under the boxes: live text is no evidence of what shows.
- **Two ratings:** 40, 47, 48 and 49 are black above Gold Road and blue below it, on the map and in the key: Upper and Lower (`KEY_IN`).
- **Decisions:** Lower Homesteader's green line goes on in blue below the slow zone, to the day lodge: one run, green as its symbol.
  Lower Legacy and Ralley Alley are two outlines each. Rye Whiskey (52, blue) and Rye Whisky (61, black) are two runs.
- **Under a sign:** Crowfoot's, Bull's Head's and Red Crow's lower ends lie under the lodge's yellow box; the outlines go on there.
- **Truth:** the open runs report (31 runs that day): 27 of the 28 ratings agree, not Lower Homesteader's (blue there). It halves Sundance, and
  has a Little Bear, numbered 29 as Big Bear, that the map doesn't print.
- **OpenStreetMap** rates 74 of the 75 (all but Sweetgrass) and agrees with 73; Boundary is black and blue there, black here. It also has Bearspaw,
  Rabbit Track and Silver Glades, which the map doesn't print.
- **Heights:** the Gold Chair's top is printed (2,260 m); the others from the ground (`lift_tops.py --dataset srtm30m`).
- **Checked:** every overlay on tiles of the whole map (`overlay_tiles.py`); every line on its ink but under the lodge's box (`ink_check.py`); hover 225/225;
  the app check; a rebuild from an empty work folder, byte for byte.

## Castle Mountain

123 trails (72 on the front, 52 in The Chutes, 40 at Huckleberry, 44 on Mount Haig; 60 of them on more than one) · Alberta ·
four panels: Front Side, The Chutes, Huckleberry, Mount Haig · areas: the snow report's zones ·
`tools/trailmap/resorts/castle-mountain/`.

- **Source:** the 2025-26 maps "Gravenstafel Peak" and "Mount Haig" from skimap.org (maps 38072 and 38071), 7200 x 3600 px
  JPEGs, SHA-256 checked. The resort's page (`https://www.skicastle.ca/wintermaps/`, uploaded October 2026) shows the same
  two as 2048 x 1024. Each is two aerial photographs side by side, every line, symbol and name painted in: a panel per
  photograph (`resort.PHOTO`), the title and legend cut off.
- **Route (SilverStar's), at the photographs' own size.** Lines are 5 to 9 px wide, the red traverses 10 to 14 px, whose
  cost needs a wider blur or the route wanders inside the line. The Chutes and Mount Haig are partly dimmed (terrain of the
  other map): `INK` has each colour's dimmed tone too.
- **Points read on overlapping crops:** a stretch read on two crops gives the same place twice, a few px apart, and the
  route turns back on itself: `check_lines.py` finds these (`KINK`).
- **Truth:** the snow report (`report.json`, 119 trails by zone): every rating agrees. Only on the map: Bowl Access, Coach,
  Mid-Traverse, Mustang Glades, Stage; only there: Stage Coach. OpenStreetMap agrees with 96 of the 102 ratings it has.
  The 2023 PDF of The Chutes (skimap.org map 28029) is the same photograph with the lines as strokes: the 31 runs both
  editions draw are a median 0 to 1 px from it, 99% or more of each within 4 px.
- **Ratings:** the symbols; the red traverses have none, and take the report's; the terrain parks have none anywhere.
- **Where one run ends and the next begins:** `names.py` lists each decision. Wammy and Ugly Face are one unbroken line
  with two names: the resort's 2026 master plan (skimap.org map 45435) has a table of runs with their top and bottom
  heights, which puts the change about halfway.
- **Two runs under one name:** Skyline Traverse South and North, as the report has them.
- **Heights:** the lifts' tops from the master plan's lift table; The Chutes' is the highest run's top.
- **Rebuild:** `tools/trailmap/resorts/castle-mountain/regen.sh` (`IMAGES=1` for the images).
- **Checked:** every overlay on 1.5x tiles of the four photographs (`overlay_tiles.py`); `check_lines.py`: off the ink only
  under lifts and other runs' names; hover 200/200, 148/148, 114/114 and 122/122; the app check; a rebuild from an empty work folder, byte for byte.

## Mont-Tremblant

110 trails · Quebec · two panels: South Side & Soleil, North Side & Edge · areas: the map's four faces ·
`tools/trailmap/resorts/mont-tremblant/`.

- **Source:** the 2026-27 trail map PDF tremblant.ca's maps page links (plain curl; 5.5 MB; SHA-256 checked). One page,
  two paintings side by side, each a panel at 4 px/pt; the paintings are coarse (1 px/pt), the lines and names sharp.
- **The artwork is there twice:** placed whole, cropped to its left half, then placed again 12.5 pt left and 17 pt down,
  cropped to its right half. Read as one, every line and name came twice, one of the two off its line. Each panel reads
  its own placing (`STEPS` in `prepare.py`, `--seq`). Check both panels: reading
  only the first placing was right on the South Side and off on the North.
- **Route:** the runs' 0.9 pt strokes (0.7 for three green ones, 1.06 for Windigo), orange where a run is a snowpark;
  names in outlined letters (`letters.json`, 193 shapes) joined with their numbers and checked against `KEY`; two
  diamonds touching are a double diamond. The green runs' lines run on under their boxes: `NO_STRETCH_BESIDE`.
- **Ratings:** as printed; a run printed with two symbols has the one printed more often, the harder on a tie (Expo,
  Flying Mile, Curé Deslauriers, Fuddle Duddle). OpenStreetMap has lower parts of its own for Expo, Les Rapides and
  Fuddle Duddle (Bas), names the map doesn't print.
- **Truth:** none public: the resort's report page shows a captcha and was left alone. The map's numbers, 1 to 102, are
  all found, four of them with two names; OpenStreetMap agrees on the runs' order and on 17 of the 20 glades.
- **Snowparks:** an orange stretch belongs to the run it is part of (`NOT_PARKS` keeps the park flag off it); the four
  parks are markers at their pills.
- **Glades:** 20, from the trees and the painting's white dashes. Four have no line: markers. The others keep the
  stretch along their names, so `prepare.py` flags their labels instead of listing them in `GLADES`.
- **Decisions** (`panels/*/decisions.py`): La Crête ends and Nansen Haut starts at Bon Vivant, C.B.C. leaves Taïga,
  Saute-Moutons runs to Vanier (all OpenStreetMap). A green way from Lowell Thomas's foot has no name on the map.
- **Rebuild:** `tools/trailmap/resorts/mont-tremblant/regen.sh`.
- **Checked:** every overlay on crops (`overlay_audit.py`, 60 and 51 cells); symbols on their overlays but Nansen Bas'
  and La Carriole's, printed beside their lines (`symbol_audit.py`); hover on both panels; the app check; a rebuild from
  an empty work folder, byte for byte.

## Mont-Sainte-Anne

72 trails (50 on the south side, 17 on the north, 5 on the west; 13 of them glades) · Quebec · three panels: South Side, North & West Sides, Summit · areas: the maps' three sides ·
`tools/trailmap/resorts/mont-sainte-anne/`.

- **Source:** the two PDFs the resort's trail maps page links (`https://mont-sainte-anne.com/en/alpine-skiing-trail-maps/`; plain curl, SHA-256 checked): the south side of December 2026 (52 MB), its
  runs listed under it, and the north and west sides of January 2024, still the one linked, a plan of the summit in its corner. Vector strokes and live text over a painting.
- **Route:** Sun Peaks' kind of map: a run's stroke goes on whole under its name. `prepare.py` gives each line the name whose letters lie on it (`ON`) and each symbol its line's (`GROUPED`).
  Matching names to line ends had gone wrong here, since lines end at each other's. A name printed off its line, and a line with no name, get a point on the line and the reason (`BESIDE` in `panels/*/resort.py`).
- **Two inks:** the names are printed in two blacks; reading one of them alone lost La Ferréolaise and La Pente Douce. The check that every name of the list is on a panel shows it.
- **Lines with no name of their own:** the black top of La Montmorency and the blue foot of La Crête (each with its symbol), the black top of La Grande Ouest, and above L'Escapade the tops of La Quanik
  and La Soumande: from OpenStreetMap's runs and the vertical drops of the resort's lists (summit to base, or not). OpenStreetMap gives La Quanik's top to La Première Neige: the 2020 list's
  323 m for La Quanik settle it.
- **Ratings:** the printed symbols; a black square is black, two are double black. A run whose line changes colour keeps the lists' rating: La Crête and La Montmorency black, La Grande Ouest blue.
- **Truth:** the snow conditions page's feed (`status_report.py`, `report.json`): 71 runs, as many as the map's own key counts. (The key has 14 very
  difficult and 9 extreme; the symbols printed on the runs give 13 and 10, and the feed has the same 10 extreme.) Map and feed differ in spelling (Domino, L'Amarok, Les Ilots, La Sydney Dawes...) and on L'Archipel, blue on the map and black there. Only on the map: La Passe à Pierrot, a thin green line with an arrow from its name.
- **Not runs:** the smileys (family zones), the snowpark signs on La Grande Allée and L'Envolée, which stay green runs, and the arrow "Rejoint La Familiale".
- **OpenStreetMap by position is no test here:** the painting bends the mountain, and `osm_check.py`'s fit is some 90 px off. `check_lines.py` tests the letters, symbols, trees and colours instead.
- **Rebuild:** `tools/trailmap/resorts/mont-sainte-anne/regen.sh` (`IMAGES=1` for the images).
- **Checked:** every overlay on the three panels (`overlay_tiles.py`); `check_lines.py`: no letter, symbol or tree on another run's line; hover 261/261; the app check; a rebuild from an empty work folder, byte for byte.

## Bromont

122 trails · Quebec · three panels: the main map (the front), Côte Ouest & Midi (the back), the Summit inset · areas: the
map's seven sides, the columns of its key · `tools/trailmap/resorts/bromont/`.

- **Source:** the 2026-27 trail map PDF the resort's maps page links (plain curl; 24 MB; the same file as skimap.org's map
  50986; SHA-256 checked). One page: the front's painting, the back's, a summit inset laid over the front's sky, and the
  key. The paintings are embedded at 1.4 px/pt, above the app's scale, so the 2022 edition's sharper one isn't needed.
- **Route:** the runs' 4.1 pt strokes (4.9 and 5.7 in the inset), in green, blue, black and the snow parks' orange.
  Every run's number stands in white in its symbol, on its line: `prepare.py` makes each number a label with its run's
  name (`KEY`, checked against the printed key), and the number names the line it is on (`GROUPED`, `ON_CIRCLE`). A name
  printed in a gap of its line adds the stretch along it, and the ends beside it are joined (`WHOLE_LINES` off). 26 of
  the 27 glades are dots with no line: markers at their numbers.
- **A park and a run on one number:** Cowansville and Vallée des bonbons are both 47, Sorel and Ini PRK 4, Calgary and
  SBX PRK 96: told apart by the colour of the line, or by the name beside the number. Max Parrot is two parks, a green
  one (12) and a black one (21): the list has Max Parrot (12) and Max Parrot (21).
- **A number in its symbol has no length:** `pdf_resort.py` made a stretch of none along it; it now leaves out stretches
  under a pixel. That took a small hook off two Sugarloaf runs named by a number (Gin Pole, Windrow Ext); no other
  resort's data changed.
- **Truth:** the resort's report (`status_report.py`, `report.json`): the same 122 runs, numbers and ratings but Moose
  Jaw (a single diamond on the map and in its key, a double in the report): as printed.
- **Ratings follow the key,** though the map draws parts of six runs in another colour: Knowlton (black, then blue, then
  green), Petawawa's top black, the feet of New York and Bromont green, of Los Angeles and Carmel blue.
- **Decisions** (`panels/*/decisions.py`): feet and ends past a name, by the line's colour and OpenStreetMap's runs; four
  short links with no name or number on the main map have no overlay. Daytona is two short lines off Orlando, joined along
  Orlando's line until `GAPS` kept them apart: the hover check's one miss showed it, so look at a miss on a crop.
- **Rebuild:** `tools/trailmap/resorts/bromont/regen.sh` (`IMAGES=1` for the images).
- **Checked:** every overlay on the three maps, tile by tile (`overlay_tiles.py`); `check_lines.py`: every number on its
  own run's line, every pointer at its own run's but Plattsburgh's and Trenton's, which end where two lines meet; hover
  386/386; the app check; a rebuild from an empty work folder, byte for byte.

## Mont Orford

65 trails (19 glades, 3 snow parks) · Quebec · one map · areas: the four mountainsides of the resort's list · `tools/trailmap/resorts/mont-orford/`.

- **Source:** this season's map is a JPEG of 1440x728 px on `https://montorford.com/en-ca/winter/maps-of-the-mountain/` (plain curl). Last season's PDF on the same site prints the map flat at 1760 px, with
  its key live. skimap.org's map 21460, the 2021-22 PDF, is the same drawing with its runs, names, numbers and signs as vectors: laid on the JPEG (median 0.38 pt off), every line, number, symbol and name
  is the same on close-ups.
- **The app's image** is that 2021-22 page brought up to this season and rendered at 2.8 px/pt (`painting.py`). Gone: the purple dots and pale bands along the glades, the titles, the plan of the base. New:
  the blue glade signs, the black and gold park signs, the third snow park (Découverte) with its dots, the signs at the two mogul fields; the park and mogul signs are the key's in the 2025-26 PDF. The
  painting is the 2019 PDF's (map 17292), 2381 px wide to the newer one's 1463, in the newer one's colours. All four files are SHA-256 checked.
- **Lines:** 130 strokes of 1.52 pt in green, blue and black, broken at each name. Numbered on tiles (`line_tiles.py`) and read run by run (`names.py`), joined through the letters
  (`join_names.py`). All 130 are named.
- **Lines without a name of their own,** settled by OpenStreetMap's runs: the green line from Balade's foot to the base is 4 KM's, and the one along the foot of lift 5 is Le Lien's.
- **Two runs' names crossing:** Lacroix passes through NICOLAS FONTAINE's letters, and the joining ran along them: a point read between its two strokes keeps it straight. Express's two strokes overlap:
  the first is cut where the second begins.
- **A run in two colours** keeps its upper symbol's rating, as the resort's list has it: Super and Maxi turn blue at the foot, Grande Coulée green.
- **Snow parks:** areas of dots with a sign and no number. Familial has a slope of its own: a line down its middle. Principal (over Magog and Familiale) and Découverte (over Accès) are markers at their signs.
  "Sous-bois des Légendes" is the sign of a group of glades, not a run.
- **Truth:** the resort's conditions page (`trail_report.py`, `report.json`): the same 62 numbers and three parks. It rates three runs otherwise (Super and Rochers Jumeaux one diamond, two on the map; La 45
  black, blue on the map) and spells six otherwise, such as Jean-d'Avignon: the map's stay. The glades are the list's.
- **Heights:** the three summits' as the 2021-22 map prints them.
- **Checked:** every overlay on close-ups, `check_lines.py`; hover 191/191; the app check; a rebuild from an empty work folder, byte for byte.

## Mt. Rose

82 trails (7 glades, 2 terrain parks) · Nevada · three maps: the whole mountain (70 runs), Slide Bowl (39), the beginner terrain (30) · areas: its lifts with runs (Northwest Express, Lakeview Express,
Galena, Wizard) and the two bowls' names (The Chutes, Slide Bowl) · `tools/trailmap/resorts/mt-rose/`.

- **Source:** skimap.org's archive (area 358; plain curl, SHA-256s checked): skirose.com is behind a bot check and was left alone. The newest edition of each map is a picture 1264 to 2000 px wide (main
  34810, 2025-26; Slide Bowl 28588, 2023-24; beginner 40153, 2025-26). An earlier PDF of each has the same drawing in vectors: 29808 (2024-25), 21258 (2020-21), 22744 (2022-23).
- **The app's images** are the PDFs' pages rendered sharp, and where the newer picture differs, that picture's own pixels (`painting.py`): 5.3, 7.7 and 2.9% of the three. The two are registered to 0.08 to
  0.22 pt (`ON_PAGE`). A name that moved a little is taken whole, or both copies show.
- **Lines:** 57, 19 and 40 strokes, broken at every name (`lines.py`); one of them, the start of Lakeside, is drawn as its outline (`OUTLINED`). Numbered on tiles (`line_tiles.py`), read run by run
  (`names.py`), joined through the letters (`join_names.py`). All are named but the beginner map's green line from Dragon's Tail off the page's right edge (`UNNAMED`).
- **Slopes:** most black runs and every chute have a symbol and a name and no line: points read down the middle of the white strip the symbol stands in, on grid crops of the bare
  painting, smoothed by `slope_trace.py` (39 runs on the main map, 24 on Slide Bowl's, 10 on the beginner one).
- **Where a slope starts and ends,** when the painting leaves it open, is OpenStreetMap's. Wild Card is printed twice, over the back of the top: dashes with an arrow, and a symbol farther on in a strip
  between the trees. The 2019 map (15659) has that symbol higher in the same strip, which settled it.
- **Badlands** on the Slide Bowl map is drawn a little lower in the newer picture than in the PDF: read there.
- **No symbol:** Climax Bowl, and Macho Bowl on the Slide Bowl map: black (Macho Bowl's on the main map; Climax Bowl as the slopes beside it and OpenStreetMap). The glades black, but Pony Express green,
  OpenStreetMap's rating, as the runs on both sides of it are.
- **Slide Bowl** is the name of the whole bowl with a blue square at each end: the stretch along them. The Chutes is an area, not a run.
- **Heights:** the maps print none: the ground at the top of each lift (`lift_tops.py`), The Chutes' where El Cap starts.
- **Truth:** no trail list could be read. OpenStreetMap's 74 names here agree but for Hollywood and Playground, which the maps don't print, and its ratings agree on every run with a symbol. Sky Tavern's
  runs, a hill of its own across the road, lie in the same box (`SKY_TAVERN` in `check_lines.py`).
- **Checked:** every overlay on close-ups of the three maps, `check_lines.py` (its KINKs are Bonanza Traverse's switchbacks); hover 399/399; the app check; a rebuild from an empty work folder, byte for byte.

## Gore

108 trails (81 + 27 glades) · New York · one map · areas: the map's seven (Straight Brook, High Peaks, Topridge,
Northwoods, North Side, Burnt Ridge Mountain, North Creek Ski Bowl) · `tools/trailmap/resorts/gore/`.

- **Source:** skimap.org's archive (plain curl; SHA-256s checked): goremountain.com answers scripts with a challenge
  page and was left alone. The 2025-26 PDF (map 36591) is flattened, its second page one image: the map image at 3.4
  px/pt. The 2022-23 one (map 23116) is the same VistaMap painting with live strokes, names in outlined letters
  (`letters.json`), symbols, and the painting without any of them as an image of its own (xref 18, 5410 x 3164).
- **Route (recipe D):** the 2022-23 page registered on this season's image (`AFFINE`: 1361 inliers, median 0.54 px).
  Its 0.8 to 2.05 pt strokes give about half the runs a line; the other half are white slopes between trees with none.
  `slopes.py` has a few points down each of these, read on crops, and `slope_trace.py` runs the middle of the slope
  through them on the bare painting: 51 slopes, pieces with their run's name (`GROUPED`). Two wide open ones (The
  Arena, Village Slopes) take the points themselves (`OPEN`).
- **What this season prints otherwise** (`GONE`, `NEW_LABELS`, `NEW_SYMBOLS`, `TRACED`): Bear Cub Run's line and name
  drawn anew, Half 'n' Half a run and no longer a glade, Otter Slide Glades, The Trench and Forever Wild moved or longer,
  the parks' sizes (SM/MD, L/XL) replaced by orange pills, 2B without its line, the Ski Bowl's freestyle course gone.
- **Symbols:** a double diamond is one black fill of 8 lines, and so is a letter T: told apart by the ratio of its sides
  (`prepare.py`), or 71 T's come out as double diamonds. A run with a park prints a pill and its square.
- **Truth:** the legend of the 2024-25 map (map 29926), live text with every run and its symbol: `legend.py` checks
  `resort.LIST` against it (108 runs, no difference). The counts agree with the area badges on this season's map, and
  every printed symbol with the list.
- **Decisions** (`decisions.py`): 26 pieces settled on crops, three cuts where one stroke carries two runs (Sunway and
  Lower Sunway at Otter Slide's top, Wild Air and Pot Luck below the cross course, 3B and Quicksilver where they meet),
  all as OpenStreetMap has them; the stroke on from the cross course has no name there and is taken as Wild Air's.
- **Glades:** no line printed: markers at their names.
- **Rebuild:** `tools/trailmap/resorts/gore/regen.sh`; `tools/trailmap/show_slopes.py` draws the slopes' check crops.
- **Checked:** every overlay on crops (`overlay_audit.py`, 108 cells); symbols on their overlays but The Loop's and Half
  'n' Half's, printed 10 and 12 px beside theirs (`symbol_audit.py`); hover; the app check; a rebuild from an empty work
  folder, byte for byte.

# Part 4. Methods in detail

## Getting a source here

Download the resort's trail-map PDF, not the web JPG, and look at what it holds (`pdf_inspect.py`). If it has text
and vector drawings, use them: exact names, positions and line geometry, no computer vision needed. If it is only
a raster, `extract_pdf_image.py map.pdf map.png` gives the lossless image: Killington's repo JPG was a resampled
4:2:0 copy (PSNR 20.6 dB against the PDF's raster), which blurs 2-4 px coloured lines and small text. Either way it
is worth asking the resort for the layered file (Killington's PDF metadata shows an Illustrator file, flattened).

In this sandbox:
- **Vail Resorts' sites** (vail.com, breckenridge.com, keystoneresort.com, ...) return an error page to curl. Open
  the trail-map page in headless Chromium through the agent proxy and fetch the PDF from inside the page (`fetch`
  in `page.evaluate`), or list the links and responses that mention pdf or map: `tools/trailmap/fetch_pdf.cjs` and
  `find_source.cjs` do this, and work out the pin themselves. By hand, Playwright's Chromium needs
  `proxy: { server: process.env.HTTPS_PROXY }` and `--ignore-certificate-errors-spki-list=<pin>`, where the pin is
  `openssl x509 -in /root/.ccr/agent-proxy-ca.crt -pubkey -noout | openssl pkey -pubin -outform der | openssl dgst -sha256 -binary | base64`.
  Load Playwright from `$(npm root -g)/playwright`.
- **Their image CDN (scene7) works with plain curl** and serves the full paintings losslessly:
  `https://scene7.vailresorts.com/is/image/vailresorts/<name>?req=imageprops` gives the size,
  `?fmt=png-alpha&wid=<width>&qlt=100` the image (byte for byte the same on a later download). Names seen:
  `20251028_KY_winter-trail_map_001` (Keystone), `20251001_VL_winter-{front-side,back-bowls,blue-sky}-trail_map_001`
  (Vail; the `-logos` copies add a header band). Find a resort's name in the image URLs of its trail-map page.
- **skimap.org** often has the PDF when the resort's own sits behind a bot check (Whiteface), and keeps past
  editions (`skimap.py`). Third-party "PDFs" can be just the rasters again (SnowStash's Vail PDF is the same three
  panels).
- **OpenStreetMap:** the main Overpass server resets connections from here; mirrors answer (`osm_check.py fetch`
  tries overpass.kumi.systems first).
- **Trail reports out of season:** a terrain-status feed lists no trails in October; Common Crawl's captures from
  the season have them (`tools/trailmap/reports/`).

## Raster line detection (Killington's detector)

`scripts/lib/lineDetector.mjs` finds green/blue/black trail lines with
hysteresis color classification, removes sign boxes, lift outlines, text and
markers, links gaps along each line's direction, and skeletonizes to 1 px
centerlines. On Killington it scores 98.6% precision / 95.8% recall against
283 hand-labeled points (`npm run lines:eval`).

For a new map:
1. Write down the **legend** by looking at the printed legend and zoomed
   crops: which colors are trails, lifts, boundaries, highlight bands, park
   features. Three earlier attempts failed by assuming colors (they treated
   pink highlight bands and yellow boundary dots as difficulties).
2. Label ~150–300 points (on-line positives per class plus hard negatives:
   text, lifts, boundary, forest, buildings) and tune thresholds only against
   those points (`evaluateLines.mjs --why` names the stage that dropped each
   miss). Check the whole-map overlay (`npm run lines:overlay`) too.
3. `node scripts/tracePolylines.mjs` → numbered pieces in
   `linePolylines.json`. Pieces break at junctions and markers; that's fine —
   naming happens per piece and a trail is a set of pieces.

Detector recall doesn't need to be perfect: reviewers can draw the lines it
misses (Killington's reviewer hand-drew ~45 stretches).

## Naming pieces with parallel AI readers

```bash
python3 tools/trailmap/render_tiles.py --image map.png \
  --polylines src/data/resorts/killington/linePolylines.json --out work/tiles
```

Then run the readers as a Claude Code workflow (the user must opt in to
multi-agent runs — say "use a workflow"). The workflow is saved in the repo:

- `.claude/workflows/trailmap-readers.js` (workflow name `trailmap-readers`)
  runs one reader per group of neighbouring tiles; each reader reads
  `prompts/0-new-map.md` itself and fills in the values the workflow passes
  (resort, tile paths, zoom, legend, areas, output file). Group tiles by
  column so readers can follow lines across tile edges. Example args:
  `tools/trailmap/runs/stowe-readers.json` (Stowe: 25 tiles in 6 groups).
- `.claude/workflows/trailmap-trace.js` (`trailmap-trace`) runs the trace
  pass (the trace pass, below), ~5 trails per reader; example args
  `tools/trailmap/runs/stowe-trace.json`.

Write the legend for each map from its printed key and a few zoomed crops
before running (the args carry it). Each reader writes `result_<n>.json`
naming every piece it sees (or LIFT / NOT_A_TRAIL / UNKNOWN / SPLIT) and
listing every printed label. Killington used the older
`prompts/1-name-lines.md` (roster already known); a new map uses
`0-new-map.md`.

```bash
python3 tools/trailmap/aggregate_readings.py --tiles work/tiles \
  --readings 'work/tiles/result_*.json' --roster src/data/resorts/killington/trails.ts \
  --polylines src/data/resorts/killington/linePolylines.json \
  --proposals src/data/resorts/killington/trailProposals.json --review-data work/review/data.json
```

Killington: 6 readers, 37 tiles, ~25 min, ~780k sub-agent tokens. Result: 82
trails at high confidence, 57 pieces flagged as not trails (building
outlines, icons, text), 37 names printed on the map but missing from the app's
list, and 92% of the real trail-line length named (automatic matching had
reached 53% coverage and ~40% correct names).

Spot-check a few proposals with `render_crops.py` before the human review.

**A resort with no trail list yet (Stowe):** use `prompts/0-new-map.md`,
which also records every printed label's symbol, glade icon and area, then
`seed_roster.py` builds `trails.ts` from those labels before
`aggregate_readings.py` runs. Pieces a reader reports as "SPLIT: A / B" are
cut with `split_pieces.py` (the names go in as a "certain" reading). Stowe:
6 readers over 25 tiles, ~15 min, ~620k tokens → 125 trails, 101 with a
unanimous line, 18 printed with no line (11 glades) pre-filled as label
markers for the reviewer to confirm. Watch for trail names that start with a
reader verdict word (LIFTLINE was once dropped as a LIFT).
Okemo: 6 readers over 33 tiles (one per column), ~1.5M tokens, ~69 min
because the runner ran two at a time → 128 trails, 108 with a unanimous
line, 9 printed with no line. Unlike Stowe, Okemo prints a symbol with every
glade (in a box with the tree icon), so read the key before assuming the
glade default; terrain parks print only an orange pill, so they get the
default (blue).
Sugarbush: 5 readers over 26 tiles, ~1.2M tokens, ~53 min → 138 trails:
110 on their lines, 27 glades ("wooded areas": tree icon, no line, no
symbol, so the black default; Sugarbush itself counts them as their own
category). The readers also caught what the extraction missed: Snowball is
drawn as a filled outline (`extract_pdf_vectors.py --outlined`), and three
pieces run past the next trail's symbol (SPLIT, cut with `split_pieces.py`).

**Check the symbols by a second method.** On a vector map,
`pdf_symbols.py --check labels.json --trails trails.ts` pulls every circle,
square and diamond out of the PDF's fills and lists the trails whose
difficulty has no matching symbol by its label (Okemo: 120/127; the other 7
print no symbol, or draw the circle differently). Then look at every
diamond trail on a zoomed crop: single vs double diamond is the easy
misread (Okemo: 29 single and 9 double, all as read). Sugarbush draws its
diamonds inside the outlined label glyphs, so `pdf_symbols.py` finds its
squares and circles but no diamonds: there the crop check is the only
second method (30 single and 8 double, all as read).

## Auto-accept the easy ones, trace the hard ones

What the Stowe review showed: all 101 unanimous proposals and all 11 glades
were accepted unchanged, while the reviewer's time went to (a) short trails
printed with a name but no line and (b) traverses and trails that share
pieces (Crossover, Jake's Ride), which they redrew by hand. So:

- **Auto-accept** (`aggregate_readings.py --labels labels.json`): unanimous
  proposals and glades printed with no line (marker at the label) are
  marked `auto`; the review page leaves them out of "Needs action" (they
  show under All as "auto") and `trails:apply` uses them as proposed.
- **Readers' own confidence counts.** Readers work by column, so most
  pieces are seen by one reader and are "unanimous" by default.
  `aggregate_readings.py` caps a trail at the best confidence its readers
  gave the winning name, so a lone "medium" or "low" goes to the trace pass
  and the reviewer instead of being auto-accepted (Okemo: 9 trails).
- **Trace pass** (`prompts/4-trace.md`, ~5 trails per reader) for trails
  with no line and for medium/low or split proposals; load the result with
  `traces_to_reviews.py` so the reviewer confirms instead of drawing.
  Stowe, blind vs. the reviewer's drawings (`score_traces.py`): 8/13 within
  25 px, ~3 min and ~200k tokens for 3 readers. It gets fall-line cuts and
  multi-piece runs right; the misses were two traverses traced down the
  fall line (prompt since fixed), one trail stopped early and one boundary
  between two names read differently.
  Re-run on the 5 misses after the prompt fix: the two traverses now run
  across the slope (Christiana recall 50% → 100%, West Smugglers 71% →
  93%), Stowe Derby goes further (48% → 71%); traces still run somewhat
  longer than the reviewer drew, and the Crossover / Jake's Ride boundary
  is read the same way (a naming call), so they stay pre-fills.
  Okemo (before its review): 5 readers, 22 trails (9 printed with no line,
  10 medium/low, both halves of a split, 2 boundary neighbours), ~980k
  tokens, ~42 min two at a time. One trail used only part of a piece
  (Turkey Shoot on 210): cut it with `split_pieces.py` before
  `traces_to_reviews.py`, which stores whole pieces. Three names turned out
  to be areas with no run (two carpet learning areas and a small park);
  they became label markers (`no-line` + `labelAt`) rather than invented
  lines.
  Okemo's review: only the 23 pre-filled trails needed action (the other
  105 were auto-accepted and nobody reopened them). 20 were saved as
  pre-filled; the reviewer extended Turkey Shoot up the curve it shares
  with Challenger, moved the Mountain Road / Lower Mountain Road boundary
  and redrew Fast Track's stretch along its label. Hover check 376/376.
- **Unnamed connectors:** short pieces the map prints no name for are
  checked on a crop and recorded in `linePolylines.json` `_unnamed`
  ({id: why}); the aggregator hides them on the review page instead of
  inventing names (Stowe: 5).
- The label's text direction does **not** give a trail's direction (Stowe:
  40-90° off the reviewer's lines); don't use it.
- `trails:apply` snaps a hand-drawn stretch onto a line piece no other
  trail uses when >= 90% of the piece lies within 15 px of the stroke, so
  hand-traced traverses end up on the exact line.

## Naming the pieces yourself (no readers)

From Whiteface on, the PDF gave the names as text or glyphs, and Claude named
every piece itself; Vail did the same with raster-detected pieces. On a PDF
map, `tools/trailmap/pdf_resort.py <id> build` does the auto-match and writes
the review-tile inputs (`names.json`: `id:name`, `~` a stretch, `?`
undecided); `pdf_resort.py <id> add "crop" 123=NAME` records a decision. The
loop:

1. **Auto-match** names to pieces from where the map prints them, preferring
   pieces of the symbol's colour:
   - a name printed along a piece (most of its glyph centres within ~7 pt of
     it) names that piece (Whiteface, Keystone);
   - a piece ending at a name's own symbol, or at the far end of its text and
     pointing along it, continues that trail (Winter Park, Breckenridge: their
     lines run into the names);
   - Vail draws the symbol on the line with the name beside it: a piece
     through the symbol, starting at it, or whose top end lies the way the
     text runs takes the name (`resorts/vail/build.py`);
   - then names spread along unlabelled continuations (an end that meets
     exactly one other piece of the same colour).
2. **Review tiles:** `grid_crop.py --pieces … --names … --symbols … --grid 0
   --zoom 1.5` in ~850x650 px boxes over the whole map, each piece tagged
   `id:name` and each undecided one `id?`. Settle doubtful pieces on closer
   crops: plain, and with the grid to read coordinates off.
3. **Record each decision as a point** on the piece, with a comment naming the
   crop that settled it (Vail: `add.py` writes `decisions.py`). Record what
   isn't a trail too, and why: icons, creek edges, a bus route, connectors the
   map prints no name for.
4. **One line, two trails:** cut the piece where the second trail starts
   (Vail `CUTS`; for a PDF map's pieces, `split_pieces.py`).
5. **Missing stretches:** read a few rough points off a grid crop and
   `snap_trace.py` puts them on the painted line; add the result as a traced
   piece.
6. Rebuild, then run the crop audit (below).

Vail: 550 pieces, about a third matched automatically, the rest settled on
about 30 review tiles and many closer crops, plus 67 traced stretches.

## Auditing on crops, or the human review page

From Sugarbush on, every resort skipped the review page at the owner's call: the
readers' labelling had held up on three maps, and the PDF maps after it needed no
readers at all. In its place Claude checks every overlay itself:

1. `overlay_audit.py --resort <id> [--panel <p>] --out <dir>`: one cell per
   trail, its overlay thick over the map, the others thin, its printed labels
   boxed. Look at every cell: the overlay should run along the trail's own line
   from its name or symbol to where the line ends, and nowhere else.
   `region_audit.py` over the whole map (e.g. `--grid 5x3 --zoom 1.3`) shows
   lines with no overlay at all.
2. `symbol_audit.py --mode off` and `--mode ends` with the named symbols. It
   lists every symbol that lies off its trail's overlay or at one of its ends.
   Each is either fine (the run starts or ends at its symbol) or a missing
   stub or stretch. On Vail it found 33 gaps after the region audit had
   passed: a short stub doesn't show at 1.3x.
3. `symbol_audit.py --mode diamonds`: every diamond on one sheet with its name
   and type, for the single-vs-double check.
4. Anything unclear on `grid_crop.py`; fix it with a decision or a traced
   stretch, rebuild, and look again.
5. The hover check, per panel on a multi-panel map (below). After an app
   change, also drive the UI in a browser (desktop and phone sizes).

The review page is still there for maps where the readers disagree, or when the
owner wants a person to confirm.

Publish `tools/trailmap/review/` (the page, `data.json`, and the map image as
`map.jpg`) as a Claude artifact with the `db` capability. The reviewer, per
trail: confirm the orange line; tap pieces to add/remove; **draw** stretches
the detector missed; or mark **No line** (glade: label only) or **Not on this
map**. Saving jumps to the next trail that needs action (undecided, skipped
or flagged). Decisions are stored in the page's `reviews` collection.

Export and apply:

```bash
# Claude: ArtifactData list reviews --out_dir work/reviews_export
npm run reviews:import -- work/reviews_export/reviews
npm run trails:apply
```

`trails:apply` also joins each trail's pieces into continuous lines: ends
closer than 40 source px always join; ends up to 250 px apart join when both
pieces point at each other (the gap an inline label leaves); an end that stops
just short of another piece, pointing at it (within 60°: not sideways onto a line running beside it), is extended to touch it (none of these across a gap in `gaps`); remaining gaps up to
400 px are bridged along the map's detected line network (a route no longer
than 1.6× the gap + 80 px), or straight if under 180 px. On Killington this
took 382 pieces to 142 lines, with only 2 trails left in separate parts.

`importReviews` keeps the newer decision per trail and maps the page's
`new-<slug>` ids to clean trail ids (`new-racer-s-edge` → `racers-edge`).

Killington: all 166 trails reviewed in ~35 min: 110 confirmed lines, 22 glades
with no line, 13 not on the map, 21 skipped (mostly upper/lower variants and
liftlines).

## Symbols, unplaced trails, and a second search

Re-run readers over the same tiles with `prompts/2-symbols-and-missing.md`:

- **Job A (symbols):** the circle / square / diamond / double diamond printed
  at each trail. This is the source of truth for difficulty — line color
  can't tell black from double-black, and the app's trail list was wrong for
  34 trails (e.g. Breakaway, Catwalk, Caper, Chute). **Check every proposed
  change on a zoomed crop of the symbol** before applying; all 34 held up.
  Leave trails whose symbol changes along the run (two labels, two symbols)
  at their listed difficulty.
- **Job B (unplaced trails):** where each trail without an overlay is printed,
  if anywhere. It found 2 glades (label, no line) and 2 "upper" sections.

Before removing anything from the list, run the **independent whole-map
search** (`prompts/3-whole-map-search.md`): 4 readers, ~8 names each, each
scanning the entire map. It confirmed 29 of 32 removals and recovered 3
trails printed as a second, unprefixed label — HOME STRETCH, SKYEBURST and
WILDFIRE each appear twice, each section starting at its own difficulty
symbol, which is how the map marks Lower Home Stretch, Upper Skyeburst and
Lower Wildfire. It also reported names the list spelled differently from the
map (Snowshed Crossover vs "Crossover"); rename to the printed name, keep ids.

Data cleanup rules we applied:
- **Duplicates** (same name twice in the list): check both on a crop; if they
  trace the same line, merge geometry into one and delete the other.
- **Upper/Lower splits:** a map section that starts at its own difficulty
  symbol under the same (or unprefixed) name is its own trail. Split the
  pieces at the junction where the second label's symbol sits.
- **Trail area/peak** for new trails: take the area of the nearest original
  trails (majority of 3). Region boxes and nearest-summit both misplaced
  mid-slope glades.
- **Glades:** "no line" + `labelAt` (the label position) → clickable marker.

Everything Claude changes gets `"by": "claude"` in `trailReviews.json` and is
flagged for recheck:

```bash
python3 tools/trailmap/refresh_review_data.py --review-data work/review/data.json \
  --roster src/data/resorts/killington/trails.ts --reviews src/data/resorts/killington/trailReviews.json \
  --page-ids work/page_ids.txt --recheck recheck.json
```

## Human recheck

The reviewer opens the page; "Needs action" lists only the flagged trails,
each pre-filled with Claude's geometry. Killington: 8 trails, then 6.

## Registering, applying and verifying

**Register the resort in the app.**
1. Put its map at `public/maps/<id>.jpg`. Save it as a JPEG at quality ~82;
   a 4,000–5,000 px wide map comes to 2–4 MB. Overlays are stored in percent,
   so a panel drawn at a large scale can be saved smaller (Vail's
   `images.py`).
2. List it in `src/resorts.ts`: `oneMap('<id>', '<Name>', ...)` with
   loaders for its `trails.ts` and `trailPaths.json`, or (several panels) a
   `load` that returns one `maps` entry per panel. Each resort's data becomes
   its own chunk, loaded when the resort is opened.
3. Nothing to add for offline use: the service worker's precache list and
   version are filled in by `vite build`, and maps are cached as they're
   viewed.
4. Its search terms: the state or province, and `also` for other places it should be found by (a second
   state, the lake: Heavenly's `['Nevada', 'Lake Tahoe']`).
5. An ad group in `marketing/google-ads/build.mjs` (`RESORT_ADS`), then `npm run ads:build` (the build stops
   without one).

Then:

```bash
tools/trailmap/resorts/<id>/regen.sh                       # or: npm run trails:apply -- --resort <id>
npx tsc -b && npx eslint . && npm test
tools/trailmap/hover_all.sh <id>                           # builds into work/dist-check, serves it, hovers, stops it
npm run build && (node tools/serve_dist.cjs dist 4199 > work/serve.log 2>&1 &)   # its own subshell
PLAYWRIGHT_PATH=$(npm root -g)/playwright node tools/app_check.cjs http://localhost:4199/ --resort <id>
```

(Stop a server you started by its PID: `pkill -f` can kill the shell running it.)

The hover check hovers 3 points along every line and each glade marker in the
real app. The map names the NEAREST trail to the pointer (the same test a tap
uses), not whichever trail is drawn on top: that took Killington from
344/361 to 359/361 and Stowe from 343/353 to 351/353. The remaining misses
are stretches two trails genuinely share (Great Eastern / Home Stretch,
Jake's Ride / Crossover), where either name is right. It checks rendering
against the reviewed geometry; it is not evidence the geometry is right (the
review or the crop audit is). It samples only three points on each trail's
longest segment, so it can't catch a missing stub or a wrong short piece.

Every resort after a change to shared app code (the map, `src/resorts.ts`):
`tools/trailmap/hover_all.sh` runs it for all of them; each should match its previous score (Part 3 has them).


## Several panels

A resort drawn on more than one map keeps one `trails.ts` and, per panel, `panels/<panel>/` with its own
`linePolylines`, `trailProposals`, `trailReviews` and `trailPaths`; the map is `public/maps/<resort>-<panel>.jpg`.
`trails:apply`, `hover_check.cjs` and the other `resortPaths()` scripts take `--panel <id>`; `pdf_resort.py` reads
every panel of a resort whose `resort.py` lists them (`PANELS`) and writes one trail list. The areas (`peaks`) are
the panels themselves where the panels are the resort's areas (Vail: give each trail its panel as its area), and
otherwise the resort's own areas (Whistler Blackcomb's mountains, Big Sky's three mountains, Heavenly's sides);
picking a trail in the list opens a panel that draws it. A trail's marker goes on the panel where its name is
printed, so `aggregate_readings.py` and `traces_to_reviews.py` get that panel's labels only, while
`seed_roster.py` gets all of them. A run drawn at the edge of another panel (Vail's Back Bowls roads along Blue
Sky's bottom edge) gets an overlay on both.

# Part 5. What we tried, and what it taught us

Seven attempts over six months on Killington, most on separate unmerged branches (the details in
`docs/killington.md`):

| attempt | method | outcome |
|---|---|---|
| Mar 2026 | Sweepline tracing + AI-read label positions + Hungarian matching | Claimed 114/115 matched, but keyed on the wrong colors (pink/yellow) |
| Mar–Apr 2026 | Python OpenCV: HSV + heuristic scoring, SAM 2, easyocr | 90%+ on self-defined pixel metrics; naming never ran (needed an API key); OCR 17% |
| Jun 2026 | Snow-surface detector (v1) | F1 92.7% for "is this snow" — the wrong question; trails are lines |
| Jul 2026 | Line detector (v2) + rotation-aware tesseract OCR + nearest-label assignment | 97% F1 on line pixels, 125 labels read, but only **~40% of trails on the right line** when audited |
| Sep 2026 | Tile reading by parallel AI readers + human review page | 110/166 trails confirmed in the first review; 92% of line length named |
| Sep 2026 | Symbol reading + unplaced-trail search + whole-map search | 34 difficulty fixes, 36 map trails added, 29 stale entries removed, 3 recovered |
| Sep 2026 | Import, splits, printed names, hover check | 135 trails, all clickable; 342/361 hover points correct |

Lessons:
- **Measure the actual goal.** Every early attempt optimized a proxy it
  defined itself (pixel precision/recall, coverage, label count) and hit 90%+
  while the user-visible result — the right name on the right line — sat near
  40%. Audit names on zoomed crops, per trail, with a random sample.
- **Avoid circular checks.** An early "26/30 hover" test hovered on whichever
  line had been assigned, so a wrong line still passed.
- **Naming is a reading task, not a CV task.** Labels sit between parallel
  lines, trails change color, glades have no line, names repeat on sections.
  Numbered-tile reading by a vision model handled these; heuristics didn't.
- **Keep a human in the loop, but only where it pays.** Proposals made the
  review ~15 s per trail; the reviewer's decisions outrank every automatic
  source and double as ground truth.
- **Use two independent methods before deleting data** (area-split readers,
  then per-name whole-map scans).
- **The printed symbol is the difficulty.** Line color can't separate black
  from double-black; the app's list was wrong for 34 trails.
- **Write down what you learn in `CLAUDE.md` and merge to `main`.** Earlier
  sessions each restarted from scratch because nothing was merged.

## Scaling to many maps

In rough order of payoff:

1. **One data folder per resort** — done: `src/data/resorts/<id>/`
   (`trails.ts`, `linePolylines.json`, `trailProposals.json`,
   `trailReviews.json`, `trailPaths.json`), map at `public/maps/<id>.jpg`,
   registered in `src/resorts.ts`. `tracePolylines`, `trails:apply`,
   `reviews:import` and `hover_check.cjs` take `--resort <id>` (and
   `--panel <id>` for a map in several panels, kept in `panels/<panel>/`);
   the image size comes from the map file. Still to do: a `legend.json` per
   map.
2. **One label-to-piece matcher for PDF maps** — done from Hunter Mountain
   on: `tools/trailmap/pdf_resort.py` takes `pdf_labels.py`'s or
   `pdf_glyphs.py`'s labels (one format) and a resort folder (`resort.py`,
   `decisions.py`) and runs the whole pipeline. Whiteface, Winter Park,
   Breckenridge, Copper Mountain and Keystone keep their own scripts (in their
   folders, rebuilt byte for byte), all but Whiteface's with their decisions as
   points (`piece_points.py`), which survive a re-export.
3. **A per-map legend file** (trail colors, lift color, boundary, highlight
   bands, symbols, text styles) feeding both the detector's color gates and
   the reader prompts.
4. **Run the readers from a script** (`ANTHROPIC_API_KEY` + the prompt
   templates, images attached) instead of an interactive Claude session, so a
   new map is one command. Keep the vote aggregation as is.
5. **Start the trail list from the map, not from memory** — done since
   Stowe: `seed_roster.py` builds `trails.ts` from the printed names and
   symbols (most of Killington's list corrections came from a list written
   before looking at the map).
6. **Auto-accept only unanimous, high-confidence proposals** — done since
   Stowe (`aggregate_readings.py`, Part 4, "Auto-accept the easy ones"). Still open: also require the
   pieces' colour to match the printed symbol.
7. **Skip OCR** for new maps — done: the readers, and on PDF maps the text
   and glyphs themselves, superseded it.
8. **Reuse the review page** as a template artifact per resort, and ask the
   resort for vector sources — a layered PDF removes most of the extraction and naming (Part 1, steps 5-6).
