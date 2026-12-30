#!/bin/bash
# Whistler Blackcomb: rebuild the app data (src/data/resorts/whistler-blackcomb/: one trail list, and per map
# panel in panels/<panel>/ its pieces, proposals, reviews and overlays) from the 2026-27 trail-map PDF, the map's
# reading (resort.py, panels/<panel>/resort.py, letters.json) and the naming decisions (panels/<panel>/decisions.py).
# Run from anywhere; working files go to $WHISTLER_BLACKCOMB_WORK (default work/whistler-blackcomb, git-ignored).
#
#   tools/trailmap/resorts/whistler-blackcomb/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/whistler-blackcomb/regen.sh   # also rewrite public/maps/whistler-blackcomb-*.jpg
#   FORCE=1 ...                                                   # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -e
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export WHISTLER_BLACKCOMB_WORK=${WHISTLER_BLACKCOMB_WORK:-$PWD/work/whistler-blackcomb}; W=$WHISTLER_BLACKCOMB_WORK
mkdir -p "$W"

# 1. the source: the 2026-27 "Mountain Atlas" PDF, as skimap.org keeps it (map 49838, the 2026-11-26 export; the one on
#    whistlerblackcomb.com, 20261123_WB_winter-trail_map_001.pdf, is three days older: its closed area is drawn wider)
[ -f "$W/whistler_2026-27.pdf" ] || curl -sSfL -o "$W/whistler_2026-27.pdf" https://skimap.org/skimaps/view/49838

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are
# checked (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/whistler_2026-27.pdf" 66209687d2ab20daa205edc9587f925e9def7e323e6e08437848a0c7ecf73ad2  # 9620576 bytes

# 2. per panel: the map image (the vector layer over the upscaled painting), line pieces, names and symbols
python3 $T/resorts/whistler-blackcomb/prepare.py
if [ -n "$IMAGES" ]; then
  for p in main symphony glacier; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/whistler-blackcomb-$p.jpg', quality=82, optimize=True, progressive=True)"
  done
fi

# 3. name every piece of every panel, then the trail list, and per panel the proposals, Claude's reviews and overlays
python3 $T/pdf_resort.py whistler-blackcomb
