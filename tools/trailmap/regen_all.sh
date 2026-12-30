#!/bin/bash
# Every resort's regen.sh (tools/trailmap/resorts/<id>/regen.sh), JOBS at a time, and whether git sees any change in
# that resort's data or map image: each should rebuild its files byte for byte. Run it after changing a shared
# tool (pdf_resort.py, pdf_glyphs.py, extract_pdf_vectors.py, traces_to_reviews.py, scripts/applyTrailProposals.mjs,
# ...): a change that shows up here alters a resort that was already checked, so look at it on crops.
#
#   tools/trailmap/regen_all.sh               # every resort that has a regen.sh, map images included
#   tools/trailmap/regen_all.sh hunter vail   # some
#   NO_IMAGES=1 tools/trailmap/regen_all.sh   # data only (leaves public/maps/ alone; faster)
#   JOBS=1 tools/trailmap/regen_all.sh        # one after another (the default is 4: each resort writes only its own files)
#
# Each log goes to work/regen_<id>.log. A first run downloads each resort's sources into work/<id>/ (a few
# hundred MB in all).
cd "$(dirname "$0")/../.."
targets=("$@")
[ ${#targets[@]} -eq 0 ] && targets=($(ls tools/trailmap/resorts/*/regen.sh | awk -F/ '{print $(NF-1)}'))
mkdir -p work
one() {
  local r=$1 start code changed; start=$(date +%s)
  if [ -n "$NO_IMAGES" ]; then tools/trailmap/resorts/$r/regen.sh > "work/regen_$r.log" 2>&1
  else IMAGES=1 tools/trailmap/resorts/$r/regen.sh > "work/regen_$r.log" 2>&1; fi
  code=$?
  changed=$(git status --short -- "src/data/resorts/$r" public/maps/$r.jpg public/maps/$r-*.jpg 2>/dev/null)
  # one echo, so that the lines of two resorts don't mix
  echo "== $r: exit $code in $(( $(date +%s) - start ))s; files changed: $(echo -n "$changed" | grep -c .)$(
    [ -n "$changed" ] && echo && echo "$changed" | head -8 | sed 's/^/     /')$(
    [ $code -ne 0 ] && echo && tail -5 "work/regen_$r.log" | sed 's/^/     /')"
  [ $code -eq 0 ] && [ -z "$changed" ]
}
export -f one
# xargs exits with 123 when any of them failed or changed a file
printf '%s\n' "${targets[@]}" | xargs -P "${JOBS:-4}" -I{} bash -c 'one {}'
