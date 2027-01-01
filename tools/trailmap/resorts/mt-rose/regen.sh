#!/bin/bash
# Mt. Rose Ski Tahoe (Nevada): rebuild the app data (src/data/resorts/mt-rose/: one trail list, and per map panel in panels/<panel>/ its
# pieces, proposals, reviews and overlays) from its three trail maps: the newest editions, small pictures, and an earlier PDF of each
# drawing, in vectors, all from skimap.org (skirose.com is behind a bot check), with their reading (lines.py, names.py, resort.py,
# panels/<panel>/resort.py and decisions.py). Run from anywhere; working files go to $MT_ROSE_WORK (default work/mt-rose, git-ignored).
#
#   tools/trailmap/resorts/mt-rose/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/mt-rose/regen.sh   # also rewrite public/maps/mt-rose-*.jpg
#   FORCE=1 ...                                        # go on although a map's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export MT_ROSE_WORK=${MT_ROSE_WORK:-$PWD/work/mt-rose}; W=$MT_ROSE_WORK
mkdir -p "$W"

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}

# 1. the sources: per drawing its last vector PDF and its newest edition
map() {
  [ -f "$W/$1" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/$1" "https://skimap.org/skimaps/view/$2"
  check "$W/$1" "$3"
}
map main_2024-25.pdf 29808 f1de1e19a61dc7e1ab3173ffe998233bd8593d199168c8a41926756ec2b49b50      # 4474881 bytes
map main_2025-26.webp 34810 59219866b589055d7a5627ab385598fba2e5b05d4696221740ceb3bf053120e2     # 373718 bytes
map slide_2020-21.pdf 21258 0eadeab7de6dbddee8135ad58916df0ffc15b9d658a955a9056745dae104ff3c     # 1711940 bytes
map slide_2023-24.webp 28588 62603785b7acc3ef90409dc3cc87f9dc7a0ab62a07ead93e4765804ec795b835    # 342992 bytes
map beginner_2022-23.pdf 22744 852f5c2d9a2fe13fff98a1ab09f0f494d6b832bbf93925e423fba4b3d5b785ca  # 2656205 bytes
map beginner_2025-26.jpg 40153 948830a6b63af06a02cd13dbb78291a39f3e92473114227ca821f862e891f7de  # 593448 bytes

# 2. per panel: the map image, and the runs' lines with their printed names (prepare.py)
python3 $T/resorts/mt-rose/prepare.py
if [ -n "$IMAGES" ]; then
  for p in main slide-bowl beginner; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/mt-rose-$p.jpg', quality=84, optimize=True, progressive=True)"
  done
fi

# 3. the trail list, and per panel the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py mt-rose
