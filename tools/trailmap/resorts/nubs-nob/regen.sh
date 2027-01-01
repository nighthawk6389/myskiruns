#!/bin/bash
# Nub's Nob (Michigan): rebuild the app data (src/data/resorts/nubs-nob/: one trail list, and per map panel in
# panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's two trail maps and their
# reading (resort.py, names.py, panels/<panel>/resort.py and decisions.py). Run from anywhere; working files go to
# $NUBS_NOB_WORK (default work/nubs-nob, git-ignored).
#
#   tools/trailmap/resorts/nubs-nob/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/nubs-nob/regen.sh   # also rewrite public/maps/nubs-nob-*.jpg
#   FORCE=1 ...                                              # go on although a map's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export NUBS_NOB_WORK=${NUBS_NOB_WORK:-$PWD/work/nubs-nob}; W=$NUBS_NOB_WORK
mkdir -p "$W"

# 1. the sources (plain curl): this season's two pictures on https://www.nubsnob.com/trail-maps/ (its robots.txt asks for twenty seconds
# between requests), and skimap.org's copy of the 2021-22 sheet, whose front side is the same painting, sharper (painting.py)
U=https://www.nubsnob.com/wp-content/uploads/2026/12
get() {
  [ -f "$W/$1" ] && return 0
  case "$2" in "$U"*) [ -z "$ASKED" ] || sleep 21; ASKED=1;; esac
  curl -sSfL -A 'Mozilla/5.0' -o "$W/$1" "$2"
}
get front-2026.jpg $U/2026-Map-Front.jpg
get map-2021.jpg https://skimap.org/skimaps/view/22145
get south-2026.jpg $U/2026-Map-South-Side.jpg

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/front-2026.jpg" e4ef50787e98ba56e16ed44661d24d6e88a82d1467bbb4947800e2a3c90781ac
check "$W/south-2026.jpg" 2d28fec7acb6fd5c280a5d4997d87aa174eab3a905ec71af55512c795a0276db
check "$W/map-2021.jpg" 8d32e8cc7f812f60e76730ed1f563a291f5883881e34653c8d0d0ef0943e181f

# 2. per panel: the map image, the runs' lines and their names (prepare.py)
python3 $T/resorts/nubs-nob/prepare.py
if [ -n "$IMAGES" ]; then
  for p in front south; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/nubs-nob-$p.jpg', quality=90, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py nubs-nob
