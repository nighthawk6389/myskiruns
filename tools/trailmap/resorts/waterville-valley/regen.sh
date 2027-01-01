#!/bin/bash
# Waterville Valley (New Hampshire): rebuild the app data (src/data/resorts/waterville-valley/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its 2025-26 trail map and its reading (names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $WATERVILLE_WORK (default work/waterville-valley, git-ignored).
#
#   tools/trailmap/resorts/waterville-valley/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/waterville-valley/regen.sh   # also rewrite public/maps/waterville-valley.jpg
#   FORCE=1 ...                                                 # go on although the source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export WATERVILLE_WORK=${WATERVILLE_WORK:-$PWD/work/waterville-valley}; W=$WATERVILLE_WORK
mkdir -p "$W"

# 1. the sources: this season's map (the "DOWNLOAD TRAIL MAP" link on https://www.waterville.com/snow-report-maps), and two older editions
# of the same painting from skimap.org: 2024's, twice the size, and 2016's, without the boxes over it
get() { [ -f "$W/$1" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$1" "$2"; }
get now.jpg 'https://www.waterville.com/s/Alpine-Trail-Map-With-Night-Ski_Brochure-Front_2526-sgba.jpg'
get sharp.jpg 'https://skimap.org/skimaps/view/29918'
get bare.jpg 'https://skimap.org/skimaps/view/12818'

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/now.jpg" 8caed24718b6b9605bac386eb39cc0cb7056ecd8f1039d5d8dcc2b8cdeea4d1a  # 4689907 bytes
check "$W/sharp.jpg" 793f14926f900c99de349bdd23ddcb2226e0c435d0667ccf53125f13d8631085  # 13587235 bytes
check "$W/bare.jpg" 78a34e6ff16fa645aa0b3eb4a28b1967e81f75467b5ea74a4726c497e8cadb7e  # 3463831 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/waterville-valley/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').save('public/maps/waterville-valley.jpg', quality=90, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py waterville-valley
