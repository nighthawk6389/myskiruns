#!/bin/bash
# RED Mountain Resort (Rossland, BC): rebuild the app data (src/data/resorts/red-mountain/: one trail list, and per map
# panel in panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's 2024-25 trail map PDF and its
# reading (resort.py, names.py, panels/<panel>/resort.py and decisions.py). Run from anywhere; working files go to
# $RED_WORK (default work/red-mountain, git-ignored).
#
#   tools/trailmap/resorts/red-mountain/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/red-mountain/regen.sh   # also rewrite public/maps/red-mountain-*.jpg
#   FORCE=1 ...                                             # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export RED_WORK=${RED_WORK:-$PWD/work/red-mountain}; W=$RED_WORK
mkdir -p "$W"

# 1. the source (plain curl): the 2024-25 PDF from skimap.org (map 30096). The 2025-26 one there (map 36741) has the
# same three paintings, with the same runs, as smaller and lossy JPEGs
U=https://skimap.org/skimaps/view/30096
[ -f "$W/red_2024-25.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/red_2024-25.pdf" "$U"

# the file this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/red_2024-25.pdf" 39026bafc4a5383273e7c96631688f550e3c0f33274d3beafb52e489d63bc1a0  # 3030850 bytes

# 2. per panel: the map image, the lines read on it (routed along the drawn ones) and the names (prepare.py)
python3 $T/resorts/red-mountain/prepare.py
if [ -n "$IMAGES" ]; then
  for p in front south north; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/red-mountain-$p.jpg', quality=93, subsampling=0, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py red-mountain
