#!/bin/bash
# In season: a Vail Resorts mountain's trail report, in one go (README.md, "Vail Resorts' sites": the page in headless
# Chromium, its feeds, their rows) -> work/<id>/feed/feed_*.{json,txt}. The trail widget's is the one with most rows;
# give it to compare.py --report (feed_trails.py --out writes it as a report.json).
#
#   tools/trailmap/reports/vail_feed.sh vail www.vail.com
cd "$(dirname "$0")/../../.."
id=$1; W=work/$id; mkdir -p "$W/terrain" "$W/feed"
PLAYWRIGHT_PATH=${PLAYWRIGHT_PATH:-$(npm root -g)/playwright} timeout 100 node tools/trailmap/reports/fetch_page.cjs \
  "https://$2/the-mountain/mountain-conditions/terrain-and-lift-status.aspx" "$W/terrain" > "$W/fetch.log" 2>&1 \
  || { echo "$id: fetch failed"; tail -3 "$W/fetch.log" | cut -c1-200; exit 1; }
python3 -I tools/trailmap/reports/extract_feed.py "$W/terrain/page.html" "$W/feed" > "$W/feed.log" 2>&1
for f in "$W"/feed/*.json; do
  n=$(python3 -I tools/trailmap/reports/feed_trails.py "$f" 2>/dev/null | tee "${f%.json}.txt" | wc -l)
  echo "$(basename "$f"): $n rows"
done
