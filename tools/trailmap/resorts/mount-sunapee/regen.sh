#!/bin/bash
# Mount Sunapee (New Hampshire): rebuild the app data (src/data/resorts/mount-sunapee/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its 2025-26 trail map and its reading (names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $MOUNT_SUNAPEE_WORK (default work/mount-sunapee, git-ignored).
#
#   tools/trailmap/resorts/mount-sunapee/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/mount-sunapee/regen.sh   # also rewrite public/maps/mount-sunapee.jpg
#   FORCE=1 ...                                                 # go on although the source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export MOUNT_SUNAPEE_WORK=${MOUNT_SUNAPEE_WORK:-$PWD/work/mount-sunapee}; W=$MOUNT_SUNAPEE_WORK
mkdir -p "$W"

# 1. the source: the picture on https://www.mountsunapee.com/the-mountain/about-the-mountain/trail-maps.aspx (the page itself needs a
# browser), from Vail Resorts' image server at its full size (plain curl)
[ -f "$W/scene7.png" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/scene7.png" \
  'https://scene7.vailresorts.com/is/image/vailresorts/20251226_MS_winter-trail_map_001?fmt=png-alpha&wid=3075&qlt=100'

# the file this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/scene7.png" 0315c955b3dc30f94b2090a7d63b820553cfc6ada6e8afb0c4b3d81d9dd38b55  # 9935157 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/mount-sunapee/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').save('public/maps/mount-sunapee.jpg', quality=90, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py mount-sunapee
