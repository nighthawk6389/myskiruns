#!/bin/bash
# Boyne Mountain: rebuild the app data (src/data/resorts/boyne-mountain/) from the resort's 2023-24 trail map PDF (one flat picture, the
# one its page still links in the 2026-27 season), its interactive map's SVG (every run's line, named) and their reading (names.py,
# resort.py, decisions.py). Run from anywhere; working files go to $BOYNE_MOUNTAIN_WORK (default work/boyne-mountain, git-ignored).
#
#   tools/trailmap/resorts/boyne-mountain/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/boyne-mountain/regen.sh   # also rewrite public/maps/boyne-mountain.jpg
#   FORCE=1 ...                                               # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export BOYNE_MOUNTAIN_WORK=${BOYNE_MOUNTAIN_WORK:-$PWD/work/boyne-mountain}; W=$BOYNE_MOUNTAIN_WORK
mkdir -p "$W/vicomap"

# 1. the sources (plain curl): the winter trail map PDF boynemountain.com/mountain-maps links, and the interactive map linked beside it
#    (resorts-interactive.com map 192)
[ -f "$W/map_2023-24.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map_2023-24.pdf" \
  https://cdn.sanity.io/files/ud45da4u/boyne-mountain/2e6da7da9636ee2658c93598780e7764f99525f5.pdf
[ -f "$W/vicomap/map.svg" ] || curl -sSfL -o "$W/vicomap/map.svg" https://vicomap-cdn.resorts-interactive.com/map/192/svg
[ -f "$W/vicomap/api.json" ] || curl -sSfL -o "$W/vicomap/api.json" https://vicomap-cdn.resorts-interactive.com/api/maps/192

# the files this data was built from: another file (a new edition, or the interactive map redrawn) stops the rebuild until its reading is
# checked (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map_2023-24.pdf" 50613fbde48f814388c3d862652559f329e0390f1c42aa01b48e590a8efb17f6  # 1504693 bytes
check "$W/vicomap/map.svg" 2d89c49e8afb8f2aba5ad801303e9624e452fdd75f65b54a23408db9be2f6d26  # 3354986 bytes

# 2. the map image, the runs' lines, names and symbols (prepare.py)
python3 $T/resorts/boyne-mountain/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/boyne-mountain.jpg', quality=84, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py boyne-mountain
