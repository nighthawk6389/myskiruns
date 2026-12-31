#!/bin/bash
# 49 Degrees North (Washington): rebuild the app data (src/data/resorts/49-degrees-north/: trails.ts, linePolylines,
# trailProposals, trailReviews, trailPaths) from the resort's 2026-27 interactive map (an SVG in its trail map page, over a
# painting and under an image of names), the downloadable map (Boothill), their reading (names.py, resort.py, decisions.py)
# and the run list (report.json, by trail_status.py). Run from anywhere; working files go to $FORTYNINE_WORK (default
# work/49-degrees-north, git-ignored). IMAGES=1 needs Playwright (compose_layers.cjs).
#
#   tools/trailmap/resorts/49-degrees-north/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/49-degrees-north/regen.sh   # also rewrite public/maps/49-degrees-north.jpg
#   FORCE=1 ...                                                 # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export FORTYNINE_WORK=${FORTYNINE_WORK:-$PWD/work/49-degrees-north}; W=$FORTYNINE_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the page with the map's lines, its painting, its image of names, and the downloadable map
get() { [ -f "$W/$1" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$1" "https://www.ski49n.com/$2"; }
get trail-map-stats.html mountain-info/trail-map-stats
get 49N-Map-BG.jpg images/uploads/49N-Map-BG.jpg
get 49N-Map-Overlay.gif images/uploads/49N-Map-Overlay.gif
get map_2026-27.jpg images/uploads/files/2026-27-TrailMap49North_1.jpg

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {  # name, its SHA-256, the one this data was built from
  [ "$2" = "$3" ] && return 0
  echo "$1: SHA-256 $2, not $3 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
sha() { sha256sum "$1" | cut -d' ' -f1; }
# (the page's weather changes daily: only its map is checked)
check "$W/trail-map-stats.html's SVG" "$(python3 -I - "$W/trail-map-stats.html" <<'PY'
import hashlib, sys
b = open(sys.argv[1], 'rb').read()
i = b.rindex(b'<svg', 0, b.index(b'viewBox="0 0 1097.3 664.2"'))
print(hashlib.sha256(b[i:b.index(b'</svg>', i) + 6]).hexdigest())
PY
)" f84dfe62413e9260ba4b5045789e51e464a426ce82dd06bf6def650f60a863ad  # 49668 bytes
check "$W/49N-Map-BG.jpg" "$(sha "$W/49N-Map-BG.jpg")" 48ceb9fb6ecb5f18c5405fc5fef946b43257d6de51510140a3e2a158e4a215e9  # 691299 bytes
check "$W/49N-Map-Overlay.gif" "$(sha "$W/49N-Map-Overlay.gif")" 9293160317de459b3c2cdd4b4301fccfd06e7188816346c3bf4f5599c0bad285  # 292488 bytes
check "$W/map_2026-27.jpg" "$(sha "$W/map_2026-27.jpg")" fd34d148d594a579e70190e0fca1416c1e766fc16cbaf54f1b08b656fd69aebe  # 1872071 bytes

# 2. the map image, the runs' lines, names and symbols (prepare.py)
python3 $T/resorts/49-degrees-north/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/49-degrees-north.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
# (it reads the work folder from 49_DEGREES_NORTH_WORK, a name only env can set)
env "49_DEGREES_NORTH_WORK=$W" python3 $T/pdf_resort.py 49-degrees-north
