#!/bin/bash
# Cypress Mountain (British Columbia): rebuild the app data (src/data/resorts/cypress/: one trail list, and per mountain in
# panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's two 2026-27 trail maps and their reading
# (resort.py, lines.py, names.py, painting.py, panels/<panel>/resort.py and decisions.py). Run from anywhere; working files go to
# $CYPRESS_WORK (default work/cypress, git-ignored).
#
#   tools/trailmap/resorts/cypress/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/cypress/regen.sh   # also rewrite public/maps/cypress-*.jpg
#   FORCE=1 ...                                        # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export CYPRESS_WORK=${CYPRESS_WORK:-$PWD/work/cypress}; W=$CYPRESS_WORK
mkdir -p "$W"

# 1. the sources (plain curl): this season's picture of both mountains, on https://www.cypressmountain.com/trail-maps-and-stats; the
# same of Black Mountain as a PDF (skimap.org's map 45472); and skimap.org's larger copy of the picture, 2024-25's (map 30089)
get() { [ -f "$W/$1" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$1" "$2"; }
get map-2026.jpg https://cdn.sanity.io/files/8ts88bij/cypress/79c98ccb8423c167b7013904475f978061f2bfad.jpg
get black.pdf https://files.skimap.org/dt7uqp85o0rkg08rqsjz0c7mgghe.pdf
get map-2024.jpg https://files.skimap.org/pdku7wxkzo5ynyhfshqzkm8m24je.jpg

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/map-2026.jpg" d866b34c513609fc4ef55a8f129bf0bd9513232216dce4bb8dbe5b22a18bd1af  # 1063488 bytes
check "$W/black.pdf" 9a022933efb0cc4ca696e8f256fd3f32c44d2ca7dd5c28d9d0f1a74fec258322  # 3965278 bytes
check "$W/map-2024.jpg" 1c5e2eea6eb0077501e40bd710236e971138a18303ab382ba8fb274f8c4c2921  # 5749539 bytes

# 2. per mountain: the picture, the drawn lines and the names (prepare.py)
python3 $T/resorts/cypress/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/black/map.png').save('public/maps/cypress-black.jpg', quality=84, optimize=True, progressive=True)"
  python3 -c "from PIL import Image; Image.open('$W/strachan/map.png').save('public/maps/cypress-strachan.jpg', quality=88, subsampling=0, optimize=True, progressive=True)"
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py cypress
