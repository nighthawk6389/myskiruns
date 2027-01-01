#!/bin/bash
# Holiday Valley (New York): rebuild the app data (src/data/resorts/holiday-valley/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its trail map and its reading (names.py, resort.py, decisions.py). Run from anywhere;
# working files go to $HOLIDAY_VALLEY_WORK (default work/holiday-valley, git-ignored).
#
#   tools/trailmap/resorts/holiday-valley/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/holiday-valley/regen.sh   # also rewrite public/maps/holiday-valley.jpg
#   FORCE=1 ...                                               # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export HOLIDAY_VALLEY_WORK=${HOLIDAY_VALLEY_WORK:-$PWD/work/holiday-valley}; W=$HOLIDAY_VALLEY_WORK
mkdir -p "$W"

# 1. the sources: the map is skimap.org's copy, 4000 x 2000. The resort's own PDF (on https://www.holidayvalley.com/resort-maps/) is the
# same picture at half the size, one JPEG: compared px by px, only the compression differs. It is fetched to see whether it has changed.
[ -f "$W/skimap-24578.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/skimap-24578.jpg" https://skimap.org/skimaps/view/24578
[ -f "$W/holiday-valley-trail-map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/holiday-valley-trail-map.pdf" \
  https://www.holidayvalley.com/uploaded/trail-map/holiday-valley-trail-map.pdf

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/skimap-24578.jpg" aa287b98523a66bfbb3f76f3a31812658da25058ab607545fc84a6c14538711f  # 2021767 bytes
check "$W/holiday-valley-trail-map.pdf" ff2cfc1c941f5f7f092c1ae1d1d26384b07f437faaec9fbea34482f187663d6a  # 400077 bytes

# 2. the image, the lines read on it (the drawn ones routed along their ink) and the names (prepare.py)
python3 $T/resorts/holiday-valley/prepare.py
if [ -n "$IMAGES" ]; then cp "$W/skimap-24578.jpg" public/maps/holiday-valley.jpg; fi  # the file as it is

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py holiday-valley
