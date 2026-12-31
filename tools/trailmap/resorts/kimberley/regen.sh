#!/bin/bash
# Kimberley: rebuild the app data (src/data/resorts/kimberley/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from the resort's trail map PDF (its runs' lines, numbers and symbols), the 2018 PDF of the same artwork
# (its sharper painting), the map's reading (letters.json, resort.py), the naming decisions (decisions.py) and the resort's
# grooming report (report.json, by tools/trailmap/reports/rcr_grooming_pdf.py). Run from anywhere; working files go to
# $KIMBERLEY_WORK (default work/kimberley, git-ignored).
#
#   tools/trailmap/resorts/kimberley/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/kimberley/regen.sh   # also rewrite public/maps/kimberley.jpg
#   FORCE=1 ...                                          # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export KIMBERLEY_WORK=${KIMBERLEY_WORK:-$PWD/work/kimberley}; W=$KIMBERLEY_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the PDF skikimberley.com's resort-map page links (made in June 2023), and the 2018 one
# (skimap.org), whose copy of the painting is sharper
get() { [ -f "$W/$1" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$1" "$2"; }
get map_2023.pdf https://skikimberley.com/wp-content/uploads/2024/04/Kimberley-Trail-Map-23-inside-production.pdf
get map_2018.pdf https://skimap.org/skimaps/view/16307

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the files this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map_2023.pdf" d6888d9d5f4a655861590d2e3d70718d6ad58532bc355ec9908f98af380bdec4  # 1700879 bytes
check "$W/map_2018.pdf" a3b2d84493c22243c2367de70c444a948bfe9bae9ccc2239fc5efd8509d2fc99  # 2972724 bytes

# 2. the map image, the runs' lines, the numbers and their symbols (prepare.py)
python3 $T/resorts/kimberley/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/kimberley.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py kimberley
