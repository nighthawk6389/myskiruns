#!/bin/bash
# Donner Ski Ranch (California): rebuild the app data (src/data/resorts/donner-ski-ranch/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its trail map's PDF and its reading (lines.py, names.py, resort.py, decisions.py). Run from anywhere;
# working files go to $DONNER_SKI_RANCH_WORK (default work/donner-ski-ranch, git-ignored).
#
#   tools/trailmap/resorts/donner-ski-ranch/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/donner-ski-ranch/regen.sh   # also rewrite public/maps/donner-ski-ranch.jpg
#   FORCE=1 ...                                        # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export DONNER_SKI_RANCH_WORK=${DONNER_SKI_RANCH_WORK:-$PWD/work/donner-ski-ranch}; W=$DONNER_SKI_RANCH_WORK
mkdir -p "$W"

# 1. the source (plain curl), "View the trail map" on https://www.donnerskiranch.com/liftstatus; the trail map page's own download
# (/s/Trail-Map-Jpeg.png) is the same map as a picture of 872 px
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.pdf" https://www.donnerskiranch.com/s/DSR_TrailMap-23-24.pdf

# the file this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" cb404b9e5edc419f1516fe63d8b79f565640c04cb13e63b7366047c1b434892b  # 4000040 bytes

# 2. the image, and the runs' lines, checked against the map's key and numbers (prepare.py)
python3 $T/resorts/donner-ski-ranch/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/donner-ski-ranch.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py donner-ski-ranch
