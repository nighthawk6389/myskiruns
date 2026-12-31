#!/bin/bash
# Apex Mountain Resort (British Columbia): rebuild the app data (src/data/resorts/apex/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its December 2023 trail map PDF (the image), the December 2022 PDF of the same drawing (its
# lines), and their reading (lines.py, names.py, resort.py, decisions.py). Run from anywhere; working files go to $APEX_WORK
# (default work/apex, git-ignored).
#
#   tools/trailmap/resorts/apex/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/apex/regen.sh   # also rewrite public/maps/apex.jpg
#   FORCE=1 ...                                     # go on although a PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export APEX_WORK=${APEX_WORK:-$PWD/work/apex}; W=$APEX_WORK
mkdir -p "$W"

# 1. the sources (plain curl), both from skimap.org: www.apexresort.com answers automated visitors with 403
[ -f "$W/map_2023.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map_2023.pdf" https://skimap.org/skimaps/view/27990
[ -f "$W/map_2022.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/map_2022.pdf" https://skimap.org/skimaps/view/24376

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map_2023.pdf" 76b10ed4f1c4ec413910eadcd2248e0c4c4861b49364020bee806df285b054ed  # 5989553 bytes
check "$W/map_2022.pdf" cdfe95709d90b9e686f03a2f57d256e83530ed022c3e92b39060b2628ede9b8b  # 7048867 bytes

# 2. the image, and the runs' lines joined through their printed names (prepare.py)
python3 $T/resorts/apex/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/apex.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py apex
