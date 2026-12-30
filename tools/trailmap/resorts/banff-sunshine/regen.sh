#!/bin/bash
# Banff Sunshine: rebuild the app data (src/data/resorts/banff-sunshine/, three map panels) from the resort's trail map
# PDFs, its lifts & trails report (report.json), the maps' reading (resort.py, panels/<panel>/resort.py) and the
# naming decisions (panels/<panel>/decisions.py). Run from anywhere; working files go to $BANFF_SUNSHINE_WORK (default
# work/banff-sunshine, git-ignored).
#
#   tools/trailmap/resorts/banff-sunshine/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/banff-sunshine/regen.sh   # also rewrite public/maps/banff-sunshine-<panel>.jpg
#   FORCE=1 ...                                          # go on although the SHA-256 of a PDF differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export BANFF_SUNSHINE_WORK=${BANFF_SUNSHINE_WORK:-$PWD/work/banff-sunshine}; W=$BANFF_SUNSHINE_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the PDFs skibanff.com's trail-maps page links (its fourth, the Village & Base Area map,
# draws no runs)
BASE=https://www.skibanff.com/sites/default/files/2026-07
get() { [ -f "$W/$1.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$1.pdf" "$BASE/$2"; }
get goats-eye 25_TrailMap_GoatsEye_web.pdf
get lookout SSV25_TrailMap_LookOut_web.pdf
get standish SSV25_TrailMap_Standish_web.pdf

# the file this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/goats-eye.pdf" 11cc47881ca9310c69f1d1ba35645b830e9b8a968055b08b4782824295899043  # 2634637 bytes
check "$W/lookout.pdf" af71629e087de8c4b01cf59739d5bbfd0ec532afe421d0a90af6fdb236621403  # 2382915 bytes
check "$W/standish.pdf" a695d88ef2d3a399a918a1ec636cec4d65a59510c289e2ad1c13a4d401fb8b4d  # 1251277 bytes

# 2. per panel: the map image, the line pieces, the names and the symbols (prepare.py)
python3 $T/resorts/banff-sunshine/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  for p in goats-eye lookout standish; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/banff-sunshine-$p.jpg', quality=76, optimize=True, progressive=True)"
  done
fi

# 3. name every piece of every panel, then the trail list, and per panel the proposals, Claude's reviews and overlays
python3 $T/pdf_resort.py banff-sunshine
