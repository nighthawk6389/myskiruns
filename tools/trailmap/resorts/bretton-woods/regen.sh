#!/bin/bash
# Bretton Woods: rebuild the app data (src/data/resorts/bretton-woods/: one trail list, and per map panel in
# panels/<panel>/ its pieces, proposals, reviews and overlays) from the 2026-27 trail map PDF, the map's reading
# (resort.py, names.py, panels/<panel>/resort.py, report.json) and the naming decisions
# (panels/<panel>/decisions.py). Run from anywhere; working files go to $BRETTON_WOODS_WORK (default
# work/bretton-woods, git-ignored).
#
#   tools/trailmap/resorts/bretton-woods/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/bretton-woods/regen.sh   # also rewrite public/maps/bretton-woods-*.jpg
#   FORCE=1 ...                                              # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export BRETTON_WOODS_WORK=${BRETTON_WOODS_WORK:-$PWD/work/bretton-woods}; W=$BRETTON_WOODS_WORK
mkdir -p "$W"

# 1. the source (plain curl): the alpine trail map PDF brettonwoods.com's maps page links, or the identical file in
#    skimap.org's archive (map 49287)
[ -f "$W/bw_2026-27.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/bw_2026-27.pdf" \
  https://www.brettonwoods.com/content/uploads/2026/11/BW_AlpineTrailMap_2026-27-JustMap.pdf ||
  curl -sSfL -A 'Mozilla/5.0' -o "$W/bw_2026-27.pdf" https://skimap.org/skimaps/view/49287

# the file this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/bw_2026-27.pdf" 67684f765f9d4619ad1fe8c57c6a636e9082cc17cbee7372b632e940c1c2ce75  # 14520985 bytes

# 2. per panel: the map image, the lines read on it (routed along the painted ones) and the names (prepare.py)
python3 $T/resorts/bretton-woods/prepare.py
if [ -n "$IMAGES" ]; then
  for p in main rosebrook-glades; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/bretton-woods-$p.jpg', quality=82, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py bretton-woods
