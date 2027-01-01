#!/bin/bash
# Eldora (Colorado): rebuild the app data (src/data/resorts/eldora/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from its 2025-26 trail map PDF and its reading (lines.py, names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $ELDORA_WORK (default work/eldora, git-ignored).
#
#   tools/trailmap/resorts/eldora/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/eldora/regen.sh   # also rewrite public/maps/eldora.jpg
#   FORCE=1 ...                                            # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export ELDORA_WORK=${ELDORA_WORK:-$PWD/work/eldora}; W=$ELDORA_WORK
mkdir -p "$W"

# 1. the source: the map the resort's trail map page shows this season, from skimap.org's public copy (the resort's own file host,
# cms.eldora.com, asks robots to stay out)
[ -f "$W/map.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.pdf" 'https://skimap.org/skimaps/view/45873'

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.pdf" bf139fbda8f8f0245821ec125f3c4058a03e306c9c0f3e63b2ff5495c7b281b8  # 3772610 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/eldora/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/eldora.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py eldora
