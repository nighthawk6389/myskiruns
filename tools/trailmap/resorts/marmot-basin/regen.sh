#!/bin/bash
# Marmot Basin: rebuild the app data (src/data/resorts/marmot-basin/) from the resort's 2025-26 trail map image, its
# 2017-18 PDF (the lines), the runs' names (names.py) and the settings (resort.py, decisions.py). Run from anywhere;
# working files go to $MARMOT_BASIN_WORK (default work/marmot-basin, git-ignored).
#
#   tools/trailmap/resorts/marmot-basin/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/marmot-basin/regen.sh   # also rewrite public/maps/marmot-basin.jpg
#   FORCE=1 ...                                             # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export MARMOT_BASIN_WORK=${MARMOT_BASIN_WORK:-$PWD/work/marmot-basin}; W=$MARMOT_BASIN_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the image skimarmot.com/mountain/trail-map-lift-status links, and the 2017-18 PDF from
#    skimap.org (its map 13640)
[ -f "$W/marmot_2025-26.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/marmot_2025-26.jpg" \
  'https://www.skimarmot.com/documents/106/Trail_Map_-_25-26_edits._With_slow_zone_and_area_boundary_0PuKzQ0.jpg'
[ -f "$W/marmot_2017-18.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/marmot_2017-18.pdf" \
  https://skimap.org/skimaps/view/13640

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/marmot_2025-26.jpg" e92b47b0297783a42e94d399b87f00d0b8a4c86d87aef04023d9c6e5252ba9d5  # 8714626 bytes
check "$W/marmot_2017-18.pdf" 0f105a9c462130e5430a3655facd6e5ffcdebcbd39cbd40c7a7d8ba37f4e41c5  # 1534937 bytes

# 2. the map image, the lines and the runs' numbers with their names (prepare.py)
python3 $T/resorts/marmot-basin/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/marmot-basin.jpg', quality=82, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py marmot-basin
