#!/bin/bash
# Ski Apache (New Mexico): rebuild the app data (src/data/resorts/ski-apache/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its trail map and its reading (names.py, resort.py, decisions.py). Run from anywhere;
# working files go to $SKI_APACHE_WORK (default work/ski-apache, git-ignored).
#
#   tools/trailmap/resorts/ski-apache/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/ski-apache/regen.sh   # also rewrite public/maps/ski-apache.jpg
#   FORCE=1 ...                                               # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export SKI_APACHE_WORK=${SKI_APACHE_WORK:-$PWD/work/ski-apache}; W=$SKI_APACHE_WORK
mkdir -p "$W"

# 1. the source: the 2020 PDF, whose map the 2024 edition repeats smaller (tools/trailmap/editions_diff.py). The resort's own site answers 403.
[ -f "$W/skimap-24613.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/skimap-24613.pdf" https://skimap.org/skimaps/view/24613

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/skimap-24613.pdf" a16929c74c808ae4791ae76b1e8971deecac4aa0003a86785c0d52757f2039e5  # 2815284 bytes

# 2. the image, its runs' lines (the drawn ones routed along their ink) and names (prepare.py)
python3 $T/resorts/ski-apache/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "import sys; from PIL import Image; Image.open(sys.argv[1]).convert('RGB').save(sys.argv[2], quality=92, optimize=True)" \
    "$W/map.png" public/maps/ski-apache.jpg
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py ski-apache
