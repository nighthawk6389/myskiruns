#!/bin/bash
# Ski Cooper (Leadville, Colorado): rebuild the app data (src/data/resorts/ski-cooper/: one trail list, and per map panel in
# panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's two trail map images, its trail report
# (report.json) and the map's reading (resort.py, names.py, panels/<panel>/resort.py and decisions.py). Run from anywhere;
# working files go to $SKI_COOPER_WORK (default work/ski-cooper, git-ignored).
#
#   tools/trailmap/resorts/ski-cooper/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/ski-cooper/regen.sh   # also rewrite public/maps/ski-cooper-*.jpg
#   FORCE=1 ...                                           # go on although an image's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export SKI_COOPER_WORK=${SKI_COOPER_WORK:-$PWD/work/ski-cooper}; W=$SKI_COOPER_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the two images skicooper.com/mountain-stats-map/ shows, of January 2025 and still the season
# 2026-27's: the daily grooming maps of skicooper.com/snow-trail-report/ are drawn over them (skimap.org's 32635 and 32636
# are the same files)
U=https://www.skicooper.com/wp-content/uploads/2025/01
for f in historic-ski-cooper.jpg tennessee-creek-basin2.jpg; do
  [ -f "$W/$f" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$f" "$U/$f"
done

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/historic-ski-cooper.jpg" a334b67f226d2e68ebc4821be625e685c90dd7f438c3b19a020c115a1f05579c  # 1254406 bytes
check "$W/tennessee-creek-basin2.jpg" e1b96a265d1073bb5e476d4f2a67cce81faf3556cc8677dd8566fb0bec3b9f52  # 920395 bytes

# 2. per panel: the map image, the lines read on it (routed along the drawn ones) and the names (prepare.py)
python3 $T/resorts/ski-cooper/prepare.py
if [ -n "$IMAGES" ]; then
  cp "$W/historic-ski-cooper.jpg" public/maps/ski-cooper-front.jpg  # the resort's own files, as they are
  cp "$W/tennessee-creek-basin2.jpg" public/maps/ski-cooper-tennessee.jpg
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py ski-cooper
