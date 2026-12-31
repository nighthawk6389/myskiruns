#!/bin/bash
# Alyeska (Alaska): rebuild the app data (src/data/resorts/alyeska/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from its December 2024 winter trail map PDF and its reading (lines.py, names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $ALYESKA_WORK (default work/alyeska, git-ignored).
#
#   tools/trailmap/resorts/alyeska/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/alyeska/regen.sh   # also rewrite public/maps/alyeska.jpg
#   FORCE=1 ...                                            # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export ALYESKA_WORK=${ALYESKA_WORK:-$PWD/work/alyeska}; W=$ALYESKA_WORK
mkdir -p "$W"

# 1. the source, the newest winter map on the resort's site (plain curl; its mountain report still links the 2020 edition's JPEG)
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' \
  -o "$W/map.pdf" 'https://www.alyeskaresort.com/wp-content/uploads/2024/12/WINTER-TRAIL-MAP.pdf'

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" 163d1378cf37d0bed0b0bd6551250bede67d2276d3ee536982c30f27376d1c15  # 9413530 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/alyeska/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/alyeska.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py alyeska
