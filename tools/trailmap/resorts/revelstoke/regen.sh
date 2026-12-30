#!/bin/bash
# Revelstoke: rebuild the app data (src/data/resorts/revelstoke/, two map panels) from the resort's 2026-27 trail map
# PDF (with the inset's painting from the 2025-26 one, sharper there), its Lifts & Grooming report (report.json), the
# map's reading (resort.py, panels/<panel>/resort.py) and the naming decisions (panels/<panel>/decisions.py). Run from
# anywhere; working files go to $REVELSTOKE_WORK (default work/revelstoke, git-ignored).
#
#   tools/trailmap/resorts/revelstoke/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/revelstoke/regen.sh   # also rewrite public/maps/revelstoke-<panel>.jpg
#   FORCE=1 ...                                          # go on although the PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export REVELSTOKE_WORK=${REVELSTOKE_WORK:-$PWD/work/revelstoke}; W=$REVELSTOKE_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the trail map PDF revelstokemountainresort.com's trail-maps page links (skimap.org's map
# 50979 is the same file), and last season's from skimap.org (map 39313), for its copy of the North Bowl painting
[ -f "$W/revelstoke_2026-27.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/revelstoke_2026-27.pdf" \
  'https://www.revelstokemountainresort.com/site/assets/files/2840/27-map.pdf'
[ -f "$W/revelstoke_2025-26.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/revelstoke_2025-26.pdf" \
  'https://skimap.org/skimaps/view/39313'

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/revelstoke_2026-27.pdf" da5f93184481f8f895041f1f0f87880a8cee131b4919026d4ce7334fee4fd142  # 1604584 bytes
check "$W/revelstoke_2025-26.pdf" 450ce888617bcea069c347ccfe25efe2891b1ac95425bf7b3b3388d9637f692c  # 8927373 bytes

# 2. per panel: the map image, the line pieces, the names and the symbols (prepare.py)
python3 $T/resorts/revelstoke/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  for p in main north-bowl; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/revelstoke-$p.jpg', quality=76, optimize=True, progressive=True)"
  done
fi

# 3. name every piece of every panel, then the trail list, and per panel the proposals, Claude's reviews and overlays
python3 $T/pdf_resort.py revelstoke
