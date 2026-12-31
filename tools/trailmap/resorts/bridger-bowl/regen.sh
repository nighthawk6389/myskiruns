#!/bin/bash
# Bridger Bowl (Montana): rebuild the app data (src/data/resorts/bridger-bowl/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from its November 2025 trail map PDF and its reading (lines.py, names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $BRIDGER_BOWL_WORK (default work/bridger-bowl, git-ignored).
#
#   tools/trailmap/resorts/bridger-bowl/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/bridger-bowl/regen.sh   # also rewrite public/maps/bridger-bowl.jpg
#   FORCE=1 ...                                            # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export BRIDGER_BOWL_WORK=${BRIDGER_BOWL_WORK:-$PWD/work/bridger-bowl}; W=$BRIDGER_BOWL_WORK
mkdir -p "$W"

# 1. the source, linked from https://bridgerbowl.com/mountain/trail-map (plain curl)
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' \
  -o "$W/map.pdf" 'https://cdn.sanity.io/files/fkchcud5/production/c8582cb8317a3c79e9ec406158b7a325865cd9fc.pdf'

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" 3d64d25a8a00d87ed819eace2a6b0a504baecfc0e81d350f0c50507449e0f752  # 3192383 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/bridger-bowl/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/bridger-bowl.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py bridger-bowl
