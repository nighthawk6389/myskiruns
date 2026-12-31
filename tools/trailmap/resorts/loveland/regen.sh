#!/bin/bash
# Loveland: rebuild the app data (src/data/resorts/loveland/) from the resort's trail map (an image), its 2015-16 PDF (the
# same artwork's lines and names), the map's reading (resort.py), the resort's report (report.json, by lift_report.py) and
# the naming decisions (decisions.py). Run from anywhere; working files go to $LOVELAND_WORK (default work/loveland,
# git-ignored).
#
#   tools/trailmap/resorts/loveland/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/loveland/regen.sh   # also rewrite public/maps/loveland.jpg
#   FORCE=1 ...                                         # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export LOVELAND_WORK=${LOVELAND_WORK:-$PWD/work/loveland}; W=$LOVELAND_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the trail map skiloveland.com shows (October 2025, still its map in 2026-27), a JPEG, and
#    the 2015-16 PDF of the same artwork from skimap.org (map 9223)
[ -f "$W/loveland_2025-26.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/loveland_2025-26.jpg" \
  https://skiloveland.com/wp-content/uploads/2025/10/TrailMap-96x48_page-0001.jpg
[ -f "$W/loveland_2015-16.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/loveland_2015-16.pdf" \
  https://skimap.org/skimaps/view/9223

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/loveland_2025-26.jpg" 0f30558f2b6a60d138a1214b86a819c085a0813bf03c2ed3e2606ad746d248ca  # 583257 bytes
check "$W/loveland_2015-16.pdf" c67dfbf1793fd8d13ac1b3c6b08f835bbce8d1f6851458c6aa21085dc53156d4  # 2440294 bytes

# 2. the map image, the line pieces, the names and the symbols (prepare.py)
python3 $T/resorts/loveland/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/loveland.jpg', quality=82, optimize=True, progressive=True)"
fi

# 3. name every piece, then the trail list, proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py loveland
