#!/bin/bash
# Wolf Creek (Colorado): rebuild the app data (src/data/resorts/wolf-creek/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from its January 2026 trail map PDF and its reading (lines.py, names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $WOLF_CREEK_WORK (default work/wolf-creek, git-ignored).
#
#   tools/trailmap/resorts/wolf-creek/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/wolf-creek/regen.sh   # also rewrite public/maps/wolf-creek.jpg
#   FORCE=1 ...                                            # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export WOLF_CREEK_WORK=${WOLF_CREEK_WORK:-$PWD/work/wolf-creek}; W=$WOLF_CREEK_WORK
mkdir -p "$W"

# 1. the source, linked from https://wolfcreekski.com/area-maps/ (plain curl)
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' \
  -o "$W/map.pdf" https://wolfcreekski.com/wp-content/uploads/2026/03/WolfCreekTrailMap_2026_small.pdf

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" f0251ed0e880da4980ea6cf14a0c6d82c72027d5f8b4104f2ed14751c2eec575  # 1358355 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/wolf-creek/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/wolf-creek.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py wolf-creek
