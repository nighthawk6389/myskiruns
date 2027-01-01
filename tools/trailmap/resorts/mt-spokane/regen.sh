#!/bin/bash
# Mt. Spokane (Washington): rebuild the app data (src/data/resorts/mt-spokane/: one trail list, and per side in
# panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's two trail map PDFs and their reading
# (resort.py, lines.py, names.py, panels/<panel>/resort.py and decisions.py). Run from anywhere; working files go to
# $MT_SPOKANE_WORK (default work/mt-spokane, git-ignored).
#
#   tools/trailmap/resorts/mt-spokane/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/mt-spokane/regen.sh   # also rewrite public/maps/mt-spokane-*.jpg
#   FORCE=1 ...                                        # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export MT_SPOKANE_WORK=${MT_SPOKANE_WORK:-$PWD/work/mt-spokane}; W=$MT_SPOKANE_WORK
mkdir -p "$W"

# 1. the sources (plain curl), linked on https://www.mtspokane.com/trail-maps: the front and the back map. The page's 2026-27 brochure
# (26-27-MTSPO_TRAIL-MAP-WEB.pdf) is the same two drawings on one sheet, smaller and with no strokes
B=https://irp.cdn-website.com/d9eb3da0/files/uploaded
get() { [ -f "$W/$1" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$1" "$B/$2"; }
get front.pdf MtSPOKANE_front-01.4_09282024forWEBkey.pdf
get back.pdf MtSPOKANE_back-01.3_08232024forWEB.pdf

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/front.pdf" 839469148f1bd2c06e1e2e5d7c4c1aad16e32cb6f400213b0803d020514587d5  # 7959752 bytes
check "$W/back.pdf" bbcb8b82776656112672698013fc2d710d957edea2a9861c669d8eb76478e280  # 3704516 bytes

# 2. per side: the picture, the drawn lines and the names (prepare.py)
python3 $T/resorts/mt-spokane/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/front/map.png').save('public/maps/mt-spokane-front.jpg', quality=84, optimize=True, progressive=True)"
  python3 -c "from PIL import Image; Image.open('$W/back/map.png').save('public/maps/mt-spokane-back.jpg', quality=88, subsampling=0, optimize=True, progressive=True)"
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py mt-spokane
