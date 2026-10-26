#!/usr/bin/env bash
# Creates (or updates) the Google Sheet + bound Apps Script, pushes the code,
# installs the keys from secrets.env as Script Properties, and deploys the web app.
#
#   setup/deploy_apps_script.sh          first run and every later code change
#
# Needs: node/npm, a browser for `clasp login` (once).
set -euo pipefail
. "$(dirname "$0")/common.sh"
need npm "Install Node.js from https://nodejs.org"
load_env
AS="$ROOT/apps-script"
cd "$AS"

CLASP="npx --yes @google/clasp@3"

# 1. login (opens a browser once; token is cached in ~/.clasprc.json)
if ! $CLASP show-authorized-user >/dev/null 2>&1 && ! [ -f "$HOME/.clasprc.json" ]; then
  echo "== Google login for clasp (a browser window opens)"
  $CLASP login
fi

# 2. generated secrets
[ -n "${SHARED_SECRET:-}" ] || set_env SHARED_SECRET "$(random_token)"
[ -n "${READ_TOKEN:-}" ]    || set_env READ_TOKEN "$(random_token)"
for k in ANTHROPIC_API_KEY GOOGLE_MAPS_SERVER_KEY; do
  [ -n "${!k:-}" ] || die "$k is empty in secrets.env"
done

# 3. create the Sheet + bound script once
if [ ! -f .clasp.json ]; then
  echo "== Creating the Google Sheet 'Save to Map' with its bound script"
  $CLASP create --type sheets --title "Save to Map" --rootDir . | tee create.log
  rm -f create.log
  [ -f .clasp.json ] || die "clasp create did not write .clasp.json"
  # clasp may write a nested rootDir; keep it flat
  node -e "const f='.clasp.json';const j=JSON.parse(require('fs').readFileSync(f));j.rootDir='.';require('fs').writeFileSync(f,JSON.stringify(j,null,2))"
fi
SCRIPT_ID="$(node -e "console.log(JSON.parse(require('fs').readFileSync('.clasp.json')).scriptId)")"
PARENT_ID="$(node -e "const j=JSON.parse(require('fs').readFileSync('.clasp.json'));console.log((j.parentId||[])[0]||'')")"
[ -n "$PARENT_ID" ] && set_env SHEET_URL "https://docs.google.com/spreadsheets/d/$PARENT_ID/edit"

# 4. a one-shot installer for the Script Properties, pushed and then removed
cat > Secrets.js <<JS
// TEMPORARY: written by deploy_apps_script.sh, removed after you run installSecrets once.
function installSecrets() {
  PropertiesService.getScriptProperties().setProperties({
    SHARED_SECRET: $(node -p "JSON.stringify(process.env.SHARED_SECRET)"),
    READ_TOKEN: $(node -p "JSON.stringify(process.env.READ_TOKEN)"),
    ANTHROPIC_API_KEY: $(node -p "JSON.stringify(process.env.ANTHROPIC_API_KEY)"),
    GOOGLE_MAPS_SERVER_KEY: $(node -p "JSON.stringify(process.env.GOOGLE_MAPS_SERVER_KEY)"),
    META_OEMBED_TOKEN: $(node -p "JSON.stringify(process.env.META_OEMBED_TOKEN||'')")
  }, true);
  installTriggers(); // the Queue tab + its 5-minute trigger (Queue.js)
  Logger.log('Script Properties installed');
}
JS
echo "== Pushing code"
$CLASP push --force

cat <<MSG

== ONE MANUAL STEP (also grants the script its permissions):
   1. Open the script:   https://script.google.com/d/$SCRIPT_ID/edit
   2. In the file list choose Secrets.gs, pick "installSecrets" in the function dropdown, press Run.
   3. Approve the permissions dialog (Advanced > Go to Save to Map (unsafe) > Allow).
      This also installs the Queue tab and its 5-minute trigger (for imports).
   4. Optionally run "selfTest" in Setup.gs: it should pin Grand Hotel Tremezzo.
MSG
read -r -p "Press Enter after installSecrets has run... "
rm -f Secrets.js
echo "== Removing the installer from the project"
$CLASP push --force

# 5. deploy the web app (one deployment, reused on later runs so the URL never changes)
DEPLOY_ID="$(cat .deployment 2>/dev/null || true)"
if [ -z "$DEPLOY_ID" ]; then
  echo "== Creating the web-app deployment"
  DEPLOY_ID="$($CLASP deploy --description "Save to Map" | grep -oE 'AKfycb[A-Za-z0-9_-]+' | head -1)"
  [ -n "$DEPLOY_ID" ] || die "could not read the deployment id from clasp deploy"
  echo "$DEPLOY_ID" > .deployment
else
  echo "== Updating deployment $DEPLOY_ID"
  $CLASP deploy --deploymentId "$DEPLOY_ID" --description "Save to Map $(date +%F)"
fi
EXEC_URL="https://script.google.com/macros/s/$DEPLOY_ID/exec"
set_env PINS_URL "$EXEC_URL"

echo "== Checking the deployment"
code="$(curl -s -L -o /tmp/stm_ping.json -w '%{http_code}' "$EXEC_URL?ping=1")"
cat /tmp/stm_ping.json; echo
[ "$code" = 200 ] && grep -q alive /tmp/stm_ping.json || echo "warning: the web app did not answer yet (is the deployment 'Anyone' + 'Execute as me'?)"

cat <<MSG

Backend URL (the Shortcut posts here):  $EXEC_URL
Shortcut secret:                        $SHARED_SECRET
Sheet:                                  ${SHEET_URL:-see clasp output}

Next: setup/configure.sh  (writes web/config.js), then commit and push.
MSG
