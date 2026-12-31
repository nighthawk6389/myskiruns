#!/bin/bash
# Monarch Mountain (Colorado): rebuild the app data (src/data/resorts/monarch/: one trail list, and per map panel in
# panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's three 2025-26 trail maps and their reading
# (resort.py, lines.py, names.py, panels/<panel>/resort.py and decisions.py). Run from anywhere; working files go to
# $MONARCH_WORK (default work/monarch, git-ignored).
#
#   tools/trailmap/resorts/monarch/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/monarch/regen.sh   # also rewrite public/maps/monarch-*.jpg
#   FORCE=1 ...                                        # go on although a PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export MONARCH_WORK=${MONARCH_WORK:-$PWD/work/monarch}; W=$MONARCH_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the three PDFs on https://skimonarch.com/mountain-maps/. skimap.org has the same files as maps
# 36835, 36836 (Mirkwood) and 36837 (No Name)
U=https://skimonarch.com/wp-content/uploads/2025/09
[ -f "$W/front.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/front.pdf" "$U/Frontside.pdf"
[ -f "$W/noname.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/noname.pdf" "$U/No-NAME.pdf"
[ -f "$W/mirkwood.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/mirkwood.pdf" "$U/Mirkwood.pdf"

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/front.pdf" 23138f8fa494dcd646f28e8c936557d3435a088fa67b7b209279fb3dc31392f3  # 7728748 bytes
check "$W/noname.pdf" 2770b4044380efb09a759a95a4d37c22150288abff74ab11511bd7fbaa3dbc64  # 6261954 bytes
check "$W/mirkwood.pdf" 5e45b194d07310f084e0e0b77dcd3e29cfb0dbe3cb22206fbd7b8e1818536f31  # 3809277 bytes

# 2. per panel: the picture, the drawn lines and the names (prepare.py)
python3 $T/resorts/monarch/prepare.py
if [ -n "$IMAGES" ]; then
  for p in front noname mirkwood; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').save('public/maps/monarch-$p.jpg', quality=88, subsampling=0, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py monarch
