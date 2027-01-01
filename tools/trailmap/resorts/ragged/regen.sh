#!/bin/bash
# Ragged Mountain (Danbury, New Hampshire): rebuild the app data (src/data/resorts/ragged/: trails.ts, linePolylines,
# trailProposals, trailReviews, trailPaths) from its trail map and its reading (names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $RAGGED_WORK (default work/ragged, git-ignored).
#
#   tools/trailmap/resorts/ragged/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/ragged/regen.sh   # also rewrite public/maps/ragged.jpg
#   FORCE=1 ...                                       # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export RAGGED_WORK=${RAGGED_WORK:-$PWD/work/ragged}; W=$RAGGED_WORK
mkdir -p "$W"

# 1. the source: skimap.org's copy of the resort's 2020-21 leaflet, a PDF whose first page is the map, one flat picture
[ -f "$W/20090.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/20090.pdf" https://skimap.org/skimaps/view/20090

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/20090.pdf" a69712997ca3fbd4d5ae5a22a00ccb15b6762eaef5f881f0d9bde7125869adc2  # 2114039 bytes

# 2. the image, the lines read on it (routed along their ink) and the names (prepare.py)
python3 $T/resorts/ragged/prepare.py
if [ -n "$IMAGES" ]; then cp "$W/map.jpg" public/maps/ragged.jpg; fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py ragged
