#!/bin/bash
# Kirkwood: rebuild the app data (src/data/resorts/kirkwood/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from the resort's trail map PDF, the 2022-23 PDF of the same painting (a sharper copy of it), the map's
# reading (resort.py, slopes.py, letters.json) and the naming decisions (decisions.py). Run from anywhere; working
# files go to $KIRKWOOD_WORK (default work/kirkwood, git-ignored).
#
#   tools/trailmap/resorts/kirkwood/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/kirkwood/regen.sh   # also rewrite public/maps/kirkwood.jpg
#   FORCE=1 ...                                         # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export KIRKWOOD_WORK=${KIRKWOOD_WORK:-$PWD/work/kirkwood}; W=$KIRKWOOD_WORK
mkdir -p "$W"

# 1. the sources: the PDF the resort's trail-map page links (its site needs headless Chromium: fetch_pdf.cjs), or the
#    identical file in skimap.org's archive (map 38415) by plain curl; and the 2022-23 PDF, skimap.org's map 23768
[ -f "$W/kirkwood_2025-26.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/kirkwood_2025-26.pdf" \
  https://skimap.org/skimaps/view/38415 || node $T/fetch_pdf.cjs \
  https://www.kirkwood.com/the-mountain/about-the-mountain/trail-map.aspx \
  https://www.kirkwood.com/-/aemasset/sitecore/kirkwood/maps/winter-2025-2026/20251202_KW_winter-trail_map_001.pdf \
  "$W/kirkwood_2025-26.pdf"
[ -f "$W/kirkwood_2022-23.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/kirkwood_2022-23.pdf" \
  https://skimap.org/skimaps/view/23768

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/kirkwood_2025-26.pdf" 91f93033918b750e5ec6fc0cefbb33b0facf17a99ac37f0e02d8edba732cf8ff
check "$W/kirkwood_2022-23.pdf" 5dba800eb95b4c85f98cb36330307e6a576d108f7c5e18359451618c5d85b9e9

# 2. the map image, the slopes' middles, the names and the symbols (prepare.py)
python3 $T/resorts/kirkwood/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.MAX_IMAGE_PIXELS = None; Image.open('$W/map.png').convert('RGB').save('public/maps/kirkwood.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py kirkwood
