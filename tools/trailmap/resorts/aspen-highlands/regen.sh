#!/bin/bash
# Aspen Highlands: rebuild the app data (src/data/resorts/aspen-highlands/) from the resort's 2026-27 trail map PDF, the
# map's reading (resort.py, panels/<panel>/resort.py) and the naming decisions (panels/<panel>/decisions.py). Run from
# anywhere; working files go to $ASPEN_HIGHLANDS_WORK (default work/aspen-highlands, git-ignored).
#
#   tools/trailmap/resorts/aspen-highlands/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/aspen-highlands/regen.sh   # also rewrite public/maps/aspen-highlands-<panel>.jpg
#   FORCE=1 ...                                               # go on although the source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export ASPEN_HIGHLANDS_WORK=${ASPEN_HIGHLANDS_WORK:-$PWD/work/aspen-highlands}; W=$ASPEN_HIGHLANDS_WORK
mkdir -p "$W"

# 1. the source (plain curl): the trail map PDF aspensnowmass.com's Aspen Highlands trail-maps page links
[ -f "$W/highlands_2026-27.pdf" ] || curl -sSfL -o "$W/highlands_2026-27.pdf" \
  "https://www.aspensnowmass.com/-/media/aspen-snowmass/documents/pdfs/2026-2027/2627-trail-maps/2627highlands-map-layeredfinalweb.pdf"

# the file this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/highlands_2026-27.pdf" a5db04c76e4088d15a150e3a360d490a6a006aed6eb0c6a213660773b1161cfd  # 1575346 bytes

# 2. per panel the map image, the line pieces, the names and their ratings (prepare.py)
python3 $T/resorts/aspen-highlands/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  for p in main highland-bowl olympic-bowl; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/aspen-highlands-$p.jpg', quality=82, optimize=True, progressive=True)"
  done
fi

# 3. name every piece, then the trail list, proposals, Claude's reviews and the overlays of all three panels
python3 $T/pdf_resort.py aspen-highlands
