#!/bin/bash
# Sugar Bowl: rebuild the app data (src/data/resorts/sugar-bowl/) from the resort's interactive map (its two SVGs: the
# signs and lifts, and a group per run), last season's PDF (its sharper copy of the painting), the conditions page's
# run list (report.json), and the settings and decisions in resort.py and decisions.py.
# Run from anywhere; working files go to $SUGAR_BOWL_WORK (default work/sugar-bowl, git-ignored).
#
#   tools/trailmap/resorts/sugar-bowl/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/sugar-bowl/regen.sh   # also rewrite public/maps/sugar-bowl.jpg
#   FORCE=1 ...                                           # go on although the SHA-256 of a source differs
#
# The map image is composed in headless Chromium (Playwright from `npm root -g`, or PLAYWRIGHT_PATH).
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export SUGAR_BOWL_WORK=${SUGAR_BOWL_WORK:-$PWD/work/sugar-bowl}; W=$SUGAR_BOWL_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the interactive map's layers, and last season's PDF of the same painting (skimap.org)
get() { [ -f "$W/$1" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$1" "$2"; }
M=https://blog.sugarbowl.com/wp-content/uploads/maps/interactive_trailmap
get runs.svg $M/runs/sugar_all_runs.svg
get labels.svg $M/global_v6.svg
get sugarbowl_2025-26.pdf https://skimap.org/skimaps/view/42049

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the files this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/runs.svg" cabff38831d9dc69a3caa5a93f56fd85a70bf9f6071e5a909d79544f0fb4f464  # 615089 bytes
check "$W/labels.svg" 54b0dd03a46d769cc85c920edbc20253027359741206d8d1caca9a41191872bc  # 518501 bytes
check "$W/sugarbowl_2025-26.pdf" a4e606fe66b12d50769689035406e0b6acc757d3ff01d4c461cfc84a2eada183  # 1292830 bytes

# 2. the map image, the line pieces, names and symbols (prepare.py)
python3 $T/resorts/sugar-bowl/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/sugar-bowl.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. name every piece, then the trail list, proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py sugar-bowl
