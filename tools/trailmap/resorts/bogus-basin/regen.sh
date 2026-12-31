#!/bin/bash
# Bogus Basin (Idaho): rebuild the app data (src/data/resorts/bogus-basin/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from its November 2026 trail map PDF and its reading (lines.py, names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $BOGUS_WORK (default work/bogus-basin, git-ignored).
#
#   tools/trailmap/resorts/bogus-basin/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/bogus-basin/regen.sh   # also rewrite public/maps/bogus-basin.jpg
#   FORCE=1 ...                                            # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export BOGUS_WORK=${BOGUS_WORK:-$PWD/work/bogus-basin}; W=$BOGUS_WORK
mkdir -p "$W"

# 1. the source (plain curl), linked from https://bogusbasin.org/your-mountain/maps-statistics/ ("Alpine Trail Map")
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.pdf" \
  https://media.bogusbasin.org/uploads/2026/11/24154826/WEB_TopTerminalAlpineMap_.pdf

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" 5bdea97280198a06ff0b76ed32924b97543b42bc133f5f7a91fb9dc0c161f89e  # 4386655 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/bogus-basin/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/bogus-basin.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py bogus-basin
