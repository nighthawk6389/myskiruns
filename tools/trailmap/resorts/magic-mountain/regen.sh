#!/bin/bash
# Magic Mountain (Vermont): rebuild the app data (src/data/resorts/magic-mountain/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from its trail map PDF of December 2025 and its reading (lines.py, names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $MAGIC_WORK (default work/magic-mountain, git-ignored).
#
#   tools/trailmap/resorts/magic-mountain/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/magic-mountain/regen.sh   # also rewrite public/maps/magic-mountain.jpg
#   FORCE=1 ...                                            # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export MAGIC_WORK=${MAGIC_WORK:-$PWD/work/magic-mountain}; W=$MAGIC_WORK
mkdir -p "$W"

# 1. the source: "Full Resolution Map" on the resort's trail map page (https://www.magicmtn.com/trail-map)
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.pdf" 'https://www.magicmtn.com/_files/ugd/e2e7b6_efffbd2546834defbecfb577d361982d.pdf'

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" 67bf6e1221df177edfea5e71512126a0825a4d957af81b60b36e47d2026a7d25  # 34368295 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/magic-mountain/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/magic-mountain.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py magic-mountain
