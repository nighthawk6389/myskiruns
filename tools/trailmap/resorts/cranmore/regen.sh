#!/bin/bash
# Cranmore (New Hampshire): rebuild the app data (src/data/resorts/cranmore/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from its 2026-27 trail map and its reading (lines.py, names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $CRANMORE_WORK (default work/cranmore, git-ignored).
#
#   tools/trailmap/resorts/cranmore/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/cranmore/regen.sh   # also rewrite public/maps/cranmore.jpg
#   FORCE=1 ...                                            # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export CRANMORE_WORK=${CRANMORE_WORK:-$PWD/work/cranmore}; W=$CRANMORE_WORK
mkdir -p "$W"

# 1. the source: this season's image, the one on https://cranmore.com/trail-map (plain curl); https://skimap.org/skimaps/view/49286
# is the same file
[ -f "$W/map-2627.png" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map-2627.png" \
  https://cranmore.com/assets/images/Winter/2627_Cranmore_TrailMapGuide_digital2-1.png

# the file this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map-2627.png" 78aa9411cc174ea8ad3646fbe203565100decfd5247e91e7b065aefd1487bf79  # 3943076 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/cranmore/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').save('public/maps/cranmore.jpg', quality=92, subsampling=0, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py cranmore
