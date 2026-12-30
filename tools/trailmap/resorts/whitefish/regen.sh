#!/bin/bash
# Whitefish Mountain Resort: rebuild the app data (src/data/resorts/whitefish/) from the resort's 2026-27 trail map
# PDFs, one per side (their vectors give the lines, most names and the symbols), the trail report (report.json) and the
# panels' settings and decisions (panels/<panel>/). Run from anywhere; working files go to $WHITEFISH_WORK (default
# work/whitefish, git-ignored: the PDFs are 520 MB).
#
#   tools/trailmap/resorts/whitefish/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/whitefish/regen.sh   # also rewrite public/maps/whitefish-<panel>.jpg
#   FORCE=1 ...                                          # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export WHITEFISH_WORK=${WHITEFISH_WORK:-$PWD/work/whitefish}; W=$WHITEFISH_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the PDFs on skimap.org (the resort's own page shows them as small JPEGs)
get() { [ -f "$W/$1.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$1.pdf" "https://skimap.org/skimaps/view/$2"; }
get front-side 49291
get north-side 49292
get hellroaring 49293

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/front-side.pdf" df245acba71703940dab4a4852263201c83f59f479afe6797870571737bce575  # 322538010 bytes
check "$W/north-side.pdf" a9b30c9995515f650b7ed7cb877288acaa813cca84b98b89e4d95905bdbc39d1  # 84204912 bytes
check "$W/hellroaring.pdf" f81cc2ecee5e146ade40d0ea77ef0751e4f16bdc83b78ec59f251cd906feb433  # 113008519 bytes

# 2. per panel: the map image, the line pieces, the names and the symbols (prepare.py)
python3 $T/resorts/whitefish/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  for p in front-side north-side hellroaring; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/whitefish-$p.jpg', quality=78, optimize=True, progressive=True)"
  done
fi

# 3. name every piece, then the trail list, proposals, Claude's reviews and the overlays, per panel
python3 $T/pdf_resort.py whitefish
