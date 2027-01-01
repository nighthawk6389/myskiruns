#!/bin/bash
# final.sh <id> <ID_WORK var>: every final check of a resort
cd /home/user/myskiruns; S=/tmp/claude-0/s/752531477475/scratchpad; id=$1; var=$2; export PLAYWRIGHT_PATH=$(npm root -g)/playwright
C=$PWD/work/$id-clean-$(date +%s); D=$S/$id-data-$(date +%s); cp -r src/data/resorts/$id $D; md5sum public/maps/$id*.jpg > $S/$id.md5
(npx tsc -b > work/tsc.log 2>&1; echo "tsc $?" >> work/tsc.log) & (npm test > work/test.log 2>&1; echo "test $?" >> work/test.log) &
(npx vite build --outDir work/dist-x --emptyOutDir > work/build.log 2>&1; echo "build $?" >> work/build.log) &
(npx eslint . --ignore-pattern 'work/**' > work/eslint.log 2>&1; echo "eslint $?" >> work/eslint.log) & wait
tail -1 work/tsc.log; grep -E "^# (pass|fail)|^test" work/test.log; tail -1 work/build.log
(env IMAGES=1 $var=$C tools/trailmap/resorts/$id/regen.sh > work/regen.log 2>&1; echo "regen $?" >> work/regen.log; diff -r src/data/resorts/$id $D >> work/regen.log && echo same >> work/regen.log; md5sum -c $S/$id.md5 >> work/regen.log 2>&1) & G=$!
(DIST=work/dist-x PORT=4292 tools/trailmap/hover_all.sh $id > work/hover.log 2>&1) & H=$!
node tools/serve_dist.cjs work/dist-x 4291 >/dev/null 2>&1 & P=$!; sleep 1
node tools/app_check.cjs http://localhost:4291 --resort $id > work/app.log 2>&1 & A=$!; node tools/search_check.cjs http://localhost:4291 > work/search.log 2>&1; wait $A; kill $P
wait $H; wait $G; tail -2 work/eslint.log; tail -4 work/regen.log; tail -4 work/hover.log
grep -c PASS work/app.log work/search.log; grep FAIL work/app.log work/search.log; echo done
