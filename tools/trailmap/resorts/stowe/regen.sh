#!/bin/bash
# Stowe: rebuild the app data (src/data/resorts/stowe/) from the resort's 2026-27 trail map PDF and last season's record
# (last_season.json: the readers' names and a person's review of every trail), which build.py lays on it. Run from
# anywhere; working files go to $STOWE_WORK (default work/stowe, git-ignored).
#
#   tools/trailmap/resorts/stowe/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/stowe/regen.sh   # also rewrite public/maps/stowe.jpg
#   FORCE=1 ...                                      # go on although the PDF's SHA-256 differs (a new edition)
#
# trails.ts is hand-kept (seed_roster.py wrote it from the printed labels). A person's reviews made on this map are kept.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
export STOWE_WORK=${STOWE_WORK:-$PWD/work/stowe}; W=$STOWE_WORK
mkdir -p "$W"

# 1. the source (plain curl): the resort's PDF as skimap.org keeps it (map 49172)
[ -f "$W/stowe_2026-27.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/stowe_2026-27.pdf" 'https://skimap.org/skimaps/view/49172'

# the file this data was built from: another file (a new edition) stops the rebuild until its lines are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its lines" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/stowe_2026-27.pdf" 357abb3b0c323a8cac384b10a2d0164b559fee4e2310682c83164cca24caaebb  # 22689158 bytes

# 2. the image, the lines, the proposals and the reviews; then the overlays (which read the image's size)
python3 tools/trailmap/resorts/stowe/build.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.MAX_IMAGE_PIXELS = None; Image.open('$W/map.png').convert('RGB').save('public/maps/stowe.jpg', quality=82, optimize=True, progressive=True)"
fi
npm run -s trails:apply -- --resort stowe
