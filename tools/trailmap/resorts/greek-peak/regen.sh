#!/bin/bash
# Greek Peak (New York): rebuild the app data (src/data/resorts/greek-peak/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its 2026-27 winter trail map (prepare.py) and its reading (names.py, resort.py,
# decisions.py). Run from anywhere; working files go to $GREEK_PEAK_WORK (default work/greek-peak, git-ignored).
#
#   tools/trailmap/resorts/greek-peak/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/greek-peak/regen.sh   # also rewrite public/maps/greek-peak.jpg
#   FORCE=1 ...                                            # go on although an image's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export GREEK_PEAK_WORK=${GREEK_PEAK_WORK:-$PWD/work/greek-peak}; W=$GREEK_PEAK_WORK
mkdir -p "$W"

# 1. the sources: the two cuts of the map https://www.greekpeak.net/ski-ride/current-conditions/ shows (skimap.org's 45684
# is the full one)
for f in GPwintertrailmap26-27 GPwintertrailmap26-27_full; do
  [ -f "$W/$f.png" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$f.png" "https://www.greekpeak.net/wp-content/uploads/2026/10/$f.png"
done

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/GPwintertrailmap26-27.png" 0c268203c22ea7216b6e45b0db7ab1bfd864e881ee101495ce21634c3a37140d  # 1680580 bytes
check "$W/GPwintertrailmap26-27_full.png" 3d6b4a69e450c4e12dafa888d2208e767883aff6c4620d3320be54240b9c325b  # 2630288 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/greek-peak/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/greek-peak.jpg', quality=90, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py greek-peak
