#!/bin/bash
# Lake Louise: rebuild the app data (src/data/resorts/lake-louise/: one trail list, and per map panel in
# panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's two 2025-26 trail map images and the
# maps' reading (resort.py, names.py, runs.json, panels/<panel>/resort.py and decisions.py). Run from anywhere;
# working files go to $LAKE_LOUISE_WORK (default work/lake-louise, git-ignored).
#
#   tools/trailmap/resorts/lake-louise/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/lake-louise/regen.sh   # also rewrite public/maps/lake-louise-*.jpg
#   FORCE=1 ...                                             # go on although an image's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export LAKE_LOUISE_WORK=${LAKE_LOUISE_WORK:-$PWD/work/lake-louise}; W=$LAKE_LOUISE_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the two images www.skilouise.com's status page links (skimap.org's maps 37301, 37302)
U=https://www.skilouise.com/wp-content/uploads/2025/12
[ -f "$W/front.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/front.jpg" "$U/llsr-front-side-and-larch-trail-map-25-26-v1.jpg"
[ -f "$W/back.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/back.jpg" "$U/llsr-backside-trail-map-25-26-v1.jpg"

# the file this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/front.jpg" 461c2cccade67a4e01c063d66af8a49d95eff7bdf760a342e5a7eee6c308d07d  # 774315 bytes
check "$W/back.jpg" d379968d558887b86d356f9fc1c36b690707dbf5a117f1262468d55bbe2900f8  # 679404 bytes

# 2. per panel: the map image, the lines read on it (routed along the drawn ones) and the names (prepare.py)
python3 $T/resorts/lake-louise/prepare.py
if [ -n "$IMAGES" ]; then
  for p in front-side back-side; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/lake-louise-$p.jpg', quality=90, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py lake-louise
