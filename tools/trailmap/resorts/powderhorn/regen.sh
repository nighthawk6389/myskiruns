#!/bin/bash
# Powderhorn (Colorado): rebuild the app data (src/data/resorts/powderhorn/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its 2022-23 trail map PDF, last season's sharper copy of the painting under it (the
# 2021-22 PDF) and the map's reading (lines.py, names.py, resort.py, decisions.py). Run from anywhere; working files go to
# $POWDERHORN_WORK (default work/powderhorn, git-ignored).
#
#   tools/trailmap/resorts/powderhorn/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/powderhorn/regen.sh   # also rewrite public/maps/powderhorn.jpg
#   FORCE=1 ...                                           # go on although a PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export POWDERHORN_WORK=${POWDERHORN_WORK:-$PWD/work/powderhorn}; W=$POWDERHORN_WORK
mkdir -p "$W"

# 1. the sources, from skimap.org's archive (www.powderhorn.com turns automated visitors away)
[ -f "$W/map_2022-23.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map_2022-23.pdf" https://skimap.org/skimaps/view/27918
[ -f "$W/map_2021-22.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map_2021-22.pdf" https://skimap.org/skimaps/view/22014

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map_2022-23.pdf" 318216b2f370cc13e7b91eb451413824b5f9d511256b491684d4c8404295e881  # 915097 bytes
check "$W/map_2021-22.pdf" 1e16d7de10bdfec0b82f28d006c10e56e861a974d6586f2c1c2196313fd207c6  # 1576021 bytes

# 2. the image, and the runs' lines joined through their printed names (prepare.py)
python3 $T/resorts/powderhorn/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/powderhorn.jpg', quality=82, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py powderhorn
