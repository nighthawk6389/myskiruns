#!/bin/bash
# Beaver Creek: rebuild the app data (src/data/resorts/beaver-creek/) from the resort's 2026-27
# trail map PDF, the map's reading (resort.py, letters.json, report.json) and the naming decisions (decisions.py).
# Run from anywhere; working files go to $BEAVER_CREEK_WORK (default work/beaver-creek, git-ignored).
#
#   tools/trailmap/resorts/beaver-creek/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/beaver-creek/regen.sh   # also rewrite public/maps/beaver-creek.jpg
#   FORCE=1 ...                                             # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export BEAVER_CREEK_WORK=${BEAVER_CREEK_WORK:-$PWD/work/beaver-creek}; W=$BEAVER_CREEK_WORK
mkdir -p "$W"

# 1. the source (beavercreek.com needs a browser: fetch_pdf.cjs; skimap.org map 49310 is the same file)
PDF=$W/beavercreek_2026-27.pdf
[ -f "$PDF" ] || node $T/fetch_pdf.cjs \
  https://www.beavercreek.com/the-mountain/about-the-mountain/trail-map.aspx \
  'https://www.beavercreek.com/-/aemasset/digital-experience-assets-library/destination-resorts/beaver-creek/mountain-operations/winter-2026-2027/20261110_BC_winter-trail_map_001.pdf' \
  "$PDF"

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are
# checked (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$PDF" 715184afc692dab757910f172fe75cae69dcbd12e498219bdf3547cda5ad05a0

# 2. the map image (the page rendered above its partners' band), the line pieces, names and symbols (prepare.py)
python3 -I $T/resorts/beaver-creek/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.MAX_IMAGE_PIXELS = None; Image.open('$W/map.png').convert('RGB').save('public/maps/beaver-creek.jpg', quality=82, optimize=True, progressive=True)"
fi

# 3. name every piece, then the trail list, proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py beaver-creek
