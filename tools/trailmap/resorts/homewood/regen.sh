#!/bin/bash
# Homewood (California): rebuild the app data (src/data/resorts/homewood/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its trail map, the 2017 one's PDF and its reading (lines.py, names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $HOMEWOOD_WORK (default work/homewood, git-ignored).
#
#   tools/trailmap/resorts/homewood/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/homewood/regen.sh   # also rewrite public/maps/homewood.jpg
#   FORCE=1 ...                                          # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export HOMEWOOD_WORK=${HOMEWOOD_WORK:-$PWD/work/homewood}; W=$HOMEWOOD_WORK
mkdir -p "$W"

# 1. the sources, both from https://skimap.org/skiareas/view/545 (plain curl): this season's map, a JPEG (its map 51081; the resort's own site
# turns scripts away), and the 2017 one's PDF (16193), whose lines are strokes
[ -f "$W/map_2026-27.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map_2026-27.jpg" https://skimap.org/skimaps/view/51081
[ -f "$W/map_2017.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map_2017.pdf" https://skimap.org/skimaps/view/16193

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map_2026-27.jpg" 6f888f0bc86bc1b21f33608cba52611524138002ef457645fe33e3af186757be  # 3361521 bytes
check "$W/map_2017.pdf" 1d668d4bd79d2161b0b7d7ff737d7ba2d43b262c1c3b7d73f6dc6bb6b8e8a808  # 6568484 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/homewood/prepare.py
if [ -n "$IMAGES" ]; then
  cp "$W/map_2026-27.jpg" public/maps/homewood.jpg  # the JPEG as it is (no second compression)
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py homewood
