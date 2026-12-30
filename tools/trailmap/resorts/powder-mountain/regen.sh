#!/bin/bash
# Powder Mountain: rebuild the app data (src/data/resorts/powder-mountain/: one trail list, and per map panel in
# panels/<panel>/ its pieces, proposals, reviews and overlays) from the 2026-27 trail map PDF, the map's reading
# (resort.py, names.py, panels/<panel>/resort.py, report.json) and the naming decisions
# (panels/<panel>/decisions.py). Run from anywhere; working files go to $POWDER_MOUNTAIN_WORK (default
# work/powder-mountain, git-ignored).
#
#   tools/trailmap/resorts/powder-mountain/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/powder-mountain/regen.sh   # also rewrite public/maps/powder-mountain-*.jpg
#   FORCE=1 ...                                              # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export POWDER_MOUNTAIN_WORK=${POWDER_MOUNTAIN_WORK:-$PWD/work/powder-mountain}; W=$POWDER_MOUNTAIN_WORK
mkdir -p "$W"

# 1. the source (plain curl): the trail map PDF powdermountain.com/trail-map links, or the identical file in skimap.org's
#    archive (map 50808)
[ -f "$W/pm_2026-27.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/pm_2026-27.pdf" \
  https://powdermountain.cdn.prismic.io/powdermountain/0TpQ90zCdnCmSfcl_PM_2627_TrailMap_Digital.pdf ||
  curl -sSfL -A 'Mozilla/5.0' -o "$W/pm_2026-27.pdf" https://skimap.org/skimaps/view/50808

# the file this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/pm_2026-27.pdf" 2b7c4da5889a0ec047dc262ec0259b30ac1bdf35f7dd9448e67ddc9b3b7f257d  # 5415879 bytes

# 2. per panel: the map image, the lines read on it (routed along the painted ones) and the names (prepare.py)
python3 $T/resorts/powder-mountain/prepare.py
if [ -n "$IMAGES" ]; then
  for p in upper lower; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/powder-mountain-$p.jpg', quality=82, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py powder-mountain
