#!/bin/bash
# Angel Fire: rebuild the app data (src/data/resorts/angel-fire/) from the resort's 2026-27 trail map (an image), its
# November 2024 PDF (the lines and names), the map's reading (resort.py) and the naming decisions (decisions.py). Run
# from anywhere; working files go to $ANGEL_FIRE_WORK (default work/angel-fire, git-ignored).
#
#   tools/trailmap/resorts/angel-fire/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/angel-fire/regen.sh   # also rewrite public/maps/angel-fire.jpg
#   FORCE=1 ...                                           # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export ANGEL_FIRE_WORK=${ANGEL_FIRE_WORK:-$PWD/work/angel-fire}; W=$ANGEL_FIRE_WORK
mkdir -p "$W"

# 1. the sources, from skimap.org's archive (www.angelfireresort.com answers automated visitors with 403): the 2026-27
#    map, a JPEG, and the November 2024 PDF of the same artwork
[ -f "$W/map_2026-27.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map_2026-27.jpg" https://skimap.org/skimaps/view/49280
[ -f "$W/map_2024.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map_2024.pdf" https://skimap.org/skimaps/view/30100

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map_2026-27.jpg" dee4bf567d60b7d32cb7939be9616832484b29af170a8dbb659e236337551984  # 6814773 bytes
check "$W/map_2024.pdf" 75fa85d059c3ca5b54acb3726d5803f63e2f4856278b571d2353aa8988317c08  # 29320862 bytes

# 2. the map image, the line pieces and the names with their ratings (prepare.py)
python3 $T/resorts/angel-fire/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/angel-fire.jpg', quality=82, optimize=True, progressive=True)"
fi

# 3. name every piece, then the trail list, proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py angel-fire
