#!/bin/bash
# Silver Mountain Resort (Idaho): rebuild the app data (src/data/resorts/silver-mountain/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its trail map and its reading (lines.py, names.py, resort.py, decisions.py). Run from anywhere;
# working files go to $SILVER_MOUNTAIN_WORK (default work/silver-mountain, git-ignored).
#
#   tools/trailmap/resorts/silver-mountain/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/silver-mountain/regen.sh   # also rewrite public/maps/silver-mountain.jpg
#   FORCE=1 ...                                                 # go on although the image's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export SILVER_MOUNTAIN_WORK=${SILVER_MOUNTAIN_WORK:-$PWD/work/silver-mountain}; W=$SILVER_MOUNTAIN_WORK
mkdir -p "$W"

# 1. the source: the picture on https://silvermt.com/trail-map/ (skimap.org's 49306 is the same file; there is no larger one)
[ -f "$W/full.webp" ] || curl -sSfL -o "$W/full.webp" 'https://silvermt.com/wp-content/uploads/trail-map-2026.webp'

# the file this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/full.webp" 98eff9b970abc9b1f2133114c8ac573f2a0c8cce958ff6fd9c3b5801d36094bd  # 461040 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/silver-mountain/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').save('public/maps/silver-mountain.jpg', quality=92, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py silver-mountain
