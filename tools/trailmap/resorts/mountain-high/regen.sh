#!/bin/bash
# Mountain High (Wrightwood, California): rebuild the app data (src/data/resorts/mountain-high/: one trail list, and per map
# panel in panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's two trail map pictures and the map's
# reading (resort.py, names.py, panels/<panel>/resort.py and decisions.py). Run from anywhere; working files go to
# $MOUNTAIN_HIGH_WORK (default work/mountain-high, git-ignored).
#
#   tools/trailmap/resorts/mountain-high/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/mountain-high/regen.sh   # also rewrite public/maps/mountain-high-*.jpg
#   FORCE=1 ...                                              # go on although a picture's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export MOUNTAIN_HIGH_WORK=${MOUNTAIN_HIGH_WORK:-$PWD/work/mountain-high}; W=$MOUNTAIN_HIGH_WORK
mkdir -p "$W"

# 1. the sources (plain curl): skimap.org's copies of the resort's maps of 2019, its newest there: East & West, and North.
# The resort's own site asks robots to stay away, so it is not read.
U=https://skimap.org/skimaps/view
for f in 16310 16311; do
  [ -f "$W/$f.png" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$f.png" "$U/$f"
done

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/16310.png" cab5cce159a8e18494e82cd7b32608ef0e2d77ae6694ac5f861021ce501ce839  # East & West
check "$W/16311.png" 6c3df124ce12fc2972e8fb9232939f5da0c292490d5a3e4c23a5ec26d4072b62  # North

# 2. per panel: the map image, the lines read on it (routed along the drawn ones) and the names (prepare.py)
python3 $T/resorts/mountain-high/prepare.py
if [ -n "$IMAGES" ]; then
  for p in east-west north; do  # quality 95: the pictures are small
    python3 -c "import sys; from PIL import Image; Image.open(sys.argv[1]).save(sys.argv[2], quality=95, optimize=True, subsampling=0)" \
      "$W/$p/map.png" public/maps/mountain-high-$p.jpg
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py mountain-high
