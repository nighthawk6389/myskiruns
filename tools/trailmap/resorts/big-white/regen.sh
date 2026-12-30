#!/bin/bash
# Big White: rebuild the app data (src/data/resorts/big-white/) from the resort's 2026-27 trail map PDF, the
# map's reading (resort.py, letters.json, report.json) and the naming decisions (decisions.py). Run from anywhere;
# working files go to $BIG_WHITE_WORK (default work/big-white, git-ignored).
#
#   tools/trailmap/resorts/big-white/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/big-white/regen.sh   # also rewrite public/maps/big-white.jpg
#   FORCE=1 ...                                            # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export BIG_WHITE_WORK=${BIG_WHITE_WORK:-$PWD/work/big-white}; W=$BIG_WHITE_WORK
mkdir -p "$W"

# 1. the source: the alpine trail map PDF linked from bigwhite.com's maps page (plain curl; skimap.org 45482 is the same)
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.pdf" \
  https://www.bigwhite.com/sites/default/files/inline-files/BWSR-Alpine-Trail-Map-2026-27-WEB.pdf

# the file this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" 860e8748336d7f5736c501e8a0b7026c261a0df6071492eeb3da243fac1c35a3  # 4320342 bytes

# 2. the map image, the line pieces, names and symbols (prepare.py)
python3 $T/resorts/big-white/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/big-white.jpg', quality=78, optimize=True, progressive=True)"
fi

# 3. name every piece, then the trail list, proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py big-white
