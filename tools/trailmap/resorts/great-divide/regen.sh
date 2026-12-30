#!/bin/bash
# Great Divide: rebuild the app data (src/data/resorts/great-divide/) from the resort's 2026-27 trail map image and the
# map's reading (resort.py, names.py, decisions.py). Run from anywhere; working files go to $GREAT_DIVIDE_WORK (default
# work/great-divide, git-ignored).
#
#   tools/trailmap/resorts/great-divide/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/great-divide/regen.sh   # also rewrite public/maps/great-divide.jpg
#   FORCE=1 ...                                             # go on although the image's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export GREAT_DIVIDE_WORK=${GREAT_DIVIDE_WORK:-$PWD/work/great-divide}; W=$GREAT_DIVIDE_WORK
mkdir -p "$W"

# 1. the source (plain curl): the image skigd.com/trail-map shows
[ -f "$W/map_2026-27.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map_2026-27.jpg" \
  https://framerusercontent.com/images/kEqK6KM0Xz61eNwBcMJ4gpb4jGY.jpg

# the file this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map_2026-27.jpg" fee0cf127618e5c691698a8a83e07726d8569ee0f0ae01ef278cc746cf749c62  # 2344858 bytes

# 2. the map image, the lines read on it (routed along the drawn ones) and the names (prepare.py)
python3 $T/resorts/great-divide/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/great-divide.jpg', quality=82, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py great-divide
