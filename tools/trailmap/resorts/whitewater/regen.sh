#!/bin/bash
# Whitewater Mountain Resort (Nelson, BC): rebuild the app data (src/data/resorts/whitewater/: one trail list, and per map
# panel in panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's 2026-27 trail map images and their
# reading (resort.py, lines.py, names.py, panels/<panel>/resort.py and decisions.py). Run from anywhere; working files go to
# $WHITEWATER_WORK (default work/whitewater, git-ignored).
#
#   tools/trailmap/resorts/whitewater/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/whitewater/regen.sh   # also rewrite public/maps/whitewater-*.jpg
#   FORCE=1 ...                                           # go on although an image's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export WHITEWATER_WORK=${WHITEWATER_WORK:-$PWD/work/whitewater}; W=$WHITEWATER_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the two images on https://whitewatermountainresort.com/trail-maps/ (its robots.txt asks for ten
# seconds between requests). skimap.org has the same files as maps 48860 and 48861
U=https://whitewatermountainresort.com/site/assets/files/4827
[ -f "$W/map.png" ] || { curl -sSfL -A 'Mozilla/5.0' -o "$W/map.png" "$U/trail_map_inside_2026_2027_rgb.png"; sleep 10; }
[ -f "$W/short.png" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/short.png" "$U/short_side_inset_image_-_1600px_x_1600px.png"

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.png" c47bec83c3090498639755d0be237108de45f89bc7d1cd3f5c156844959e3e7f  # 30569902 bytes
check "$W/short.png" 0eda9b35d3729ac31b4ad2b2a8e209068c2d8016513c578a614adfdf7878da1f  # 31969223 bytes

# 2. per panel: the photograph, the drawn lines and the names (prepare.py)
python3 $T/resorts/whitewater/prepare.py
if [ -n "$IMAGES" ]; then
  for p in raven summit glory short-side; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').save('public/maps/whitewater-$p.jpg', quality=93, subsampling=0, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py whitewater
