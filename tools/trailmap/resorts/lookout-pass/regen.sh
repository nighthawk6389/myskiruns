#!/bin/bash
# Lookout Pass (Idaho): rebuild the app data (src/data/resorts/lookout-pass/: one trail list, and per painting in
# panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's trail map brochure and its reading
# (resort.py, lines.py, names.py, panels/<panel>/resort.py and decisions.py). Run from anywhere; working files go to
# $LOOKOUT_PASS_WORK (default work/lookout-pass, git-ignored).
#
#   tools/trailmap/resorts/lookout-pass/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/lookout-pass/regen.sh   # also rewrite public/maps/lookout-pass-*.jpg
#   FORCE=1 ...                                        # go on although the source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export LOOKOUT_PASS_WORK=${LOOKOUT_PASS_WORK:-$PWD/work/lookout-pass}; W=$LOOKOUT_PASS_WORK
mkdir -p "$W"

# 1. the source (plain curl), linked on https://skilookout.com/trail-map/. The picture on that page (2025/08/back-of-map.jpg) is the
# same drawing, flat and blurred by its compression, with the inset moved a little
[ -f "$W/brochure.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/brochure.pdf" \
  https://skilookout.com/wp-content/uploads/2025/08/Lookout-Trail-Map-Foldable-Brochure-12x18-1.pdf

# the file this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/brochure.pdf" fbf534d5911285be86b31b6bf85486744a78c01a6845ef9fb47e2e593290147d  # 17497719 bytes

# 2. per painting: the picture, the drawn lines and the names (prepare.py)
python3 $T/resorts/lookout-pass/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/front/map.png').save('public/maps/lookout-pass-front.jpg', quality=84, optimize=True, progressive=True)"
  python3 -c "from PIL import Image; Image.open('$W/north/map.png').save('public/maps/lookout-pass-north.jpg', quality=86, optimize=True, progressive=True)"
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py lookout-pass
