#!/bin/bash
# Panorama: rebuild the app data (src/data/resorts/panorama/, two map panels) from the resort's trail map PDF, its daily
# snow report (report.json), the map's reading (resort.py, panels/<panel>/resort.py) and the naming decisions
# (panels/<panel>/decisions.py). Run from anywhere; working files go to $PANORAMA_WORK (default work/panorama,
# git-ignored).
#
#   tools/trailmap/resorts/panorama/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/panorama/regen.sh   # also rewrite public/maps/panorama-<panel>.jpg
#   FORCE=1 ...                                         # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export PANORAMA_WORK=${PANORAMA_WORK:-$PWD/work/panorama}; W=$PANORAMA_WORK
mkdir -p "$W"

# 1. the source (plain curl): skimap.org's copy of the trail map PDF (map 29614, exported in September 2024).
# panoramaresort.com's map page still shows this edition in the 2026-27 season, on issuu, with no file to download
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.pdf" 'https://skimap.org/skimaps/view/29614'

# the file this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" 64209e59cae3a286a920e923db4525c7f24f14d21a5ad2aad1a1664c0448295c  # 6892596 bytes

# 2. per panel: the map image, the line pieces, the names and the symbols (prepare.py)
python3 $T/resorts/panorama/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  for p in main taynton-bowl; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/panorama-$p.jpg', quality=80, optimize=True, progressive=True)" &
  done
  wait
fi

# 3. name every piece of every panel, then the trail list, and per panel the proposals, Claude's reviews and overlays
python3 $T/pdf_resort.py panorama
