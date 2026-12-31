#!/bin/bash
# Discovery (Montana): rebuild the app data (src/data/resorts/discovery/: one trail list, and per map panel in
# panels/<panel>/ its pieces, proposals, reviews and overlays) from the resort's two trail maps and their
# reading (resort.py, names.py, panels/<panel>/resort.py and decisions.py). Run from anywhere; working files go to
# $DISCOVERY_WORK (default work/discovery, git-ignored).
#
#   tools/trailmap/resorts/discovery/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/discovery/regen.sh   # also rewrite public/maps/discovery-*.jpg
#   FORCE=1 ...                                              # go on although a map's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export DISCOVERY_WORK=${DISCOVERY_WORK:-$PWD/work/discovery}; W=$DISCOVERY_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the two maps on https://www.skidiscovery.com/trail-maps/, both of 2017 and still its only ones
# (its robots.txt asks for thirty seconds between requests)
U=https://www.skidiscovery.com/wp-content/uploads/2017/11
get() {
  [ -f "$W/$1" ] && return 0
  [ -z "$ASKED" ] || sleep 31; ASKED=1
  curl -sSfL -A 'Mozilla/5.0' -o "$W/$1" "$U/$2"
}
get front.jpg Frontside_map-2_LG.jpg
get back.pdf DIS-1021-7_FY18_2017BacksideMap_cropped_HR.pdf

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/front.jpg" c71eb915a2e94f4419d367cf36d45827895bee092db6df93996defc562048785
check "$W/back.pdf" 86f4e746a1a9a2e8cd80f6d67b0ad0fd4556f00d39048b4e35654be217a435bb

# 2. per panel: the map image, the runs' lines and their names (prepare.py)
python3 $T/resorts/discovery/prepare.py
if [ -n "$IMAGES" ]; then
  for p in front back silver-chief; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/discovery-$p.jpg', quality=85, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py discovery
