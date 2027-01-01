#!/bin/bash
# Belleayre (New York): rebuild the app data (src/data/resorts/belleayre/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from its December 2026 trail map PDF, the edition before (the same picture, twice as large: painting.py) and its
# reading (lines.py, names.py, resort.py, decisions.py). Run from anywhere; working files go to $BELLEAYRE_WORK (default work/belleayre, git-ignored).
#
#   tools/trailmap/resorts/belleayre/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/belleayre/regen.sh   # also rewrite public/maps/belleayre.jpg
#   FORCE=1 ...                                            # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export BELLEAYRE_WORK=${BELLEAYRE_WORK:-$PWD/work/belleayre}; W=$BELLEAYRE_WORK
mkdir -p "$W"

# 1. the sources: skimap.org's public copies of the newest map and of the one before (the resort's own site turns automated
# readers away)
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.pdf" 'https://skimap.org/skimaps/view/49963'
[ -f "$W/older.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/older.pdf" 'https://skimap.org/skimaps/view/39221'

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" e73225e3b8b2e34d1c6d742d3010e77474a546bcd6994611b238fb8335a76ead  # 7252353 bytes
check "$W/older.pdf" ac716f16af9e51302b1ab4b692bb75cd553275f98f5dcc05216e39519a4f3737  # 8341473 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/belleayre/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/belleayre.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py belleayre
