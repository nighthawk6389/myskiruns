#!/bin/bash
# Sunrise Park (Arizona): rebuild the app data (src/data/resorts/sunrise-park/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its trail map and its reading (lines.py, names.py, resort.py, decisions.py). Run from anywhere; working files
# go to $SUNRISE_PARK_WORK (default work/sunrise-park, git-ignored).
#
#   tools/trailmap/resorts/sunrise-park/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/sunrise-park/regen.sh   # also rewrite public/maps/sunrise-park.jpg
#   FORCE=1 ...                                          # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export SUNRISE_PARK_WORK=${SUNRISE_PARK_WORK:-$PWD/work/sunrise-park}; W=$SUNRISE_PARK_WORK
mkdir -p "$W"

# 1. the source: the map from the resort's own site (https://sunrise.ski/winter/trails-and-camera/), a JPEG; skimap.org has the same file (its map 30558)
[ -f "$W/map.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.jpg" https://sunrise.ski/wp-content/uploads/2024/11/Trail-Map-Sunrise-Park-Resort-2024-25-VistaMap.jpg

# the file this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.jpg" 6234880551eac3540215baee45a8dd9625e213f49446913ff37086bebf66f38a  # 1828340 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/sunrise-park/prepare.py
if [ -n "$IMAGES" ]; then
  cp "$W/map.jpg" public/maps/sunrise-park.jpg  # the JPEG as it is (no second compression)
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py sunrise-park
