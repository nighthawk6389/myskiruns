#!/bin/bash
# Taos Ski Valley: rebuild the app data (src/data/resorts/taos/: one trail list, and per map panel in panels/<panel>/
# its pieces, proposals, reviews and overlays) from the resort's 2026-27 trail map image, its trail list (report.json)
# and the map's reading (resort.py, names.py, panels/<panel>/resort.py and decisions.py). Run from anywhere; working
# files go to $TAOS_WORK (default work/taos, git-ignored).
#
#   tools/trailmap/resorts/taos/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/taos/regen.sh   # also rewrite public/maps/taos-*.jpg
#   FORCE=1 ...                                     # go on although the image's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export TAOS_WORK=${TAOS_WORK:-$PWD/work/taos}; W=$TAOS_WORK
mkdir -p "$W"

# 1. the source (plain curl): the image "View Trail Map" on skitaos.com/mountain links (skimap.org's map 48818, the
# same file)
U=https://tacky-rare-back.media.strapiapp.com/W27_Taos_Ski_Valley_Map_ebf44d20c0.jpg
[ -f "$W/map.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.jpg" "$U"

# the file this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.jpg" bb0d927cf829e89284b0f18c5bc152eff10ee95c2914ade42f645bd2257c3398  # 961088 bytes

# 2. per panel: the map image, the lines read on it (routed along the drawn ones) and the names (prepare.py)
python3 $T/resorts/taos/prepare.py
if [ -n "$IMAGES" ]; then
  for p in main ridges; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/taos-$p.jpg', quality=93, subsampling=0, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py taos
