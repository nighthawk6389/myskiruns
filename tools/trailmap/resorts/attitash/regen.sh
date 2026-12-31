#!/bin/bash
# Attitash (New Hampshire): rebuild the app data (src/data/resorts/attitash/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from its 2025-26 trail map and its reading (lines.py, names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $ATTITASH_WORK (default work/attitash, git-ignored).
#
#   tools/trailmap/resorts/attitash/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/attitash/regen.sh   # also rewrite public/maps/attitash.jpg
#   FORCE=1 ...                                            # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export ATTITASH_WORK=${ATTITASH_WORK:-$PWD/work/attitash}; W=$ATTITASH_WORK
mkdir -p "$W"

# 1. the sources: this season's image, the one on https://www.attitash.com/the-mountain/about-the-mountain/trail-map.aspx, from Vail
# Resorts' image server at its full size, and the 2023-24 map's web export, from https://skimap.org/skimaps/view/25217 (plain curl)
[ -f "$W/scene7.png" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/scene7.png" \
  'https://scene7.vailresorts.com/is/image/vailresorts/20251226_AT_winter-trail_map_001?fmt=png-alpha&wid=4990&qlt=100'
[ -f "$W/map23.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map23.pdf" https://skimap.org/skimaps/view/25217

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/scene7.png" 71e338679f22d92ba26c09efdb29c0eb8cbb8d90be9b2dccc9997f3461cc0971  # 23453016 bytes
check "$W/map23.pdf" 57f158d4706ec6787bb70d4a3396c653e492ba1a5df79751065de801402a2fea  # 2640623 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/attitash/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').save('public/maps/attitash.jpg', quality=90, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py attitash
