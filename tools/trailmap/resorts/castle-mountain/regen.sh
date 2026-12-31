#!/bin/bash
# Castle Mountain Resort (Alberta): rebuild the app data (src/data/resorts/castle-mountain/: one trail list, and per map
# panel in panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's 2025-26 trail map, two JPEGs of
# two photographs each, and its reading (resort.py, names.py, panels/<panel>/resort.py and decisions.py). Run from
# anywhere; working files go to $CASTLE_WORK (default work/castle-mountain, git-ignored).
#
#   tools/trailmap/resorts/castle-mountain/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/castle-mountain/regen.sh   # also rewrite public/maps/castle-mountain-*.jpg
#   FORCE=1 ...                                                # go on although an image's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export CASTLE_WORK=${CASTLE_WORK:-$PWD/work/castle-mountain}; W=$CASTLE_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the 2025-26 maps from skimap.org, 7200 x 3600 px. The resort's own page
# (https://www.skicastle.ca/wintermaps/) shows the same two as 2048 x 1024. check_lines.py also reads the 2023 PDF of
# The Chutes (skimap.org map 28029, as chutes_2023.pdf), which the data doesn't need
U=https://skimap.org/skimaps/view
[ -f "$W/gravenstafel_2025-26.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/gravenstafel_2025-26.jpg" $U/38072
[ -f "$W/haig_2025-26.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/haig_2025-26.jpg" $U/38071

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/gravenstafel_2025-26.jpg" 3c7fd8fe28b8091bec10047ac989f236c9d2f6d231e3bee36a2a18f565a29f5d  # 6644990 bytes
check "$W/haig_2025-26.jpg" b810180c36b0bf8cd3680eb7e11affdb89d8260ea8faf5ed6d15b6074d212e96  # 5676574 bytes

# 2. per panel: the photograph, the lines read on it (routed along the drawn ones) and the names (prepare.py)
python3 $T/resorts/castle-mountain/prepare.py
if [ -n "$IMAGES" ]; then
  for p in front chutes huckleberry haig; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/castle-mountain-$p.jpg', quality=88, subsampling=0, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py castle-mountain
