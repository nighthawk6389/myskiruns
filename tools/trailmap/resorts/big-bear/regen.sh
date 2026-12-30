#!/bin/bash
# Big Bear Mountain Resort: rebuild the app data (src/data/resorts/big-bear/) from the resort's 2026 trail map
# images and its interactive maps, the maps' reading (resort.py, names.py, report.json, each panel's resort.py) and
# the naming decisions (each panel's decisions.py). Run from anywhere; working files go to $BIG_BEAR_WORK (default
# work/big-bear, git-ignored).
#
#   tools/trailmap/resorts/big-bear/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/big-bear/regen.sh   # also rewrite public/maps/big-bear-snow-summit.jpg
#   FORCE=1 ...                                          # go on although a source's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export BIG_BEAR_WORK=${BIG_BEAR_WORK:-$PWD/work/big-bear}; W=$BIG_BEAR_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the winter trail map images the resort's trail-maps page links (Snow
#    Valley's: a bigger rendition of it, below), and the interactive maps (resorts-interactive.com maps 1818 Snow
#    Summit, 1808 Bear Mountain, 1825 Snow Valley; checked 2026-12-30)
M=https://www.bigbearmountainresort.com/-/media/big-bear-mountain-resort-media/brand-assets/maps/winter-trail-maps
[ -f "$W/snow-summit_2026.jpg" ] || curl -sSfL -o "$W/snow-summit_2026.jpg" \
  "$M/2026-snow-summit-winter-trail-map-2400x1790.jpg?rev=6c35a361dbc949f9815dd40f534de181"
[ -f "$W/bear-mountain_2025-26.jpg" ] || curl -sSfL -o "$W/bear-mountain_2025-26.jpg" \
  "$M/bear-mountain-winter-trail-map-2500x1770-v2.jpg?rev=36fddebfdcc24c288a0e1167515dba1f"
# (Snow Valley's page links a 1965x1400 image now, this painting at 0.58 of the size beside its summit enlarged and its
# legend, the same but for one lift's label, "Chair 12" for "Coyote Creek Chair": the bigger file is kept)
[ -f "$W/snow-valley_2025-26.png" ] || curl -sSfL -o "$W/snow-valley_2025-26.png" \
  "$M/2026-snow-valley-winter-trail-map-2400x1965-v3.png?rev=171029da93774f918650f9d14dd14c5a"
for id in 1818 1808 1825; do
  mkdir -p "$W/vicomap-$id"
  [ -f "$W/vicomap-$id/map.svg" ] || curl -sSfL -o "$W/vicomap-$id/map.svg" "https://vicomap-cdn.resorts-interactive.com/map/$id/svg"
  [ -f "$W/vicomap-$id/api.json" ] || curl -sSfL -o "$W/vicomap-$id/api.json" "https://vicomap-cdn.resorts-interactive.com/api/maps/$id"
done

# the files this data was built from: another file (a new edition) stops the rebuild until its readings are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its readings" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/snow-summit_2026.jpg" f8b935408b65b8fc4f8e6062856d102a2fe59f24a0fc36439870a9ba65d45448
check "$W/bear-mountain_2025-26.jpg" 4d6cf24a276216f1247dc947dccb86be54f655bb50659fd45ee77ae6d6f5ca30  # (re-encoded 2026-12)
check "$W/snow-valley_2025-26.png" d6bc065651fa4d269a0f9135056223f24e825660e4cd077707f89bd56fd21d54  # (re-encoded 2026-12)
check "$W/vicomap-1818/map.svg" dd8636cf069663a93e30a77f7a320b2ceb2acd1ee224b0d7af00c38971f5fc64
check "$W/vicomap-1808/map.svg" f809eb39e026aedc9651b51dd822c92985b49f8d64e3168039fc792b3c3642b4
check "$W/vicomap-1825/map.svg" cd03cb1b9a7a67d2c86bb5d481c2aa053799d82be3182366f94372aebd8f8058

# 2. each panel's map image, its labels and symbols, its line pieces (prepare.py)
python3 -I $T/resorts/big-bear/prepare.py | sed "s#$W/##"
# (Bear Mountain's and Snow Valley's images stay the copies in public/maps/, made from the resort's files before it
# re-encoded them in December 2026: the same maps, a little sharper)
if [ -n "$IMAGES" ]; then
  for p in snow-summit; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/big-bear-$p.jpg', quality=82, optimize=True, progressive=True)"
  done
fi

# 3. name every piece and label, then the trail list, proposals, Claude's reviews and the overlays, per panel
python3 $T/pdf_resort.py big-bear
