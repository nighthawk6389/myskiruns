#!/usr/bin/env bash
# Turns this folder into its own private GitHub repo with GitHub Pages enabled.
#
#   setup/bootstrap_repo.sh <owner>/<repo>       e.g. setup/bootstrap_repo.sh alice/save-to-map
#
# Needs: gh (logged in: `gh auth login`), git.
set -euo pipefail
. "$(dirname "$0")/common.sh"
need gh "Install from https://cli.github.com and run: gh auth login"
need git "Install git"
[ $# -eq 1 ] || die "usage: $0 <owner>/<repo>"
FULL="$1"; OWNER="${FULL%%/*}"; REPO="${FULL##*/}"
cd "$ROOT"

if [ ! -d .git ]; then
  git init -b main
fi
git add -A
git commit -qm "Save to Map: Instagram to Google Map pins" || true

if gh repo view "$FULL" >/dev/null 2>&1; then
  echo "== $FULL exists; pushing"
  git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$FULL.git"
  git push -u origin main
else
  echo "== Creating private repo $FULL"
  gh repo create "$FULL" --private --source=. --remote=origin --push
fi

echo "== Enabling GitHub Pages (built by .github/workflows/pages.yml)"
gh api -X POST "repos/$FULL/pages" -f build_type=workflow >/dev/null 2>&1 || \
  gh api -X PUT "repos/$FULL/pages" -f build_type=workflow >/dev/null 2>&1 || \
  echo "warning: could not enable Pages via API (private repos need GitHub Pro; or enable it under Settings > Pages > Source: GitHub Actions)"

PAGES_URL="https://$(echo "$OWNER" | tr '[:upper:]' '[:lower:]').github.io/$REPO/"
set_env PAGES_URL "$PAGES_URL"
cat <<MSG

Repo:      https://github.com/$FULL
Map URL:   $PAGES_URL   (live a minute after the first push with web/config.js)
Restrict the browser Maps key to:  $PAGES_URL*
MSG
