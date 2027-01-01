#!/bin/bash
# Pebble Creek (Idaho): rebuild the app data (src/data/resorts/pebble-creek/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its trail map and its reading (names.py, resort.py, decisions.py). Run from anywhere;
# working files go to $PEBBLE_CREEK_WORK (default work/pebble-creek, git-ignored).
#
#   tools/trailmap/resorts/pebble-creek/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/pebble-creek/regen.sh   # also rewrite public/maps/pebble-creek.jpg
#   FORCE=1 ...                                             # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export PEBBLE_CREEK_WORK=${PEBBLE_CREEK_WORK:-$PWD/work/pebble-creek}; W=$PEBBLE_CREEK_WORK
mkdir -p "$W"

# 1. the source: the resort's current map, its own JPEG (skimap.org 42372 is the same file)
[ -f "$W/map-2025.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map-2025.jpg" \
  https://pebblecreekskiarea.com/media/tgzduuen/2025-pebble-creek-map-update-9-3-2025-opt.jpg

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map-2025.jpg" 03bc839cbf0df1be3e5704c5cbf8647a8de2e852e86b77705de2f728517e6041  # 690090 bytes

# 2. the image, its runs' lines (the drawn ones routed along their ink) and names (prepare.py)
python3 $T/resorts/pebble-creek/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "import sys; from PIL import Image; Image.open(sys.argv[1]).convert('RGB').save(sys.argv[2], quality=92, optimize=True)" \
    "$W/map.png" public/maps/pebble-creek.jpg
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py pebble-creek
