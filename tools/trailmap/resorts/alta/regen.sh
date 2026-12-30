#!/bin/bash
# Alta: rebuild the app data (src/data/resorts/alta/) from the resort's 2026-27 trail map PDF, the map's reading
# (resort.py, letters.json, report.json) and the naming decisions (decisions.py). Run from anywhere; working files go
# to $ALTA_WORK (default work/alta, git-ignored).
#
#   tools/trailmap/resorts/alta/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/alta/regen.sh   # also rewrite public/maps/alta.jpg
#   FORCE=1 ...                                     # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export ALTA_WORK=${ALTA_WORK:-$PWD/work/alta}; W=$ALTA_WORK
mkdir -p "$W"

# 1. the source (plain curl): the winter trail map PDF alta.com's plan-your-trip page links (its image CDN)
[ -f "$W/alta_2026-27.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/alta_2026-27.pdf" \
  https://res.cloudinary.com/altaskiarea/image/upload/v1793054038/resources/Maps/26_27_Alta_Trailmap_WEB.pdf

# the file this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/alta_2026-27.pdf" 6d5788293d7198ad7a4313d068f8de2e541182445410e81dff8d4291827cfb53  # 6531572 bytes

# 2. the map image, the line pieces, the names and the symbols (prepare.py)
python3 $T/resorts/alta/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/alta.jpg', quality=82, optimize=True, progressive=True)"
fi

# 3. name every piece, then the trail list, proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py alta
