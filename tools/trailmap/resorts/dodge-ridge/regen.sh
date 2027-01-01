#!/bin/bash
# Dodge Ridge (California): rebuild the app data (src/data/resorts/dodge-ridge/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from its 2026-27 trail map and its reading (names.py, resort.py, decisions.py). Run from anywhere; working files go to
# $DODGE_RIDGE_WORK (default work/dodge-ridge, git-ignored).
#
#   tools/trailmap/resorts/dodge-ridge/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/dodge-ridge/regen.sh   # also rewrite public/maps/dodge-ridge.jpg
#   FORCE=1 ...                                              # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export DODGE_RIDGE_WORK=${DODGE_RIDGE_WORK:-$PWD/work/dodge-ridge}; W=$DODGE_RIDGE_WORK
mkdir -p "$W"

# 1. the sources: this season's map, the picture under the interactive trail map on https://dodgeridge.com/trail-maps/
# (https://app.calipassresorts.com/embed/DR/map?lists=false), and the same painting's sharp copy, skimap.org's map 25430 (2023)
[ -f "$W/map_now.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map_now.jpg" \
  'https://app.calipassresorts.com/embed/maps/DR-trail-map-painted.jpg'
[ -f "$W/map_2023.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map_2023.jpg" 'https://skimap.org/skimaps/view/25430'

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map_now.jpg" 1b19fb76f743e69c27beb0f5313a1930a835224bbe1b16bd6bc21128f1fa743e  # 941982 bytes
check "$W/map_2023.jpg" ed5f3438e1e9f460c76f0e9b89f4bf2abaa2cda8f2a6d74916a06856a8acfea8  # 11960702 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/dodge-ridge/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').save('public/maps/dodge-ridge.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py dodge-ridge
