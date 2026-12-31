#!/bin/bash
# Purgatory (Colorado): rebuild the app data (src/data/resorts/purgatory/: one trail list, and per map panel in
# panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's two 2026-27 trail map PDFs and their
# reading (lines.py, names.py, resort.py, panels/<panel>/resort.py and decisions.py). Run from anywhere; working files go
# to $PURGATORY_WORK (default work/purgatory, git-ignored).
#
#   tools/trailmap/resorts/purgatory/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/purgatory/regen.sh   # also rewrite public/maps/purgatory-*.jpg
#   FORCE=1 ...                                          # go on although a PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export PURGATORY_WORK=${PURGATORY_WORK:-$PWD/work/purgatory}; W=$PURGATORY_WORK
mkdir -p "$W"

# 1. the sources (plain curl), from skimap.org: the resort's own site refuses automated visitors
U=https://skimap.org/skimaps/view
[ -f "$W/purgatory_2026-27.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/purgatory_2026-27.pdf" $U/48835
[ -f "$W/couloir_2026-27.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/couloir_2026-27.pdf" $U/48836

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/purgatory_2026-27.pdf" 1cc43f5f51c5f2a1037b31e437c73dd414a90fc606191e135e2f787bf3c6cd09  # 3301652 bytes
check "$W/couloir_2026-27.pdf" 63161bbf46eebb512f0e35942af4366d8568f829603ac73c979b1f0f8cafdd24  # 13147900 bytes

# 2. per panel: the image, and the runs' lines joined through their printed names (prepare.py)
python3 $T/resorts/purgatory/prepare.py
if [ -n "$IMAGES" ]; then
  for p in main couloir; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/purgatory-$p.jpg', quality=85, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py purgatory
