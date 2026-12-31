#!/bin/bash
# Sunlight Mountain Resort (Colorado): rebuild the app data (src/data/resorts/sunlight/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its trail map and its reading (lines.py, names.py, resort.py, decisions.py). Run from anywhere;
# working files go to $SUNLIGHT_WORK (default work/sunlight, git-ignored).
#
#   tools/trailmap/resorts/sunlight/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/sunlight/regen.sh   # also rewrite public/maps/sunlight.jpg
#   FORCE=1 ...                                          # go on although the image's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export SUNLIGHT_WORK=${SUNLIGHT_WORK:-$PWD/work/sunlight}; W=$SUNLIGHT_WORK
mkdir -p "$W"

# 1. the source: the full-size image behind the one on https://sunlightmtn.com/explore/trail-maps/ (which is 2560 px wide, "-scaled")
[ -f "$W/map.jpg" ] || curl -sSfL \
  -o "$W/map.jpg" 'https://sunlightmtn.com/wp-content/uploads/2025/10/sunlight_trailmap_24-25_v2-min.jpg'

# the file this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.jpg" 873d4baee20d7ac54738153fd6f1ba1b0d15bb5a069f613dda40531d3f0116b9  # 599009 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/sunlight/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').save('public/maps/sunlight.jpg', quality=90, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py sunlight
