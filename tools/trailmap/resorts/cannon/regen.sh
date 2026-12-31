#!/bin/bash
# Cannon Mountain (New Hampshire): rebuild the app data (src/data/resorts/cannon/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from its 2025-26 trail map image and its reading (lines.py, names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $CANNON_WORK (default work/cannon, git-ignored).
#
#   tools/trailmap/resorts/cannon/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/cannon/regen.sh   # also rewrite public/maps/cannon.jpg
#   FORCE=1 ...                                            # go on although the image's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export CANNON_WORK=${CANNON_WORK:-$PWD/work/cannon}; W=$CANNON_WORK
mkdir -p "$W"

# 1. the source, linked from https://www.cannonmt.com/trail-map (plain curl)
[ -f "$W/map.jpg" ] || curl -sSfL -A 'Mozilla/5.0' \
  -o "$W/map.jpg" 'https://admin.cannonmt.com/publicFiles/documents/2526_Cannon_TrailMap_Digital.jpg'

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.jpg" b27fc841fd8e3b1ba70cbf4edbc9810d9f03c505a96acad88738a88b84be3f00  # 1415355 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/cannon/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').save('public/maps/cannon.jpg', quality=90, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py cannon
