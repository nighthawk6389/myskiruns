#!/bin/bash
# Mont-Sainte-Anne: rebuild the app data (src/data/resorts/mont-sainte-anne/, three map panels) from the resort's two
# trail map PDFs and this folder's readings (resort.py, panels/<panel>/resort.py and decisions.py). Run from anywhere;
# working files go to $MONT_SAINTE_ANNE_WORK (default work/mont-sainte-anne, git-ignored).
#
#   tools/trailmap/resorts/mont-sainte-anne/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/mont-sainte-anne/regen.sh   # also rewrite public/maps/mont-sainte-anne-<panel>.jpg
#   FORCE=1 ...                                                 # go on although a PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed. report.json is the resort's trail report (status_report.py made it), for
# tools/trailmap/reports/compare.py.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export MONT_SAINTE_ANNE_WORK=${MONT_SAINTE_ANNE_WORK:-$PWD/work/mont-sainte-anne}; W=$MONT_SAINTE_ANNE_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the PDFs https://mont-sainte-anne.com/en/alpine-skiing-trail-maps/ links
U=https://mont-sainte-anne.com/wp-content/uploads
[ -f "$W/sud.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/sud.pdf" $U/2026/12/sud-2.pdf
[ -f "$W/nord.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/nord.pdf" $U/2024/01/Nord.pdf

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/sud.pdf" ceacf075cd333c5d7999ff3d4333f48cdce5c2838f15fef3afebe1513033c223   # 52014827 bytes
check "$W/nord.pdf" 3dc61d85a5c48eb84e16fbd577cbaa0bcfeaa33209cf40a88eff69b78644e245  # 10830680 bytes

# 2. per panel: the map image, the line pieces with their runs' names, the names and the symbols (prepare.py)
python3 $T/resorts/mont-sainte-anne/prepare.py
if [ -n "$IMAGES" ]; then
  for p in south north summit; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/mont-sainte-anne-$p.jpg', quality=78, optimize=True, progressive=True)" &
  done
  wait
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py mont-sainte-anne
