#!/bin/bash
# Gore Mountain: rebuild the app data (src/data/resorts/gore/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from this season's flattened trail map PDF, the 2022-23 export of the same painting (its lines, names,
# symbols and the painting bare), the map's reading (resort.py, slopes.py, letters.json) and the naming decisions
# (decisions.py). Run from anywhere; working files go to $GORE_WORK (default work/gore, git-ignored).
#
#   tools/trailmap/resorts/gore/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/gore/regen.sh   # also rewrite public/maps/gore.jpg
#   FORCE=1 ...                                     # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export GORE_WORK=${GORE_WORK:-$PWD/work/gore}; W=$GORE_WORK
mkdir -p "$W"

# 1. the sources (plain curl), both from skimap.org's archive, as goremountain.com answers scripts with a challenge
#    page: the 2025-26 trail map PDF (map 36591; its second page is the map, one image) and the 2022-23 one (map
#    23116; its lines, names and symbols live)
[ -f "$W/gore_2025-26.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/gore_2025-26.pdf" \
  https://files.skimap.org/vbxeaomxfa3ey9gdx2e7p58g037k.pdf
[ -f "$W/gore_2022-23.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/gore_2022-23.pdf" \
  https://files.skimap.org/r0b9wxh95z63i7n76vj5btg43no6.pdf

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/gore_2025-26.pdf" 0b99c74f0e17de05e5db0b8fd327d766f48c7f6c3b6282786fa7369475e19da2
check "$W/gore_2022-23.pdf" aa9f35421306b8abf68eba554f69c17026fda977a875ac0f5f8739ec63c71f71

# 2. the map image, the line pieces, the unlined slopes' middles, the names and the symbols (prepare.py)
python3 $T/resorts/gore/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.MAX_IMAGE_PIXELS = None; Image.open('$W/map.png').convert('RGB').save('public/maps/gore.jpg', quality=82, optimize=True, progressive=True)"
fi

# 3. name every piece, then the trail list, proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py gore
