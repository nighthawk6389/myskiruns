#!/bin/bash
# Mont Orford (Quebec): rebuild the app data (src/data/resorts/mont-orford/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from its 2026-27 trail map (a small JPEG, registered: painting.py), the 2021-22 PDF of the same
# drawing (its lines and names in vectors), the 2025-26 one (the key's signs), the 2019 one (a sharper copy of the painting) and
# the map's reading (lines.py, names.py, resort.py, decisions.py). report.json is the resort's own list (trail_report.py). Run from
# anywhere; working files go to $MONT_ORFORD_WORK (default work/mont-orford, git-ignored).
#
#   tools/trailmap/resorts/mont-orford/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/mont-orford/regen.sh   # also rewrite public/maps/mont-orford.jpg
#   FORCE=1 ...                                           # go on although a PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export MONT_ORFORD_WORK=${MONT_ORFORD_WORK:-$PWD/work/mont-orford}; W=$MONT_ORFORD_WORK
mkdir -p "$W"

# 1. the sources: this season's map as the resort's page of maps shows it, last season's PDF, and two older ones from skimap.org
get() { [ -f "$W/$1" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$1" "$2"; }
get map_2026-27.jpg https://montorford.com/upload/header/Carte_orford_Pistes_Petit_Format_4c_F05_2026-27.jpg
get map_2025-26.pdf https://montorford.com/upload/pdf/Carte_2025-26-FR.pdf
get map_2021-22.pdf https://skimap.org/skimaps/view/21460
get map_2019.pdf https://skimap.org/skimaps/view/17292

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map_2026-27.jpg" d5a4d173c265d135f543cdaaffd3f2068a62320f5dade61153afb6ae778db735  # 297802 bytes
check "$W/map_2025-26.pdf" 1f41a3b0b5ebd6e8dcd05ab86785c451e6ae71c31c416053db73ca1f90857bb4  # 917170 bytes
check "$W/map_2021-22.pdf" c922c197f7d67aa43303ddc39ebdcebe5cbc16cc4d544efb184b99436e01c80c  # 5793886 bytes
check "$W/map_2019.pdf" 4003a84f9c9f8d47ac33f5e367a54ddd4ab60eb1509da3c4f8e12552b56c83aa  # 5925070 bytes

# 2. the image, and the runs' lines joined through their printed names (prepare.py)
python3 $T/resorts/mont-orford/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/mont-orford.jpg', quality=82, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py mont-orford
