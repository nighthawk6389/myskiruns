#!/bin/bash
# Bromont: rebuild the app data (src/data/resorts/bromont/, three map panels) from the resort's trail map
# PDF, its trail report (report.json), the map's reading (resort.py, panels/<panel>/resort.py) and the
# naming decisions (panels/<panel>/decisions.py). Run from anywhere; working files go to $BROMONT_WORK (default
# work/bromont, git-ignored).
#
#   tools/trailmap/resorts/bromont/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/bromont/regen.sh   # also rewrite public/maps/bromont-<panel>.jpg
#   FORCE=1 ...                                          # go on although the SHA-256 of a PDF differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export BROMONT_WORK=${BROMONT_WORK:-$PWD/work/bromont}; W=$BROMONT_WORK
mkdir -p "$W"

# 1. the source (plain curl): the PDF bromontmontagne.com's maps page links (https://www.bromontmontagne.com/en/maps-of-the-mountain/)
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.pdf" \
  https://www.bromontmontagne.com/wp-content/uploads/2026/12/Carte_Ski_Web_10x6-2027-VF1-1.pdf

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the files this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" a4056dd8f9132cbee9a911779eedd3fc3532e6e7dbcc72aa4b35d0cc486277d2  # 24366423 bytes

# 2. per panel: the map image, the line pieces, the numbers and their symbols (prepare.py)
python3 $T/resorts/bromont/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  for p in main west summit; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/bromont-$p.jpg', quality=78, optimize=True, progressive=True)"
  done
fi

# 3. name every piece of the three panels, then the trail list, and per panel the proposals, Claude's reviews and overlays
python3 $T/pdf_resort.py bromont
