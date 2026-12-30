#!/bin/bash
# Mount Bohemia (Michigan): rebuild the app data (src/data/resorts/mount-bohemia/: one trail list, and per map panel in
# panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's four 2026-27 trail maps and their
# reading (resort.py, names.py, panels/<panel>/resort.py and decisions.py). Run from anywhere; working files go to
# $BOHEMIA_WORK (default work/mount-bohemia, git-ignored).
#
#   tools/trailmap/resorts/mount-bohemia/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/mount-bohemia/regen.sh   # also rewrite public/maps/mount-bohemia-*.jpg
#   FORCE=1 ...                                              # go on although a map's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export BOHEMIA_WORK=${BOHEMIA_WORK:-$PWD/work/mount-bohemia}; W=$BOHEMIA_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the full-size JPEGs behind https://www.mtbohemia.com/trail-maps/ (the page shows them as
# <name>-scaled.jpg). Its fifth, Middle Earth, is a corner of the front one again
U=https://www.mtbohemia.com/wp-content/uploads/2026/06

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
while read -r name sum; do
  [ -f "$W/2026-$name.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/2026-$name.jpg" "$U/2026-$name.jpg"
  check "$W/2026-$name.jpg" "$sum"
done <<'S'
mb e1a70e1ac3f22bdd852ab62694bc24004901ea195dcf7775f3d4d6e30b6b5a5f
haunted-valley 1424e073793876d5bbc27672baf136367b8161eb5bd4ef2f0d755e02ba1c2dba
little-boho dc6ccb87d4d0520cca48965e0c66c634be938a3f02aba0a4708c81df90d32599
voodoo 64bc4ba3abb90ebc9a205b118522f0000f4844c54985c43d7210f814e6f51565
S

# 2. per panel: the map image, the runs' lines and their names (prepare.py)
python3 $T/resorts/mount-bohemia/prepare.py
if [ -n "$IMAGES" ]; then
  for p in front back little-boho voodoo; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/mount-bohemia-$p.jpg', quality=85, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py mount-bohemia
