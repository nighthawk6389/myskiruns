#!/bin/bash
# Fernie: rebuild the app data (src/data/resorts/fernie/, three map panels) from the resort's trail map
# (an image), last season's PDF of the same artwork (its lines), the resort's grooming report (report.json), the map's
# reading (symbols.json, resort.py, panels/<panel>/resort.py) and the naming decisions (panels/<panel>/decisions.py).
# Run from anywhere; working files go to $FERNIE_WORK (default work/fernie, git-ignored).
#
#   tools/trailmap/resorts/fernie/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/fernie/regen.sh   # also rewrite public/maps/fernie-<panel>.jpg
#   FORCE=1 ...                                       # go on although the SHA-256 of a source differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export FERNIE_WORK=${FERNIE_WORK:-$PWD/work/fernie}; W=$FERNIE_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the image skifernie.com's resort-map page shows, at its full size, and last season's PDF
# of the same artwork (skimap.org), whose lines are vectors
get() { [ -f "$W/$1" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$1" "$2"; }
get fernie_2026-27.jpg https://skifernie.com/wp-content/uploads/2026/12/2026-FAR-Trail-map.jpg
get fernie_2025-26.pdf https://skimap.org/skimaps/view/41906

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the files this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/fernie_2026-27.jpg" cb15cc44c88fb14dd0087f0b9d0af62e933a0f5788d8d6e87678d6bde6409228  # 1829170 bytes
check "$W/fernie_2025-26.pdf" 89df54b4bf159ac4fc66ee8746f01bbee38ada71786521c91ac2ca43fb6d75ae  # 3377036 bytes

# 2. per panel: the map image, the line pieces, the numbers and their symbols (prepare.py)
python3 $T/resorts/fernie/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  for p in main cedar-bowl polar-peak; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/fernie-$p.jpg', quality=85, optimize=True, progressive=True)"
  done
fi

# 3. name every piece of the three panels, then the trail list, and per panel the proposals, Claude's reviews and overlays
python3 $T/pdf_resort.py fernie
