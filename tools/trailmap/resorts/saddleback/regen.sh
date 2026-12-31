#!/bin/bash
# Saddleback (Maine): rebuild the app data (src/data/resorts/saddleback/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its 2026-27 trail map PDF, last season's picture of the same painting (painting.py)
# and its reading (names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $SADDLEBACK_WORK (default work/saddleback, git-ignored).
#
#   tools/trailmap/resorts/saddleback/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/saddleback/regen.sh   # also rewrite public/maps/saddleback.jpg
#   FORCE=1 ...                                            # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export SADDLEBACK_WORK=${SADDLEBACK_WORK:-$PWD/work/saddleback}; W=$SADDLEBACK_WORK
mkdir -p "$W"

# 1. the sources, both on skimap.org (the resort's own site turns automated visitors away): this season's PDF, and last
# season's map as a picture, whose painting is twice as sharp
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.pdf" 'https://skimap.org/skimaps/view/51058'
[ -f "$W/map25.png" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map25.png" 'https://skimap.org/skimaps/view/49303'

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" bdf80ea4b670a951005e4a45d2e86b78c41a90dca4d370f515774d559fbe1f08  # 3129083 bytes
check "$W/map25.png" f30bf4b43b80d57f46b85a076b430672b3613bd09cca022ad8d994731f4554f2  # 23222751 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/saddleback/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/saddleback.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py saddleback
