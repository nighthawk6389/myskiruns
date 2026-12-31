#!/bin/bash
# The Summit at Snoqualmie (Washington): rebuild the app data (src/data/resorts/snoqualmie/: one trail list, and per map panel in
# panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's 2026-27 trail maps and their reading (resort.py, names.py,
# panels/<panel>/resort.py and decisions.py). Run from anywhere; working files go to $SNOQUALMIE_WORK (default work/snoqualmie, git-ignored).
#
#   tools/trailmap/resorts/snoqualmie/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/snoqualmie/regen.sh   # also rewrite public/maps/snoqualmie-*.jpg
#   FORCE=1 ...                                           # go on although a map's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export SNOQUALMIE_WORK=${SNOQUALMIE_WORK:-$PWD/work/snoqualmie}; W=$SNOQUALMIE_WORK
mkdir -p "$W"

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}

# 1. the sources (plain curl): the four JPEGs https://www.summitatsnoqualmie.com/trail-maps shows, 2700x1357 px each
map() {
  [ -f "$W/$1.jpg" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$1.jpg" "https://cdn.sanity.io/files/8ts88bij/summit/$2.jpg"
  check "$W/$1.jpg" "$3"
}
map west 9f5e36222be6ed3b3a83ea7f0b70d40ce632da9b 668f6b32464930b97aa751fe901a42747b9ed9bd2fc0e3df5d7a80d2b93cfcce      # 2711792 bytes
map central 15c89dd9f99809c4402546e0e88e97b96e65c4e5 b53f26ef073c1afc92ac4a4d2a11fcfac3951f711902917884ecd5221762cd4a   # 2704707 bytes
map east 096064a4f651420b7a2217954f77508230439a72 f4f27b588e39880fedafb53109ca043ebfddf4e4716ce74c9cad5ce1b3d33a64      # 1801329 bytes
map alpental 9350fc3592b61a03706a92ae9834fa460bfb404f 1e17f24a6bba3460e94533bde43a6a9ea25f11d4f29413d5ce8ea556d158bd0d  # 2430302 bytes

# 2. per panel: the map image, its runs' lines and their names (prepare.py)
python3 $T/resorts/snoqualmie/prepare.py
if [ -n "$IMAGES" ]; then
  for p in west central east hidden-valley alpental edelweiss; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/snoqualmie-$p.jpg', quality=93, subsampling=0, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py snoqualmie
