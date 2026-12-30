#!/bin/bash
# Aspen Mountain: rebuild the app data (src/data/resorts/aspen-mountain/) from the resort's 2026-27 trail map PDF, the
# map's reading (resort.py, panels/<panel>/resort.py) and the naming decisions (panels/<panel>/decisions.py). Run from
# anywhere; working files go to $ASPEN_MOUNTAIN_WORK (default work/aspen-mountain, git-ignored).
#
#   tools/trailmap/resorts/aspen-mountain/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/aspen-mountain/regen.sh   # also rewrite public/maps/aspen-mountain-<panel>.jpg
#   FORCE=1 ...                                               # go on although the source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export ASPEN_MOUNTAIN_WORK=${ASPEN_MOUNTAIN_WORK:-$PWD/work/aspen-mountain}; W=$ASPEN_MOUNTAIN_WORK
mkdir -p "$W"

# 1. the source (plain curl): the trail map PDF aspensnowmass.com's Aspen Mountain trail-maps page links
[ -f "$W/aspen_2026-27.pdf" ] || curl -sSfL -o "$W/aspen_2026-27.pdf" \
  "https://www.aspensnowmass.com/-/media/aspen-snowmass/documents/pdfs/2026-2027/2627-trail-maps/2627aspenmain-maplayeredfinalweb.pdf"

# the file this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/aspen_2026-27.pdf" 35799b3bfef752b8a75e2b18d5354ac5a01d318d8254e0fa0fa9cad78ea7e925  # 1962321 bytes

# 2. per panel the map image, the line pieces, the names and their ratings (prepare.py)
python3 $T/resorts/aspen-mountain/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  for p in main summit heros; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/aspen-mountain-$p.jpg', quality=82, optimize=True, progressive=True)"
  done
fi

# 3. name every piece, then the trail list, proposals, Claude's reviews and the overlays of all three panels
python3 $T/pdf_resort.py aspen-mountain
