#!/bin/bash
# The Highlands (Michigan): rebuild the app data (src/data/resorts/the-highlands/: trails.ts, linePolylines,
# trailProposals, trailReviews, trailPaths) from its winter trail map PDF, its 2023 one's sharper copy of the same
# painting (prepare.py) and its reading (names.py, resort.py, decisions.py). Run from anywhere; working files go to
# $THE_HIGHLANDS_WORK (default work/the-highlands, git-ignored).
#
#   tools/trailmap/resorts/the-highlands/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/the-highlands/regen.sh   # also rewrite public/maps/the-highlands.jpg
#   FORCE=1 ...                                               # go on although a PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export THE_HIGHLANDS_WORK=${THE_HIGHLANDS_WORK:-$PWD/work/the-highlands}; W=$THE_HIGHLANDS_WORK
mkdir -p "$W"

# 1. the sources: the PDF the resort links on https://www.highlandsharborsprings.com/resort-maps (skimap.org's 30770 is
# the same file), and the 2023 one on skimap.org, whose painting is half as large again
[ -f "$W/map.pdf" ] || curl -sSfL -o "$W/map.pdf" 'https://cdn.sanity.io/files/ud45da4u/the-highlands/2b808578555a4836d020ceb9c975fea82cfbef39.pdf'
[ -f "$W/map23.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map23.pdf" 'https://skimap.org/skimaps/view/28560'

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" 25ae8f888b825e5528b4481222e4b4b9b18df6044c3d6a10939f372ac3371742  # 585451 bytes
check "$W/map23.pdf" 1591d7a7a529b369c8222cb0db63e3f0af0e721aba0c6a775925fc8843cb47fb  # 2070837 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/the-highlands/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/the-highlands.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py the-highlands
