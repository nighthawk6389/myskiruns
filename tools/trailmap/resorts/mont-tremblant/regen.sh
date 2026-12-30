#!/bin/bash
# Mont-Tremblant: rebuild the app data (src/data/resorts/mont-tremblant/, two map panels) from the resort's trail map
# PDF, the map's reading (resort.py, letters.json, panels/<panel>/resort.py) and the naming decisions
# (panels/<panel>/decisions.py). Run from anywhere; working files go to $MONT_TREMBLANT_WORK (default
# work/mont-tremblant, git-ignored).
#
#   tools/trailmap/resorts/mont-tremblant/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/mont-tremblant/regen.sh   # also rewrite public/maps/mont-tremblant-<panel>.jpg
#   FORCE=1 ...                                          # go on although the SHA-256 of a PDF differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export MONT_TREMBLANT_WORK=${MONT_TREMBLANT_WORK:-$PWD/work/mont-tremblant}; W=$MONT_TREMBLANT_WORK
mkdir -p "$W"

# 1. the source (plain curl): the PDF tremblant.ca's maps page (mountain-village/maps) links as the trail map
[ -f "$W/tremblant.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/tremblant.pdf" \
  https://medias.tremblant.ca/pdf/cartes/carte-pistes-tremblant.pdf

# the file this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/tremblant.pdf" 586e0c85044705d21293c3ad99720858599939bdbec9c90fc8b1166aaa986c58  # 5457953 bytes

# 2. per panel: the map image, the line pieces, the names and the symbols (prepare.py)
python3 $T/resorts/mont-tremblant/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  for p in south north; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/mont-tremblant-$p.jpg', quality=76, optimize=True, progressive=True)"
  done
fi

# 3. name every piece of every panel, then the trail list, and per panel the proposals, Claude's reviews and overlays
python3 $T/pdf_resort.py mont-tremblant
