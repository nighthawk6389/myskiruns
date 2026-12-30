#!/bin/bash
# Heavenly: rebuild the app data (src/data/resorts/heavenly/: one trail list, and per map panel in panels/<panel>/
# its pieces, proposals, reviews and overlays) from the 2026-27 trail map PDF, the map's reading (resort.py,
# report.json, letters.json, panels/<panel>/resort.py) and the naming decisions (panels/<panel>/decisions.py). Run
# from anywhere; working files go to $HEAVENLY_WORK (default work/heavenly, git-ignored).
#
#   tools/trailmap/resorts/heavenly/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/heavenly/regen.sh   # also rewrite public/maps/heavenly-*.jpg
#   FORCE=1 ...                                         # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export HEAVENLY_WORK=${HEAVENLY_WORK:-$PWD/work/heavenly}; W=$HEAVENLY_WORK
mkdir -p "$W"

# 1. the source: the 2026-27 map as a PDF (skimap.org map 51080, plain curl; skiheavenly.com shows it as an image and
#    links no winter PDF)
[ -f "$W/heavenly_2026-27.pdf" ] || curl -sSfL -o "$W/heavenly_2026-27.pdf" https://skimap.org/skimaps/view/51080

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are
# checked (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/heavenly_2026-27.pdf" 91730399f51b06d9541604b93a6a3b28df99098ebde67bccbeabd01ef4cf8f91  # 14141262 bytes

# 2. per panel: the map image (its part of the page), line pieces, names and symbols
python3 $T/resorts/heavenly/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  for p in main top-of-gondola; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/heavenly-$p.jpg', quality=82, optimize=True, progressive=True)"
  done
fi

# 3. name every piece of every panel, then the trail list, and per panel the proposals, Claude's reviews and overlays
python3 $T/pdf_resort.py heavenly
