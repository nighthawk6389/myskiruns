#!/bin/bash
# Ski Santa Fe (New Mexico): rebuild the app data (src/data/resorts/ski-santa-fe/: trails.ts, linePolylines, trailProposals,
# trailReviews, trailPaths) from the resort's current trail map PDF (2024, one flattened image), the 2019-20 PDF of the same
# artwork (its lines), their reading (lines.py, names.py, resort.py, decisions.py) and the trail report (report.json, by
# trail_report.py). Run from anywhere; working files go to $SKI_SANTA_FE_WORK (default work/ski-santa-fe, git-ignored).
#
#   tools/trailmap/resorts/ski-santa-fe/regen.sh            # data only
#   IMAGES=1 tools/trailmap/resorts/ski-santa-fe/regen.sh   # also rewrite public/maps/ski-santa-fe.jpg
#   FORCE=1 ...                                             # go on although a PDF's SHA-256 differs (a new edition)
#
# A person's reviews in trailReviews.json are kept; Claude's ("by": "claude") are rebuilt, keeping their
# timestamps when nothing changed.
set -eo pipefail
cd "$(dirname "$0")/../../../.."
T=tools/trailmap
export SKI_SANTA_FE_WORK=${SKI_SANTA_FE_WORK:-$PWD/work/ski-santa-fe}; W=$SKI_SANTA_FE_WORK
mkdir -p "$W"

# 1. the sources (plain curl): the PDF the resort's trail report links (https://www.skisantafe.com/conditions/lift-trail-report,
#    "Download PDF map"; skimap.org has the same file, map 29923), and the 2019-20 one from skimap.org
[ -f "$W/ski-santa-fe_2024.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/ski-santa-fe_2024.pdf" \
  https://www.skisantafe.com/api/media/file/2024-ski-santa-fe-trail-map-and-legend.pdf
[ -f "$W/ski-santa-fe_2019-20.pdf" ] || curl -sSfL -A 'Mozilla/5.0' -o "$W/ski-santa-fe_2019-20.pdf" \
  https://skimap.org/skimaps/view/16467

# the files this data was built from: another file (a new edition) stops the rebuild until its reading is checked
# (docs/trail-map-playbook.md, "A new season's map"); FORCE=1 runs on it anyway
check() {
  local s; s=$(sha256sum "$1" | cut -d' ' -f1); [ "$s" = "$2" ] && return 0
  echo "$1: SHA-256 $s, not $2 (the file this data was built from). A new edition needs its reading" \
    "checked first (docs/trail-map-playbook.md, \"A new season's map\"); FORCE=1 runs on it anyway." >&2
  [ -n "$FORCE" ] || exit 1
}
check "$W/ski-santa-fe_2024.pdf" 07fcc3b927688e2f3ed687601106f2fe91a7238882438cc4c4dc1b06b74647c7  # 2701613 bytes
check "$W/ski-santa-fe_2019-20.pdf" d3642d76a34bb46cd430e0036b85212e80ad5fe7fa43374758b0577fd4396798  # 836135 bytes

# 2. the image, and the runs' lines joined through their printed names (prepare.py)
python3 $T/resorts/ski-santa-fe/prepare.py
if [ -n "$IMAGES" ]; then
  python3 -c "from PIL import Image; Image.open('$W/map.png').convert('RGB').save('public/maps/ski-santa-fe.jpg', quality=85, optimize=True, progressive=True)"
fi

# 3. the trail list, the proposals, Claude's reviews and the overlays
python3 $T/pdf_resort.py ski-santa-fe
