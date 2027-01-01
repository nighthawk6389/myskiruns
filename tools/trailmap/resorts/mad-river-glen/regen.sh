#!/bin/bash
# Mad River Glen (Vermont): rebuild the app data (src/data/resorts/mad-river-glen/: trails.ts, linePolylines, trailProposals, trailReviews,
# trailPaths) from its 2026-27 trail map and its reading (lines.py, names.py, resort.py, decisions.py). Run from
# anywhere; working files go to $MAD_RIVER_GLEN_WORK (default work/mad-river-glen, git-ignored).
#
#   tools/trailmap/resorts/mad-river-glen/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/mad-river-glen/regen.sh   # also rewrite public/maps/mad-river-glen.jpg
#   FORCE=1 ...                                            # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export MAD_RIVER_GLEN_WORK=${MAD_RIVER_GLEN_WORK:-$PWD/work/mad-river-glen}; W=$MAD_RIVER_GLEN_WORK
mkdir -p "$W"

# 1. the source: this season's picture at full size (plain curl). The trail map page, https://www.madriverglen.com/trail-maps/, links the same
# name with "-scaled" before ".jpg", 2,560 px wide, which skimap.org has too (https://skimap.org/skimaps/view/51007)
[ -f "$W/map.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map.jpg" \
  https://www.madriverglen.com/wp-content/uploads/2026/12/26-27-Trail-Map-Niehues.jpg

# the file this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map.jpg" b01bd5a1f707cf01b6bed2ddb43a812d417025ac79fd7502ad1784e2bf2d8f7c  # 85104163 bytes

# 2. the image, and the runs' lines (prepare.py)
python3 $T/resorts/mad-river-glen/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').save('public/maps/mad-river-glen.jpg', quality=88, subsampling=0, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py mad-river-glen
