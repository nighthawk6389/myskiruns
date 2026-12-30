#!/bin/bash
# SilverStar: rebuild the app data (src/data/resorts/silverstar/: one trail list, and per map panel in panels/<panel>/
# its pieces, proposals, reviews and overlays) from the resort's 2025-26 trail map PDF, its trail report (report.json)
# and the map's reading (resort.py, names.py, panels/<panel>/resort.py and decisions.py). Run from anywhere; working
# files go to $SILVERSTAR_WORK (default work/silverstar, git-ignored).
#
#   tools/trailmap/resorts/silverstar/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/silverstar/regen.sh   # also rewrite public/maps/silverstar-*.jpg
#   FORCE=1 ...                                           # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export SILVERSTAR_WORK=${SILVERSTAR_WORK:-$PWD/work/silverstar}; W=$SILVERSTAR_WORK
mkdir -p "$W"

# 1. the source (plain curl): the PDF skisilverstar.com's winter maps page links as its alpine winter map (skimap.org's
# map 36748)
U=https://cms.skisilverstar.com/sites/default/files/2025-10/25-26%20Web%20Map%20V2.pdf
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.pdf" "$U"

# the file this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" ed2827b047a135706cc575069162ac34a5a79b5360f8f97998726aaafb3cf53c  # 5835446 bytes

# 2. per panel: the map image, the lines read on it (routed along the drawn ones) and the names (prepare.py)
python3 $T/resorts/silverstar/prepare.py
if [ -n "$IMAGES" ]; then
  for p in front-side back-side alder-point; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/silverstar-$p.jpg', quality=88, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py silverstar
