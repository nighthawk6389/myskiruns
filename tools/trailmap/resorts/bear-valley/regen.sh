#!/bin/bash
# Bear Valley (California): rebuild the app data (src/data/resorts/bear-valley/: one trail list, and per map panel in
# panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's 2025-26 trail map PDF and its reading
# (resort.py, names.py, panels/<panel>/resort.py and decisions.py). Run from anywhere; working files go to
# $BEAR_VALLEY_WORK (default work/bear-valley, git-ignored).
#
#   tools/trailmap/resorts/bear-valley/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/bear-valley/regen.sh   # also rewrite public/maps/bear-valley-*.jpg
#   FORCE=1 ...                                            # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export BEAR_VALLEY_WORK=${BEAR_VALLEY_WORK:-$PWD/work/bear-valley}; W=$BEAR_VALLEY_WORK
mkdir -p "$W"

# 1. the source (plain curl): the 2025-26 PDF https://www.bearvalley.com/trail-map links ("BearValley_MAP_25-26_LARGE_PRINT")
U=https://www.bearvalley.com/_files/ugd/93e5c3_52b21f7febd941d2a9ffc9fe51275f87.pdf
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.pdf" "$U"

# the file this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" 56a6bd3fd615f43304b4acba69e8e4dc0762f88f0d4b39b2eba2175afd1a4c0f  # 6929976 bytes

# 2. per panel: the map image, the lines read on it (routed along the drawn ones) and the names (prepare.py)
python3 $T/resorts/bear-valley/prepare.py
if [ -n "$IMAGES" ]; then
  for p in mountain village; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/bear-valley-$p.jpg', quality=93, subsampling=0, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py bear-valley
