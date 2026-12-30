#!/bin/bash
# Big Sky: rebuild the app data (src/data/resorts/big-sky/: one trail list, and per map panel in panels/<panel>/
# its pieces, proposals, reviews and overlays) from the 2026-27 trail-map PDFs, the maps' reading (resort.py,
# report.json, panels/<panel>/resort.py) and the naming decisions (panels/<panel>/decisions.py).
# Run from anywhere; working files go to $BIG_SKY_WORK (default work/big-sky, git-ignored).
#
#   tools/trailmap/resorts/big-sky/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/big-sky/regen.sh   # also rewrite public/maps/big-sky-*.jpg
#   FORCE=1 ...                                        # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -e
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export BIG_SKY_WORK=${BIG_SKY_WORK:-$PWD/work/big-sky}; W=$BIG_SKY_WORK
mkdir -p "$W"

# 1. the three PDFs (bigskyresort.com, its trail-maps page; files named by their SHA-1): the main map and its two
#    insets, the South Face and the Bowl
B=https://cdn.sanity.io/files/8ts88bij/big-sky
[ -f "$W/bigsky_main_2026-27.pdf" ] || curl -sSfL -o "$W/bigsky_main_2026-27.pdf" "$B/b60b44b9f074e91b58345e424f3237dd7f5d60e7.pdf"
[ -f "$W/bigsky_south-face_2026-27.pdf" ] || curl -sSfL -o "$W/bigsky_south-face_2026-27.pdf" "$B/ddf760af3bee9c4df52aec9d817c85fe08838cce.pdf"
# (its names are outlines this season: their text is the 2025-26 inset's, prepare.py)
[ -f "$W/bigsky_south-face_2025-26.pdf" ] || curl -sSfL -o "$W/bigsky_south-face_2025-26.pdf" "$B/cf39b98f33826917774e36d08618a0df4df12b7b.pdf"
[ -f "$W/bigsky_bowl_2026-27.pdf" ] || curl -sSfL -o "$W/bigsky_bowl_2026-27.pdf" "$B/97b144777df85d304d0fad45544756615f6176da.pdf"

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are
# checked (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/bigsky_main_2026-27.pdf" 317c1c273628cfb03e21dd0a09921321c8be209cdfa1dbc3786a45e75e16c174  # 2908029 bytes
check "$W/bigsky_south-face_2026-27.pdf" c84e13af58f6aca22dce364ced77e28504a3821245ec05d12e1d54fcbbdbaaa9  # 1486969 bytes
check "$W/bigsky_south-face_2025-26.pdf" d76ff50995a86b155ff2bfa6ebda7e7b114ac7d0a3e905e2a846a1d622832d83  # 939014 bytes
check "$W/bigsky_bowl_2026-27.pdf" 308eedb2566adba4c8f56bba8650d63f7f15212169baa6d6661e349547f6f8d8  # 900581 bytes

# 2. per panel: the map image (the page rendered over an upscaled painting), line pieces, names and symbols
python3 $T/resorts/big-sky/prepare.py
if [ -n "$IMAGES" ]; then
  for p in main south-face bowl; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/big-sky-$p.jpg', quality=82, optimize=True, progressive=True)"
  done
fi

# 3. name every piece of every panel, then the trail list, and per panel the proposals, Claude's reviews and overlays
python3 $T/pdf_resort.py big-sky
