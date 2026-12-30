#!/bin/bash
# Sun Peaks: rebuild the app data (src/data/resorts/sun-peaks/, two map panels) from the resort's 2026-27 alpine trail
# map PDF, its trail status report (report.json), the map's reading (resort.py, panels/<panel>/resort.py) and the
# naming decisions (panels/<panel>/decisions.py). Run from anywhere; working files go to $SUN_PEAKS_WORK (default
# work/sun-peaks, git-ignored).
#
#   tools/trailmap/resorts/sun-peaks/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/sun-peaks/regen.sh   # also rewrite public/maps/sun-peaks-<panel>.jpg
#   FORCE=1 ...                                          # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export SUN_PEAKS_WORK=${SUN_PEAKS_WORK:-$PWD/work/sun-peaks}; W=$SUN_PEAKS_WORK
mkdir -p "$W"

# 1. the source (plain curl): the alpine trail map PDF sunpeaksresort.com's trail-maps page links (skimap.org's map
# 45445 is the same file)
[ -f "$W/sunpeaks_2026-27.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/sunpeaks_2026-27.pdf" \
  'https://www.sunpeaksresort.com/sites/default/files/2026-10/SPR-Alpine-Map-2026-27-Web.pdf'

# the file this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/sunpeaks_2026-27.pdf" 17813076427a3bd2ab90720d7447a96cea2ff15fa73c52296ddd76ea0fa8258f  # 8004678 bytes

# 2. per panel: the map image, the line pieces, the names and the symbols (prepare.py)
python3 $T/resorts/sun-peaks/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  for p in main west-bowl; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/sun-peaks-$p.jpg', quality=76, optimize=True, progressive=True)"
  done
fi

# 3. name every piece of every panel, then the trail list, and per panel the proposals, Claude's reviews and overlays
python3 $T/pdf_resort.py sun-peaks
