#!/bin/bash
# Red Lodge Mountain (Montana): rebuild the app data (src/data/resorts/red-lodge/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from its 2025-26 trail map and its reading (lines.py, names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $RED_LODGE_WORK (default work/red-lodge, git-ignored).
#
#   tools/trailmap/resorts/red-lodge/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/red-lodge/regen.sh   # also rewrite public/maps/red-lodge.jpg
#   FORCE=1 ...                                            # go on although a PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export RED_LODGE_WORK=${RED_LODGE_WORK:-$PWD/work/red-lodge}; W=$RED_LODGE_WORK
mkdir -p "$W"

# 1. the sources: this season's PDF, linked from https://www.redlodgemountain.com/mountain/the-mountain/, and the 2024 one, the same
# artwork twice as sharp, from https://skimap.org/skimaps/view/29922 (plain curl)
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' \
  -o "$W/map.pdf" 'https://www.redlodgemountain.com/wp-content/uploads/RLM-2025-26-Map.pdf'
[ -f "$W/map24.pdf" ] || curl -sSfL -A 'Mozilla/5.0' \
  -o "$W/map24.pdf" 'https://files.skimap.org/6e9r8f4xyoajavbye47ygzlfesp7.pdf'

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" fbca183d0c762bdd1cc21b706f2bfc1d2d0ff2cce8a5e20758bba9b4b7890160  # 2797626 bytes
check "$W/map24.pdf" 86ff81dca75198ae3341d815732f6d835db5a5d303f8c4b44c9dd7ce4672793a  # 22394810 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/red-lodge/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').save('public/maps/red-lodge.jpg', quality=90, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py red-lodge
