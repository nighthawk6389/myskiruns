#!/bin/bash
# Red River (New Mexico): rebuild the app data (src/data/resorts/red-river/, three map panels) from the resort's three trail
# map PDFs and this folder's reading (names.py, resort.py, panels/<panel>/). Run from anywhere; working files go to
# $RED_RIVER_WORK (default work/red-river, git-ignored).
#
#   tools/trailmap/resorts/red-river/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/red-river/regen.sh   # also rewrite public/maps/red-river-<panel>.jpg
#   FORCE=1 ...                                          # go on although a PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed. report.json is the resort's trail report (status_report.py made it), for
# tools/trailmap/reports/compare.py.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export RED_RIVER_WORK=${RED_RIVER_WORK:-$PWD/work/red-river}; W=$RED_RIVER_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the PDFs https://www.redriverskiarea.com/winter/winter-mountain/interactive-trail-map/ links
# (the same files are on skimap.org: maps 45701, 45702 and 51045)
U=https://www.redriverskiarea.com/upload/photos
[ -f "$W/front.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/front.pdf" $U/page_70_rr_winter_2025_trailmap_final_outl_flt.pdf
[ -f "$W/summit.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/summit.pdf" $U/page_70_new_2025_winter_summit_trailmap_final_outl_flt.pdf
[ -f "$W/base.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/base.pdf" $U/page_70_rr_base_area_winter_2025_outl_flt.pdf

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/front.pdf" acd35dcf7a0196255d0cb4f935efb4e17f984a944033f24472edb7b90dc69af9   # 5122111 bytes
check "$W/summit.pdf" 6ff2ba602a82e11c8f9ead60c34555ac7e2a212749979b76eec0c8665c9a9769  # 4780746 bytes
check "$W/base.pdf" af80af25e52c46c0db3a404d1d31dccd16a65e5a1f137f4408c66419541487ab    # 5093461 bytes

# 2. per panel: the map image, the runs' lines and where each name is printed (prepare.py)
python3 $T/resorts/red-river/prepare.py
if [ -n "$IMAGES" ]; then
  for p in front-side backside base-camp; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/red-river-$p.jpg', quality=78, optimize=True, progressive=True)" &
  done
  wait
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py red-river
