#!/bin/bash
# Killington: rebuild the app data (src/data/resorts/killington/) from the resort's 2026-27 trail map PDF, its status
# page (report.json), the map's reading (resort.py, letters.json), the naming decisions (decisions.py, reviewed.json) and
# a person's review of last season's map (review.json, carried over by carry_review.py). Run from anywhere; working
# files go to $KILLINGTON_WORK (default work/killington, git-ignored).
#
#   tools/trailmap/resorts/killington/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/killington/regen.sh   # also rewrite public/maps/killington.jpg
#   FORCE=1 ...                                           # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews of this map in trailReviews.json are kept; last season's are laid on this map's lines again, and
# Claude's ("by": "claude") are rebuilt, keeping their timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export KILLINGTON_WORK=${KILLINGTON_WORK:-$PWD/work/killington}; W=$KILLINGTON_WORK
mkdir -p "$W"

# 1. the source (plain curl): the resort's PDF as skimap.org keeps it (map 46352)
[ -f "$W/killington_2026-27.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/killington_2026-27.pdf" \
  'https://skimap.org/skimaps/view/46352'

# the file this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/killington_2026-27.pdf" 549ed9d8a9778fea6ed9803aaf455015386a16a7eadaf7d31fe80e7687ea673e  # 15385874 bytes

# 2. the map image, the line pieces, the names and the symbols (prepare.py)
python3 $T/resorts/killington/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.MAX_IMAGE_PIXELS = None; Image.open('$W/map.png').convert('RGB').save('public/maps/killington.jpg', quality=82, optimize=True, progressive=True)"
fi

# 3. name every piece, then the trail list, proposals, Claude's reviews and the overlays; last, the person's reviews
python3 $T/carry_review.py clear killington
python3 $T/pdf_resort.py killington
python3 $T/carry_review.py apply killington
