#!/bin/bash
# Grand Targhee: rebuild the app data (src/data/resorts/grand-targhee/) from the resort's 2026-27 trail map PDF, its
# trail report (report.json), the map's reading (resort.py, letters.json) and the naming decisions (decisions.py). Run from anywhere; working
# files go to $GRAND_TARGHEE_WORK (default work/grand-targhee, git-ignored).
#
#   tools/trailmap/resorts/grand-targhee/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/grand-targhee/regen.sh   # also rewrite public/maps/grand-targhee.jpg
#   FORCE=1 ...                                                # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export GRAND_TARGHEE_WORK=${GRAND_TARGHEE_WORK:-$PWD/work/grand-targhee}; W=$GRAND_TARGHEE_WORK
mkdir -p "$W"

# 1. the source (plain curl): the winter trail map PDF grandtarghee.com's trail-maps page links
[ -f "$W/targhee_2026-27.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/targhee_2026-27.pdf" \
  'https://www.grandtarghee.com/sites/default/files/2026-10/GRAND%20TARGHEE-01.1%2009242026forWEB_0.pdf'

# the file this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/targhee_2026-27.pdf" 1016f8e8aa8f0d0caf96741dee6d619d830d975a6060c613d298473bf12ced30  # 9864182 bytes

# 2. the map image, the line pieces, the names and the symbols (prepare.py)
python3 $T/resorts/grand-targhee/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/grand-targhee.jpg', quality=82, optimize=True, progressive=True)"
fi

# 3. name every piece, then the trail list, proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py grand-targhee
