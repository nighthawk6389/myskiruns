#!/bin/bash
# Bolton Valley (Vermont): rebuild the app data (src/data/resorts/bolton-valley/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its 2024-25 trail map PDF and its reading (lines.py, names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $BOLTON_VALLEY_WORK (default work/bolton-valley, git-ignored).
#
#   tools/trailmap/resorts/bolton-valley/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/bolton-valley/regen.sh   # also rewrite public/maps/bolton-valley.jpg
#   FORCE=1 ...                                            # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export BOLTON_VALLEY_WORK=${BOLTON_VALLEY_WORK:-$PWD/work/bolton-valley}; W=$BOLTON_VALLEY_WORK
mkdir -p "$W"

# 1. the source, the map on the resort's trail map page (plain curl)
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' \
  -o "$W/map.pdf" 'https://www.boltonvalley.com/wp-content/uploads/2024/12/BV-trail-map-for-web-24-25.pdf'

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" d18f01da5192e93b580d7014a53a91a26e0d8389009e8271d8ed111b7d79fada  # 1064736 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/bolton-valley/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/bolton-valley.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py bolton-valley
