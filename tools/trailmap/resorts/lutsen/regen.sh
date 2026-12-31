#!/bin/bash
# Lutsen Mountains' trail data, from its two trail map PDFs to the app's files, for both panels (eagle, moose). Needs
# python3 with pymupdf (1.24 to 1.28), numpy and Pillow, and curl.
#
#   tools/trailmap/resorts/lutsen/regen.sh            # writes src/data/resorts/lutsen/
#   IMAGES=1 tools/trailmap/resorts/lutsen/regen.sh   # also public/maps/lutsen-<panel>.jpg, from the pages
#   LUTSEN_WORK=dir ... puts the working files (git-ignored) somewhere other than work/lutsen
#
# trails.ts is built from the PDFs and this folder alone: put corrections in resort.py, panels/<panel>/{resort,
# decisions}.py, prepare.py or letters.json. panels/<panel>/trailReviews.json's Claude entries are remade; a person's
# (from the review page) are kept. report.json is the resort's trail report (mountain_report.py made it): the runs' names,
# mountains and the ratings compared with the map's.
set -e -o pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export LUTSEN_WORK=${LUTSEN_WORK:-$PWD/work/lutsen}; W=$LUTSEN_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the PDFs lutsen.com's trail map page links, https://www.lutsen.com/mountain-info/trail-map-mountain-stats
S=https://www.lutsen.com/sites/default/files/2025-11
[ -f "$W/UE.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/UE.pdf" "$S/LUTSEN%20UE-02.9%2009292025forWEBkey.pdf"
[ -f "$W/MM.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/MM.pdf" "$S/LUTSEN%20MM-02.9%2009292025forWEBkey.pdf"

# the files this data was built from: another file (a new edition) stops the rebuild until its decisions are checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its decisions" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/UE.pdf" 3fc15be44cc29af4a257a97c9461f09cf57197c582715f1984b2cff3a540383a  # Ullr and Eagle
check "$W/MM.pdf" fc6e270e11c110d1b36a514c7390207ff4718b916d84407c7c3573c618fe58b2  # Moose and Mystery

# 2. per panel: the map image, the line pieces, the names and the symbols (prepare.py)
python3 $T/resorts/lutsen/prepare.py | sed "s#$W/##"
if [ -n "$IMAGES" ]; then
  for p in eagle moose; do
    python3 -c "from PIL import Image; Image.open('$W/$p/map.png').convert('RGB').save('public/maps/lutsen-$p.jpg', quality=76, optimize=True, progressive=True)" &
  done
  wait
fi

# 3. name every piece of every panel, then the trail list, and per panel the proposals, Claude's reviews and overlays
python3 $T/pdf_resort.py lutsen
