#!/bin/bash
# Mt. Hood Skibowl (Oregon): rebuild the app data (src/data/resorts/skibowl/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its trail map and its reading (lines.py, names.py, resort.py, decisions.py). Run from anywhere;
# working files go to $SKIBOWL_WORK (default work/skibowl, git-ignored).
#
#   tools/trailmap/resorts/skibowl/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/skibowl/regen.sh   # also rewrite public/maps/skibowl.jpg
#   FORCE=1 ...                                          # go on although the image's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export SKIBOWL_WORK=${SKIBOWL_WORK:-$PWD/work/skibowl}; W=$SKIBOWL_WORK
mkdir -p "$W"

# 1. the source: the full-size picture behind the one on https://skibowl.com/about-winter/trail-map/ (which is 2560 px wide, "-scaled",
# as is skimap.org's copy, map 49257)
[ -f "$W/full.png" ] || curl -sSfL \
  -o "$W/full.png" 'https://skibowl.com/wp-content/uploads/2026/11/4x8-Trail-Map-26_27-WEB-ONLY.png'

# the file this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/full.png" f148ee7c84639eaf593682b9e4eb6df4577deb885d30fd7aea1ba68f1064e367  # 27881245 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/skibowl/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').save('public/maps/skibowl.jpg', quality=90, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py skibowl
