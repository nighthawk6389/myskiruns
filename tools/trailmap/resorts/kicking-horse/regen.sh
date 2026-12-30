#!/bin/bash
# Kicking Horse: rebuild the app data (src/data/resorts/kicking-horse/, two map panels) from the resort's trail map
# PDF, its grooming report (report.json), the map's reading (resort.py, panels/<panel>/resort.py) and the
# naming decisions (panels/<panel>/decisions.py). Run from anywhere; working files go to $KICKING_HORSE_WORK (default
# work/kicking-horse, git-ignored).
#
#   tools/trailmap/resorts/kicking-horse/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/kicking-horse/regen.sh   # also rewrite public/maps/kicking-horse-<panel>.jpg
#   FORCE=1 ...                                          # go on although the SHA-256 of a PDF differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export KICKING_HORSE_WORK=${KICKING_HORSE_WORK:-$PWD/work/kicking-horse}; W=$KICKING_HORSE_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the PDF kickinghorseresort.com's resort-map page links, and its 2022-23 sign map, which
# embeds the same painting six times as wide
get() { [ -f "$W/$1" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$1" "$2"; }
get mapweb.pdf https://kickinghorseresort.com/wp-content/uploads/2026/12/KHmap26-FOLDED-MAPWEB.pdf
get signs_2022-23.pdf https://www.peakrankings.com/s/kickinghorsetrailmap202223.pdf

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the files this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/mapweb.pdf" 8f8d390b2f0480d6b9095641f77eb08abf9616c0b1a5520ddf29473c6ce08e30  # 3233462 bytes
check "$W/signs_2022-23.pdf" 8d4ef5350ebdf027ca44a5edcf11af4fe15dc9344db3fb565311bd884e65fa9e  # 4664572 bytes

# 2. per panel: the map image, the line pieces, the numbers and their symbols (prepare.py)
python3 $T/resorts/kicking-horse/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  for p in main ridges; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/kicking-horse-$p.jpg', quality=78, optimize=True, progressive=True)"
  done
fi

# 3. name every piece of both panels, then the trail list, and per panel the proposals, Claude's reviews and overlays
python3 $T/pdf_resort.py kicking-horse
