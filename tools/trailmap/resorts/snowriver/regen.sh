#!/bin/bash
# Snowriver (Michigan): rebuild the app data (src/data/resorts/snowriver/, two map panels) from its September 2025 trail map PDF and its
# reading (lines.py, names.py, resort.py, panels/<panel>/decisions.py). Run from
# anywhere; working files go to $SNOWRIVER_WORK (default work/snowriver, git-ignored).
#
#   tools/trailmap/resorts/snowriver/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/snowriver/regen.sh   # also rewrite public/maps/snowriver-<panel>.jpg
#   FORCE=1 ...                                            # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export SNOWRIVER_WORK=${SNOWRIVER_WORK:-$PWD/work/snowriver}; W=$SNOWRIVER_WORK
mkdir -p "$W"

# 1. the source, linked from https://www.snowriver.com/mountain-info/trail-map-mountain-stats (plain curl)
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' \
  -o "$W/map.pdf" 'https://www.snowriver.com/sites/default/files/2025-11/SNOWRIVER-01.5%2009292025forWEB.pdf'

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" 4ba3fad2eb03623f41bee1cac9d84fba273478ed91438e5485c93a4ed2a3427c  # 6398974 bytes

# 2. per panel: the image, and the runs' lines (prepare.py)
python3 $T/resorts/snowriver/prepare.py
if [ -n "$IMAGES" ]; then
  for p in jackson-creek black-river; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/snowriver-$p.jpg', quality=82, optimize=True, progressive=True)" &
  done
  wait
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py snowriver
