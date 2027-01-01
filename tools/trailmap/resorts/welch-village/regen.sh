#!/bin/bash
# Welch Village (Minnesota): rebuild the app data (src/data/resorts/welch-village/: one trail list, and per map panel in
# panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's two 2026-27 trail maps and their reading
# (resort.py, lines.py, names.py, panels/<panel>/resort.py and decisions.py). Run from anywhere; working files go to
# $WELCH_WORK (default work/welch-village, git-ignored).
#
#   tools/trailmap/resorts/welch-village/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/welch-village/regen.sh   # also rewrite public/maps/welch-village-*.jpg
#   FORCE=1 ...                                              # go on although a file's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export WELCH_WORK=${WELCH_WORK:-$PWD/work/welch-village}; W=$WELCH_WORK
mkdir -p "$W"

# 1. the sources (plain curl), both on https://www.welchvillage.com/trail-map/: the front side's picture, and the PDF for the Back Bowl's
U=https://www.welchvillage.com/wp-content/uploads
[ -f "$W/front.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/front.jpg" "$U/2026/09/welch-village-trail-map-2025.jpg"
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.pdf" "$U/2026/10/Welch-Village-Trail-Map-2026.pdf"

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/front.jpg" 3eaf74b0e83cd24fb23bbe1daee74ede759e801852dbc4b30461fce2b8f7ffac  # 491318 bytes
check "$W/map.pdf" 4f60b4ad825bb60aedb466489dc7462140628e142f92e7e61892d563b3b79dee  # 1075477 bytes

# 2. per panel: the picture, the drawn lines and the names (prepare.py)
python3 $T/resorts/welch-village/prepare.py
if [ -n "$IMAGES" ]; then
  for p in front back; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').save('public/maps/welch-village-$p.jpg', quality=88, subsampling=0, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py welch-village
