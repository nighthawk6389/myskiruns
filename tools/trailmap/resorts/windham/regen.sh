#!/bin/bash
# Windham (New York): rebuild the app data (src/data/resorts/windham/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from its 2024-25 trail map PDF and its reading (lines.py, names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $WINDHAM_WORK (default work/windham, git-ignored).
#
#   tools/trailmap/resorts/windham/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/windham/regen.sh   # also rewrite public/maps/windham.jpg
#   FORCE=1 ...                                            # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export WINDHAM_WORK=${WINDHAM_WORK:-$PWD/work/windham}; W=$WINDHAM_WORK
mkdir -p "$W"

# 1. the source: skimap.org's public copy of the newest map there (the resort's own site turns automated readers away)
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.pdf" 'https://skimap.org/skimaps/view/30715'

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" e51263d7c13cb31fe060f7fb707733711e5503441c3618a7e6a4e1dc9711c054  # 6524302 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/windham/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/windham.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py windham
