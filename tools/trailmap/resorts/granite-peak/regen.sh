#!/bin/bash
# Granite Peak (Wisconsin): rebuild the app data (src/data/resorts/granite-peak/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from its September 2025 trail map PDF and its reading (lines.py, names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $GRANITE_PEAK_WORK (default work/granite-peak, git-ignored).
#
#   tools/trailmap/resorts/granite-peak/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/granite-peak/regen.sh   # also rewrite public/maps/granite-peak.jpg
#   FORCE=1 ...                                            # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export GRANITE_PEAK_WORK=${GRANITE_PEAK_WORK:-$PWD/work/granite-peak}; W=$GRANITE_PEAK_WORK
mkdir -p "$W"

# 1. the source, linked from https://www.skigranitepeak.com/mountain-info/trail-map-mountain-stats (plain curl)
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' \
  -o "$W/map.pdf" 'https://www.skigranitepeak.com/sites/default/files/2025-11/GRANITE%20PEAK-01.6%2009292025forWEBkey.pdf'

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" adb8320c1c63f114a4637650ce3e4fa47dcf7bfbeb5ba01447d7d9071b29b0ff  # 12057792 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/granite-peak/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/granite-peak.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py granite-peak
