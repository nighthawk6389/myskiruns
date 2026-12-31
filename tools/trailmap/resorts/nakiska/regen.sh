#!/bin/bash
# Nakiska: rebuild the app data (src/data/resorts/nakiska/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from the resort's trail map PDF of December 2025 (its runs' lines, numbers and symbols), the 2026-27 map (a PNG
# of the same artwork: its changed boxes of text), the map's reading (resort.py) and the naming decisions (decisions.py).
# report.json, the runs its open runs report listed on one day, is only compared with it (tools/trailmap/reports/rcr_grooming.py).
# Run from anywhere; working files go to $NAKISKA_WORK (default work/nakiska, git-ignored).
#
#   tools/trailmap/resorts/nakiska/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/nakiska/regen.sh   # also rewrite public/maps/nakiska.jpg
#   FORCE=1 ...                                        # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export NAKISKA_WORK=${NAKISKA_WORK:-$PWD/work/nakiska}; W=$NAKISKA_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the 2025 PDF (skimap.org's copy) and the 2026-27 map skinakiska.com's resort-map page shows
get() { [ -f "$W/$1" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$1" "$2"; }
get map_2025.pdf https://skimap.org/skimaps/view/45426
get map_2026-27.png https://skinakiska.com/wp-content/uploads/2026/12/Nakiska-Trail-Map-2026-01.png

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the files this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map_2025.pdf" 655d5483cb2342d7dbd88452d9fd6823b85e97c90562e272f4b690b525ce40ce  # 2769493 bytes
check "$W/map_2026-27.png" 15414299dcd2eaa1c4fac20f4f002674ba6bfc5b454a0107d72ec91b5c3ea1c8

# 2. the map image, the runs' lines, and the numbers with their symbols (prepare.py)
python3 $T/resorts/nakiska/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/nakiska.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py nakiska
