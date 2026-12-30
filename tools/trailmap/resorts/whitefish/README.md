# Whitefish Mountain Resort: rebuild

Whitefish's 2026-27 trail maps are a PDF per side on skimap.org (49291 the Front Side, 49292 the North Side, 49293
Hellroaring Basin; 520 MB in all): James Niehues's paintings under vectors, each run one stroke in its colour drawn on
whole under its name. `prepare.py` takes the lines, the names and the symbols from them;
`tools/trailmap/pdf_resort.py` names each line. Its source, the quirks of its map and how it was checked are in
[docs/trail-map-playbook.md, "Whitefish Mountain"](../../../../docs/trail-map-playbook.md#whitefish-mountain).

```bash
tools/trailmap/resorts/whitefish/regen.sh            # rebuild src/data/resorts/whitefish/
IMAGES=1 tools/trailmap/resorts/whitefish/regen.sh   # also its map images, public/maps/whitefish-<panel>.jpg
FORCE=1 tools/trailmap/resorts/whitefish/regen.sh    # on a source whose SHA-256 differs (a new edition: the playbook, "A new season's map")
```

A person's reviews in `panels/<panel>/trailReviews.json` (in `src/data/resorts/whitefish/`) are kept; Claude's
(`"by": "claude"`) are rebuilt, keeping their timestamps when nothing changed. Never edit the generated files: change
a panel's `resort.py` or `decisions.py` and re-run.

| file | what it is |
|---|---|
| `regen.sh` | the whole rebuild: downloads the three PDFs into `work/whitefish/` (git-ignored), extracts them, writes `src/data/resorts/whitefish/` byte for byte |
| `prepare.py` | each panel's image, line pieces (by colour and width), names (the coloured copy of each) and symbols |
| `resort.py` | the panels, the areas, the report's names and sides, names on two lines, the renames to the report's names, the parks |
| `panels/<panel>/resort.py` | the panel's crop and scale, its reaches, the names drawn as outlines (`EXTRA`) and their symbols (`SYMBOL_OF`) |
| `panels/<panel>/decisions.py` | the pieces no name lies on, and the lines carrying two runs, settled on crops |
| `report.json` | the trail report: the snow report page's runs by lift (`snow_report.py`) |
| `snow_report.py` | reads that page into `report.json` |
| `header.txt` | the comment at the top of `trails.ts` |

The checks (not part of the rebuild):

```bash
python3 tools/trailmap/reports/compare.py --resort whitefish
for p in front-side north-side hellroaring; do
  D=src/data/resorts/whitefish
  python3 tools/trailmap/symbol_audit.py --symbols work/whitefish/$p/named_syms.json --paths $D/panels/$p/trailPaths.json \
    --trails $D/trails.ts --image work/whitefish/$p/map.png --out work/whitefish/audit/$p --mode off
  python3 tools/trailmap/overlay_audit.py --resort whitefish --panel $p --out work/whitefish/audit/$p --per 6 --no-labels
done
python3 tools/trailmap/osm_check.py fetch whitefish --bbox 48.44,-114.42,48.53,-114.28   # which run a link is
python3 tools/trailmap/osm_check.py topo whitefish "Expressway" "Minnow Park"
```

The report (plain curl; out of season every run is listed, closed):

```bash
curl -sSL -A 'Mozilla/5.0' -o work/whitefish/report/snowreport.html https://skiwhitefish.com/snowreport/
python3 -I tools/trailmap/resorts/whitefish/snow_report.py work/whitefish/report/snowreport.html --source "..." \
  --out tools/trailmap/resorts/whitefish/report.json
```
