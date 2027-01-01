#!/bin/bash
# Pico Mountain (Vermont): rebuild the app data (src/data/resorts/pico/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its trail map and its reading (names.py, resort.py, decisions.py). Run from anywhere;
# working files go to $PICO_WORK (default work/pico, git-ignored).
#
#   tools/trailmap/resorts/pico/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/pico/regen.sh   # also rewrite public/maps/pico.jpg
#   FORCE=1 ...                                     # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export PICO_WORK=${PICO_WORK:-$PWD/work/pico}; W=$PICO_WORK
mkdir -p "$W"

# 1. the source: the resort's 2026-27 map, a PDF of one flat picture (on https://picomountain.com/winter-trail-map)
[ -f "$W/PicoWinterTrailMap2627.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/PicoWinterTrailMap2627.pdf" \
  https://picomountain.com/client_media/files/mountain_maps/PicoWinterTrailMap2627.pdf

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/PicoWinterTrailMap2627.pdf" af8e5a61dce13c2366cb61fae6926c5d6e90d04db897e01c6e50be4a4965c2f4  # 8568475 bytes

# 2. the image, the lines read on it (routed along their ink) and the names (prepare.py)
python3 $T/resorts/pico/prepare.py
if [ -n "$IMAGES" ]; then cp "$W/map.jpg" public/maps/pico.jpg; fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py pico
