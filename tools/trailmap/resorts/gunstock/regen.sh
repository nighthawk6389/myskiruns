#!/bin/bash
# Gunstock (New Hampshire): rebuild the app data (src/data/resorts/gunstock/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its trail map, its web map and its reading (names.py, resort.py, decisions.py). Run from anywhere;
# working files go to $GUNSTOCK_WORK (default work/gunstock, git-ignored).
#
#   tools/trailmap/resorts/gunstock/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/gunstock/regen.sh   # also rewrite public/maps/gunstock.jpg
#   FORCE=1 ...                                               # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export GUNSTOCK_WORK=${GUNSTOCK_WORK:-$PWD/work/gunstock}; W=$GUNSTOCK_WORK
mkdir -p "$W"

# 1. the sources: the 2024 print (skimap.org has it, the resort's site doesn't) and the web map's painting, this season's. The web map's runs
# are kept in web.json (web_map.py reads the page again and says what has changed).
[ -f "$W/skimap-32450.png" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/skimap-32450.png" https://skimap.org/skimaps/view/32450
[ -f "$W/alpine_map-blank-2027.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/alpine_map-blank-2027.jpg" \
  https://www.gunstock.com/upload/photos/alpine_map-blank-2027.jpg

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/skimap-32450.png" d59464d84801ef02741cac671632dd9339ef9353042ed7aa8c11a1b74f4d3602  # 3714165 bytes
check "$W/alpine_map-blank-2027.jpg" 55ac39fa9a518f36f29f19307c306f53a71ff8f047105c04b30eb348e2f57f55  # 332502 bytes

# 2. the image, its runs' lines (the drawn ones routed along their ink) and names (prepare.py)
python3 $T/resorts/gunstock/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "import sys; from PIL import Image; Image.open(sys.argv[1]).convert('RGB').save(sys.argv[2], quality=92, optimize=True)" \
    "$W/map.png" public/maps/gunstock.jpg
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py gunstock
